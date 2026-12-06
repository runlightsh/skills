---
name: runlight-campaign-report
description: Report how a newsletter send, social post, launch, sponsorship, or ad campaign performed using Runlight UTM tags and short links, covering clicks, visits, engagement, and conversions per link and per channel. Use for "how did my newsletter do", "which link got the most clicks", "campaign report", "did the sponsorship pay off", "compare my UTM campaigns", when the Runlight MCP is connected. For trends across many newsletter issues joined with email platform stats, use newsletter-loop.
---

# Campaign report

Answer: which campaign, link, or placement actually drove results, and was it worth it. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## 1. Identify the campaign
Ask only if you can't infer it. Otherwise find it:
- `get_breakdown` → `utm_campaign` for the period → pick the named campaign or list the active ones.
- `list_links` → short links and their clicks (no filters or comparison on this tool; use dates).
- If neither exists, fall back to `source`/`referrer` (e.g. the newsletter platform's domain), and recommend tagging next time.

Period: from the send/launch date to 7 days after (most email and social traffic lands in 48-72 hours). Say so if the window is still open.

## 2. Per-campaign numbers
For each campaign (`utm_campaign:is:<name>`):
- `get_stats` → visitors, visits, bounce, duration.
- `get_breakdown` → `utm_content` (individual links/placements within a send), `utm_source`, `utm_medium`, filtered to the campaign.
- `get_breakdown` → `entry` → which pages they landed on.
- `list_goals` (same filter) → conversions, rate (0-1), revenue.
- `get_timeseries` by hour for the first 72 hours → decay curve; useful for picking send times.

For short links: totals from `list_links`; per-link detail (clicks over time, sources, countries, devices) from `GET /runlight/api/links/:id` with the same read token. Runlight records a click at the redirect, separately from visitor numbers, and skips bots. The destination visit is counted only if the destination runs Runlight. For your own pages, compare clicks with visits for the link's UTM tags: clicks running well ahead (more than ~40%) usually means people leave before the page loads, or the destination isn't tracked.

## 3. Compare
- Campaign vs. campaign, or this send vs. the last few sends of the same newsletter.
- Campaign visitors vs. site average: bounce, duration, conversion rate.
- If the user shares cost (sponsorship fee, ad spend) or list size/opens from their email tool, compute: cost per visit, cost per conversion, click-to-visit rate, visit-to-conversion rate. Don't invent costs.

## 4. Hygiene check
List anything that will mess up future reports:
- Untagged traffic from the same source (newsletter clicks showing as "Direct" or the email client's domain).
- Inconsistent naming: `Newsletter`, `newsletter`, `news-letter` split one campaign three ways.
- `utm_medium` values that don't map cleanly to channels (`email`, `social`, `cpc`, `referral`, `affiliate`).
Point to the `utm-builder` skill in the analytics plugin for a naming convention.

## Output

```
**<Campaign> · <dates>**
**Verdict:** <one sentence>

| | Visits | Bounce | Avg. visit | Conversions | Rate |
|---|---|---|---|---|---|
| <campaign> | | | | | |
| Site average | | | | | |

**Best link/placement:** <utm_content or short link> · <numbers>
**Landed on:** <top entry pages>
**Decay:** <x>% of visits in the first 24h

**vs. previous sends:** <table or one line>

**Fix for next time:** <tagging/naming issues>
**Do next:** <1-3 actions>
```
