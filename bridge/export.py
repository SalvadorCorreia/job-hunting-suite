"""Export the vault profile into the career-ops data root.

Writes cv.md, config/profile.yml, modes/_profile.md, modes/_brief.md,
article-digest.md, data/career-profile.yml and config/cv-facts.json.
Run through bin/bridge-export.

  bin/bridge-export --plan             show what would be exported and withheld; write nothing
  bin/bridge-export                    export (refreshing project metrics older than
                                       bridge_metrics_max_age_days first, when job_hunter_dir is set)
  bin/bridge-export --refresh-metrics  refresh every project's metrics first: do this right before sending
  bin/bridge-export --no-metrics       export without refreshing any metrics
  bin/bridge-export --check            compare the files in the data root with the vault; exit 1 when
                                       an exported fact is missing or a withheld fact is present
  bin/bridge-export --approve TITLE    save the owner's OK for a `cv_visibility: ask` note
  bin/bridge-export --revoke TITLE     take an OK back

The consent file and an export manifest live in <vault>/.job-hunting-suite/, outside
the career-ops data root, so no career-ops agent reads the names of withheld notes.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import career_files, policy, privacy, render
from .vault import load_vault

SUITE = Path(__file__).resolve().parent.parent
# The CV template is a career-ops template pack: its own folder, with the section
# partials it renders with in `sections/` beside it, apart from the flat templates.
CV_PACK = "data/templates/suite"
CV_TEMPLATE = f"{CV_PACK}/cv-template.suite.html"
# Where exports before the pack wrote the template. career-ops refuses two files that
# claim one template name, so the export removes this file when the bridge wrote it.
LEGACY_CV_TEMPLATE = "data/templates/cv-template.suite.html"
BASE_SECTIONS = SUITE / "vendor/career-ops/templates/sections"
OUTPUTS = ("cv.md", "config/profile.yml", "modes/_profile.md", "modes/_brief.md", "article-digest.md",
           "data/career-profile.yml", "config/cv-facts.json", CV_TEMPLATE)
DEFAULTS = {"stars_over": 0, "show_grades": True, "cv_max_pages": "", "cv_output_format": "html", "cv_template": "suite",
            "spend_tier": "standard", "output_language": "en", "privacy_level": "open",
            "forbid_hidden_names": False, "metrics_max_age_days": 7, "page_format": "", "cv_style": "ats",
            "cv_section_order": ""}
# CSS added to career-ops' base HTML CV template, by `bridge_cv_style`. Every style keeps
# links visible; `ats` also gives the CV the look of job-hunter's LaTeX `ats` class.
CV_STYLES = {"ats": ("templates/cv-links.css", "templates/cv-ats.css"),
             "career-ops": ("templates/cv-links.css",)}
# Section partials a style replaces; the others are career-ops' own.
CV_STYLE_SECTIONS = {"ats": SUITE / "templates/sections-ats", "career-ops": None}


def check_cv_style(style):
    if style not in CV_STYLES:
        raise ValueError(f"bridge_cv_style must be one of {', '.join(CV_STYLES)}, not {style!r}")


def cv_template_css(style):
    """The CSS the style adds to career-ops' base template."""
    check_cv_style(style)
    return "".join((SUITE / f).read_text(encoding="utf-8") for f in CV_STYLES[style])


def cv_template_sections(style):
    """{relpath: text} of the pack's section partials: career-ops' own, with the style's
    replacements, each marked as bridge output."""
    check_cv_style(style)
    files = {p.name: p for p in sorted(BASE_SECTIONS.glob("*.html"))}
    own = CV_STYLE_SECTIONS[style]
    if own:
        files.update({p.name: p for p in sorted(own.glob("*.html"))})
    return {f"{CV_PACK}/sections/{name}": f"<!-- {render.MARKER} -->\n" + p.read_text(encoding="utf-8")
            for name, p in files.items()}


def config_path():
    env = os.environ.get("JOB_HUNTING_SUITE_CONFIG")
    if env:
        return Path(env)
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return Path(base) / "job-hunting-suite" / "config.yaml"


def read_config(path):
    """Flat `key: value` lines, the same subset bin/data-root reads."""
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if ":" in line and not line.lstrip().startswith("#") and not line.startswith(" "):
                key, _, value = line.partition(":")
                out[key.strip()] = value.strip().strip("\"'")
    return out


def settings_from(config):
    s = dict(DEFAULTS)
    for key in DEFAULTS:
        raw = config.get(f"bridge_{key}")
        if raw is None or raw == "":
            continue
        default = DEFAULTS[key]
        if isinstance(default, bool):
            s[key] = raw.lower() in ("true", "yes", "1")
        elif isinstance(default, int) or key == "cv_max_pages":
            s[key] = int(raw)
        else:
            s[key] = raw
    return s


