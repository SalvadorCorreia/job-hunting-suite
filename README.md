# Job Hunting Suite

Use [career-ops](https://github.com/career-ops-hq/career-ops) directly: it does the job
search, and its own documentation covers the setup. This repository used to be a kit on
top of it. On 2026-12-11 everything career-ops already covers was removed; the old files
are in git history.

What is left is mail, until career-ops covers it:

| Path | What | Goes away when |
|---|---|---|
| `bin/mailbox-run` | runs career-ops' `mailbox` mode every morning | career-ops releases the mode (career-ops-hq/career-ops#8303) |
| `bin/gmail-token` | gets the read-only Gmail token the mail plugins need | career-ops ships a way to get one |
| `docs/mail.md` | how to set both up | the same |

`scripts/privacy-check.py` blocks personal data in this public repository; CI and a
pre-commit hook (`scripts/install-hooks.sh`) run it.
