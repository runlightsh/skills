---
name: ab-test
description: Design, size, instrument, and read out A/B tests on conversion rates, covering the hypothesis, sample size and duration, variant assignment, tracking, and a statistically honest verdict. Use for "should I A/B test this", "how long should my test run", "how many visitors do I need", "is this result significant", "set up an experiment", or "read out my A/B test", for marketing, product, and dev teams.
---

# A/B test

Most small-site tests are underpowered and get called early. This skill prevents both.

## 1. Should this even be a test?
Ask before designing:
- **Volume:** run `size` (below). If it needs more than ~8 weeks, don't test this change at this metric. Test a bigger change, a higher-traffic step (click-through instead of purchase), or just ship it and monitor with `release-impact`.
- **Reversibility:** a cheap, reversible, obviously-better fix (broken button, typo, missing CTA on mobile) doesn't need a test.
- **One clear metric:** a primary metric chosen *before* the test, plus 1-2 guardrails.

## 2. Hypothesis
"Changing **X** for **audience Y** will increase **metric Z** by at least **N%** because **reason**." Write it down; it sets the MDE and stops post-hoc storytelling.

## 3. Size it

```bash
python3 scripts/ab_test.py size --baseline 0.04 --mde 0.20 --daily-visitors 600
```
- `--baseline`: current rate of the primary metric for the tested audience (pull it from analytics for the last 4 weeks).
- `--mde`: smallest *relative* lift worth detecting. Be realistic: 10-30% for meaningful page changes; under 10% needs big traffic.
- Run whole weeks (the script rounds up) to cover weekday cycles. Minimum one full week even if the math says less.
- More than two variants: each extra variant needs the same per-variant sample; correct for multiple comparisons (simplest: divide alpha by the number of comparisons with control, e.g. `--alpha 0.025` for A vs B and A vs C).

## 4. Assign and instrument
- **Assignment** happens in the app or at the edge, not in the analytics tool: a random, sticky split (hash of a first-party ID or session; a server-set cookie or local storage where consent rules allow). Log assignment server-side if possible.
- Cookieless analytics (Runlight, Plausible, Fathom) don't keep persistent user IDs, so they count **visits/visitors per period**, not users across days. That's fine for most landing/pricing tests; for multi-day journeys, read conversions from your own database by assigned variant.
- **Tracking with Runlight** (works the same way in most event-based tools):
  - On exposure: `runlight("Experiment viewed", { experiment: "pricing-headline", variant: "b" })`
  - On conversion: include the variant: `runlight("Signup", { experiment: "pricing-headline", variant: "b" })`
  - Check the split with the MCP `get_event_properties` (event `Experiment viewed`, then `Signup`, key `variant`) for the test dates, or `GET /runlight/api/event-props?event=Signup&key=variant&from=…&to=…` with a read token (`limit` up to 1000).
  - **Count people, not events, for the readout.** Event counts include repeat views and repeat conversions, and the z-test assumes one trial per person, so exposures ÷ conversion events overstates certainty. Two clean options: give each variant its own URL (`/pricing` vs `/pricing-b`, at the cost of a redirect) and read visitors and converted visitors with `get_stats` and `list_goals` filtered `page:is:<variant URL>`; or log assignment and conversion per user in your own database.
- QA both variants on desktop and mobile before starting; confirm events fire per variant.

## 5. While it runs
- Don't stop early because it "looks significant". Peeking inflates false positives. Decide the end date from the sizing and stick to it.
- Do stop early for a broken variant or a guardrail collapsing.
- Check the split daily for the first two days; a lopsided split (sample ratio mismatch) means assignment or tracking is broken.

## 6. Read out

```bash
python3 scripts/ab_test.py readout --a-visitors 5120 --a-conversions 205 --b-visitors 5088 --b-conversions 251
```
Report the absolute and relative difference with the confidence interval, not just the p-value. "Not significant" means "can't tell at this size", not "no effect"; the CI shows the plausible range. Check guardrails and the main segments (device, top channel) for direction, without fishing for a winner inside subgroups.

## Output

```
**<Experiment> · <dates>**
Hypothesis: …
Primary metric: …  Guardrails: …

| Variant | Visitors | Conversions | Rate |
|---|---|---|---|

Lift: <+x% (CI a% to b%)>, p = …
**Decision:** ship B / keep A / inconclusive → <next step>
Guardrails: …
Learned: <one sentence that informs the next test>
```
