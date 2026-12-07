# 4. Daily runs

5 minutes. At the end, the scan runs every morning on its own.

## Linux

```sh
bin/install-schedule --no-mailbox      # scan at 09:00
```

It installs systemd user timers. A laptop that was asleep at 09:00 runs the scan when
it wakes. Options:

- `--scan 08:30` another time.
- After [5. Mail](05-mail.md): run `bin/install-schedule` again without `--no-mailbox`.
  The scan then also reads job alert emails (when the `job-alerts` plugin is installed),
  and `bin/mailbox-run` sorts employer replies at 09:10 (`--mailbox HH:MM`).
- `--verify`: the scan checks that each new posting is still open before it enters the
  pipeline. Slower; it opens a browser when the free API check is unsure.
- Every Monday at 08:30 (`--prune HH:MM`), `check-liveness.mjs` checks the postings
  still waiting in `data/pipeline.md` and those of your Evaluated rows. Closed ones are
  ticked in the pipeline (`[x] | closed <day>`, no line deleted) and moved to Discarded
  in the tracker. No tokens. `--close-stale`
  also moves Applied rows with no reply for 60 days to Discarded (`close-stale.mjs`; it
  skips rows with an interview, a follow-up or a later status). `--no-prune` turns the
  Monday run off.
- `--remove` takes the timers away. Running it again replaces the timers with the new
  options.
- NixOS: every timer runs through `bin/nix-dev`, so it gets the dev shell's browsers and
  no Nix store path is copied into the units (`--nix` forces this elsewhere).
- To run while you are logged out: `loginctl enable-linger $USER`.

Check: `systemctl --user list-timers 'career-ops-*'`. Logs:
`journalctl --user -u career-ops-scan` (or `-prune`, `-mailbox`) and `career-data/logs/`.

## Reports every morning (optional, uses tokens)

After the scan, `bin/evaluate-run` can rank the new postings by title and place with a
cheap model, then write a short report for the best ones. Turn it on in the suite config:

```sh
echo "daily_evaluations: 10" >> ~/.config/job-hunting-suite/config.yaml
```

Optional keys: `evaluate_min_rank: 3.5` (default) skips postings ranked lower, and
`rank_model: haiku` (default) picks the ranking model. Reports land in
`career-data/reports/`; the log is `career-data/logs/<date>-evaluate.log`. Measured cost
at API prices: under $0.01 to rank a day's postings, about $0.12 per report, so 10 a day
is about $1.20 (on a Claude subscription it counts against your usage limit instead).
The title rank is a cheap filter, not a score: it misses seniority, so expect many
reports to score below 3.

The reports are written by career-ops' batch workers, which read untrusted postings with
all tool permissions (`claude -p --dangerously-skip-permissions`, upstream's design).
Turn this on only on a machine where that is acceptable to you.

## macOS and Windows

`vendor/career-ops/docs/AUTOMATION.md` has launchd and Task Scheduler recipes. Use
`bin/career-ops scan.mjs` as the command so your data root is used; add
`bin/career-ops plugins.mjs run job-alerts` after it when you read alert emails.

## What costs tokens

The scan, the job alerts and the Monday prune: none (code only). The mailbox run: one short agent session
a day. Evaluating postings, CVs and applying: only when you ask in a session.

Next: [5. Mail](05-mail.md), or skip to [6. Evaluate and tailor CVs](06-evaluate-and-cv.md).
