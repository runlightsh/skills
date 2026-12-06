---
name: runlight-spike-detective
description: Investigate a traffic spike or drop in Runlight and explain where it came from, what those visitors did, and whether it mattered. Use for "why did traffic spike/drop", "where did these visitors come from", "did my HN post work", "we got featured, what happened", or any sudden change, when the Runlight MCP is connected. For a full launch plan or day-7 launch postmortem use launch-playbook; for a planned send or campaign use runlight-campaign-report.
---

# Spike detective

Find the source, measure the quality, report the verdict. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## 1. Locate the event
- If the user names a date or post, start there. Otherwise run `get_timeseries` for `30d` by day and pick the day(s) that deviate most from the trailing median.
- Zoom in: `get_timeseries` by **hour** with `from`/`to` spanning the spike day plus one day on each side. Note the start hour, peak hour, and when it returned to baseline (in the site's timezone from `list_sites`).
- Baseline = the same weekday's average over the previous 3-4 weeks, or the median of the prior 14 days. Excess = spike visits − baseline.

## 2. Find the cause
Restrict to the spike window (`from`/`to`) and compare with the baseline window. `get_breakdown` has no comparison input, so call it once per window:
1. `get_breakdown` → `source`, then `referrer` (the referring **host**, e.g. `news.ycombinator.com`; Runlight doesn't keep the full referring URL, so ask the user for the exact thread or post if it matters), then `utm_campaign`/`utm_source`/`utm_content` if tagged.
2. `get_breakdown` → `entry` to see which page they landed on.
3. `get_breakdown` → `country` only if the source is unclear (a regional news site, a time-zone tell).

Compute each source's share of the **excess**, not of total traffic: the source's visits in the spike window minus its visits in a baseline window of the same length (the same hours one week earlier, or the mean of that window over the previous 4 weeks). One source usually explains most of it; if three do, say so.

**If it's a drop**, also check: did `get_breakdown` → `page` lose one big page (deindexed, redirected, deleted)? Did a channel go to ~0 (tracking broke, a campaign ended)? Is the drop present across every source evenly (that smells like tracking, a deploy, or a broken script tag, not demand)?

**Spam check:** a source with ~100% bounce, ~0s visit duration, and no conversions is likely referral spam or a bot that slipped through. Call it out and exclude it from conclusions.

## 3. Measure quality
Filter to the spike source (e.g. `source:is:Hacker News`) for the spike window:
- `get_stats` → bounce rate and visit duration vs. the site's normal.
- `list_goals` (same filter) → conversions and rate for that source. `get_goal` with the primary goal's `goal_id` to confirm.
- `get_journeys` with `start` = the entry page → where did they go next? Did anyone reach pricing/signup?
- `get_breakdown` → `exit` → the page where they bailed.

## 4. Aftermath (if enough time has passed)
Compare the 7 days after the spike with the 7 days before. Did baseline lift? Did the source keep sending? This is the "did it stick" question and is usually more important than the spike itself.

## Output

```
**Verdict:** <one sentence: e.g. "Hacker News sent ~4,100 extra visits on Tue; 11 signups; most bounced off /pricing.">

**Timeline** (site timezone): started <hh:mm>, peaked <hh:mm> at <n>/hr, back to normal by <day hh:mm>.

**Where from**
| Source / referrer | Excess visits | Share of excess |
|---|---|---|

**Quality vs. your normal traffic**
| | Spike source | Normal |
|---|---|---|
| Bounce rate | | |
| Avg. visit | | |
| Conversion rate (<goal>) | | |

**Path:** <entry page> → <top next pages> → <top exit>

**Did it stick?** <baseline before vs. after, or "too early to tell">

**Do next**
1. <e.g. Put a signup CTA above the fold on the landing page HN hit>
2. …
```

If the spike came from an AI source (ChatGPT, Perplexity, etc.) or the `AI` channel, mention that the `runlight-ai-visibility` skill can dig further.
