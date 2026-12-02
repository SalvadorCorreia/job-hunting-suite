# Job Hunting Suite: architecture

> **Superseded (2026-11-29).** The suite keeps a much smaller role (README; `docs/roadmap.md`, section 2). This vault-centred architecture is history.

Status: confirmed by the owner, 2026-11-22. The same picture
as an Obsidian canvas: `docs/design/suite-architecture.canvas`. Both are drawn as lanes,
one per workflow, read left to right. Colour shows who owns each part.

| Colour | Owner | Lives in |
|---|---|---|
| Cyan | Suite code | the `job-hunting-suite` repo |
| Green | career-ops | a submodule pinned to an upstream version |
| Yellow | career-ops plugin | installed through career-ops' plugin registry |
| Orange | Trial | tried during M1-M6, then adopted or dropped |
| Purple | Vault (optional) | notes you read; hidden folders hold machine files |
| Red | Private data, rules | data no model reads; rules and decisions |
| Grey | Outside, or you | services we connect to; steps you take |

## 1. Lanes

```mermaid
flowchart TB
  classDef suite fill:#00bfbc33,stroke:#00bfbc
  classDef co fill:#08b94e33,stroke:#08b94e
  classDef plug fill:#e0ac0033,stroke:#e0ac00
  classDef trial fill:#ec750033,stroke:#ec7500
  classDef vault fill:#7852ee33,stroke:#7852ee
  classDef priv fill:#e9314733,stroke:#e93147
  classDef out fill:#88888822,stroke:#888

  subgraph L1["Lane 1: Profile"]
    direction LR
    p1([You]):::out --> p2[Profile skills]:::suite --> p3[Profile, Skills,<br/>Projects, Scoring]:::vault --> p4[Metrics refresh]:::suite --> p5[Bridge: export<br/>hide never, ask after OK,<br/>placeholders at your level]:::suite --> p6[.career-ops<br/>profile files]:::vault
  end

  subgraph L2["Lane 2: Find and judge, daily"]
    direction LR
    f1[Job boards,<br/>ATS APIs]:::out --> f3[Scan]:::co
    f2[Job alert emails]:::out --> f2b[Alert ingest]:::plug --> f3
    f3 --> f4[Triage and evaluate]:::co --> f5[Per-criterion scorer]:::suite --> f6[Company signals]:::suite --> f7[Bridge: render]:::suite --> f8[Positions, Companies,<br/>digest]:::vault
  end

  subgraph L3["Lane 3: Apply"]
    direction LR
    a1([You: pick or<br/>approve a batch]):::out --> a2[Tailored CV]:::co --> a3[Auto-apply<br/>review each / batch / unattended]:::suite --> a4[Application form]:::out --> a5[Tracker]:::co
    a6[Identity record]:::priv -- code only --> a3
    a7[FormFilla,<br/>prepare-application]:::trial -. reused .-> a3
    a8[Letters and outreach]:::co
  end

  subgraph L4["Lane 4: Track replies, daily"]
    direction LR
    t1[Automation mailbox]:::out -- read only --> t2[inbox-sync]:::suite --> t3[reply-candidates.json]:::vault --> t4[reply-watch, tracker]:::co --> t5[Bridge: render]:::suite --> t6[Applications]:::vault
    t2 --> t7[Daily report, ntfy]:::suite -- counts --> t8([Your phone]):::out
  end

  subgraph L5["Lane 5: Interviews"]
    direction LR
    i1[Tracker]:::co --> i2[Interview prep]:::co --> i3[Bridge: render]:::suite --> i4[Interviews]:::vault
    i2 -- session files --> i5[slothprep]:::trial
    i6[Hosted practice]:::out
  end

  subgraph L6["Lane 6: Review, weekly"]
    direction LR
    r1[Tracker, status log]:::co --> r2[decisions.py]:::suite --> r4[Weekly plan and review]:::vault
    r1 --> r3[calibrate, retro, patterns]:::co --> r4
  end

  L1 ~~~ L2 ~~~ L3 ~~~ L4 ~~~ L5 ~~~ L6
```

Lane notes:
1. **Profile.** The vault is optional: without it, the profile lives in career-ops' own
   files and the bridge's export and render are off. Each user picks a privacy level when
   the profile is created. `onboard` creates the vault, if wanted,
   and the career-ops data folder. The
   export never writes `hide` facts and writes `ask` facts only after your OK (C3
   upstream).
2. **Find and judge.**
   - career-ops scans with dedupe, liveness and certain filters (C1 adds Portuguese and
     EU sources).
   - Its triage and evaluation treat posting text as untrusted and include salary
     benchmarks.
   - Our scorer rates your own criteria with quotes. `score.py` adds them up, and
     unknowns become questions for the employer (C5 upstream).
3. **Apply.**
   - career-ops builds the CV: `latex` mode with our one-page `ats` template, the fact
     gate and the ATS check (C4 adds a page-fill check).
   - Auto-apply is our code in all three modes. In "review each" (the default) you check
     the filled form and press Submit.
   - career-ops' own `apply` mode is not used for filling, because its agent reads
     identity data from `profile.yml`.
   - Auto-apply first runs career-ops' checks (live link, duplicate channel, blacklist).
     It pauses and asks you on a captcha or an unknown question. Afterwards it records
     the status and the answers in career-ops.
