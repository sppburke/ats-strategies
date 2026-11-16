---
title: 'The Mudder Report: Weekly Update 02/27/2022 - 03/04/2022 (NT8 Week 10)'
date: '2022-03-06'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-02272022
slug: the-mudder-report-weekly-update-02272022
post_id: 49794121
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1513
comments: 0
reactions: 1
description: There is no guarantee that our strategies will have the same performance in the future.
cover_image: images/641ed650-c81b-49d0-92c4-9cb6e6c40c59_1147x761.png
---

# The Mudder Report: Weekly Update 02/27/2022 - 03/04/2022 (NT8 Week 10)

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-02272022) · 2022-03-06 · The Mudder Report · paid subscribers

*There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

### This is the Mudder Report for the week: 2/27/22 - 3/04/22

![](images/641ed650-c81b-49d0-92c4-9cb6e6c40c59_1147x761.png)

****Note: only strategies with more than 2 trades for the week are included in the Mudder Report.****

This is the 16th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the reporting structure.

Just like our annual backtest updates that happen every two months (click [here](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md) for the January update), we’re looking for consistency, but at a more granular level. The goal of the series is threefold:

- to compare weekly stats against annual stats
- to develop a rubric/framework for a weekly ***strategy selection process***
- to test backtest results against actual results

For those of you that have been with us for a while, you’ll notice a third bullet point was just added. The third bullet point is Test 9, and we’ll talk a bit more about that in a moment.

### Test Development

At the end of 2021 we looked at the first 8 weeks of the Mudder Report’s weekly analysis. The observations that came from that analysis can be read in the post: [Mudder Report Analysis](../2022-01-09-mudder-report-analysis/index.md). The most salient observation made was that our original selection criteria was flawed. As a result, we decided that our new selection process should be based on any one, or all, of the following:

1. **trends in net income** from the previous week
2. the **strength of the trend** as measured by profit factor
3. the **individual profile** of the strategy
4. weekly historical **comps**
5. certain **economic announcements** from central banks

These are the strategies we ran to test these observations:

1. Test 1: Run all strategies and compare against the prior week.
2. Test 2: Run all negative strategies with a low profit factor.
3. Test 3: Run all strategies with just one positive net profit week.
4. Test 4: Run all strategies with at least two weeks of positive trending data and a high profit factor.
5. Test 5: Run strategies based on individual performance, i.e. weekly trends, etc.

Over the past few weeks we:

- Turned Test 1 into an observation that we will report on every week.
- Ruled out Test 2, 3 and 4.
- Added three additional tests: 6, 7 and 8.

So last week we ran: **Tests 5, 6, 7 & 8**.

- **Test 5** is based on the individual performance of the strategy. We ran Strategy 10 again with 5 contracts. We also ran Strategy 14 on MNQ with 5 contracts.
- **Test 6** is based on strategies that performed well in NT week 8, which was a rough week for equity markets in general. We know these strategies aren’t skewed positive.

- **Test 7** is based on a list from a cross-reference between observations made in a review of [annual thumbnail charts](../../ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md), [the last Mudder Report](../2022-02-21-the-mudder-report-weekly-update-02132022-e8d/index.md) and the [January Review](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md). These strategies share a similar profile as Test 6, but they also passed the annual review (which confers a certain level of consistency upon them) and share a steady upward trend supported by a relatively low drawdown.

- **Test 8 is based on the performance of Strategy 10.** It might be that Strategy 10 GC will always do well in declining or highly volatile equity markets. In other words, for Test 8 we ran Strategy 10 (NQ) and Strategy 10 (GC).

This is how each test performed:

![](images/194b0268-4818-4d35-be06-c4fa2f56d2a9_768x233.png)

- Both Strategies 10 and 14 (MNQ) continued the winning streak, which put Test 5 up by $35K.
- Test 6 was up $36K despite the poor performance of Strategy 4.
- Test 7 has many of the same strategies as Test 6, but it lost $11,500 this week primarily due to Strategy 4.
- Test 8 performed well. In total, the test made $14,410. This might be a test that we can run with other strategies as well.

