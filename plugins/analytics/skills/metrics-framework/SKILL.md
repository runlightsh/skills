---
name: metrics-framework
description: Define the handful of metrics a product, site, or team should actually watch (a north star metric, its input metrics, guardrails, precise definitions, targets, and a review cadence) and map each to how it's measured. Use for "what metrics should we track", "define our KPIs", "north star metric", "build a metrics dashboard spec", "what should our weekly review look at", or when a team is drowning in dashboards and agreeing on nothing.
---

# Metrics framework

Fewer, better-defined metrics beat a wall of charts. Output a one-page framework the team can argue with, then adopt.

## 1. Understand the business (ask only what you can't infer)
- What the product is, who pays, how it makes money (subscription, one-off, ads, sponsorship, services).
- Stage: pre-launch, early traction, growth, mature. Stage changes the north star.
- What decision the team keeps failing to make. The framework should make that decision easier.
- What's measurable today (analytics tool, billing system, email platform, database).

## 2. Build the tree
- **North star:** the one number that best captures value delivered *and* predicts revenue. It's usually a count of an engaged behaviour over time, not revenue or pageviews.
  - Newsletter: weekly engaged readers (opened or clicked in the last 4 sends).
  - SaaS: weekly active accounts doing the core action.
  - Content site: monthly engaged visits (e.g. visits with 2+ pageviews or a goal), or returning readers if logins or an email list can count them (cookieless analytics can't).
  - Marketplace: successful transactions per week.
  - Indie tool / open source: weekly active installs or verified installs sending data.
- **Inputs (3-5):** levers the team can move that drive the north star. Usually acquisition, activation, engagement/retention, monetisation.
- **Guardrails (2-3):** things that must not get worse while chasing the inputs (unsubscribe rate, refund rate, page speed, support load, bounce on key pages).

Avoid vanity metrics (total pageviews, all-time signups, follower counts) unless they genuinely drive a decision.

## 3. Define every metric precisely
For each one:

| Field | Example |
|---|---|
| Name | Activated accounts |
| Definition | Accounts that create their first project within 7 days of signup |
| Formula | count(accounts where first_project_at − created_at ≤ 7d) / signups in cohort week |
| Source | App database (projects table) |
| Granularity | Weekly cohort |
| Owner | Product |
| Current value | (fill from data or "unknown") |
| Target | 40% by Q2 |
| Why it matters | Activated accounts retain 4× better |

Be explicit about time windows, exclusions (internal accounts, test data, bots), and timezone. Two people should compute the same number from the definition.

## 4. Map to tools
State honestly which metrics web analytics can and can't measure. Cookieless analytics (e.g. Runlight, Plausible) measure visits, sources, pages, events, and goal conversions well, but don't track individual users across days; retention and per-user activation come from the app database or billing. Map each metric to its source and, for web metrics, to the exact goal/event/filter (for Runlight: goal names, funnel steps, `channel`/`source` filters).

## 5. Cadence
- Weekly: north star + inputs, 15 minutes, one owner presents, decisions logged.
- Monthly: guardrails, channel mix, cohort retention.
- Quarterly: revisit targets and whether the north star still fits.
If the team uses scheduled reports, propose the exact report (e.g. the `runlight-weekly-digest` skill on a weekly scheduled task).

## Output
A one-page framework: the tree (north star → inputs → guardrails), the definitions table, the tool mapping with gaps, the cadence, and the 2-3 instrumentation tasks needed to measure what can't be measured yet. Offer it as a doc the team can comment on.
