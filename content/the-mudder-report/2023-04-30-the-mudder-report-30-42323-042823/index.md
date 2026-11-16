---
title: 'The Mudder Report 3.0: 4/23/23 - 04/28/23 (Week 14)'
subtitle: The forward test is composed of ~15-20 of our best strategies based on backtest performance. The portfolio is up $15K over last week and $143K YTD.
date: '2023-04-30'
updated: '2023-04-30'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-42323-042823
slug: the-mudder-report-30-42323-042823
post_id: 118158065
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 635
comments: 2
reactions: 1
description: The forward test is composed of approx. 15-20 of our best strategies based on backtest performance. The forward test is up $15K over last week, and $143K YTD.
cover_image: images/98fbcb19-85d2-4d2b-8e9b-78aec8d33cab_1920x1184.jpg
downloads:
- file: downloads/gsheet/ats-subscribers-mudder-report-week-14__1sUzmvMWy60-rvHbB7O2kGLKehI_vsdz0B4EK502lHOk/ATS Subscribers_Mudder Report (Week 14).xlsx
  source: https://docs.google.com/spreadsheets/d/1sUzmvMWy60-rvHbB7O2kGLKehI_vsdz0B4EK502lHOk/edit?usp=sharing
---

# The Mudder Report 3.0: 4/23/23 - 04/28/23 (Week 14)

*The forward test is composed of ~15-20 of our best strategies based on backtest performance. The portfolio is up $15K over last week and $143K YTD.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-42323-042823) · 2023-04-30 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

The goal of the Mudder Report is to provide weekly tracking of some of our best backtested strategies **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. This is where we are after the last 14 weeks:

![](images/636d558d-4c03-4ef9-bea1-1bd826d50e76_329x383.png)

*Portfolio BQ123 (NQ) includes $3K that should be deducted for a final total*

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on. Also note that this list is not exhaustive. I select the highest performing strategies from the [backtest](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) to run in the forward test. Poor performers are removed, while new strategies are added. Hopefully we’ll have a chance to forward test all strategies by year end.

Strategies 6, 13, 15, 29, 31, 32, 54, 60, Portfolio 2, and Portfolio AQ123 have been removed for poor performance. EMD & YM have also been removed. We will no longer backtest these instruments. Strategy 56c180 is on the chopping block, but we’ll be adding Strategy 65 to the forward test over the coming weeks.

And this was last week’s performance:

![](images/5cabf6de-6003-48c5-87d5-f42f805933b2_218x342.png)

Over the quarter, we’ll continue to weed out poor performers in hopes of finding a few stars by year end. You can review the full results for the forward test, including **which** **instruments were used for each strategy**, by clicking on the link below:

<!-- paywall-break: everything below was behind the subscriber paywall -->

[ATS: 2023 Forward Test](../../../downloads/gsheet/ats-subscribers-mudder-report-week-14__1sUzmvMWy60-rvHbB7O2kGLKehI_vsdz0B4EK502lHOk/ATS%20Subscribers_Mudder%20Report%20%28Week%2014%29.xlsx "source: https://docs.google.com/spreadsheets/d/1sUzmvMWy60-rvHbB7O2kGLKehI_vsdz0B4EK502lHOk/edit?usp=sharing").

### Apex Interim Forward-test

In addition to tracking the forward test above, we’re also tracking a few strategies on Apex. The purpose of the backtest is to find strategies to test in the forward test. The purpose of the forward test is to find strategies to run in a live test.

For the Q2 Apex live test, we started off running **Strategy 63** on 3 contracts for all instruments except NQ. The account blew up in week 1. Clearly 3 contracts requires additional bandwidth/risk, so for the next test we:

- scaled back to **1 contract on all instruments**.
- used every instrument but **CL**.
- got out of all trades approximately **15 to 30 minutes before a big economic** **release**.

At the end of the week we were up approximately $987:

![](images/d618ea92-e24a-4c32-8f30-c403c91aa4aa_711x73.png)

For the coming week we’ll be running the same strategy, but EMD and YM will be removed from all tests. These instruments do not perform well in forward tests.

I’ll also be adding a few interim tests based on micro contracts over the next week or so.

### Housekeeping

There’s an FOMC rate announcement on Wednesday. Personally, I’ll be testing a hypothesis that Strategies 44b (20/500, TP/SL), 63 and 65 (20/500, TP/SL) perform particularly well during days of consolidation, i.e., the day/hours leading up to a major announcement. Likewise, strategies like 43, 44, 56, 56c and 65 (unlimited TP/SL) perform well when enabled approximately 15 minutes following a major announcement.

**Note: There will be no Mudder Report next week due to a system issue.** We’re going to use this as an opportunity to migrate to another vendor.

---

💬 [2 comments](comments.md)