def resolve_vault(arg, config):
    """--vault, then job-hunter's scripts/vault-path (job_hunter_dir in the config),
    then vault_path in the config."""
    if arg:
        return Path(arg).expanduser()
    jh = config.get("job_hunter_dir")
    if jh:
        script = Path(jh).expanduser() / "scripts" / "vault-path"
        res = subprocess.run([str(script)], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            return Path(res.stdout.strip())
        raise SystemExit(f"{script} failed: {res.stderr.strip()}")
    if config.get("vault_path"):
        return Path(config["vault_path"]).expanduser()
    raise SystemExit("No vault. Pass --vault, or set job_hunter_dir or vault_path in the suite config.")


def resolve_data_root(arg):
    if arg:
        return Path(arg).expanduser()
    res = subprocess.run([str(SUITE / "bin" / "data-root")], capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(res.stderr.strip())
    return Path(res.stdout.strip())


def leak_view(files):
    """The text the leak check reads. Only `forbidden_phrases` in cv-facts.json may
    name hidden notes (opt-in, `bridge_forbid_hidden_names`): it is what blocks them."""
    view = dict(files)
    raw = view.get("config/cv-facts.json")
    if raw is not None:
        try:
            data = json.loads(raw)
            data.pop("forbidden_phrases", None)
            view["config/cv-facts.json"] = json.dumps(data, ensure_ascii=False)
        except (ValueError, AttributeError):
            pass
    return view


def build(vault, settings, consent):
    """Return (outputs {relpath: text}, decision, text cleaner). Raises LeakError."""
    notes = load_vault(vault)
    decision = policy.decide(notes, consent)
    level = privacy.level(settings["privacy_level"])
    text = render.Text(decision.names_withheld, level)
    profile = next((n for n in notes if n.type == "profile"), None)
    prefs = next((n for n in notes if n.type == "preferences" and n.verified), None)
    exported = decision.exported
    outputs = {
        "cv.md": render.render_cv(profile, exported, text, settings, level),
        "config/profile.yml": render.render_profile_yml(profile, prefs, exported, settings, level),
        "modes/_profile.md": render.render_profile_md(profile, prefs, text),
        "modes/_brief.md": career_files.render_brief(profile, prefs, exported, text, settings),
        "article-digest.md": career_files.render_article_digest(exported, text, settings),
        "data/career-profile.yml": career_files.render_career_profile(profile, exported, text, vault),
        "config/cv-facts.json": career_files.render_cv_facts(exported, decision, settings),
        CV_TEMPLATE: render.render_cv_template(
            render.reorder_sections(
                (SUITE / "vendor/career-ops/templates/cv-template.html").read_text(encoding="utf-8"),
                render.parse_section_order(settings["cv_section_order"])),
            cv_template_css(settings["cv_style"])),
        **cv_template_sections(settings["cv_style"]),
    }
    policy.assert_no_leak(leak_view(outputs), decision.names_withheld)
    return outputs, decision, text


def check_writable(root, outputs, force):
    """Never overwrite a file the bridge did not write, unless --force (then back it up)."""
    blocked = []
    for rel in outputs:
        path = root / rel
        if path.exists() and render.MARKER not in path.read_text(encoding="utf-8"):
            blocked.append(rel)
    if blocked and not force:
        raise SystemExit("Not written by the bridge, so left alone: " + ", ".join(blocked)
                         + ". Move them away, or pass --force to back them up and replace them.")
    return blocked


def write(root, outputs, backup):
    for rel, content in outputs.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if rel in backup:
            path.replace(path.with_name(path.name + ".bak"))
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(content, encoding="utf-8")
        tmp.replace(path)


def remove_legacy_template(root):
    """Remove the template earlier exports wrote outside the pack, only if the bridge
    wrote it; a file of the user's own under that name is left and reported."""
    path = root / LEGACY_CV_TEMPLATE
    if not path.exists():
        return False
    if render.MARKER not in path.read_text(encoding="utf-8"):
        print(f"Left alone, not written by the bridge: {LEGACY_CV_TEMPLATE}. career-ops will refuse "
              f"two templates named 'suite' until it is renamed or removed.")
        return False
    path.unlink()
    return True


def refresh_metrics(config, vault, max_age, run=subprocess.run):
    """Run job-hunter's update-metrics.py on the vault. `max_age` None refreshes every
    project; otherwise only those whose `metrics_updated` is older. Returns False when
    job-hunter is not configured (nothing refreshed)."""
    jh = config.get("job_hunter_dir")
    if not jh:
        return False
    cmd = [sys.executable, str(Path(jh).expanduser() / "scripts" / "update-metrics.py"), "--vault", str(vault)]
    if max_age is not None:
        cmd += ["--max-age", str(max_age)]
    res = run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"Metrics refresh failed: {(res.stderr or res.stdout).strip()}")
    if res.stdout.strip():
        print(res.stdout.rstrip())
    return True


def check(root, outputs, decision):
    """The row 4 diff check. Compares the files in the data root with what the vault
    gives now. Returns (missing {file: [lines]}, leaks {file: [names]})."""
    missing, actual = {}, {}
    for rel, expected in outputs.items():
        path = root / rel
        if not path.exists():
            missing[rel] = ["(file missing)"]
            continue
        actual[rel] = path.read_text(encoding="utf-8")
        have = set(actual[rel].splitlines())
        lost = [line for line in expected.splitlines() if line.strip() and line not in have]
        if lost:
            missing[rel] = lost
    leaks = {}
    try:
        policy.assert_no_leak(leak_view(actual), decision.names_withheld)
    except policy.LeakError as err:
        leaks = err.leaks
    return missing, leaks


def report(decision, text, out=sys.stdout):
    kinds = {}
    for n in decision.exported:
        kinds[n.type] = kinds.get(n.type, 0) + 1
    print("Exported notes: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())), file=out)
    if decision.withheld:
        print("Withheld:", file=out)
        for title, reason in sorted(decision.withheld.items()):
            print(f"  - {title} ({reason})", file=out)
    if decision.pending_ask:
        print("Waiting for your OK (bin/bridge-export --approve TITLE): "
              + ", ".join(sorted(decision.pending_ask)), file=out)
    if text.dropped:
        print("Sentences dropped because they name a withheld note:", file=out)
        for title, n in sorted(text.dropped.items()):
            print(f"  - {title}: {n}", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault")
    ap.add_argument("--data-root")
    ap.add_argument("--plan", action="store_true", help="show the plan, write nothing")
    ap.add_argument("--approve", action="append", default=[], metavar="TITLE")
    ap.add_argument("--revoke", action="append", default=[], metavar="TITLE")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--check", action="store_true", help="compare the data root with the vault, write nothing")
    metrics = ap.add_mutually_exclusive_group()
    metrics.add_argument("--refresh-metrics", action="store_true", help="refresh every project's metrics first")
    metrics.add_argument("--no-metrics", action="store_true", help="do not refresh metrics")
    args = ap.parse_args(argv)

    config = read_config(config_path())
    settings = settings_from(config)
    vault = resolve_vault(args.vault, config)
    if not vault.is_dir():
        raise SystemExit(f"Vault not found: {vault}")
    state = vault / ".job-hunting-suite"
    consent_file = state / "bridge-consent.json"
    consent = policy.load_consent(consent_file)

    if args.approve or args.revoke:
        titles = {n.title: n for n in load_vault(vault)}
        for t in args.approve + args.revoke:
            if t not in titles:
                raise SystemExit(f"No note titled {t!r}.")
        for t in args.approve:
            if titles[t].visibility == "hide":
                raise SystemExit(f"{t!r} is cv_visibility: hide; change it in the vault first.")
            consent["ask_approved"].append(t)
        consent["ask_approved"] = [t for t in consent["ask_approved"] if t not in args.revoke]
        policy.save_consent(consent_file, consent)
        print(f"Consent saved: {len(set(consent['ask_approved']))} ask note(s) approved.")

    writes = not (args.plan or args.check)
    if writes and not args.no_metrics:
        max_age = None if args.refresh_metrics else settings["metrics_max_age_days"]
        if not refresh_metrics(config, vault, max_age) and args.refresh_metrics:
            raise SystemExit("--refresh-metrics needs job_hunter_dir in the suite config.")

    try:
        outputs, decision, text = build(vault, settings, consent)
    except policy.LeakError as err:
        raise SystemExit(str(err))
    report(decision, text)
    root = resolve_data_root(args.data_root)
    if args.plan:
        print(f"Plan only. Would write to {root}: " + ", ".join(outputs))
        return 0
    if args.check:
        missing, leaks = check(root, outputs, decision)
        for rel, names in sorted(leaks.items()):
            print(f"WITHHELD FACT PRESENT in {rel}: {len(names)} withheld name(s)")
        for rel, lines in sorted(missing.items()):
            print(f"Missing from {rel} ({len(lines)} line(s)):")
            for line in lines[:10]:
                print(f"  {line[:120]}")
            if len(lines) > 10:
                print(f"  ... and {len(lines) - 10} more")
        if missing or leaks:
            print("Check failed. Run bin/bridge-export to bring the data root up to date with the vault.")
            return 1
        print(f"Check passed: {root} holds every exported fact and no withheld one.")
        return 0
    backup = check_writable(root, outputs, args.force)
    write(root, outputs, backup)
    remove_legacy_template(root)
    manifest = {
        "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "data_root": str(root),
        "privacy_level": settings["privacy_level"],
        "exported": sorted(n.title for n in decision.exported),
        "withheld": decision.withheld,
        "sentences_dropped": text.dropped,
        "files": {rel: hashlib.sha256(c.encode()).hexdigest() for rel, c in outputs.items()},
    }
    state.mkdir(parents=True, exist_ok=True)
    (state / "bridge-export.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
    print(f"Wrote {', '.join(outputs)} to {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
