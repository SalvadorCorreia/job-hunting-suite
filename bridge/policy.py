"""Which vault facts may leave the vault, and the check that nothing withheld leaked.

Rules (job-hunter schema and roadmap row 4):
- `cv_visibility: hide` is never exported;
- `cv_visibility: ask` is exported only after the owner's OK, saved in the consent file;
- `verified: false` is left out (owner's choice, 2026-11-22).

Withheld notes are also kept out of other notes' text: a sentence that links to or
names a withheld note is dropped. After rendering, `assert_no_leak` scans every output
file for the names of withheld notes and fails the export if one appears.
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .vault import CV_TYPES


@dataclass
class Decision:
    exported: list = field(default_factory=list)
    withheld: dict = field(default_factory=dict)  # title -> reason
    pending_ask: list = field(default_factory=list)  # ask notes without an OK
    names_withheld: set = field(default_factory=set)
    names_by_title: dict = field(default_factory=dict)  # withheld title -> its names


def load_consent(path):
    path = Path(path)
    if not path.exists():
        return {"ask_approved": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("ask_approved", [])
    return data


def save_consent(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data["ask_approved"] = sorted(set(data.get("ask_approved", [])))
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def decide(notes, consent):
    """Split notes into exported and withheld. Profile and preference notes count too:
    an unverified one is withheld (identity fields are handled by the renderer)."""
    approved = set(consent.get("ask_approved", []))
    d = Decision()
    for note in notes:
        if note.type not in CV_TYPES + ("profile", "preferences"):
            continue
        reason = None
        if not note.verified:
            reason = "verified: false"
        elif note.type in CV_TYPES and note.visibility == "hide":
            reason = "cv_visibility: hide"
        elif note.type in CV_TYPES and note.visibility == "ask" and note.title not in approved:
            reason = "cv_visibility: ask, no OK yet"
            d.pending_ask.append(note.title)
        if reason:
            d.withheld[note.title] = reason
            if note.type in CV_TYPES:
                d.names_withheld |= note.names()
                d.names_by_title[note.title] = note.names()
        else:
            d.exported.append(note)
    return d


def _name_pattern(name):
    flags = re.I if len(name) >= 4 else 0
    return re.compile(rf"(?<![\w]){re.escape(name)}(?![\w])", flags)


def mentions(text, names):
    """Names from `names` that appear in `text`, as a link or as plain words."""
    found = set()
    for name in names:
        if _name_pattern(name).search(text) or f"[[{name}" in text:
            found.add(name)
    return found


def assert_no_leak(outputs, names):
    """outputs: {filename: text}. Raise if any withheld name appears."""
    leaks = {f: sorted(mentions(t, names)) for f, t in outputs.items()}
    leaks = {f: n for f, n in leaks.items() if n}
    if leaks:
        raise LeakError(leaks)


class LeakError(RuntimeError):
    def __init__(self, leaks):
        self.leaks = leaks
        detail = "; ".join(f"{f}: {len(n)} withheld name(s)" for f, n in leaks.items())
        super().__init__(f"withheld facts would leak, export stopped ({detail})")
