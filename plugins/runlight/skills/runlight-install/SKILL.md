---
name: runlight-install
description: Install Runlight (privacy-first, cookieless analytics that runs inside your app) into a codebase and verify it records real visits. Use when someone asks to add analytics, install Runlight, replace Google Analytics/Plausible/Fathom with something self-hosted, or "set up tracking" in a JS/TS, PHP, Python, Rails, Ruby, Go, Java, .NET, Elixir, Rust, WordPress, Drupal, Craft CMS, or Webflow project.
---

# Install Runlight

Goal: Runlight installed, routes mounted, script on every page, and **one real pageview confirmed**. "Installed" without verification is not done.

## 1. Read the current instructions

Fetch `https://runlight.sh/prompt.txt` first. It is the canonical, up-to-date install prompt and overrides anything below when they disagree. Each platform doc is also available as Markdown at `https://runlight.sh/docs/<platform>/index.md`.

## 2. Detect the stack

Look at the repo root before touching anything:

| Signal | Stack | Package / doc |
|---|---|---|
| `package.json` (Next, Express, Astro, SvelteKit, Remix, Hono, Workers…) | JS/TS | `@runlight/sdk` · /docs/install/ |
| `composer.json` | PHP (Laravel, Symfony, plain) | `runlight/runlight` · /docs/php/ |
| `pyproject.toml` / `requirements.txt` | Python (Django, Flask, FastAPI) | `runlight` · /docs/python/ |
| `Gemfile` + `config/application.rb` | Rails | `runlight` gem + `bin/rails generate runlight:install` · /docs/rails/ |
| `Gemfile` without Rails | Rack (Sinatra, Hanami, Roda) | `runlight` + `sqlite3` · /docs/ruby/ |
| `go.mod` | Go | `runlight.sh/go` · /docs/go/ |
| `pom.xml` / `build.gradle` | Java | `sh.runlight:runlight` · /docs/java/ |
| `*.csproj` | ASP.NET Core | `Runlight.AspNetCore` · /docs/dotnet/ |
| `mix.exs` | Elixir (Phoenix, Plug) | `{:runlight, "~> 0.6"}` · /docs/elixir/ |
| `Cargo.toml` | Rust (axum, hyper, tower) | `runlight` + `runlight-sqlx` · /docs/rust/ |
| `wp-config.php` / `wp-content/` | WordPress | plugin · /docs/wordpress/ |
| `composer.json` with `drupal/core` | Drupal | module · /docs/drupal/ |
| `craftcms/cms` in composer.json | Craft CMS | plugin · /docs/craft/ |
| Webflow / pure static / no server | Standalone server + script | /docs/server/ , /docs/webflow/ |

Also note: the database already in use (reuse it: Postgres, MySQL, SQLite, D1, Turso), the deploy target (Vercel, Fly, a VPS, Workers), and whether the app is a single-page app.

Ask the user only if two of these are genuinely ambiguous (e.g. a monorepo with three apps). Otherwise state what you detected and proceed.

## 3. Install

Follow the platform doc exactly. The universal checklist:

- [ ] Package installed with the right store for the existing database. Use ClickHouse only if asked or the site does millions of visits a month.
- [ ] Runlight config with site `name`, production `hostnames`, and an IANA `timezone` (ask if you can't infer it; a wrong timezone silently shifts every daily number).
- [ ] Routes mounted under `/runlight` for **every HTTP method**.
- [ ] `<script defer src="/runlight/s.js"></script>` before `</head>` on every page (the root layout, base template, or theme header).
- [ ] `RUNLIGHT_TOKEN` and `CRON_SECRET` added to env and `.env.example` with placeholder values. Never commit real values. Generate strong ones with `openssl rand -hex 32` and tell the user to set them in production.
- [ ] A scheduled call to `/runlight/api/check` (GET or POST), at least hourly, with `Authorization: Bearer $CRON_SECRET` (vercel.json cron, system cron, GitHub Action, Cloudflare Cron Trigger, or whatever the project already uses). From code on a timer: `await rl.check()`; Rails: `bin/rails runlight:check`. Without it, visits still count, but email reports don't send, retention cleanup doesn't run, and long ranges load slower.
- [ ] Local SQLite file path (e.g. `./data/`) gitignored.
- [ ] Optional, recommended: AI agent observation middleware (`rl.observe(request)` unawaited, or the platform's equivalent) so AI fetchers show up. Check the Next.js version rules in prompt.txt before adding it.

### Things that commonly go wrong
- **SPA with hash routing** → add `data-hash` to the script tag.
- **Not-found page** → add `data-404` to the script tag on that template so broken URLs are reported.
- **Admin/preview pages** → `data-exclude="/admin/*,/preview"`.
- **CSP headers** → allow `script-src 'self'` for `/runlight/s.js` and `connect-src 'self'`.
- **Middleware/auth** that blocks unknown routes → exempt `/runlight/*`.
- **Static export / CDN-only hosting** → library install won't run there; use the standalone server.
- **Do not add a cookie banner for Runlight.** It sets no cookies and doesn't store IP addresses or user agents. If the site already has a consent manager, leave it alone. Runlight is normally run without waiting for consent, but whether a site needs a banner depends on its other tools and where it operates; that's the owner's call, so offer the `privacy-review` skill (analytics plugin) instead of a legal conclusion.

## 4. Verify (required)

1. Start the app (or use the deployed URL if the user prefers).
2. Load a page in a real browser. A plain `curl` of the HTML doesn't run JavaScript, and automated browsers (Playwright, Puppeteer, Selenium) are dropped as bots, so neither records a visit. Locally, a brand-new site accepts hits from `localhost` and `.local`/`.test` names only until its first visit; after that, verify on a URL whose host is in `hostnames` (or leave `hostnames` empty while testing).
3. Confirm the script loads: `GET /runlight/s.js` returns 200 with JavaScript.
4. Confirm the visit landed, in order of preference:
   - Runlight MCP connected → call `get_realtime` for the site and look for the page you just loaded.
   - Otherwise → `curl -H "Authorization: Bearer $RUNLIGHT_TOKEN" "<origin>/runlight/api/realtime"`.
   - Otherwise → open `/runlight/?token=<RUNLIGHT_TOKEN>` and look at the live count.
5. If nothing shows: check the hostname matches `hostnames` (an empty list matches any host; a set list ignores `localhost` unless it's included, apart from a new site's first local hits), the browser isn't automated or flagged with `?runlight=ignore`, an ad blocker isn't involved, and the routes answer POST.

Do not mark the install done until step 4 shows a hit, or you've told the user exactly why you couldn't verify it.

## 5. Hand-off message

Tell the user, briefly:
- What was installed and where (files touched).
- The two env vars to set in production.
- The dashboard URL: `/runlight/?token=<their RUNLIGHT_TOKEN>`.
- To exclude their own visits: Settings → General → "Ignore this browser", or visit any page with `?runlight=ignore`.
- To connect an AI assistant: Settings → MCP & API → create a read token → `claude mcp add --transport http runlight <origin>/runlight/mcp --header "Authorization: Bearer rl_..."`.
- Suggested next step: define 2-3 goals (offer the `runlight-goals-setup` skill).
