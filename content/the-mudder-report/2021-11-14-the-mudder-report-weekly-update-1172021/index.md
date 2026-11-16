---
title: 'The Mudder Report: Weekly Update 11/7/2021 - 11/12/2021'
subtitle: In total, our predictions made $7,895 last week.
date: '2021-11-14'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-1172021
slug: the-mudder-report-weekly-update-1172021
post_id: 44033831
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1189
comments: 0
reactions: 0
description: In total, our predictions made $7,895 last week.
cover_image: images/4f8c0cd8-fe40-47b4-90c5-6875cd2a2488_1007x741.png
---

# The Mudder Report: Weekly Update 11/7/2021 - 11/12/2021

*In total, our predictions made $7,895 last week.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-1172021) · 2021-11-14 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

This is the third post in a new weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach along with an explanation of the reporting structure.

Just like our annual updates that happen every two months, we’re looking for consistency at a more granular level. The goal of the series is to track strategies on a weekly basis to see if we can discover how to ***select*** the holy grail of trade strategy. It is based on the premise that the holy grail of automated trade strategy may not be static, but fluid or rather made up of multiple strategies. Our goal in developing the Mudder Report is to aid in the development of a few working theories for the holy grail of automated trade strategy, which we believe could be any one or more of the following:

- static
- a moving target (uses multiple strategies)
- made up of multiple contracts using a static strategy
- made up of multiple contracts using multiple strategies.

Our goal is **not** to predict or recommend what to trade in the following week. It’s always fun to try your luck on a simulated account, but if you use the weekly update to trade live, **you will get burned**.

### Weekly update analysis

Last week was a rough week for our strategies — 35% had no trades, 35% were unprofitable, and only 24% were profitable. Based on the table below from the [10/31/2021 update](../2021-11-09-weekly-update-10312021-11052021/index.md), we ran strategies 4, 6, 7 and 8 last week.

![](images/8f550056-74e3-43ea-b602-33261fed3820_682x117.png)

We got the following results:

![](images/a771b03c-2a3f-44cf-82d2-2b0ea97eb484_225x104.png)

**In total, our predictions made $7.9K last week, down from $23K in the prior week.** Strategies 6 and 8 both had a bad week, but Strategies 4 and 7 made up for that. What this shows us, at least for now, is that the holy grail of trade strategy could be a moving target that toggles back and forth between several strategies. Perhaps the holy grail of trade strategy is a portfolio of strategies that changes from week to week **based on observable short-term trends**.

The table below provides an updated weekly chart for 11/7/2021 - 11/12/2021 and an overview of our actions for next week.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/4f8c0cd8-fe40-47b4-90c5-6875cd2a2488_1007x741.png)

**For an overview of column descriptions/explanations scroll to the bottom.**

**Based on the weekly update and the table below, we are running Strategies 4 and 7 this week**. Both have been profitable for the last 3 weeks. [Strategy 4](../../newsletter/2021-01-14-automated-trading-strategy-4/index.md) had a profit factor of 2.55 last week, while [Strategy 7](../../strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md) had a profit factor of 7.40.

![](images/68c158e1-a20b-4b59-83d8-ac5c20108de4_678x120.png)

### Summary

Our goal is to see if we can create the holy grail of trade strategy via **strategy selection** rather than static mechanics. It will take some time to develop a theory about how this selection process might work. That said, we continue to be on the hunt for the ‘static’ holy grail of automated trade strategy as well. In truth, the latter is preferred because it requires less work, but the former may be more in line with the psychology of the market. At the very least, a weekly update gives us the ability to see how strategies are performing from week to week.

If you’re trying to duplicate weekly backtest results and your backtest starts on the first day of the backtest, i.e., 11/7/2021, you need to change the bars required to trade to 1 instead of 20. If you don't do this, the backtest won't start looking for trades until 20 bars in.  As a result, you will miss trades. We generally backtest on more than 1 week to avoid any issues here.

![](images/158b2955-b0b4-4dcb-ace2-5f81a9550607_335x243.png)

You also want to set the Order Fill Resolution to High, based on 'ticks' not 'minutes'. The more granular the better. *Strategies with more than one data series embedded in the strategy will only allow you to backtest on Standard order fill resolution, but we've made up for this within the strategy itself so it doesn’t need to be set manually.*

If you have any comments/questions/requests, feel free to contact us directly at automatedtradingstrategies@substack.com.

Trade well

---

Column Descriptions/Explanations

- The first column is the strategy.

- The second column is the # of weeks the strategy has been profitable or unprofitable using the following notation (profitable / unprofitable). For example, if a strategy has been unprofitable for the last two weeks it would read 0 / 2. Likewise, If a strategy has been profitable over the last two weeks it would read 2 / 0. This is our way of monitoring how many weeks in a row the strategy has been profitable or unprofitable. It is important to note that there *is* value in finding a strategy that is consistently unprofitable as well. We can easily turn a consistently unprofitable strategy into a consistently profitable strategy just by reversing the order command.
- The third column tells you how many trades were made in the week. Some strategies made hundreds of trades, while others made no trades at all.
- The fourth column is a new column we added in week 2 (11/1). Profit per trade gives us some insight on the impact of trade volume on profitability.
- The fifth column tells us what the net profitability of the strategy is. Some strategies have a negative net profit while others have a positive net profit.
- The sixth column is calculated by taking the net difference of column five and six, gross profit and gross loss, respectively. This column gives a little more insight into the reinvestment rate on the strategy as well. For example, a strategy might make $1,000 in one week, but also require a gross loss of -$50K and a gross profit of $51K to achieve that profitability. This a strategy with a low profit factor. We usually only show the profit factor, but we felt like it was important to show the actual dollar amounts for this report.
- The last column is profit factor. Profit factor is calculated by dividing gross profit by gross loss. The higher the profit factor, the lower the reinvestment rate is and the better the strategy. If a strategy has a profit factor of 1.10, it means that the ratio of gross profit to loss is 1.10. In other words, the strategy made 1.10 times more money than it lost during the period.

- All strategies marked in yellow have been optimized, which is to say they will likely have inconsistent results, but we have included them in the table for good measure.

- All strategies marked in green have shown a favorable trend over the past 2+ weeks.
