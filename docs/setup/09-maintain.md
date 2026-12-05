# 9. Keep it running

## Updates

```sh
git pull --recurse-submodules        # the suite and its career-ops pin
bin/career-ops npm install
bin/career-ops doctor.mjs
```

The pin moves forward to each new career-ops release, and between releases to career-ops
`main` whenever one of the suite owner's PRs is merged there, so you get those features
without waiting; it moves only after the suite's CI passes. Pull every few days. Plugins
installed with `bin/local-plugin` update by running the same command again; registry
plugins with `bin/career-ops plugins.mjs install <id>`.

## Backups

`career-data/` is the only thing to back up. The simplest way: make it its own
**private** git repository and push it somewhere private.

```sh
cd career-data && git init && git add -A && git commit -m "backup"
```

Never push it to a public repository: it holds your CV, your applications and the keys
in `.env`. More options: `vendor/career-ops/docs/BACKUP_STRATEGIES.md`.

## Privacy

- Keys live only in `career-data/.env`. The Gmail key is read-only; nothing here can
  send mail.
- What leaves your machine: the boards the scan reads (no personal data), Google's Gmail
  API (with the plugins), ntfy.sh (counts only), and whatever your AI CLI sends to its
  provider when you work in a session. career-ops' privacy guard
  (`vendor/career-ops/docs/PRIVACY.md`) blocks configured personal values in requests
  career-ops itself makes.

## When something breaks

- `bin/career-ops doctor.mjs` first.
- Logs: `journalctl --user -u career-ops-scan`, `career-data/logs/`.
- A board stopped giving results: `career-data/data/portal-health.tsv`.
- Gmail token revoked (password change, six months unused): `bin/gmail-token` again.
- Claude Code signed out (the mailbox run fails, a phone alert says so):
  `claude auth login`.
