---
title: 'The Mudder Report 2.0: 8/28/22 - 9/3/22 '
subtitle: 'Real-time simulated testing for 23 of our best strategies '
date: '2022-09-05'
updated: '2023-02-13'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-82822-9322
slug: the-mudder-report-20-82822-9322
post_id: 71736940
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1522
comments: 0
reactions: 0
description: Real-time simulated testing for 23 of our best strategies
cover_image: images/045877a8-4d14-4959-aa6a-8143aaf604b7_911x306.png
---

# The Mudder Report 2.0: 8/28/22 - 9/3/22 

*Real-time simulated testing for 23 of our best strategies*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-82822-9322) · 2022-09-05 · The Mudder Report · paid subscribers

We are in a constant state of iteration, testing and refining and this is the third publication of the new and revised Mudder Report. The goal is to have a weekly report that can be used to monitor the simulated live results of our best strategies. I then hope to use this list to select the best strategy for live testing starting in January 2023.

Like [the original Mudder Report](../README.md), we’re hoping to gain better insight into how each strategy performs in real-time and on a weekly basis. Once we establish a baseline for those strategies that perform like the backtest, we’ll restart some of the tests we started with the original Mudder Report, i.e., looking for weekly trends.

### First Pass

The chart below was our first pass at providing real-time results. In other words, these are actual results from a live, simulated account. Like the original Mudder Report, it focuses on one week of data, but that data is from **trades made in real-time**, not on a backtest engine. This is as close as we can get to knowing if our strategies are viable without running them live with real dollars, which should greatly improve the credibility of the backtest.

The chart below is from last week, but let’s talk about what it’s telling us.

