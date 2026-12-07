# Extras

Optional features that career-ops does not ship, each with what it does, what it costs,
what it can do on its own, and how to turn it on and off. They run career-ops from the
folder `bin/career-ops-dir` prints, on the data `bin/data-root` prints (guide 1). Run
the commands in the kit folder. While you use any extra, keep the kit; when you turn
the last one off, you can delete it.

You can hand this file to your agent: "turn on the daily timers from
job-hunting-suite/docs/extras.md". [`agent-guide.md`](agent-guide.md) says how it
should go about it.

| Extra | Runs on | Costs tokens | Acts on its own | State |
|---|---|---|---|---|
| [Daily timers](#daily-timers) | Linux | no | runs the scan and job alerts | works (owner, daily since 2026-12-01) |
| [Weekly prune](#weekly-prune) | Linux | no | marks closed postings, moves rows to Discarded | new (2026-12-07), not yet run on a real week |
| [Mail sorting](#mail-sorting) | Linux | yes, one short session a day | labels and archives Gmail threads | works (owner, daily since 2026-12-02); needs a career-ops PR branch until #8303 is released |
| [Daily reports](#daily-reports) | Linux | yes, about $0.12 a report | writes reports on untrusted postings with every tool allowed | works (owner, since 2026-12-06) |
| [Auto-apply](#auto-apply) | Linux | no | submits applications, only when you turn sending on | in testing |

Plugins are not extras: they install into career-ops itself and keep working without
the kit. The list is in [`plugins.md`](plugins.md).

The three timers share one command, `bin/install-schedule`, and every run of it
replaces the timers with exactly the options given. To turn one timer off, run it
again with the options you still want plus that timer's `--no-...` flag.

## Daily timers

The scan every morning (default 09:00), then the `job-alerts` plugin when it is
installed, as systemd user timers. A laptop that was asleep runs it when it wakes.
Details and options: [setup/04-daily-run.md](setup/04-daily-run.md).

- **On:** `bin/install-schedule --no-mailbox` (add `--no-prune` to skip the weekly
  prune).
- **Off:** `bin/install-schedule --remove`. This removes every kit timer, the mail
  sorting and the prune too.
- **Check:** `systemctl --user list-timers 'career-ops-*'`.
- **Without the kit:** career-ops' own `docs/AUTOMATION.md` schedules the scan with
  cron, launchd or Task Scheduler.

## Weekly prune

Mondays at 08:30, `check-liveness.mjs` checks the postings still waiting in
`data/pipeline.md` and those of your Evaluated rows. Closed ones are ticked in the
pipeline (no line is deleted) and their tracker rows move to Discarded. With
`--close-stale`, Applied rows with no reply for 60 days move to Discarded too.

- **On:** part of `bin/install-schedule` unless you pass `--no-prune`; `--prune HH:MM`
  for another time, `--close-stale` for the 60-day rule.
- **Off:** `bin/install-schedule --no-prune` plus the other options you use.
- **Undo a row:** `node set-status.mjs <#> <state>` in the career-ops folder.

## Mail sorting

`bin/mailbox-run` runs career-ops' `mailbox` mode every morning (default 09:10): it
sorts application mail in the agent mailbox into four Gmail labels, writes proposed
tracker updates for your yes, lists the day's to-dos and sends a phone alert. A
scheduled run has nobody to ask, so it applies the label changes on its own (only
those); it never sends, replies or deletes.

- **Needs:** [setup/05-mail.md](setup/05-mail.md) parts A and E, Claude Code signed in
  with the Gmail connector on the agent mailbox, and, until career-ops releases the
  mode (#8303), `mailbox_checkout:` in the kit config.
- **On:** `bin/install-schedule` without `--no-mailbox` (`--mailbox HH:MM` for another
  time).
- **Off:** `bin/install-schedule --no-mailbox` plus the other options you use.
- **Undo a day:** `node mailbox.mjs undo <YYYY-MM-DD>` in an agent session prints the
  reverse label changes.

## Daily reports

After the scan, `bin/evaluate-run` ranks the new postings by title and place with a
cheap model and writes a short report for the best N. Measured: about $0.12 a report,
so 10 a day is about $1.20 at API prices (on a subscription it counts against your
usage limit). career-ops' batch workers write the reports with every tool allowed
(`claude -p --dangerously-skip-permissions`, career-ops' design) while they read
untrusted postings: turn this on only on a machine where that is acceptable to you.

- **Needs:** the daily timers, or run `bin/evaluate-run` yourself after a scan.
- **On:** `echo "daily_evaluations: 10" >> ~/.config/job-hunting-suite/config.yaml`.
  Optional: `evaluate_min_rank: 3.5`, `rank_model: haiku`.
- **Off:** delete the `daily_evaluations:` line, or set it to `0`.
- Details: [setup/04-daily-run.md](setup/04-daily-run.md), "Reports every morning".

## Auto-apply

`bin/apply` fills application forms with code from a stored answer sheet and uploads
the row's tailored CV. It never guesses an answer, never ticks a box that states a fact
you did not confirm, and never gets past a captcha. Sending is off until you turn it
on; career-ops itself never submits, by design. In testing: it is recommended only
after it fills real forms at least as well as career-ops' `apply` mode (roadmap phase
K3).

- **Needs:** Google Chrome; `scripts/install-apply.sh` (Playwright in
  `~/.local/share/job-hunting-suite/venv`); `data/application-answers.md` in your data
  folder. With your own career-ops install, `bin/apply` also needs
  `CAREER_OPS_CHECKOUT=<your career-ops folder>` in its environment for now.
- **On, without sending:** `bin/apply --scan <row>` shows what each field would get;
  `bin/apply <row>` fills the form and sends nothing.
- **On, sending:** `auto_apply: true` in `~/.config/job-hunting-suite/config.yaml`, then
  `bin/apply --submit <row>`.
- **Off:** delete the `auto_apply:` line (or set it to `false`). To remove it fully,
  also delete `~/.local/share/job-hunting-suite/venv` and the tool's browser profile,
  `~/.config/job-hunting-suite/apply-profile` (it holds the sessions of sites you
  signed in to with `--login`).
- Details: [setup/10-auto-apply.md](setup/10-auto-apply.md).

## Setup helpers

Not extras, since they leave nothing running, but kit commands the guides use:

| Command | What |
|---|---|
| `bin/career-ops-dir` | prints the career-ops folder: `$CAREER_OPS_CHECKOUT`, `career_ops:` in the kit config, else the kit's `vendor/career-ops` |
| `bin/data-root` | prints your data folder, the same one career-ops uses |
| `bin/agent [cli]` | opens your AI CLI in career-ops with your data, from any folder |
| `bin/career-ops <script.mjs>` | runs a career-ops script with your data, from any folder |
| `bin/local-plugin <id> <git url>` | installs a plugin that is not in the registry yet into your data folder and trusts it |
| `bin/gmail-token` | gets the read-only Gmail token the mail plugins use |
| `bin/nix-dev <command>` | NixOS: runs a command inside career-ops' dev shell |
