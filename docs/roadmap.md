# Roadmap: a starter kit for career-ops

Decided by the owner on 2026-12-07. It replaces the plan of 2026-11-29 ("move to
career-ops, contribute what it lacks, retire job-hunter"), whose phases 1 to 4 are done.
That plan is in git history (`git show 12e6345:docs/roadmap.md`); section 4 keeps what
is still open from it. This file is the canonical plan.

career-ops merges dozens of PRs a day: re-check every "exists upstream" claim before
acting on it.

## 1. The decision in one paragraph

job-hunting-suite is a **starter kit** for career-ops, not a place to live. A friend
installs career-ops themselves, the way career-ops documents it, and keeps only that
install and their data. The kit gets them there quickly: what to gather, a setup path in
order, the plugins worth having, and a set of **extras** they or their agent can turn on
and off, each with exact on and off steps. The owner uses the kit the same way: as the
setup phase, after which daily work happens in career-ops itself. Once the owner uses
the result every day, the kit's onboarding additions are written up and the ones that
suit every career-ops user are proposed to career-ops (phase K6).

## 2. What the kit holds

1. **The setup path** (`docs/setup/`): install career-ops, gather your material, build
   the profile, searches, daily runs, mail, then the everyday modes. Each guide says how
   long it takes and what you have at the end, and links career-ops' own docs instead of
   repeating them.
2. **Plugin suggestions** (`docs/plugins.md`): every plugin in career-ops' registry
   and bundled set, each with what it does, who it suits and why, when to skip it,
   keys and free tiers, what it sends out, and the owner's experience where there is
   one. Suggestions only: the kit and its agent guide never install a plugin without
   the user's yes.
3. **Extras** (`docs/extras.md`): optional features career-ops does not ship, each with
   what it does, what it costs, what it can do wrong, and how to turn it on and off. A
   user's agent can follow them (`docs/agent-guide.md`). Today: the Linux timers, the
   weekly prune, daily evaluations, the mail sorting runner and auto-apply.
4. **Notes for career-ops** (`docs/onboarding-findings.md`): what the kit adds to
   career-ops' onboarding and what would fit upstream. It becomes the write-up of
   phase K6.

The kit's tools work with any career-ops install: `bin/career-ops-dir` finds the
checkout (`career_ops:` in the kit config), `bin/data-root` finds the data the same way
career-ops does. The `vendor/career-ops` submodule is the version the kit is tested with
(CI and the daily `update-career-ops` PR); nobody has to run career-ops from it.

The kit never holds: a scanner, scoring, a tracker, a profile store or anything else
career-ops does; personal data; copies of career-ops files.

## 3. Rules

1. **Upstream first.** A feature career-ops lacks is a career-ops PR or a registry
   plugin. The kit holds only section 2. An extra that career-ops would take moves
   upstream and leaves the kit.
2. **The kit is disposable.** A friend who uses no extra can delete it and lose nothing.
   Guides 2 to 9 use career-ops' own commands, run in the career-ops folder; kit commands
   appear only in extras and in the kit's own setup helpers.
3. **Every extra can be turned off** with one documented step that leaves nothing
   running and nothing in the data that career-ops does not understand.
4. **Opt-in for anything that costs tokens, sends data out or acts for the user.** The
   extras catalogue says which do, and the agent guide makes the agent ask first.
5. **Personal data never touches git history**, in any repo. `scripts/privacy-check.py`
   runs on every commit and in CI.
6. **Every plugin or extra that needs a key** comes with steps to get a free one.
7. **Re-check upstream before building and before each PR**, and follow career-ops'
   contribution rules: issue first for new features and owner-reviewed paths; bug
   fixes, docs and zero-auth providers go straight to a PR; no force push on an open PR.

## 4. Where things stand (2026-12-07)

From the 2026-11-29 plan:

- **Done:** the profile, the searches and daily scan, the applications and the mail
  sorting all run on career-ops (old phases 1 to 4). job-hunter's timers are off and it
  is tagged `retired-2026-12-02`.
- **D2 done (2026-12-02):** the vault is deleted (its archive was made and checked first)
  and the job-hunter repo is archived on GitHub.
- **The owner's own setup runs on its own career-ops install** since 2026-12-07
  (phase K5): a clone of career-ops at the kit's tested `main` commit, the data in a
  folder of its own next to it, and the kit folder holding nothing personal. Mail
  sorting still runs from the PR #8303 branch (`mailbox_checkout:`).
- **Auto-apply is shelved (2026-12-07):** the person presses Submit, always, and forms
  are filled by career-ops' `apply` mode. `bin/apply` stays unchanged and unsupported;
  its improved `--hold` version is parked on the local branch `parked/bin-apply-hold`.
  Reasons and research: `docs/auto-apply-research.md`; filling problems are logged in
  `docs/auto-apply-findings.md`.

## 5. Phases

### K1. Kit tools work with any career-ops install (done 2026-12-07)

`bin/career-ops-dir` prints the checkout: `$CAREER_OPS_CHECKOUT`, then `career_ops:` in
the kit config, then the `vendor/career-ops` submodule when it is checked out.
`bin/data-root` prints the data root: `$CAREER_OPS_ROOT` (or `$CAREER_OPS_DATA_DIR`),
then `data_root:` in the kit config, then career-ops' own answer for that checkout
(`path-resolver.mjs`: its `.career-ops-data` marker, else the checkout). The submodule
without a marker keeps the old default, `career-data/`, so the owner's setup does not
change. `bin/career-ops`, `bin/agent`, `bin/nix-dev`, `bin/evaluate-run`,
`bin/mailbox-run` and the timers `bin/install-schedule` writes all use them. `bin/apply`
still reads `$CAREER_OPS_CHECKOUT` or the submodule; its owner was asked to switch it to
`bin/career-ops-dir`.

### K2. The docs say the new model (done 2026-12-07)

The README, the setup path, the plugin list, the extras catalogue, the agent guide and
the findings file, as section 2 describes. Guides 2 to 9 use career-ops' commands in the
career-ops folder (`node scan.mjs`), not kit wrappers.

### K3. Each extra on and off

1. For each extra in `docs/extras.md`: turn it on against a throwaway data root, turn
   it off, and check that nothing is left running (`systemctl --user list-timers`) and
   the data root holds nothing career-ops cannot read. Fix the off step where it is not
   clean.
2. Mail sorting: until career-ops releases the `mailbox` mode (#8303), the extra needs a
   checkout of the PR branch. Once released, drop `mailbox_checkout:` from the steps.
3. Auto-apply: shelved (section 4). No parity gate; the catalogue marks it "shelved".

Done when: every extra's on and off steps were run as written, and the catalogue marks
each one "works" or "in testing".

**Checked 2026-12-07:** `bin/install-schedule` run as the catalogue writes it (daily
timers only; plus prune; plus mail; without prune; `--remove`) against a throwaway data
folder: each step left exactly the timers it names, `--remove` left no unit file, and
nothing ran meanwhile. The owner's timers were restored and checked against a backup.
The prune and daily-report commands were run on the throwaway folder: the prune writes
only `data/liveness-checks.tsv` (career-ops' own); daily reports at `0` exit quietly and
at `1` spend no tokens on an empty pipeline, but leave a `logs/` folder career-ops does
not read (now said in the off step). Not run: a mail sorting session (uses tokens and
acts on Gmail; it runs daily for the owner).

### K4. Clean-room trial

Someone who is not the owner (a friend, or the owner in a fresh user account) follows
`docs/setup/` from nothing: their own career-ops install, their own data, the quick
start (timed), then one topic from the menu that `bin/kit-status` offers. They write down every step that confused them or failed,
with the command and its output. Each finding is fixed in the kit, or noted in
`docs/onboarding-findings.md` when the fix belongs in career-ops.

Done when: a friend gets from zero to a first tailored CV with no help beyond the
guides.

### K5. The owner moves to the new model (done 2026-12-07)

The owner's daily runs stop depending on the kit's pin, so the kit becomes setup only
for the owner too. Each step needs the owner's go, since it touches the live setup.

1. Install career-ops outside the kit: `npx @santifer/career-ops init` in the folder
   that should hold it, or a clone at the newest release. Until #8303 is released, the
   mailbox extra keeps `mailbox_checkout:`.
2. Point it at the existing data: write the data folder's path into
   `<checkout>/.career-ops-data` (career-ops' marker), and `career_ops: <checkout>` into
   the kit config. `data_root:` can stay or go; both give the same folder. Run
   `node doctor.mjs` in the checkout.
3. Run `bin/install-schedule` again with the same options, so the timers use the new
   checkout, and check the next morning's logs.
4. Updates now come from career-ops (`npm run update` in the checkout, or the `update`
   mode). The kit's submodule and its daily PR stay, as the version the kit is tested
   with.
5. Optional, later: move the data folder out of the kit folder (`career-data/`) to its
   own place and update the marker, so the kit folder holds nothing personal at all.

Done when: a week of daily runs from the owner's own install with no kit wrapper in the
path except the extras.

**Done 2026-12-07.** Steps 1 to 3 and 5 in one go, with the owner's OK: career-ops
cloned at `main` 9076faa2 (the newest release, v1.41.0, lacks features the data already
uses, such as the CV index `attach-pdf.mjs` writes), the data folder moved out of the
kit next to the install, with the old-era backups and leftovers in a read-only archive
folder beside them and contribution drafts in a drafts folder, not in the data. The
timers were reinstalled for the new paths. `doctor.mjs` gives the same four warnings
as before the move. Still to watch: the first week of daily runs.

### K6. Write-up for career-ops

When K4 and K5 are done, turn `docs/onboarding-findings.md` into proposals: one issue
per idea that suits every career-ops user (issue first, as career-ops asks for new
features), each with what the kit did, what a friend hit, and the smallest change in
career-ops that would cover it. What career-ops takes leaves the kit (rule 1).

Done when: each finding is either proposed upstream or marked "kit only" with the
reason.

## 6. Contributions to career-ops

Each needs its own upstream re-check first. States as of 2026-12-07; 22 of the owner's
PRs are merged so far.

| # | Contribution | Route | State |
|---|---|---|---|
| P0 | Fixes and sources: ITJobs (#7687), DEVITjobs (#7685), Lever salary (#7765), Jobindex (#7768), Net-Empregos (#7828), Rippling URLs (#8027), LaTeX without experience (#8029), fact gate and skills block (#8030), Portuguese employer boards (#8032) | PRs | Merged. Source proposals #7677 and #7827 wait on the maintainers' operator check |
| P1 | Fact visibility: hidden and ask-first facts in `cv.md` | #8070, #8071 | Merged 2026-12-02 |
| P2 | Export prompt for other AIs, read by `intake` | #8068, #8069 | Merged 2026-11-30 |
| P3 | Live metrics: `cv-metrics.mjs` refreshes stars and downloads in `cv.md` | #8079, #8080 | Ready, waiting on the maintainer |
| P4 | The `mailbox` mode: sort application mail, propose tracker updates, list to-dos | #8242, #8303 | In review; every point raised so far is fixed |
| P6 | Facts-first scoring | RFC #1356 | Comment drafted, not posted |
| P7 | Privacy: `pii-workspace.mjs` covers every profile file | #8317, #8347, #8462 | Merged |
| P8 | Code-only form answers, so personal answers never reach the model | Issue first | Draft ready and unblocked by P7. Re-check against upstream's stored-answers work (#8522, #3059) before posting |
| P9 | Page-fill check for one-page CVs | #8077, #8078 | Merged |
| P10 | Company signals from public registers | Issue | Not started |
| P12 | Bugs found on the way (gmail decoding #8230, skill gap #8312, attach-pdf #8346, plugin dry-run wording #8516, ...) | PRs | Merged; ongoing |
| P13 | CVs made elsewhere into the index: `attach-pdf.mjs` | #8065, #8066 | Merged |
| P14 | Prep plan into the calendar: `plan-ics.mjs` | #8074, #8076 | Merged |
| P15 | Coding and system-design drills | slothprep issue | Not started |
| P16 | Mail setup guide upstream | Issue | Draft ready; post after #8303 |
| P17 | `career-ops-plugin-job-alerts` (Indeed and LinkedIn alerts, one lead per job) | #8237, registry #8238 | Waiting on the maintainer's review of the plugin repo |
| P18 | `career-ops-plugin-ntfy` (phone alerts, counts only) | #8239, registry #8240 | Waiting on the maintainer's review of the plugin repo |
| P19 | The kit's onboarding findings | Issues, phase K6 | After K4 and K5 |

Dropped: P5 (Adzuna: no Portuguese market), P11 (learning from decisions, after P6).

Job sources still missing upstream, and the research behind them:
[`research/sources-inventory.md`](research/sources-inventory.md).

## 7. Owner decisions

- **D4 (2026-12-07). The kit model** (section 1): friends install career-ops
  themselves; the kit is setup and extras; the owner moves to it too (K5); onboarding
  findings go upstream at the end (K6).
- **D5 (2026-12-07). Auto-submit is shelved;** this replaces D1 and closes D3. The person
  presses Submit, always; forms are filled by career-ops' `apply` mode. Estimated chance
  of a reliable automatic Submit: 10 to 15% (bot checks and spam protection are the
  sites' decision; no existing tool sends reliably). `docs/auto-apply-research.md`.
- **D1 (2026-11-29), replaced by D5.** Auto-submit as an opt-in kit extra after a parity gate.
- **D2 (2026-12-02), done.** The vault deleted, job-hunter archived on GitHub.
- **Later, L1. Antigravity for unattended runs.** Run the evaluation step with `agy -p`
  to use the owner's Antigravity quota. Check first: `agy` has no per-tool allowlist
  (only `--dangerously-skip-permissions`, `--mode`, `--sandbox`, `--settings`), and these
  runs read untrusted postings and mail.
