# Job Hunting Suite

A ready-to-share setup around [career-ops](https://github.com/career-ops-hq/career-ops).
career-ops does the job search: scanning, evaluation, tailored CVs, the tracker,
interview prep. The suite adds only what makes career-ops easier to set up and share,
and the one thing career-ops refuses everywhere:

1. **A working folder.** career-ops as a submodule pinned to a tested version, and your
   career-ops data root in `career-data/` inside this folder. `career-data/` is ignored
   by this repo, so your personal data never enters its git history. You may make it its
   own private git repository for backups.
2. **A curated plugin set.** The career-ops plugins worth using, with what each is for,
   how to install and configure it, and, for any that needs an API key, how to get a free
   one.
3. **Setup guides career-ops lacks**, starting with the mail setup: a `+jobs` address,
   forwarding to a separate mailbox the agent reads, labels and alerts.
4. **Auto-apply, opt-in and off by default.** It ships only once it is at least as good
   as career-ops' own `apply` on the same forms.

Everything else, including features career-ops lacks, is contributed to career-ops
itself, as PRs or registry plugins. The plan and the list of contributions:
[`docs/roadmap.md`](docs/roadmap.md).

**Status (2026-12-02):** items 1 to 3 work and are in daily use; item 4 is planned
(roadmap phase 6).

## Start here

**[`docs/setup/`](docs/setup/README.md)**: nine short guides, in order, from install to
interviews. Only the first three are needed to start.

```sh
git clone --recurse-submodules https://github.com/SalvadorCorreia/job-hunting-suite
cd job-hunting-suite
bin/career-ops npm install && bin/career-ops doctor.mjs
bin/agent            # your AI CLI inside career-ops, with your data in career-data/
```

## Layout

| Path | What |
|---|---|
| `vendor/career-ops` | career-ops, a git submodule pinned to a release tag or a tested `main` commit |
| `career-data/` | your data root: profile, tracker, CVs, `.env` keys. Never in this repo |
| `docs/setup/` | the setup guides, one per part |
| `bin/agent` | opens your AI CLI in career-ops with your data root |
| `bin/career-ops` | runs a career-ops script or npm command with your data root |
| `bin/data-root` | prints the data root: `$CAREER_OPS_ROOT`, `data_root` in the config, else `career-data/` |
| `bin/local-plugin` | installs or updates a plugin from its git repository into `plugins.local/` and trusts it |
| `bin/gmail-token` | gets the Gmail refresh token for the mail plugins |
| `bin/install-schedule` | daily timers (Linux): the scan, job alerts, `bin/mailbox-run` |
| `bin/mailbox-run` | sorts application mail with career-ops' `mailbox` mode, unattended |
| `bin/apply` | opt-in auto-apply: fills forms from stored answers, sends only with `auto_apply: true` (in testing) |
| `docs/plugins.md` | the curated plugin list |
| `docs/roadmap.md` | the plan: what career-ops covers, contributions, phases |
| `docs/sources-inventory.md` | research on European job sources for career-ops providers |
| `docs/career-ops-notes.md` | notes on career-ops' layers, data contract and contribution rules |
| `scripts/applylib.py`, `scripts/install-apply.sh` | `bin/apply`'s form decisions and its Playwright install |
| `scripts/privacy-check.py` | blocks personal data and secrets; CI and a pre-commit hook run it |
| `docs/archive/` | how the suite got here: the move from the owner's earlier tool |

## Updating career-ops

A daily CI job opens a PR that moves the pin to the newest career-ops release, or, between
releases, to the career-ops `main` commit that merged the owner's newest PR. If
the suite's tests fail on it, the pin stays where it is until the suite is fixed. Every
release's changelog is read for new features and plugins to adopt. To take a new pin
locally: `git pull --recurse-submodules && bin/career-ops npm install`.
