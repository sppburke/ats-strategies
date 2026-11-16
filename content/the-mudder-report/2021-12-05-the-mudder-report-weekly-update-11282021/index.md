---
title: 'The Mudder Report: Weekly Update 11/28/2021 - 12/03/2021'
subtitle: Our selection process made $9,060 last week. In total, we’ve made $34,895.
date: '2021-12-05'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-11282021
slug: the-mudder-report-weekly-update-11282021
post_id: 45023128
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 882
comments: 0
reactions: 0
description: Our selection process made $9,060 last week. In total, we’ve made $34,895.
cover_image: images/11022942-ba2c-41a8-9894-4018503cffc1_1406x591.png
---

# The Mudder Report: Weekly Update 11/28/2021 - 12/03/2021

*Our selection process made $9,060 last week. In total, we’ve made $34,895.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-11282021) · 2021-12-05 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

This is the 6th post in a new weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach along with an explanation of the reporting structure.

Just like our annual updates that happen every two months, we’re looking for consistency at a more granular level. The goal of the series is two fold:

- to compare against annual statistics
- to develop a rubric for a ***strategy selection process***

The latter is based on the premise that the holy grail of automated trade strategy may not be static, but more fluid like a chameleon or rather made up of multiple strategies.

### Weekly update analysis

Last week was a good week for our strategies — 14% had no trades, 23% were unprofitable, and 55% were profitable. Keep in mind that we’re only running strategies with more than 300 trades annually for the weekly analysis (22 strategies).

Based on the table below from the [11/21/2021 update](../2021-11-28-the-mudder-report-weekly-update-11212021/index.md), we ran Strategy 7 last week **because it was the only strategy that fit the selection criteria:**

- **2+ weeks of positive profitability**
- High profit factor
- 2+ trades for the week

We also traded the reverse of Strategy 8 because it had:

- **2+ weeks of**  ***negative*** **profitability**
- Low profit factor
- 2+ trades for the week

What happened?

![](images/8e7ea7f0-0d21-4fe0-839e-0b97dcd17392_284x84.png)

**Together, our selection made $9,060 last week.**

Where does this leave us?

**In total, we’ve made $34,895 based on our selection process.** We started this series in the week beginning 10/24/2021. So far we’ve been profitable every week except for Thanksgiving week, which is traditionally a bad week to trade due to low volume/thin markets, but we wanted to see how our selection process played out. *Going forward, we will not be trading any strategies on major holiday weeks.* Here’s a quick overview of where we are so far:

![](images/03dbdbf0-a566-457c-9b4c-c5289cc9bbcc_184x185.png)

The table below provides an updated weekly chart for 11/28/2021 - 12/03/2021 and an overview of our actions for next week.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategies with the following attributes are marked in green:

- **2+ weeks of profitable weeks.**
- 2+ trades for the week

Strategies with the following attributes are marked in red:

- **2+ weeks of unprofitable weeks.**
- 2+ trades for the week

We’ve also highlighted those strategies with a high/low profit factor.

![](images/11022942-ba2c-41a8-9894-4018503cffc1_1406x591.png)

**Based on the weekly update above we are running Strategies 3, 10, 14, and 15.** All four have been profitable for the last 2+ weeks ***and*** had a high profit factor last week.

You will notice that Strategy 7 is on its sixth week of profitability, but the profit factor is low at 1.10. So even though it’s showing a trend, we’re not going to run it this week.

We’ll also be running Strategy 8 in reverse next week. Strategy 8 is on its fourth unprofitable week and has a low profit factor at .79.

We’ve also added a max drawdown column to the weekly update. This will give us an idea of how low the account value went for the week. It will also give us another way to measure consistency by comparing annual drawdown statistics with weekly statistics. We were particularly impressed by Strategy 10 and 15.

- Strategy 10 had a high profit factor of 1.21, a net profit of $10,595 and a drawdown of only $3,995.
- Strategy 15 had a high profit factor and a max drawdown of only -$2,845.

### Summary

Last week was a good week. In addition to providing insights into how our strategies trade at the weekly level, our goal with the Mudder Report is to see if we can create the holy grail of trade strategy via **strategy selection** rather than static criteria. It will take some time to develop a theory about how this selection process might work, but we’re on the hunt. Please let us know if you have any questions/suggestions.

---

**Backtest Settings**

If you’re trying to duplicate weekly backtest results and your backtest starts on the first day of the backtest, i.e., 11/7/2021, you need to change the bars required to trade to 1 instead of 20. If you don't do this, the backtest won't start looking for trades until 20 bars in.  As a result, you will miss trades. We generally backtest on more than 1 week to avoid any issues here.

![](images/158b2955-b0b4-4dcb-ace2-5f81a9550607_335x243.png)

You also want to set the Order Fill Resolution to High, based on 'ticks' not 'minutes'. The more granular the better. *Strategies with more than one data series embedded in the strategy will only allow you to backtest on Standard order fill resolution, but we've made up for this within the strategy itself so it doesn’t need to be set manually.*
