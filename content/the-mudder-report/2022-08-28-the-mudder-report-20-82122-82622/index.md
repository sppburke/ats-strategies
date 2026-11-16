---
title: 'The Mudder Report 2.0: 8/21/22 - 8/26/22 '
subtitle: 'It''s finally here: Real-time simulated testing'
date: '2022-08-28'
updated: '2023-02-12'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-82122-82622
slug: the-mudder-report-20-82122-82622
post_id: 70669587
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1023
comments: 0
reactions: 0
description: 'It''s finally here: Real-time simulated testing'
cover_image: images/fa534b58-d576-4150-97f5-449d8f5e981d_1040x402.png
---

# The Mudder Report 2.0: 8/21/22 - 8/26/22 

*It's finally here: Real-time simulated testing*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-82122-82622) · 2022-08-28 · The Mudder Report · paid subscribers

We are on the hunt for the holy grail of automated trade strategy. There are many hurdles in this hunt. Strategy development is just the first. Then, you have to test the strategy. Real-time testing is the best way to test a strategy, but it takes time and costs a lot of money, which is why traders use backtests as a way to test strategies without the loss of either, but backtests come with their own set of hurdles.

I’ve talked about the many things we’ve done to improve backtest accuracy — we’ve put a process in place that seeks to eliminate backtest risk by working within (instead of in ignorance of) the limitations of the backtest engine. Now, it’s time to start testing these strategies in real-time.

### It All Started With Strategy 10

We first started testing strategies in real-time back in March of 2022. We decided to conduct a simulated live test of several strategies including [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md). Strategy 10 was our star unicorn, and once again we were impaled. It was at that time that we shifted our attention to backtest accuracy. The good news is that we’ve created a process that greatly improves backtest accuracy, but there is no substitute for testing the strategy in real-time.

This is the next hurdle.

The chart below is our first pass at providing real-time results. In other words, these are actual results from a live, simulated account. Like the original Mudder Report, it focuses on one week of data, but that data is from **trades made in real-time**, not on a backtest engine. This is as close as we can get to knowing if our strategies are viable without running them live with real dollars, which is what we plan to do in January 2023.

### Mudder Report 2.0: First Run

The chart below is just the beginning, but let’s talk about what it’s telling us.

<!-- paywall-break: everything below was behind the subscriber paywall -->

- The **chart date** is highlighted in yellow. It starts on 8/21 and ends on 8/26. The next Mudder Report will start on 8/28 and end on 9/2. Each Mudder Report will show a week of real-time data.
- We started this process by looking at [Strategy 49](../../strategy-descriptions/2022-06-16-automated-trading-strategy-49/index.md) in [the last Mudder Report](../2022-08-08-the-mudder-report-20/index.md). It was determined that as long as we backtest on high-resolution at the tick-level, the backtest is the same as the simulated live test. The same is true for Strategy 49 this week. In other words, the backtest was the same as simulated live results for a second week in a row.
- This week we’ve added Strategies [11](../../strategy-descriptions/2021-05-20-automated-trading-strategy-11/index.md), [14](../../strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md), [15](../../strategy-descriptions/2021-06-07-automated-trading-strategy-15/index.md) and [32](../../strategy-descriptions/2021-09-14-automated-trading-strategy-32-subscribers/index.md). **All strategies except for Strategy 14 were the same as the backtest.** That is, only Strategy 14 had different results in the simulated live test than in the backtest, which is why it’s marked in red. These are much better results than we had with our first real-time test back in March. I believe the bulk of the improvement can be attributed to the switch from Range to minute-based data series.
- In the chart below, actual results for Strategy 14 are in normal font *and backtest results are italicized*. From a profit factor perspective, the results between the actual results for Strategy 14 and the backtested results aren’t that different, but the results are quite different when we compare the *number of trades*, which nearly doubled in real-time tests.

![](images/ebc1d018-5880-4640-bd89-ba6fc124e553_1357x250.png)

While this is only one week of real-time data, it helps to confirm that **Strategies 11, 15, 32 and 49 perform like the backtest, which gives the backtest more credibility.** So, let’s take a look at how these strategies performed in the annual backtest from July 2021 to July 2022 in the chart below.

![](images/508eb18d-c755-4cc7-ad4a-976506934907_1978x387.png)

Again, our goal is to start trading our first live strategy in January 2023. As it stands now, we feel confident about Strategies 11, 15, 32 and 49, but not Strategy 14. Even though Strategy 14 performed well in both the backtest and forward-test, the discrepancy in trade count is problematic. **Strategies 11, 32 and 49 look to be the most profitable based on backtest results.**

In addition to monitoring the performance of each individual strategy, we’re also going to monitor the performance of several portfolio strategies. We’re finding that our strategies tend to work better in markets with less volatility, an unexpected observation. This is one reason we’ve started diversifying our instrument list. Next week I hope to share real-time results from Portfolio 1 with you. These are the strategies in Portfolio 1:

![](images/6d334fa3-47cd-4941-b265-0c661f73081d_238x217.png)

*Note: Based on last week’s results, I will most likely be removing Strategy 14 from Portfolio 1.*

#### The New Mudder Report

We are in a constant state of iteration, testing and refining. The goal is to have a weekly report that can be used to monitor the simulated live results of our best strategies and that this list can then be used to select the best strategy for live testing in January 2023. Like the original Mudder Report, we’re hoping to gain better insight into how each strategy performs in real-time and on a weekly basis. Once we establish a baseline for those strategies that perform like the backtest, we’ll restart some of the tests we started with the original Mudder Report, i.e., looking for weekly trends.

#### What’s Next

Unfortunately, we’re learning while doing and what we just learned is that we need to increase the RAM on our virtual server, which means we’re in the process of migrating all strategies to the new computer.

The image below is from the NASDAQ Trade Calendar. As you can see, we’ve also got a big triple witching day coming up on Sept 16, so we’ll have some interruptions that week as well due to contract rollover.

![](images/fa534b58-d576-4150-97f5-449d8f5e981d_1040x402.png)

*[NASDAQ Trade Calendar](https://www.nasdaq.net/PublicPages/assets/MyMID/Trade_Calendar_2022.pdf)*

We’ve still got some hurdles ahead, but I think we’re off to a good start.

Look for Strategy 53 to be published on September 1, and our September Portfolio update around the 13th.

*If you have any questions, comments or recommendations, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.*
