---
name: launch-playbook
description: Run the analytics side of a product, feature, or content launch end to end, with a pre-launch tracking checklist, tagged links per channel, launch-day monitoring, and a 7-day postmortem with what worked. Use for "I'm launching on Product Hunt/Hacker News/X tomorrow", "launch checklist", "prep tracking for a launch", "monitor my launch", "launch postmortem", or "how did the launch go".
---

# Launch playbook

Three phases. Run whichever the user is in; if they're before launch, run them in order.

## Phase 1 · T-minus (pre-launch checklist)
Verify, don't assume. Check each item and mark ✅ / ❌ / n/a:

**Tracking**
- [ ] Analytics fires on every launch page (landing, pricing, signup, docs, thank-you), desktop and mobile. Load each once and confirm in realtime (Runlight: `get_realtime`).
- [ ] The conversion that defines success is a goal, fired on outcome (server-confirmed signup/purchase), and tested once end-to-end.
- [ ] A funnel exists for the main path (e.g. landing → pricing → signup).
- [ ] Your own visits are excluded during launch (Runlight: `?runlight=ignore` in each browser).
- [ ] 404 tracking on (Runlight: `data-404` on the not-found page) so broken links in launch posts show up.
- [ ] Load is fine: the analytics store and the site can take a spike (cache headers, CDN; for Runlight on SQLite at very high volume, consider Postgres or ClickHouse ahead of time).

**Links**
- [ ] One `utm_campaign` for the whole launch (`2026-11-<product>-launch`), with `utm_source` per channel: `producthunt`, `hacker-news`, `x`, `linkedin`, `reddit`, `newsletter`, `discord`, and `utm_content` per placement. Use `utm-builder` or `runlight-link-kit`.
- [ ] Leave community submissions untagged (Hacker News, Reddit); UTM-laden URLs look spammy there, and the referrer identifies them anyway.
- [ ] Short links for anything spoken or printed (podcasts, slides, QR).

**Baseline**
- [ ] Record the last 2 weeks' daily visitors and conversions so "the launch did X" has a comparison.

## Phase 2 · Launch day
Check at +1h, +4h, +12h, +24h (site timezone). Each check is 5 lines max:
- Visitors in the last hour vs. baseline hour; realtime count.
- Top 3 sources/referrers right now (Runlight: `get_breakdown` → `source`/`referrer` for `today`; `get_realtime`).
- Conversions so far and rate by source.
- New 404 paths or errors.
- One action, if any: reply in the thread driving traffic, fix a broken link, pin the best-converting channel's post, update the landing page if a source bounces hard.

Offer scheduled checks for these times if the user wants pings.

## Phase 3 · Postmortem (day 7)
Use `runlight-spike-detective` and `runlight-campaign-report` (or the same logic with any analytics tool):
- Total launch-attributable visits (excess over baseline), by source, with share.
- Conversions and rate by source; revenue if tracked.
- Quality: bounce, duration, journeys from the main landing page; where people dropped.
- **Stickiness:** daily baseline in days 8-14 vs. the pre-launch baseline. A launch that lifts the baseline beats a bigger spike that vanishes.
- Newsletter subscribers gained (if the email platform is connected).
- What to repeat and what to skip next launch.

## Output
- Phase 1: the checklist with statuses and fixes.
- Phase 2: a short status block per check.
- Phase 3:
```
**<Launch> · postmortem**
**Verdict:** …
| Source | Excess visits | Conversions | Rate |
**Stuck?** baseline before → after
**Repeat:** … **Skip:** … **Fix before next time:** …
```
