---
name: channel-report
description: Analyse marketing channel performance and mix (organic search, social, email, referral, paid, AI, and direct) to show where traffic and conversions really come from, which channels are growing or decaying, and where to spend effort next. Use for "which channels work", "marketing channel report", "where do our customers come from", "should we invest more in SEO/social/newsletter", "monthly marketing report", or attribution questions. Works with Runlight, other analytics MCPs, or CSV exports.
---

# Channel report

Answer three questions: **where does traffic come from, where do conversions come from, and what's changing.** Then make a recommendation.

## Data source
In order of preference: Runlight MCP (`get_breakdown` with `channel`/`source`/`utm_*`, `list_goals` filtered by `channel:is:<X>` for conversions and rate per channel, `get_goal` for a goal's channel split, `get_timeseries` filtered by channel; breakdowns have no comparison input, so query both windows with `from`/`to`), another analytics MCP, a CSV export (sources × visits × conversions, ideally monthly), or numbers the user pastes. Ask for the export if nothing's connected. Don't estimate figures you weren't given.

## Defaults
Period: last 90 days vs. previous 90, plus a 12-month monthly trend if available. One primary conversion (ask if there are several and none is obviously primary).

## Analysis
1. **Mix:** share of visitors and of conversions per channel. Put them side by side; the gap is the story ("Social is 30% of traffic but 4% of signups").
2. **Efficiency:** conversion rate per channel, and revenue per visitor if revenue is tracked. Only compare rates where each channel has ≥ 30 conversions; otherwise report counts.
3. **Trend:** per-channel growth vs. prior period and the 12-month slope. Flag decaying channels early (SEO decline usually shows up as a slow slide, not a cliff).
4. **Concentration risk:** if one source (Google, one newsletter, one social account) delivers > 50% of conversions, say so.
5. **Inside the big channels:** top 5 sources within each of the top 3 channels; for Organic Search, top landing pages; for Email/Social, top campaigns.
6. **Dark traffic:** a large or growing "Direct" share usually means untagged email/app/chat links. Estimate it and recommend tagging (see `utm-builder`).
7. **AI channel:** report it separately even if small; it's the fastest-moving channel for many sites.

Attribution caveat: most analytics tools (including cookieless ones) attribute a visit to the source of that visit, not a multi-touch journey. Say this once when it matters, e.g. newsletters often assist conversions that land as Direct later.

## Recommend
Pick at most three moves, each tied to a finding and sized: double down on the most efficient channel with room to grow, fix the channel with high traffic and low conversion, and cut or deprioritise effort where cost (time or money, if the user shares it) is high and return is low. If the user shares costs, compute cost per visit and per conversion; otherwise, ask for rough time spent per channel, since it changes the advice.

## Output

```
**Channel report · <site> · last 90 days vs. previous 90**
**In one line:** …

| Channel | Visitors | Δ | % of traffic | Conversions | % of conversions | Conv. rate |
|---|---|---|---|---|---|---|

**What's changing:** …
**Risk:** …
**Inside the top channels:** …
**Recommendations**
1. …
```
A simple bar chart of traffic share vs. conversion share per channel is worth including when a chart tool is available.
