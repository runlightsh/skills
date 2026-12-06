---
name: runlight-portfolio-rollup
description: Summarise every site in a Runlight install (or several installs) in one view, showing which sites are growing, flat, or dying, where conversions and revenue come from, and where to spend the next hour. Use for "how are all my sites doing", "portfolio overview", "which of my projects is growing", "compare my sites", "monthly portfolio review", for indie hackers, agencies, and anyone running multiple sites, when the Runlight MCP is connected.
---

# Portfolio roll-up

One table, ranked by what deserves attention. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## Data pass
1. `list_sites` → every site the token can read, with timezones and last visit. If the user has several Runlight installs connected as separate MCP servers, include each.
2. For each site, period `30d` with comparison `previous` (and `year` if the site is older than a year):
   - `get_stats` → visitors, visits, bounce, duration, Δ.
   - `list_goals` with comparison → total conversions and revenue (per currency), Δ.
   - `get_breakdown` → `channel` (top channel and its share), `source` (top source). Current window only; breakdowns have no comparison input.
   - `get_timeseries` by week for `90d` → a simple trend direction (slope of the last 12 weeks; drop a partial first or last week).
3. Sites whose last visit (from `list_sites`) is more than 90 days ago skip the rest of the pass and go at the bottom as dormant.

Keep calls bounded: for more than ~15 sites, do the stats and goals pass for all, and breakdowns only for the top 5 and anything flagged.

## Classify each site

| Status | Rule of thumb |
|---|---|
| 🚀 **Growing** | Visitors or conversions up beyond the noise threshold, and the 12-week trend points up |
| ➡️ **Steady** | Within noise, or the 30-day change and the 12-week trend disagree |
| 📉 **Declining** | Down beyond the threshold and trend points down |
| ⚠️ **Check tracking** | A sharp drop to near zero, or a last visit (from `list_sites`) more than 3 days ago on a site that normally has daily traffic |
| 💤 **Dormant** | No visits in 90 days, or < 10 visits/week throughout |

Also flag **concentration risk**: a site getting > 60% of visitors from one source.

## Where to spend the next hour
Pick 1-3 recommendations across the portfolio, not per site. Typical patterns:
- The growing site with the weakest conversion rate → the biggest upside from a conversion fix.
- The declining site with the most revenue at stake → investigate first.
- A dormant site with backlinks or steady organic traffic → maybe worth a small refresh, or worth selling. Say "worth considering", not "do it".
- Where tracking looks broken → fix before anything else.

If the user shares revenue or time spent per site, use it: revenue per visitor and revenue per hour change the advice.

## Output

```
**Portfolio · last 30 days vs. previous** · <n> sites

| Site | Status | Visitors (Δ) | Conversions (Δ) | Revenue | Top channel | Trend (12w) |
|---|---|---|---|---|---|---|

**Totals:** <visitors>, <conversions>, <revenue by currency>. Visitors are counted per day per site, so the portfolio total overstates distinct people; label it "visitors (daily, summed)".
**Attention:** <tracking issues, concentration risks>
**Next hour:** 1. … 2. … 3. …
**Dormant:** <list>
```
Sort the table by status (⚠️ first, then 📉, 🚀, ➡️), then by visitors; dormant sites stay in their own list. Offer a monthly scheduled run.
