---
name: analytics-migration
description: Plan and execute a move from one analytics tool to another (Google Analytics 4, Plausible, Fathom, Umami, Simple Analytics, PostHog, Matomo, or Mixpanel to Runlight or any other tool), mapping events, goals, UTMs, and history, running both in parallel, and cutting over safely. Use for "migrate off Google Analytics", "switch analytics provider", "replace GA4", "move from Plausible/Umami to Runlight", or "import my old analytics data".
---

# Analytics migration

Nothing about a migration is hard. Forgetting one piece is. This skill is a checklist with judgement.

## 1. Inventory the old setup
Run the `analytics-audit` skill (or its inventory step) first if the codebase hasn't been audited. You need:
- Every script/SDK and where it's loaded.
- Every custom event: name, trigger, properties.
- Every goal/conversion/key event and its definition (event, page, or click), revenue settings.
- Funnels, segments, filters, excluded IPs/hosts, cross-domain setup.
- Reports and dashboards people actually use, and **who** reads them. Ask; this decides what must exist on day one.
- Integrations: ads platforms, Search Console, BigQuery exports, Slack/email reports.

## 2. Map old → new
Produce a mapping table. For the target tool, read its docs for exact capabilities. For Runlight: https://runlight.sh/docs/ (goals: page, event, click; funnels up to 8 steps; event properties; short links; AI agent tracking; email reports; MCP).

| Old | Type | New equivalent | Notes |
|---|---|---|---|
| `sign_up` (GA4 key event) | event | `runlight("Signup")` + event goal | rename to house convention |
| `/thank-you` destination goal | page | page goal `/thank-you*` | |
| `purchase` with `value` | event | `runlight("Purchase", { revenue })` + goal with amount from property | currency per goal |
| Enhanced measurement: outbound/downloads | auto | built in (`Outbound link`, `File download`) | delete custom code |
| Audiences/remarketing | ads | **no equivalent** in cookieless tools | decide consciously |

Call out everything with **no equivalent** explicitly (user-level cohorts, cross-device IDs, demographics, remarketing audiences, BigQuery raw export). The user should choose to drop them, not discover it later.

## 3. History
Options, cheapest first:
1. **Keep the old tool read-only** for historical lookups. GA4's standard reports stay available; its data retention setting (2 or 14 months) limits explorations. Export what you need before you close anything. (Universal Analytics data was deleted in 2024, so there is nothing left to export from it.)
2. **Export summaries** (monthly visitors, top pages, sources, conversions) to CSV/Sheets for year-over-year comparisons.
3. **Import** if the target supports it. Runlight imports Umami visit history (`POST /runlight/api/import/umami/websites` to list the account's sites, then `POST /runlight/api/import/umami/visits` with a cursor loop) and accepts a visits CSV, up to 2,000 rows per call, oldest first (`POST /runlight/api/import/csv/visits`; the format is at https://runlight.sh/docs/dashboard/ and the endpoints at https://runlight.sh/docs/api/). Imports need `RUNLIGHT_TOKEN` or a signed-in dashboard session, not a read or manage token, and Settings → Import does the same without code. Short links import from Umami, Dub, Bitly, Short.io, and Rebrandly. Don't promise an import path the docs don't describe.

## 4. Run in parallel (2-4 weeks)
- Install the new tool alongside the old one (use `runlight-install` for Runlight).
- Compare daily totals, top pages, top sources, and each mapped goal. Expect differences: cookieless tools typically count **more** visitors than consent-gated GA4 (no banner rejection) and fewer bots; definitions of "visit" and "bounce" differ. Runlight counts a visitor once per day, so compare visitors day by day; a multi-day Runlight total sums daily counts and runs well above a tool that counts users across days. Explain differences; don't chase exact parity.
- Fix any mapping where the *trend* disagrees, not just the level.

## 5. Cut over
- [ ] Every must-have report has a new home and the reader has seen it.
- [ ] Goals and funnels configured and verified with test conversions.
- [ ] Integrations replaced or consciously dropped.
- [ ] Old script removed from every layout; consent banner updated or removed if the new tool doesn't need it (see `privacy-review`).
- [ ] Privacy policy updated.
- [ ] Old property set to read-only/archived; exports saved.
- [ ] Old tracking code, env vars, and dead helpers deleted.

## Output
The mapping table, a dated plan (inventory → parallel run → cutover), the list of capabilities being dropped, and the parallel-run comparison when data exists. Ask before removing anything.