4. **Track.** `inbox-sync`'s reader has no write tools. It proposes changes, you confirm
   each one in `reply-watch`, and `Applications` notes are rewritten from the tracker
   (C2 upstream).
5. **Prepare.** career-ops interview prep: a brief per company, a plan, an AI mock, a
   story bank, debriefs and invites. slothprep is a trial for coding drills (C8).
6. **Review.** A weekly template now. Later, C7 with a calendar plugin, C10 (broaden to
   adjacent roles) and C11 (excitement rating).

## 2. Where it lives, and the rules

- **job-hunting-suite repo:** bridge, profile skills, scorer, company signals, auto-apply,
  `inbox-sync`, timers, docs and tests.
- **Submodules:** career-ops at a pinned upstream version; adopted trials join later.
- **Plugins:** installed by career-ops' plugin registry, not as submodules.
- **CI:** tries each submodule update offline:
  - install;
  - contract tests;
  - end to end on a fake vault with simulated positions;
  - a personal-data check.

  A failing update keeps the pin and opens an issue. That issue is work: the suite is
  fixed to run on the newest career-ops, normally within a week, and new upstream
  features are adopted (retiring suite code they replace).
- **Privacy rule:** model providers see only what code builds for the task. They never see
  the identity record, and `hide` facts never leave the vault.
- **Your GitHub forks:** only to send PRs upstream (C1-C11).
- **Friends:** setup guide, career-ops Cowork plugin, hosted tools (Welcome to the Jungle,
  CDDQ, O*NET).
- **How you use it:**
  - Obsidian for the vault;
  - any agent CLI (Claude Code, Codex, Gemini CLI) for skills;
  - the career-ops web UI or dashboard;
  - your phone for alerts.

## 3. Every feature and its owner

"Now" is where it runs today, in the owner's earlier pipeline, which the suite replaces
piece by piece.

| Feature | Owner | Lane | Now |
|---|---|---|---|
| Vault, schema, notes (optional) | vault | all | same |
| Onboarding, data root | suite | 1 | `onboard` |
| Profile import, interview, values interview | suite | 1 | same skills |
| Facts with `verified`, `hide`, `ask` | suite bridge; C3 | 1 | `tailor-cv` |
| Live project metrics | suite | 1 | `update-metrics.py` |
| Scan, dedupe, liveness, filters | career-ops | 2 | `research-scan.py` |
| Missing sources (ITJobs.pt, Adzuna EU, EURES, ...) | career-ops via C1 | 2 | `jobsearch/` |
| Job alert emails | plugin (trial of two), `research-add` until then | 2 | `research-add.py` |
| Triage, evaluation, injection guard | career-ops | 2 | raters, vendored guard |
| Salary benchmarks | career-ops | 2 | `facts.py`, benchmark note |
| Per-criterion scoring | suite for now, offered upstream (C5) | 2 | `score.py` |
| Company signals | suite for now, offered upstream (C12) | 2 | `company-signals.py` |
| Digest, Position and Company notes | suite bridge | 2 | `research-write.py` |
| Research history | vault, read-only | 2 | same |
| Tailored one-page CV, fact gate, ATS check | career-ops with our template; C4 | 3 | `tailor-cv`, `ats-check.py` |
| Apply link check | career-ops | 2, 3 | `apply-check.py` |
| Auto-apply, three modes | suite | 3 | `apply-fill.py` |
| Standing answers, never-fill choices | vault identity record | 3 | `Application answers` |
| Cover letters, emails, referral asks | career-ops | 3 | none |
| Tracker, status log, follow-ups | career-ops | 3, 4 | `applications.py` |
| Email sorting, report, phone alert | suite `inbox-sync`; C2 | 4 | same |
| Application notes | suite bridge | 4 | vault notes |
| Interview brief, plan, mock, story bank | career-ops | 5 | none |
| Coding drills, spaced review | slothprep trial; C8 | 5 | none |
| Human mocks | hosted | 5 | none |
| Learning from decisions | suite for now, offered upstream (C13) | 6 | `decisions.py` |
| Calibration, retro, patterns | career-ops | 6 | none |
| Weekly plan and review | vault template; C7 | 6 | none |
| Broaden, excitement rating | C10, C11 | 6 | none |
| Scheduled runs | suite timers | 2, 4 | systemd timers |
| Integration tests, update gate | suite CI | where it lives | `tests/` |
| Privacy levels, placeholders, minimal data per task | rule; C6; privacy-mode design (to be ported) | 1, where it lives | design only |
| Path for friends | guide, Cowork plugin, hosted | where it lives | none |

Not planned: free text as editable fields, proof of skill as software, wellbeing as a
feature (it is a design rule).

## 4. Decided in review (2026-11-22)

1. **Identity placeholders, a privacy setting (off by default).** The bridge writes
   placeholders of the same length as the real name and contact details into the
   career-ops profile, so layout and page fill do not change. Models only ever see the
   placeholders. Code swaps in the real values after the last step a model touches (for
   the CV, between the model's JSON and the render). Design reference:
   the privacy-mode design, to be ported into this repo.
3. **The vault is optional**, **privacy levels are per user** (the MVP follows the owner),
   and **the scorer, company signals and learning from decisions go upstream first**:
   recorded in the migration roadmap.
4. **Alert emails:** keep `research-add` for now. Revisit the career-ops `gmail` and
   `linkedin-alerts` plugins later.
