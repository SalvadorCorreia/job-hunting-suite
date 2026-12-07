# Auto-apply: what exists, and what it means for us

Research of 2026-12-07. Question: is there an auto-apply tool reliable and well maintained
enough to adopt instead of building our own, and if not, what should ours be built on?

Short answer: nothing out there sends reliably, by its own measurements.

## Decision (2026-12-07): automatic Submit is shelved

The person presses Submit, always. Forms are filled by **career-ops' `apply` mode**, not by
a suite tool. Estimated chance of a true auto-apply (sends on its own, correct and accepted
at least 95% of the time across the sites applied to): **10 to 15%**. The main reasons:

- Bot checks, captchas and employer spam protection (Ashby, DataDome) are the site's
  decision; getting past them would be evasion, which neither career-ops nor this suite does.
- No existing tool shows reliable sending; the best maintained one measures one send per site.
- Open questions need the person's judgement, and a wrong or automated-looking application
  costs more than the minute a review takes.

Kept: the [findings log](auto-apply-findings.md), one line per problem met while filling.
Dropped until there is a reason to restart: the confidence score and the opt-in issue
reports described below, and any work on sending. Revisit only if a site's logged fills
show no deduction that cannot be fixed.

## The landscape

| Tool | Kind | Who presses Submit | Evidence of reliability | Fit for us |
|---|---|---|---|---|
| [career-ops `apply` mode](https://github.com/career-ops-hq/career-ops) | Open source, agent fills in a Playwright browser | **The person, always** (README "Human-in-the-Loop", `AGENTS.md`, `docs/APPLY_AUTOFILL.md`) | Field-tested quirks for Ashby, Greenhouse, Lever, Workable in `modes/apply.md`; used daily by many | **The base.** Same data, same tracker, maintained upstream |
| [AIHawk](https://github.com/feder-cr/Jobs_Applier_AI_Agent) (32k stars, MIT, active) | Open source app, AI fills and sends on the company's own form | The tool | Its own [sites page](https://github.com/feder-cr/Jobs_Applier_AI_Agent/blob/main/docs/sites.md) says "sent and confirmed" rests on **one send per site**: "treat it as 'it can send', not 'it sends reliably'". Workable: sent, not confirmed. SmartRecruiters and Paylocity: reach Submit, not always | Not as is: sends by itself; "a form no longer stops at what the CV does not say" (the model answers what you never stored); clicks captcha boxes; runs on a paid model router through a referral link |
| [Simplify Copilot](https://help.simplify.jobs/articles/2415391-using-copilot-to-autofill-applications) | Closed browser extension | The person | Vendor claims 80% of application sites, 500k+ users, 4.9 stars; no independent test found | Proof that "fill, then you submit" is what works at scale. Closed, own profile store, not career-ops' data |
| LazyApply, JobCopilot, Massive, Sonara | Paid services that send | The service | Review sites report wrong dropdown answers, skipped questions, incomplete sends, applications to fraudulent postings; Trustpilot around 1.7 to 2.4 for several ([Jobscan](https://www.jobscan.co/blog/auto-apply-job-tools/), [noxjobs on Sonara](https://noxjobs.com/compare/sonara-ai-review-application-failure-rate)). Sources are partly vendor-affiliated | No |
| Small open-source Playwright bots ([april-hpxd/auto-apply](https://github.com/april-hpxd/auto-apply), [sids202001/autonomous-ai-job-scout](https://github.com/sids202001/autonomous-ai-job-scout), [shankswhite/JobApplyAgent](https://github.com/shankswhite/JobApplyAgent), [LdwS123/applybot](https://github.com/LdwS123/applybot), [webdev0814/ats-auto-apply](https://github.com/webdev0814/ats-auto-apply)) | One-person projects, 0 stars | Mixed; several stop before Submit or add a pre-submit check | None published | Ideas only (persistent profile for Greenhouse device trust; a pre-submit verification gate; LLM mapping of custom forms) |

## Around career-ops itself

None of the 15 plugins in career-ops' registry (`plugins-registry/`, checked against upstream
`main` on 2026-12-07) fills or sends forms, and [docs/PLUGIN_REVIEW.md](https://github.com/career-ops-hq/career-ops/blob/main/docs/PLUGIN_REVIEW.md)
rules out "auto-submit, blind-apply". What exists sits outside the registry:

| Project | What it adds | State | Worth |
|---|---|---|---|
| [lindseyfeng/career-ops-autofill](https://github.com/lindseyfeng/career-ops-autofill) | Companion: reads each form's questions **from the public Greenhouse and Ashby APIs** (Lever: its `/apply` page) without a browser, drafts answers, then a **Chrome extension in your own Chrome** fills every field, checks each answer stuck, shows a green/red panel. Never clicks Submit | 2 stars, one push (2026-10-20), **no licence** (the code cannot be reused; the ideas can) | **High, as a design.** Its reason matches what we saw: "Automated browsers get flagged by ATS anti-abuse systems; your own Chrome with you clicking Submit does not look like a bot because it isn't one" |
| [jowinjestine/career-ops](https://github.com/jowinjestine/career-ops) | Fork whose `apply` fills via Playwright or ATS APIs and submits after your confirmation | MIT, active, 0 stars; a fork, so it drifts from upstream | Low: a fork, not an add-on |
| [kenneth-19p/career-ops](https://github.com/kenneth-19p/career-ops), [MohammadKazmi2003/career-ops-apply-bot](https://github.com/MohammadKazmi2003/career-ops-apply-bot) | Forks adding auto-apply | 0 stars, idle since mid-2026 | Low |
| [hadiahmad06/auto-apply-engine](https://github.com/hadiahmad06/auto-apply-engine) | Despite the name, its README is career-ops' own (never submits) | MIT, 2 stars, days old | None |

Two ideas from this are better than anything in `bin/apply`:

1. **Read the form from the ATS's public API before opening any page.** Greenhouse and
   Ashby publish every question, its type, options and whether it is required. Missing
   answers show up in the morning, not halfway through a form, and no browser is involved.
2. **Fill in the person's own browser, through an extension.** It removes the bot signals
   at the root (Ashby's spam protection, DataDome), and Submit is naturally the person's.

## What the sites do about it

- **Ashby** lets each employer set [spam protection](https://docs.ashbyhq.com/job-board-application-spam-protection) that tries to tell a person from a bot, warns that strict settings reject real candidates, and runs [fraud detection](https://docs.ashbyhq.com/candidate-fraud-detection) on new applications. Our 2026-12-06 `--submit` on Ashby ended with no application; the person's click in the same browser went through.
- **Greenhouse** emails a security code after the first Submit (seen 2026-12-06).
- **SmartRecruiters** served a DataDome bot check to the automated browser (2026-12-07).
- **Employers** are changing processes because of AI applications: Greenhouse's 2026 survey says 86% did; recruiters look at intent (one matched role, or the whole career track sprayed) ([LHH](https://www.lhh.com/en-us/insights/ghost-candidate-problem), [HR Dive](https://www.hrdive.com/news/job-candidates-ai-usage-is-obscuring-their-viability-report-finds/875232/)). An application that looks automated can cost more than it gains.

## What this means

1. **Adopt, don't build, the filling.** career-ops' `apply` mode gets the real-world use and
   feedback; `bin/apply` was a one-person port. Our work is measuring it and sending fixes
   upstream, not keeping a second filler alive.
2. **No adoptable sender exists.** The best-maintained one (AIHawk) measures one send per site
   and answers questions you never stored. Adopting it would trade our "never guess" rule
   for speed.
3. **Some blockers are not ours to fix.** An employer's Ashby spam setting, a bot check, an
   emailed code: these are the site deciding a person must be present. Working around them
   would be evasion, which neither career-ops nor this suite does.

## Confidence score for an automatic Submit (proposal, shelved)

One number per site, from real fills logged in [auto-apply-findings.md](auto-apply-findings.md):
start at 100% and subtract, for each kind of failure, the share of logged fills it hit.
Every deduction is listed and marked **fixable** (by us, upstream, or the person's answer
sheet) or **not fixable** (the site's decision).

| Deduction (example kinds) | Fixable? |
|---|---|
| A required question with no stored answer | fixable: answer sheet |
| A field filled wrong or left empty (picker, toggle, redraw) | fixable: career-ops fix upstream |
| No confirmation seen after a send | fixable: confirmation wording per site |
| Emailed security code | fixable only with an opt-in mailbox reader |
| Bot check, captcha, employer spam protection | **not fixable**: the person must be present |

Automatic Submit is only worth discussing for a site whose score, over a stated number of
real fills, has no "not fixable" deduction left. Until then the person presses Submit.

## Opt-in problem reports (proposal, shelved)

When an agent filling a form for someone who **opted in** hits a problem, it opens an issue in
this repository so the fix can be found and sent upstream.

- **Off by default.** Turned on with one config line, off by deleting it. The first report
  of each run is shown to the person before it is sent.
- **What is sent:** the site's host and ATS, the field type and its label wording, what
  happened, which tool and version. **Never** answers, names, contact details, the CV,
  screenshots, the posting text or the employer's name.
- **Where:** an issue template in this repository with a fixed form, so reports can be
  grouped per site into the deductions above.
- **Who reads them:** the owner triages; anything in career-ops' own fill becomes a
  career-ops issue or PR.

## Next steps (as planned before the decision)

1. Use career-ops' `apply` mode for the next real applications and log every problem in
   [auto-apply-findings.md](auto-apply-findings.md), in the same format.
2. After about ten logged fills, compute the first per-site scores.
3. Decide what happens to `bin/apply`: keep its `--hold` watcher (records Applied when a
   confirmation shows) as a small add-on to career-ops' fill, or retire it.
4. Weigh the two ideas above for career-ops itself: questions from the ATS APIs (an
   upstream PR to `apply` mode), and an own-browser extension (a registry plugin, if review
   allows a fill-only extension). Ask the career-ops-autofill author about a licence first.
5. Design the opt-in report in detail (issue template, config switch, review step) once the
   log shows which fields matter.
