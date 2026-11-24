"""Export the vault profile into the career-ops data root.

Writes cv.md, config/profile.yml and modes/_profile.md. Run through bin/bridge-export.

  bin/bridge-export --plan            show what would be exported and withheld; write nothing
  bin/bridge-export                   export
  bin/bridge-export --approve TITLE   save the owner's OK for a `cv_visibility: ask` note
  bin/bridge-export --revoke TITLE    take an OK back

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

from . import policy, privacy, render
from .vault import load_vault

SUITE = Path(__file__).resolve().parent.parent
CV_TEMPLATE = "data/templates/cv-template.suite.html"
OUTPUTS = ("cv.md", "config/profile.yml", "modes/_profile.md", CV_TEMPLATE)
DEFAULTS = {"stars_over": 0, "show_grades": True, "cv_max_pages": "", "cv_output_format": "html", "cv_template": "suite",
            "spend_tier": "standard", "output_language": "en", "privacy_level": "open"}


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
        CV_TEMPLATE: render.render_cv_template(
            (SUITE / "vendor/career-ops/templates/cv-template.html").read_text(encoding="utf-8"),
            (SUITE / "templates/cv-links.css").read_text(encoding="utf-8")),
    }
    policy.assert_no_leak(outputs, decision.names_withheld)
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

    try:
        outputs, decision, text = build(vault, settings, consent)
    except policy.LeakError as err:
        raise SystemExit(str(err))
    report(decision, text)
    root = resolve_data_root(args.data_root)
    if args.plan:
        print(f"Plan only. Would write to {root}: " + ", ".join(outputs))
        return 0
    backup = check_writable(root, outputs, args.force)
    write(root, outputs, backup)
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
