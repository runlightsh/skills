---
name: runlight-content-audit
description: Audit a site's content with Runlight data and sort every meaningful page into expand, update, fix the exit, consolidate, retire, or leave alone. Use for "which blog posts should I update", "content audit", "what content is working", "what should I write more of", "find dead pages", or SEO content pruning, when the Runlight MCP is connected.
---

# Content audit

Turn page-level data into a short, ranked to-do list. Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## Scope
- Default period: the last 90 full days (`from`/`to`), compared with the 90 days before. For seasonal sites, compare with the same 90 days last year instead (breakdowns have no `compare`, so pass last year's dates).
- Default section: the whole site. If there's an obvious content area (`/blog`, `/guides`, `/docs`, `/tips`), ask once or just use it with `page:contains:/blog`.
- Ignore pages with fewer than ~30 pageviews in the period unless the user is auditing a small site, or the page is a Retire candidate (step 8). Report how many were skipped.

## Data pass
1. `list_sites` → timezone.
2. `get_breakdown` → `page`, `limit: 100`, paging with `page: 2, 3…` until rows fall below the traffic floor. Run it for both windows (`from`/`to`), since breakdowns have no comparison input. Page rows carry `visitors`, `pageviews`, `timeOnPage` (ms of engaged time per view), and `scrollDepth` (%), which are the engagement signals to use.
3. `get_breakdown` → `entry`: which pages people land on first (the SEO/social front doors). Entry rows carry `visits`, `bounceRate` (0-1), and `visitDuration` (ms).
4. `get_breakdown` → `exit`: where visits end.
5. `get_breakdown` → `page` filtered `channel:is:Organic Search`, for search-driven pages specifically.
6. `get_breakdown` → `entry` filtered `channel:is:AI` (pages AI answers send people to) and `get_breakdown` → `ai_page` (pages AI agents fetch; this one ignores filters).
7. `list_goals`, then `get_goal` with the primary goal's `goal_id` → conversions by page. A post that converts is worth more than a post that ranks.
8. The full page list from the sitemap, routes, or CMS. Runlight only returns pages that were viewed, so a published page with no row had zero pageviews in the period: those are the Retire candidates. Without a page list, say Retire couldn't be assessed.

If you have repo or CMS access, also pull each page's last-modified date and word count; it sharpens the "update" calls a lot. Don't guess dates.

## Classify each page

| Verdict | Signals |
|---|---|
| **Expand** | Growing traffic, strong engagement or conversions, high entry share. Write follow-ups, add internal links to it, build a cluster around it. |
| **Update** | Was strong, now declining (beyond the noise threshold), especially in Organic Search; or old and still a top entry page. Refresh facts, dates, screenshots, title. |
| **Fix the exit** | High entry + high exit + short time, but decent topic demand. The page gets people in and loses them. Improve intro, add next-step links/CTA. |
| **Consolidate** | Several pages on overlapping topics each with weak traffic. Merge into one, redirect the rest. |
| **Retire** | Near-zero or no pageviews for 90+ days (including pages from the page list with no row at all), no conversions, no backlinks you know of, no strategic reason to exist. Redirect or noindex. |
| **Leave alone** | Steady and fine. Most pages. Say so. |

Use 404 events (`get_event_properties` for event `404`, key `path`) to list broken URLs people actually reach; each one is either a redirect to add or a link to fix.

## Output

```
**Content audit · <section> · last 90 days vs. previous 90**
<n> pages reviewed, <m> skipped for low traffic.

**Top 5 moves** (biggest expected impact first)
1. <Verdict> · <page> · <why, with numbers> · <specific action>
…

**By verdict**
| Page | Verdict | Pageviews (Δ) | Entry share | Conversions | Note |
|---|---|---|---|---|---|

**Broken links people hit:** <path → suggested redirect>, …

**Patterns:** <1-3 observations: e.g. "Tutorials outperform opinion posts 3:1 on time and conversions.">
```

Keep the table to the pages with a verdict other than "Leave alone" unless the user wants the full list; offer a CSV of everything.
