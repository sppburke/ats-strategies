---
title: 'Automated Trading Strategy: 39'
subtitle: Strategy 39 made $64K in the last 12 months. It has a Profit Factor of 1.52 and an annual drawdown of 3.24%
date: '2021-12-30'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-39
slug: automated-trading-strategy-39
post_id: 45483360
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '39'
wordcount: 1793
comments: 0
reactions: 0
description: Strategy 39 made $64K in the last 12 months. It has a Profit Factor of 1.52 and an annual drawdown of 3.24%
cover_image: images/f81caf90-5e9d-42b9-a99c-72640ade3a1f_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/Copy of Strategy 39.zip
  source: https://drive.google.com/file/d/14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/view?usp=share_link
---

# Automated Trading Strategy: 39

*Strategy 39 made $64K in the last 12 months. It has a Profit Factor of 1.52 and an annual drawdown of 3.24%*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-39) · 2021-12-30 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, not live data. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/ea7c06b5-8fd1-4fbb-9709-c0e557db9f6b_1026x768.png)

**Scroll to the bottom for Column Definitions*

Our next five strategies are the product of a royal hunt around the nature of **divergence strategy** and how it relates to **market structure**. The two complement each other in a way that is proving to be more reliable than when studied apart, which makes sense because divergence is a betrayal of the underlying structure. To learn more about the intersection of market structure and trade strategy, check out the following post:

> **[What Can Auction Mechanics & Market Structure Tell Us About Trade Strategy?](../../ats-research/2021-08-25-what-can-auction-mechanics-and-market/index.md)**  — Automated Trading Strategies, 2021-08-25
>
> The market is based on auction mechanics. This is why prices aren’t random. An auction is a system of buying and selling goods or services by offering them for bidding—allowing people to bid and selling to the highest bidder. The bidders compete against each other, with each subsequent bid being higher than the previous bid. Once an item is placed for …

In a nutshell, the post shows that the structure of the market is not random, but rather created through auction mechanics — this is also why we tell you not to use NinjaTrader’s simulated data feed.

From candlesticks to the Wyckoff method, the best trading strategies *(read: the ones they’re still teaching on Wall St.)* tend to revolve around market structure. Divergence theory is based on the fact that what’s true about this structure now may not be true tomorrow, or even in a few minutes, and it is the change in structure that can give you a reliable clue about where to hunt for high profit trades.

So what drives the structure of the market?

High volume or block trades drive changes in market structure. In some cases the structure will return to normal. In other cases a new structure will emerge. Again, both are driven by auction mechanics and marked by a price movement that diverges from the indicator. This is why traders use divergence as a signal that the trend or market structure is about to change. This is also a good place to look for breakouts along trend lines as a confirmation.

To be clear, a divergence is simply when the direction of the indicator diverges from the price trend.

In the next section we’ll illustrate how we used divergence theory to create Strategy 39 and explain how to recreate the strategy for yourself.

<!-- paywall-break: everything below was behind the subscriber paywall -->

## **Strategy #39 Description:**

Strategy 39 uses MACD in the extreme. That is, trades are only taken on the extremes (above **MACD 12** and below **MACD -18**). This is a good place to hunt for profitable divergence trades. These areas are illustrated in the picture below:

![](images/924a3d22-ca01-4c71-84c5-397df4afa3d5_1169x763.png)

So, we’re hunting for extremes in the land of *MACD’ville*. Specifically, we’re hunting for places to buy on an MACD cross down and places to sell on an MACD cross up.

Why are we using MACD 12 and MACD -18 to define the extremes? They provided the best results. Remember, the further out you go, the higher the probability is that you’ll find divergence trades, but there will also be fewer trades — we’re looking for a sweet spot. Ours was 405 trades, $64K net profit and a profit factor of 1.52. You can play around with this yourself to find your own.

Some of you may be put off because the MACD extremes have been optimized. While this is an optimization of sorts, it is not based on the movement of the indicator (MACD hyperparameters), but rather the space in which trades are allowed to trigger.

For Strategy 39, we found MACD 12 and MACD -18 to be the best extremes for a range 36 data series, but if you lower the data series to a range 18 data series, you will also need to reign in the extremes. As an example, instead of using MACD 12 and MACD -18, you might try using MACD 6 and MACD -9.

For entry commands, we’re entering the long/short when the MACD crosses below/above the MACD average. So we’re buying on the cross down and selling on the cross up. This may sound counterintuitive, but this is how to exploit the divergence. For exit commands, we’re exiting the long/short when the MACD crosses above/below the MACD 0 line.

