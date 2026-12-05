# Roadmap: move to career-ops, contribute what it lacks, retire job-hunter

Decided by the owner on 2026-11-29. It replaces the migration roadmap of 2026-11-20 to
2026-11-28 (job-hunter's `docs/archive/roadmap-2026-11-28.md`), whose end state was a vault-centred
suite with career-ops underneath. The reasons are in job-hunter's `docs/design/decision.md`, section 0. This file is the
canonical plan; job-hunter's `docs/roadmap.md` only points here.

Checked against career-ops `main` `81582e0c` (2026-11-29); contribution states (sections 4 to 6) updated live on 2026-12-02. career-ops merges dozens of PRs
a day: re-check every "exists upstream" claim before acting on it.

## 1. The decision in one paragraph

career-ops becomes the job-search system. Its data root holds the profile (`cv.md` as the
master CV, `article-digest.md`, `data/career-profile.yml`), the pipeline, the tracker and
the generated CVs. job-hunter and the Obsidian vault are retired and then archived.
job-hunting-suite stays, with a new and small purpose (section 2): the owner's working
folder around career-ops, and a kit friends can copy. A feature career-ops lacks is built
as a PR to career-ops, or as a plugin in the career-ops plugin registry when the core
refuses it. Only what career-ops refuses everywhere, and nothing else, lives in the suite.

## The plan at a glance

Green: career-ops. Yellow: a career-ops plugin. Orange: our contribution (section 6).
Blue: the suite. Purple: job-hunter, until its phase replaces it.

```mermaid
flowchart LR
  you([You])
  subgraph sgSuite["job-hunting-suite"]
    data[("career-data/<br>data root, never in git")]
    plugins["Curated plugin list<br>with free-key steps"]
    guides["Setup guides<br>mail first"]
    auto["Auto-apply, opt-in<br>parity gate"]
  end
  subgraph sgCo["career-ops"]
    intake["intake, expand<br>review gate"]
    cvmd["cv.md, article-digest.md,<br>career-profile.yml"]
    scan["scan.mjs, daily"]
    judge["Evaluate, dashboard"]
    cv["Tailored CV<br>fact gate"]
    apply["apply mode<br>fills, never submits"]
    tracker["Tracker, follow-ups"]
    prep["Interview prep"]
  end
  gmail["gmail, linkedin-alerts"]
  cal["google-calendar,<br>outlook-interviews"]
  p4["P4 inbox mode,<br>P18 ntfy alert"]
  contrib["P1-P3, P6-P16<br>PRs and plugins"]
  jh["job-hunter and vault<br>until phases 2-5"]

  you --> intake --> cvmd --> cv --> apply --> tracker
  cvmd -.-> data
  gmail --> scan --> judge --> cv
  auto -. submit .-> tracker
  p4 --> tracker
  tracker --> prep
  cal --> prep
  plugins -.-> gmail
  plugins -.-> cal
  guides -.-> p4
  contrib -.-> sgCo
  jh -. replaced by .-> scan
  jh -. replaced by .-> p4

  classDef coNode fill:#1e3a2a,stroke:#3fb950,color:#e6edf3
  classDef plugNode fill:#3a3418,stroke:#d4a72c,color:#e6edf3
  classDef conNode fill:#3d2a16,stroke:#f0883e,color:#e6edf3
  classDef suiteNode fill:#16323a,stroke:#39c5cf,color:#e6edf3
  classDef retNode fill:#2d2440,stroke:#a371f7,color:#e6edf3
  class intake,cvmd,scan,judge,cv,apply,tracker,prep coNode
  class gmail,cal plugNode
  class p4,contrib conNode
  class data,plugins,guides,auto suiteNode
  class jh retNode
```

The same plan as an Obsidian canvas exists once in the owner's vault, as a snapshot of
2026-11-29. It is not kept up to date; this file is the source.

## 2. What the suite is for

1. **The working folder.** career-ops as a submodule pinned to a release (or, between releases, the `main`
   commit that merged the owner's newest PR, so friends get those features), and the
   career-ops data root in a folder inside the suite (`career-data/`). That folder is in
   the suite's `.gitignore` and never enters the suite's history; it may be its own
   private git repository for backups and history. The privacy hook and CI keep checking
   every commit.
2. **A curated plugin set.** The career-ops plugins (registry or community) the owner has
   tried and found worth it: one list with what each is for, the verdict, the install
   command and its settings, so a friend gets the same setup in one step. A plugin that
   needs an API key ships with step-by-step instructions to get a free key.
3. **Setup guides career-ops lacks.** First the mail setup: a `+jobs` address, forwarding
   to a separate mailbox the agent reads, Gmail labels, the delete queue and the phone
   alert (today in job-hunter's `docs/email-alerts-setup.md` and
   `docs/design/inbox-sync.md`). A guide that suits every career-ops user is offered
   upstream as a docs PR instead.
4. **Auto-apply, opt-in.** The one piece of code career-ops refuses everywhere (section 8,
   D1).

No bridge, no vault, no scoring, no scanner of its own.

## 3. Rules

1. **Upstream first.** Anything worth keeping is a career-ops PR or a registry plugin; the
   suite holds only section 2.
2. **job-hunter is retired (2026-12-02); nothing runs from it.** It was kept alive until replaced: Its daily research
   and inbox runs are the only things reading job alerts and employer replies until
   phases 2 and 4 replace them, so a bug there that could lose a reply is fixed. Nothing
   else is changed. Once both runs are replaced, the repo is archived and never touched.
3. **Nothing is deleted before it has been carried over and the owner says so.** Before
   any deletion: a dated archive, and a check that each record type is in career-ops.
4. **One source of truth per record type.** During the move that is the career-ops file
   as soon as a phase moves it, never both.
5. **Personal data never touches git history**, in any repo. The data root lives in the
   suite folder but is ignored by it.
6. **Re-check upstream before building and before each PR**, and follow the contribution
   rules: issue first for owner-reviewed paths and new features; bug fixes, docs and
   zero-auth providers go straight to a PR; no force push on an open PR.
7. **Every plugin or provider that needs a key** comes with instructions to get a free
   one, in its README and in the suite's plugin list.

## 4. What career-ops already covers

| Need | job-hunter today | career-ops | Gap |
|---|---|---|---|
| Master CV with everything, tailored by selection | Vault profile notes, rendered by the suite bridge | `cv.md` and `article-digest.md`; `pdf` and `latex` modes select from them | None |
| Imported facts stay unconfirmed until reviewed | `verified: false` | `career-profile.mjs import --review` keeps each fact's source quote and marks it `verified` only after review | None |
| Never invent facts | Skill rules | `verify-cv-facts.mjs` checks a generated CV against `cv.md` and `article-digest.md` | None |
| Hidden facts (`cv_visibility: hide`) | Never exported | `<!-- visibility: hidden -->` in `cv.md` (#8071, ours, merged 2026-12-02) | None once the pin passes v1.41.0 |
| Ask-first facts (`cv_visibility: ask`) | `--approve` in the bridge | `<!-- visibility: ask -->` and `--allow-ask=<id>` (#8071, ours, merged 2026-12-02) | None once the pin passes v1.41.0 |
| Import from a CV, LinkedIn export, diplomas | `profile-import` | `intake` mode, `documents/` folder (`.md`, `.txt`, `.tex`, `.pdf`; not `.docx`) | None |
| Import from GitHub | `profile-import` (GitHub profile) | `expand` mode plus `github-evidence.mjs` (authored PRs and commits, via `gh`); `evidence-freshness.mjs` warns when that scan is old | None |
| Prompt for other AIs (what ChatGPT, Gemini, ... know about you) | `prompts/ai-profile-export.md` | `docs/INTAKE_AI_EXPORT.md` and `documents/ai-export/`, read by `intake` through the review gate (#8069, ours) | None |
| Stars and downloads on the CV, refreshed before sending | `update-metrics.py` | GitHub stars are read by `github-evidence.mjs`, but nothing refreshes a number already written in `cv.md` | P3 approved, awaiting merge: `cv-metrics.mjs` (#8080: GitHub, npm, PyPI, crates.io, Docker Hub; not Google Play) |
| Find the CV sent to a company | Open the Application folder in the vault | `node find.mjs <company>` gives the tracker row, report and PDF of every CV career-ops generated (`data/pdf-index.tsv`); the dashboard | None: `attach-pdf.mjs` (#8066, ours, merged) |
| Daily scan, sources, dedupe | `research-scan.py`, timer | `scan.mjs`, `portals.yml`, scheduled scans (`docs/AUTOMATION.md`) | Sources: section 5 |
| Job alert emails into the pipeline | `research-add.py` | `gmail` plugin (leads from a label, DMARC-checked); LinkedIn alert mail drop (`lib/linkedin-mail-drop.mjs`); `linkedin-alerts` registry plugin | Check the alert senders the owner gets (phase 2) |
| Mail setup (forwarding, agent mailbox, labels) | job-hunter's `docs/email-alerts-setup.md` | The `gmail` plugin documents only its OAuth setup | Guide: suite section 2.3, or P16 |
| Replies from employers update the status | `inbox-sync` (daily, Gmail labels, report, phone alert) | Reads `data/reply-proposals/*.json` (`docs/REPLY_PROPOSALS.md`, v1 draft), but ships no producer Issue drafted 2026-12-01 (inbox mode: classify with the agent, decide in code, reply proposals, to-dos in `agent-inbox`, gestures, undo); build after the maintainers answer the two scope questions, in the suite meanwhile |
| Rating postings | Per-criterion ratings, `score.py` | Holistic evaluation (0-5); RFC #1356 proposes facts-first scoring | P6 (RFC) |
| Application tracker | `Applications/` notes, `applications.py` | `data/applications.md`, `status-log.tsv`, `followup-cadence.mjs`; `import-tracker.mjs` imports a CSV | None |
| Filling application forms | `apply-fill.py`: code fills from stored answers and can submit | `apply` mode: fills in a Playwright browser it launches, never submits | Submit: suite (D1); code-only answers: P8 |
| Interview prep | Not built (research only) | `interview-prep` (company intelligence), `interview/plan` (time-blocked plan from the posting and the date), `interview/practice`, `interview/debrief`, story bank; `google-calendar` and `outlook-interviews` registry plugins read interview dates | Plan into the calendar: `plan-ics.mjs` (#8076, ours, merged). Coding and system-design drills: P15 |
| Privacy (placeholders instead of personal data) | Designed, not built (job-hunter's `docs/privacy-mode.md`) | `pii-workspace.mjs` (#5714, merged 2026-11-20) | Compare first: P7 |
| Dashboard | `Home.md` in Obsidian | Dashboard and web UI | None (Obsidian is dropped) |

## 5. Job sources: what is still missing upstream

From job-hunter's `sources/catalogue.json` (19 sources) and this repo's
`docs/sources-inventory.md`:

| Source | State |
|---|---|
| Landing.jobs, ITJobs.pt, Jobindex, The Hub, Arbeitnow, Himalayas, Remotive, RemoteOK, Jobicy, Arbeitsagentur, JobTech (`platsbanken`), Welcome to the Jungle (`wttj`), DEVITjobs family | **In career-ops.** ITJobs.pt (#7687), Jobindex (#7768) and DEVITjobs (#7685) are ours |
| Company boards on ATSes (our watch list) | career-ops providers plus the employer registry; 9 Portuguese boards are ours (**#8032**, merged 2026-11-30) |
| Net-Empregos (PT) | **In career-ops** (#7828, ours, merged 2026-11-30); proposal #7827 stays open until the maintainers' operator check |
| Adzuna (AT, BE, CH, DE, ES, FR, GB, IT, NL, PL) | **Missing.** P5, as a community plugin (it cannot be in core or the registry). No Portuguese market, so low value for the owner; job-hunter never ran it (no key, no PT) |
| Le Forem (BE, Wallonia) | Missing. Needs a free key since its anonymous quota ran out (2026-11-23). Low value for the owner's home-city-first search; same route as Adzuna if wanted |
| freehire | Leave to its operator (plugin registration #5286, open). Installed locally 2026-12-02 and off: its API now sends `url: ""`, so the plugin keeps no jobs; issue drafted for the operator |
| Alerta Emprego (PT), Tecnoempleo (ES) | Waiting on their operators (emails drafted in the vault's `.job-hunter/autorun/drafts/`) |
| LinkedIn, Glassdoor, EURAXESS | Not providers by design (login, terms, no feed). LinkedIn reaches career-ops through alert emails |

## 6. Contributions to career-ops

Each one needs its own upstream re-check first. "Issue" means open an issue before code.

| # | Contribution | Route | Size | State |
|---|---|---|---|---|
| P0 | Fixes and sources. Merged: #7687 ITJobs, #7685 DEVITjobs, #7765 Lever salary, #7768 Jobindex, #7828 Net-Empregos, #8027 Rippling URLs, #8029 LaTeX without experience, #8030 fact gate and the skills block, #8032 employer registry. Proposals #7677 (Jobindex) and #7827 (Net-Empregos) wait on the maintainers' operator check | Answer review points in one sitting | - | Done; proposals open |
| P1 | **Fact visibility:** mark a fact in `cv.md` / `career-profile.yml` as hidden (never in a CV) or ask-first (needs an OK per application), enforced by the CV tools and `verify-cv-facts.mjs`, not only by the agent | Issue #8070, PR #8071 | M | Merged 2026-12-02 |
| P2 | **Export prompt for other AIs:** a prompt the user pastes into ChatGPT, Gemini or Claude.ai, and an `intake` source kind for its answer, imported unverified through the existing review gate. job-hunter's `prompts/ai-profile-export.md` is the starting text | Issue #8068, PR #8069 | S | Merged 2026-11-30 |
| P3 | **Live metrics:** refresh numbers already in `cv.md` (GitHub stars; store downloads from Google Play, npm, PyPI and similar), rounded down, before a CV is sent; reuse `evidence-freshness.mjs`'s opt-in pattern | Issue #8079, PR #8080 (`cv-metrics.mjs`; Google Play not covered) | M | Approved, awaiting merge |
| P4 | **Inbox mode** (decided 2026-12-01): port inbox-sync's organization, tracking and to-dos as a career-ops **mode**, not a plugin, because sorting needs a model and plugins are plain code. It reads the agent mailbox through the Gmail API (`gmail.modify`, never `send`), labels and archives, reads the owner's gestures (archive = handled, star = help me), queues deletions for an OK, writes outcomes as reply proposals (`data/reply-proposals/`, confirmed in `reply-watch.mjs`), and writes the day's to-dos (starred, deadlines, open offers, "interview passed, any news?") with asks into `data/agent-inbox.md`; follow-up timing stays with `followup-cadence.mjs`. Works with any agent CLI. Threat model from job-hunter's `docs/design/inbox-sync.md`: mail is untrusted, never sends, never deletes without an OK, never passes mail text to a step that runs commands. Agree the split with the registry `gmail` plugin's reply rules | Issue #8242, PR #8303: the `mailbox` mode (`inbox` was taken by agent-inbox). No Gmail keys in core (core is zero-keys, #1583): the agent's own Gmail connector reads and labels, `mailbox.mjs` decides | L | In review: CodeRabbit round 1 fixed 2026-12-02 |
| P5 | **Dropped 2026-11-30** (no Portuguese market). Was: **Adzuna** as a community plugin in its own repository (`provider` hook, `requiredEnv` for the user's own free key), on the suite's plugin list with key instructions (rule 7). It cannot be in core or the registry: career-ops retired TheirStack, a keyed cross-source feed with a free tier, under rule 1 (candidates never pay) and rule 5 (aggregation belongs to the project) (`docs/SOURCE_INDEXING_LOG.md`). Adzuna's terms (checked 2026-11-29) allow personal job search; the free key is meant for evaluating the API, with paid plans for higher volumes; every listing shown must be labelled "Adzuna" with a link to Adzuna | Own repo, no issue needed | S | Not started |
| P6 | **Facts-first scoring:** per-criterion ratings with quotes, total computed in code, unknowns become questions for the employer; our rater fixtures | RFC discussion #1356 (comment drafted in the vault's autorun drafts) | M | Draft |
| P7 | **Privacy:** study `pii-workspace.mjs` and contribute only what it lacks from job-hunter's `docs/privacy-mode.md` (same-length placeholders, a token map no model task can read, stored form answers that never reach a model) | Issue #8317, branch `feat/pii-workspace-files` | M | Built 2026-12-02: every profile file, `PII_TOKEN_MAP` outside the data root, `status` lists readable values; PR ready to open |
| P8 | **Code-only form answers:** let `apply` fill fields from stored answers with code, so personal answers never reach the model | Issue; depends on P7 | M | Issue drafted 2026-12-02 (`fill-form.mjs`, `data/form-answers.md`; today's flow in upstream `docs/APPLY_AUTOFILL.md` has the model type every value). Post after #8317; the suite's `bin/apply` is the reference |
| P9 | Page-fill check for one-page CVs | Issue #8077, PR #8078 | S | Merged 2026-12-01 |
| P10 | Company signals (legal entity, status, funding from public registers, exact match only) | Issue; compare `company-funded.mjs`, `company-history.mjs` | M | Not started |
| P11 | Learning from decisions (weight and gate suggestions from outcomes) | After P6 | S-M | Not started |
| P12 | Bugs found while moving over (so far #7765, #8027, #8029, #8030; 2026-12-01: the bundled `gmail` plugin decodes Gmail's already-decoded parts again and breaks every Indeed `jk`, #8230, merged 2026-12-02; skill-gap #8311, #8312, liveness #8314; `attach-pdf` same-company same-day collision, branch `fix/attach-pdf-same-day-roles`) | PR | S | Ongoing |
| P13 | **CVs made elsewhere:** add a PDF made outside career-ops (before finding it, or by hand) to a tracker row, so `find.mjs` and the dashboard list it like a generated one (`data/pdf-index.tsv`, `check-output-names.mjs`) | Issue #8065, PR #8066 (`attach-pdf.mjs`) | S | Merged 2026-12-01 |
| P14 | **Prep plan into the calendar:** `interview/plan` also writes its time blocks as an `.ics` file | Issue #8074, PR #8076 (`plan-ics.mjs`) | S | Merged 2026-12-01 |
| P15 | **Coding and system-design drills** linked to the target interview, with spaced review: contribute to slothprep (MIT, reads career-ops' interview files), not career-ops, whose core keeps practice apps out | slothprep issue | M | Not started |
| P16 | **Mail setup guide**, if the maintainers want it upstream; otherwise it stays in the suite (section 2.3) | Docs PR | S | Issue drafted 2026-12-02 (`docs/MAIL_SETUP.md`), to post after #8303 |
| P17 | **Alert emails with titles:** read title, company, place and the job link per job from Indeed (and LinkedIn) alert emails; today the `gmail` plugin gives them no title, so the title filter drops them all | Issue on the registry `gmail` plugin, or its own plugin | S | Built 2026-12-01: `career-ops-plugin-job-alerts` (Indeed + LinkedIn, per-job titles, DMARC for the sender's own domain, 18 tests, registry audit clean); in daily use. Public repo; issue #8237, registry PR #8238 (review points answered 2026-12-02) |
| P18 | **ntfy notify plugin:** a `notify` hook that sends a phone alert through ntfy with counts only (no names or content) and a link to the day's report; topic in `.env`, no key, no model | Registry plugin (own repo) | S | Built 2026-12-01: `career-ops-plugin-ntfy` (7 tests, audit clean, live send checked); in use. Public repo; issue #8239, registry PR #8240 (review points answered 2026-12-02) |

Dropped: the Obsidian export plugin issue (no Obsidian), the weekly plan skill and the
"broaden" trigger (no evidence the owner needs them now), the suite bridge and its `ats`
HTML template pack (removed from the suite 2026-12-02). `bin/shadow-run` is used once more in phase 2, then
removed.

## 7. Phases

### Phase 1. Profile and data root (done 2026-12-01)

1. **Move the data root into the suite.** It is `<vault>/.career-ops` today, so deleting
   the vault would delete it. Move it to `<suite>/career-data/`, add that folder to the
   suite's `.gitignore` first, and point `CAREER_OPS_ROOT` at it. Optionally make
   `career-data/` its own private git repository. job-hunter's runs keep reading the vault
   until phase 5.
2. The suite bridge has written the profile into the data root (`bin/bridge-export`,
   2026-11-28, `--check` passing): `cv.md`, `article-digest.md`, `config/profile.yml`,
   `modes/_profile.md` and `data/career-profile.yml` hold every fact the owner allowed.
   From now on, edit those files only. The vault profile notes are frozen.
3. Hidden facts (`cv_visibility: hide`) stay out of the data root completely until P1
   (#8071) is merged; then they can go into `cv.md` under `<!-- visibility: hidden -->`.
4. Ask-first facts (`cv_visibility: ask`, 5 notes) were not exported, since none had an
   OK. List them for the owner; for each one kept, add it to `cv.md` and a house rule to
   `modes/_custom.md` ("ask before using X"). Once P1 is merged, replace each house rule
   with `<!-- visibility: ask -->`.
5. Metrics: refresh stars and downloads by hand before sending a CV until P3 (#8080) is
   merged; then mark them for `cv-metrics.mjs`. Google Play downloads stay manual.
6. Section order for a student CV (education and projects before experience): a house
   rule in `modes/_custom.md`, which the `pdf` mode reads for section-order preferences.

Done when: a CV for one real posting, built only from career-ops files, passes
`verify-cv-facts.mjs` and the owner judges it at least as good as job-hunter's; `git
status` in the suite shows nothing under `career-data/`.

**Done 2026-12-01.** The test CV (a real DevSecOps posting, built from the saved
posting text because the ad had closed) passed the fact gate on one page, and the owner
judged it at least as good as job-hunter's. Found on the way, all fixed in `career-data/`:

- The bridge exported only each note's highlights, not its description, so `cv.md`
  never said what four of the projects are. The descriptions are
  now in `article-digest.md` ("What it is") and as first bullets in `cv.md`; some bullets
  were notes to self and were removed.
- Every exported file still said "edit the vault and re-export". They now say they are
  the source.
- `cv.md`'s section order now matches `modes/_custom.md`, so `--allow-reorder` is not
  needed. Activities (a student security team) render in the `experience[]` slot under the
  label "Activities".
- New CV rules in `modes/_custom.md`: security projects first for security roles, lean
  skills, no Core Competencies, no coined phrases, work authorization in the header,
  which links a project may show, confirmed roles, fit to one page without dropping
  education, and the summary names the target role.
- Figures were written in five files (`cv.md`, `article-digest.md`,
  `config/profile.yml`, `config/cv-facts.json`, `modes/_brief.md`); a refresh has to
  update all of them until P3 lands.

Possible P12 bugs, to re-check upstream first: `jd-skill-gap` finds no requirements in a
Portuguese posting (heading "Perfil"); the job-title and structure checks are skipped
when `cv.md` has no `## Experience` section; the liveness check needs the page text,
not the HTTP status (itjobs.pt answers 200 for a closed ad).

### Phase 2. Job search in career-ops

1. Move the sources: `portals.yml` with the owner's searches, the boards from job-hunter's
   watch list (most are in the employer registry), home city first.
2. Schedule `scan.mjs` daily (`docs/AUTOMATION.md`).
3. Job alert emails through the `gmail` plugin (it needs a Google OAuth client and a
   refresh token in `.env`), the LinkedIn mail drop or the `linkedin-alerts` plugin;
   check that they read every alert sender job-hunter's `research-add.py` handled.
4. Compare one week of both systems with `bin/shadow-run` (no LLM): every
   posting job-hunter finds, career-ops finds too, or its source is on section 5's list.
5. Import the open or shortlisted Position notes into the pipeline; the rest stay in the
   archive.
6. Start the suite's plugin list (section 2.2) with the plugins used so far.
7. Then stop job-hunter's research timer (job-hunter's `scripts/install-schedule.sh`).

Done when: a week of daily career-ops scans with nothing found only by job-hunter.

**Progress (2026-12-01).** Steps 1, 2 and 6 done. The pin is v1.41.0 (it has the ITJobs,
Jobindex and Net-Empregos providers). `portals.yml` carries job-hunter's searches, the PT
employer boards and a location filter for the home city, the second city and EU-remote roles; the watch list was
empty. A systemd user timer runs `scan.mjs` daily at 09:00, next to job-hunter's run;
the first run added 258 offers. Step 3 done the same day: the owner's Google OAuth client and
`bin/gmail-token`, then the `job-alerts` plugin (P17) on the daily timer after the scan. Found on the way:
- The alerts in the last 30 days came from Indeed (50) and LinkedIn (3). The bundled
  `gmail` plugin works (token, DMARC on forwarded mail) but names leads from the subject;
  these subjects give "Job lead (email)", which the title filter drops, so the alerts
  give no leads at all; P17 replaced it the same day. job-hunter's research run keeps reading alerts too until the shadow week ends.
- The registry's maintained `gmail` plugin (luochen211, v1.2.0) already writes reply
  proposals from employer replies with English and Chinese rules: P4 option c exists
  upstream. P4 can add to it (Portuguese and Danish phrases) instead of a new plugin.

**Done 2026-12-02 (cut over early, owner's call).** One last `bin/shadow-run`: every
source job-hunter read is in career-ops' daily scan except **freehire** (488 titles,
many home-city security roles). It is an aggregator, so not a core provider; its operator's
plugin (#5286) is the route, on the plugin list once it can be installed. The 41
best-scored open Position notes (job-hunter fit 78+/100, with a link) were carried into
`data/pipeline.md`; the rest stay in the archive. job-hunter's research timer is off;
`bin/install-schedule` runs the scan and the alerts. `bin/shadow-run` was removed.

### Phase 3. Applications into career-ops

1. Export the 56 Application notes to CSV (company, role, date applied, status, posting
   URL, the columns `import-tracker.mjs` reads) and bring them in with it.
2. Copy each sent CV into `output/` under career-ops' file naming
   (`{NNN}-{company-slug}-cv-{candidate-slug}-{YYYY-MM-DD}.pdf`, `DATA_CONTRACT.md`), with
   the tracker number the import gave it. Until P13 (#8066) is merged they are found by
   file name; then `attach-pdf.mjs` indexes each one, and `attach-pdf.mjs --missing` lists
   the rows still without a CV.
3. Check the statuses and dates against job-hunter's `scripts/applications.py` table.
4. Apply with career-ops' `apply` mode; the suite's submit step (D1) comes later.

Done when: every application is in the tracker with the same status and date, and the
CV sent for each is in `output/` under its tracker number.

**Done 2026-12-02.** 57 Application notes: 56 imported with `import-tracker.mjs` (after
`merge-tracker.mjs --backfill-urls`, so the posting links are kept), the Olisipo one
matched tracker #2 and was set to Applied. Statuses match `applications.py` (24 applied,
8 rejected, 3 interviewing; withdrawn became Discarded, drafts Evaluated). The 55 sent
CVs are in `output/` under their tracker numbers; `attach-pdf.mjs` indexes them once a
release has it.

### Phase 4. Mail

Goal: everything inbox-sync does today (sorting and labels, tracking from replies, the
day's to-dos, the phone alert) running on career-ops. Decided 2026-12-01.

1. The mail setup guide (section 2.3): first version done ([mail-setup.md](mail-setup.md)).
2. P18, the ntfy notify plugin: done 2026-12-01.
3. P17, alert emails with titles, so job alerts leave job-hunter (closes phase 2 step 3):
   done 2026-12-01.
4. P4: issue #8242 and PR #8303, the `mailbox` mode (in review). The agent's Gmail
   connector reads and labels the agent mailbox; no new token. Until it is in a release,
   the shadow week runs it from the PR branch's worktree with `CAREER_OPS_ROOT` set.
5. Shadow week: inbox-sync and the `mailbox` mode both run (the mode only proposes, no labels);
   compare their sorting of the same mail.
6. Then stop job-hunter's inbox timer. Until then inbox-sync stays on, and its outcomes
   are entered into the career-ops tracker with `set-status.mjs`.

Done when: a week of the inbox mode sorts the mail as inbox-sync did, a reply reaches the
career-ops tracker, and the to-dos and the phone alert arrive, all without job-hunter.

**Cut over 2026-12-02 (owner's call, no shadow week).** `bin/mailbox-run` runs the
`mailbox` mode from the PR #8303 branch (`mailbox_checkout:` in the suite config) daily
at 09:10 with a standing yes to label changes only; first run sorted 16 threads and sent
the ntfy alert. job-hunter's inbox timer is off. Found on the first run: the reader
model returned `null` fields and a fenced array once (the runner's reader prompt now
forbids both; `mailbox.mjs` could also accept them, a possible follow-up on #8303), and
a forwarded rejection matched no tracker row (to check).

### Phase 5. Retire job-hunter and the vault

1. Archive: a dated `.tgz` of the vault and `.job-hunter/` state, and a git tag on
   job-hunter.
2. Check each record type against its career-ops home (sections 4 and 7), and that the
   data root is in `<suite>/career-data/`.
3. With the owner's OK: delete the vault, archive the job-hunter repo on GitHub
   (read-only), and remove its systemd timers.

Done when: nothing runs from job-hunter and the owner has signed off on the deletion.

**2026-12-02:** vault archive made (in `career-data/backups/`, every
file checked), job-hunter tagged `retired-2026-12-02`, the PR drafts copied to
`career-data/drafts/`, suite config cleaned. Waiting on the owner's OK for step 3.

### Phase 6. Auto-apply in the suite (D1)

1. Port the submit step from job-hunter's `apply-fill.py` and `applylib.py` into the suite,
   off by default; it reads career-ops' reports and PDF index and records each sent
   application with `set-status.mjs`.
2. **Parity gate before it ships:** run it and career-ops' `apply` on the same set of real
   forms (several ATSes). It must fill at least as many fields correctly, skip nothing
   `apply` fills, and stop on anything it cannot answer. If it is not at least as good,
   it does not ship.
3. Code-only filling from stored answers goes upstream as P8; the suite keeps only what
   career-ops refuses: the submit.

Done when: the parity gate passes and three real applications are sent end to end and
recorded in the tracker.

Progress (2026-12-02): step 1 done. `bin/apply` with `scripts/applylib.py` (the
decisions unchanged from job-hunter) reads tracker rows in state Evaluated, takes the
CV only from the PDF cell or `data/pdf-index.tsv` (kind `cv`), and records a confirmed
send with `set-status.mjs --row N applied --expect-status evaluated`. `--submit` needs
`auto_apply: true` in the suite config. Guide: `docs/setup/10-auto-apply.md`. Tests: 30
unit tests, 13 browser tests on local pages against a throwaway data root. A read-only
scan of real rows found one flaw inherited from job-hunter: Greenhouse's hidden
react-select inputs were read as fields. Fixed, with a test. Next: the parity gate
(step 2).

## 8. Owner decisions

Decided on 2026-11-29:

- career-ops is the job-search system; job-hunter and the vault are retired, then
  archived (section 1). The vault is not kept, not even as a viewer.
- The suite stays as the working folder, curated plugin set, setup guides and opt-in
  auto-apply (section 2). Personal data never touches git history.
- Missing features go upstream (section 6), not into the suite.
- Hidden facts stay out of career-ops until P1 is built; ask-first facts are kept with a
  house rule each.
- **D1. Auto-submit** lives in the suite, opt-in and off by default, only if it passes the
  parity gate against career-ops' `apply` (phase 6).
- Keyed plugins ship key instructions (rule 7). Adzuna (P5) was dropped on 2026-11-30:
  it has no Portuguese market.

Open:

- **D2. When to delete the vault.** After phase 5's checks; the archive stays.

Later, only if it proves worth it (not on the path to the shareable suite):

- **L1. Antigravity for unattended runs** (2026-12-01). Run the evaluation step after the
  daily `scan.mjs` with `agy -p` to use the owner's Antigravity quota. Check first: `agy`
  has no per-tool allowlist (only `--dangerously-skip-permissions`, `--mode`, `--sandbox`,
  `--settings`), and these runs read untrusted postings and mail; Gmail access needs its
  own MCP server or the `gmail` plugin; it may not read `.claude/skills/`.

Superseded: the 2026-11-20 decisions on one vault with no seam, the vault as canonical
profile store, the suite bridge, and the suite's own apps (job-hunter's archived roadmap, section 7).
