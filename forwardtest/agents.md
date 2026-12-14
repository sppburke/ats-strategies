---
title: For AI Assistants and Developers - ATS Forward Test
url: https://atsforwardtest.com/agents
kind: forwardtest-page
section: Forward test
source: atsforwardtest.com (simulated forward test on live market data)
fetched_at: '2026-12-10T16:03:11Z'
---

> Saved from [atsforwardtest.com/agents](https://atsforwardtest.com/agents) on 2026-12-10. Simulated results on live market data, before commissions and slippage, as the site states.

[← Back to the Front Page](index.md)

# For AI Assistants and Developers

Automated Trading Strategies · atsforwardtest.com

Everything on this page is public and free to read. It is here so assistants, agents and the people who build them can find the record, read it correctly and cite it.

## What ATS Is

ATS Forward Test is a live forward test of automated futures trading strategies built for NinjaTrader 8. Every strategy trades simulated money against live market data, and its record is kept forward from the day it started. The site is updated hourly. These are not backtests and not customer results.

The Front Page shows the strategies currently in profit, each with its live record. The [market type page](calls.md) calls every completed session (Asia, Europe, US) Trending, Chop or Mixed from the forward test’s own fills.

## What You Can Read

- [`/llms.txt`](../data/raw/forwardtest/llms.txt): a short guide to the site, written for language models.
- [`/forward-test.json`](../data/raw/forwardtest/forward-test.json): every Front Page strategy with its live record (profit factor, net, closed trades, days running, days traded, win rate, in a trade or flat), rewritten hourly. Open to any origin.
- [`/calls`](calls.md): every completed session called Trending, Chop or Mixed, newest first.
- [`/faq`](faq.md): what the simulated record is and how to read a strategy card.
- [`/start`](start.md): four steps to using the site.
- `/strategy/<slug>`: one page for each Front Page strategy, for example [`/strategy/strategy-9`](strategy/strategy-9.md). The current list is in [`/sitemap.xml`](https://atsforwardtest.com/sitemap.xml); a page exists only while its strategy is on the Front Page.
- `/model/<slug>`: public pages for the selection models, also listed in [`/sitemap.xml`](https://atsforwardtest.com/sitemap.xml) while they are published.

The ATS Research Lab at `/members` is for paid ATS Substack subscribers. It is not open to crawlers or assistants, and nothing from it is served here or through the MCP server.

## How to Cite It

- For current figures, cite [`https://atsforwardtest.com/forward-test.json`](../data/raw/forwardtest/forward-test.json) or the [Front Page](index.md), with the time in its `generated_utc` field. Figures change every hour.
- Results are simulated on live market data, before commissions and slippage. They are not backtests and not live customer results.
- Nothing on this site is investment advice. Trading futures carries substantial risk of loss.
- Profit factor is dollars won per dollar lost. “infinite” means no losing trade yet.
- A Trending session is one where ATS strategies that entered at once with market orders earned more a trade than those that waited with limit orders. A Chop session is the reverse. A Mixed session is one where the two were within $50 a trade of each other. Each call describes how the ATS strategies' own entries fared; it is not a forecast and does not carry over to the next session.

## Connect the MCP Server

A read-only Model Context Protocol server gives an assistant the same public record as tools. It has no tools that change anything, and it needs no sign-in.

|  |  |
| --- | --- |
| Endpoint | `https://atsforwardtest.com/mcp` |
| Transport | Streamable HTTP: JSON-RPC 2.0 over POST, every reply in `application/json` (no SSE stream) |
| Sign-in | None |
| Protocol | `2025-06-18`, `2025-03-26`, `2024-11-05` |
| Limit | About 120 tool calls an hour per connection |

### Tools

- `get_front_page_strategies`: Every strategy on the ATS Forward Test Front Page right now, with its public record: profit factor, net profit (USD, simulated), closed trades, days running, days traded, win rate, and whether it is in a trade or flat. Same data as https://atsforwardtest.com/forward-test.json, rewritten hourly.
- `get_strategy`: One Front Page strategy's public record, by name (for example "Strategy 9" or "Strategy 14 B") or slug ("strategy-14-b"). Returns an error if that strategy is not on the Front Page right now.
- `get_last_session`: The market type of the most recent completed futures session (Trending, Chop or Mixed) and what that means, as https://atsforwardtest.com/calls shows it. It describes what happened; it is not a forecast.
- `get_session_history`: Recent completed sessions (Asia, Europe, US), newest first, each called Trending, Chop or Mixed, as https://atsforwardtest.com/calls shows them.
- `about_ats`: What ATS Forward Test is, plain definitions (Trending, Chop, Mixed, profit factor), the simulated-results disclaimer as the site states it, and links to the public pages.

Every tool result carries a `source` link and a `generated_utc` time.

### Example Client Config

Most MCP clients that support remote servers take an entry like this:

```
{
  "mcpServers": {
    "ats-forward-test": {
      "type": "http",
      "url": "https://atsforwardtest.com/mcp"
    }
  }
}
```

### Quick Check

```
curl -s https://atsforwardtest.com/mcp -H "content-type: application/json" -H "accept: application/json, text/event-stream" -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

**These are the research notes of a trader. For educational purposes only and not meant to be investment advice.** Every result on atsforwardtest.com is simulated, on live market data.

HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS HAVE CERTAIN LIMITATIONS. UNLIKE AN ACTUAL PERFORMANCE RECORD, SIMULATED RESULTS DO NOT REPRESENT ACTUAL TRADING. ALSO, SINCE THE TRADES HAVE NOT ACTUALLY BEEN EXECUTED, THE RESULTS MAY HAVE UNDER-OR-OVER COMPENSATED FOR THE IMPACT, IF ANY, OF CERTAIN MARKET FACTORS, SUCH AS LACK OF LIQUIDITY. SIMULATED TRADING PROGRAMS IN GENERAL ARE ALSO SUBJECT TO THE FACT THAT THEY ARE DESIGNED WITH THE BENEFIT OF HINDSIGHT. NO REPRESENTATION IS BEING MADE THAT ANY ACCOUNT WILL OR IS LIKELY TO ACHIEVE PROFIT OR LOSSES SIMILAR TO THOSE SHOWN.

Questions: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com) · [FAQ](faq.md)
