"""A career-ops portals.yml for the shadow run: the old scanner's sources, where
career-ops has a provider for them.

Board-wide providers walk the whole board; the comparison then applies the owner's
title filter to both sides (shadow/compare.py). Sources with no provider in the
pinned career-ops are listed, with the reason, so their postings are expected on the
old side only.
"""

# job-hunter source id -> career-ops job_boards entry (providers/*.mjs, v1.40.0).
PROVIDERS = {
    "landingjobs": {"name": "Landing.jobs", "provider": "landingjobs"},
    "remotive": {"name": "Remotive", "provider": "remotive"},
    "remoteok": {"name": "RemoteOK", "provider": "remoteok"},
    "jobicy": {"name": "Jobicy", "provider": "jobicy"},
    "arbeitnow": {"name": "Arbeitnow", "provider": "arbeitnow"},
    # The newest-first feed: walk to the provider cap, as the old scanner searches the whole board.
    "himalayas": {"name": "Himalayas", "provider": "himalayas", "max_pages": 50},
    "thehub": {"name": "The Hub", "provider": "thehub"},
}
# Why a source has no career-ops counterpart in this run.
NO_PROVIDER = {
    "itjobs": "provider merged upstream (#7687) after the pinned v1.40.0",
    "jobindex": "provider PR #7768 not merged",
    "netempregos": "provider PR #7828 not merged",
    "freehire": "its operator's own plugin, not a provider",
    "watchlist": "Company notes with watch: true; add them to tracked_companies",
    "adzuna": "needs a key",
}


def q(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"') + '"'


def build(sources, terms, exclude):
    """Return (portals.yml text, {source: reason} for sources left out)."""
    left_out = {}
    lines = ["# Written by the job-hunting-suite shadow run. Do not edit; it is rebuilt each run.",
             "title_filter:"]
    lines += (["  positive:"] + [f"    - {q(t)}" for t in terms]) if terms else ["  positive: []"]
    lines += (["  negative:"] + [f"    - {q(w)}" for w in exclude]) if exclude else ["  negative: []"]
    lines += ["tracked_companies: []", "job_boards:"]
    boards = 0
    for source in sources:
        entry = PROVIDERS.get(source)
        if not entry:
            left_out[source] = NO_PROVIDER.get(source, "no career-ops provider known to the shadow run")
            continue
        boards += 1
        lines += [f"  - name: {q(entry['name'])}", f"    provider: {entry['provider']}"]
        lines += [f"    max_pages: {entry['max_pages']}"] if entry.get("max_pages") else []
        lines += ["    enabled: true"]
    if not boards:
        lines[-1] = "job_boards: []"
    return "\n".join(lines) + "\n", left_out
