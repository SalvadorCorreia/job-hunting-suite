# Job Hunting Suite

A job-search setup built around [career-ops](https://github.com/career-ops-hq/career-ops),
plus the pieces it does not cover. career-ops does the core work: scanning, evaluation,
tailored CVs, the tracker and interview prep. The suite adds:

- a bridge to an optional Obsidian vault, at the privacy level each user chooses;
- auto-apply with three modes: review each (default), batch approval, unattended (off by
  default);
- mailbox sorting that feeds career-ops' reply tracking;
- scoring, company signals and learning from decisions. These are offered upstream first.

The suite never patches or copies career-ops. It talks to it only through career-ops'
documented files and commands, and it tracks the newest release.

Status: early. The architecture is in `docs/design/suite-architecture.md` and
`docs/design/suite-architecture.canvas`.

## Layout

| Path | What |
|---|---|
| `vendor/career-ops` | career-ops, a git submodule pinned to a release tag |
| `bin/career-ops` | runs a career-ops script or npm command with your data root |
| `bin/data-root` | prints the data root: `$CAREER_OPS_ROOT`, `data_root` in the config, or `<vault>/.career-ops` |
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
bin/career-ops doctor.mjs
```

Personal data never lives in this repo. Put the words that must never appear in it (your
name, places, employers) in `~/.config/job-hunting-suite/private-terms`, one per line. The
pre-commit hook checks every commit against them.

## Updating career-ops

CI checks each week for a new career-ops release and opens a PR that moves the pin. If
the suite's tests fail on it, the pin stays where it is until the suite is fixed, which
is normally within a week. Every release's changelog is read for new features to adopt.
