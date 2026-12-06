---
name: runlight-conversion-doctor
description: Diagnose where a site's conversion funnel leaks using Runlight goals, funnels, and journeys, and propose specific fixes. Use for "why aren't people signing up", "where do visitors drop off", "improve conversion rate", "funnel analysis", "which traffic converts best", or checkout/signup/pricing page problems, when the Runlight MCP is connected.
---

# Conversion doctor

Find the leak, size it, prescribe one fix at a time. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## 0. Make sure there's something to diagnose
- `list_goals` (period `30d`, or `90d` if volume is low). No goals → stop and offer `runlight-goals-setup`; you can't diagnose conversions you don't count.
- Fewer than ~30 conversions in the period → say the numbers are thin and widen the period before drawing conclusions.
- Sanity-check goal definitions: an event goal on a *button click* measures intent, not completion. Flag it if the goal name suggests a purchase/signup but it fires on click.

## 1. Where does it convert, and where doesn't it?
- `get_goal` with the primary goal's `goal_id` (from `list_goals`) → conversions by **channel**, **source**, and **page**.
- For each major channel, read its rate directly: `list_goals` filtered by `channel:is:<X>` (rate is 0-1: the share of the filtered visitors who converted at least once). Rank channels by rate and by absolute conversions. A channel with lots of traffic and a low rate is the biggest pool of upside.
- Same for top entry pages (`get_breakdown` → `entry`, then `list_goals` filtered by `entry:is:<page>`).
- Device split: `get_breakdown` → `device`, then goals filtered by `device:is:<value>` for each, using the exact values the breakdown returns (e.g. mobile vs. desktop). A large mobile gap is a classic, fixable leak.

## 2. Where does the path break?
- `list_funnels` → if a funnel exists, find the step with the biggest absolute and relative drop.
- No funnel → reconstruct the likely path: landing → pricing/product → signup/checkout → thank-you. Use `get_journeys` with `end` = the conversion page (how converters got there) and `start` = the main landing page (where everyone else went).
- `get_breakdown` → `exit` filtered `page:is:/pricing` (visits that included the pricing/checkout page) → where they gave up.
- Outbound clicks (`get_event_properties` for `Outbound link`, property `url`) on key pages: are people leaving for docs, a competitor, or a payment provider and not coming back?

## 3. Size each leak
For each leak, estimate the upside in conversions/month if it improved to a realistic target (e.g. mobile rate reaching 70% of desktop's, or a funnel step matching the median of the others). Show the arithmetic. Rank by upside, not by how interesting it is.

## 4. Prescribe
For the top 3 leaks, give:
- **Diagnosis**: what the data shows.
- **Hypothesis**: the most likely reason (say it's a hypothesis).
- **Fix**: a concrete change (copy, layout, CTA placement, form fields, page speed, trust signals, pricing clarity).
- **How to check it worked**: the exact Runlight view and the minimum period/volume needed. For bigger bets, suggest an A/B test (the `ab-test` skill from the analytics plugin can size it).

If you can see the page's code or URL, look at it before prescribing. Generic advice ("add social proof") without looking is a last resort and should say so.

## Output

```
**Diagnosis · <goal> · last <period>**
Overall: <rate> (<conversions> of <visitors> visitors)

**Biggest leaks** (ranked by monthly upside)
1. <Leak> · <data> · upside ≈ <n> conversions/mo
   Hypothesis: …  Fix: …  Check: …
2. …
3. …

**What's working:** <best-converting channel/page; protect it and send more traffic there>

**Instrumentation gaps:** <missing funnel, click-based goals, untracked steps>
```
