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

**Status (2026-12-01):** moving over from the owner's earlier tool (job-hunter, an
Obsidian vault). Item 1 works; items 2 and 3 have a first version
([`docs/plugins.md`](docs/plugins.md), [`docs/mail-setup.md`](docs/mail-setup.md));
item 4 is planned (roadmap phase 6).
The vault bridge below is used once more for the move and then removed.

## Layout

| Path | What |
|---|---|
| `vendor/career-ops` | career-ops, a git submodule pinned to a release tag |
| `bin/career-ops` | runs a career-ops script or npm command with your data root |
| `bin/gmail-token` | gets the Gmail refresh token for the `gmail` plugin ([`docs/mail-setup.md`](docs/mail-setup.md)) |
| `docs/plugins.md` | the curated plugin list |
| `docs/mail-setup.md` | mail setup: forwarding, labels, the Gmail key, the daily run |
| `bin/data-root` | prints the data root: `$CAREER_OPS_ROOT`, `data_root` in the config, or `<vault>/.career-ops` (moves to `career-data/` in roadmap phase 1) |
| `docs/roadmap.md` | the plan: what career-ops covers, missing sources, contributions, phases |
| `docs/sources-inventory.md` | research on European job sources for career-ops providers |
| `docs/career-ops-notes.md` | notes on career-ops' layers, data contract and contribution rules |
| `scripts/privacy-check.py` | blocks personal data and secrets; CI and a pre-commit hook run it |
| `bin/bridge-export`, `bridge/`, `templates/` | **Legacy, to be removed:** the export of the old vault profile into the data root |
| `bin/shadow-run`, `shadow/` | **Legacy, to be removed:** compares job-hunter's scanner with career-ops' `scan.mjs` (roadmap phase 2) |

## Setup

```sh
git clone --recurse-submodules <this repo>
cd job-hunting-suite
scripts/install-hooks.sh
mkdir -p ~/.config/job-hunting-suite
echo "data_root: $PWD/career-data" > ~/.config/job-hunting-suite/config.yaml
bin/career-ops npm install
bin/career-ops doctor.mjs
```

Then follow career-ops' own onboarding (its `intake` mode reads your CV, LinkedIn export
and diplomas into `cv.md`).

## Privacy

Personal data never lives in this repo's history. Put the words that must never appear
in it (your name, places, employers) in `~/.config/job-hunting-suite/private-terms`, one
per line. The pre-commit hook and CI check every commit against them.

## Updating career-ops

A weekly CI job checks for a new career-ops release and opens a PR that moves the pin. If
the suite's tests fail on it, the pin stays where it is until the suite is fixed. Every
release's changelog is read for new features and plugins to adopt.

## The old vault bridge (legacy)

`bin/bridge-export` wrote the owner's Obsidian vault profile into the data root (`cv.md`,
`article-digest.md`, `config/profile.yml`, `modes/_profile.md`, `data/career-profile.yml`,
`config/cv-facts.json`), leaving out facts marked hidden or waiting for an OK. Its last run
was on 2026-11-28 (`--check` passed); from then on the career-ops files are edited
directly. Its full rules are in this file's git history (before 2026-11-29). It is removed
after roadmap phase 1.
