# Mail: job alerts, employer replies, phone alerts

Optional, about 30 minutes, once. What you get:

- **Job alerts** (Indeed, LinkedIn) become leads in your pipeline every day, read by
  code (parts A to C).
- **Employer replies** are sorted every morning into four Gmail labels, with proposed
  tracker updates and the day's to-dos (part E). This part uses your AI CLI.
- **A phone alert** with counts only, never names or mail text (part C3).

## Set it up

About 20 minutes for parts A to D. You need a Gmail account for your job search (your main
mailbox) and a second, new Gmail account that only automation reads (the agent mailbox).
Nothing here can send mail: the token is read-only.

### A. Mailboxes and filters

1. Create the agent mailbox: a new Gmail account. Use it for nothing else.
2. In your **main** mailbox, Settings → Forwarding and POP/IMAP → Add a forwarding
   address → the agent mailbox. Confirm the code Google sends there. Leave forwarding
   itself off; filters do the forwarding.
3. Still in the main mailbox, create two filters (Settings → Filters → Create a new
   filter), each with **Forward it to** the agent mailbox:
   - `to:(you+jobs@example.com)`: everything sent to your plus-address (your own address with `+jobs`). Use that
     address on application forms, so employer replies reach the agent mailbox too.
   - `from:(jobalert.indeed.com OR jobs-noreply@linkedin.com)`: the job alerts. Add <!-- privacy-check: allow (public alert sender) -->
     the alert senders you use. The plugin skips mail that fails DMARC; a forward keeps
     the sender's DKIM signature, so alerts should pass. If the dry run in part C
     reports "skipping spoofed/unauthenticated email", forward from that sender
     another way.
4. In the **agent** mailbox, one filter: the same `from:(...)` → **Skip the inbox** and
   **Apply the label** `Job Alerts` (create it).
5. Create your job alerts on the boards (Indeed, LinkedIn, ...) with your main address.

### B. A read-only key for the agent mailbox

Do these signed in as the **agent** mailbox.

1. Open <https://console.cloud.google.com>, create a project (any name).
2. APIs & Services → Library → **Gmail API** → Enable.
3. Google Auth Platform → Get started. App name: anything. Audience: **External**.
   Your contact address: the agent mailbox.
4. Audience → **Publish app** (status "In production"). Do not skip this: while the
   app is in "Testing", Google expires the refresh token after 7 days and the alerts
   stop arriving. You do not need Google's verification for your own use (it is capped
   at 100 users); you only see a warning screen once, in step 7.
5. Clients → Create client → Application type **Desktop app** → Create. Copy the
   client ID and the client secret.
6. Put them in `.env` in your data folder (it is git-ignored; keep it to yourself):

   ```sh
   GMAIL_CLIENT_ID=....apps.googleusercontent.com
   GMAIL_CLIENT_SECRET=...
   ```

7. In this folder, run `CAREER_OPS_ROOT=<your data folder> bin/gmail-token`. Open the link it prints in a browser signed in to the agent
   mailbox. Google shows "Google hasn't verified this app": Advanced → Go to (your
   app). Allow read access. The script saves `GMAIL_REFRESH_TOKEN` in the same `.env`
   and never prints it.

### C. Turn the plugins on

