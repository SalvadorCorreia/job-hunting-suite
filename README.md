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
| `bin/bridge-export` | exports the vault profile into the data root: `cv.md`, `config/profile.yml`, `modes/_profile.md`. `--plan` shows what is exported and withheld; `--approve TITLE` gives the OK for a `cv_visibility: ask` note |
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
- Settings, as flat keys in the suite config: `bridge_stars_over` (show GitHub stars only
  above this), `bridge_show_grades`, `bridge_cv_max_pages`, `bridge_cv_output_format`,
  `bridge_spend_tier`, `bridge_output_language`, `bridge_privacy_level` (only `open` so far).
  `job_hunter_dir` makes the bridge take the vault path from job-hunter's
  `scripts/vault-path`.

Personal data never lives in this repo. Put the words that must never appear in it (your
name, places, employers) in `~/.config/job-hunting-suite/private-terms`, one per line. The
pre-commit hook checks every commit against them.

## Updating career-ops

CI checks each week for a new career-ops release and opens a PR that moves the pin. If
the suite's tests fail on it, the pin stays where it is until the suite is fixed, which
is normally within a week. Every release's changelog is read for new features to adopt.
