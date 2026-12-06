# Runlight MCP reference

Runlight serves an MCP server at `<site>/runlight/mcp` (Streamable HTTP, bearer token or OAuth). Every MCP tool is read-only, whatever token is used. Docs: https://runlight.sh/docs/mcp/

## Tools

Shared range inputs: `site` (id from `list_sites`; defaults to the first site), `period`, `from`/`to`, `filters` (array, up to 6).

| Tool | Returns | Extra inputs | Compare? |
|---|---|---|---|
| `list_sites` | id, name, hostnames, timezone, last visit | none | n/a |
| `get_stats` | visitors, visits, pageviews, views per visit, bounce rate (0-1), visit duration (ms), plus `previous` | `compare` (`previous` by default, `year`, `custom`, `off`), `compare_from`, `compare_to` | ✅ |
| `get_timeseries` | the same numbers per hour/day/week/month, comparison points lined up by position | `interval`, compare inputs | ✅ |
| `get_breakdown` | rows for one dimension, most visitors first | `dimension` (required), `limit` (1-100, default 10), `page` | ❌ |
| `list_goals` | every goal: id, conversions, converted visitors, rate (0-1), revenue, plus `previous` | compare inputs | ✅ |
| `get_goal` | one goal over time, by channel, source, and page | `goal_id` (required, from `list_goals`) | ❌ |
| `list_funnels` | each funnel's steps and visits reaching each, in order, within one visit | none | ❌ |
| `get_journeys` | top pages per step, drop-offs, flows, commonest paths (a refresh counts once) | `steps` (2-8, default 5), `start`, `end` | ❌ |
| `get_event_properties` | property names and values for one event, most common first | `event` (required), `key`, `limit` (1-100, default 25) | ❌ |
| `get_visit_times` | `grid[weekday][hour]`, Monday first, site timezone | none | ❌ |
| `get_realtime` | people in the last 5 minutes, pages, sources, countries, latest activity | `site` only | n/a |
| `list_links` | short links, destinations, clicks in range | `site`, `period`/`from`/`to` only | ❌ |

**Comparing tools that have no `compare`:** call the tool twice, once with `from`/`to` for the current window and once for the previous window, and compute the deltas yourself.

**More than 100 rows:** page through with `page: 2, 3…`. The HTTP API's `GET /runlight/api/breakdown` allows `limit` up to 1000 and `format=csv`.

## Breakdown rows
`value`, `visitors`, and depending on the dimension: `visits`, `pageviews`, `events`, `bounceRate` (0-1), `visitDuration` (ms, visit dimensions), `timeOnPage` (ms, mean engaged time per pageview, for `page`), `scrollDepth` (mean %, for `page`), `fetches` and `claimed` (AI agents). Entry/exit rows sort by visits.

## Periods
`today`, `yesterday`, `7d`, `30d` (default), `90d`, `month` (so far), `last_month`, `year` (so far), `12mo`, `all`, or `from`/`to` (YYYY-MM-DD, inclusive). Dates are in the site's timezone. `7d`, `30d`, and `90d` end **today**, so they include a partial day; for full days, pass `from`/`to` ending yesterday.

## Filters
`dimension:op:value`, op = `is`, `not`, or `contains`; up to six. Examples: `channel:is:Organic Search`, `page:contains:/blog`, `entry:is:/pricing`, `utm_campaign:is:launch`, `source:not:Hacker News`.
Filterable: every dimension below except `ai_agent` and `ai_page`. `page`, `hostname`, `event` match visits that contain a matching event; the rest are per visit.

