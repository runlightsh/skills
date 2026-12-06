---
name: tracking-plan
description: Create or update a tracking plan (the single source of truth for which events a product sends, when, with which properties, and why), plus an event naming convention and typed helpers. Use for "tracking plan", "event taxonomy", "what events should we track", "naming convention for analytics events", "instrument this feature", or when adding analytics to a new feature or product.
---

# Tracking plan

A tracking plan is a contract between product, marketing, and engineering. Every event in it answers a question someone actually asks. Everything else is noise you pay for in maintenance.

## 1. Start from questions, not events
Ask (or infer from the product) the 5-10 questions the team needs answered, e.g.:
- How many people sign up per week, and from where?
- What share of signups activate (do the core thing) within 7 days?
- Which plan do people buy, and what does it earn?
- Where do people abandon onboarding?

Each event must map to at least one question. Write that mapping down.

## 2. Naming convention
Default (adjust to an existing convention if the codebase has one; consistency beats taste):
- **Events:** `Object action` in sentence case, past tense for completed things: `Account created`, `Plan purchased`, `Invite sent`, `Export downloaded` (this matches Runlight's built-ins, `Outbound link` and `File download`). Exception: tools that prefer `snake_case` (`account_created`); pick one and use it everywhere.
- **Properties:** `snake_case`, units in the name: `amount_usd`, `duration_ms`, `plan`, `source`. Exception: a property a tool reads by name keeps that name (Runlight's revenue goals read `revenue` by default).
- **Booleans:** `is_` / `has_` prefixes.
- **Never** put IDs, emails, names, free text, or anything personal in names or properties. Use enums (`plan: "pro"`), not free text.
- Fire on **outcome**, not intent: after the server confirms, not on button click.
- Pageviews are not events; don't create `Pricing viewed` if a page-based goal covers it.

## 3. Write the plan
Produce `tracking-plan.yaml` (or update the existing one) at the repo root or `docs/analytics/`:

```yaml
version: 1
convention: { events: "Object action, sentence case", properties: "snake_case" }
events:
  - name: Account created
    question: How many signups per week, and from which channel?
    trigger: After POST /signup returns 201 (server-confirmed)
    where: app/controllers/registrations_controller.rb, client: SignupForm onSuccess
    properties:
      method: { type: enum, values: [email, google, github], required: true }
      plan: { type: enum, values: [free, trial], required: true }
    goal: true
    owner: growth
    status: planned   # planned | implemented | deprecated
```

Also write a short `TRACKING.md` that explains the convention, how to add an event (PR must update the YAML), and how to deprecate one.

## 4. Generate typed helpers (optional, recommended)
From the YAML, generate a small typed wrapper so names can't drift: TypeScript union types, a Ruby module of constants, etc. Example (TS):

```ts
type Events = {
  "Account created": { method: "email" | "google" | "github"; plan: "free" | "trial" };
  "Plan purchased": { plan: "pro" | "team"; revenue: number };
};
export function track<E extends keyof Events>(name: E, props: Events[E]) {
  window.runlight?.(name, props); // or posthog.capture / plausible / gtag
}
```

Point the wrapper at whatever provider the project uses. If several, the wrapper is where they fan out, which also makes switching providers a one-file change.

## 5. Diff against reality
If code exists, grep for all current tracking calls and mark each event in the plan as implemented, missing, or rogue (in code but not in the plan). Rogue events get either added with a question or scheduled for removal.

## Output
The YAML, TRACKING.md, optional helper, and a short table of gaps (planned but not implemented, implemented but not planned). Ask before editing application code.
