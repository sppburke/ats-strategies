---
title: 'The Mudder Report 2.0: 9/04/22 - 9/09/22'
subtitle: 'Quick update & discussion on approach '
date: '2022-09-12'
updated: '2023-02-13'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-90422-90922
slug: the-mudder-report-20-90422-90922
post_id: 72761543
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1132
comments: 0
reactions: 0
description: Quick update & discussion on approach
cover_image: images/e73c352d-2998-45f1-941a-4243966c23f2_1794x687.png
---

# The Mudder Report 2.0: 9/04/22 - 9/09/22

*Quick update & discussion on approach*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-90422-90922) · 2022-09-12 · The Mudder Report · paid subscribers

We are in a constant state of iteration, testing and refining and this is the fourth publication of the new and revised Mudder Report. The goal of [the original Mudder Report](../README.md) was to have a weekly report that could be used to track strategies at the weekly level. Little did we know at the time that it would come to be used as a way to track much more, including backtest accuracy.

Every week I hope to provide an update on the simulated live results of some of our best strategies. The goal is to use this list to select the best strategy for live testing starting in January 2023.

Due to a technical issue that I believe was connected to auto-roll triggers in NT8, the data for single strategies is flawed for last week, so I won’t be sharing those results. Going forward, however, I’ll be running strategies running up to triple witching weeks (Sept 16), but reviews will be conducted daily rather than weekly. This makes detection of automation issues, which often occur during this two week period, easier to catch. You may also choose not to run strategies at all with live trades.

The good news is that I do have an update on Portfolio 1 and 2 to share, but first I want you all to be the first to know what we’re thinking about in terms of approach.

### Approach For January 2023 Live Test

The next question we need to start thinking about, and something I have yet to discuss until now, is how to conduct the hunt. Like anything else, strategy is involved at every level of play. For example, we need to decide if we’re going to use a funding partner and split profits or use our own funds. Both come with their own set of pros and cons. I’ll flesh out what these are in future posts.

It also helps to plan out how many contracts to start with, which instruments to start with (micros vs minis) and the best time, calendar day, and day of week in which to start—with the goal being an annual cumulative net profit that never drops below $0. As we continue to build towards the holy grail, which is looking more and more like a multi-strategy, -instrument strategy, we need to keep our opening move *and* end game in mind.

With that said, there are some questions we need to answer about the selection process for the optimal composition of the portfolio.

1. Is our focus on net profit or profit factor or a combination of the two?
2. Can we use the often inverse relationship between profit factor and net profit to diversify cash flows without an associated cost?
3. Perhaps we should create a separate attribute list for the holy grail of portfolio trade strategy, i.e. requiring 25% of the portfolio’s trades to be profitable over 80% of the time?

These are just a few of the questions we are considering now.

At this point, it’s also important to note that the process for selecting which time series to use with the instrument is based on an optimization. Optimizations are something we steer away from due to fears of overfitting. I also believe that some optimizations, like those connected to the characteristics of a particular market, can help to inform the strategy of the best frequency to access a particular market on. So optimizations based on indicator parameters are bad, but optimizations based on a minute based data series are good, or at least that’s the theory. We know the first part of the theory is right, now we’re looking at the second half by testing the theory using **Portfolio 1** and **Portfolio 2** in the Mudder Report. To be clear, we’re trying to figure out if portfolio optimizations based on a minute based data series are stable or prone to alpha decay.

### Portfolio 1 & 2

Portfolio 1 was a our first strategy. It was based on the highest performing strategies (by profit factor) throughout the entire portfolio. In other words, it is a multi-strategy, -instrument strategy.

Portfolio 2 is based only on Strategy 2. So, we are trading multiple instruments under the same strategy.

The following is the performance of Portfolio 1 based on real-time trades last week:

![](images/e73c352d-2998-45f1-941a-4243966c23f2_1794x687.png)

It had a cumulative net profit of $10,807 for the week. What we see is a continuation of what we saw in week 1, another positive week.

The next chart is the performance of Portfolio 2 based on real-time trades last week:

![](images/80381c87-6524-447d-b8e4-9dc9c39ba71c_1800x689.bmp)

It had a cumulative net profit of $1,380.

Last week was the first week we ran Portfolio 2, but preliminary results suggest that it is not the superior portfolio. The instruments included in Portfolio 2 are below:

![](images/045877a8-4d14-4959-aa6a-8143aaf604b7_911x306.png)

In total, there are 12 instruments in this portfolio. One option is to trade Strategy 2 using only the HG and NG contract (both had high profit factors and percentage profitable stats). If we had done this last week:

- HG made $1,675 in four, real-time trades, with a profit factor of 6.15; and,
- NG had no trades.

So, this is good, but it doesn’t really tell us anything about the way in which we’re selecting the time series (via optimization) yet. It *does* suggest that multi-strategy, -instrument strategies like Portfolio 1 perform better, which is what I would expect. It also tells us that while Portfolio 2 may not perform better than Portfolio 1, there might be an opportunity with high profit factor instruments like HG, NG and RTY, especially because the net profit for the total portfolio is so high.

We will continue to monitor both portfolios.

### Further Analysis

NT8 has many pros and cons. It’s great for strategy development, but not portfolio analysis. We’ve reached a point where the analysis just isn’t there. In particular, I’m looking for a platform that can backtest and optimize an entire portfolio of strategies. With Nt8, I can show you how the entire portfolio performs on a real-time basis based on the instrument, but not the strategy. And, there’s no way to optimize a portfolio of different strategies. So, I’m looking for a platform that can backtest and optimize an entire portfolio of strategies that trade multiple instruments, from multiple exchanges, in multiple time zones, using multiple bar types, and even order types. In a perfect world, a 3D heat map would help to visualize the performance of each individual strategy. I’m currently testing a few platforms with these capabilities.

Look for Strategy 54 to be published on September 15, and our September Portfolio update around the 13th.

If you have any questions, comments or recommendations, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.

**Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for strategy links.**
