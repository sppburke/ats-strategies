---
title: 'Automated Trading Strategy #26 '
subtitle: Strategy 26 made $82K in the last 12 months and has a Profit Factor of 1.58. This strategy has not been optimized.
date: '2021-08-06'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-26
slug: automated-trading-strategy-26
post_id: 39570996
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '26'
wordcount: 1056
comments: 0
reactions: 0
description: Strategy 26 made $82K in the last 12 months and has a Profit Factor of 1.58. This strategy has not been optimized.
cover_image: images/306bf655-7f03-4565-b2a0-bbdf5d5b6693_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/Copy of Strategy_26_NT8.zip
  source: https://drive.google.com/file/d/1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/view?usp=share_link
---

# Automated Trading Strategy #26 

*Strategy 26 made $82K in the last 12 months and has a Profit Factor of 1.58. This strategy has not been optimized.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-26) · 2021-08-06 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

The following is a list of all published strategies. This is not a static list — updates are made weekly. For a list of all strategies, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #26 Description:**

*Futures Contract: NQ*

Strategy #26 uses the Volume-weighted Moving Average (*VWMA*). This strategy is the third out of several strategies that evolved out of a desire to define the best pathway or condition for a strategy to work within. Put another way, the goal was to create ‘the machine’ and then define the conditional path it takes within the strategy. By doing so, we aren’t as concerned with the parameters as we are the conditions of the strategy. In this case, timing is the condition. To read more about conditional strategies, read the following post: [Research Request - Part 1: Can you create strategies that only trade during certain market conditions?](../../ats-research/2021-08-03-research-request-can-you-create-strategies/index.md)

This is the strategy—

**Enter Long**:

- When VWMA (36) crosses above VWMA (72) using 15 minute data series.

**Exit Long:**

- When VWMA (36) crosses below VWMA (72) using 30 minute or default data series.

**Enter Short:**

- When VWMA (36) crosses below VWMA (72) using 15 minute data series.

**Exit Short:**

- When VWMA (36) crosses above VWMA (72) using 30 minute or default data series.

**Data Series: 30 minute**

IMPORTANT: You will need to update the 15 min data series (NQ) at contract expiry. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**Do not exit on market close at 5pm EST**

**You can test the strategy by duplicating backtest results.*

---

This is what the strategy looks like in chart form. It makes on average .89 trades per day, and has an average net profit of $324 per day or $366 per trade:

![](images/964950f1-7c40-43a1-ae47-7465e2e5b73d_1843x930.jpg)

---

This is the cumulative profit of Strategy 26 over the year. It starts off slow, reaching a low of $6,025, but then continues to grow. Max drawdown is 12% or $33K for the year, which is pretty high for a strategy that only makes $82K for the year, but it has a higher than average profit factor and only 10 days in the red at the beginning of the strategy.

![](images/01255729-f283-41dd-b422-23d3456ec707_1760x654.jpg)

---

This is how the strategy breaks down on a day-of-week basis. It is rare that strategies perform well every day of the week. The best day to trade this strategy is Thursday, but only by degrees.

![](images/6e011102-8d47-4582-a256-1e5963d08759_1751x655.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy makes .89 trades per day on average and exits all trades at the end of the day, which is —in general—less risky, but it does tend to result in a high number of trades at the end of the session.

![](images/0587306f-4db0-49f7-bfe8-45f424b1016c_1782x695.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We are adding this strategy to our list, but we are split on a recommendation to trade. Two of us recommend it, and one of us does not. Cons are high drawdown, and less than 1 trade per day. Pros are a cumulative net profit low of $6,025, but this is highly dependent on when you start trading the strategy. It is also profitable everyday of the week, but seems to favor the end of the week.

For a list of all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy #26 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/Copy%20of%20Strategy_26_NT8.zip "source: https://drive.google.com/file/d/1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/view?usp=share_link")**

*****This strategy is available for download in Ninjatrader 8 only, but you can duplicate the strategy on most platforms based on the strategy description above*****

---

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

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
