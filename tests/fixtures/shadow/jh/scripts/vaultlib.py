"""Stub of job-hunter's vaultlib: frontmatter lists only."""


def parse_note(path):
    meta, key = {}, None
    for line in path.read_text(encoding="utf-8").split("---")[1].splitlines():
        if line.startswith("  - ") and key:
            meta.setdefault(key, []).append(line[4:].strip())
        elif ":" in line:
            key = line.split(":")[0].strip()
    return meta, ""
