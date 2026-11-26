"""The M3 shadow run: old scanner and career-ops scan on the same searches.

  bin/shadow-run --out DIR [--sources a,b] [--vault V] [--job-hunter DIR]
                 [--career-ops DIR] [--data-root DIR]
  bin/shadow-run --out DIR --compare-only     re-render from DIR/old.json and DIR/root/data/scan-history.tsv

1. The old side runs job-hunter's sources and nothing after them (shadow/old_scan.py):
   no state, nothing written to the vault.
2. The new side runs career-ops `scan.mjs` on a fresh data root in DIR/root, with a
   portals.yml built from the same sources (shadow/portals.py) and the profile copied
   from --data-root, so the real data root and its scan history are never touched.
3. Both are compared (shadow/compare.py): DIR/report.md and DIR/result.json.

No LLM anywhere. Network: the sources each side reads, as their own code paces them.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

from . import compare, portals

SUITE = Path(__file__).resolve().parent.parent


def read_config():
    path = Path(os.environ.get("JOB_HUNTING_SUITE_CONFIG", Path.home() / ".config/job-hunting-suite/config.yaml"))
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip().strip("'\"")
    return out


def run_old(args, out):
    cmd = [sys.executable, str(SUITE / "shadow" / "old_scan.py"), "--job-hunter", str(args.job_hunter),
           "--vault", str(args.vault)]
    if args.sources:
        cmd += ["--sources", args.sources]
    res = subprocess.run(cmd, capture_output=True, text=True)
    (out / "old.stderr.log").write_text(res.stderr, encoding="utf-8")
    if res.returncode != 0:
        raise SystemExit(f"old scanner failed: {res.stderr.strip()[-500:]}")
    (out / "old.json").write_text(res.stdout, encoding="utf-8")
    return json.loads(res.stdout)


def prepare_root(args, out, old):
    root = out / "root"
    if root.exists():
        shutil.rmtree(root)
    (root / "data").mkdir(parents=True)
    (root / "config").mkdir()
    if args.data_root and (Path(args.data_root) / "config" / "profile.yml").exists():
        shutil.copy2(Path(args.data_root) / "config" / "profile.yml", root / "config" / "profile.yml")
    text, left_out = portals.build(list(old["sources"]), old["title_terms"], old["exclude_title_words"])
    (root / "portals.yml").write_text(text, encoding="utf-8")
    return root, left_out


def run_new(args, out, root):
    env = {**os.environ, "CAREER_OPS_ROOT": str(root)}
    res = subprocess.run(["node", "scan.mjs", "--quiet"], cwd=args.career_ops, env=env, capture_output=True, text=True)
    (out / "scan.log").write_text(res.stdout + "\n--- stderr ---\n" + res.stderr, encoding="utf-8")
    return res.returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--sources")
    ap.add_argument("--vault", type=Path)
    ap.add_argument("--job-hunter", type=Path)
    ap.add_argument("--career-ops", type=Path, default=SUITE / "vendor" / "career-ops")
    ap.add_argument("--data-root", type=Path, help="profile.yml is copied from here")
    ap.add_argument("--compare-only", action="store_true")
    args = ap.parse_args(argv)
    config = read_config()
    args.job_hunter = (args.job_hunter or Path(config.get("job_hunter_dir", "~/Coding/Active/job-hunter"))).expanduser()
    args.vault = (args.vault or Path(config.get("vault_path", "."))).expanduser()
    args.out.mkdir(parents=True, exist_ok=True)

    if args.compare_only:
        old = json.loads((args.out / "old.json").read_text(encoding="utf-8"))
        _, left_out = portals.build(list(old["sources"]), [], [])
        status = "not run (--compare-only)"
    else:
        old = run_old(args, args.out)
        root, left_out = prepare_root(args, args.out, old)
        code = run_new(args, args.out, root)
        status = f"scan.mjs exit {code}"
    history = args.out / "root" / "data" / "scan-history.tsv"
    new = compare.load_history(history) if history.exists() else []
    result = compare.compare(old["postings"], new, old["title_terms"], old["exclude_title_words"])
    result["left_out"] = left_out
    result["old_sources"] = old["sources"]
    result["old_errors"] = old["errors"]
    meta = {"date": date.today().isoformat(),
            "old": ", ".join(f"{k} {v['fetched']}" for k, v in old["sources"].items()),
            "new": status,
            "portals": ("left out of career-ops: " + "; ".join(f"{k} ({v})" for k, v in left_out.items()))
                       if left_out else "",
            "note": "titles compared after the owner's filter (Search.md title_terms, exclude_title_words)"}
    (args.out / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    (args.out / "report.md").write_text(compare.render(result, meta), encoding="utf-8")
    print(f"Report: {args.out / 'report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
