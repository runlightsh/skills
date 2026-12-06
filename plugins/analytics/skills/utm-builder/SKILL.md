---
name: utm-builder
description: Build consistent UTM-tagged links and lint existing ones so campaign attribution stays clean, with naming conventions for utm_source, utm_medium, utm_campaign, utm_content, and utm_term, bulk link generation, and finding messy or duplicate values. Use for "create UTM links", "tag my newsletter links", "UTM naming convention", "clean up our UTMs", "why is my campaign split", or preparing links for a launch, newsletter, sponsorship, or ad campaign. To turn a whole draft's links into Runlight short links, use runlight-link-kit.
---

# UTM builder

Bad UTMs are the #1 reason marketing reports lie. This skill enforces one convention and checks the links before they ship.

## Convention (default)
Use the team's existing convention if one exists; otherwise:

| Param | Rule | Examples |
|---|---|---|
| `utm_source` | Where the click happened, the platform or publication. lowercase, hyphens. | `newsletter`, `x`, `linkedin`, `hacker-news`, `bytes-dev` (a sponsor) |
| `utm_medium` | The channel type. **Fixed list only.** | `email`, `social`, `paid-social`, `cpc`, `display`, `referral`, `affiliate`, `sponsorship`, `qr`, `podcast`, `video`, `sms`, `push` |
| `utm_campaign` | The initiative, stable across channels. `yyyy-mm-slug` or `slug`. | `2026-11-runlight-launch`, `black-friday` |
| `utm_content` | Which link/placement inside the message. | `hero-button`, `footer-link`, `ps-line`, `image` |
| `utm_term` | Paid keyword or audience only. Usually omit. | `privacy-analytics` |

If the site uses Runlight, mediums map to channels like this: `email`/`newsletter` → Email; `social`/`paid-social` → Social; `cpc`/`display` → Paid Search only for search-engine sources; anything else tagged (`sponsorship`, `affiliate`, `podcast`) → Campaign. Pick mediums with that in mind.

Rules: lowercase everything; hyphens, not spaces or underscores; no personal data; never tag **internal** links (it overwrites the real source of the visit); keep `utm_campaign` identical across every channel of the same initiative.

## Build
Use the script for anything more than a couple of links:

```bash
# one link
python3 scripts/utm.py build https://runlight.sh/ --source newsletter --medium email --campaign 2026-11-runlight-launch --content hero-button

# bulk from CSV (columns: url,source,medium,campaign,content,term) → adds a tagged_url column
python3 scripts/utm.py build-csv links.csv > tagged.csv
```

The script normalises values to the convention (lowercase, hyphens, accents stripped), leaves existing query params and fragments exactly as they were, replaces any old `utm_*` tags, and warns about anything off-convention. A required value that normalises to nothing is an error.

If the user wants short links, suggest their link shortener (Runlight short links: `POST /runlight/api/links` or bulk `POST /runlight/api/links/import` with a `RUNLIGHT_TOKEN`; ask before writing).

## Lint
For a list of URLs (a newsletter draft, a spreadsheet, an exported breakdown of `utm_campaign`/`utm_source`/`utm_medium` values):

```bash
python3 scripts/utm.py lint urls.txt          # one URL per line
python3 scripts/utm.py lint-values values.csv # columns: param,value[,visits]
```

It flags: uppercase/spaces/underscores, mediums not on the allowed list, values that collide when normalised (`Newsletter` vs `newsletter` vs `news-letter`), missing `utm_source`/`utm_medium`/`utm_campaign`, tagged internal links (pass `--on-site example.com` only when the URLs were collected from your own pages; links in emails, ads, and posts *should* be tagged), and PII-looking values (emails, long numeric IDs).

With an analytics MCP connected (e.g. Runlight `get_breakdown` for `utm_source`, `utm_medium`, `utm_campaign` over `12mo`), pull the real values first and lint those; report how much traffic is split across colliding names.

## Output
The tagged links (a table or CSV), lint findings grouped by severity, and, for clean-ups, a mapping of messy value → canonical value the team can use going forward.
