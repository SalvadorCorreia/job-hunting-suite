"""Read typed notes from an Obsidian vault (job-hunter schema). Stdlib only.

The schema: every note has YAML frontmatter with a `type`; facts carry `verified`
and, for CV material, `cv_visibility` (show / ask / hide). Only the flat YAML the
schema uses is parsed: scalars, inline lists and block lists.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path

IGNORED_DIRS = {".obsidian", "Templates", ".trash"}
CV_TYPES = ("experience", "education", "project", "skill", "achievement")

# CV text per note type (job-hunter docs/schema.md, "CV text and agent notes are kept
# apart"): only these sections may reach a CV. Every other section is agent notes.
CV_SECTIONS = {
    "experience": ("Highlights", "Description"),
    "project": ("Highlights", "Description"),
    "education": ("Highlights",),
    "achievement": ("Description",),
    "skill": (),
    "profile": ("Summary",),
}
AGENT_SECTION = "Agent notes"


@dataclass
class Note:
    path: Path
    title: str
    meta: dict
    body: str
    sections: dict = field(default_factory=dict)
    raw: str = ""

    @property
    def type(self):
        return self.meta.get("type", "")

    @property
    def verified(self):
        return str(self.meta.get("verified", "")).lower() == "true"

    @property
    def visibility(self):
        value = str(self.meta.get("cv_visibility") or "show").lower()
        return value if value in ("show", "ask", "hide") else "show"

    def get(self, key, default=""):
        value = self.meta.get(key, default)
        return default if value in (None, "null", "~", []) else value

    def agent_sections(self):
        """Names of the sections that are agent notes: all but the type's CV text,
        `## Agent notes` first."""
        cv = CV_SECTIONS.get(self.type, ())
        names = [n for n in self.sections if n not in cv]
        return sorted(names, key=lambda n: n != AGENT_SECTION)

    def items(self, section):
        """The section's items with where they start in the file: a bullet with its
        continuation lines, or a paragraph. [(line number, first line, joined text)]."""
        out, current, inside = [], None, False
        lines = self.raw.splitlines()
        body_start = _body_start(lines)
        for no, line in enumerate(lines[body_start:], start=body_start + 1):
            heading = re.match(r"^##\s+(.+?)\s*$", line)
            if heading:
                inside = heading.group(1) == section
                current = None
                continue
            if not inside or line.lstrip().startswith("<!--"):
                continue
            stripped = line.strip()
            bullet = re.match(r"^\s*[-*]\s+(.*)$", line)
            if not stripped or re.match(r"^\s*[-*]\s*$", line):
                current = None
            elif bullet or current is None:
                current = [no, stripped, bullet.group(1).strip() if bullet else stripped]
                out.append(current)
            else:
                current[2] += " " + stripped
        return [tuple(item) for item in out]

    def field_line(self, *keys):
        """(line number, line) of the first frontmatter key present, else the `type:` line."""
        lines = self.raw.splitlines()
        end = _body_start(lines)
        for key in keys + ("type",):
            for no, line in enumerate(lines[:end], start=1):
                if re.match(rf"^{key}:\s*\S", line):
                    return no, line.strip()
        return 1, (lines[0].strip() if lines else "")

    def names(self):
        """Every name the note is known by: its title and its `name` field."""
        out = {self.title}
        if isinstance(self.meta.get("name"), str) and self.meta["name"].strip():
            out.add(self.meta["name"].strip())
        return out


def _body_start(lines):
    """Index of the first body line (after the closing `---` of the frontmatter)."""
    if lines and lines[0].startswith("---"):
        for i, line in enumerate(lines[1:], start=1):
            if line.startswith("---"):
                return i + 1
    return 0


def clean(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def parse_frontmatter(text):
    """Return (frontmatter dict, body)."""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("\n---", 1)
    if len(parts) < 2:
        return {}, text
    header, body = parts[0][3:], parts[1].split("\n", 1)[-1]
    data, list_key = {}, None
    for line in header.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s*-\s*(.*)$", line)
        if item and list_key:
            value = clean(item.group(1))
            if value:
                data[list_key].append(value)
            continue
        pair = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if not pair:
            continue
        key, value = pair.group(1), pair.group(2).strip()
        list_key = None
        if value == "":
            data[key] = []
            list_key = key
        elif value.startswith("[") and value.endswith("]") and not value.startswith("[["):
            inner = value[1:-1].strip()
            data[key] = [clean(v) for v in inner.split(",") if clean(v)] if inner else []
        else:
            data[key] = clean(value)
    return data, body


def parse_sections(body):
    """`## Heading` -> text under it (until the next `## `)."""
    sections, current, buf = {}, None, []
    for line in body.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if current is not None:
                sections[current] = "\n".join(buf).strip("\n")
            current, buf = m.group(1), []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).strip("\n")
    return sections


def as_list(value):
    if isinstance(value, list):
        return [v for v in value if v]
    return [value] if value else []


def link_target(value):
    m = re.match(r"^\s*\[\[([^\]|#]+)", value or "")
    return m.group(1).strip() if m else None


def load_vault(vault):
    """Return every typed note in the vault."""
    vault = Path(vault)
    notes = []
    for path in sorted(vault.rglob("*.md")):
        parts = path.relative_to(vault).parts
        if IGNORED_DIRS.intersection(parts) or any(p.startswith(".") for p in parts[:-1]):
            continue
        raw = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        if meta.get("type"):
            notes.append(Note(path, path.stem, meta, body, parse_sections(body), raw))
    return notes