![](images/ebc1d018-5880-4640-bd89-ba6fc124e553_1357x250.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

- The **chart date** is highlighted in yellow. It starts on 8/21 and ends on 8/26. This week’s Mudder Report will start on 8/28 and end on 9/2. Next week’s Mudder Report will start on 9/4 and end on 9/9. Each Mudder Report will show a week of real-time data.
- We started this process by looking at [Strategy 49](../../strategy-descriptions/2022-06-16-automated-trading-strategy-49/index.md) in [the Mudder Report](../2022-08-08-the-mudder-report-20/index.md) from two weeks ago. It was determined that as long as we backtest on high-resolution at the tick-level, the backtest is the same as the simulated live test. We’ve found the same to be true for other strategies as well.
- Last week we added Strategies [11](../../strategy-descriptions/2021-05-20-automated-trading-strategy-11/index.md), [14](../../strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md), [15](../../strategy-descriptions/2021-06-07-automated-trading-strategy-15/index.md) and [32](../../strategy-descriptions/2021-09-14-automated-trading-strategy-32-subscribers/index.md). **All strategies except for Strategy 14 were the same as the backtest.** That is, only Strategy 14 had different results in the simulated live test than in the backtest, which is why it’s marked in red. These are much better results than we had with our first real-time test back in March. I believe the bulk of the improvement can be attributed to the switch from Range to minute-based data series.

While this is only one week of real-time data, it helps to confirm that **Strategies 11, 15, 32 and 49 perform like the backtest, which gives the backtest for these strategies greater credibility.** So, let’s take a look at how these strategies performed in the annual backtest from **July 2021 to July 2022** in the chart below.

![](images/508eb18d-c755-4cc7-ad4a-976506934907_1978x387.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

Based on net profit and profit factor, **Strategies 11, 15, 32 and 49 look to be the most profitable based on backtest results.**

This week we added 17 more strategies to the real-time simulated test and this is a chart of their performance:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/ba4851c0-61a6-4651-ab31-038a0a8d271b_1354x668.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, all strategies highlighted in light/pastel green have real-time results that match the backtest (Strategies 2, 3, 6, 9, 12, 32 (ZB), 39, 40, 41, 41a, 41aD and 49 — *for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)*). All strategies highlighted in light/pastel red have real-time results that do not match the backtest. These strategies (Strategies 11, 12, 14, 15, 16, 31, 32 (YM), 48, and 53) are less credible in terms of performance results.

So, if we only look at those strategies that performed like their backtest last week, we get the following list:

![](images/398a997f-88b5-45b8-bee4-ed1abd8afc69_1359x380.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

Few strategies are going to perform well every week. What we’re looking for is a strategy that does. If it doesn’t, we want the loss to be small. Unfortunately, that’s not what we get with Strategies 3 and 6. I don’t want to scrap these strategies just yet. Instead, let’s see how they do with other contracts.

If we only look at those strategies from this list that performed well, we get the following list:

![](images/fe98e074-8a01-48f9-91d0-188814a4c409_1452x186.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

I’ve added a final column to show how many weeks in a row the strategy has been profitable.

- Strategy 2 (CL) has had three weeks of favorable profitability.
- Strategy 2 (NQ) had two weeks of favorable profitability.
- Strategy 9 has only had one week of favorable trending profitability; and,
- Strategy 39 has been profitable for 3 weeks in a row.

So, let’s take a closer look at Strategies 2, 9 and 39.

Since we know that these strategies performed like their backtest, let’s see how the annual backtest from **Sept 1, 2021 to Sept 1, 2022** performed:

![](images/9962dc42-de1a-45eb-a5c6-6dd998ab7584_2083x177.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

In general, Strategies 9 and 39 don’t have the best performance over the year. They both have low net profitability *and* a low profit factor. Strategy 2, however, has both high net profitability and high profit factor, at least for Strategy 2 (CL). This makes me wonder if should be looking at Strategy 2 closer.

Since we know the strategy tends to produce highly credible backtest results, regardless of the instrument, we’re going to start tracking Strategy 2 as a portfolio to see if there are other instruments that might perform better than CL and NQ. **More on this in a moment.**

### Portfolio 1

In addition to monitoring the performance of each individual strategy, we’re also going to monitor the performance of several portfolio strategies. We’re finding that our strategies tend to work better in markets with less volatility, an unexpected observation. This is one reason we’ve started diversifying our instrument list. Next week I hope to share real-time results from Portfolio 1 with you. These are the strategies in Portfolio 1:

![](images/6d334fa3-47cd-4941-b265-0c661f73081d_238x217.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

*And this is how the portfolio performed in real-time last week:*

![](images/5255497a-670d-40de-b23f-919c773b1c91_1346x247.png)

**for links to all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

The first thing you’ll notice is that there are a few missing strategies. We’ve taken out the FDAX contract. For whatever reason, our audit of FDAX data has failed more than three times, so we’re not going to use it as an instrument going forward. We are currently rerunning all strategies as part of our September Update and will provide a replacement for each strategy that used FDAX shortly.

The good news about the portfolio is that it is profitable if you use all strategies ***or*** just the ones that performed like their backtest last week. We’ll see if this holds next week.

### Summary

One of the hardest parts about this exercise is going to be figuring out how to handle strategies that perform like the backtest in some weeks, but not in others. Does that mean we throw out that strategy or do we continue to test it? It’s hard to say. All I know for certain is that we have three categories now:

1. Strategies that always perform like the backtest - High credibility
2. Strategies that sometimes perform like the backtest - Low credibility
3. Strategies that never perform like the backtest -No credibility

For example, Strategy 11 performed well in the last Mudder Report, but not so well this week. Strategy 14 didn’t perform well either week, but the results were very close in both weeks. The results are also better in actual real-time results than they are in the backtest.

It will take some time to develop a feel for how changes in credibility will impact the hunt, but for now I’m just documenting the process.

The Mudder Report for next week will track the same strategies as this week. We’re also going to track Portfolio 1 and add the results of a portfolio based on Strategy 2 (Portfolio 2). I hope to start adding additional strategies/portfolios in the following week.

We’re already tracking Strategy 2 with a CL and NQ contract. Now, we’re going to add a few more instruments to the Strategy 2 portfolio (Portfolio 2). The instruments included in Portfolio 2 are below:

![](images/045877a8-4d14-4959-aa6a-8143aaf604b7_911x306.png)

In total, there are 12 instruments in this portfolio. Based on the backtest, which we believe to be highly credible, total net profit is $422K for the year on 1720 trades. It has an average profit factor of 1.84 and ~53% of trades made are profitable.

- **Portfolio 2 Profit Factor Average:** 1.84 with a range from 1.54 (PL) to 2.40 (HG)
- **Portfolio 2 Percent Profitable Average:** 53% with a range from 47% (SI) to 61% (NG)

One option is to trade Strategy 2 using only the HG and NG contract.

#### Housekeeping & What’s Next

We’re learning while doing. What we learned a few weeks ago is that we needed more RAM on the virtual server. Thankfully that process is complete and all strategies have been migrated.

The image below is from the NASDAQ Trade Calendar. As you can see, we’ve got a big triple witching day coming up on Sept 16, so we won’t have a Mudder Report that week due to contract rollover.

![](images/fa534b58-d576-4150-97f5-449d8f5e981d_1040x402.png)

*[NASDAQ Trade Calendar](https://www.nasdaq.net/PublicPages/assets/MyMID/Trade_Calendar_2022.pdf)*

Look for Strategy 54 to be published on September 15, and our September Portfolio update around the 13th.

If you have any questions, comments or recommendations, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.