1. **Job alerts:** the `job-alerts` plugin reads Indeed and LinkedIn alert emails and
   adds one lead per job, with its own title, company and place. Until it is in the
   career-ops registry (#8238), clone
   <https://github.com/SalvadorCorreia/career-ops-plugin-job-alerts>, copy its
   `manifest.json`, `*.mjs` and `skill.md` into `plugins.local/job-alerts/` in your data
   folder, and run `node plugins.mjs trust job-alerts` in the career-ops folder. In
   `config/plugins.yml` in your data folder:

   ```yaml
   plugins:
     job-alerts: { enabled: true, label: "Job Alerts", days_back: 7 }
   ```

2. Check it, in the career-ops folder: `node plugins.mjs run job-alerts --dry-run`
   prints how many
   messages it read, how many jobs it found, and why any message was skipped. Then run
   it without `--dry-run`, or add it to the daily run (below).
3. **Phone alerts** (optional): the `ntfy` plugin. Install the ntfy app, subscribe to a
   topic name nobody will guess, put `NTFY_TOPIC=<name>` in your data folder's `.env`,
   install <https://github.com/SalvadorCorreia/career-ops-plugin-ntfy> the same way, add
   `ntfy: { enabled: true, title: "career-ops" }` to `plugins.yml`, and test with `node plugins.mjs run ntfy notify "test"`.
4. The bundled `gmail` plugin can stay off: for these alerts it finds no titles (see
   Known gaps).

### D. Every day

`scan.mjs` does not run ingest plugins. Schedule the scan the way career-ops'
`docs/AUTOMATION.md` describes, with `node plugins.mjs run job-alerts` after it.

### E. Sort employer replies (the `mailbox` mode)

Application mail (the `+jobs` filter in part A) reaches the agent mailbox. career-ops'
`mailbox` mode reads it through **your AI CLI's own Gmail connector**, sorts each thread
into `career-ops/To do`, `career-ops/Applications`, `career-ops/Needs review` or
`career-ops/To delete`, proposes tracker updates from what employers wrote, and lists
the day's to-dos. It never sends, replies or deletes on its own; deleting the
`To delete` queue needs your yes in a session.

1. In Claude (claude.ai → Settings → Connectors), connect **Gmail** signed in as the
   **agent** mailbox. Claude Code uses the same connector.
2. The mode is in review upstream (career-ops PR #8303, with the optional status
   labels in #8962) and not in a release yet. Until it is, check out the PR branch
   in `.mailrun/` inside this folder (gitignored) and point this script at it.
   `feature/mailbox-status-labels` has both PRs; use `feature/mailbox-mode` if you
   do not want status labels:

   ```sh
   git clone --branch feature/mailbox-status-labels https://github.com/SalvadorCorreia/career-ops .mailrun
   (cd .mailrun && npm install --ignore-scripts)
   echo "mailbox_checkout: $PWD/.mailrun" >> ~/.config/job-hunting-suite/config.yaml
   ```

   If you already have a career-ops fork checked out, `git worktree add <suite>/.mailrun
   feature/mailbox-status-labels` from it works too.

   Status labels are off unless `config/profile.yml` in your data folder has:

   ```yaml
   mailbox_status_labels:
     enabled: true
     prefix: "career-ops/Status"   # keeps every label under career-ops/
   ```

   Once a career-ops release has `modes/mailbox.md`, update your career-ops
   (`npm run update`), use the mode there, and delete `.mailrun/` and this script.
3. Try it by hand: open your AI CLI in `.mailrun` with `CAREER_OPS_ROOT` set to your
   data folder, then ask for the `mailbox` mode. It shows the label changes and asks
   before applying them.
4. Every day: schedule `bin/mailbox-run` (cron or a systemd timer) and set `data_root:`
   in `~/.config/job-hunting-suite/config.yaml`. A scheduled run has nobody to ask, so it
   applies the label changes on its own (and only those); undo a day with
   `node mailbox.mjs undo <YYYY-MM-DD>`. Its log is `logs/<date>-mailbox.log` in your data
   folder; a failed run sends a phone alert.
5. In Gmail, from any device: archive a `To do` thread when it is handled, star one to
   ask the agent for help. Tracker updates wait in `node reply-watch.mjs` for your yes.

### Known gaps

- **The bundled `gmail` plugin and alert emails.** It names a lead after the email's
  subject when it reads "Role at Company", and "Job lead (email)" otherwise; then your
  `portals.yml` title filter applies. Indeed and LinkedIn alert subjects do not read
  that way, so on 2026-12-01 all 13 alerts of a week gave it **no leads at all**, and
  its decoding broke every Indeed job link (fixed upstream in #8230). Use `job-alerts`.
- **Sponsored Indeed jobs** link through an ad token with no job id, so `job-alerts`
  counts them in its output instead of adding them.
- **Token revoked.** If Google revokes the token (password change, six months unused),
  run `bin/gmail-token` again.

