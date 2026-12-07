# Job Hunting Suite

A starter kit for [career-ops](https://github.com/career-ops-hq/career-ops).
career-ops does the job search: scanning, evaluation, tailored CVs, the tracker,
interview prep. You install it yourself and keep it; this kit gets you from nothing to
a working setup quickly, and offers a few extras on top.

1. **A setup path** ([`docs/setup/`](docs/setup/README.md)): install career-ops, gather
   what you have (CV, LinkedIn, diplomas, GitHub, what other AIs know about you), build
   a profile where every fact is one you confirmed, set up searches and daily runs,
   then mail, CVs, applications and interviews.
2. **Plugin suggestions** ([`docs/plugins.md`](docs/plugins.md)): every career-ops
   plugin, with what it does, who it suits and why, what it costs (free keys where one
   is needed) and what it sends out. Suggestions only: nothing is installed without
   your yes.
3. **Extras you can turn on and off** ([`docs/extras.md`](docs/extras.md)): Linux
   timers that catch up after sleep, a weekly prune of closed postings, unattended mail
   sorting, daily reports on the best new postings, and auto-apply (in testing). Each
   says what it costs and what it does on its own. Your agent can switch them for you
   ([`docs/agent-guide.md`](docs/agent-guide.md)).
4. **Notes for career-ops** ([`docs/onboarding-findings.md`](docs/onboarding-findings.md)):
   what the kit adds that might suit every career-ops user, to be proposed upstream.

If you use no extra, you can delete the kit once you are set up: career-ops and your
data do not need it. Features career-ops lacks are contributed to career-ops itself;
the plan and the contributions: [`docs/roadmap.md`](docs/roadmap.md).

## Start here

**[`docs/setup/`](docs/setup/README.md)**: ten short guides, in order. Only the first
three are needed to start.

```sh
cd ~ && npx @santifer/career-ops init       # career-ops, in ~/career-ops
git clone https://github.com/SalvadorCorreia/job-hunting-suite ~/job-hunting-suite
mkdir -p ~/.config/job-hunting-suite
echo "career_ops: ~/career-ops" >> ~/.config/job-hunting-suite/config.yaml
```

These are [guide 1](docs/setup/01-install.md)'s commands; the guide has the rest (the
browser, `doctor.mjs`) and says what each step does.

## Layout

| Path | What |
|---|---|
| `docs/setup/` | the setup path, one guide per part |
| `docs/extras.md` | the extras: what each does, on and off |
| `docs/agent-guide.md` | instructions for an AI agent that sets you up or switches extras |
| `docs/plugins.md` | the plugin list |
| `docs/onboarding-findings.md` | what the kit adds, and what to propose to career-ops |
| `docs/roadmap.md` | the plan |
| `bin/career-ops-dir`, `bin/data-root` | print your career-ops folder and your data folder |
| `bin/agent`, `bin/career-ops` | your AI CLI, or one career-ops script, with your data, from any folder |
| `bin/local-plugin`, `bin/gmail-token` | install a plugin from its repository; get the Gmail token for the mail plugins |
| `bin/install-schedule`, `bin/mailbox-run`, `bin/evaluate-run` | extras: the daily timers, mail sorting, daily reports |
| `bin/apply`, `scripts/applylib.py`, `scripts/install-apply.sh` | extra: auto-apply (in testing) |
| `bin/nix-dev` | NixOS: run a command inside career-ops' dev shell |
| `vendor/career-ops` | the career-ops version the kit's CI tests against (a submodule; you don't need it) |
| `scripts/privacy-check.py` | blocks personal data and secrets in this repo; CI and a pre-commit hook run it |
| `docs/research/` | the owner's research about career-ops: European job sources, career-ops' internals |
| `docs/archive/` | before career-ops: the owner's earlier tool and the move from it; history only |

## Keeping up with career-ops

A daily CI job opens a PR that moves `vendor/career-ops` to the newest career-ops
release, or between releases to the career-ops `main` commit that merged the owner's
newest PR, and the kit's tests run on it. A red PR means the kit needs fixing, fast.
Your own career-ops updates itself (`npm run update`, [guide 9](docs/setup/09-maintain.md)).