In general, the portfolio was up $114K last week, down from $213K in the prior week. Next week we’re going to run all the same tests, and we’ll be adding Test 9.

### Test 9: Collective 2

So we’ve got four tests going now. And, we’re about to add a fifth: **Test 9**. The goal of the test is to compare the difference between a strategy backtest and live trading.

At the heart of our entire experiment is the performance of backtests. All we have are backtests to lead us in the right direction, but backtests, like footprints, can be misleading. For an interesting read on the discrepancy between backtests and real-time strategy performance, read: [How Can You Tell If An Automated Trading Strategy Will Perform Well Over Time?](../../ats-research/2021-10-10-how-can-you-tell-if-a-trading-strategy/index.md) and [What Are We Doing To Improve Backtest Accuracy?](../../ats-research/2021-07-06-what-are-we-doing-to-ensure-backtest/index.md) We’ve done our best to eliminate the bulk of the issues related to backtests, but there are a few things that we continue to work on:

1. Strategy consistency - Also referred to as alpha decay, this refers to the ability to perform consistently or better over time. Every two months, we update the performance of our strategies and eliminate strategies that don’t make the cut. Look for the March 2022 review in the coming week.
2. Strategy formulation - There are many things you can do within the strategy to improve or hurt the ability for the backtest to provide accurate results (ie, automatic data series updates, tick level historical data, limited optimization studies).

We continue to work on backtest accuracy because it is at the heart of what we’re doing. If our backtests are wrong, we’ll never find the holy grail. It might look like we’re getting closer, but it will simply be a mirage. The only way to truly test this is to run the strategies live.

As I told you a few months ago, we’ve hired someone to set up five strategies on Collective2. The strategies are private because it is not our intent to sell subscriptions on them. Rather, we want to use them as a way to test the accuracy of our backtests in real time without losing our shirt. We plan on posting results here on a weekly basis.

Preliminary observations suggest that:

1. Strategy 3 is officially a high frequency strategy. That is, it made too many trades to trade on C2. As a result, we will no longer be including Strategy 3 in the C2 test. We will also mark it as a high frequency trading strategy. High frequency strategies can be risky for many reasons, but especially for automated trading. We advise caution when trading this strategy.
2. Strategy 10, our star, performed poorly last week on C2, even though it’s been profitable for 16 weeks in a row based on backtest data. We believe the issue is connected to the historical order fill process which was set on “Standard”. This week we’ll be testing it on “High”.

As soon as we have the process down, I’ll provide more information. For now, we’ve replaced Strategy 3 with Strategy 44b. We are also running Strategies 44, 41a and 40. We are only running Strategy 40 after it posts one positive week of net income. The following week will be the first week the strategies will be run for the full week. All strategies except Strategy 40 will be enabled.

Strategies are set up on a virtual server located in Chicago for minimal interruption/latency. March 16 will be the first real test of this new system.

### The Weeks Ahead…

There’s a lot going on this week. European Central Bank (ECB) President Christine Lagarde is to speak at the start of the week. Traders watch her speeches closely as it may spark a short-term positive or negative trend for the day or in this case, the week. We’ve also got:

- JPY - QoQ GDP on Tuesday
- **ECB - Monetary Policy Statement & Interest Rate Decision** on Thursday
- GBP - GDP MoM on Friday

It’s a big week, but nothing like what’s coming. We know that historically, while the ECB is an astronomical event, it doesn’t have the same impact on our strategies as a lunar eclipse, which is what’s coming from the FOMC on Wednesday, March 16. Here’s the breakdown:

![](images/774e53c8-2976-4c64-9ce8-33c735929f2a_448x269.png)

**Excerpt from March 16 Economic Calendar**

Central banks are stuck between a rock and a hard place and fiscal policy is weak. We know that our strategies tend to perform better in highly volatile markets and I made a [prediction](../../ats-research/2021-11-10-2022-could-be-one-of-the-most-volatile/index.md) that this year would be one of the most volatile years in recent history, but a full market eclipse tends to take volatility to another level.

If you have any questions or suggestions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.
