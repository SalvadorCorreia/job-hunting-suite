# Job Hunting Suite

A job-search setup built around [career-ops](https://github.com/career-ops-hq/career-ops),
plus the pieces it does not cover. career-ops does the core work: scanning, evaluation,
tailored CVs, the tracker and interview prep. The suite was meant to add the list below.
Mailbox sorting, scoring, company signals and learning from decisions are now planned as
career-ops contributions; the vault bridge is dropped; auto-apply is an open decision
(job-hunter `docs/roadmap.md`, D1):

- a bridge to an optional Obsidian vault, at the privacy level each user chooses;
- auto-apply with three modes: review each (default), batch approval, unattended (off by
  default);
- mailbox sorting that feeds career-ops' reply tracking;
- scoring, company signals and learning from decisions. These are offered upstream first.

The suite never patches or copies career-ops. It talks to it only through career-ops'
documented files and commands, and it tracks the newest release.

**Status: being retired (2026-11-29).** The owner moved fully to career-ops: its data root
is now the only store, and features it lacks are contributed to it as PRs or registry
plugins instead of living here. Nothing new is built in this repo. Until the move is done
it is used for two things only: the last bridge export of the vault profile into the data
root (done 2026-11-28) and `bin/shadow-run` to compare job-hunter's scanner with
career-ops' for a week. The plan is job-hunter's `docs/roadmap.md`; the reasons are in its
`docs/design/decision.md`, section 0. The old architecture
(`docs/design/suite-architecture.md`) is kept as history.

## Layout

| Path | What |
|---|---|
| `vendor/career-ops` | career-ops, a git submodule pinned to a release tag |
| `bin/career-ops` | runs a career-ops script or npm command with your data root |
| `bin/data-root` | prints the data root: `$CAREER_OPS_ROOT`, `data_root` in the config, or `<vault>/.career-ops` |
| `bin/bridge-export` | exports the vault profile into the data root: `cv.md`, `config/profile.yml`, `modes/_profile.md`, `modes/_brief.md`, `article-digest.md`, `data/career-profile.yml`, `config/cv-facts.json`. `--plan` shows what is exported and withheld; `--check` compares the data root with the vault; `--approve TITLE` gives the OK for a `cv_visibility: ask` note |
| `bin/shadow-run` | M3 shadow run: job-hunter's old scanner and career-ops `scan.mjs` on the same sources, on a fresh data root; lists postings only one side found, by source (`shadow/`). No LLM |
| `bridge/` | the bridge (stdlib Python): vault reader, export rules, privacy level slot, renderers |
| `scripts/privacy-check.py` | blocks personal data and secrets; CI and a pre-commit hook run it |
| `docs/` | design and guides |

## Setup

```sh
git clone --recurse-submodules <this repo>
cd job-hunting-suite
scripts/install-hooks.sh
mkdir -p ~/.config/job-hunting-suite
echo "vault_path: /path/to/your/vault" > ~/.config/job-hunting-suite/config.yaml
# or, with no vault:  echo "data_root: /path/to/career-ops-data" > ...
bin/career-ops npm install
bin/bridge-export --plan     # with a vault: see what goes to career-ops
bin/bridge-export
bin/career-ops doctor.mjs
```

### Bridge rules

- `cv_visibility: hide` is never exported. `ask` is exported only after `--approve`; the
  OK is saved in `<vault>/.job-hunting-suite/bridge-consent.json` and `--revoke` takes it
  back.
- `verified: false` notes are left out.
- A sentence that names a withheld note is dropped, and the export stops if any withheld
  name still appears in the output.
- Files in the data root that the bridge did not write are never overwritten (`--force`
  keeps a `.bak`).
- **CV text and agent notes are kept apart** (job-hunter `docs/schema.md`). Only a note's
  CV sections (`## Description`, `## Highlights`; `## Summary` in the profile) reach
  `cv.md`, `article-digest.md` and the brief. `## Agent notes`, and every other section,
  go to `data/career-profile.yml` as `agent_notes` beside an entry's `facts`. career-ops
  selects CV bullets only from `facts`, so an agent note never reaches a CV.
- `data/career-profile.yml` facts are `review_status: verified` (only confirmed notes are
  exported) and point at their vault note and line (`evidence`). An item that names a
  withheld note is left out of it entirely, since its quote would carry the name.
- `config/cv-facts.json` lists the project metrics the bridge writes. Hidden notes are
  kept out of every file rather than named: `bridge_forbid_hidden_names: true` also puts
  their names in `forbidden_phrases`, so career-ops' CV fact gate blocks them by name,
  at the cost of those names being readable in the data root.
- **Diff check:** `bin/bridge-export --check` rebuilds the export from the vault and fails
  (exit 1) when a line of it is missing from the data root, or a withheld name is
  present in any bridge file. It writes nothing.
- **Metrics freshness:** with `job_hunter_dir` set, an export first runs job-hunter's
  `scripts/update-metrics.py --max-age N` (`bridge_metrics_max_age_days`, default 7), so
  only projects not refreshed in that time are fetched. `--refresh-metrics` refreshes
  every project: use it right before sending a CV. `--no-metrics` skips the refresh;
  `--plan` and `--check` never refresh.
- Settings, as flat keys in the suite config: `bridge_stars_over` (show GitHub stars only
  above this), `bridge_show_grades`, `bridge_cv_max_pages`, `bridge_cv_output_format`,
  `bridge_spend_tier`, `bridge_output_language`, `bridge_privacy_level` (only `open` so far),
  `bridge_forbid_hidden_names`, `bridge_metrics_max_age_days`, `bridge_page_format` (`a4`,
  `letter` or `auto`; unset leaves career-ops' default, Letter), `bridge_cv_style` and `bridge_cv_section_order` (below).
- **CV look:** the bridge writes the template pack `data/templates/suite/`: career-ops'
  own HTML CV template plus the suite's CSS (`cv-template.suite.html`) and the section
  partials it renders with (`sections/`), rebuilt from the pinned base on every export. A
  `data/templates/cv-template.suite.html` left by an older export is removed when the bridge
  wrote it (career-ops refuses two templates with one name).
  `bridge_cv_style: ats` (default) gives it the look of job-hunter's LaTeX `ats` class:
  A4 margins, 10 pt Helvetica-metric sans, one dark blue accent, full URLs in link blue,
  plain lines instead of tags and tables, one bullet per project point, and
  "institution, place" / "role, place" lines (`templates/cv-ats.css`,
  `templates/sections-ats/`). `career-ops` keeps career-ops' look and partials. Both show
  every link's address. `bridge_cv_section_order` lists sections to put first, for example
  `summary, education, projects, skills, experience` for a student CV; the others follow in
  career-ops' order (keys: summary, competencies, experience, projects, education,
  certifications, awards, interests, skills). `tests/test_cv_render.py` renders a fictional
  CV through career-ops' `build-cv-html.mjs` and `generate-pdf.mjs`, checks the PDF as an
  ATS would read it, and runs career-ops' own template lint.
  `job_hunter_dir` makes the bridge take the vault path from job-hunter's
  `scripts/vault-path`.

Personal data never lives in this repo. Put the words that must never appear in it (your
name, places, employers) in `~/.config/job-hunting-suite/private-terms`, one per line. The
pre-commit hook checks every commit against them.

## Updating career-ops

CI checks each week for a new career-ops release and opens a PR that moves the pin. If
the suite's tests fail on it, the pin stays where it is until the suite is fixed, which
is normally within a week. Every release's changelog is read for new features to adopt.
