---
name: landing-page-teardown
description: Combine a landing page's analytics (traffic sources, bounce, time, scroll, exits, conversions) with a hands-on review of the page itself to explain why it under- or over-performs and what to change first. Use for "why isn't this page converting", "review my landing page", "improve my homepage/pricing page", "landing page teardown", "high bounce rate on X", or before redesigning a page.
---

# Landing page teardown

Data says **where** the page fails. Looking at the page says **why**. Do both; neither alone is enough.

## 1. The numbers (if any data source is connected)
Runlight MCP, another analytics MCP, or an export. For the page as an **entry page** over 30-90 days:
- Visits as entry, bounce rate, visit duration vs. the site average (Runlight: `get_stats` filtered `entry:is:<path>`).
- Engagement on the page itself: time on page and scroll depth (Runlight: `get_breakdown` → `page` filtered `page:is:<path>`, then read the row for `<path>`: `timeOnPage` in ms, `scrollDepth` in %).
- Sources landing here (`get_breakdown` → `source`/`channel` filtered `entry:is:<path>`). Intent differs a lot by source; judge the page against the traffic it actually gets.
- Device split, and bounce/conversion by device.
- Next steps after landing (`get_journeys` with `start` = the page) and exits.
- Conversions and rate for the primary goal (`list_goals` filtered `entry:is:<path>`).
- Outbound clicks and downloads from the page (Runlight `Outbound link`/`File download` events).

No data? Proceed with the page review and say the findings are unweighted.

## 2. The page
Open it (browser tool or fetch; check mobile width too) and look at the source if available. Evaluate in this order, because it's the order visitors judge:

1. **Message match:** does the headline match the promise of the top traffic source (the ad, the tweet, the search query, the newsletter blurb)? Mismatch is the most common cause of high bounce.
2. **Above the fold, 5-second test:** what it is, who it's for, why it's better, what to do next. Can you answer all four without scrolling?
3. **CTA:** one primary action, visible above the fold and repeated; specific label ("Start free trial", not "Submit"); low-friction next step.
4. **Proof:** testimonials, logos, numbers, and demos, each specific and placed near the claim it supports.
5. **Objections:** pricing clarity, setup effort, privacy/security, and "does it work with my stack", all answered on the page.
6. **Friction:** form length, required signup before value, popups, cookie banners covering the CTA, slow load (check page weight, LCP if measurable), layout shift.
7. **Mobile:** tap targets, text size, CTA reachable, no horizontal scroll.
8. **Instrumentation:** is the conversion actually tracked on outcome, not on click?

## 3. Diagnose
Join the two halves. Examples:
- High bounce from one source only → message match for that source.
- Good engagement, low conversion → CTA, offer, pricing, or friction.
- Mobile converts at less than half of desktop → mobile layout/form issues.
- Lots of outbound clicks to docs/GitHub/pricing elsewhere → visitors need info the page doesn't give.

## Output

```
**Teardown · <URL>**
**Biggest problem:** <one line>

**Numbers** (last <period>): entry visits, bounce vs. site, conversion vs. site, top sources, device gap

**Findings** (ranked by likely impact)
1. <Issue> · evidence: <data + what you saw> · fix: <specific change, with copy suggestion if relevant>
2. …

**Quick wins (< 1 hour):** …
**Test these:** <hypotheses big enough to A/B test; see `ab-test` for sizing>
```
Write copy suggestions in the page's existing voice. Don't propose a full redesign when two changes would do.
