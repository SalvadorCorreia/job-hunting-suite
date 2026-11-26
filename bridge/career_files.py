"""The rest of roadmap row 4: data/career-profile.yml, article-digest.md,
config/cv-facts.json and modes/_brief.md.

Formats follow career-ops v1.40.0:
- `data/career-profile.yml`: `lib/career-profile.mjs` (schema v1). Every fact carries
  `id`, `text`, `review_status` and `evidence {source, line, quote}`. Only vault notes
  with `verified: true` are exported, so their facts are `verified`. Agent notes go in
  `agent_notes` beside an entry's `facts`: career-ops' CV selection
  (`lib/profile-cv-selection.mjs`) reads only `facts`, so an agent note can never be
  selected into a CV, and its importer keeps keys it does not know.
- `article-digest.md`: `examples/article-digest-example.md`.
- `config/cv-facts.json`: `verify-cv-facts.mjs` `loadFactConfig()`; unknown keys are
  ignored, which holds the bridge marker.
- `modes/_brief.md`: `modes/_brief.template.md`, without its placeholders (doctor
  reports a brief that still has them).

Nothing is invented: a section with no vault source is left out.
"""
import hashlib
import json
import re

from .policy import mentions
from .render import MARKER, by_type, newest_first, number, project_metrics, yaml_dump
from .vault import AGENT_SECTION, CV_SECTIONS, as_list, link_target


def _id(kind, source, parent, text, line):
    identity = "\0".join([kind, source, parent, re.sub(r"\s+", " ", text).strip().lower(), str(line)])
    return f"{kind}-{hashlib.sha256(identity.encode()).hexdigest()[:12]}"


class ProfileBuilder:
    """Facts with evidence, from exported notes, through the export's text cleaner."""

    def __init__(self, vault, text):
        self.vault = vault
        self.text = text

    def source(self, note):
        return str(note.path)

    def _rel(self, note):
        try:
            return note.path.relative_to(self.vault).as_posix()
        except ValueError:
            return note.path.name

    def _clean_item(self, note, raw_line, text):
        """None when the item names a withheld note: its quote would carry the name."""
        if mentions(raw_line, self.text.withheld) or mentions(text, self.text.withheld):
            for sentence in re.split(r"(?<=[.!?])\s+", text):
                if mentions(sentence, self.text.withheld):
                    self.text._drop(note.title, sentence)
            return None
        cleaned = self.text.clean(text, note.title)
        return cleaned or None

    def facts(self, note, kind, parent, sections):
        out = []
        for section in sections:
            for line, quote, text in note.items(section):
                cleaned = self._clean_item(note, quote, text)
                if cleaned:
                    out.append({"id": _id(kind, self._rel(note), parent, cleaned, line), "text": cleaned,
                                "review_status": "verified",
                                "evidence": {"source": self.source(note), "line": line,
                                             "quote": self.text.privacy.text(quote)}})
            if out:
                return out  # the first CV section with content, as the CV renderer does
        return out

    def agent_notes(self, note):
        out = []
        for section in note.agent_sections():
            for line, quote, text in note.items(section):
                cleaned = self._clean_item(note, quote, text)
                if cleaned:
                    out.append({"section": section, "text": cleaned,
                                "evidence": {"source": self.source(note), "line": line,
                                             "quote": self.text.privacy.text(quote)}})
        return out

    def entry(self, note, kind, label, keys):
        line, quote = note.field_line(*keys)
        rel = self._rel(note)
        entry = {"id": _id(kind, rel, "", f"entry:{label}", line), "label": label,
                 "review_status": "verified",
                 "evidence": {"source": self.source(note), "line": line,
                              "quote": self.text.privacy.text(quote)},
                 "facts": self.facts(note, kind, label, CV_SECTIONS.get(note.type, ()))}
        notes = self.agent_notes(note)
        if notes:
            entry["agent_notes"] = notes
        return entry

    def single(self, note, kind, text, keys):
        """A one-line fact (a skill, a certification), with the note's agent notes."""
        line, quote = note.field_line(*keys)
        fact = {"id": _id(kind, self._rel(note), "", text, line), "text": text, "review_status": "verified",
                "evidence": {"source": self.source(note), "line": line, "quote": self.text.privacy.text(quote)}}
        notes = self.agent_notes(note)
        if notes:
            fact["agent_notes"] = notes
        return fact


def experience_label(n):
    org = link_target(n.get("organization")) or n.get("organization")
    return " — ".join(x for x in [n.get("role"), org] if x) or n.title


def education_label(n):
    title = ", ".join(x for x in [n.get("degree"), n.get("field")] if x)
    return " — ".join(x for x in [title, n.get("institution")] if x) or n.title


def render_career_profile(profile, notes, text, vault):
    b = ProfileBuilder(vault, text)
    summary = []
    if profile and profile.verified:
        summary = b.facts(profile, "summary", "", CV_SECTIONS["profile"])
    data = {
        "schema_version": 1,
        "candidate": {},
        "summary": summary,
        "experiences": [b.entry(n, "experiences", experience_label(n), ("role", "organization"))
                        for n in newest_first(by_type(notes, "experience"))],
        "projects": [b.entry(n, "projects", n.get("name") or n.title, ("name",))
                     for n in newest_first(by_type(notes, "project"))],
        "education": [b.entry(n, "education", education_label(n), ("degree", "institution"))
                      for n in newest_first(by_type(notes, "education"))],
        "certifications": [b.single(n, "certifications", n.title, ("issuer", "kind"))
                           for n in by_type(notes, "achievement") if n.get("kind") == "certification"],
        "skills": [b.single(n, "skills", n.title, ("category",))
                   for n in sorted(by_type(notes, "skill"), key=lambda n: n.title.lower())],
    }
    header = (f"# {MARKER}\n"
              "# Format: career-ops lib/career-profile.mjs, schema v1. Facts come from vault notes\n"
              "# the owner confirmed (verified: true). `agent_notes` are notes for agents, never\n"
              "# CV text: career-ops' CV selection reads only `facts`.\n")
    return header + yaml_dump(data) + "\n"


