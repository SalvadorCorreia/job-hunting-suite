# career-ops: what the suite relies on

> **Reference (2026-11-29).** Notes from the pinned v1.40.0 and `main` of 2026-11-22; still useful for contributions, but re-check upstream before relying on any of it.

Notes from reading career-ops at the pinned release `career-ops-v1.40.0` (2026-11-10),
plus a check of upstream `main` on 2026-11-22. Sources: `ARCHITECTURE.md`,
`docs/ARCHITECTURE.md`, `DATA_CONTRACT.md`, `CONTRIBUTING.md`, `GOVERNANCE.md`,
`docs/PLUGINS.md`, `TRADEMARK.md`, `docs/PRIVACY.md`, `docs/REPLY_PROPOSALS.md`, and the
relevant parts of `AGENTS.md`. Re-check this file when the pin moves.

## 1. Two layers

- **System layer:** `modes/*.md` (except the user files below), every `*.mjs`,
  `templates/`, `providers/`, `plugins/`, `batch/` (except `batch/tracker-additions/`),
  `dashboard/`, `docs/`, the agent files (`AGENTS.md`, `CLAUDE.md`, ...). The updater
  replaces these. The list is `SYSTEM_PATHS` in `lib/update-manifest.mjs`.
- **User layer:** everything personal. The updater never touches it. The list is
  `USER_PATHS`, documented in `DATA_CONTRACT.md`.
- **The rule:** facts and targeting go to `modes/_profile.md` or `config/profile.yml`;
  house rules and output preferences go to `modes/_custom.md`. Never edit `_shared.md`.
