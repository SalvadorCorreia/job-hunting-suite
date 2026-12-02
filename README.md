# Job Hunting Suite

A ready-to-share setup around [career-ops](https://github.com/career-ops-hq/career-ops).
career-ops does the job search: scanning, evaluation, tailored CVs, the tracker,
interview prep. The suite adds only what makes career-ops easier to set up and share,
and the one thing career-ops refuses everywhere:

1. **A working folder.** career-ops as a submodule pinned to a release, and your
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
(roadmap phase 6). The two plugins below are in the registry review queue (#8238, #8240)
and install from their own repositories meanwhile.

## Quick start

You need git, Node.js 22 or newer, and an AI CLI (Claude Code, Codex, ...).

```sh
git clone --recurse-submodules <this repo> job-hunting-suite
cd job-hunting-suite
scripts/install-hooks.sh              # privacy check before every commit
bin/career-ops npm install
bin/career-ops npx playwright install chromium   # for PDF CVs
bin/career-ops doctor.mjs
bin/agent                             # opens claude in career-ops; or: bin/agent codex
```

Your data root is `career-data/` in this folder (git ignores it). To keep it elsewhere,
put `data_root: /some/path` in `~/.config/job-hunting-suite/config.yaml` or export
`CAREER_OPS_ROOT`.

On first launch career-ops walks you through setup by chatting: your CV, profile and
target roles. Its `intake` mode reads a CV, a LinkedIn export, diplomas, and the answer
another AI gives to `docs/INTAKE_AI_EXPORT.md`'s prompt, each fact unverified until you
review it.

Then, in this order:

1. **Searches:** ask the agent to set up `portals.yml` for your roles and cities, and run
   `bin/career-ops scan.mjs`.
2. **Job alert emails and phone alerts** (optional, 20 minutes):
   [`docs/mail-setup.md`](docs/mail-setup.md). It installs the two plugins with
   `bin/local-plugin` and schedules the daily scan.
3. **More plugins:** [`docs/plugins.md`](docs/plugins.md).

## Layout

| Path | What |
|---|---|
| `vendor/career-ops` | career-ops, a git submodule pinned to a release tag |
| `career-data/` | your data root: profile, tracker, CVs, `.env` keys. Never in this repo |
| `bin/agent` | opens your AI CLI in career-ops with your data root |
| `bin/career-ops` | runs a career-ops script or npm command with your data root |
| `bin/data-root` | prints the data root: `$CAREER_OPS_ROOT`, `data_root` in the config, else `career-data/` |
| `bin/local-plugin` | installs or updates a plugin from its git repository into `plugins.local/` and trusts it |
| `bin/gmail-token` | gets the Gmail refresh token for the mail plugins ([`docs/mail-setup.md`](docs/mail-setup.md)) |
| `docs/plugins.md` | the curated plugin list |
| `docs/mail-setup.md` | mail setup: forwarding, labels, the Gmail key, the daily run |
| `docs/roadmap.md` | the plan: what career-ops covers, contributions, phases |
| `docs/sources-inventory.md` | research on European job sources for career-ops providers |
| `docs/career-ops-notes.md` | notes on career-ops' layers, data contract and contribution rules |
| `scripts/privacy-check.py` | blocks personal data and secrets; CI and a pre-commit hook run it |
| `bin/shadow-run`, `shadow/` | **Owner only, removed after roadmap phase 2:** compares the owner's old scanner with `scan.mjs` |

## Privacy

Personal data never lives in this repo's history. Put the words that must never appear
in it (your name, places, employers) in `~/.config/job-hunting-suite/private-terms`, one
per line. The pre-commit hook and CI check every commit against them. `career-data/` may
be its own private git repository for backups.

## Updating career-ops

A weekly CI job checks for a new career-ops release and opens a PR that moves the pin. If
the suite's tests fail on it, the pin stays where it is until the suite is fixed. Every
release's changelog is read for new features and plugins to adopt. To take a new pin
locally: `git pull --recurse-submodules && bin/career-ops npm install`.
