---
name: sponsor-media-kit
description: Turn website and newsletter analytics into an honest, sponsor-ready media kit — audience size, engagement, geography, devices, top content, placements, and suggested pricing — as a page or doc a creator, community, or open-source project can send to sponsors. Use for "media kit", "sponsor deck", "advertise with us page", "how much should I charge sponsors", "audience stats for sponsors", or preparing sponsorship outreach.
---

# Sponsor media kit

Sponsors buy attention from a specific audience. The kit's job is to prove the audience is real, engaged, and the right fit — with numbers that hold up when the sponsor checks them.

## 1. Gather numbers
From whatever is connected (Runlight MCP, other analytics MCP, email platform like Kit or Beehiiv, CSV exports, or numbers the user gives). Default period: last 90 days, monthly averages.

**Website** (Runlight: `get_stats`, `get_breakdown` for `country`, `device`, `source`, `channel`, `page`, `language`; `get_timeseries` by month for `12mo`):
- Monthly visitors and pageviews (average of the last 3 full months, not a peak month).
- Engagement: average visit duration, views per visit.
- Top countries (share %), device split, top referring sources.
- Top content (what this audience reads), grouped into themes.
- Growth: 12-month trend.

**Newsletter** (email platform): subscribers, average unique open rate and click rate over the last 10 sends, growth per month. Note open rates are inflated by mail privacy features; click rate and clicks per send are more credible.

**Social / community** if relevant: followers or members, typical post reach. Only what the user can back up.

**Past sponsor results** if any: clicks per placement, conversions reported by sponsors, testimonials (with permission).

## 2. Integrity rules (non-negotiable)
- Use averages over a stated period, never your best day.
- Label every number with its source and period ("Runlight, Aug–Oct 2026 monthly average").
- Cookieless analytics count visitors per **day** (Runlight: a daily salted hash; someone who visits on 5 days of the month counts 5 times). Label the number honestly, e.g. "monthly visitors (sum of daily unique visitors)", and lead with pageviews or newsletter subscribers if the sponsor buys on those. Never call web visitors "unique users".
- Exclude bot and AI-agent traffic from audience numbers (Runlight already does). Mention AI referrals only as their own line.
- Don't infer demographics (age, income, job title) from web analytics; it doesn't have them. If the user ran a reader survey, cite it with sample size.

## 3. Placements and pricing
List the placements the user actually offers (newsletter primary/secondary slot, classified, site banner or sidebar, sponsored post, docs/README sponsor, podcast read, bundles).

For pricing, give a range with the arithmetic, and say it's a starting point:
- **Newsletter:** CPM on *sends* or *opens*, or flat rate. Niche B2B/dev audiences command higher CPMs than general consumer lists; state the CPM you used and why.
- **Website:** CPM on monthly pageviews of the placement's pages, or flat monthly rate.
- **Sanity check:** the expected clicks (historical CTR × impressions) at the price should be a reasonable cost per click for the sponsor's market.
Ask the user for any existing rates or offers before suggesting numbers; anchor on what's worked for them.

## 4. Build it
Default to a single web page (an artifact the user can share) or a doc. Sections:
1. One-line positioning: who the audience is, in plain words.
2. Headline numbers (3–5 big stats).
3. Audience: countries, devices, interests (from top content).
4. Placements with specs (format, character limits, image sizes, lead time).
5. Pricing or "rates on request".
6. Past sponsors / results.
7. Booking contact and process.

## Output
The media kit (page or doc), plus a short note listing every number's source and anything the user should verify before sending. Offer an outreach email template, in the email compose card if the user wants a draft.
