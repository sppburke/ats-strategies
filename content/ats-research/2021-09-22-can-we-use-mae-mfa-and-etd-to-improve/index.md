---
title: Can We Use MAE, MFE & ETD To Improve Strategy Performance? (Part 2)
date: '2021-09-22'
updated: '2021-09-22'
url: https://automatedtradingstrategies.substack.com/p/can-we-use-mae-mfa-and-etd-to-improve
slug: can-we-use-mae-mfa-and-etd-to-improve
post_id: 41630616
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 870
comments: 0
reactions: 0
description: This is a continuation of a previous post/research question where we looked at the trade statistics MAE, MFE and ETD to see if they could help us to find the holy grail of trade strategy. After defining each metric (see the picture below), we applied a logic to how we would use each one in the application of trade orders.
cover_image: images/3f861423-048d-4049-9534-6dfee982cdd9_1896x848.jpg
---

# Can We Use MAE, MFE & ETD To Improve Strategy Performance? (Part 2)

> [Original post](https://automatedtradingstrategies.substack.com/p/can-we-use-mae-mfa-and-etd-to-improve) · 2021-09-22 · ATS Research · paid subscribers

This is a continuation of a [previous post/research question](../2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md) where we looked at the trade statistics MAE, MFE and ETD to see if they could help us to find the holy grail of trade strategy. After defining each metric (see the picture below), we applied a logic to how we would use each one in the application of trade orders.

![](images/3f861423-048d-4049-9534-6dfee982cdd9_1896x848.jpg)

The first step in the logic was to find strategies with the highest run up statistic (MFE). Then we want to extend the run-up by:

1. reducing the loss on the first pullback (MAE), and
2. reducing the loss on the last pullback from the trade’s high (ETD).

In other words, **we wanted to increase the run-up, by decreasing the impact of pullbacks.**

### MAE, MFE, ETD Portfolio Statistics

The chart below provides the MAE, MFE and ETD for all of our unoptimized strategies (last three columns). Strategies are organized from lowest to highest according to the number of trades in each strategy. In general, the strategies with the lowest number of trades have the highest MAE, MFE and ETD.

*(click on the picture to enlarge)*

![](images/37f1dcf2-6234-4fa0-abe6-e94b0d1ee213_1666x589.jpg)

Again, we’re looking for the top 3 strategies with the highest MFE. Then we’re going to try to extend the MFE by adding a limit order on entry command and a take profit on exit command.

The top 3 strategies with the highest MFE are:

- [Strategies 25](../../strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md),
- [Strategy 30](../../strategy-descriptions/2021-08-27-automated-trading-strategy-30-subscribers/index.md); and,
- [Strategy 24](../../strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md).

All of these strategies have less than 1,000 trades for the year. The top three strategies with more than 1,000 trades are:

- [Strategies 2](../../strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md),
- [Strategy 8](../../strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md); and,
- [Strategy 11](../../strategy-descriptions/2021-05-20-automated-trading-strategy-11/index.md).

So we looked at those as well.

After several iterations on several variations, only Strategy 30 produced improved results. We believe this is because it is the only strategy on our list of six that did not have a dependent entry and exit signal. That is, the entry signal was decoupled from the exit signal by the data series.

This is the strategy:

**Enter Long**:

- When VWMA (45) crosses above VWMA (90) using 5 minute data series or default data.
- EMA (365) is less than EMA (180) using 5 minute data series or default data.

**Exit Long:**

- When VWMA (40) crosses below VWMA (90) using 5 minute data series or default data
- EMA (365) is less than EMA (180) using 15 minute data series

**Enter Short:**

- When VWMA (40) crosses below VWMA (90) using 5 minute data series or default data.
- EMA (365) is greater than EMA (180) using 15 minute data series.

**Exit Short:**

- When VWMA (45) crosses above VWMA (90) using 5 minute or default data or default data.series.
- EMA (365) is greater than EMA (180) using 5 minute data series or default data.

Strategy 30 has the following MAE, MFE, ETD statistics:

**MAE = .52%**

**MFE = .90%**

**ETD = .71%**

After running simulations on the impact of stops, limits, and take profit orders. The only change that produced a better result was with the use of a **limit order to buy/sell at the close of the previous bar**. And, it should be noted that when we applied the limit order to exit orders, it had an undesirable effect. So, the only change that had the desired impact of lowering average MAE and ETD, while increasing average MFE, was adding a limit order to *entry orders.*

These are the updated stats:

**MAE = .49%**

**MFE = .95%**

**ETD = .69%**

The change also increased the profit factor and net income, while lowering the drawdown. It also slightly decreased the number of trades, which is a concern. It is our experience that strategies with less than 500 trades annually have inconsistent results. We will continue to monitor this strategy to see if results are consistent over time. We are in the process of testing this strategy out, and will publish it shortly as Strategy 36. Meanwhile, you can view and compare its performance statistics in the chart below:

*(click on chart to enlarge)*

![](images/008cfd7f-a413-4f83-ad4d-3cb431be68cc_1201x674.png)

For links to all strategy descriptions, click [here.](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) Only 32 strategies have been published. We will be publishing strategies 33 - 36 over the next few weeks.

### Key Takeaways & Next Steps

On the whole, we aren’t excited about these results. We expected a larger improvement across the board. Again, most of our strategies are connected by the use of one indicator and the entry signal usually doubles as an exit signal. It is our belief that this makes trade orders ineffective by throwing off the flow of the strategy.

Going forward, we will continue to apply the use of **a limit order with a limit price set to the close for the previous bar** to see if it can boost strategy performance, especially for strategies with high MAEs.

Perhaps a better way to use MFE, MAE and ETD statistics is by decoupling strategies and then rebuilding. In other words, instead of placing constraints on strategies based on MAE, MFE and ETD stats, we can Frankenstein the best of our strategies together by taking the strategy with the best entry (lowest MAE), best exit (lowest ETD) and highest average run-up (MFE). We will publish a follow-up post on this within the next three weeks.

Please let us know if you have any questions.
