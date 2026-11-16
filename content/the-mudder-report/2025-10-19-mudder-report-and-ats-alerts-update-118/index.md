---
title: Mudder Report & ATS Alerts Update
subtitle: 'What a week! Week 4 Results: Up $74K. Hidden Markov Model (HMM) approach significantly outperforms day/time-based selection, with Option C delivering $454K in simulated profits and 72% daily win rate.'
date: '2025-10-19'
updated: '2025-10-20'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-and-ats-alerts-update-118
slug: mudder-report-and-ats-alerts-update-118
post_id: 176496218
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- mudder report
wordcount: 1434
comments: 0
reactions: 1
description: 'What a week! Week 4 Results: Up $74K. Hidden Markov Model (HMM) approach significantly outperforms day/time-based selection, with Option C delivering $454K in simulated profits and 72% daily win rate.'
cover_image: images/bcfa4f54-ced8-452b-9da1-18294ef718fd_4096x2088.jpg
---

# Mudder Report & ATS Alerts Update

*What a week! Week 4 Results: Up $74K. Hidden Markov Model (HMM) approach significantly outperforms day/time-based selection, with Option C delivering $454K in simulated profits and 72% daily win rate.*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-and-ats-alerts-update-118) · 2025-10-19 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

***Housekeeping:*** I received the most charming email the other day. I was struck by the eloquence of word and insight. I thought, “*This person should have their own Substack*”. As I’ve said in the past, I’m not only a writer on Substack, but an investor. If you haven’t done so already, consider bringing your experience to Substack. My trading has improved dramatically since starting this newsletter and I’ve met some truly amazing people along the way. If you have any questions about the process, please feel free to reach out to me.

Okay, let’s get into it…

---

#### Executive Summary

Four weeks into Q4, the portfolio is up $74K on its own. But when I applied Hidden Markov Model (HMM) state-based selection to the trade data, it dramatically outperforms traditional day-of-week and time-of-day filtering. The most aggressive HMM approach (Option C) delivered $454K in net profits with position sizing, and a 72% daily win rate. I’m transitioning both the Forward Test and Alert System to this HMM-based approach.

#### Q4 Forward Test: Week 4 Performance Overview

Here’s a look at the daily P&L for the last four weeks:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/a2e376c8-31b6-4ba6-aed4-7288ba431eed_934x988.png)

And here’s a breakdown by strategy:

![](images/888c516d-bbf4-4288-8f87-60822693ddb7_1558x834.png)

What about day-of-week or time-of-day filters? Would they have improved net profit?

- If I didn’t trade Wednesday and Friday, the two worst performing days in Q3, I’d be down $696—basically flat to negative.
- The best performing hours of day in Q3 were 4am, 10am and 12pm. While 4am and 10am continue to be high performing hours in Q4, 12pm is down $17K in Q4 after being up $34K in Q3.

**Conclusion:** Day-of-week filters don’t hold, but if I had to pick specific hours for Q4, I’d choose 4am or 10am based on consistency.

### The Problem with Time-Based Selection

The past four weeks revealed a critical insight: selecting strategies based on historical day-of-week or time-of-day performance is NOT as consistent or efficient as selecting strategies based on Hidden Markov Model (HMM) states. This inconsistency makes scaling impossible, which led me to test a completely different approach.

Enter HMM.

#### HMM Approach: State-Based Strategy Selection

**What are HMMs?** Hidden Markov Models identify underlying market “states” (High Edge, Neutral, Drawdown) based on observable data. To read more about each state, read [this](../../ats-research/2025-10-10-hidden-states-found-part-3/index.md) post. Instead of asking “What day is it?” we ask “What state is the market in?”

I tested four HMM approaches, all using the same hidden states, but with slightly different calculations:

#### Option S3 (Original) — Fixed Thresholds

**Approach:** Trade only High Edge states using FIXED thresholds from Strategy 3.

- **Trades:** 179
- **Profit (no sizing):** $61,121
- **Profit (with sizing):** $178,664

**Issue:** Thresholds became stale and detected incorrect states. Strong results, but the approach had a critical flaw that limited scalability.

Let’s move on to Option A.

#### Option A — High Edge Only with Forward Test Data

**Approach:** Same as S3, but using thresholds trained on one year of forward test data.

- **Trades:** 170 (31% of all available trades)
- **Profit (no sizing):** $97,829
- **Profit (with sizing):** $268,179
- **Win rate:** 56% daily

**Philosophy:** Perfect selection—only trade when conditions are optimal.

This is strong and conservative, but we can do better by incorporating high-performing Neutral states as well.

#### Option B — High Edge + Best-of-Class Neutral

