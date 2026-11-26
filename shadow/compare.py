"""Compare the old scanner's postings with career-ops' scan, for the M3 shadow run.

A posting found by both is matched by its URL (scheme, `www.`, query, fragment and a
trailing slash ignored) or, failing that, by employer and title (case, accents and
punctuation ignored). Each side's unmatched postings are grouped by source. Only
postings whose title passes the owner's filter (`title_terms` from Search.md, none of
`exclude_title_words`) are compared, so boards that list everything do not drown the
result; raw totals are reported too. Stdlib only.
"""
import csv
import re
import unicodedata
from urllib.parse import urlsplit

# career-ops scan-history.tsv columns, in order (lib/scan-history-columns.mjs, v1.40.0).
HISTORY_COLUMNS = ("url", "first_seen", "portal", "title", "company", "status", "location")


def norm_text(value):
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


COMPANY_SUFFIX = re.compile(r"\b(lda|ltd|limited|gmbh|inc|sa|s a|llc|plc|bv|ab|as|aps|oy|srl|sl|unipessoal)\b")


def norm_company(value):
    return re.sub(r"\s+", " ", COMPANY_SUFFIX.sub(" ", norm_text(value))).strip()


def norm_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    host = parts.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    return f"{host}{parts.path.rstrip('/')}".lower()


def title_passes(title, terms, exclude):
    t = norm_text(title)
    if terms and not any(norm_text(term) and norm_text(term) in t for term in terms):
        return False
    words = set(t.split())
    return not any(norm_text(w) in words for w in exclude or [])


def load_history(path):
    """Rows of a career-ops scan-history.tsv as dicts (header row skipped)."""
    rows = []
    with open(path, encoding="utf-8", newline="") as fh:
        for cells in csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE):
            if not cells or cells[0] == "url":
                continue
            row = dict(zip(HISTORY_COLUMNS, cells + [""] * (len(HISTORY_COLUMNS) - len(cells))))
            # Spreadsheet-formula escaping (lib/tsv-formula-escape.mjs) prefixes a quote.
            row = {k: (v[1:] if v.startswith("'") and len(v) > 1 and v[1] in "=+-@" else v) for k, v in row.items()}
            rows.append({"source": row["portal"] or "?", "title": row["title"], "company": row["company"],
                         "url": row["url"], "location": row["location"], "status": row["status"]})
    return rows


def compare(old, new, terms, exclude):
    """old, new: lists of posting dicts. Returns the comparison as a dict."""
    old_kept = [p for p in old if title_passes(p["title"], terms, exclude)]
    new_kept = [p for p in new if title_passes(p["title"], terms, exclude)]
    new_urls = {norm_url(p["url"]): p for p in new_kept if p["url"]}
    new_roles = {(norm_company(p["company"]), norm_text(p["title"])): p for p in new_kept}
    matched_new = set()
    only_old, both = [], []
    for p in old_kept:
        hit = new_urls.get(norm_url(p["url"])) if p["url"] else None
        hit = hit or new_roles.get((norm_company(p["company"]), norm_text(p["title"])))
        if hit:
            both.append((p, hit))
            matched_new.add(id(hit))
        else:
            only_old.append(p)
    only_new = [p for p in new_kept if id(p) not in matched_new]

    def by_source(items):
        groups = {}
        for p in items:
            groups.setdefault(p["source"], []).append(p)
        return dict(sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])))

    return {"old_total": len(old), "new_total": len(new), "old_kept": len(old_kept), "new_kept": len(new_kept),
            "both": len(both), "only_old": by_source(only_old), "only_new": by_source(only_new)}


def render(result, meta, limit=15):
    """Markdown report."""
    lines = [f"# Shadow run {meta.get('date', '')}", ""]
    for key in ("old", "new", "portals", "note"):
        if meta.get(key):
            lines.append(f"- {key}: {meta[key]}")
    lines += ["", "| | old scanner | career-ops |", "|---|---|---|",
              f"| postings fetched | {result['old_total']} | {result['new_total']} |",
              f"| titles passing the owner's filter | {result['old_kept']} | {result['new_kept']} |",
              f"| found by both | {result['both']} | {result['both']} |",
              f"| found only here | {sum(map(len, result['only_old'].values()))} | {sum(map(len, result['only_new'].values()))} |",
              ""]
    for side, label in (("only_old", "Only the old scanner found"), ("only_new", "Only career-ops found")):
        lines += [f"## {label}", ""]
        if not result[side]:
            lines += ["Nothing.", ""]
        for source, items in result[side].items():
            lines += [f"### {source} ({len(items)})", ""]
            for p in items[:limit]:
                lines.append(f"- {p['title']} · {p['company']} · {p['location'] or '-'} · {p['url']}")
            if len(items) > limit:
                lines.append(f"- ... and {len(items) - limit} more")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
