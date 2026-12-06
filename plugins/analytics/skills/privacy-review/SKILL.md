---
name: privacy-review
description: Review a site's analytics and tracking setup for privacy risk and consent requirements under GDPR/ePrivacy, UK GDPR, Quebec Law 25, PIPEDA, CCPA/CPRA and similar laws, covering cookies, identifiers, PII in URLs and events, third-party transfers, consent banners, and privacy policy accuracy. Use for "do I need a cookie banner", "is our analytics GDPR compliant", "privacy audit", "what does our tracking collect", or before launching in the EU, UK, Quebec, or California.
---

# Privacy review

Find what the tracking stack collects, where it goes, and what that implies. You are not a lawyer and must say so once in the output; the job is to produce an accurate fact base and flag risks so the user (or their counsel) can decide.

## 1. Map the data flow
From the codebase and, if possible, a live page load with network inspection:
- Every script/SDK/pixel, who operates it, and the domains it sends to.
- Cookies and storage set (name, party, lifetime, purpose). In a browser: storage + `document.cookie` after a fresh load, before any consent click.
- Identifiers: persistent user IDs, device fingerprints, IP handling (stored? truncated? hashed?), cross-site tracking.
- Data in URLs, titles, and event properties: emails, names, account IDs, tokens, search terms, health/financial info.
- Where data is stored and processed (provider region, self-hosted?).
- Session replay / heatmaps (they can capture form inputs).

## 2. Classify each tool

| Class | Examples | Typical implication |
|---|---|---|
| **Strictly necessary** | session cookies, CSRF, load balancing | No consent needed anywhere. |
| **Cookieless, no personal data stored** | Runlight, Plausible, Fathom, Umami (default configs), server logs with truncated IPs | Often usable without a consent banner in many jurisdictions; still disclose in the privacy policy. Verify the specific configuration and local guidance; some EU regulators read ePrivacy strictly for *any* device access. |
| **Cookies/identifiers for analytics** | GA4, Mixpanel, PostHog (default), Amplitude | Usually requires prior opt-in consent in the EU/UK/Quebec; opt-out notice in many US states. |
| **Advertising/cross-site** | Meta, TikTok, LinkedIn, Google Ads pixels | Opt-in consent in EU/UK/Quebec; "sale/sharing" opt-out under CCPA/CPRA; strongest scrutiny. |
| **Session replay** | Hotjar, Clarity, FullStory | Consent + input masking. |

## 3. Check the specific failure modes
- Non-essential tools firing **before** consent (check network on first load).
- Consent banner that has no real "reject" or makes rejecting harder than accepting (EU/UK regulators target this).
- "Reject" not actually stopping the tools.
- PII leaking into analytics through URLs (`/reset?token=`, `?email=`, `/users/jane@x.com/`), fragments, page titles, or event properties. Tools differ: Runlight drops query strings except UTM tags but stores paths, titles, and event properties as sent (and fragments with `data-hash`); GA4 keeps full URLs. Recommend scrubbing with Runlight's `data-before-send` hook, GA4 redaction, or server-side stripping.
- Privacy policy missing tools, purposes, retention, or transfer info, or describing tools that are no longer used.
- Retention set longer than needed. (Runlight: Settings → Data, or `retentionMonths` via `PATCH /runlight/api/sites/:id`; GA4: data retention setting.)
- Global Privacy Control not honoured where required (GPC is a valid opt-out signal under CCPA/CPRA and several other US state laws). Do Not Track isn't legally binding in the major regimes, but California's CalOPPA requires the privacy policy to say how the site responds to it.
- UK: the Data (Use and Access) Act 2025 amends PECR so some analytics storage can run without consent if users get clear information and a simple way to object. Check that the provision is in force and what the ICO's current guidance says before relying on it.
- Quebec Law 25: privacy-by-default for identifying/profiling technologies; a person responsible for personal information named; privacy impact assessment for transfers outside Quebec.

## 4. Recommend
Prefer removing data collection over adding banners. Typical wins: drop unused pixels, replace cookie-based analytics with a cookieless tool where marketing needs allow, scrub URLs, shorten retention, load ad pixels only after consent.

## Output

```
**Privacy review · <site>**  (Not legal advice: a fact base for you or your counsel.)

**What's collected**
| Tool | Operator | Cookies/IDs | Personal data | Sent to | Consent-gated? |

**Risks**
🔴 <e.g. Meta Pixel fires before consent on all pages · file:line>
🟡 …
🟢 …

**Banner needed?** <per jurisdiction the user targets, with reasoning and caveats>
**Privacy policy gaps:** …
**Fixes, in order:** …
```
Ask which jurisdictions matter if the user hasn't said; default to EU + UK + Canada + California.
