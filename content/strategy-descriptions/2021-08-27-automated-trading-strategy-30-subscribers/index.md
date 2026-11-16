---
title: 'Automated Trading Strategy #30 '
subtitle: 'Strategy 30 made $91K in the last 12 months, makes $541 per trade and has a Profit Factor of 1.89. '
date: '2021-08-27'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-30-subscribers
slug: automated-trading-strategy-30-subscribers
post_id: 40566544
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '30'
wordcount: 969
comments: 0
reactions: 0
description: Strategy 30 made $91K in the last 12 months, makes $541 per trade and has a Profit Factor of 1.89.
cover_image: images/81628a7e-4a65-4ef2-a7c2-cd2e85616c77_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/Copy of Strategy_30_NT8.zip
  source: https://drive.google.com/file/d/16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/view?usp=share_link
---

# Automated Trading Strategy #30 

*Strategy 30 made $91K in the last 12 months, makes $541 per trade and has a Profit Factor of 1.89.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-30-subscribers) · 2021-08-27 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #30 Description:**

*Futures Contract: NQ*

Strategy #30 builds on #29. We know that the VWMA cross is powerful, but what if we increase the number of trades, extend the profit target and place a conditional on the trade by limiting it to trade only when EMA 365 is trading above or below EMA 180.

This is the strategy—

**Enter Long**:

- When VWMA (45) crosses above VWMA (90) using the default data series
- EMA (365) is less than EMA (180) using the default data

**Exit Long:**

- When VWMA (40) crosses below VWMA (90) using the default data series
- EMA (365) is less than EMA (180) using 15 minute data series

**Enter Short:**

- When VWMA (40) crosses below VWMA (90) using the default data series.
- EMA (365) is greater than EMA (180) using 15 minute data series

**Exit Short:**

- When VWMA (45) crosses above VWMA (90) using the default data series
- EMA (365) is greater than EMA (180) using the default data series

**Data Series: 5 minute**

**Do not exit on market close at 5pm EST**

IMPORTANT: You will need to update the 15 min data series (NQ) at contract expiry. This is only for the Exit Long and Enter Short commands. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**You can test the strategy by duplicating backtest results.*

---

## **Download Strategy #30 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/Copy%20of%20Strategy_30_NT8.zip "source: https://drive.google.com/file/d/16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/view?usp=share_link")**

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what the strategy looks like in chart form. It makes on average .67 trades per day, and has an average net profit of $265 per day or $541 per trade:

![](images/e0346e76-9386-44fd-8f77-63362fcff718_1747x702.jpg)

---

This is the cumulative profit of Strategy 30 over a 1 year period. It starts off great, but then takes a dip, reaching a cumulative low of $6,625, but then continues to grow. Max drawdown is therefore much lower than Strategy #29 at 6.57% or $14K, rather than 17.48% or $46K.

![](images/6d3c4dc4-8421-4a2c-9f04-4d2fd7bc89df_2175x713.jpg)

---

This is how the strategy breaks down on a day-of-week basis. It is rare that strategies perform well every day of the week. Average time of each trade in the market is 1.06 days, so you might want to stop all trades after the last trade on Wednesday and start back up on Thursday afternoon at 6pm (EST).

![](images/0173e28f-b65e-4051-b370-7a37a3ff6d0c_2194x721.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day, but has a large number of trades in the 2am hour (EST).

![](images/51cd8176-e9e4-4ef3-b139-87dfa8c38cf0_2193x721.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy because of its high profitability and low drawdown. It boasts one of the highest profit factors to date, but only makes 169 trades in the year. We’re looking for a strategy that has high profitability, low drawdown **and** makes at least 500 trades per year. The hunt continues.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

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
