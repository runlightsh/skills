---
name: bot-forensics
description: Investigate suspicious or fake traffic in analytics — referral spam, scrapers, click fraud, headless browsers, fake AI agents spoofing GPTBot or ClaudeBot, security scanners clicking email links, and probe requests — then quantify it, explain how to exclude or block it, and correct the reports it distorted. Use for "this traffic looks fake", "referral spam", "why is bounce rate 100% from this source", "are these bots", "is this AI crawler real", or "my numbers are inflated".
---

# Bot forensics

Prove it's bots before excluding it, and quantify what it distorted.

## 1. Find candidates
From the analytics tool (Runlight MCP: `get_breakdown` for `source`, `referrer`, `country`, `city`, `browser`, `browser_version`, `os`, `screen`, `language`, `page`, `hostname`; `get_timeseries` by hour; `get_visit_times`) and, if available, server access logs.

Signals, strongest first:
| Signal | Looks like |
|---|---|
| **Engagement** | ~100% bounce and ~0s duration from one source/country/browser combination |
| **Shape** | Perfectly flat hourly traffic, or a burst at the exact same minute each day; no weekday pattern |
| **Fingerprint** | One rare `browser_version` or `screen` size (e.g. 800×600, 1024×768) dominating a segment; missing `language` |
| **Hostname** | Traffic recorded for hostnames that aren't yours (someone copied your script or is spamming events) |
| **Referrer** | Domains selling SEO/traffic, random-word domains, your own domain with odd paths |
| **Pages** | Hits on `/wp-login.php`, `/.env`, `/xmlrpc.php`, admin paths on sites that don't have them (404 events) |
| **Conversion** | Thousands of visits, zero conversions, when similar sources convert |
| **Email clicks** | Every link in a newsletter clicked within seconds of sending, from one corporate domain: link-scanning security tools |

## 2. AI agent spoofing
In Runlight, `get_breakdown` → `ai_agent` marks rows `claimed: true` when the fetch didn't come from the company's published IP ranges. OpenAI, Anthropic, Perplexity, Mistral, DuckDuckGo, and Common Crawl publish ranges, so large claimed volume for their agents is likely impersonation (scrapers wearing a GPTBot costume). Meta, Amazon, ByteDance, Cohere, You.com, Diffbot, and Timpi don't publish lists, so theirs are always "claimed" and that alone proves nothing. Verification only works if the real client IP reaches Runlight (check `trustProxy` behind a CDN).

## 3. Quantify the distortion
For each confirmed bot segment: visits/pageviews per day, share of total, and how much it moved the headline metrics (bounce rate, visit duration, conversion rate). Recompute the key numbers excluding the segment (filter `source:not:<x>`, `country:not:<y>`) so the user sees the real trend.

## 4. Fix
In order of preference:
1. **Block at the edge** (Cloudflare/WAF rules, nginx deny, rate limits) for scrapers and probes. Generate the exact rule for the user's stack; ask before applying.
2. **robots.txt** for legitimate crawlers the user wants out (only well-behaved bots obey it; it doesn't stop scrapers or spoofers).
3. **Exclude from analytics:** Runlight already drops known bots and automation (Playwright, Selenium, Puppeteer) and keeps AI agents out of visitor counts; for residual spam, use filters in reports (`not`), set the site's `hostnames` (the default empty list accepts any hostname) so traffic recorded under foreign hostnames is ignored, and `data-exclude` for internal paths. Other tools: bot filtering settings, hostname filters, IP exclusions.
4. **Email link scanners:** judge newsletters by site visits and conversions rather than raw clicks; many email platforms have bot-click filtering to turn on.
5. **Report it:** to the referrer's host or ad network if it's click fraud on paid campaigns.

## Output

```
**Bot forensics · <site> · <period>**
**Verdict:** <e.g. "~18% of October visits were referral spam from 3 domains; real bounce rate is 41%, not 58%.">

| Segment | Evidence | Visits/day | Share | Confidence |
|---|---|---|---|---|

**Corrected headline numbers:** <before → after exclusion>
**Fixes:** <edge rule / robots / analytics filter, with exact config>
**AI agents:** verified vs. claimed summary
```
Be explicit about confidence; don't label a real but unusual audience (a single company, a classroom, a country you didn't expect) as bots without strong evidence.
