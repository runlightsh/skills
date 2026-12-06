---
name: runlight-404-fixer
description: Turn the broken URLs real visitors hit (Runlight's 404 events) into redirects and link fixes in the codebase, matched to the right destination and written in the project's own redirect format. Use for "fix my 404s", "what broken links are people hitting", "add redirects", "clean up dead URLs after a migration or redesign", when the Runlight MCP is connected and the code is available.
---

# 404 fixer

From "people hit these dead URLs" to a reviewed diff. Read `references/runlight-mcp.md` first.

## 1. Make sure 404s are being recorded
Runlight records a `404` event (property `path`) only when the not-found template's script tag has `data-404`. The WordPress, Drupal, and Craft plugins add it automatically.
- `get_breakdown` → `event` for `90d`. No `404` row means either nothing 404'd or `data-404` is missing. Find the not-found template (`app/views/errors/not_found`, `app/not-found.tsx`, `404.html`, `templates/404.twig`, theme `404.php`…), propose adding `data-404` to the script tag, and stop there until it's deployed and has collected data.

## 2. Pull the broken paths
- `get_event_properties` for event `404`, key `path`, `limit: 100`, period `90d` (or `30d` for busy sites). Keep counts.
- For the top paths, work out where people came from. Runlight doesn't record same-site referrers, so:
  - **Arrived from outside** (the 404 was the visit's first page): `get_breakdown` → `source` and `referrer` (host only) filtered `entry:is:<path>`. That's **a link you don't control**, so redirect it.
  - **Clicked inside your site**: `get_journeys` with `end: <path>` shows the pages people were on just before. That's **a broken link on your own site**, so fix the link at its source and add the redirect too.
- Ignore scanner junk: `/wp-admin`, `/.env`, `/xmlrpc.php`, `/phpmyadmin`, `*.php` on a non-PHP site, `/.git/`. List them separately as "probes, no action".

## 3. Find the right destination
For each real path, in this order:
1. **Exact successor:** the same slug under a new prefix (`/blog/x` → `/posts/x`), a renamed route in git history (`git log --diff-filter=R --name-status`, `git log -S '<old-slug>'`), or CMS slug history.
2. **Close match:** compare against the current routes/sitemap (`rails routes`, the Next.js `app/` tree, the CMS entry list, `sitemap.xml`). Normalise case, trailing slashes, `.html`, and typos; prefer a match with the same keywords.
3. **Parent:** the section index (`/docs/old-page` → `/docs`).
4. **None:** leave as 404 (or 410 if it was deliberately removed). Don't redirect everything to the homepage; that's a soft 404 for search engines and annoying for people.

Mark confidence: **high** (git history or exact slug), **medium** (keyword match), **low** (parent). Low-confidence ones need a human eye.

## 4. Write the redirects in the project's format

| Stack | Where |
|---|---|
| Rails | `config/routes.rb`: `get "/old", to: redirect("/new", status: 301)` |
| Next.js | `next.config.js` `async redirects()` with `permanent: true` (sends 308) |
| Nginx | `location = /old { return 301 /new; }` |
| Apache | `.htaccess`: `Redirect 301 /old /new` |
| Netlify / Cloudflare Pages | `_redirects`: `/old /new 301` |
| Vercel | `vercel.json` `redirects` |
| Craft CMS | Retour plugin or `config/routes.php`; for many, a CSV import |
| WordPress | Redirection plugin import CSV, or `.htaccess` |
| Laravel | `Route::redirect('/old', '/new', 301);` |
| Express | `app.get('/old', (req, res) => res.redirect(301, '/new'))` |

Use whatever pattern the project already uses for redirects; if there's an existing redirects file, append to it in the same style. Use 301 for permanent moves (308 where the framework's "permanent" option sends it; search engines treat both the same). Fix internal links at their source too (grep the codebase/content for the old path).

## 5. Verify
After the user deploys, re-run `get_event_properties` for `404` over the following week; fixed paths should disappear. Locally, `curl -I <origin>/<old-path>` should return 301 with the right `Location`.

## Output

```
**404 fixer · last <period>**
<n> broken paths hit <m> times. <k> fixed below, <j> need a decision, <p> are scanner probes.

| Path | Hits | From | → Destination | Confidence | Fix |
|---|---|---|---|---|---|

**Internal broken links to fix:** <file:line → new path>
**Needs a human:** <low-confidence or no match>
**Probes (ignore):** <list>
```
Show the diff and wait for approval before editing files. Never deploy.
