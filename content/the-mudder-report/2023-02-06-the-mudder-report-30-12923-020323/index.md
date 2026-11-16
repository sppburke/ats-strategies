---
title: 'The Mudder Report 3.0: 1/29/23 - 02/03/23 (Week 5)'
subtitle: 9 out of 17 strategies in the forward test are in the black; Strategies 44 and 49 are both up over $20K, more lessons learned from the Apex Interim Test...
date: '2023-02-06'
updated: '2023-02-06'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-12923-020323
slug: the-mudder-report-30-12923-020323
post_id: 100748628
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 882
comments: 0
reactions: 0
description: 9 out of 17 strategies in the forward test are in the black; Strategies 44 and 49 are both up over $20K, more lessons learned from the Apex Interim Test...
cover_image: images/cb5a07f3-f849-4896-bac9-362777b617c7_1920x979.jpg
downloads:
- file: downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf
  source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link
---

# The Mudder Report 3.0: 1/29/23 - 02/03/23 (Week 5)

*9 out of 17 strategies in the forward test are in the black; Strategies 44 and 49 are both up over $20K, more lessons learned from the Apex Interim Test...*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-12923-020323) · 2023-02-06 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 60+ strategies*) based on historical or backtest data.

The goal of the *revised* Mudder Report is to provide weekly tracking of our best strategies **based on real-time trade data**. In other words, these are the results of our forward test. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**.

These are the real-time results for the time period January 1, 2023 to February 3, 2023:

![](images/75abbfc9-5cd7-474d-8f53-49c876379f84_2061x536.png)

*January 1, 2023 to February 2, 2023*

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on.

Last week was a big week, up $31K, and $63K YTD. Strategies [13](../../strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md), [2](../../strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md), [26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md), [44](../../strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md), [49](../../strategy-descriptions/2022-06-16-automated-trading-strategy-49/index.md), [53](../../strategy-descriptions/2022-09-01-automated-trading-strategy-53/index.md), [56c](../../strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md), [59](../../strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md) and [SimPortfolioBQ12](https://substackcdn.com/image/fetch/f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fbucketeer-e05bbc84-baa3-437e-9518-adb32be77984.s3.amazonaws.com%2Fpublic%2Fimages%2Fe5a91e66-b221-46d0-926f-c0880d96a6b4_1546x335.png) have all posted gains. As a quick reminder, SimPortfolioBQ12 is a test for a portfolio strategy based on the strategy variations from the [master equity futures portfolio](../../../downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf "source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link") with **the highest percentage of profitable trades**. The strategy behind Portfolio BQ123 was also successful in our Q4 real-time test. Note, all strategies are **run on only 1 contract**, except SimPortfolioBQ123, which is a series of strategies.

Strategy 29 is performing poorly across instruments so we’ll be removing it from the portfolio going forward.

### Apex Interim Forward-test

In addition to tracking the forward-test above, we’re also tracking a few strategies on Apex. In this way, we’re using Apex in a dual capacity; it is both sandbox and potential funding partner. It also provides another way to gain and share trade performance from a different data source. The biggest difference between the Apex test and the real-time test above, is the trailing stop, which makes the Apex test more rigorous/rules based.

If one of the strategies passes the evaluation, we’ll continue to run it through to the live test, however, it will continue to serve as a ***learning experience*** for the test in April. In other words, the live test in April will be conducted under a specific framework that will be developed using information gathered with these interim tests.

#### Where are we this week and what have we learned?

Here’s an overview of where we stand with all strategies in the current interim test. Last week we ran the strategies on the left. This week we’ll be running the strategies on the right:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/6cab94f6-4180-4ff3-a7bf-59ba162d3e36_1177x291.png)

We’re down to three evaluation accounts. **What we learned this week**:

- Strategy 60 passed the evaluation, but then blew the account up the next day. In hindsight, it would have been better to start with 1 contract rather than 3.
- Due to the trailing drawdown, the best way to start any strategy is with 1 contract on micro instruments (MES, MNQ, M2K, MYM, etc) rather than mini contracts (ES, NQ, RTY, YM, etc). It takes 7 days to pass the evaluation so you can afford to start small and slowly build the account.
- In addition to micro instruments, you also want to use a stop loss and take profit on at least a 1 to 5 ratio (i.e., 20 ticks SL/100 TP). This will artificially boost your win rate in the beginning, which is **when you are most vulnerable.**
- Level up with contracts **and** stop loss/take profit. In other words, you want to increase the number of contracts with net income, as well as the stop loss and take profit used on the strategy. This will slowly increase your net income and drawdown, but only if you’re already covered by a certain level of net income.
- **As an alternative approach,** if you can achieve a win rate over 90%, then an argument can be made for using at least 5 contracts, then leveling down as you loosen stop loss and take profit, and then back up again.

So going into Week 6 we want to focus on the use of:

- multiple micro instruments, on multiple strategies, across multiple data series.
- scaling stop loss and take profit to boost win rate over 90% in the beginning of the evaluation.
- “pockets of time” (based on time of day and day of week) to further boost win rate.
- scaling, starting at 1 contract and adding 1 contract every $500.
- if win rate is over 90%, start at 5 contracts and then scale down as you loosen SL/TP.

We also want to exit once we reach the profit goal. While the evaluation account automatically closes when you hit the trailing stop, it **does not** automatically close when you hit the profit target.

Strategy 62 will be published on 2/15.

Trade well this week.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---