**Approach:** High Edge states + Neutral states in best-performing sessions (US PreMarket and European sessions). Neutral States in US and European markets perform just as well as some High Edge states, justifying their inclusion.

- **Trades:** 194-199 (36% of available trades)
- **Profit (no sizing):** $115,615
- **Profit (with sizing):** $299,191
- **Win rate:** 60% daily

**Philosophy:** Capture strong Neutral sessions while maintaining selectivity.

Moving on to Option C.

#### Option C — Avoid Drawdown

**Approach:** Trade everything EXCEPT Drawdown state.

- **Trades:** 271-329 (50% of available trades)
- **Profit (no sizing):** $154,490
- **Profit (with sizing):** $454,381
- **Win rate:** 72% daily
- **Best feature:** Most consistent performance; successfully avoided 3 disaster days

**Philosophy:** Rather than trying to predict winners, focus on avoiding disasters and capture everything else.

#### HMM Approach Comparison Table

The table below provides an overview of daily performance starting on September 21 and ending on October 17. It then shows all trades for that day and net P&L. Moving from left to right, you will also find what net profit would have been had I used ***hidden states*** to determine ***when*** to trade using the four options discussed above: Option A, Option B, Option C and the original S3. This is the table without scaling:

![](images/13728d3c-3dad-48ed-b136-24c94a48e0d5_1964x824.png)

This is the table with scaling:

![](images/ba4cd071-d4af-465c-bdc5-d8e13d2817b0_1972x826.png)

*Position sizing scales up to 3x based on state profit factor*

- **S3 (stale thresholds):** $178K
- **Option A (High Edge only):** $268K
- **Option B (High Edge + Neutral):** $299K
- **Option C (Avoid Drawdown):** $454K

**Verdict:** Option C delivered the highest profit, best win rate (72% daily), and strongest downside protection over the four-week period. Option A focuses on perfect selection, Option C focuses on avoiding disasters. The one you select depends on the riskiness of the underlying portfolio.

#### Can We Use HMM for Weekly Strategy Forecasts?

**Answer: No, not practically.** I developed a state-based indicator using the hidden states discussed above. However, states can change 8+ times per day depending on volatility. I could tell you Friday’s state, but it would only be relevant for Monday morning.

What about strategy specific states?

**Answer: Mixed results.** This approach works for high-frequency strategies like Strategy 3 (which generates many trades), but most strategies in the Forward Test don’t have enough trade frequency for reliable state detection.

#### What Did Work: The Contrarian Approach

Since the Forward Test is composed of the top-performing 10% of strategies (the “talented tenth”), these strategies have proven long-term edge. When they experience temporary drawdowns, they tend to revert to profitability.

**The Logic:** As long as a strategy maintains a profit factor trending toward 1.0 or above, a drawdown represents an opportunity rather than a sign of failure.

**The Data:**

- **Historical bounce rate:** 82%
- **Timeframe:** Within 1 week
- **Average improvement:** +$40K

**The Play:** Oversold strategies with proven edge tend to bounce. This contrarian approach complements the HMM state-based system. For the upcoming week, those two strategies are:

- **Strategy 146 (NQ)**

  - Recent: -$6,625
  - **Action:** INCREASE allocation
  - **Why:** Oversold, high probability bounce
- **Strategy 42 (NQ)**

  - Recent: -$7,090
  - **Action:** INCREASE allocation
  - **Why:** Temporary weakness in quality strategy

### Next Steps: Changes to Forward Test & Alert System

I’m transitioning to an HMM-based approach for both the Forward Test and Alert System. I’m still finalizing the implementation, but you’ll be the first to know once it’s live.

I’m removing Strategy 9 from the Forward Test. It’s not only underperforming, but also making different trades than it did in the Incubator, indicating a deeper structural issue. (This happens with approximately 25% of strategies that move from Incubator to Forward Test)

The key advantage of these methods over simple calendar filters is they **learn regime structure from data** rather than assuming markets behave differently on Mondays vs. Fridays. They can capture complex, non-linear state dynamics. In the coming months, I’ll also be looking at other hidden state detection models like:

- **Change Point Detection**
- **State-Space Models**

As well as a few hybrid models that combine multiple regime signals including forecasting features like:

- WRA (Win-Rate Acceleration)
- DD Compression (drawdown recovery speed)
- K-Kick (smoothness improvement)
- MPC (Momentum + PF + Compression composite)
- Trade quality metrics (MAE, MFE ratios)

You can read more about these features in [this](../../newsletter/2025-07-15-the-ats-portfolio-management-process/index.md) post.

If **you** have any ideas on strategy selection methods, portfolio management and/or hidden state discovery, I‘d like to hear them.

---

This is an evolving process so let me know if you have any questions/concerns/comments.

Contact Celan: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

####
