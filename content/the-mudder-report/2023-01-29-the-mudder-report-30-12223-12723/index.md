---
title: 'The Mudder Report 3.0: 1/22/23 - 1/27/23 (Week 4)'
subtitle: 8 strategies show gains YTD based on forward tests; Strategy 49 is up $15K, new way of thinking about best use of strategies, Apex interim test lessons learned, our biggest issue is not slippage...
date: '2023-01-29'
updated: '2023-01-29'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-12223-12723
slug: the-mudder-report-30-12223-12723
post_id: 99488714
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1066
comments: 0
reactions: 0
description: 8 strategies show gains YTD based on forward tests; Strategy 49 is up $15K, new way of thinking about best use of strategies, Apex interim test lessons learned, our biggest issue is not slippage...
cover_image: images/f5f25054-c681-4d4f-9653-62ba92daa08d_2271x652.png
downloads:
- file: downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf
  source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link
---

# The Mudder Report 3.0: 1/22/23 - 1/27/23 (Week 4)

*8 strategies show gains YTD based on forward tests; Strategy 49 is up $15K, new way of thinking about best use of strategies, Apex interim test lessons learned, our biggest issue is not slippage...*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-12223-12723) · 2023-01-29 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 60 strategies*) based on historical or backtest data. The goal of the revised Mudder Report 3.0 is to provide weekly tracking of our best strategies **based on real-time trade data**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**.

These are the real-time results for the time period January 1, 2023 to January 20, 2023:

![](images/f5f25054-c681-4d4f-9653-62ba92daa08d_2271x652.png)

*January 1, 2023 to January 27, 2023*

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on.

Unfortunately, we can’t forward test [all strategies](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) at the same time, but we’ll be adding new strategies every month. Since we’ll be adding strategies at various times throughout the year, the following chart shows when the first trade was made for each strategy. We’ll use these dates as a proxy for start date on the strategies represented above.

![](images/8164db71-8aaa-4b51-9c93-418cf3b0a3ea_1618x443.png)

Strategies [13](../../strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md), [2](../../strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md), [26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md), [44](../../strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md), [49](../../strategy-descriptions/2022-06-16-automated-trading-strategy-49/index.md), [53](../../strategy-descriptions/2022-09-01-automated-trading-strategy-53/index.md), [56c](../../strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md) and [SimPortfolioBQ12](https://substackcdn.com/image/fetch/f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fbucketeer-e05bbc84-baa3-437e-9518-adb32be77984.s3.amazonaws.com%2Fpublic%2Fimages%2Fe5a91e66-b221-46d0-926f-c0880d96a6b4_1546x335.png) have all posted gains. As a quick reminder, SimPortfolioBQ12 is a test for a portfolio strategy based on the strategy variations from the [master equity futures portfolio](../../../downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf "source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link") with **the highest percentage of profitable trades**. The strategy behind Portfolio BQ123 was also successful in our Q4 real-time test. SimPortfolioBQ123 has made over $12K in forward-testing. It seems that the portfolio theory based on ‘percentage of profitable trades’ or win rate is superior to the one based on those strategies with the highest net profit.

### Apex Interim Forward-test

In addition to tracking the forward-test above, we’re also tracking a few strategies on Apex. In this way, we’re using Apex in a dual capacity; it is both sandbox and potential funding partner. It also provides another way to gain and share trade performance from a different data source.

If one of the strategies passes the evaluation, we’ll continue to run it through to the live test, however, it will continue to serve as a ***learning experience*** for the test in April. In other words, the live test in April will be conducted under a specific framework that will be developed using information gathered with these interim tests.

#### Where are we this week?

Here’s an overview of where we stand with all strategies in the current interim test. Last week we ran the strategies on the left. This week we’ll be running the strategies on the right:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/0667b0f4-80a7-41f4-8b23-5a22f837160a_1066x270.png)

We’re down to six evaluation accounts. Again, this interim test serves many purposes, the least of which is to pass the evaluation. What we learned this week is that:

1. One of our biggest concerns is backtest accuracy caused by slippage. Even when trading the *same* strategy on multiple sim accounts on the same computer, there are differences in net profit. These same differences exist between simulated accounts on my personal computer, simulated accounts on two virtual servers and simulated accounts on Apex, which uses an entirely unique data source. But the biggest issue between the virtual server and Apex isn’t a little slippage. In fact, since we’ve moved to minute based charts, slippage is rarely more than 10%. **The biggest issue is a complete miss on trade entry.** I’ve never found the same to be true on exit, which suggests this is more about the data source than the simulation. Either way, testing strategies on multiple/same accounts, in different locations, different systems and different data sources has solidified the need to focus on the % **of profitable trades** rather than total net profit as a secondary measure of success after profit factor. One missed trade on a strategy with a low percentage of profitable trades and the strategy is blown up. On the other hand, one missed trade on a model with a high percentage of profitable trades has less impact on overall performance. In other words, it **reduces backtest risk.**
2. Micro and Mini contracts do not have the same market structure, therefore **strategy performance is not transferable**. We are currently studying correlations here. In particular, we’re seeing if one market leads the other. There might also be an opportunity to play leading markets within the same asset class (equity futures) ag lagging markets (M2K vs NQ).
3. In general, 1 minute charts are unreliable — they feed into the noise. However, we’ve found that 1 minute charts tend to work during certain times of day. The next step is to identify what those time periods (half-hour of day/day of week) are based on time of entry for each strategy.
4. In general, 60 minute time frames provide more reliable signals, but are also riskier (higher drawdown) and less common. We’re currently working on a way to take advantage of this by trading the best day of week/half-hour of day for each strategy based on a 60 minute time frame.
5. On the whole, the practice of starting strategies the day after a big loss is working. We’ll continue to monitor the success of this practice this week on 53, 56, and 56c. We’ll be looking at doing the same with 29 and 44 in the weeks to come.

**Next Steps:**

Strategy 61 will be published on 2/1. It is our first attempt at taking advantage of half-hour time time periods to optimize performance. The hope is that the ‘day of week’ and ‘time of day’ are so influential on market structure and price that it creates a predictable effect on any strategy. In this way, we’re using the strategy as a kind of substrate to find the best times to trade *any* strategy, even those with poor or low profit factor.

Trade well this week and please let me know if you have any questions.

Celan

Contact: AutomatedTradingStrategies@protonmail.com.

---

---
