---
name: runlight-goals-setup
description: Decide what a site should count as conversions, instrument the events in code, and create the matching Runlight goals and funnels. Use for "set up goals", "track signups/purchases/downloads", "what should I track", "add conversion tracking", "create a funnel", or right after installing Runlight.
---

# Goals setup

Three parts: decide → instrument → configure. Read `references/runlight-mcp.md` first.

## 1. Decide (keep it small)
Look at the site (codebase, routes, or URL) and propose **3-5 goals**, no more. Good goals are outcomes, not clicks:

| Site type | Typical goals |
|---|---|
| SaaS | Signup completed, trial started, plan purchased (with revenue), pricing page visit |
| Newsletter / creator | Subscribe confirmed, lead magnet download, paid upgrade |
| E-commerce | Purchase (with revenue), add to cart, checkout started |
| Agency / services | Contact form sent, booking made, case study view |
| Docs / open source | Install command copied, GitHub outbound click, docs → signup |

Check what already exists before proposing anything new:
- MCP: `list_goals` and `list_funnels` (definitions and numbers), `get_breakdown` → `event` for `90d` (events already being sent).
- Remember Runlight already records `Outbound link` (with `url`), `File download`, and `404` (with `path`) automatically. Don't re-instrument those.

Confirm the list with the user in one short message if anything is ambiguous (e.g. which plan counts as "purchase"). Otherwise proceed.

## 2. Instrument
Pick the lightest option that measures the real outcome:

| Option | When | How |
|---|---|---|
| **Page goal** | A success page exists (`/thanks`, `/welcome`, `/checkout/success`) | No code. Match with `*` if needed: `/thanks*`. |
| **Event, after success** | Success happens after an API call | Call `runlight("Signup")` in the browser **after** the server's success response, not on submit. |
| **Event with revenue** | Purchases | `runlight("Purchase", { revenue: 49, plan: "pro" })` on the success page. Renewals happen without a visit, so count those in the billing system, not here. |
| **`data-runlight` attribute** | Simple clicks, no JS | `<a data-runlight="Install copied" data-runlight-method="npm">` |
| **Click goal (dashboard)** | Can't edit the markup | CSS selector or link pattern like `https://buy.stripe.com/*`. Only counts from when it's added. |

Rules:
- Event names: sentence case, human-readable, stable, matching the built-ins (`Outbound link`, `File download`): `Signup`, `Purchase`, `Newsletter signup`. Never put IDs, emails, or user data in names or properties.
- Up to 30 properties per event; strings, numbers, booleans.
- If code may run before the script loads, add the queue stub:
  `window.runlight = window.runlight || function () { (window.runlight.q = window.runlight.q || []).push(arguments); };`
- Show the user every code change. Don't deploy.

## 3. Configure goals and funnels
MCP is read-only, so creating goals needs one of:
- **The dashboard** (simplest): Settings → Goals / Funnels. Give the user exact values to paste: name, kind (event/page/click), match, value (none / fixed amount + currency / amount from property, default `revenue`). The dashboard's AI assistant (robot button) can also draft them for a one-click confirm.
- **The HTTP API**: with `RUNLIGHT_TOKEN` or a site-scoped `manage` token, `?site=<id>`, `content-type: application/json`. Ask before running any write with the user's token.
  - Goal: `POST /runlight/api/goals` with `{ "name": "Signup", "kind": "event", "match": "Signup" }`. Page goal: `"kind": "page", "match": "/thanks*"`. Click goal: `"kind": "click", "clickBy": "selector" | "link", "match": "#signup"`. Value: `"valueMode": "fixed", "value": 2, "currency": "USD"` or `"valueMode": "prop", "valueProp": "revenue"` (event goals only). Names are unique per site (ignoring case), up to 80 characters.
  - Funnel: `POST /runlight/api/funnels` with `{ "name", "steps": [{ "kind": "page" | "event", "match": "..." }] }`, 2-8 steps.
  - Existing setup: `GET /runlight/api/goals?definitions=1`, `GET /runlight/api/funnels?definitions=1`.

Suggest one funnel for the main path, e.g. `/` → `/pricing` → event `Signup`.

Goals and funnels are computed at read time, so page and event goals immediately show history. Click goals don't.

## 4. Verify
- Trigger each event once in a real browser, on a host the site counts (automated browsers are dropped as bots; see the `hostnames` note in the reference for localhost).
- `get_realtime`, then `get_breakdown` → `event` for `today` → the event appears.
- `list_goals` for `today` → the goal counted it.
- Ask the user to use `?runlight=ignore` afterwards if they don't want their test visits counted going forward.

## Output
A short plan table (goal → how it's measured → status), the code diff summary, and the exact dashboard/API settings applied or to apply.
