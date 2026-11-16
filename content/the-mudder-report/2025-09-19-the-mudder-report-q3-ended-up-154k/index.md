---
title: 'The Mudder Report: Q3 Ended Up $154K '
subtitle: Plus, Q4 Portfolio Strategies Revealed
date: '2025-09-19'
updated: '2025-09-28'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-q3-ended-up-154k
slug: the-mudder-report-q3-ended-up-154k
post_id: 173777256
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Forward test
- mudder report
wordcount: 1358
comments: 1
reactions: 5
description: Plus, Q4 Portfolio Strategies Revealed
cover_image: images/d611f1d4-1b9c-4305-a5b0-50f105d0b90c_1280x720.gif
---

# The Mudder Report: Q3 Ended Up $154K 

*Plus, Q4 Portfolio Strategies Revealed*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-q3-ended-up-154k) · 2025-09-19 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

#### The Q3 2025 Forward Test

As a quick reminder, the Q3 Forward Test contains **~20 ATS trading strategies** across **16 unique strategy types** deployed on various instruments and timeframes.

#### Instruments Traded

- **NQ (Nasdaq futures)**
- **MNQ (Micro Nasdaq)**
- **GC (Gold futures)**
- **ES (E-mini S&P 500)**
- **ZN (10-Year Treasury Note)**
- **ZB (30-Year Treasury Bond)**

#### Data Series / Bar Frequency

- Minute-based: 22 strategies (ranging from 5-minute to 90-minute)
- Tick-based: 2 strategies (1,400 tick)

#### Account Structure

- All strategies run on simulated accounts
- Account naming convention: SimAccountStrategyNumberStrategyNumberStrategyNumberInstrumentInstrumentInstrumentTimeframeTimeframeTimeframe
- Some accounts run multiple instruments or timeframes

At the end of each quarter, I will remove poor performers and replace with standouts from the Incubator.

The Incubator is running variations of the first 100 strategies. In Q4, I’ll add embedded strategies.

![](images/d42a14e2-6597-47d8-ae71-51d9f5845e81_1456x694.webp)

The hope is to obtain as much actual data as possible for ML pattern recognition analysis by year’s end.

#### More Data

It’s all about the data this year. More data and higher-quality data improve performance. I’m also using the data to make revelations about trading a portfolio of strategies—from the selection process to capital allocation, every decision has an expectation that is constantly challenged with reality. Better data not only informs a clearer version of that reality, but helps to focus the lens where needed.

For example, we are not hunting volatility—we are hunting **one-directional volatility**. Most automated strategies struggle with change-point detection. Mean reversion is often used as a proxy, but it can be like threading a needle in trending markets. I’ve also learned that the best-performing days fall on days when nothing happens, which means the best pattern for automated trading strategies is a one-directional trend that occurs on days with no big announcements or events. While FOMC/CPI days have great potential, they are not as consistent.

Now let’s get into Q3 Forward Test performance and what the data tells us about taking Q4 to the next level. At the end, I’ll share the tentative ***Q4*** **Forward Test strategies and instruments** with you.

#### Q3 Forward Test Performance

A few weeks ago I shared the [Q3 Forward Test](../2025-09-07-mudder-report-q3-2025-forward-test/index.md) results with you.

At that time, the portfolio was up **$70,165, but we were in a pretty severe drawdown.**  Here’s an overview of daily performance:

![](images/f66faefe-43ba-40ec-9f0f-3dabdb6dc37c_2545x930.png)

Here’s where we stand after September 17th:

![](images/7e533214-7bcc-4d54-af6d-62a89855b5ed_2544x679.png)

While the 17th failed to impress, the portfolio still made a nice rebound from its drawdown low, going from $70,165 to $154,427. The largest drawdown was $90K, but the account never went lower than -$2,615.

### Q3 End of Quarter Stats

- **Final Portfolio Value:** $154,427
- **Lowest Equity Point:** –$2,615 (portfolio was never lower than this)
- **Maximum Drawdown:** $89,606; 50% from a peak of $177,091 down to $87,485
- **MAR (Return ÷ MaxDD):** 1.72; *1.72 means it made $1.72 in net profit for every $1.00 of drawdown endured*.
- **Aggressive MAR (Return ÷ Lowest Equity Point):** 59x. *So the portfolio earned 59 dollars for every 1 dollar it dipped below breakeven at its lowest point.*
- **Sharpe (normalized to $100k):** 1.21
- **Sortino (normalized to $100k):** 1.63
- **Annualized return (on $100k proxy):** 182%
- **The best hours to enable trades were:**

  - 4:00 AM ET: +$69,472 ($542.75 avg per trade)
  - 10:00 AM ET: +$46,706 ($491.64 avg)
  - 12:00 PM ET: +$34,673 ($412.78 avg)
- **Day-of-week performance:**

  - Monday/Tuesday dominance: +$177,553 combined profit
  - Sunday/Wednesday weakness: –$61,352 combined loss
