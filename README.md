# Runlight Skills

[![Agent skill on skills.sh](https://skills.sh/b/runlightsh/skills)](https://skills.sh/runlightsh/skills)

**Agent skills that turn your analytics into decisions. Built for [Runlight](https://runlight.sh), useful anywhere.**

Open source skills that install tracking, explain traffic spikes, audit funnels, and show you what AI agents read. They work with Runlight's MCP server, and there's a separate set of tool-agnostic skills for dev, marketing, and product teams.

Analytics tools give your AI the numbers. These skills give it judgement: which questions to ask, in what order, what counts as signal versus noise, and how to end with something you can actually do.

```bash
npx skills add runlightsh/skills
```

## Two plugins

### `runlight`: for sites running Runlight

| Skill | What it does |
|---|---|
| `runlight-install` | Detects your stack, installs Runlight, and verifies a real pageview lands. |
| `runlight-goals-setup` | Picks 3-5 goals worth counting, instruments them, and configures goals and funnels. |
| `runlight-weekly-digest` | A short report covering what changed, why, and what to do next. |
| `runlight-spike-detective` | Finds where a spike or drop came from, whether those visitors converted, and whether it stuck. |
| `runlight-content-audit` | Sorts pages into expand, update, fix the exit, consolidate, or retire. |
| `runlight-conversion-doctor` | Finds the leak in your funnel, sizes it, and prescribes a fix. |
| `runlight-ai-visibility` | Which AI agents read which pages, which assistants send real visitors, and the overlap between them. |
| `runlight-campaign-report` | Newsletter, launch, and sponsorship results by UTM and short link. |
| `runlight-link-kit` | Paste a draft and get every link UTM-tagged, shortened in bulk, and swapped back in. |
| `runlight-404-fixer` | Turns the broken URLs real visitors hit into redirects written in your stack's format. |
| `runlight-anomaly-watch` | A daily watchdog that stays quiet until tracking dies, conversions stop, or something spikes. |
| `runlight-portfolio-rollup` | Every site in one table: growing, steady, declining, or dormant, plus where to spend your next hour. |
| `runlight-client-report` | A plain-English monthly report an agency can send a client. |

These use the [Runlight MCP server](https://runlight.sh/docs/mcp/). Connect it first:

```bash
claude mcp add --transport http runlight https://your-site.com/runlight/mcp \
  --header "Authorization: Bearer rl_..."
```

Create a read token under **Settings → MCP & API** in your Runlight dashboard. In the Claude and ChatGPT web apps, add the same URL as a custom connector and sign in with OAuth.

### `analytics`: works with any analytics tool

| Skill | For | What it does |
|---|---|---|
| `analytics-audit` | Dev | Inventories every tracking script and event, then finds double counting, gaps, and PII leaks. |
| `tracking-plan` | Dev / Product | Builds an event taxonomy, a naming convention, a `tracking-plan.yaml`, and typed helpers. |
| `release-impact` | Dev / Product | Answers "did the deploy move the numbers?", ruling out tracking breakage first. |
| `privacy-review` | Dev / Legal-adjacent | Maps what you collect against GDPR, Law 25, and CCPA, and tells you whether you need a banner. |
| `analytics-migration` | Dev | Moves from GA4, Plausible, Umami, or others, with mapping, parallel run, and cutover. |
| `utm-builder` | Marketing | Builds and lints UTM links, with collision detection. Includes a script. |
| `channel-report` | Marketing | Compares channel mix with conversion mix, shows trends, and recommends where to spend effort. |
| `landing-page-teardown` | Marketing | Combines a page's analytics with a hands-on review of the page and returns ranked fixes. |
| `metrics-framework` | Founders / Product | Defines a north star, inputs, and guardrails, with precise definitions. |
| `ab-test` | Everyone | Sizes a test, instruments it, and reads it out honestly. Includes a script. |
| `launch-playbook` | Founders / Marketing | Pre-launch tracking checklist, launch-day checks, and a day-7 postmortem. |
| `newsletter-loop` | Creators / Marketing | Joins email stats with site analytics: which issues and forms actually grow the business. |
| `sponsor-media-kit` | Creators / Communities | An honest, sponsor-ready media kit with sourced numbers and pricing ranges. |
| `revenue-attribution` | Founders / Product | Joins payments with traffic sources to show which channels bring paying customers. |
| `bot-forensics` | Dev / Marketing | Finds referral spam, scrapers, and spoofed AI agents, then corrects the numbers they distorted. |

These pull data from Runlight's MCP when it's connected, from another analytics MCP, or from CSV exports.

## Install

**Any agent, with the skills CLI**

```bash
npx skills add runlightsh/skills
```

The [skills CLI](https://skills.sh) asks which agents you use and which skills you want, and puts them where each agent looks. To install one skill, name it with `--skill` (repeat it for a few):

```bash
npx skills add runlightsh/skills --skill runlight-spike-detective
npx skills add runlightsh/skills --skill utm-builder --skill ab-test
```

**Claude Code, as plugins**

```bash
/plugin marketplace add runlightsh/skills
/plugin install runlight@runlight
/plugin install analytics@runlight
```

**Claude apps (claude.ai, desktop, mobile):** each skill is attached as its own zip to the [latest release](https://github.com/runlightsh/skills/releases/latest). Download the ones you want, then in Claude open **Settings**, find **Skills**, and upload them.

**Other agents:** each skill is a plain folder with a `SKILL.md`, so copy it wherever your agent loads skills from.

## Try it

- "Install Runlight in this app."
- "Why did traffic spike on Tuesday?"
- "Which blog posts should I update?"
- "Is ChatGPT sending me visitors?"
- "Audit our analytics setup."
- "How long should I run this pricing page test?"
- "Fix the 404s people are hitting."
- "Make me a media kit for sponsors."

## Repo layout

```
.claude-plugin/marketplace.json
plugins/
  runlight/   .claude-plugin/plugin.json + skills/*/SKILL.md
  analytics/  .claude-plugin/plugin.json + skills/*/SKILL.md (+ scripts/)
shared/       source of truth for references copied into Runlight skills
scripts/sync-shared.sh, scripts/check.sh, scripts/package.sh
.github/workflows/check.yml, .github/workflows/release.yml
```

To change a shared reference, edit the file in `shared/`, then run `bash scripts/sync-shared.sh`. Running `bash scripts/sync-shared.sh --check` fails if any copy has drifted. `bash scripts/check.sh` runs that plus frontmatter, dash, and script checks, and CI runs it with `claude plugin validate .` on every push and pull request. Pushing a `v*` tag runs the checks, zips each skill with `bash scripts/package.sh`, and attaches the zips to a GitHub release.

## License

MIT
