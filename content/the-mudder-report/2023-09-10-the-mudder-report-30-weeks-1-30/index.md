---
title: 'The Mudder Report 3.0: Forward Test (Weeks 1-30)'
subtitle: We're growing the forward test; it is currently running ~35 strategies. I hope to add at least 5 additional strategies for Week 31 (9/17-9/22).
date: '2023-09-10'
updated: '2023-09-12'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-weeks-1-30
slug: the-mudder-report-30-weeks-1-30
post_id: 136825768
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 899
comments: 0
reactions: 4
description: We're growing the forward test; it is currently running ~35 strategies. I hope to add at least 5 additional strategies for Week 31 (9/17-9/22).
cover_image: images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg
---

# The Mudder Report 3.0: Forward Test (Weeks 1-30)

*We're growing the forward test; it is currently running ~35 strategies. I hope to add at least 5 additional strategies for Week 31 (9/17-9/22).*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-weeks-1-30) · 2023-09-10 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

![](images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg)

*Edouard Manet 053, The Races at Longchamp, 1864, Art Institute of Chicago*

### The Mudder Report is Evolving

If I were to rank the reliability of strategy tests it would be:

1) Simulated live, (BEST)

2) Market replay,

3) Backtest (1 tick level); and,

4) Standard backtest (WORST)

In general, the more reliable the test, the more time it takes to run. Forward tests ***take time***, which is why you rarely see them posted. In the same way that the search for faster, low-latency data fueled the hunt for algorithms that can predict the future, the pinnacle of the backtest is a forward test on real-time data.

To be clear, a backtest is based on historical data that is often flawed. The further back you go, the more flawed it becomes. Instead of historical data, a forward test uses live data on a simulated account. The results are still hypothetical, but you’re one step closer to something that resembles reality.

The simulation will never be as good as the real thing. As a result, there are subtleties in price movement that cannot be captured. While bar calculations like range and Renko might help with manual trading, the complexity in bar calculation is difficult for the simulation to master.

It ***is*** possible to run a more granular backtest, but the backtest might take a few days and you’re still going to run into a few issues. It’s all a bit of a hamster wheel. In other words—as always—the tradeoff for greater accuracy is time. To that end, the forward test is about as good as it gets, but it also takes the most time. So the process I recommend is to use the standard backtest to find potential talent, and the forward test to test that talent out. You can read more about how to start your own forward test on a virtual server [here](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md).

### The Forward Test

These are the results of the **forward test**. Note, this does not cover all weeks of the year. Today is the last day of the 36th week of 2023, and as of today we’ve captured 30 of those 36 weeks in the forward test. We’ll take this week off for re-optimization and then start Week 31 on 9/17.

The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. The hope is to continue to grow the forward test. We currently have ~71 strategies; ~35 are currently in the forward test. Strategies are started at different points throughout the year. The first column is the strategy, second is the trade count, third is net profit, fourth is the strategy start date; and, the last column is the strategy end date. You’ll also find a break down by profit factor and a link to **forward-test results by instrument**. This is by far my favorite chart.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/56733f72-1bd3-4ca8-9787-f96d28022e97_1324x1622.png)

*Click [here](https://docs.google.com/spreadsheets/d/1M4GjvkYZqWpAQLqByYuQYtl-Hb4jUVHI6q3Y3y8AjDk/edit?usp=sharing) for an overview by instrument.*

Note: Strategy 57 will be started again for week 31. It was supposed to be started in August, but it was an oversight on my part.

The following chart provides the profit factor for each strategy:

![](images/0ff97ede-748f-4c21-8f14-8cadecb4052b_588x1580.png)

Please let me know if you have any questions about these performance results.

### Housekeeping

Triple witching is on Friday, which means desperation is in the air. While you can find some nice trading opportunities during triple witching for manual trading, running a portfolio of automated trading strategies is a different thing altogether, so we’re going to use this week to:

- re-optimize all strategies to make sure we’re running on the ‘best’ data series/frequency, assuming there is one.
- actually update all strategies with the new data series found in the re-optimization.
- decide on which strategies/instruments to keep and which strategies/instruments to bench.

To be clear, the purpose of this portfolio is only to track real-time performance, not to maximize performance. If that were the case, a fourth and fifth step would be included for a selection process and risk management. The former might involve a selection process based on performance, while the latter might involve varying contract size and/or stop loss and take profit ratios. The question is: should the condition be based on cumulative net income or assigned probabilities. If assigned probabilities, should the probabilities be based on time of day, volatility, day of week, etc? Something to think about. I’d love to know your thoughts below.

## What’s on Deck

In addition to a data series/frequency update, we’ve got:

1. Our first ‘five data series’ strategy
2. An HWR strategy update
3. An update to the “election year” strategy

Look for the next strategy around the end of the week.

Until then, trade well.

Contact: AutomatedTradingStrategies@protonmail.com
