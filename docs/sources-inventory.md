# European job sources: what career-ops lacks

Candidates for contribution C1. Checked against career-ops `main` on 2026-11-23
(`providers/`, `docs/SOURCE_INDEXING_LOG.md`, issues and PRs). Re-check before building
any of them (roadmap rule 7).

## Step 1: sources job-hunter already vetted

job-hunter's `sources/catalogue.json` lists 19 sources. career-ops already has
`landingjobs`, `thehub`, `arbeitnow`, `himalayas`, `remotive`, `remoteok`, `jobicy`,
`arbeitsagentur`, `platsbanken` (JobTech, Sweden) and `wttj`, plus ATS providers for
company watch lists. LinkedIn and Glassdoor stay out (login, terms). EURAXESS has no feed.

| Source | Country | Access | Status upstream | Verdict |
|---|---|---|---|---|
| Jobindex | DK | Official RSS, no key | Never proposed on its own (only inside the closed multi-feature PR #1826) | **Ready for a provider PR** |
| Le Forem (ODWB open data) | BE (Wallonia) | Open data API, CC BY-SA 4.0, titles only | Nothing | Anonymous quota (10,000 calls a day) was exhausted on 2026-11-23: unreliable without a free key. Keyed, so issue first |
| ITJobs.pt | PT | Free API key | Nothing | Keyed: issue first |
| Adzuna | 10 EU countries and GB | Free API key | Nothing | Keyed: issue first; may be routed to a plugin |
| freehire | Global aggregator | Public API | The operator's own plugin is in review (#5286) | Leave to its operator |

### Jobindex against the Source Indexing Policy

- **Rule 1:** every item names its employer in the title; free to read and apply.
- **Rule 2:** the RSS links to the Jobindex page (`/vis-job/<id>`); that page carries the
  employer's own application link (for example an `hr-manager.net` ATS link).
- **Rule 3:** the feed is sorted by date and pages with `page=N`, so the provider can read
  the whole inventory for a query.
- **Rule 6:** public, no login, no CAPTCHA. `robots.txt` disallows `/jobsoegning*page=`,
  which also matches the RSS path; since 2026-11-08 that is not a gate upstream.

### Route upstream

`providers/ADDING_A_PROVIDER.md` asks for a source proposal issue
(`.github/ISSUE_TEMPLATE/source-proposal.yml`) before code when a board is run by an
operator or its eligibility is not obvious. Non-operators propose sources too (wellfound,
jobspresso), and an issue opened together with its PR is common (jobs.cz: issue #5627,
PR #5631). Plan: build the provider, its test file and its `docs/SOURCE_INDEXING_LOG.md`
entry, then open the issue and the PR in one sitting, after the owner's OK. Still to
measure at build time: whether the feed marks paid ads (items carry a `PaidJob` class)
and whether feed totals match the site (rule 3).

### Status (2026-11-23)

Provider, tests, `SUPPORTED_JOB_BOARDS.md` row and `portals.example.yml` lines are on
branch `feature/jobindex-provider` of the fork (not pushed). Live check: 205 postings for
`q=python`, the same as the site. Full upstream test suite green. Open question for the
maintainer (rule 5): 117 of those 205 are postings Jobindex collects from elsewhere,
some from other job boards. The maintainer closed techjobs.vn (#6471), a crawl of
employer careers pages, under rule 5, so the provider now keeps only the ads placed on
Jobindex (88 of 205) and counts the rest under `collected`. Source proposal
[#7677](https://github.com/career-ops-hq/career-ops/issues/7677) (posted 2026-11-23)
asks whether that is acceptable. The PR waits for that answer.

## Step 3: wider research (not done yet)

Public employment services (IEFP, EURES, France Travail, ...), national boards
(Net-Empregos, ...) and tech boards in the owner's target countries.
