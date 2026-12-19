---
name: prop-firm-end-use
description: "The owner's stated end use for the optimized strategies is futures prop-firm evaluation and funded accounts, so judge strategies by prop-rule fit, not Sharpe alone"
metadata:
  node_type: memory
  type: project
  originSessionId: e0be2b41-63df-425c-b767-5fcd02691d77
  modified: 2026-11-30T01:45:42.636Z
---

On 2026-11-29 the owner said the goal for the optimized open-source strategies (this repo's `independent-strategies/optimized*` and `/mnt/data/ninja-bot/Optimized Strategies`) is to run them on futures prop-firm evaluation accounts and then funded accounts, following a plan from a Gemini conversation saved at `/home/<user>/Downloads/Trading DOM vs Order Flow_ ES and NQ.pdf` (start with $50K evaluations, then $150K, many accounts across several firms).

**Why:** The optimization studies in both repos select settings by a range-normalized Sharpe on NQ/ES and report capacity toward a $50 million book; that objective does not measure what a prop account needs (profit target before an end-of-day trailing drawdown at micro-contract size, hard stops, flat-by-time, each firm's rules on automated and third-party software).

**How to apply:** When asked which strategies are "best" or "most optimal" here, evaluate them against prop account rules (replay of target versus trailing drawdown by start date, worst day per micro, stop presence, session hours) and against the firms' current published rules, which change often and must be re-fetched rather than recalled. My interpretation, not the owner's words: raw Sharpe rankings answer a different question from the one the owner is asking.
