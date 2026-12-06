---
name: runlight-weekly-digest
description: Write a short, opinionated traffic report from Runlight data, covering what changed, why it probably changed, and what to do next. Use for "how did the site do this week/month", "weekly report", "give me a traffic summary", "what happened last month", or recurring scheduled reports, when the Runlight MCP is connected.
---

# Runlight weekly digest

Runlight already emails the numbers. This skill adds the part an email can't: **why**, and **now what**.

Read `references/runlight-mcp.md` for tool names, periods, and filters, and `references/analysis-rules.md` for noise thresholds. Follow both.

## Defaults
- Period: the last 7 full days, passed as `from`/`to` (7 days ago through yesterday), compared with the 7 days before. Don't use `period: 7d`: it ends today and includes a partial day. If the user says "month", use `last_month` vs. the month before. If they say "this week", say it's partial.
- One site. If `list_sites` returns several and the user didn't name one, ask, or offer a one-line-per-site roll-up.

## Data pass (in this order)

1. `list_sites` → site id and **timezone**.
2. `get_stats` with comparison → the headline six numbers.
3. `get_timeseries` by day → spot spikes, dips, and weekday shape.
4. `get_breakdown` for `channel`, then `source`, then `page`, then `entry`. Breakdowns have no comparison input, so run each twice: `from`/`to` for this period and for the previous one, then compute deltas. Keep the top 10.
5. `list_goals` with comparison → conversions, rate (0-1), revenue per goal, and each goal's id.
6. If any goal moved past the threshold: `get_goal` with that `goal_id`, for both windows, to see which channel/source/page drove it.
7. `get_event_properties` for event `404`, key `path` → broken links worth fixing (offer `runlight-404-fixer`). Skip if there's no `404` event; the not-found page may lack `data-404`.
8. Optional: `get_breakdown` for `ai_agent` and the `AI` channel → one line on AI traffic if it's non-trivial.

Stop fetching once you can explain the top movements. Don't dump every breakdown.

## Explain the deltas
For each headline metric that clears the threshold, find the rows that account for most of the change: compute each row's delta and its share of the total delta. "Organic Search accounts for 70% of the drop, mostly /blog/old-post (-410 visits)" beats "traffic fell 12%".

Run the boring-explanation checklist from the rules file before writing any cause.

## Output

Keep it to about 200 words unless asked for more. Template:

```
**<Site> · <period> vs. <comparison period>**

<One sentence: the story of the week.>

| | This period | Before | Δ |
|---|---|---|---|
| Visitors | | | |
| Visits | | | |
| Pageviews | | | |
| Bounce rate | | | |
| Avg. visit | | | |
| <Primary goal> conversions | | | |

**What moved**
- <Finding, with the row that explains it and its share of the change>
- <…up to 4>

**Worth a look**
- <404s, a page bleeding exits, a source that converts unusually well, only if real>

**Do next**
1. <Action tied to a finding>
2. …(max 3)
```

Rules for the write-up:
- Changes under the noise threshold get "flat" or "about the same", not a percentage with an emoji.
- If conversions are too few to compare, say so instead of reporting a rate change.
- No action is a valid answer: "Nothing needs doing. Keep shipping."

## Recurring
If the user wants this every week, offer to set it up as a scheduled task that runs this skill Monday morning in the site's timezone and sends the result where they choose.
