# Auto-apply findings

What went wrong, site by site, each time `bin/apply` met a real form. The list is the
to-do for sending without a person ever being reliable. No personal data: site, symptom,
cause, fix status.

career-ops itself never submits (README "Human-in-the-Loop", `AGENTS.md`,
`docs/APPLY_AUTOFILL.md`), and its plugin review rules out auto-submit. Sending stays an
opt-in suite feature, and `--hold` (you press Submit) is the default way to use it.

## Status key

- **fixed**: covered by a test in `tests/test_apply_browser.py` or `tests/test_apply.py`
- **open**: not handled yet
- **by design**: the tool stops and leaves it to you

## Ashby (jobs.ashbyhq.com)

| Date | Symptom | Cause | Status |
|---|---|---|---|
| 2026-12-06 | `--submit` ended `unclear`, nothing received | Form still showing after the click. career-ops' notes: Ashby can reject a Playwright-controlled browser as spam | open: use `--hold`; the person's click in the same browser was accepted |
| 2026-12-06 | CV uploaded twice | The "autofill from resume" box got the CV as well as the Resume field | fixed |
| 2026-12-07 | Fill timed out after 30 s | The autofill upload redraws the form; field markers are lost | fixed: uploads first, then scan again and fill |
| 2026-12-07 | Required Location left empty | A place picker whose only text is the placeholder "Start typing..." | fixed: placeholder is not a label; picker takes a suggestion in the answer's country |
| 2026-12-07 | Yearly salary question got the monthly figure | Rule matched "salary ... yearly", not "Yearly ... Salary" | fixed |
| 2026-12-07 | Start date filled with a date already past | Stored `available_from` was old | fixed: a past date becomes "Immediately" (today for a date input) |
| 2026-12-07 | Required Yes/No questions left empty | Toggle buttons over a hidden box; the label points at the box's name | fixed: answered from the answer sheet only; a required one with no stored answer stops |

## Greenhouse (job-boards.greenhouse.io)

| Date | Symptom | Cause | Status |
|---|---|---|---|
| 2026-12-06 | `--submit` ended `needs_answer ['Security code', ...]` | Greenhouse emails an 8-digit code after the first Submit | by design: with `--hold` the person types the code; reading it from the mailbox is open |

## SmartRecruiters (jobs.smartrecruiters.com, oneclick-ui)

| Date | Symptom | Cause | Status |
|---|---|---|---|
| 2026-12-06 | `filled` but every field empty | Fields live in web components (shadow DOM); the scan saw only the photo upload | fixed in tests; not yet seen working on the real site |
| 2026-12-06 | CV went into "Upload profile image" | An unlabelled first upload got the CV | fixed |
| 2026-12-07 | Bot check (DataDome) instead of the form; the page can close itself | Automated browser detected | by design: `captcha`; with `--hold` the person clears it, then the form is filled |

## Answer sheet

| Date | Symptom | Cause | Status |
|---|---|---|---|
| 2026-12-06 | "Do you require a visa?" answered Yes | A `visa` pattern meant for "authorised to work" matched it | fixed in the answer sheet (a `require ... visa` row first); a general guard is open |

## The tool itself

| Date | Symptom | Cause | Status |
|---|---|---|---|
| 2026-12-07 | A second run fails to start (Chrome exit code 21) | The held browser still has the tool's profile open | open: say so clearly; a scan can use `JOB_HUNTING_SUITE_APPLY_PROFILE=<other dir>` |