- **Other observations:**

  - FOMC whipsaw pattern: Poor day-of performance, explosive next-day recovery (a new pattern).
  - High-volume days (>50 trades): Only 33% win rate, but positive expectancy.
  - Gold futures (GC): Massive volatility (–$109K in GC 12-25) requires position sizing adjustment.

    <!-- paywall-break: everything below was behind the subscriber paywall -->

#### Key Takeaways For Q4

While FOMC days often create big movement days, it’s not always the case that the move occurs on the day of the rate announcement. I suspect the size of the move is tied more to the level of surprise (change from expectation) than the actual metric. The only thing I’m able to say with some certainty is that the best days tend to be days when ***nothing*** is happening. When there is no identifiable catalyst or interference. Last year, Wednesdays were the highest performing day. So this is something that shifts with money flows and algorithmic discovery.

Here’s a quick breakdown of how the portfolio performed by day of week.

1. **MONDAY**: +$95,126 total, $7,317 avg per day, 61.5% win rate
2. **Tuesday**: +$82,427 total, $6,340 avg per day, 69.2% win rate
3. **Thursday**: +$42,690 total, $3,557 avg per day, 66.7% win rate
4. **Friday**: -$4,464 total, -$405 avg per day, 45.5% win rate
5. **Wednesday**: -$23,696 total, -$1,822 avg per day, 46.2% win rate
6. **Sunday**: -$37,656 total, -$2,896 avg per day, 15.4% win rate

Three of my top 10 days were Mondays.

- Average gain: +$16,603
- Often followed weekend events that resolved uncertainty
- Clean, one-directional moves with returning liquidity

Now it’s time to adjust/reposition for Q4 based on lessons learned from Q3.

#### The Q4 2025 Forward Test

Six of the 20 strategies in the forward test performed poorly. I’ll be removing these strategies from the ***Q4*** Forward Test:

1. SimAccount13_GC_88min (-$34,430)
2. SimAccount1_GC_88min (-$17,880)
3. SimAccount82TP_5min_400_20 (-$9,965)
4. SimAccount14_GC_88min (-$6,180)
5. SimAccount3_ZN_59min (-$2,594)
6. SimAccount5_NQ_44min (-$675)

**Total: -$71,724 in losses**

All strategies in the Q3 forward test were chosen because they had at least one profitable quarter prior to Q3. The 12 strategies that performed well this quarter have proven themselves for two quarters in a row. Now I need seven strategies to replace these strategies. The best place to look is the Incubator.

Two tasks:

1. Add the **best performing strategies** from the Incubator to the forward test.
2. Add a “Friday” team based on strategies in the Incubator that performed well on Friday

Let’s start with 1. I’ll be adding the following strategies to the Q4 Forward Test.

- **Strategy 146**
- **Strategy 9 (NQ)**
- **Strategy 6 (NQ)**
- **Strategy 42 (NQ)**
- **Strategy 41 (ES)**
- **Strategy 43 (ES)**
- **Grok4 (NQ)**
- **StrategyMNQRiskControlled (NQ)**
- **Strategy 47 (NQ)**
- **Strategy 49 (NQ)**

Strategy146 has not been published. Neither has MNQRiskControlled. All other strategies have been published. Grok4 will be the first LLM-made strategy to make the list—all three variations of the strategy created by Grok4 made the top of the list. I’m looking forward to seeing how GPT 5 and Grok5 do. I’m also looking forward to seeing if GPT’s Codex produces better results than the standard chat interface.

Moving on to the Friday team, these are the strategies in the Friday Q4 team:

**Strategy VWAPROC (NQ)**

- Net Profit: $28,360
- Profit Factor: **11.82** (exceptional!)
- 87 trades
- Low win rate (6.9%) but extremely high average wins

**Strategy 12 (NQ)**

- Net Profit: $43,255
- Profit Factor: 2.17
- 64 trades
- 53.1% win rate (balanced approach)

**Strategy 43 (ES)**

- Net Profit: $7,450
- Profit Factor: **5.97**
- 66.7% win rate
- Only 12 trades but very selective

**Strategy 43 (YM)**

- Net Profit: $9,145
- Profit Factor: **4.27**
- 71.4% win rate
- 14 trades (selective but effective)

#### Here’s the full Q4 Portfolio (Sunday, Monday, Tuesday, Thursday):

![](images/b4a511ec-e01d-46da-afe4-11f1a0a0600a_858x1504.png)

I’ll be starting this portfolio on September 21. Most of these strategies are available for download [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).

I think we can make it to $300K this quarter!

Please let me know if you have any questions: Celan at AutomatedTradingStrategies@protonmail.com

---

#### Q3 2025 Forward Test June 19th - September 18th, 2025

Final Q3 Portfolio

![](images/d270a2a2-74f7-409e-927c-20596fb8e18d_953x799.png)

---

💬 [1 comment](comments.md)
