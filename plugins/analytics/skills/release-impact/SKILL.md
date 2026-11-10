---
name: release-impact
description: Measure whether a deploy, redesign, pricing change, migration, or feature launch moved traffic, engagement, or conversions — and rule out tracking breakage first. Use for "did the redesign hurt conversions", "impact of the release", "before/after the launch", "traffic dropped after we deployed", "did the new pricing page work", or post-launch reviews for dev and product teams.
---

# Release impact

A before/after comparison is easy to get wrong. This skill makes it boringly reliable.

## Data source
Use whatever is connected, in this order: the Runlight MCP (`get_stats`, `get_timeseries`, `get_breakdown`, `list_goals`), another analytics MCP, a CSV/export the user provides, or numbers they paste. If nothing is available, ask for a daily export covering 4 weeks before and after.

## 1. Pin down the change
- Exact release timestamp **in the site's timezone** (from git tags, the deploy log, `git log --merges`, or the user). If it rolled out gradually or behind a flag, note the ramp.
- What changed, which pages it touched, and the metric it was supposed to move. Write the hypothesis down before looking at data: "The new pricing page will raise pricing→signup conversion."
- Anything else that happened in the window: campaigns, launches, holidays, SEO updates, outages. These are confounders.

## 2. Rule out instrumentation first
If the release touched templates, layouts, routing, consent, or the analytics code itself, check before anything else:
- Did pageviews or events drop to ~0 on any page or hostname at release time? (`get_timeseries` by hour around the release; `get_breakdown` → `page`/`event`/`hostname` before vs. after.)
- Did an event get renamed or stop firing? Did a success page change URL (breaking a page goal)?
- Did SPA navigation tracking change?
A step change that appears **across every channel at the exact deploy minute** is almost always tracking, not behaviour.

## 3. Compare properly
- Windows: equal length, aligned on weekdays. Default 14 days before vs. 14 days after, excluding the release day itself. Use 28 if volume is low.
- Also compare the same windows **last year** (or the 4 weeks before the "before" window) to estimate normal drift. A +10% that also happened last year at this time isn't your release.
- Segment the metric that matters: affected pages vs. unaffected pages. If the redesign only touched /pricing, unaffected pages are your control group. A change on affected pages beyond the drift on unaffected pages is the best evidence you'll get without an A/B test.
- Check channel mix didn't shift (a campaign starting the same week can fake a conversion change).

Apply the noise thresholds:
| Base volume per window | Call it a change at |
|---|---|
| < 50 | don't — report raw counts |
| 50–500 | ≥ 30% and ≥ 25 absolute |
| 500–5,000 | ≥ 15% and ≥ 75 absolute |
| > 5,000 | ≥ 8% and ≥ 250 absolute |

For conversion rates, compute a two-proportion z-test if both windows have ≥ 30 conversions (the `ab-test` skill's script does this: `python scripts/ab_test.py readout --a-visitors … --a-conversions … --b-visitors … --b-conversions …`). Treat it as a rough guide; before/after isn't randomized.

## 4. Verdict
One of:
- **Moved it** — beyond noise and drift, on affected pages, with a plausible mechanism.
- **No detectable effect** — say what effect size you *could* have detected at this volume.
- **Made it worse** — with the specific page/segment, and a suggested rollback or fix.
- **Can't tell** — confounders or tracking changes; say what would settle it (an A/B test, more time, fixing an event).

## Output

```
**Release impact · <release> · <date/time tz>**
Hypothesis: …
**Verdict:** <one line>

| Metric | Before (14d) | After (14d) | Δ | Same period last year Δ |
|---|---|---|---|---|

Affected pages vs. unaffected: …
Instrumentation check: ✅ no breaks found / ⚠️ <issue>
Confounders: …
Next: …
```
