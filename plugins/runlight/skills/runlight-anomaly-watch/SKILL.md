---
name: runlight-anomaly-watch
description: Run a quiet daily health check on Runlight data that stays silent when things are normal and alerts only when something breaks (tracking died, traffic or conversions fell off a cliff, a 404 surge, a suspicious referrer, or an unusual spike). Use for "alert me if something's wrong with my analytics", "monitor my site traffic", "daily anomaly check", "set up analytics alerts", or as a scheduled task, when the Runlight MCP is connected.
---

# Anomaly watch

A watchdog, not a report. **No anomaly = one line, or nothing.** Runlight itself has no traffic alerts (it sends weekly/monthly email summaries), so this fills that gap. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## Checks (run in this order; stop early on a P1)

Compare **yesterday** (site timezone, from `list_sites`) with the **same weekday over the previous 4 weeks** (median). Weekday-matching avoids false alarms every Monday. A comparison input gives one range, not a median, so build the baseline yourself:
- **Site totals:** one `get_timeseries` call, `interval: day`, `from` 29 days ago `to` yesterday, `compare: off`. Take yesterday's point and the median of the four same-weekday points before it.
- **Goals, breakdowns, and 404s** (`list_goals`, `get_breakdown`, `get_event_properties`): one call for yesterday plus one per baseline day (`from` = `to` = that date), then take the median per goal or row. If that's too many calls, use one call over the four baseline days and divide by 4, and say it's a mean, not a median.

| # | Check | How | Fires when |
|---|---|---|---|
| P1 | **Tracking dead** | `get_timeseries` by hour for the last 36h; `get_realtime` | Zero pageviews for ≥ 3 consecutive hours that normally have traffic (baseline ≥ 5/hr), or zero all day yesterday |
| P1 | **Tracking partial** | `get_breakdown` → `page` and `hostname`, yesterday vs. baseline | A page or hostname with ≥ 10% of normal traffic drops to 0 while others are fine (template/script removed) |
| P1 | **Conversions stopped** | `list_goals` yesterday vs. baseline | A goal that normally has ≥ 5 conversions/day has 0 |
| P2 | **Traffic cliff / spike** | `get_stats` | Visitors outside the noise thresholds *and* beyond ±40% of the weekday median |
| P2 | **Conversion rate shift** | `list_goals` | Rate change beyond thresholds with ≥ 30 conversions in the baseline |
| P2 | **404 surge** | `get_event_properties` for `404`, key `path` | 404 events > 3× baseline, or a new path with ≥ 20 hits |
| P3 | **Suspicious source** | `get_breakdown` → `source`/`referrer` | A new source with ≥ 5% of visits and bounce ≥ 95% or near-zero duration (spam/bot) |
| P3 | **AI impersonation** | `get_breakdown` → `ai_agent` | Claimed fetches for an agent whose company publishes IP ranges (OpenAI, Anthropic, Perplexity, Mistral, DuckDuckGo, Common Crawl) exceed its verified fetches by 5× |
| P3 | **Unusual source spike** | `get_breakdown` → `source` | One source sends > 3× its usual daily visits (often good news: a mention) |

Thresholds are defaults; if the user sets their own, use theirs. Skip checks the site doesn't have data for (no goals → skip goal checks) without complaining every day.

## When something fires
For each alert, do a quick second look before sending:
- Deploy around that time? Check git log/tags if the repo is available.
- Is it the whole site or one segment? One `get_breakdown` by `channel` or `page` usually tells you.
- For spikes, name the source and the landing page (link to `runlight-spike-detective` for the full story).

## Output

All clear:
```
✅ <site> · <date>: normal. <visitors> visitors (<±x%> vs. usual <weekday>).
```
(If the user asked for silence when all clear, send nothing.)

Alerts:
```
🔴 <site> · <date> · <headline, e.g. "Tracking stopped at 14:00">
- What: <metric, value vs. normal>
- Where: <whole site / page / hostname / goal>
- Likely cause: <deploy at 13:52 (abc123) touched app/layout.tsx> / unknown
- Check: <one concrete next step>

🟡 …
```
P1 first. Keep it under 10 lines total; the point is to be read on a phone.

## Scheduling
Offer to set this up as a scheduled task running daily at ~8am in the site's timezone, sending alerts by the channel the user picks (push, email, Slack). For multiple sites, run each and send one combined message, all-clear sites as a single line.
