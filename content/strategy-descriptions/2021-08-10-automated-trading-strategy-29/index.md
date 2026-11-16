---
title: 'Automated Trading Strategy #29'
subtitle: 'Strategy 29 made $105K in the last 12 months, makes $280 per trade and has a Profit Factor of 1.38. '
date: '2021-08-10'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-29
slug: automated-trading-strategy-29
post_id: 39830208
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '29'
wordcount: 1008
comments: 0
reactions: 0
description: Strategy 29 made $105K in the last 12 months, makes $280 per trade and has a Profit Factor of 1.38.
cover_image: images/31523ea6-413d-445f-9511-da0152cc0636_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/Copy of Strategy_29_NT8.zip
  source: https://drive.google.com/file/d/166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/view?usp=share_link
---

# Automated Trading Strategy #29

*Strategy 29 made $105K in the last 12 months, makes $280 per trade and has a Profit Factor of 1.38.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-29) · 2021-08-10 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

The following is a list of all published strategies. This is not a static list — updates are made weekly. For a link to all strategies, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #29 Description:**

*Futures Contract: NQ*

Strategy #29 may seem similar to Strategy #28, but it is not. Pay particular attention to the two “enter longs” and “enter shorts”. You will get different results if you use “exit long” or “exit short”. This strategy also uses two sets of parameters — one is longer than the other. All data is based on 15 minute data, but orders are executed on a 30 minute chart. This strategy is the fifth to evolve out of our conditional strategies segment. To read more about conditional strategies, read the following post: [Research Request - Part 1: Can you create strategies that only trade during certain market conditions?](../../ats-research/2021-08-03-research-request-can-you-create-strategies/index.md)

This is the strategy—

**Enter Long**:

- When VWMA (36) crosses above VWMA (72) using 15 minute data series.

**Enter Short:**

- When VWMA (18) crosses below VWMA (36) using the default data series.

**Enter Short:**

- When VWMA (36) crosses below VWMA (72) using 15 minute data series.

**Enter Long:**

- When VWMA (18) crosses above VWMA (36) using the default data series.

**Data Series: 30 minute**

IMPORTANT: You will need to update the 15 min data series (NQ) at contract expiry. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**Do not exit on market close at 5pm EST**

IMPORTANT: You will need to update the 15 min data series (NQ) at contract expiry. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**You can test the strategy by duplicating backtest results.*

---

This is what the strategy looks like in chart form. It makes on average 1.50 trades per day, and has an average net profit of $419 per day or $280 per trade:

![](images/ec7c4540-f5f4-4ae6-a466-1f52e7ce8ee4_1763x794.jpg)

---

This is the cumulative profit of Strategy 29 over the year. It starts off great, but then takes a dip, reaching a cumulative low of $3,190, but then continues to grow. The overall progression is choppy, which is a concern. Max drawdown is very high at 17.48% or $46K.

![](images/065e45bc-7b5d-4d21-a949-a72ed6a9ca86_2200x680.jpg)

---

This is how the strategy breaks down on a day-of-week basis. It is rare that strategies perform well every day of the week.

![](images/034bf2a7-f482-40e3-bb83-92f468a7d56d_2216x712.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day, but a large percentage of profitable trades occurs in the 10pm hour (EST).

![](images/c8751c3c-e7d1-4825-a729-9a2ce4d3d9ce_2211x709.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy because of its profitability, but it also has a high drawdown, which plays out in the profit factor (1.38). We’re looking for a strategy that has both high profitability and low drawdown. We would also like a strategy that makes more than 378 trades per year.

For a list of all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy #29 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/Copy%20of%20Strategy_29_NT8.zip "source: https://drive.google.com/file/d/166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/view?usp=share_link")**

*****This strategy is available for download in Ninjatrader 8 only, but you can duplicate the strategy on all platforms based on the strategy description above*****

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