def render_article_digest(notes, text, settings):
    lines = ["# Article Digest -- Proof Points", "", f"<!-- {MARKER} -->", "",
             "Proof points from portfolio projects, from the vault. Read by career-ops at evaluation time.", ""]
    count = 0
    for n in newest_first(by_type(notes, "project")):
        metrics = project_metrics(n, settings)
        bullets = text.bullets(n)
        if not metrics and not bullets:
            continue
        count += 1
        lines += ["---", "", f"## {n.get('name') or n.title}", ""]
        if metrics:
            lines += [f"**Hero metrics:** {', '.join(metrics)}", ""]
        links = [f"{k}: {v}" for k, v in (("Repo", n.get("repo")), ("Live", n.get("url"))) if v]
        if links:
            lines += ["**Links:** " + " · ".join(links), ""]
        if bullets:
            lines += ["**Proof points:**"] + [f"- {x}" for x in bullets] + [""]
    if not count:
        lines += ["No project in the vault has proof points yet.", ""]
    return "\n".join(lines).rstrip() + "\n"


def render_cv_facts(notes, decision, settings):
    """career-ops' CV fact gate config. Facts the vault withholds are kept out of every
    source file, so the gate cannot cite them. Naming hidden notes in
    `forbidden_phrases` would block them by name too, but puts their names where career-ops
    agents read: only with `bridge_forbid_hidden_names: true`."""
    metrics = []
    for n in by_type(notes, "project"):
        metrics += project_metrics(n, settings)
    forbidden = []
    if settings.get("forbid_hidden_names"):
        forbidden = sorted({name for title, reason in decision.withheld.items() if reason == "cv_visibility: hide"
                            for name in decision.names_by_title.get(title, {title})})
    data = {"_generated_by": MARKER,
            "allow_metrics": sorted(set(metrics)),
            "allow_facts": [],
            "allow_swaps": [],
            "forbidden_phrases": forbidden,
            "warn_phrases": []}
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def render_brief(profile, prefs, notes, text, settings):
    p = profile.meta if profile else {}
    q = prefs.meta if prefs else {}
    name = text.privacy.value("candidate.full_name", p.get("full_name", "")) or "Candidate"
    lines = [f"# {name} — Triage Brief", "", f"<!-- {MARKER} -->", ""]
    identity = []
    if profile and profile.verified and p.get("headline"):
        identity.append(p.get("headline"))
    if q.get("seniority"):
        identity.append(f"Seniority: {q.get('seniority')}")
    if p.get("location"):
        identity.append(text.privacy.value("candidate.location", p.get("location")))
    if as_list(q.get("work_authorization")):
        identity.append("Work authorization: " + ", ".join(as_list(q.get("work_authorization"))))
    if identity:
        lines += ["## Identity", ". ".join(identity) + ".", ""]
    roles = as_list(q.get("target_roles")) if prefs else []
    if roles:
        lines += ["## Target Archetypes"] + [f"- {r}" for r in roles] + [""]
    proof = []
    for n in newest_first(by_type(notes, "project")):
        metrics = project_metrics(n, settings)
        if metrics:
            proof.append(f"{n.get('name') or n.title}: {', '.join(metrics)}")
    if proof:
        lines += ["## Proof Points (use exact metrics in matching)"] + [f"- {x}" for x in proof] + [""]
    salary = number(q.get("salary_min"))
    if prefs and salary:
        floor = " ".join(x for x in [f"{salary:,}", q.get("salary_currency", ""), "gross per year"] if x)
        lines += ["## Comp Strategy", f"**Hard floor: {floor}.**", ""]
    place = []
    if prefs:
        if q.get("home_area"):
            place.append(f"Home area (day to day): {q.get('home_area')}")
        for key, label in (("locations", "Acceptable locations"), ("work_mode", "Work modes")):
            if as_list(q.get(key)):
                place.append(f"{label}: {', '.join(as_list(q.get(key)))}")
        relocation = str(q.get("relocation", "")).strip().lower()
        if relocation in ("true", "false"):  # unset or unreadable: say nothing
            place.append(f"Open to relocation: {'yes' if relocation == 'true' else 'no'}")
    if place:
        lines += ["## Location"] + [f"- {x}." for x in place] + [""]
    if prefs:
        for heading, target in (("Deal-breakers", "Hard DQ Criteria — instant FAIL (< 3.0)"),
                                ("Flag for me", "Soft Red Flags")):
            body = text.clean(prefs.sections.get(heading, ""), prefs.title)
            if body:
                lines += [f"## {target}", body, ""]
    return "\n".join(lines).rstrip() + "\n"


__all__ = ["render_career_profile", "render_article_digest", "render_cv_facts", "render_brief", "AGENT_SECTION"]
