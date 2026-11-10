# Analysis house rules

These keep reports honest. Apply them to every number you write down.

## Before reading anything
- Confirm the site and its timezone. "Tuesday" means the site's Tuesday, not UTC's.
- Pick the period on purpose. Compare like with like: full weeks against full weeks, a month against the previous month or the same month last year. Never compare a partial current day/week to a full one without saying so.

## Noise thresholds
Treat a change as real only when it clears BOTH a relative and an absolute bar:

| Base volume (per period) | Call it a change when |
|---|---|
| < 50 | Don't call trends. Report raw counts only. |
| 50–500 | ≥ 30% and ≥ 25 absolute |
| 500–5,000 | ≥ 15% and ≥ 75 absolute |
| > 5,000 | ≥ 8% and ≥ 250 absolute |

For conversion rates, flag a change only when the period has at least ~30 conversions on each side. Below that, say "too few conversions to tell."

## Look for the boring explanation first
Before crediting a cause, check, in this order:
1. Tracking changes (script removed, new page template, consent change, deploy).
2. Calendar effects (weekend, holiday, month-end, DST shift).
3. A single source or page responsible for most of the delta.
4. Bots or a referral spam domain (a source with ~100% bounce and ~0s duration).
5. Only then: content, campaigns, SEO, product.

## Attribution language
- "Coincided with" unless you have a filter that isolates the cause.
- "Accounts for X% of the change" when one row explains the delta: compute it.
- Never claim causation from a before/after alone.

## Writing it up
- Lead with the one-sentence answer.
- Every number gets its comparison and its base: "312 signups (+18% vs. prior 28 days, from 264)".
- Round sensibly: percentages to whole numbers unless under 10%, durations to seconds.
- End with at most three actions, each tied to a finding. If nothing needs doing, say so.
- Name what you could not check and why.
