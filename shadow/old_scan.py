#!/usr/bin/env python3
"""The old side of the shadow run: job-hunter's zero-token sources, read only.

Usage: python3 shadow/old_scan.py --job-hunter DIR --vault VAULT [--sources a,b] > old.json

Runs each source job-hunter's research-scan.py would run (`catalogue.active`), and
nothing after it: no dedupe, no filters, no state. Nothing is written to the vault.
Prints {"postings": [...], "sources": {...}, "errors": [...], "title_terms": [...],
"exclude_title_words": [...]}. Stdlib only.
"""
import argparse
import json
import sys
import time
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--job-hunter", required=True, type=Path)
    ap.add_argument("--vault", required=True, type=Path)
    ap.add_argument("--sources", help="comma-separated subset; default: the sources the old scan runs")
    args = ap.parse_args(argv)

    sys.path.insert(0, str(args.job_hunter.expanduser().resolve() / "scripts"))
    from jobsearch import catalogue  # noqa: E402
    from jobsearch import config as scan_config  # noqa: E402
    from jobsearch.sources import SOURCES  # noqa: E402
    from vaultlib import parse_note  # noqa: E402

    cfg = scan_config.load(args.vault)
    wanted = [s.strip() for s in args.sources.split(",")] if args.sources else catalogue.active(cfg)
    search, _ = parse_note(args.vault / "Profile" / "Search.md") if (args.vault / "Profile" / "Search.md").exists() else ({}, "")
    out = {"postings": [], "sources": {}, "errors": [],
           "title_terms": list(search.get("title_terms") or []),
           "exclude_title_words": list(cfg.exclude_title_words or [])}
    for name in wanted:
        fn = SOURCES.get(name)
        if not fn:
            out["errors"].append(f"{name}: not a job-hunter source")
            continue
        t0 = time.monotonic()
        try:
            jobs, errs = fn(cfg)
        except Exception as err:  # one broken source must not stop the run
            jobs, errs = [], [f"{name}: {type(err).__name__}: {err}"]
        out["errors"] += errs
        out["sources"][name] = {"fetched": len(jobs), "seconds": round(time.monotonic() - t0, 1)}
        for job in jobs:
            out["postings"].append({"source": name, "title": job.title, "company": job.company,
                                    "url": job.url, "location": job.location})
    json.dump(out, sys.stdout, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
