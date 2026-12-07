# Plugin suggestions

Every plugin in career-ops' registry and bundled set, plus the owner's two, with what it does, who it suits, what it costs and
what it sends out, so you can decide which to try. **These are suggestions only.** The
kit installs no plugin by itself, and neither may an agent following
[`agent-guide.md`](agent-guide.md): each one is installed only when you run its command
or say yes to it. career-ops adds its own gate: a plugin runs only after you turn it on
with `node plugins.mjs enable <id> --confirm`, which first shows what it can do.

Checked against the career-ops registry on `main` (`plugins-registry/`, 15 plugins) and
its 4 bundled plugins on 2026-12-07; free tiers checked the same day (they change: check
the provider's pricing page). Plugins install into career-ops itself and keep working
without the kit.

## How to try one, and how to drop it

In the career-ops folder:

```sh
node plugins.mjs available           # every plugin you can add
node plugins.mjs add <id>            # install a registry plugin at its approved commit
node plugins.mjs enable <id>         # read what it can do; add --confirm to turn it on
node plugins.mjs skill <id>          # its how-to, when it ships one
node plugins.mjs remove <id>         # uninstall it again
```

Bundled plugins come with career-ops and need only `enable`. Keys go in `.env` in your
data folder, settings in `config/plugins.yml`. When a plugin runs:

- **provider**: during every `node scan.mjs`, as one more job source.
- **ingest**: when you run `node plugins.mjs run <id>` (or the kit's daily timer does).
- **search**: one query at a time, when you or the agent ask.
- **export**: when you run it, writing your data somewhere else.
- **notify**: when career-ops has something to tell you.

## At a glance

| Plugin | What it does | Suits you if | Keys | Sends data to | The owner |
|---|---|---|---|---|---|
| [`job-alerts`](#job-alerts) | Indeed and LinkedIn alert emails become one lead per job | you get job alert emails | Gmail, free | Google (Gmail API) | uses it daily |
| [`ntfy`](#ntfy) | Phone alerts with counts only | you want to know a run finished without opening anything | none | ntfy.sh | uses it daily |
| [`keenable`](#keenable) | Searches employers' own ATS pages | you target companies that post only on their own careers page | none | api.keenable.ai | to try |
| [`startup-boards`](#startup-boards) | YC, Getro and Consider boards in the scan | you want startups | none | the startup boards | to try |
| [`exa`](#exa) | Semantic web search for postings | the boards miss roles you know exist | Exa, free tier | api.exa.ai | to try |
| [`tavily`](#tavily) | Web search for postings | the same, with another engine | Tavily, free tier | api.tavily.com | to try |
| [`serper`](#serper) | Google results for postings | the same, with Google's index | Serper, free trial | google.serper.dev | to try |
| [`apify`](#apify) (bundled) | Any Apify scraper as a job source | a board you need has an Apify actor | Apify, free tier | api.apify.com | to try |
| [`gmail`](#gmail) (bundled + registry) | Job links from a Gmail label; replies for review | your alerts name the role in the subject | Gmail, free | Google (Gmail API) | tried, off |
| [`linkedin-alerts`](#linkedin-alerts) | LinkedIn alert emails as leads | you get LinkedIn alerts only | Gmail, free | Google (Gmail API) | covered by `job-alerts` |
| [`google-calendar`](#google-calendar) | Interview events into the pipeline | your interviews land in Google Calendar | Google, free | Google (Calendar API) | to try |
| [`outlook-interviews`](#outlook-interviews) | Interview invitations from Outlook mail | your mail is Outlook or Microsoft 365 | Microsoft, free | Microsoft Graph | not applicable (no Outlook) |
| [`docx`](#docx) | `cv.md` as a Word file | an employer asks for .docx | none | nothing | to try |
| [`markdown`](#markdown) | `cv.md` as a clean Markdown résumé | you publish your CV as text (GitHub, a site) | none | nothing | to try |
| [`obsidian`](#obsidian) | The tracker as notes in an Obsidian vault | you live in Obsidian | none | nothing | to try |
| [`notion`](#notion) (bundled) | The tracker as a Notion database | you live in Notion | Notion, free | api.notion.com | to try |
| [`workspace-mcp`](#workspace-mcp) | Read-only access to your applications for other AI tools | another assistant should see your applications | none | nothing | to try |
| [`recruiter-signal`](#recruiter-signal) | Which agencies post in your niche | recruiters matter in your field | none | nothing | to try |
| [`commute`](#commute) | Drive time from home to each job | commute decides for you | none | OpenStreetMap, your own router | to try |
| [`h1b-sponsor`](#h1b-sponsor) (bundled) | US visa sponsorship history per employer | you need US sponsorship | none | GitHub (index download) | not applicable (US only) |

## Finding jobs

### job-alerts

- **What it does:** reads the Indeed and LinkedIn job alert emails in a Gmail label and
  adds one lead per job, with its own title, company and place, checked against the
  sender's DMARC result. Ingest hook.
- **Why we suggest it:** job boards that can't be scanned (LinkedIn, Indeed) still
  reach you through their alerts. career-ops' own `gmail` plugin names a lead after the
  email's subject, which for these alerts gives no title, so the title filter drops
  them all. This plugin was written to close that gap.
- **Skip it if:** you get no alert emails.
- **Keys and cost:** a Gmail OAuth client and read-only refresh token, free:
  [setup/05-mail.md](setup/05-mail.md), parts A to C, and `bin/gmail-token`.
- **What leaves your machine:** requests to Google's Gmail API with your token.
- **Install:** it is the owner's plugin, waiting for registry review (registry PR
  #8238). Until then, in the kit folder:
  `bin/local-plugin job-alerts https://github.com/SalvadorCorreia/career-ops-plugin-job-alerts`.
- **The owner's experience:** daily since 2026-12-01; 38 jobs from the first week of
  alerts.

### keenable

- **What it does:** finds postings on employers' own ATS pages (Greenhouse, Lever,
  Ashby and more) with Keenable's web search. Search and provider hooks.
- **Why we suggest it:** many employers post only on their own careers page, which no
  board lists. No key needed.
- **Skip it if:** your target employers are already in `portals.yml` or the employer
  registry; the scan reads those boards directly.
- **Keys and cost:** none.
- **What leaves your machine:** your search queries, to api.keenable.ai.

### startup-boards

- **What it does:** adds the YC, Getro and Consider startup boards to the scan.
  Provider hook.
- **Why we suggest it:** startup roles are under-listed on the general boards.
- **Skip it if:** you want no startups, or only startups in places these boards cover
  thinly (they lean to the US; filter with your location rules).
- **Keys and cost:** none.
- **What leaves your machine:** requests to those boards, as any scan does.

### exa

- **What it does:** semantic web search for postings beyond your tracked portals, one
  query at a time; you review every lead. Search hook.
- **Why we suggest it:** finds roles on sites no provider covers, by meaning rather
  than keywords.
- **Skip it if:** the scan already brings enough.
- **Keys and cost:** `EXA_API_KEY`. Free tier: $10 of credit at sign-up, no card needed;
  exa.ai/pricing has the current monthly allowance. Get it at exa.ai → sign up →
  API keys.
- **What leaves your machine:** your search queries, to api.exa.ai.

### tavily

- **What it does:** web search for job postings. Search hook.
- **Why we suggest it:** the same gap as `exa`, with a different engine; its free tier
  renews every month.
- **Skip it if:** you already use another web search plugin.
- **Keys and cost:** `TAVILY_API_KEY`. Free plan: 1,000 credits a month, no card needed
  (tavily.com → sign up → API keys).
- **What leaves your machine:** your search queries, to api.tavily.com.

### serper

- **What it does:** Google search results as a job source; it steps aside where a free
  ATS provider already covers a site. Provider hook.
- **Why we suggest it:** Google's index finds postings the other engines miss.
- **Skip it if:** you don't want a paid service in the daily scan once the trial runs
  out.
- **Keys and cost:** `SERPER_API_KEY`. 2,500 free queries once, at sign-up, no card
  needed (serper.dev → sign up → API key); then paid.
- **What leaves your machine:** your search queries, to google.serper.dev.

### apify

- **What it does:** runs an Apify actor (a ready-made scraper) and maps its results
  into the scan. Bundled; provider hook.
- **Why we suggest it:** for a board you need that career-ops can't scan, an Apify
  actor often exists.
- **Skip it if:** you don't want to depend on a third-party scraper and its terms.
- **Keys and cost:** `APIFY_TOKEN`. Free plan: $5 of platform usage a month, no card
  needed (apify.com → sign up → Settings → API & Integrations).
- **What leaves your machine:** requests to api.apify.com, which runs the actor.

### gmail

- **What it does:** job links from a Gmail label into the pipeline. The registry's
  maintained successor also surfaces employer replies for your review. Bundled (and a
  registry successor); ingest hook.
- **Why we suggest it:** alerts whose subject reads "Role at Company" (many smaller
  boards and recruiters) become leads with no extra plugin.
- **Skip it if:** your alerts come from Indeed or LinkedIn: their subjects give it no
  title, so every lead is dropped (the owner measured none out of 13 alerts in a week).
  Use `job-alerts` for those.
- **Keys and cost:** the same free Gmail keys as `job-alerts`.
- **What leaves your machine:** requests to Google's Gmail API with your token.

### linkedin-alerts

- **What it does:** parses LinkedIn alert emails from Gmail into leads with clean job
  links. Ingest hook.
- **Why we suggest it:** if LinkedIn is your only alert source, it is a focused choice.
- **Skip it if:** you use `job-alerts`, which reads LinkedIn alerts too.
- **Keys and cost:** the same free Gmail keys.
- **What leaves your machine:** requests to Google's Gmail API with your token.

## Mail, interviews and alerts

### ntfy

- **What it does:** phone notifications through ntfy.sh with counts only, never names
  or email text, and a link to the day's report. Notify hook.
- **Why we suggest it:** you learn that the morning run found something, or failed,
  without opening anything. No account and no key.
- **Skip it if:** you check career-ops by hand anyway.
- **Keys and cost:** none; a topic name you make up (`NTFY_TOPIC` in `.env`), and the
  free ntfy app.
- **What leaves your machine:** counts and your topic name, to ntfy.sh.
- **Install:** the owner's plugin, waiting for registry review (registry PR #8240).
  Until then: `bin/local-plugin ntfy https://github.com/SalvadorCorreia/career-ops-plugin-ntfy`;
  setup in [setup/05-mail.md](setup/05-mail.md), part C3.
- **The owner's experience:** daily since 2026-12-01.

### google-calendar

- **What it does:** finds upcoming interview events in your Google Calendar and
  surfaces them in the pipeline. Ingest hook.
- **Why we suggest it:** interview prep starts from the date; this puts the date
  where career-ops sees it.
- **Skip it if:** your interviews are not in Google Calendar.
- **Keys and cost:** its own Google OAuth client and refresh token, free; the same
  Google Cloud project as the Gmail keys works (enable the Calendar API there).
- **What leaves your machine:** requests to Google's Calendar API with your token.

### outlook-interviews

- **What it does:** finds interview invitations in Outlook mail and extracts company,
  role and meeting link. Ingest hook.
- **Why we suggest it:** the Outlook counterpart of `google-calendar`.
- **Skip it if:** you don't use Outlook or Microsoft 365.
- **Keys and cost:** a free Microsoft app registration (`MSGRAPH_CLIENT_ID`,
  `MSGRAPH_REFRESH_TOKEN`).
- **What leaves your machine:** requests to Microsoft Graph with your token.

## Your CV and your data elsewhere

### docx

- **What it does:** exports `cv.md` as a clean, ATS-friendly Word file. Export hook.
- **Why we suggest it:** some employers and recruiters ask for .docx, not PDF.
- **Skip it if:** PDFs are always accepted where you apply.
- **Keys and cost:** none. **What leaves your machine:** nothing.

### markdown

- **What it does:** exports `cv.md` as a clean, lint-free Markdown résumé. Export hook.
- **Why we suggest it:** for a CV you publish as text, on GitHub or a personal site.
- **Skip it if:** you only send PDFs.
- **Keys and cost:** none. **What leaves your machine:** nothing.

### obsidian

- **What it does:** mirrors the tracker into an Obsidian vault as notes you can query;
  the note bodies stay yours to write in. Export hook.
- **Why we suggest it:** if you keep your life in Obsidian, your applications sit next
  to it.
- **Skip it if:** you don't use Obsidian; career-ops' dashboard shows the same.
- **Keys and cost:** none. **What leaves your machine:** nothing.

### notion

- **What it does:** mirrors the tracker into a Notion database and reads records back
  as leads. Bundled; export and search hooks.
- **Why we suggest it:** the Notion counterpart of `obsidian`, reachable from your
  phone.
- **Skip it if:** you don't use Notion; your tracker then lives on Notion's servers too.
- **Keys and cost:** a free Notion integration token and a parent page
  (`NOTION_ACCESS_TOKEN`, `NOTION_PARENT_PAGE_ID`).
- **What leaves your machine:** your tracker rows, to api.notion.com.

### workspace-mcp

- **What it does:** gives other AI tools read-only access (MCP) to your application
  rows, scores and the paths of your reports and CVs. Export hook.
- **Why we suggest it:** another assistant you use can answer "what did I send to X?"
  without copying files around.
- **Skip it if:** you use career-ops' own agent session only.
- **Keys and cost:** none. **What leaves your machine:** nothing by itself; what the
  connected AI tool does with the data is up to that tool.

## Research and decisions

### recruiter-signal

- **What it does:** shows which search firms and agencies post roles in your niche,
  from your own scan history, with the mandates they told you about. Export hook.
- **Why we suggest it:** knowing which recruiters work your field tells you whom to
  contact.
- **Skip it if:** you apply only to employers directly.
- **Keys and cost:** none. **What leaves your machine:** nothing (local, no LLM, no
  network).
- **Note:** on career-ops `main`, not in a release yet (v1.41.0).

### commute

- **What it does:** the drive time from home to each posting's workplace, for
  evaluation and triage. Your home stays as coordinates on your machine. Ingest and
  search hooks.
- **Why we suggest it:** for on-site and hybrid roles, the commute can decide.
- **Skip it if:** you search remote only, or don't want to run a routing server: it
  needs your own OSRM or Valhalla.
- **Keys and cost:** none.
- **What leaves your machine:** place names to OpenStreetMap's Nominatim for lookups;
  routing stays on your own server.

### h1b-sponsor

- **What it does:** the US H-1B and PERM sponsorship history of each employer, from a
  local index, added to evaluations of US roles. Bundled; ingest hook.
- **Why we suggest it:** for US roles that need a visa, whether the employer has
  sponsored before is the first question.
- **Skip it if:** you don't need US sponsorship; it stays silent on non-US roles.
- **Keys and cost:** none.
- **What leaves your machine:** the index download from GitHub; with `H1B_API_BASE`
  set, lookups go to that endpoint instead.
