---
title: 'Automated Trading Strategy #31 '
subtitle: 'Strategy 31 made $120K in the last 12 months, makes $233 per trade and has a Profit Factor of 1.52. '
date: '2021-09-07'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-31-subscribers
slug: automated-trading-strategy-31-subscribers
post_id: 40889492
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '31'
wordcount: 906
comments: 1
reactions: 0
description: Strategy 31 made $120K in the last 12 months, makes $233 per trade and has a Profit Factor of 1.52.
cover_image: images/f95b995e-433e-49a3-90cd-0fa443935027_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/Copy of Strategy_31_NT8.zip
  source: https://drive.google.com/file/d/1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/view?usp=share_link
---

# Automated Trading Strategy #31 

*Strategy 31 made $120K in the last 12 months, makes $233 per trade and has a Profit Factor of 1.52.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-31-subscribers) · 2021-09-07 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #31 Description:**

*Futures Contract: NQ*

Strategy #31 uses volume as the conditional. It takes [Strategy 8](../2021-01-14-automated-trading-strategy-8/index.md) and adds a volume conditional that only allows the strategy to enter a trade if the volume on the current bar is less than 100% of the volume of the previous bar. It produced a profit factor of 1.52 and a net profit of $120K for the year.

This is the strategy—

**Enter Long**:

- When Linear Regression (Period 14) crosses above VWMA (Period 14) — the lookback period is 1.
- Volume is 100% less than it was 1 period ago (volume contraction)

**Exit Long:**

- When Linear Regression (Period 14) crosses below VWMA (Period 14) — the lookback period is 1.

**Enter Short:**

- When Linear Regression (Period 14) crosses below VWMA (Period 14) — the lookback period is 1.
- Volume is 100% less than it was 1 period ago (volume contraction)

**Exit Short:**

- When Linear Regression (Period 14) crosses above VWMA (Period 14) — the lookback period is 1.

**Data Series: see the most recent [performance chart](../2021-08-06-strategy-descriptions/index.md)**

**Exit on market close at 5pm EST**

**You can test the strategy by duplicating backtest results.*

---

## **Download Strategy #31 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/Copy%20of%20Strategy_31_NT8.zip "source: https://drive.google.com/file/d/1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/view?usp=share_link")**

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what the strategy looks like in chart form. Over a 1 year period, it makes on average 2 trades per day and has an average net profit of $475 per day or $233 per trade:

![](images/7f3455a1-10a9-4dbf-9d51-d1a48f3d0941_1984x734.jpg)

---

This is the cumulative profit of Strategy 31 over a 1 year period. It has the profit profile we like to see — a slow and gradual growth pattern with few dips. It starts off with a slight dip below zero, reaching a **cumulative low of only $85**, but then continues to grow over zero from that point on. Max drawdown is therefore relatively low at 5.33% or $12,720.

![](images/ef076095-0c6f-406e-8908-d7f9fa9c3b53_1784x672.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Wednesday is clearly the most profitable day followed by Monday.

![](images/d1d0a6f8-d210-4763-ba3e-1d785aba4ae7_1764x640.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy closes at the end of each day.

![](images/69a565cc-4dda-4db6-8c9f-747ae16a76d6_1763x647.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy because of its high profitability and low drawdown. It boasts high net profitability along with a high profit factor and makes over 500 trades per year. It also has **one of the highest returns on max drawdown at 944%.**

The hunt continues, but **this is one of our favorite strategies.** We will definitely continue to build on the concepts used within its logic.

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

---

💬 [1 comment](comments.md)
