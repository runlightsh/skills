---
name: newsletter-loop
description: Connect email newsletter stats (Kit/ConvertKit, Beehiiv, Buttondown, Mailchimp, Ghost, Substack exports) with website analytics to follow the whole loop (send, open, click, visit, convert, and new subscribers from the site) and find which issues, links, and signup forms actually grow the business. Use for "which newsletter issue drove signups", "newsletter analytics", "is my newsletter worth it", "where do my subscribers come from", "best performing issues", or newsletter growth reviews. For one send's results from Runlight alone, runlight-campaign-report is quicker.
---

# Newsletter loop

Email tools stop at the click. Web analytics starts at the visit. This skill joins them.

## The loop
```
Site visitor → subscribes (signup form/page) → receives issue → opens → clicks → visits site → converts (buys, signs up, upgrades) → (shares → new visitors)
```
Measure each arrow you have data for. Name the arrows you can't measure.

## 1. Data
- **Email platform** (connector or export): per send: date, subject, recipients, unique opens, unique clicks, per-link clicks, unsubscribes; subscriber growth by source/form.
- **Web analytics** (Runlight MCP or other): visits and conversions filtered by the newsletter's traffic: `utm_medium:is:email` and/or `utm_source:is:<newsletter>`, `utm_campaign` per issue, `utm_content` per link; plus the signup goal by `entry` page and `channel`.
- If links aren't tagged, fall back to `source`/`referrer` (email client domains, the platform's link domain) and recommend tagging (`utm-builder`, `runlight-link-kit`).

## 2. Outbound: what each issue drove
Per issue (last 10-20 sends):
| Issue | Sent | Click rate | Clicks | Site visits | Visit/click | Conversions | Unsubs |
- Visits ÷ clicks below ~70% → link mismatch, bot clicks from security scanners, or untagged links.
- Rank issues by **conversions**, then visits; compare with open rate to show opens don't predict outcomes.
- Per link (`utm_content`): which placement wins (top link, inline, P.S., buttons vs. text).
- Topic patterns across the best issues.

Note: security scanners in corporate inboxes click every link. Treat clicks in the first minute after sending, or 100% click-through from one domain, with suspicion; site visits are the cleaner signal.

## 3. Inbound: where subscribers come from
- Signup goal (`list_goals`/`get_goal` in Runlight) by entry page, channel, and source → which content and channels create subscribers.
- Signup rate per top entry page (signups ÷ entry visits) → which pages deserve a better form or a content upgrade.
- Match to the email platform's form/source report where available.

## 4. Health
- Growth: net subscribers per month (new − unsubscribes − cleaned).
- Engagement trend: click rate over the last 10 sends (opens are unreliable because of mail privacy protection).
- Revenue per subscriber if paid tiers, sponsorships, or product sales are tracked.

## Output

```
**Newsletter loop · <name> · last <n> issues**
**In one line:** <e.g. "Issues with a single CTA drive 3× the signups; the footer form on /blog converts best.">

**Top issues by outcome** (table)
**Best placements:** …
**Where subscribers come from:** <entry pages/channels with signup rates>
**Leaks:** <untagged links, low visit/click, forms with low conversion>
**Do next:** 1. … 2. … 3. …
```
