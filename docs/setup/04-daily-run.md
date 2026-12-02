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
- `--remove` takes the timers away.
- To run while you are logged out: `loginctl enable-linger $USER`.

Check: `systemctl --user list-timers 'career-ops-*'`. Logs:
`journalctl --user -u career-ops-scan` and `career-data/logs/`.

## macOS and Windows

`vendor/career-ops/docs/AUTOMATION.md` has launchd and Task Scheduler recipes. Use
`bin/career-ops scan.mjs` as the command so your data root is used; add
`bin/career-ops plugins.mjs run job-alerts` after it when you read alert emails.

## What costs tokens

The scan and the job alerts: none (code only). The mailbox run: one short agent session
a day. Evaluating postings, CVs and applying: only when you ask in a session.

Next: [5. Mail](05-mail.md), or skip to [6. Evaluate and tailor CVs](06-evaluate-and-cv.md).