## Dimensions
- Per event: `page`, `hostname`, `event`
- Per visit (from its first request): `entry`, `exit`, `referrer`, `source`, `channel`, `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `country`, `region`, `city`, `browser`, `browser_version`, `os`, `os_version`, `device`, `screen`, `language`
- AI fetches (breakdown only, **filters ignored**): `ai_agent` (one row per agent and verified/claimed status; `claimed: true` = IP not in the company's published list or unchecked), `ai_page` (pages agents fetched). The MCP can't split pages by agent; the dashboard's AI agents box can.

`referrer` is the referring **host** only (e.g. `news.ycombinator.com`), never the full URL. Same-site referrers aren't recorded, so `referrer` and `source` describe how a visit *arrived*, not internal navigation.

## Channels (exact values)
`Direct`, `Organic Search`, `Paid Search`, `Social`, `Email`, `AI`, `Referral`, `Campaign`.
- `utm_medium` of `email`, `e-mail`, `newsletter`, `mail` → Email.
- `social`, `social-media`, `paid-social` and similar → Social.
- `cpc`, `ppc`, `paid`, `display`… → Paid Search only when the source is a search engine.
- Any other UTM-tagged visit with no recognised source → Campaign.
- `?ref=` is read as a source too.

## Built-in events
- `Outbound link` (property `url`), `File download` (property `url`)
- `404` (property `path`), only when the not-found page's script tag has `data-404` (CMS plugins add it)

## Facts that change interpretation
- **Visitors are counted per day.** A visitor is a SHA-256 of a daily salt, the site, IP, and user agent; the salt rotates at the site's midnight. Over a multi-day range, someone who visits on 5 days counts 5 times. Never call them "unique users" or do cross-day user analysis.
- No cookies; IPs and user agents are used then dropped. Query strings are dropped except UTM tags; fragments only kept with `data-hash`. Paths, titles, and event properties are stored as sent, so personal data in them is stored too.
- A site's `hostnames` decide which visits count: an empty list accepts any host; a set list accepts only those hosts, except that a site with no visits yet accepts its first hits from `localhost`, `127.0.0.1`, or `.local`/`.test` names (then ignores them).
- Known bots and automated browsers (Playwright, Puppeteer, Selenium) are excluded. AI agent fetches never count as visitors or pageviews; people who click through from an AI answer are visitors in the `AI` channel.
- Goals and funnels are computed at read time: a new page or event goal counts the past. Click goals count only from when they were added.
- Conversion rate = share of the period's visitors who converted at least once (converted visitors ÷ visitors, not conversions ÷ visitors).
- Revenue in different currencies is shown side by side, never converted.
- Short link clicks are recorded separately from visitors and pageviews.
- Runlight has **no built-in traffic alerts**. Email reports are weekly (Monday 8am) or monthly (1st, 8am), site timezone.

## Dashboard settings (exact names)
General · Install · Goals · Funnels · Email service · Email reports · Sharing · MCP & API · Custom domains · Import · Data · AI Assistant · Team Members. The dashboard's AI assistant can draft goals, funnels, email reports, and share links for a one-click confirm.

## Writes (HTTP API, not MCP)
Base `<origin>/runlight/api`, `?site=<id>` to pick the site, `content-type: application/json`, `Authorization: Bearer <token>`.

| Endpoint | Body | `manage` token? |
|---|---|---|
| `POST /goals`, `PATCH`/`DELETE /goals/:id` | `{ "name", "kind": "event"\|"page"\|"click", "match", "clickBy": "selector"\|"link", "valueMode": "none"\|"fixed"\|"prop", "value", "valueProp" (default "revenue"), "currency" (default "USD") }` | ✅ |
| `POST /funnels`, `PATCH`/`DELETE /funnels/:id` | `{ "name", "steps": [{ "kind": "page"\|"event", "match" }] }`, 2-8 steps | ✅ |
| `POST /links`, `PATCH`/`DELETE /links/:id` | `{ "url", "slug"?, "name"?, "domain"? }` | ✅ |
| `POST /links/import` | `{ "rows": [{ "url", "slug"?, "name"?, "domain"? }] }`, up to 5,000 | ❌ needs `RUNLIGHT_TOKEN` or a signed-in dashboard session |
| `POST /shares` | `{ "name" }` → `share.path` = `/runlight/share/<id>` | ✅ |
| `GET /goals?definitions=1`, `GET /funnels?definitions=1` | setup without numbers | read token |
| `GET /links/:id` | one link's clicks over time, sources, countries, devices, browsers | read token |

Read tokens (the MCP kind) can't write. A `manage` token is limited to one site. Ask the user before any write.

Short links live at `<app>/go/<slug>` by default (`linkPath`), or on a custom domain added under Settings → Custom domains.
