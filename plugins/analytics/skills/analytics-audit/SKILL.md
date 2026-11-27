---
name: analytics-audit
description: Audit a codebase's analytics instrumentation for broken, duplicated, missing, leaky, or privacy-risky tracking from any provider (GA4, GTM, Plausible, Fathom, Umami, PostHog, Mixpanel, Segment, Runlight, pixels). Use for "audit our analytics", "is our tracking working", "why are numbers doubled/missing", "clean up tracking scripts", "what are we tracking", or before a redesign or migration.
---

# Analytics audit

Inventory what's tracked, find what's broken, list fixes by severity. Code-first; data second.

## 1. Inventory
Search the codebase (templates, layouts, `head` partials, tag managers, `package.json`, server middleware, CMS settings, env files):

- **Scripts and SDKs:** `gtag(`, `googletagmanager.com`, `G-` / `UA-` / `GTM-` IDs, `plausible`, `usefathom`, `umami`, `posthog`, `mixpanel`, `analytics.js`/Segment, `hotjar`, `clarity`, Meta/LinkedIn/TikTok/X pixels, `runlight` / `/runlight/s.js`.
- **Custom event calls:** every `track(`, `gtag('event'`, `plausible(`, `posthog.capture(`, `runlight(`, `data-*` tracking attributes. Record name, file:line, trigger, properties.
- **Server-side tracking:** middleware, webhooks to analytics APIs, `rl.observe`, Measurement Protocol calls.
- **Consent:** consent manager, conditional loading, `gtag('consent'…)`.
- **Config:** IDs in env vars vs. hard-coded; per-environment differences.

Write the inventory as a table: provider, where loaded, which pages, events sent, consent-gated (y/n).

## 2. Find problems

| Check | What it looks like |
|---|---|
| **Double counting** | Same provider loaded twice (layout + GTM, or legacy UA + GA4 both firing pageviews). SPA router *and* manual pageview calls. |
| **Missing SPA pageviews** | Client-side routing with a script that only fires on full loads. |
| **Coverage gaps** | Script absent from some layouts (auth pages, checkout, error pages, emails' landing pages, subdomains, docs site). |
| **Events on intent, not outcome** | "Purchase"/"Signup" fired on button click before the request succeeds. |
| **Dead events** | Event names in code that no dashboard, goal, or report uses, or goals that reference events no longer sent. |
| **Naming drift** | `sign_up`, `Signup`, `signup_completed` for one action. |
| **PII leaks** | Emails, names, user IDs, tokens, or search queries in event properties, page titles, or URLs (`?email=`, `/users/123/`, reset tokens). Check query strings forwarded verbatim. |
| **Environment leaks** | Dev/staging/preview traffic sent to production properties. |
| **Self-traffic** | No exclusion for admins/staff. |
| **Performance** | Render-blocking analytics, multiple tag managers, heavy session-replay on every page. |
| **Consent mismatch** | Cookie-setting tools loading before consent; or a banner nagging for tools that don't need consent. |
| **Dead IDs** | Universal Analytics `UA-` IDs (sunset), removed properties, old pixels. |

If you can run the site, open it and watch network requests on 3-4 key pages (home, a content page, signup/checkout, a 404) to confirm what actually fires vs. what the code suggests.

## 3. Cross-check with data (optional)
If an analytics MCP or export is available, compare: pages in the sitemap vs. pages with traffic (coverage), event names in code vs. events received (dead or rogue events), and hostnames receiving traffic (staging leaks). With Runlight, use `get_breakdown` for `hostname`, `page`, and `event`.

## Output

```
**Analytics audit · <repo/site>**

**Inventory**
| Provider | Loaded in | Pages | Events | Consent-gated |

**Findings**
🔴 Critical (wrong numbers or privacy risk)
- <finding> · <file:line> · <fix>
🟡 Should fix
- …
🟢 Nice to have
- …

**Event catalogue:** <name → trigger → properties → used by>
```

Offer to apply the fixes, generate a tracking plan from the cleaned-up event list (`tracking-plan` skill), or plan a migration (`analytics-migration` skill). Don't change code until the user picks.