This is the strategy—

**Enter Long:**

- When MACD Average is greater than 12
- When MACD crosses below MACD average

**Exit Long:**

- When MACD crosses above 0

**Enter Short:**

- When MACD Average is less than -18
- When MACD crosses above MACD average

**Exit Short:**

- When MACD crosses below 0

**Default Data Series: See [updated performance chart](../2021-08-06-strategy-descriptions/index.md).**

**No exit on close, No Stop loss or Take Profit**

Again, it might seem counterintuitive to go long when MACD crosses below the average and to go short when MACD crosses above the average, but this is how you hunt for divergence trades. Indicators tend to break with price action in the land of extremes and you can take advantage of that action by doing the opposite of what the indicator tells you to do.

**You can test the strategy by duplicating backtest results.*\

---

## **Download Strategy 39 for NinjaTrader 8 (C#): [Click Here](../../../downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/Copy%20of%20Strategy%2039.zip "source: https://drive.google.com/file/d/14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/view?usp=share_link") (G-Drive)**

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what Strategy 39 looks like in chart form. It makes on average 1.60 trades per day, and has an average net profit of $254 per day or $159 per trade.

![](images/b61148e1-ebe5-4ea1-b169-62fb78bce659_1760x681.jpg)

---

This is the cumulative profit of Strategy 39 over a 1 year period (11/1/2020 - 11/1/2021). It never falls lower than $20, but this is due to timing (when you start the strategy) more so than anything else.

![](images/a5e937ae-6632-4ed7-9e47-1c42dc7215b1_1758x395.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Based on this chart, the strategy is profitable every day of the week except Friday. In Strategy 41, we’ll look at what happens when we tell the strategy to only trade Sunday through Thursday.

![](images/532159a1-656e-4a27-a05d-4b1f6f00b8bd_2205x479.png)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day.

![](images/d04ee46c-c290-4408-bcf5-eaf7a9556ba7_1786x413.jpg)

---

Due to insights found in the [Mudder Report](../../the-mudder-report/README.md) (documentation of weekly strategy performance) we’ve decided to pay closer attention to weekly trends by adding a weekly chart like the one below. In this case, the chart gives us an idea for what a normal high or low week looks like. It shows that there were more profitable weeks than unprofitable weeks. From a trend perspective, it also shows that there was only one instance where the first week in a potential trend of profitable weeks was followed by an unprofitable week.

Based on this weekly chart, as well as the performance charts above, it looks like the best time to start Strategy 39 is the Sunday or Monday after a new profitable week. That is, you want to start the strategy after the first profitable week that occurs after an unprofitable week.

![](images/0fb3a1eb-e445-4491-9596-1e4c2a9c89d7_1763x401.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 39. We like it so much that we’ve created two other strategies around it and we’ll be introducing those as Strategy 40 and Strategy 41 shortly. You can compare the performance of all three in the performance chart at the beginning of this post.

What we found is that while Strategy 39 works well by itself, it is strengthened when we optimize / tighten the exit strategy as well. For example, instead of exiting at MACD 0, you could exit at MACD 2 or MACD -2. This is Strategy 40. We also found that eliminating the worst performing day (Friday) does not improve the strategy unless a stop loss (25 ticks) is used. This is Strategy 41.

We’ve defined the holy grail of automated trade strategy as having the following attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- **Annual return on max drawdown greater than 500%**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

At present, Strategy 39 only meets 3 out of 7 of our criteria (marked in bold print). The hunt continues…

Please let us know if you have any suggestions/comments/questions.

---

*Column Definitions:

- **Strategy** - The name of the strategy.
- **Trades** - The number of trades used in the backtest to analyze performance. Our goal is ~1,000 trades for comparison.
- **Start date**- The beginning date of the backtest.
- **End date** - The ending date of the backtest.
- **# of days** - The number of days in the strategy.
- **Drawdown** - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

  *Drawdown = single largest Drawdown*

  As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond with a loss in your original account principal.
- **Return on Max Drawdown** - We’ve added a dollar value for max drawdown along with a measure of return (return on max drawdown), which is calculated by dividing net profit by the max drawdown. In this way, max drawdown is considered the max capital investment. You can use the dollar value of max drawdown as a proxy for how much capital you need to trade the strategy. And, the higher the return on max drawdown, the better the strategy is in terms of risk/reward.
- **Percent Profitable** - This is a metric that shows the number of winning trades divided by the number total trades.
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
