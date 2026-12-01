# Mail setup

Job alert emails into career-ops, read by code from a mailbox used only for this. Part 1
is the setup, step by step. Parts 2 onwards explain the owner's earlier setup and the open
design choices for sorting employer replies (roadmap phase 4).

## Set it up

About 20 minutes, once. You need a Gmail account for your job search (your main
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
6. Put them in `career-data/.env` (it is git-ignored; keep it to yourself):

   ```sh
   GMAIL_CLIENT_ID=....apps.googleusercontent.com
   GMAIL_CLIENT_SECRET=...
   ```

7. Run `bin/gmail-token`. Open the link it prints in a browser signed in to the agent
   mailbox. Google shows "Google hasn't verified this app": Advanced → Go to (your
   app). Allow read access. The script saves `GMAIL_REFRESH_TOKEN` in the same `.env`
   and never prints it.

### C. Turn the plugins on

1. **Job alerts:** the `job-alerts` plugin reads Indeed and LinkedIn alert emails and
   adds one lead per job, with its own title, company and place. Until it is in the
   career-ops registry, copy it from the owner's `career-ops-plugin-job-alerts`
   repository into `career-data/plugins.local/job-alerts/` (`manifest.json`, `index.mjs`,
   `_*.mjs`, `skill.md`). After you update those files, run
   `bin/career-ops plugins.mjs trust job-alerts`, or career-ops refuses to load the
   changed copy. In `career-data/config/plugins.yml`:

   ```yaml
   plugins:
     job-alerts: { enabled: true, label: "Job Alerts", days_back: 7 }
   ```

2. Check it: `bin/career-ops plugins.mjs run job-alerts --dry-run` prints how many
   messages it read, how many jobs it found, and why any message was skipped. Then run
   it without `--dry-run`, or add it to the daily run (below).
3. **Phone alerts** (optional): the `ntfy` plugin. Install the ntfy app, subscribe to a
   topic name nobody will guess, put `NTFY_TOPIC=<name>` in `career-data/.env`, copy
   the owner's `career-ops-plugin-ntfy` repository into
   `career-data/plugins.local/ntfy/`, add `ntfy: { enabled: true, title: "career-ops" }`
   to `plugins.yml`, and test with `bin/career-ops plugins.mjs run ntfy notify "test"`.
4. The bundled `gmail` plugin can stay off: for these alerts it finds no titles (see
   Known gaps). More plugins: [plugins.md](plugins.md).

### D. Every day

`scan.mjs` does not run ingest plugins, so schedule both. On Linux, a systemd user
service (`~/.config/systemd/user/career-ops-scan.service`) with a timer at 09:00:

```ini
[Service]
Type=oneshot
WorkingDirectory=/path/to/job-hunting-suite
ExecStart=/path/to/job-hunting-suite/bin/career-ops scan.mjs
ExecStart=-/path/to/job-hunting-suite/bin/career-ops plugins.mjs run job-alerts
```

macOS and Windows: career-ops' `docs/AUTOMATION.md`.

### Known gaps

- **The bundled `gmail` plugin and alert emails.** It names a lead after the email's
  subject when it reads "Role at Company", and "Job lead (email)" otherwise; then your
  `portals.yml` title filter applies. Indeed and LinkedIn alert subjects do not read
  that way, so on 2026-12-01 all 13 alerts of a week gave it **no leads at all**, and
  its decoding broke every Indeed job link (fix offered upstream). Use `job-alerts`.
- **Sponsored Indeed jobs** link through an ad token with no job id, so `job-alerts`
  counts them in its output instead of adding them.
- **Token revoked.** If Google revokes the token (password change, six months unused),
  run `bin/gmail-token` again.

---

The rest of this file was written on 2026-11-30 to decide roadmap phases 2 and 4: the
owner's earlier setup in general terms (no addresses), what career-ops offers, and the
open design choices.

## 1. Today (job-hunter)

Two mailboxes:

- **Your main mailbox.** CVs carry your plain address. Application forms get a
  plus-address (`you+jobs@...`). A Gmail filter forwards everything sent to the
  plus-address to the agent mailbox. You forward by hand anything a person sends to your
  plain address about a job, and your own replies, so the agent sees both sides.
- **The agent mailbox**, used only for automation. Claude reads it through the Gmail
  connector of your Claude account. Gmail filters there put job-board alerts under
  `Job Alerts` (and personal marketplace alerts under their own label). Everything else
  lands in the inbox until a run sorts it.

Two daily runs read it, both Claude Code sessions started by systemd timers:

| Run | Skill | Reads | Does |
|---|---|---|---|
| Research, daily | `job-research` | the `Job Alerts` label | `research-add.py` turns alert emails into postings to rate, next to the scanned sources |
| Inbox, 09:00 | `inbox-sync` | new mail outside the alert labels | a read-only reader agent sorts each email; code checks it; labels go on (`Applications/Ongoing`, `Offers`, `Past/...`, `Needs review`, `To delete`); proposals for outcomes; Application notes in the vault updated after your OK; a report page and a phone alert (ntfy) with counts only |

You tell it things from any device, in Gmail: archive = handled, star = help me, an
`Applications/Past/...` label = that outcome, `To delete` = junk.

```mermaid
flowchart LR
  forms["Application forms<br>you+jobs@"] --> main
  people["Recruiters writing<br>to your plain address"] --> main
  boards["Job boards' alerts"] --> agentbox
  main["Your main mailbox"] -- "filter: +jobs" --> agentbox
  main -. "you forward by hand" .-> agentbox
  agentbox["Agent mailbox<br>Job Alerts label + inbox"]
  agentbox -- "Gmail connector" --> research["job-research<br>research-add.py"]
  agentbox -- "Gmail connector" --> inbox["inbox-sync<br>reader, checker, labels"]
  research --> vault["Vault: Positions"]
  inbox --> notes["Vault: Applications"]
  inbox --> phone["Report page,<br>ntfy alert"]
```

## 2. What career-ops already has

- **`gmail` plugin** (bundled, `ingest` hook): reads one label through the Gmail API,
  keeps only mail that passes DMARC, pulls the job URLs out and the engine adds them to
  `data/pipeline.md`. No model involved. It needs `GMAIL_CLIENT_ID`,
  `GMAIL_CLIENT_SECRET` and `GMAIL_REFRESH_TOKEN` in `.env`: an OAuth "Desktop" client
  from a Google Cloud project, and a refresh token from one consent flow. It is a
  reference seed: it only takes security and compatibility fixes; new features belong
  in a successor plugin.
- **LinkedIn alerts:** saved alert emails dropped into `data/linkedin-alerts/`, read by
  the 15-minute scan worker (`docs/LINKEDIN_ALERTS.md`), or pasted on the dashboard.
  No Google account needed.
- **Reply proposals** (`docs/REPLY_PROPOSALS.md`, v1 draft): career-ops reads JSON files
  dropped in `data/reply-proposals/`, one per email, each proposing a status change for
  one tracker row with a quote as evidence. You confirm each one before the tracker
  changes. career-ops ships the reader but no producer: anything may write the files,
  as long as it follows the contract (exact tracker row, status ids from
  `templates/states.yml`, the Gmail message id).
- **`notify` hook** for plugins, and `followup-cadence.mjs` for applications with no
  reply.

## 3. After the move

The two mailboxes and the plus-address stay exactly as they are. What reads the agent
mailbox changes, one part at a time.

| Today | After | Phase |
|---|---|---|
| `job-research` reads `Job Alerts` through the connector | the `gmail` plugin reads `Job Alerts` through the Gmail API, as part of the scheduled scan; LinkedIn alerts can also go through the mail drop | 2 |
| `inbox-sync` sorts mail and updates vault Application notes | the same sorting, but its outcomes become reply proposals for the career-ops tracker (P4) | 4 |
| Report page and ntfy alert | kept by P4, or a `notify` plugin | 4 |
| Vault Application notes | career-ops tracker and `status-log.tsv` | 3 |

```mermaid
flowchart LR
  main["Your main mailbox"] -- "filter: +jobs" --> agentbox["Agent mailbox"]
  boards["Job boards' alerts"] --> agentbox
  agentbox -- "Gmail API, read only<br>label: Job Alerts" --> gmail["gmail plugin"]
  gmail --> pipeline["career-ops pipeline<br>scan, evaluate"]
  agentbox -- "P4: sorts new mail" --> p4["Mail sorting<br>labels, report, alert"]
  p4 -- "data/reply-proposals/*.json" --> confirm{"You confirm"}
  confirm --> tracker["career-ops tracker"]
```

## 4. Choices to make before building P4

1. **How P4 reads and understands mail.** inbox-sync works because a model reads each
   email (a rejection rarely says "rejected"). A career-ops plugin is plain code, with
   no model. Options:
   - **a. Keep the model step outside the plugin:** inbox-sync, moved into the suite or
     kept as a small Claude Code skill, writes reply proposals instead of vault notes.
     Quickest, keeps everything that works today, but it stays our code and needs Claude.
   - **b. A career-ops mode** (an agent instruction file, like `apply`) that sorts mail
     and writes proposals, contributed upstream. Every career-ops user gets it, but it
     must work with any agent CLI and any mail access, not only Claude's connector.
   - **c. A code-only plugin** with rules for the obvious cases (calendar invites,
     known ATS senders, "unfortunately") and everything else to "needs review". Works
     for anyone, catches less.
   **Decided 2026-12-01: b**, built in the suite while the upstream issue is open (roadmap
   P4), with the phone alert as its own ntfy plugin (P18).
2. **One way into Gmail or two.** Claude's connector needs no setup but only works in
   Claude; the Gmail API needs the OAuth setup once but works for any tool. The `gmail`
   plugin needs the API either way. Labelling mail (P4) needs a wider scope than reading
   alerts (`gmail.modify` instead of `gmail.readonly`); never `send`.
3. **The OAuth token's lifetime.** A Google Cloud app left in "Testing" may issue refresh
   tokens that expire after a few days; publishing it for personal use avoids that.
   **Check Google's current rule before writing the setup steps.**

## 5. How your skills fit

| Skill today | After the move |
|---|---|
| `job-research` | career-ops `scan` (scheduled) + `gmail` plugin + evaluation modes |
| `inbox-sync` | stays running until P4 replaces it (choice 1) |
| `tailor-cv` | career-ops `pdf` / `latex` modes with your `_custom.md` rules |
| `apply` | career-ops `apply` mode; the suite's opt-in submit later (phase 6) |
| `profile-import`, `profile-interview` | career-ops `intake`, `expand`, `master-profile` |
| `values-interview` | none yet; facts-first scoring is RFC #1356 (P6) |
