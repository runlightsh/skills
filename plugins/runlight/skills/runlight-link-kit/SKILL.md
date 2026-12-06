---
name: runlight-link-kit
description: Take a newsletter, launch post, sponsorship brief, or social thread draft and turn every link in it into a consistently UTM-tagged Runlight short link, created in bulk, then hand back the draft with the new links swapped in. Use for "tag the links in my newsletter", "make short links for this issue", "prep links for my launch", "bulk create short links", or "import my Bitly/Dub links into Runlight".
---

# Link kit

Draft in, trackable draft out. Read `references/runlight-mcp.md` first.

## 1. Extract
- Pull every URL from the draft (Markdown, HTML, or plain text), keeping its anchor text and position.
- Classify: **own site** (hostnames of a Runlight site from `list_sites`), **external**, **unsubscribe/system links** (email platform merge tags, `{{ unsubscribe }}`, `*|UNSUB|*`, mailto: → never touch these).
- Ask once if it's unclear whether external links should be short-linked (some newsletters want click counts on sponsor links; others don't touch outbound links).

## 2. Tag
Apply one convention (match the team's if they have one; otherwise):
- `utm_source` = the publication or platform (`newsletter-name`, `x`, `linkedin`)
- `utm_medium` = `email` / `social` / `sponsorship` / `referral`
- `utm_campaign` = the issue or launch slug (`issue-42`, `2026-11-runlight-launch`), identical for every link in the draft
- `utm_content` = the placement, derived from position or anchor text: `hero`, `cta-button`, `sponsor-1`, `footer`, `ps`. Make each unique within the draft so `runlight-campaign-report` can tell links apart.

Only tag links pointing at your own sites (UTMs on someone else's site are their data, not yours). External links get short links for click counts, without UTMs, unless the user says otherwise. If the `utm-builder` skill is installed, its `utm.py build-csv` script can do the tagging and linting.

## 3. Create the short links
The MCP is read-only. Creating links needs the HTTP API; **show the user the full list and ask before writing.**
- Bulk (`POST /runlight/api/links/import`) needs `RUNLIGHT_TOKEN`. A `manage` token can't import.
- With a site-scoped `manage` token, create links one at a time with `POST /runlight/api/links?site=<id>` and `{ "url", "slug", "name", "domain" }`.

```bash
curl -X POST "<origin>/runlight/api/links/import" \
  -H "Authorization: Bearer $RUNLIGHT_TOKEN" -H "content-type: application/json" \
  -d '{"rows":[{"url":"https://example.com/post?utm_source=…","slug":"i42-hero","name":"Issue 42 · hero"}]}'
```
- Up to 5,000 rows per call. Slugs: letters, digits, dashes, underscores, unique across all link domains; short and readable (`i42-hero`). Links live at `<app>/go/<slug>` by default; pass `domain` only for a custom link domain already added under Settings → Custom domains (e.g. `t.example.com`).
- The response says which rows failed (slug taken, bad URL); fix and retry only those.
- No token available → output a CSV with `name,url,slug,domain` columns (`name` and `url` required) for Settings → Import → Short links, or the tagged links if they'd rather not shorten.

**Importing from another shortener:** Runlight imports from Umami, Dub, Bitly, Short.io, and Rebrandly under Settings → Import → Short links (or `POST /runlight/api/links/import/<source>` with a cursor loop and `RUNLIGHT_TOKEN`). How much click history comes across depends on the service and plan. The key or password is sent with each step and never saved; re-running skips links that already exist. Prefer the dashboard; run it via the API only with the user's explicit go-ahead.

## 4. Return the draft
Replace each original URL with its short link (or tagged URL) in place, preserving formatting and anchor text. Leave untouched links exactly as they were.

## Output
- The updated draft.
- A table: placement → anchor text → destination → short link.
- Any links skipped and why.
- Reminder: run `runlight-campaign-report` 2-3 days after sending.
