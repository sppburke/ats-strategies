---
title: 'The Mudder Report 3.0: 5/14/23 - 5/19/23'
subtitle: Forward test fail--the need for redundancy, Apex live test up $5K, testing high win rate template...
date: '2023-05-22'
updated: '2023-05-22'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-51423-51923
slug: the-mudder-report-30-51423-51923
post_id: 122887608
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 654
comments: 0
reactions: 0
description: Forward test fail--the need for redundancy, Apex live test up $5K, testing high win rate template...
cover_image: images/photo-1631448829489-6228f21df74c-4ddade16e3.jpg
---

# The Mudder Report 3.0: 5/14/23 - 5/19/23

*Forward test fail--the need for redundancy, Apex live test up $5K, testing high win rate template...*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-51423-51923) · 2023-05-22 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

![a group of people riding horses down a dirt track](images/photo-1631448829489-6228f21df74c-4ddade16e3.jpg)

*Photo by [Alexander](https://unsplash.com/@blgnlife) on [Unsplash](https://unsplash.com)*

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

First, I want to say welcome to all newcomers in the ATS hunt. If you have any questions, please comment below or respond to this email directly. You can also contact me by email at: AutomatedTradingStrategies@protonmail.com

The goal of the Mudder Report is to provide weekly tracking of some of our best backtested strategies **based on real-time trade data**. In other words, these are *supposed to be* the results of the **forward test**. Unfortunately, we had an issue with the trade performance report and I can’t verify forward test results for last week. I had hoped the issue would resolve itself by morning, but that was not the case. I believe this highlights the need for an overlooked administrative redundancy in the virtual portfolio—you need to set up a backup routine to **record trade performance (**in a live portfolio the broker performs this function).

We’ve set up an automated email for daily trade performance reports with the forward test portfolio. That email goes to an email address **dedicated to EOD trade performance reports.** We’ve done this to 1) verify that the daily trade performance report is working properly 2) maintain a daily record of trade performance in case the database becomes corrupted. This administrative update has also been recorded in the following living post:

> **[How To Set Up & Manage Automated Trading Strategies On A Virtual Server With NT8](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md)** — Automated Trading Strategies, 2022-10-26
>
> One thing that differentiates our hunt from the others is that we’re testing many of our strategies using live data. The account is simulated, but the data is live. We’ve set this up on a virtual server and we’re currently in our sixth week of tracking the weekly performance of some of our best strategies and portfolios. You can read more about our real…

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

And, this is where we are after 13 days of trading:

![](images/7e708cf9-95ef-4f1e-80af-c8262e60a29f_1591x171.png)

The worst part about Strategy 63 is the implementation. This is the case with all “high win-rate” strategies in NT8. We’re in the process of creating/testing a template that should make implementation much easier. It should also help to perform optimizations based on day-of-week and time-of-day considerations, which should make the hunt for higher win rates easier as well. It also includes the ability to scale (from 1 to 5 contracts) based on net income. I’ll be publishing this template on June 15.

### Housekeeping

It’s earnings season, so expect additional price action. FOMC minutes drop on Wednesday. Needless to say, I’ll be trading this week.

Starting in June, I will only publish the Mudder Report every other week instead of every week. If this is an issue, please let me know.
