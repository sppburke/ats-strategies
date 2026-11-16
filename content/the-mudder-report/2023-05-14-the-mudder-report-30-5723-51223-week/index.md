---
title: 'The Mudder Report 3.0: 5/7/23 - 5/12/23 (Week 15)'
subtitle: The forward test is composed of ~15-20 of our best strategies based on backtest performance. The portfolio is up $144K YTD.
date: '2023-05-14'
updated: '2023-05-14'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-5723-51223-week
slug: the-mudder-report-30-5723-51223-week
post_id: 121402505
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1054
comments: 0
reactions: 1
description: The portfolio is up $144K YTD.
cover_image: images/0601d2a5-bb00-42b1-8e81-23901c67c288_672x672.png
downloads:
- file: downloads/gsheet/mudder-report-may-7-12-2023-week-15__1Xifs_iVrJ6gzahLAqV1T0Rsk5SdZik7AYPJq_2qzo3c/Mudder Report; May 7-12, 2023; Week 15.xlsx
  source: https://docs.google.com/spreadsheets/d/1Xifs_iVrJ6gzahLAqV1T0Rsk5SdZik7AYPJq_2qzo3c/edit?usp=sharing
---

# The Mudder Report 3.0: 5/7/23 - 5/12/23 (Week 15)

*The forward test is composed of ~15-20 of our best strategies based on backtest performance. The portfolio is up $144K YTD.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-5723-51223-week) · 2023-05-14 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

The goal of the Mudder Report is to provide weekly tracking of some of our best backtested strategies **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. This is where we are after the last 15 weeks:

![](images/608d4ea7-0c0a-4822-8a5a-5bd68059f859_204x428.png)

*\*\*Portfolio BQ123 (NQ) includes $3K that should be deducted for a final total*

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on. Also note that this list is not exhaustive. I select the highest performing strategies from the [backtest](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) to run in the forward test. Poor performers are removed, while new strategies are added. Hopefully we’ll have a chance to forward test all strategies by year end.

Strategies 6, 13, 15, 29, 31, 32, 54, 60, Portfolio 2, and Portfolio AQ123 have been removed for poor performance. EMD & YM have also been removed. I am considering removing FDAX (for the second time) as well.

I will continue to track FDAX performance for another two weeks. Meanwhile, our new instrument list for backtests has been condensed to the following: NQ, HG, ES, RTY, MNQ, M2K and MES.

Strategy 56c180 is on the chopping block, but we’ll be adding Strategy 65 to the forward test over the coming weeks.

And this was last week’s performance:

![](images/4508332f-f726-411c-bc48-7e9a4b7e7b14_204x324.png)

*[ATS: 2023 Forward Test](../../../downloads/gsheet/mudder-report-may-7-12-2023-week-15__1Xifs_iVrJ6gzahLAqV1T0Rsk5SdZik7AYPJq_2qzo3c/Mudder%20Report%3B%20May%207-12%2C%202023%3B%20Week%2015.xlsx "source: https://docs.google.com/spreadsheets/d/1Xifs_iVrJ6gzahLAqV1T0Rsk5SdZik7AYPJq_2qzo3c/edit?usp=sharing")*

Last week was mostly chop for equities, which landed flat for the portfolio as a whole, but Strategies 41a, 53, 56c and 62 did well. Over the quarter, we’ll continue to weed out poor performers in hopes of finding a few stars by year end. You can review the full results for the forward test, including **which** **instruments were used for each strategy**, by clicking on the link below:

[ATS: 2023 Forward Test](../../../downloads/gsheet/mudder-report-may-7-12-2023-week-15__1Xifs_iVrJ6gzahLAqV1T0Rsk5SdZik7AYPJq_2qzo3c/Mudder%20Report%3B%20May%207-12%2C%202023%3B%20Week%2015.xlsx "source: https://docs.google.com/spreadsheets/d/1Xifs_iVrJ6gzahLAqV1T0Rsk5SdZik7AYPJq_2qzo3c/edit?usp=sharing")

### Apex Interim Forward-test

In addition to tracking the forward test above, we’re also tracking a few strategies on Apex. The purpose of the backtest is to find strategies to test in the forward test. The purpose of the forward test is to find strategies to run in a live test.

For the Q2 Apex live test, we started off running **Strategy 63** on 3 contracts for all instruments except NQ. The account blew up in week 1. Clearly 3 contracts requires additional bandwidth/risk, so for the next test we:

- scaled back to **1 contract on all instruments**.
- used every instrument but **CL**.
- got out of all trades approximately **15 to 30 minutes before a big economic** **release**.

At the end of the week we were up approximately $987:

![](images/d618ea92-e24a-4c32-8f30-c403c91aa4aa_711x73.png)

For the next two weeks we ran the same strategy, but EMD and YM were removed as well. These instruments did not perform well in forward tests.

This is where we are after last week and/or 10 days of trading:

![](images/0a5cf2fa-cfb5-4cda-b028-ed3b1fab7dcd_719x77.png)

This is the only strategy running now. We’re up $4K, so we still have another $5K to go. It’ll be interesting to see if it takes another 10 days or longer.

#### Apex Q&A

I received a few really good questions this week about the best account size for an evaluation account. I hadn’t really given the idea much thought except from the perspective of having a trailing drawdown that doesn’t bump up against the cumulative max drawdown in the backtest, but there are other considerations. The most important of which are 1) your minimum threshold for withdrawal and 2) your ability to scale.

Smaller accounts give you a lower profit threshold, so it doesn’t take as long to reach the profit target, but your ability to scale is limited to a smaller number of contracts. Conversely, it takes longer to reach the profit target on larger accounts, but your ability to scale is much larger.

Your beginning game should have limitations in the form of a tight take profit and a loose stop loss. You also want to have a natural stop loss in addition to the artificial. The artificial stop loss is there as a worst case scenario.

When you reach your first target, you’ve reached the middle game. At this point, you can take the wheels off by removing the take profit. The target is whatever you need it to be. For me, it’s the cumulative max drawdown of the strategy when backtested for one year.

Once you reach the next profit goal (cumulative max drawdown * 2), the end game begins. The end game is unlike most. Instead of bringing the game to a close with a win, you speed things up by adding additional contracts. The higher the net income, the more contracts you can trade.

At some point, you may want to consider withdrawing funds to your own account as well because Apex takes 10% of your profits after you reach $25K on any one account.

These are only suggestions. If you have other ideas, I’d love to hear them below.

Great questions.

### Housekeeping

Thanks for your patience RE last week’s Mudder Report. Unfortunately, the platform issues occurred on the same week as the FOMC rate announcement. In an attempt to make lemonade, we used the issues caused by the NT8 upgrade to try out another VPS vendor as well. I’m looking forward to seeing if the change makes a difference.

Expect some nice price action this week. The chop of last week is likely to continue into an even tighter consolidation as traders lean in and await trigger words from central bank leaders next week.

I am also considering only publishing the Mudder Report every two weeks. Let me know your thoughts below.
