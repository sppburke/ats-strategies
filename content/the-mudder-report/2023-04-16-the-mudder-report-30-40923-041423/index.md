---
title: 'The Mudder Report 3.0: 4/09/23 - 04/14/23 (Week 12)'
date: '2023-04-16'
updated: '2023-04-16'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-40923-041423
slug: the-mudder-report-30-40923-041423
post_id: 114986283
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 669
comments: 0
reactions: 0
description: 'Important: There is no guarantee that our strategies will have the same performance in the future.'
cover_image: images/0601d2a5-bb00-42b1-8e81-23901c67c288_672x672.png
downloads:
- file: downloads/gsheet/2023__1yViyEQTnmvjur0nmAE2gcw3Y3PP87zmtZPPr0AdnCfA/2023.xlsx
  source: https://docs.google.com/spreadsheets/d/1yViyEQTnmvjur0nmAE2gcw3Y3PP87zmtZPPr0AdnCfA/edit?usp=sharing
- file: downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx
  source: https://docs.google.com/spreadsheets/d/1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/edit?usp=sharing
---

# The Mudder Report 3.0: 4/09/23 - 04/14/23 (Week 12)

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-40923-041423) · 2023-04-16 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions.

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of some our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 60+ strategies*) based on **historical** or **backtest data**. The goal of the *revised* Mudder Report is to provide weekly tracking of some of our best strategies **based on real-time trade data**. In other words, these are the results of our **Forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**.

The results of the forward test have become too big to share as a cut and paste. Going forward, I’ll update the Mudder Report with a link. You can review the results for **Week 12** [here](../../../downloads/gsheet/2023__1yViyEQTnmvjur0nmAE2gcw3Y3PP87zmtZPPr0AdnCfA/2023.xlsx "source: https://docs.google.com/spreadsheets/d/1yViyEQTnmvjur0nmAE2gcw3Y3PP87zmtZPPr0AdnCfA/edit?usp=sharing").

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on.

Since we’ll be adding strategies at various times throughout the year, you’ll also notice a chart that shows when the first trade was made for the contract/strategy. We’ll use these dates as a proxy for start date

#### Q1 2023: Overview

Now that we’ve completed the forward test for Q1, we’ll use the data to create a game plan for Q2.

At a high level, equity futures continue to have the highest profitability. Certain instruments like ZB (US Treasury Bond futures) performed poorly in comparison to backtest results. Strategies 6, 13, 15, 29, 32, and 54 have also been removed from the portfolio for poor performance.

In terms of portfolios, SimPortfolioBQ12 is the most successful. Portfolio 2 and AQ123 have been removed for poor performance. As a quick reminder, SimPortfolioBQ12 is a test for a portfolio strategy based on the strategy variations with **the highest percentage of profitable trades**. This portfolio strategy was successful in both the Q4/2022 and Q1/2023 forward test.

In the Q2 forward test, we’ll be adding Strategies 60, 62, 63, 64 and **65**. Strategies 60, 63 and 64 are portfolio strategies based on a selection process that uses time of day and day of week to boost performance results. **Strategy 65 is our first strategy to use volume based indicators so I’m anxious to get that started as well**. We’ve also added all strategies with a profit factor of 2 or higher from the [most recent](../../../downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23%29.xlsx "source: https://docs.google.com/spreadsheets/d/1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/edit?usp=sharing") **[backtest](../../../downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23%29.xlsx "source: https://docs.google.com/spreadsheets/d/1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/edit?usp=sharing")**. Over the quarter, we’ll continue to weed out poor performers in hopes of finding a few stars by year end.

### Apex Interim Forward-test

In addition to tracking the forward test above, we’re also tracking a few strategies on Apex. In this way, we’re using Apex in a dual capacity; it is both sandbox and potential funding partner. It also provides another way to gain and share trade performance from a different data source. What we’ve learned is that strategies with a tight take profit tend to perform better. **For the Q2 Apex test, we’ll be running Strategy 63 on 3 contracts for all instruments except NQ. NQ will be run on 1 contract.**

### Housekeeping

The hardest part about Strategy 63 is the implementation. If anyone has any recommendations for how to improve the strategy’s implementation, please let me know. Those that help will be included in the version update.

The next Strategy will be published on May 1.