- **Files are canonical, databases derived** (#918). `data/applications.md`,
  `reports/` and `data/pipeline.md` are the truth; `applications.db` is a rebuildable
  index. The suite must read and write the files, never the SQLite index.
- **Flat root is stable on purpose** (#1386): script paths like `scan.mjs` are a public
  interface. Good for us: the commands we call will not move without notice.

### Data root

Resolution order: `CAREER_OPS_ROOT` / `CAREER_OPS_DATA_DIR`, then a `.career-ops-data`
marker file in the checkout, then `~/career-ops-data` for a Claude Code plugin install,
then the checkout itself. The kit's `bin/data-root` takes the environment, then its own
config, then career-ops' own answer (`getCareerOpsRoot()`), and `bin/career-ops` exports
the result; the kit never writes a marker itself (guide 1 points to career-ops' steps). All user-layer paths resolve against the data root; system files against
the checkout. A new script resolves paths with `path-resolver.mjs`
(`getCareerOpsRoot()`, `resolveTrackerPath(root)`, `resolveTrackerPathForWrite(root)`).
Our Python code mirrors this by taking the root from `bin/data-root`.

## 2. The data contract the suite relies on

| File (under the data root) | Format | Who writes it | Suite use |
|---|---|---|---|
| `cv.md` | Markdown CV; checks find sections by heading (see 2.1) | user / bridge | **bridge writes** (M2) |
| `config/profile.yml` | YAML: `candidate`, `target_roles`, `narrative`, `compensation`, `location`, ... (`config/profile.example.yml`) | user / bridge | **bridge writes** (M2) |
| `modes/_profile.md` | Markdown, from `modes/_profile.template.md`: archetypes, framing, negotiation, location policy | user / bridge | **bridge writes** (M2) |
| `modes/_custom.md` | house rules, never facts | user | suite may write rules later |
| `modes/_brief.md` | 1.5-2K-token profile brief for two-pass triage | user | bridge, later (M3) |
| `article-digest.md` | proof points | user | bridge, later (row 4) |
| `config/cv-facts.json` | fact-check allowlist and forbidden phrases (`config/cv-facts.example.json`) | user | bridge, later (M5) |
| `data/career-profile.yml` | source-backed facts with `review_status: needs_review \| verified` and evidence quotes; written by `career-profile.mjs` only after review | user via `career-profile.mjs` | C3 target (see 5) |
| `config/privacy.yml` | values the outbound LLM guard blocks (`config/privacy.example.yml`) | user | suite should generate it from the vault (see 5) |
| `portals.yml` | scanner config | user | M3 |
| `data/pipeline.md` | URL inbox | `scan.mjs`, user | M3 |
| `data/scan-history.tsv` | append-only TSV, columns in `lib/scan-history-columns.mjs` | scanners | M3 seeding from `seen.json` |
| `data/applications.md` | the tracker, source of truth | **only** `merge-tracker.mjs` (adds, via `batch/tracker-additions/*.tsv` with a header row) and `set-status.mjs` (updates) | M4 import; never hand-edit |
| `data/status-log.tsv` | append-only transition ledger; `source` column is a closed set (`VALID_SOURCES` in `funnel-velocity.mjs`) | `set-status.mjs` | read by `decisions.py` port (M6) |
| `reports/{###}-{slug}-{date}.md` | evaluation report; must hold `**URL:**`, `**Legitimacy:**`, and the JD verbatim | evaluation modes; numbers via `reserve-report-num.mjs` | scorer and render read it |
| `data/reply-candidates.json` | normalized replies for `reply-watch.mjs` to classify | `paste-reply.mjs`, plugins | C2 option A |
| `data/reply-proposals/*.json` | one status proposal per file with quoted evidence, v1 draft (`docs/REPLY_PROPOSALS.md`, #3333) | an external producer; read-only until the user accepts in `reply-watch.mjs`, which writes through `set-status.mjs` with a receipt | **C2 option B, better fit** (see 5) |
| `data/pdf-index.tsv` | PDF to report link | `generate-pdf.mjs` | auto-apply reads it (M5) |
| `data/templates/*` | user CV templates, same naming as `templates/` | user | our `ats` LaTeX class (M5) |
| `data/blacklist.md` | do-not-apply list, opt-in, never auto-populated | user only | auto-apply gate |

Tracker writes: the suite never edits `applications.md`. New rows go through a TSV in
`{DATA_ROOT}/batch/tracker-additions/` and `merge-tracker.mjs`; status changes through
`set-status.mjs --report <n> <State> [--note]`. States are the ids in
`templates/states.yml`.

### 2.1 Shapes the bridge must match

- `cv.md`: `# Name`, a contact line, `## Summary`, `## Experience` (each job
  `### Company — Location`, then `**Title**`, then a dates line, then bullets),
  `## Projects`, `## Education`, `## Skills` (a heading containing "Skills").
  `cv-title-check.mjs`, `verify-cv-structure.mjs` and `jd-skill-gap.mjs` depend on these
  headings.
- `config/profile.yml`: the keys in `config/profile.example.yml`. `validate-profile.mjs`
  and `doctor.mjs` check it.
- `modes/_profile.md`: the sections of `modes/_profile.template.md`.

### 2.2 Source-of-truth boundary (AGENTS.md)

Generated content (CV, letters, form answers) comes only from `cv.md`,
`article-digest.md`, `config/profile.yml`, `modes/_profile.md`, `writing-samples/` and
what the user says in the session. Agents must not read sibling repos or other
directories. Consequence: **the vault is invisible to career-ops agents.** Every fact the
user wants used must be exported by the bridge; anything not exported does not exist for
career-ops. That is exactly what makes `hide` safe and also why the export must be
complete.

## 3. Extension points

- **Plugins** (`docs/PLUGINS.md`): a directory with `manifest.json` and `index.mjs`.
  Hooks: `provider`, `ingest`, `search`, `notify`, `export`. **There is no auto-submit
  hook.** Producers return `Job[]` and the engine writes them, deduped by normalized URL.
  Network only through `ctx.fetch` with an `allowedHosts` allowlist; keys through
  `ctx.env`; own files under `ctx.dataRoot`. Two gates: enabled with recorded consent,
  and keys present. Tamper detection blocks a plugin whose files change without a
  version bump.
  - Private plugins live in `{DATA_ROOT}/plugins.local/` and never update.
  - Public plugins: own repo named exactly `career-ops-plugin-<name>`, a registration
    issue, then a registry PR pinning an exact commit.
  - Bundled plugins (`gmail`, `notion`, `apify`) take no feature PRs. To extend one,
    publish a successor with the same id and `"supersedesBundled": true`.
  - Existing community plugins worth a look: `career-ops-plugin-obsidian` (export the
    tracker as vault notes: overlaps our render, row 12/19),
    `career-ops-plugin-linkedin-alerts`, `career-ops-plugin-startup-boards`.
- **Providers** (`providers/`, `providers/ADDING_A_PROVIDER.md`): zero-auth public
  sources go straight to a PR, with `tests/providers/{name}.test.mjs`.
- **Drop files:** `data/reply-candidates.json`, `data/reply-proposals/`,
  `batch/tracker-additions/`, `data/agent-inbox.md`. These are how an outside producer
  feeds career-ops without code in it.
- **User templates:** `data/templates/` for CV and cover-letter templates.
- **Headless runs:** `batch/batch-runner.sh` (`claude -p` workers, parallel 3) and the
  standalone evaluators `gemini-eval.mjs`, `ollama-eval.mjs`, `openai-eval.mjs`. Rule
  #2876: a new spawner never gets a blanket auto-approve flag.

## 4. Contribution rules

- **Issue first** for a new feature, mode, command or architecture change.
- **Straight to a PR** for bug fixes, new zero-auth providers, docs and translations.
- **Architecture** (`CLAUDE.md`, scoring system, data contract) is decided by the
  maintainer alone (BDFL). A data contract change is the hardest kind to land.
- **Parallel-feature test:** is it on the core path (discover, evaluate, tailor, apply,
  track, close the loop)? Who pays the maintenance? Adjacent features start as plugins
  and may graduate. Does it match the codebase's shape? Failing is "routing, not
  rejection".
- **Never accepted:** auto-submit without human review; reading behind a login or
  solving CAPTCHAs; new external API dependencies without an issue; feature PRs against
  bundled plugins; hosted or centralized infrastructure in core; integrations that push
  personal data to a third party; integrations whose main caller is a third-party
  product; README badges for outside services; personal data (use `examples/`).
- **PR mechanics:** branch `feature/...`; tests as their own file under `tests/`
  (`tests/**/*.test.mjs`, auto-discovered); run the full `node test-all.mjs` before
  pushing (`--only` is not a gate); a first-time contributor's CI waits for a human;
  CodeRabbit reviews every PR; "one quality PR per month beats ten rushed ones".
  No hard size limit is written down; "simple, minimal" is the stated style.
- **Etiquette:** never open a PR that re-resolves someone else's conflict; an open PR
  stays its author's. **Automated agents may comment only on PRs their operator
  authored**; automated comments elsewhere are minimized. Reviews written by a person
  under their own name are welcome anywhere. Good-first-issues are for people with fewer
  than 3 merged PRs; 3 merged PRs makes you a Contributor.
- **Trademark:** "works with career-ops", "based on", "extends" are fine. Product names
  containing "career-ops", or "powered by / official / certified" claims, need written
  permission. "Job Hunting Suite" is fine; the README must not claim endorsement.

## 5. What changes our plan (flagged for the owner)

Everything here reflects upstream on 2026-11-22. Re-check it before building any item
and again before opening its PR (roadmap rule 7).

1. **C6 is half done upstream. PR #5714 merged on 2026-11-20, after our pin.** It adds
   `pii-workspace.mjs scrub|restore|status`: it replaces the values listed in
   `config/privacy.yml` with stable tokens in `cv.md`, `config/profile.yml` and
   `modes/_profile.md`, and keeps the reverse map in `{DATA_ROOT}/.pii-token-map.json`
   (mode 600). v1.40.0 already ships the outbound guard (`lib/privacy-guard.mjs`,
   `config/privacy.yml`), which blocks or redacts (`PRIVACY_REDACT=1`) configured values
   in requests career-ops makes itself. Its docs say plainly that it cannot see a CLI
   agent reading files from disk.
   - **Effect on decision 8:** the privacy levels should be built on `config/privacy.yml`
     and `pii-workspace`, not on our own token map. The bridge's job becomes: generate
     `config/privacy.yml` from the vault's identity fields, and keep the restore step
     after the last model step. What upstream lacks and we may still contribute:
     same-length placeholders (so page fill does not change), a token map outside any
     model's reach, and per-CLI read blocks.
   - **C6 changes** (owner, 2026-11-23): we expected #5714 to land, so we no longer
     help with it. Next we study its implementation once released (v1.41+) and offer
     only what complements it: the gaps above.
2. **C2 has a better target than `reply-candidates.json`.** `data/reply-proposals/*.json`
   (#3333, still open; v1 draft in `docs/REPLY_PROPOSALS.md`) is a drop directory for
   status proposals with quoted evidence, accepted by the user in `reply-watch.mjs`,
   which writes through `set-status.mjs` with a replay receipt. That is inbox-sync's
   model exactly. The draft says the format "may change until a real producer writes to
   the directory": inbox-sync can be that first real producer. Constraints:
   `source.kind` must be `gmail`, `account_id` is a SHA-256 of the mailbox address,
   `message_id` is the Gmail message id, `tracker_path` must equal the active tracker.
   Feature PRs to the bundled `gmail` plugin are refused, so an upstream home would be a
   successor plugin `career-ops-plugin-gmail` with `supersedesBundled: true`, or the
   suite simply writes the drop files. **Agreed (2026-11-23):** retarget row 20 and C2
   at `reply-proposals/`, keep `reply-candidates.json` for mail inbox-sync cannot
   classify. The format is a moving target: re-read `docs/REPLY_PROPOSALS.md` and #3333
   before building.
3. **C3 has a natural home.** `data/career-profile.yml` already has
   `review_status: needs_review | verified` per fact, with source quotes, and
   `modes/master-profile.md` builds CVs from selected fact ids. Our `verified` maps
   directly. C3 becomes "add a visibility field (`show | ask | hide`) next to
   `review_status`". It is a data contract change, so issue first and expect the
   maintainer to decide.
4. **Auto-apply must stay out of upstream entirely,** including plugins (no submit hook,
   "out of the core everywhere"). Row 17 is already suite-only; no change, but nothing
   from it can be offered upstream, not even as a plugin.
5. **C7 (weekly plan with `.ics`) and C11 (excitement rating)** are adjacent features:
   expect "plugin first". C11 adds a tracker column, which touches the data contract.
   Consider C7 as our own `career-ops-plugin-...` from the start.
6. **C1 providers:** zero-auth ones (Net-Empregos, IEFP, EURES, Jobicy if public) go
   straight to a PR, each with its test file. Keyed ones (ITJobs.pt, Adzuna) need an
   issue, and may be routed to a plugin. Each source must pass the six-rule Source
   Indexing Policy; `docs/SOURCE_INDEXING_LOG.md` shows how.
7. **Row 12 / 19 (render to the vault):** `career-ops-plugin-obsidian` already mirrors
   the tracker into a vault. Trial it before writing our own render. Lesson: before
   designing any suite piece, search the plugin list for existing work first.
8. **Scoring (C5):** career-ops scores 1-5 holistically, with "no arithmetic formula"
   (`_shared.md`), and the scoring system is maintainer-only. The RFC route is right;
   expect it to land as an option or plugin, not a replacement. RFC #1356 returns 404
   on the issues API; it may be a discussion. Check the link before M6.
9. **Our tooling around agents:** any automated comment we post on someone else's PR
   gets minimized. Upstream comments go out under the owner's name, written or approved
   by the owner.
10. **Ethical-use rule:** below 4.0/5 career-ops recommends against applying. Our
    "unattended" mode rules should respect or at least show this.
