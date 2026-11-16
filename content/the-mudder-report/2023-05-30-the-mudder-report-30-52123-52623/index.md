---
title: 'The Mudder Report 3.0: 5/21/23 - 5/26/23 (Week 16)'
subtitle: The forward test is composed of ~15-20 strategies based on backtest performance. The portfolio is up $133K YTD.
date: '2023-05-30'
updated: '2023-05-30'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-52123-52623
slug: the-mudder-report-30-52123-52623
post_id: 124816453
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1172
comments: 0
reactions: 1
description: The forward test is composed of ~15-20 strategies based on backtest performance. The portfolio is up $133K YTD.
cover_image: images/0601d2a5-bb00-42b1-8e81-23901c67c288_672x672.png
downloads:
- file: downloads/gsheet/mudder-report-may-21-26-2023-week-16__1muwmb3gl2u0bvD9ww9oxmmWW2sLWtHwQAzl5fNdfs3M/Mudder Report; May 21-26, 2023; Week 16.xlsx
  source: https://docs.google.com/spreadsheets/d/1muwmb3gl2u0bvD9ww9oxmmWW2sLWtHwQAzl5fNdfs3M/edit?usp=sharing
---

# The Mudder Report 3.0: 5/21/23 - 5/26/23 (Week 16)

*The forward test is composed of ~15-20 strategies based on backtest performance. The portfolio is up $133K YTD.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-52123-52623) · 2023-05-30 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

The goal of the Mudder Report is to provide weekly tracking of some of our best backtested strategies **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. This is where we are after the last 16 weeks:

![](images/2a7052e0-365f-4481-ab68-c463c533c7b1_209x422.png)

*PortfolioBQ123 includes $3K (NQ) that should be deducted from the final total.*

Strategies 44, 2, 53, 57 and 56 and 26 are leading the pack. Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on. Also note that this list is not exhaustive. I select a few of the highest performing strategies from the [backtest](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) to run in the forward test. Poor performers are removed, while new strategies are added.

YTD, Strategies 6, 13, 15, 29, 31, 32, 54, 60, Portfolio 2, and Portfolio AQ123 have been removed for poor/erratic performance. EMD & YM have also been removed. I am considering removing FDAX (for the second time) as well.

I’ll be adding Strategy 65 to the forward test soon, provided we don’t have any additional NT8 update issues.

And this was last week’s performance:

![](images/ff34f6df-7654-4e19-8868-b037d4af3766_233x338.png)

*[ATS Forward Test, Week 16](../../../downloads/gsheet/mudder-report-may-21-26-2023-week-16__1muwmb3gl2u0bvD9ww9oxmmWW2sLWtHwQAzl5fNdfs3M/Mudder%20Report%3B%20May%2021-26%2C%202023%3B%20Week%2016.xlsx "source: https://docs.google.com/spreadsheets/d/1muwmb3gl2u0bvD9ww9oxmmWW2sLWtHwQAzl5fNdfs3M/edit?usp=sharing")*

Last week was an awful week for the portfolio. The market made some sharp moves in both directions. [SimAccount7](../../strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md), one of my favorite strategies, performed horribly, down $12K. The downward swing was enough to knock out any gains **for the year.**

These are the nuts and bolts of Strategy 7:

> **Enter Long** - When MACD (MACD plot) crosses above MACD (Avg plot)**,** AND, when DS crosses above RSS.
>
> **Enter Short** - When MACD (MACD plot) crosses below MACD (Avg plot)**,** AND, when DS crosses below RSS.

Confirmation indicators work great in a “normal” price range, but not in ‘extreme’ territory, which is where these indicators were last week. In other words, the terms ‘overbought’ and ‘oversold’ are discretionary. What we’ve learned is that most strategies need some sort of anchor or limitation to define the condition set **before** issuing the command. For instance, if I had to update Strategy 7 today, I would probably add a condition that limited MACD to a measure between -3 and 3.

This is basically what we did for strategies like 44 and 56, two of the best performers this year. [Strategy 56](../../strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md) is a good example because we’ve actually been tracking 56 and 56c, which made $8,805 and -$13,150, respectively, last week. The main difference between 56 and 56c is the conditional. In 56, the conditional anchors the strategy around MACD 0. In 56c, the conditional is anchored around MACD 0, while pushing the limits of the perimeter, MACD 3. Put another way, Strategy 56 hunts for trade opportunities along the middle path, and Strategy 56c hunts for trade opportunities along the middle **and perimeter.**

It had already been established that Strategy 56 (2), which specialized in hunting for trade opportunities ONLY along the perimeter, was the inferior strategy among the three. Why is this? Because it’s hard to predict where the perimeter should be.

Key takeaways:

- It’s important to stay anchored in the current environment.
- You can play on extremes (great for high win rate strategies), but stay out of ‘no-man’s land’.

We’ll see how the portfolio performs this week.

### Apex Interim Forward-test

In addition to tracking the forward test above, we’re also tracking a few strategies on Apex. The purpose of the backtest is to find strategies to test in the forward test. The purpose of the forward test is to find strategies to run in a live test.

For the Q2 Apex live test, we started off running **Strategy 63** on 3 contracts for all instruments except NQ. The account blew up in week 1. Clearly 3 contracts requires additional bandwidth/risk, so for the next test we:

- scaled back to **1 contract on all instruments**.
- used every instrument but **CL**.
- got out of all trades approximately **15 to 30 minutes before a big economic** **release**.

At the end of the week we were up approximately $987:

![](images/d618ea92-e24a-4c32-8f30-c403c91aa4aa_711x73.png)

For the next two weeks we ran the same strategy, but EMD and YM were removed as well. These instruments did not perform well in forward tests.

This is where we were after 10 days of trading:

![](images/0a5cf2fa-cfb5-4cda-b028-ed3b1fab7dcd_719x77.png)

This is where we were after 13 days of trading:

![](images/7e708cf9-95ef-4f1e-80af-c8262e60a29f_1591x171.png)

This is where we are after 16 days of trading:

![](images/1d724b99-3af3-4cb6-ad60-10bf18f13a98_723x82.png)

Hopefully, this week will get us over the hump.

The worst part about Strategy 63 is the implementation. This is the case with all “high win-rate” strategies in NT8. We’re in the process of creating/testing a template that should make implementation much easier. It should also help to perform optimizations based on day-of-week and time-of-day considerations, which should make the hunt for higher win rates easier as well. It also includes the ability to scale (from 1 to 5 contracts) based on net income. I’ll be publishing this template on June 15.

### Housekeeping

Expect some nice price action this week, but most traders won’t be back until next week.

Does anyone have any ideas about how to create a strategy that only makes trades if the simulation of itself has reached a certain net income for the day? In other words, a strategy that is triggered by its own success or failure? There would be a need to embed its own simulated performance within the conditional and I don’t know if it can be done.

I’m also looking for some code to automatically update contracts that are embedded in the strategy. NT8 can be programed to roll the default data series, but not the embedded data series. The best way to update an embedded data series (at the moment) is to update the contract within the strategy itself (manually or with the strategy builder), then close out of NT8. When you reopen, it will ask if you want to roll certain contracts: answer yes. All strategies on the Strategies tab should update to the most recent version of itself. This prevents you from having to create a new strategy to replace the old strategy.

Due to lack of feedback, the Mudder Report will now be published every other week, instead of every week.

Strategy 67 will b published on June 1.
