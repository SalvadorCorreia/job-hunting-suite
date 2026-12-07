# 10. Auto-apply (optional, off by default)

`bin/apply` fills application forms with code from your stored answers and uploads the
row's tailored CV. With your opt-in it also presses Submit and marks the tracker row
Applied. It costs no AI tokens.

career-ops' own `apply` mode ([guide 7](07-apply-and-track.md)) never presses Submit.
This tool exists for the forms where every question already has a stored answer.

**Status:** in testing. Before it is recommended, it has to pass a check against
career-ops' `apply` on real forms (the suite roadmap, phase 6). Until then, use `--scan`
and fill-only runs, and send by hand.

Time: 15 minutes once, then seconds per job.

## What it will and will not do

- It works only on tracker rows in state **Evaluated** that have a URL and a CV PDF.
- The CV is the one named in the tracker's PDF cell, or in `data/pdf-index.tsv` (kind
  `cv`) for the row's report. It never picks the newest file in `output/`: that file
  may be for another role at the same company.
- If a required question has no stored answer, it stops and sends nothing. It never
  guesses.
- It never ticks a box that states a fact about you ("I have the right to work...",
  "I will not need a visa...") unless your answer sheet says Yes to it. Optional boxes
  (newsletter, talent pool, "keep my CV") stay unticked.
- It never types a password, and it never tries to get past a captcha or a bot check.
  `--wait-captcha` leaves the captcha and the Submit click to you.
- It uses its own Chrome profile, not your normal browser.

## 1. Install

You need Google Chrome. Then run:

```sh
scripts/install-apply.sh      # Playwright in ~/.local/share/job-hunting-suite/venv
```

## 2. Your answer sheet

The answer sheet is `data/application-answers.md` in your data folder. It has three parts:

- Front matter: one line per common field (`first_name`, `email`, `phone`, `city`,
  `salary_yearly`, `available_from`, `english_level`, `linkedin`, ...). Leave a field
  empty, and a form that requires it stops.
- `## Questions`: a table of `| pattern | answer |`. The pattern is a regular expression
  matched against the question, lowercased and without accents. It wins over the
  fields. `skip` means leave it empty, and a required question then stops the run.
  `@free_text` means paste the `## Free text` section.
- `## Free text`: a short paragraph for "tell us about yourself" boxes. A run that sends
  it says so in the tracker note.

Example (invented person):

```markdown
---
first_name: Ada
last_name: Silva
email: ada@example.com
city: Coimbra
salary_yearly: 30000
---

## Questions

| pattern | answer |
|---|---|
| right to work|autorizacao de trabalho | Yes |
| worked (here|for us) before | No |
| how did you hear | skip |
| tell us|motivation | @free_text |

## Free text

Two sentences about you.
```

## 3. Try it without sending

```sh
bin/apply --scan 12           # tracker row 12: what each field would get, what is missing
bin/apply 12                  # fill it in a visible browser, take a screenshot, do not send
```

Screenshots go to `logs/apply/` in your data folder. Each scan prints a list of missing
answers. Add them to the answer sheet and scan again.

Sites that need an account: sign in once with `bin/apply --login https://site/`, then
close the window. The tool keeps that session in its own profile.

## 4. Fill, then you press Submit (no opt-in needed)

```sh
bin/apply --hold 12 14 15             # each form in its own tab, filled
bin/apply --hold --hold-minutes 30 12  # stop waiting after 30 minutes
```

Each form opens in its own tab of the tool's browser, filled. You check each one, fix
anything you want, and press Submit yourself. A security code the site emails, or a
bot check, is yours to finish in that tab. While the browser is open, the tool watches
the tabs: when a tab reaches a confirmation page, it marks that row **Applied**, with a
note saying you sent it. A tab you close without sending stays **Evaluated**. Close the
browser when you are done.

Some sites refuse a browser that a program controls (Ashby can treat the submission as
spam; SmartRecruiters can show a bot check instead of the form). If a site refuses,
apply in your normal browser and set the status by hand.

## 5. Turn sending on

Add this line to `~/.config/job-hunting-suite/config.yaml`:

```yaml
auto_apply: true
```

Then run:

```sh
bin/apply --submit 12 14
bin/apply --submit --wait-captcha 120 15    # you solve the captcha and press Submit
```

Each row prints one outcome. Only `applied` changes the tracker: the row becomes
**Applied** through career-ops' `set-status.mjs`, with a note saying `bin/apply` sent
it. `unclear` means the form was submitted but no confirmation appeared. Check the
site and set the status by hand; the tool never retries it. The full list of outcomes
is in `bin/apply --help`.

To turn sending off again, remove the line or set `auto_apply: false`.
