"""Privacy levels for the export (decision 8). Only the open level exists today.

Every value the bridge writes passes through `Level.value(field, text)`, and every
free text through `Level.text(text)`. The open level returns them unchanged: the MVP
follows the owner's current openness.

A later level slots in here without touching the renderer:
- it replaces identity values (`IDENTITY_FIELDS`) with same-length placeholders, so
  page fill does not change;
- it keeps the placeholder map where no model task can read it;
- it can also write career-ops' own `config/privacy.yml` (outbound guard) and work
  with `pii-workspace.mjs` (upstream PR #5714, after v1.40.0).
"""

IDENTITY_FIELDS = (
    "candidate.full_name", "candidate.email", "candidate.phone", "candidate.location",
    "candidate.linkedin", "candidate.github", "candidate.portfolio_url",
)


class OpenLevel:
    name = "open"

    def value(self, field, text):
        return text

    def text(self, text):
        return text


LEVELS = {"open": OpenLevel}


def level(name=None):
    name = name or "open"
    if name not in LEVELS:
        raise ValueError(f"privacy level {name!r} is not built yet; available: {', '.join(LEVELS)}")
    return LEVELS[name]()
