# 9. Keep it running

Commands run in the career-ops folder unless they start with `bin/`.

## Updates

career-ops updates itself. When a new release is out, an agent session offers it;
to check by hand:

```sh
npm run update:check
npm run update          # applies it; your files are kept
node doctor.mjs
```

`npm run rollback` undoes the last update. Plugins from the registry are pinned to the commit
career-ops approved; `node plugins.mjs list` marks one whose installed commit is not
the approved one (`off-registry`); `node plugins.mjs remove <id>` and then
`node plugins.mjs add <id>` install the approved commit.
Plugins installed with the kit's `bin/local-plugin` update by running the same command
again in the kit folder.

If you use extras, update the kit too, now and then: `git pull` in the kit folder. Its
CI tests the extras against a recent career-ops (the `vendor/career-ops` submodule);
see [`../extras.md`](../extras.md) for each extra's state.

## Backups

Your data folder is the only thing to back up (`bin/data-root` prints it).
`node backup.mjs --dest <folder>` copies it and skips unchanged files; career-ops'
`docs/BACKUP_STRATEGIES.md` has cloud drives and a private git repository as other
options. Never push your data to a public repository: it holds your CV, your
applications and the keys in `.env`.

## Privacy

- Keys live only in `.env` in your data folder. The Gmail key is read-only; nothing
  here can send mail.
- What leaves your machine: the boards the scan reads (no personal data), Google's
  Gmail API (with the mail plugins), ntfy.sh (counts only), and whatever your AI CLI
  sends to its provider when you work in a session. career-ops' privacy guard (its
  `docs/PRIVACY.md`) blocks configured personal values in requests career-ops itself
  makes.

## When something breaks

- `node doctor.mjs` first.
- Logs of the kit's timers: `journalctl --user -u career-ops-scan` and `logs/` in your
  data folder.
- A board stopped giving results: `data/portal-health.tsv`.
- Gmail token revoked (password change, six months unused): `bin/gmail-token` again.
- Claude Code signed out (the mailbox run fails, a phone alert says so):
  `claude auth login`.

## Done with the kit?

If you use no extra, delete the kit folder: career-ops and your data do not need it.
Before that, check that `bin/data-root` prints a folder outside the kit, and turn off
any extra you tried ([`../extras.md`](../extras.md) has the off step for each).
