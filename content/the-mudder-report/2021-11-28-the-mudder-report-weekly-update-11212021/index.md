---
title: 'The Mudder Report: Weekly Update 11/21/2021 - 11/26/2021'
subtitle: In total, our selection process lost -$9,810 last week.
date: '2021-11-28'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-11212021
slug: the-mudder-report-weekly-update-11212021
post_id: 44691939
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1414
comments: 0
reactions: 0
description: In total, our selection process lost -$9,810 last week.
cover_image: images/32a11516-6fbd-496c-9907-a9a90c95557f_1081x462.png
---

# The Mudder Report: Weekly Update 11/21/2021 - 11/26/2021

*In total, our selection process lost -$9,810 last week.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-11212021) · 2021-11-28 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

This is the fifth post in a new weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach along with an explanation of the reporting structure.

Just like our annual updates that happen every two months, we’re looking for consistency at a more granular level. The goal of the series is to track strategies on a weekly basis to see if we can discover how to ***select*** the holy grail of trade strategy. It is based on the premise that the holy grail of automated trade strategy may not be static magic, but more fluid like a chameleon or rather made up of multiple strategies.

Our goal in developing the Mudder Report is to aid in the development of a few working theories for the holy grail of automated trade strategy, which we believe could be any one or more of the following:

- static
- a moving target (uses multiple strategies)
- made up of multiple contracts using a static strategy
- made up of multiple contracts using multiple strategies

Our goal is **not** to predict or recommend what to trade in the following week. It’s always fun to try out new strategies on a simulated account, but if you use this weekly update to trade live, **you will get burned**.

### Weekly update analysis

Last week was another rough week for our strategies — 15% had no trades, 45% were unprofitable, and only 40% were profitable. Based on the table below from the [11/14/2021 update](../2021-11-21-the-mudder-report-weekly-update-11142021/index.md), we ran Strategies 4 and 7 last week **because they were the only two strategies that fit the profile:**

- **2+ weeks of profitability**
- High profit factor
- 2+ trades for the week

![](images/3a33667f-1c91-458a-a016-d4ccf35e7eb3_711x119.png)

Both Strategies 4 and 7 had been profitable for the prior 4 weeks and had a high profit factor. The trend was either going to continue or take an abrupt turn.

We also decided to run the reverse of Strategies 1, 2, 9, 11, and 15 because they had multiple weeks of unprofitable trades. Strategies 1 and 2 were unprofitable for 7 weeks in a row.

What happened?

**Last week was the week of the ‘trend reversal’.** Strategy 4 had a hard reversal while 7 continued to trend profitable. All strategies that we ran using a reversal strategy changed trends except for Strategy 11.

![](images/ad3d38aa-ec4c-44e8-9aec-25784eb515a3_227x174.png)

**In total, we were down -$4,790 this week if we just look at Strategies 4 and 7; and, -$9,810 if we include reversal strategies.**

We started this series in the week beginning 10/24/2021. So far we’ve been profitable every week except last week based on the selection process outlined above. Here’s a quick overview of where we are so far:

![](images/ce5d291e-a5f6-40f2-8675-d546b3a232d6_153x121.png)

Last week was our first negative week. It was also Thanksgiving week so markets were trading on lower volume. What could we have done to prevent this from happening? How can we use what we’ve learned to ***refine the selection process*** and which strategies should we select next week?

The table below provides an updated weekly chart for 11/21/2021 - 11/26/2021 and an overview of our actions for next week.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategies with the following attributes are marked in green:

- **2+ weeks of profitable weeks.**
- 2+ trades for the week

Strategies with the following attributes are marked in red:

- **2+ weeks of unprofitable weeks.**
- 2+ trades for the week

![](images/32a11516-6fbd-496c-9907-a9a90c95557f_1081x462.png)

**Going forward we’re only looking at weekly backtest results for strategies with more than 200 trades annually because they rarely meet the requirement for 2+ trades per week*. *We will continue to track them every two months, but not on a weekly basis.**

**Based on the weekly update and the table below, we are running Strategy 7 and the reverse of Strategy 8 next week.**  Both have been profitable/unprofitable for at least 3 weeks in a row.

![](images/21c6ba0a-f91a-4b44-9692-f3c2886e167d_731x117.png)

Based on our results this week, there is an argument to be made that backtest data coming off of thin markets might not be reliable, but we’ll have to wait until next week to see if it has any merit.

### Summary

Our goal is to see if we can create the holy grail of trade strategy via **strategy selection** rather than static magic. It will take some time to develop a theory about how this selection process might work. We knew last week was going to be a thin trading week. Many traders don’t even trade during the Thanksgiving week for this very reason. As we said, if we were trading live, we wouldn’t have traded last week, but we also wanted to see how our selection process held up in thin markets (decrease in volume) and on the whole it didn’t do so well. What can we learn from this: **don’t trade strategies on big holiday weeks or weeks that traditionally have thin volume due to holidays.**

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

---

**Backtest Settings**

If you’re trying to duplicate weekly backtest results and your backtest starts on the first day of the backtest, i.e., 11/7/2021, you need to change the bars required to trade to 1 instead of 20. If you don't do this, the backtest won't start looking for trades until 20 bars in.  As a result, you will miss trades. We generally backtest on more than 1 week to avoid any issues here.

![](images/158b2955-b0b4-4dcb-ace2-5f81a9550607_335x243.png)

You also want to set the Order Fill Resolution to High, based on 'ticks' not 'minutes'. The more granular the better. *Strategies with more than one data series embedded in the strategy will only allow you to backtest on Standard order fill resolution, but we've made up for this within the strategy itself so it doesn’t need to be set manually.*
