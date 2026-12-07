# 7. Apply and track

Per job, in an agent session.

## Apply

Ask the agent to apply ("apply to #12", `apply` mode). It:

1. checks the posting is still open, is the one in the report, and is not on your
   `data/blacklist.md`;
2. opens the form in a browser it launches (not your own browser profile) and fills it
   from the tailored CV, `cv.md`, your profile and the report;
3. warns before a knock-out question or one an employer may not ask;
4. **stops before Submit.** You read the form and press Submit yourself, then tell the
   agent; it records the application.

Answers you give once are saved in the report and reused for the next form. Applying by
email instead: the `email` mode drafts the message; it never sends it.

Auto-submit is not part of career-ops, by design. The kit has an opt-in one, in
testing: [10. Auto-apply](10-auto-apply.md) and [`../extras.md`](../extras.md).

## The tracker

- `data/applications.md` in your data folder: one row per posting, with status, report, CV and
  link. The dashboard shows the same.
- Change a status without the agent:
  `node set-status.mjs <# or company> <state> --note "..."`. States:
  Evaluated, Applied, Responded, Assessment, Interview, Offer, Rejected, Discarded.
- Follow-ups: `node followup-cadence.mjs` lists who to chase and when.
- Employer replies: with [5. Mail](05-mail.md) part E, proposed status changes wait in
  `node reply-watch.mjs` for your yes.
- Applications from a spreadsheet or another tracker:
  `node import-tracker.mjs export.csv` (dry run first, then `--confirm`).

Next: [8. Interviews](08-interviews.md).
