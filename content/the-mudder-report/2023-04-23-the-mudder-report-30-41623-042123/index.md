---
title: 'The Mudder Report 3.0: 4/16/23 - 04/21/23 (Week 13)'
subtitle: Key Strategy Development Takeaways & Next Steps
date: '2023-04-23'
updated: '2023-04-23'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-41623-042123
slug: the-mudder-report-30-41623-042123
post_id: 116623910
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 915
comments: 0
reactions: 1
description: Key Strategy Development Takeaways & Next Steps
cover_image: images/d02bdabf-ba92-4e3c-b154-211ddc33912c_900x675.jpg
downloads:
- file: downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx
  source: https://docs.google.com/spreadsheets/d/1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/edit?usp=sharing
---

# The Mudder Report 3.0: 4/16/23 - 04/21/23 (Week 13)

*Key Strategy Development Takeaways & Next Steps*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-41623-042123) · 2023-04-23 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

The goal of the Mudder Report is to provide weekly tracking of some of our best backtested strategies **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. This is where we are after the last 13 weeks:

![](images/e70f0389-ed96-4acf-84f5-303d323a0f42_237x383.png)

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on. And this was last week’s performance:

![](images/f3dc93a9-332d-4c9e-9336-6a7ebcd11d66_205x377.png)

You can review the full results for **Week 13** [here](https://docs.google.com/spreadsheets/d/1yL6r--DX3lYmuwx_Aqe6ito943gwAjsPiDbKZWLdxyI/edit?usp=sharing).

In the Q2 forward test, we’ll be adding Strategies 60, 62, 63, 64 and **65**. Strategies 60, 63 and 64 are portfolio strategies based on a selection process that uses time of day and day of week to boost performance results. Strategy 65 is our first strategy to use volume based indicators, so I’m anxious to get that started as well. We’ve also added all strategies with a profit factor of two or higher from the [most recent](../../../downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23%29.xlsx "source: https://docs.google.com/spreadsheets/d/1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/edit?usp=sharing") **[backtest](../../../downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23%29.xlsx "source: https://docs.google.com/spreadsheets/d/1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/edit?usp=sharing")**. Over the quarter, we’ll continue to weed out poor performers in hopes of finding a few stars by year end.

### Apex Interim Forward-test

In addition to tracking the forward test above, we’re also tracking a few strategies on Apex. In this way, we’re using Apex as both sandbox and potential funding partner. It also provides another source for documenting trade performance.

The purpose of the backtest is to find strategies to test in the forward test. The purpose of the forward test is to find strategies to run in a live test. Before selecting a strategy for the April live test, I wanted to answer the following questions:

1) what can we expect from the strategy on any given day,

2) what is the best day and time to start the strategy,

3) what is the best data series to run the strategy on; and,

4) what is the optimal number of contracts to trade?

For the Q2 Apex test, I started off running **Strategy 63 (combination of the two best performing strategies in the forward test Strategy 44b and 53)** on 3 contracts for all instruments except NQ. The account blew up in week 1. Clearly 3 contracts requires additional bandwidth/risk, so for the next test I’ll be:

- scaling back to **1 contract on all instruments**.
- using every instrument but **CL**.
- getting out of all trades approximately **15 to 30 minutes before a big economic** **release**.

The new test will start on 4/23 at 7pm (EST).

### Development Takeaways & Next Steps

We’ve learned a lot from our forward testing over the last two quarters. The most salient takeaways are as follows:

1. **the highest performing strategies tend to have the highest win rate**. While profit factor and net profit are important, strategies with the highest win rate have better forward tests. Why? A high win rate gives the backtest more room for error. A strategy with a low win rate and a high profit factor might perform well in backtests, but one missed trade can throw off strategy performance considerably.
2. **strategies with the highest win rate tend to have a tight take profit.** While natural stops and take profits are always preferred, you can force a higher win rate on any strategy with a tight take profit (20 ticks).
3. **strategies with the highest win rate take advantage of high performing time periods.**

   1. One way to force a higher win rate is to only trade during those time periods with the highest win rate.
   2. Another way to force a higher win rate is to reverse (flip) the command on the those time periods with the lowest win rate.

Based on these observations, we’re going to take a slight detour over the next 3 months. Starting May 15, instead of introducing 6 new strategies, we’ll be updating all strategies with a stop loss/take profit of 500/20 for comparison.

### Housekeeping

The next Strategy will be published on May 1. After that, we’ll be focusing on creating a “high win rate” version of all current strategies. Also, look for the Q1 update to be published shortly.

I know some of you have your own “holy grail” projects or you have a suggestion for a project that you think will get us closer to the holy grail. If you would like help with the project, please send in an outline and we’ll put together a contributing post to solicit help/feedback from the community.

Last week was a tight range week (consolidating), so this week we’ll most likely see a breakout to higher levels. I’ll be trading myself this week, so replies to email might be a little slow.

Trade well
