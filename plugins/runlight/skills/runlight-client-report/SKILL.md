---
name: runlight-client-report
description: Write a monthly website performance report an agency or freelancer can send to a non-technical client (plain-English results, wins, what was done, and what's next) using Runlight data and an optional share link. Use for "client report", "monthly report for my client", "agency report", "send the client their numbers", "website performance summary for a stakeholder", when the Runlight MCP is connected.
---

# Client report

The client wants three things: **is it working, what did you do, what's next.** They don't want bounce rate definitions. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## Inputs to gather (ask once, briefly, if missing)
- Which site and which month (default: last full month, `last_month`, compared with the month before and the same month last year if available).
- Client name and the 1-3 outcomes they care about (leads, sales, bookings, newsletter signups, store visits).
- What the agency did that month (launches, content, fixes, campaigns). Check git log or the project tracker if connected; don't invent work.
- Tone: formal or friendly. Default friendly-professional.

## Data pass
- `get_stats` with comparison `previous`, then `year`.
- `list_goals` with comparison → the outcomes they care about; `get_goal` with the main goal's `goal_id` (by channel and page).
- `get_breakdown` → `channel`, `source`, `page`, `entry`, `country` (only if they're geographically targeted), `device`, for this month and last month (one call each; breakdowns have no comparison input).
- `get_stats` filtered `channel:is:AI`, and `get_breakdown` → `ai_agent`: one line on AI visibility if non-trivial; clients increasingly ask.
- `get_event_properties` for `404`, key `path`: broken links to mention if the agency fixed or will fix them.

## Translate, don't dump
- Lead with "visits". Runlight counts a visitor once per day, so over a month someone who came back on 5 days counts 5 times: never call the monthly visitor number "people" or "unique visitors". Conversion rate → "X out of every 100 visitors got in touch".
- Lead with outcomes (enquiries, sales), then the traffic that produced them.
- Attribute wins honestly: "after the new service pages launched on the 8th, enquiries from Google rose 35%" only if the timing and channel line up. Otherwise "coincided with".
- Bad months happen. Say it plainly, give the likely reason, and say what you're doing about it. Clients trust agencies that report bad news first.
- Apply the noise thresholds. Small sites will bounce around; "about the same as last month" is a fine sentence.

## Output
A report the agency can paste into an email or a doc. Offer it as a shareable doc if the environment supports one.

```
# <Client> website report · <Month YYYY>

**The short version:** <2 sentences: outcome + headline trend>

## Results
| | <Month> | <Prev month> | Change |
|---|---|---|---|
| Enquiries / sales / signups | | | |
| Visits | | | |
| Where they came from (top 3) | | | |

## What worked
- …

## What we did
- …

## What's next
- …(2-3 items, each tied to a result)

<Optional: "See the live numbers any time: <share link>">
```

## Share link
If the client should see live numbers, a Runlight share link gives read-only access to one site's reports and conversions, without an account; short links, settings, and the site's address stay hidden. The MCP can't create one: the agency makes it under Settings → Sharing, or with `POST /runlight/api/shares?site=<id>` and `{ "name": "<Client>" }` using `RUNLIGHT_TOKEN` or a site-scoped manage token (ask first). The link is `<origin>/runlight/share/<id>` (`/share/<id>` on the standalone server). Never put a token in the report.

## Recurring
Offer a monthly scheduled task (1st business day, client's timezone) that drafts the report for the agency to review before sending. Never send to the client automatically.
