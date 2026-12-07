# European job sources: what career-ops lacks

> **Still current (2026-11-29).** The source research behind our career-ops provider contributions. What is left: Adzuna (keyed, issue first), Le Forem (keyed), operator replies for Alerta Emprego and Tecnoempleo, and #7828 Net-Empregos in review.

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
| Jobindex | DK | Official RSS, no key | Own-ads-only provider merged 2026-11-27 (PR #7768) | **Merged** |
| Le Forem (ODWB open data) | BE (Wallonia) | Open data API, CC BY-SA 4.0, titles only | Nothing | Anonymous quota (10,000 calls a day) was exhausted on 2026-11-23: unreliable without a free key. Keyed, so issue first |
| ITJobs.pt | PT | Free API key; public RSS without one | Provider on the keyless RSS merged 2026-11-24 (PR #7687) | **Merged** (RSS, see Step 3) |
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

Merged 2026-11-27 as PR
[#7768](https://github.com/career-ops-hq/career-ops/pull/7768). Before that, live check: 205 postings for
`q=python`, the same as the site. Full upstream test suite green. Open question for the
maintainer (rule 5): 117 of those 205 are postings Jobindex collects from elsewhere,
some from other job boards. The maintainer closed techjobs.vn (#6471), a crawl of
employer careers pages, under rule 5, so the provider now keeps only the ads placed on
Jobindex (88 of 205) and counts the rest under `collected`. Source proposal
[#7677](https://github.com/career-ops-hq/career-ops/issues/7677) (posted 2026-11-23)
asked whether that is acceptable; the maintainer merged the own-ads-only provider.

## Step 3: wider research (2026-11-23)

Checked against career-ops `main`, its issues and PRs, `SUPPORTED_JOB_BOARDS.md` (including
"Evaluated, not supported") and `templates/portals.example.yml`. None of the sources below
is in career-ops or proposed there. Only public pages and feeds were read; nothing behind a
login or a bot check. Re-check all of it before building (roadmap rule 7).

Precedents that decide eligibility:
- **Free account to apply is fine.** Computrabajo and Magneto365 are listed although
  candidates register (free) to apply; rule 1 is about paying.
- **Collected postings are not.** techjobs.vn (#6471) was closed under rule 5: a crawl of
  other sites' postings. Boards that mix their own ads with collected ones need an
  own-ads-only provider (as done for Jobindex, #7677).
- **The devitjobs family went in as a direct PR** (GermanTechJobs, #6346), operator left
  for the maintainer to fill in.

### A. Ready to build

| Source | Access | Measured | Route |
|---|---|---|---|
| SwissDevJobs (CH), DEVITjobs UK, DEVITjobs NL | Board-wide RSS, same shape as GermanTechJobs (`{Role} @ {Company} [{salary}]`) | 362, 493 and 278 items, every one names its employer | Extend `providers/germantechjobs.mjs` (or one family provider) in a direct PR, citing #6346 |
| ITJobs.pt (PT, IT) | Public RSS `https://feeds.itjobs.pt/feed/emprego?limit=1000`, no key | 714 items, equal to the site total; all name the employer; newest first; robots `Crawl-delay: 1`; operator Red Maze (site footer) | Source proposal and PR together. Applying needs a free ITJobs account (Computrabajo precedent). Terms forbid mass or automated applications, which a provider does not do |

**Built 2026-11-23** (fork branches, rebased on career-ops `main`, full
`node test-all.mjs` green):
- `feature/devitjobs-family`: the germantechjobs provider reads SwissDevJobs, DEVITjobs UK
  and DEVITjobs NL through `feed_url`. Output on GermanTechJobs is unchanged (diffed on the
  live feed). DEVITjobs US left out: its 13 MB feed is above career-ops' 10 MB response cap.
  Opened as PR [#7685](https://github.com/career-ops-hq/career-ops/pull/7685).
- `feature/itjobs-provider`: `providers/itjobs.mjs`, 714 of 714 rows live; maps Empresa,
  Localidade, Modelo de trabalho and Tipo. Source proposal
  [#7686](https://github.com/career-ops-hq/career-ops/issues/7686); branch updated with that number, PR next.

**Built 2026-11-26:** Net-Empregos (PT, all sectors), `providers/netempregos.mjs` reading
category, area and search pages (18 a page), plus an opt-in `charset` in `_http.mjs` (the
pages are ISO-8859-1). Operator Cenário Virtual, Unipessoal Lda. Corrections to the earlier
row: robots.txt disallows `?*chaves=` (keyword search), not everything allowed; the RSS
holds the newest 1,000 offers, 17 hours on 2026-11-26. The site serves its login page for
~26 minutes after a fast walk, so pages go 1.5 s apart. Proposal
[#7827](https://github.com/career-ops-hq/career-ops/issues/7827), PR
[#7828](https://github.com/career-ops-hq/career-ops/pull/7828): changes requested on
2026-11-27 (CodeRabbit's four points), fixed in `e25b263d` and `2aa601b9`.

### B. Promising, one more check before building

| Source | What is known | Open point |
|---|---|---|
| Tecnoempleo (ES, IT) | 1,789 offers, server-rendered, `?pagina=N`; robots `Crawl-delay: 5` | robots.txt has `Disallow: /` for ClaudeBot, anthropic-ai, GPTBot and other AI agents (2026-11-26). Not read further; ask the operator first (email drafted 2026-11-27). Their no is a stop under rule 6 |
| Alerta Emprego (PT, all sectors) | Checked 2026-11-27: about 6,000 offers (504 pages of 12, `?p=N`), server-rendered cards with title, employer, place and expiry; robots allows `/ofertas` and the list, `Crawl-delay: 10`; operator Alerta Emprego, Lda. (terms); a separate "Featured" block of paid ads | 6 of 12 sampled offers apply "offsite" through `/me/job_applications/offsite`, behind a login and a robots `Disallow: /me`, so whether those are the employer's own ads or imports (rule 5) cannot be seen from outside. Ask the operator before building. A full walk at 10 s a page takes about 84 minutes |

### C. Not eligible, or blocked

| Source | Why |
|---|---|
| Expresso Emprego (PT) | Checked 2026-11-26: 10 of 25 sampled offers apply on hosco.com (`utm_medium=partnership`), imports from another board that list pages do not mark (rule 5); 1,964 offers, most of the rest Michael Page and Adecco feeds |
| emprego.pt (PT) | Checked 2026-11-27: 8 offers a page, no total stated (rule 3 cannot be audited), "Candidatar" needs an account and shows no employer link, footer "© 1999-2018". Not worth a provider |
| OLX Empregos (PT) | Checked 2026-11-27: a classifieds site; 12 of 52 links on the first page are paid "promoted" ads; many ads are by private people without an employer; terms are on a script-rendered help site, not read. Not pursued |
| trabalhar.pt, carreiras.pt | Parked domains for sale (2026-11-27) |
| Startup Portugal | No job board (`/jobs/` answers 404, 2026-11-27) |
| Teamlyzer (PT, IT) | Terms (updated 2026-10-15) forbid automated data collection without Teamlyzer's written consent, the ElEmpleo precedent. Only with that consent |
| IEFP (PT public employment service) | No offer names its employer, in the list or on the offer page (rule 1). Readable and free to apply otherwise |
| SAPO Emprego (PT) | Only the first page is server-rendered; further pages come from a JSON search behind an hCaptcha gate the site can switch on (rule 6). Not pursued |
| EURES (EU portal) | Public search API works, but it republishes the national employment services' vacancies (rule 5); the Portuguese item sampled named no employer |
| WeAreDevelopers (EU) | 281,921 jobs, mostly imported from other boards (`/jobs/ext/`); no filter for its own ads found |
| Europe Remotely, EU Remote Jobs | 403 and 520 on 2026-11-23 |
| Le Forem, ITJobs API, Adzuna | Adzuna and the ITJobs API need a key (ITJobs is covered by its keyless RSS above); Le Forem's anonymous quota ran out on 2026-11-23, so it is unreliable without one |
| freehire | Its operator's own plugin is in review (#5286) |

### D. Not checked enough yet

Relocate.me, EuroTechJobs (one of the EuroJobSites network), karriere.at, JustRemote,
jobs.ch (bot check seen), Duunitori (403), NAV arbeidsplassen (public feed with a published
token), Jobnet.dk, BEP (Portuguese public sector, ASP.NET postbacks), EU Careers.

**Remote work in Europe.** career-ops already reads the main remote boards (Remote OK,
Remotive, We Work Remotely, Working Nomads, Himalayas, Jobicy, NoDesk, Jobspresso,
4dayweek, Remote.com, Arbeitnow, Welcome to the Jungle, Landing.jobs). The Europe-only
remote boards checked here were blocked or aggregated. "Remote, but only from Europe" is
more a filtering question (what a posting says about where you may work from) than a
missing source; worth a separate look at career-ops' `country_eligibility_filter`.

## Step 4: sweep for Portugal, Denmark and European remote (2026-12-03)

Checked against career-ops `main` (`providers/`, `plugins-registry/`, `docs/SUPPORTED_JOB_BOARDS.md`,
`docs/SOURCE_INDEXING_LOG.md`, issues and PRs). Alerta Emprego and Tecnoempleo are dropped for good
(owner, 2026-12-03).

**Already providers upstream:** Himalayas, Remotive, Remote OK, We Work Remotely, Working Nomads,
Jobicy, NoDesk, Jobspresso, 4dayweek, Remote.com, Arbeitnow, Welcome to the Jungle, Landing.jobs,
Wellfound, startup.jobs, Built In (has `eu/portugal`), The Hub (Nordic startups), Jobindex, ITJobs.pt,
Net-Empregos, Getro (VC talent networks, config only).

**Denmark: which systems employers apply through.** 66 Jobindex ads sampled (IT, "engineer",
"konsulent"): hr-manager.net (Talentech) 22, Emply 6, Workday 4, Talentsoft 4, HR-ON 2, Teamtailor 2,
SmartRecruiters 2. Only the last three have providers. HR-Manager has a documented public job portal
API (`recruiter-api.hr-manager.net/jobportal.svc/{customerAlias}/positionlist/json|xml|rss`,
Talentech docs "TR Job Portal API (public)").

| Source | Verdict |
|---|---|
| HR-Manager (Talentech ATS, DK) | **Best new provider for Denmark.** ATS: each employer is the operator (rule 4). Documented public API. Not upstream, no issue. Needs one live call with a real customer alias |
| Emply (ATS, DK) | Provider candidate. Public career sites (`<tenant>.career.emply.com`, robots `Allow: /`), client-rendered; no documented feed found. Measure first |
| Jobbank.dk (academics, DK) | Provider candidate. RSS `/job/newsfeed/?days=N` (100 items cap), employer in the URL; robots allows it. Rule 3 needs the search pages for full inventory; check overlap with Jobindex |
| IT-Jobbank (DK) | Runs on Jobindex's platform (Jobindex A/S, same `/vis-job/` and RSS); its ads already show on Jobindex. Covered, at most a host extension of `jobindex.mjs` |
| Jobnet / Workindenmark (DK public service) | Public search, client-rendered (Next.js); no documented public API (STAR shares data only with partners). National-service precedents exist (arbeitsagentur, platsbanken, vdab). Not measured: probing undocumented endpoints was not done |
| DanishTech (danishtech.co) | 322 jobs, client-rendered, source of the jobs not visible: likely collected from company pages (rule 5). Low priority |
| TechJob.dk (Ingeniøren) | About 40 ads, engineering. Not worth a provider |
| Ofir.dk | Gone (HTTP 410) |
| Graduateland | Now redirects to JobTeaser (student accounts) |

| Source (Portugal) | Verdict |
|---|---|
| Landing.jobs, ITJobs.pt, Net-Empregos, Built In | Already providers |
| StartupHub.ai | Aggregates company career boards (rule 5). Not eligible |
| Unicorn Factory (municipal startup hub) | No job board |
| BEP (public sector) | ASP.NET postbacks; low value for tech |
| Sapo, Expresso, IEFP, Teamlyzer, OLX, emprego.pt | Ruled out earlier (Step 3) |

| Source (European remote) | Verdict |
|---|---|
| Remote.co | Not upstream. FlexJobs' sister site; resets every non-browser connection (HTTP/2 reset, even a fetch tool timed out); reported "join to unlock & apply". Not a provider; nothing a plugin can read either |
| careerhound.io | Not upstream. Paid access ("purchasing", "bought access") to jobs scraped from company career pages: rule 1 and rule 5. Not a provider or plugin. career-ops' ATS providers already read company career pages directly, free |
| Himalayas | **Already a provider** (`providers/himalayas.mjs`) |
| Remote Rocketship, JustRemote, Relocate.me | Paid tiers lock most jobs (rule 1); Rocketship and JustRemote also collect from elsewhere (rule 5) |
| RemoteFirstJobs, Jobgether, Foorilla/infosec-jobs | Collect from other sites (rule 5); Jobgether already retired by santifer as a third-party publisher (#7490, #8147) |
| EuroTechJobs | Own ads, about 400 (Portugal 11, Denmark 1, remote 36). Eligible as a provider, small |
| Dynamite Jobs | Own paid employer ads, client-rendered (Firestore), robots disallows `/api/`; mostly LATAM/VA roles. Low value |
| RemoteWoman | WordPress job feed, curated reposts; small |
| EU Remote Jobs, Europe Remotely | Still 520 and 403 |
