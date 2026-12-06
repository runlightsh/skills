---
name: revenue-attribution
description: Connect payments (Stripe, Lemon Squeezy, Paddle, Gumroad, Shopify) with website analytics to show which channels, sources, campaigns, and landing pages bring paying customers and revenue (not just visits and signups) without invasive tracking. Use for "which channels make money", "revenue by source", "where do paying customers come from", "is SEO/the newsletter/ads paying off", "CAC by channel", or "track revenue in analytics".
---

# Revenue attribution

Visits are vanity, signups are sanity, revenue is reality. Join them honestly.

## Pick the method (simplest that answers the question)

| Method | How | Good for | Limits |
|---|---|---|---|
| **A. Revenue events in analytics** | Fire a purchase event with the amount after payment succeeds (Runlight: `runlight("Purchase", { revenue: 49, plan: "pro" })` + a goal taking its amount from the `revenue` property). | Revenue by channel/source/page/campaign in the analytics tool directly. | Same-session attribution: counts the visit where the purchase happened. Misses renewals and later conversions. |
| **B. Capture source at landing** | Record `utm_*`, referrer, and landing page when the visitor first lands, carry them to signup, and store them on the user/customer record. Join with the payments table. | True lifetime revenue per channel, renewals, refunds, CAC. | Needs a small code change and your own database. Carrying values in device storage (a cookie, sessionStorage) may need consent in the EU/UK. |
| **C. Export join** | Payments CSV + analytics breakdowns by day/campaign, matched on date and campaign. | Quick, rough answers with zero code. | Correlational only; fine for "did the launch month make money", weak for channel comparisons. |

Recommend A for most small sites, add B when subscriptions or long sales cycles matter. Use C for a first look.

## Implementing A or B
- Fire revenue events from the browser on the success page, after the payment provider redirects back with a session you've verified server-side. Not from a payment webhook: a webhook has no visit attached, so the analytics tool can't credit a channel. Never on the "Buy" click.
- Amount in the main currency unit (49.99, not 4999 cents) unless the tool specifies otherwise; one currency per goal. Runlight shows currencies side by side without converting.
- Method A sees only purchases made during a visit, so it measures new revenue. Renewals happen without a visit; count them with method B or the billing system.
- For B: add columns like `signup_source`, `signup_medium`, `signup_campaign`, `signup_referrer`, `signup_landing_page` on users. Capture them on the landing request: by the signup request the referrer is your own site and the UTMs are gone unless signup happens on the landing page. Carry them in the server session (or first-party storage, with the consent caveat above), write them once at signup, and never overwrite them. No personal data in analytics events.

## Analysis
Period: last 90 days (or 12 months for subscriptions).
- Revenue, customers, and average order value by **channel**, then **source**, then **campaign**, then **landing page**.
- Revenue per visitor by channel = revenue ÷ visitors from that channel. This is the number that compares SEO with ads with newsletters fairly.
- If costs are provided (ad spend, sponsorship fees, tool costs, time × rate): CAC and payback per channel. Don't invent costs.
- For B: LTV by first-touch channel, refund rate by channel.
- Apply the ≥ 30 conversions rule before ranking channels by rate; with fewer, report counts and say it's early.

## Output

```
**Revenue attribution · last <period> · method <A/B/C>**
**In one line:** …

| Channel | Visitors | Customers | Revenue | Rev/visitor | AOV | CAC (if costs) |
|---|---|---|---|---|---|---|

**Best landing pages for revenue:** …
**Caveats:** <attribution model, currencies, sample size>
**Do next:** 1. … 2. … 3. …
```
Ask before changing payment or signup code; show the diff.
