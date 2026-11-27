---
name: runlight-ai-visibility
description: Report how AI assistants interact with a site using Runlight, covering which AI agents fetch which pages, which AI answers send real visitors, and what that traffic does. Use for "AI traffic", "is ChatGPT/Claude/Perplexity sending me visitors", "which pages do AI bots crawl", "AI visibility", "LLM SEO / GEO / AEO", or "should I block AI crawlers", when the Runlight MCP is connected.
---

# AI visibility

AI shows up in two separate ways. Keep them separate in every sentence you write:

1. **AI agents**: software fetching pages: live fetchers acting for a person right now (ChatGPT-User, Claude-User, Perplexity-User, MistralAI-User, Meta's fetcher) and crawlers gathering ahead of time (GPTBot, ClaudeBot, PerplexityBot, OAI-SearchBot, Amazonbot, CCBot…). These are **never** in visitor numbers.
2. **AI referrals**: real people who clicked a link in an AI answer (ChatGPT, Claude, Perplexity, Gemini, Copilot, Meta AI, Grok, DeepSeek, Mistral, You.com, Phind). These **are** visitors, in the `AI` channel.

Read `references/runlight-mcp.md` and `references/analysis-rules.md` first.

## 0. Check the agent side is wired up
The tracking script alone can't see agents, because most agents don't run JavaScript. Agent data needs server-side observation (`rl.observe`), a configured CMS plugin, or the access-log reader.
- `get_breakdown` → `ai_agent` for `30d`. Empty while AI referrals exist → agent reporting probably isn't set up. Say so, point to https://runlight.sh/docs/ai/, and continue with the referral half.

## 1. Agents (who reads you)
- `get_breakdown` → `ai_agent` for the period, then again for the previous period (`from`/`to`); breakdowns have no comparison input. Filters are ignored for `ai_agent` and `ai_page`.
- Group rows into **live fetchers** (a person asked a question just now: the strongest signal of being used in answers) and **crawlers** (indexing/training).
- **Verified vs. claimed:** a row marked `claimed: true` didn't come from the company's published IP ranges. Some companies publish no list (Meta, Amazon, ByteDance, Cohere, You.com, Diffbot, Timpi), so theirs are always claimed. Report verified and claimed separately; large claimed volume for an agent that *does* publish ranges (OpenAI, Anthropic, Perplexity, Mistral, DuckDuckGo, Common Crawl) is likely impersonation.
- `get_breakdown` → `ai_page` → which pages agents fetch most, all agents combined. The MCP can't split pages by agent; if the user needs that, point them to the AI agents box in the dashboard, which shows the pages each agent read.

## 2. Referrals (who sends people)
- `get_stats` filtered `channel:is:AI`, with comparison → visitors, visits, bounce (0-1), duration (ms).
- `get_breakdown` → `source` filtered `channel:is:AI` → which assistants.
- `get_breakdown` → `entry` filtered `channel:is:AI` → which pages AI answers link to.
- `list_goals` filtered `channel:is:AI` → do these visitors convert? Compare their rate with Organic Search (`channel:is:Organic Search`).
- AI share of total visitors = AI visitors ÷ all visitors.

## 3. Connect the two
The interesting insight lives in the overlap:
- **Fetched and cited:** pages with live-fetcher hits *and* AI referrals: your AI-visible content. Protect and update it.
- **Fetched, not clicked:** many live fetches, few referrals: the AI reads it but answers without sending the click (common for facts, definitions, prices). Consider adding something the answer can't fully replace (a tool, a calculator, a template, original data).
- **Crawled, never fetched live:** indexed but not used in answers yet.
- **Referrals with no agent data:** usually means agent observation isn't installed.

Be careful with claims: a recorded fetch does **not** prove an answer cited the page or that it was used for training. Say "fetched", not "cited", unless there's a matching referral.

## Output

```
**AI visibility · <site> · last <period>**

**Headline:** <e.g. "AI assistants sent 3.1% of visitors (+40%), converting at 2× organic search. ChatGPT-User fetched /pricing 212 times.">

**Real visitors from AI**
| Assistant | Visitors (Δ) | Conversion rate | Top landing page |
|---|---|---|---|

**Agents reading the site**
| Agent | Type | Verified fetches | Claimed fetches | Δ |
|---|---|---|---|---|

**Your AI-visible pages**
| Page | Live fetches | AI referrals | Verdict |
|---|---|---|---|

**Do next**
1. …
```

If the user asks "should I block crawlers?", lay out the trade-off neutrally (training/indexing use vs. being cited and receiving referrals), show their own numbers for each agent, and note that live fetchers and crawlers are usually controlled separately in robots.txt by user-agent. Don't make the call for them.
