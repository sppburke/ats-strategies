---
title: 'The Mudder Report: Weekly Update 12/12/2021 - 12/17/2021'
subtitle: Our selection process lost $5,325 last week. In total, we’ve made $11,575.
date: '2021-12-20'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-12122021
slug: the-mudder-report-weekly-update-12122021
post_id: 45726849
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 942
comments: 2
reactions: 0
description: Our selection process lost $5,325 last week. In total, we’ve made $11,575.
cover_image: images/fecd7644-3efd-4c2e-a8ce-d4824a1535a6_1559x653.png
---

# The Mudder Report: Weekly Update 12/12/2021 - 12/17/2021

*Our selection process lost $5,325 last week. In total, we’ve made $11,575.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-12122021) · 2021-12-20 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

This is the 8th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach along with an explanation of the reporting structure.

Just like our annual backtest updates that happen every two months, we’re looking for consistency, but at a more granular level. The goal of the series is two fold:

- to compare against annual statistics
- to develop a rubric for a ***strategy selection process***

The latter is based on the premise that the holy grail of automated trade strategy may not be static, but more fluid like a chameleon or rather made up of multiple strategies.

### Weekly update analysis

Last week was a great week for our strategies — 14% had no trades, 23% were unprofitable, and a whopping 63% were profitable. In total, strategies made $198K and had an average profit factor of 1.31.

Based on the table below from the [12/05/2021 Mudder Report](../2021-12-12-the-mudder-report-weekly-update-11282021-1a0/index.md), we ran Strategies 4 and 31 last week **because they were the only strategies that fit the** ***new*** **selection criteria:**

- 2+ weeks of positive profitability
- Profit factor greater than 1.40.
- 2+ trades for the week
- Drawdown less than $5K

What happened?

![](images/5bc9d686-4e03-46a9-9953-fa7e9f2f8175_302x91.png)

We got hit in the gut — again. The blow was made even worse because it happened on a week when most of our strategies were profitable. Clearly, we need to rethink.

### Where does this leave us?

We started this series in the week beginning 10/24/2021. **In total, we’ve made $11,575 based on our selection process.** Here’s a quick overview of where we are so far:

![](images/edca5822-a5f8-4714-b5c9-a9d252a95f1d_202x242.png)

So, we’re not in the hole, but we’ve had two bad weeks in a row. And, this happened after tightening our *criteria for selection* last week. In addition to a 2+ weeks of profitability, we set a minimum on the profit factor of 1.40 and a maximum on drawdown of $5K. **This led to a selection of two of the only strategies that weren’t profitable last week.** These things happen, but now what? We need to answer a few questions:

- What if we didn’t change the criteria last week?
- What if we only made a selection based on the number of profitable weeks?
- What if we only made a selection based on profit factor?
- What if we focused on the direction or strength of the trend (increasing or decreasing) instead of just the number of profitable weeks or the profit factor?
- Are certain weeks (last trading week in December) inherently better or worse for all strategies?

I know that last one sounds far fetched, but we’re knocking on every door.

The following two weeks are holiday weeks, so we won’t be trading. Instead we’re going to answer the questions above. The goal is to find an optimal selection process for the last 8 weeks. \

### 12/12/2021 - 12/17/2021 Update

The table below provides an updated weekly chart for 12/12/2021 - 12/17/2021 and an overview of our actions for next week.

Strategies with the following attributes are marked in green:

- **2+ profitable weeks**
- 2+ trades for the week

Strategies with the following attributes are marked in red:

- **2+ unprofitable weeks**
- 2+ trades for the weeks

We’ve also highlighted those strategies with a high/low profit factor.

![](images/fecd7644-3efd-4c2e-a8ce-d4824a1535a6_1559x653.png)

We won’t be running any strategies this week. Instead, we’re going to focus on optimizing the selection process for the last 8 weeks.

### Summary

Last week was a good week for our strategies, but a bad week for our selection process. We’re up $11,575 over the last 8 weeks, but that’s not much given the drawdown risk involved. So, instead of trading, we’re going to take the next two weeks to study the process. I’ll report out our findings in lieu of the traditional Mudder Report.

In addition to providing insights into how our strategies trade at the weekly level, our goal with the Mudder Report is to see if we can create the holy grail of trade strategy via **strategy selection** rather than static criteria. It will take some time to develop a theory about how this selection process might work, but we’re on the hunt. Please let us know if you have any questions/suggestions.

---

**Backtest Settings**

If you’re trying to duplicate weekly backtest results and your backtest starts on the first day of the backtest, i.e., 11/7/2021, you need to change the bars required to trade to 1 instead of 20. If you don't do this, the backtest won't start looking for trades until 20 bars in.  As a result, you will miss trades. We generally backtest on more than 1 week to avoid any issues here.

![](images/158b2955-b0b4-4dcb-ace2-5f81a9550607_335x243.png)

You also want to set the Order Fill Resolution to High, based on 'ticks' not 'minutes'. The more granular the better. *Strategies with more than one data series embedded in the strategy will only allow you to backtest on Standard order fill resolution, but we've made up for this within the strategy itself so it doesn’t need to be set manually.*

---

💬 [2 comments](comments.md)
