---
title: 'Automated Trading Strategy #32 '
subtitle: Strategy 32 made $84K in the last 12 months, makes $466 per trade and has a Profit Factor of 1.93.
date: '2021-09-14'
updated: '2025-08-01'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-32-subscribers
slug: automated-trading-strategy-32-subscribers
post_id: 40889497
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '32'
wordcount: 997
comments: 0
reactions: 0
description: Strategy 32 made $84K in the last 12 months, makes $466 per trade and has a Profit Factor of 1.93.
cover_image: images/d92412f2-425a-462f-84ea-a9d834bbe8fd_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/Copy of Strategy_32_NT8.zip
  source: https://drive.google.com/file/d/1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/view?usp=share_link
---

# Automated Trading Strategy #32 

*Strategy 32 made $84K in the last 12 months, makes $466 per trade and has a Profit Factor of 1.93.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-32-subscribers) · 2021-09-14 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #32 Description:**

*Futures Contract: NQ*

We started researching the impact of time with the post: [Can We Maximize The Profit Factor By Focusing On Timing?](../../ats-research/2021-05-28-can-we-maximize-the-profit-factor/index.md) Strategy #32 is the same as [Strategy #31](../2021-09-07-automated-trading-strategy-31-public/index.md), but only takes trades between the hours of 1 am and 11am EST. The result is a strategy with less trades, but a profit factor that jumps to 1.93 (our highest yet) and a net profit of $84K. It is also a continuous trade that does not close at the end of the day.

This strategy uses Linear Regression, Volume Weighted Moving Average (VWMA), and Volume.

This is the strategy—

**Enter Long**:

- When Linear Regression (Period 14) crosses above VWMA (Period 14) — the lookback period is 1.
- Volume is 100% less than it was 1 bar ago (volume contraction)
- Only trade between the hours of 1 am and 11 am EST

**Exit Long:**

- When Linear Regression (Period 14) crosses below VWMA (Period 14) — the lookback period is 1.

**Enter Short:**

- When Linear Regression (Period 14) crosses below VWMA (Period 14) — the lookback period is 1.
- Volume is 100% less than it was 1 bar ago (volume contraction)
- Only trade between the hours of 1 am and 11 am EST

**Exit Short:**

- When Linear Regression (Period 14) crosses above VWMA (Period 14) — the lookback period is 1.

**Data Series: see the most recent [performance chart](../2021-08-06-strategy-descriptions/index.md)**

**NO EXIT ON CLOSE**

**You can test the strategy by duplicating backtest results.*

---

---

## **Download Strategy 32 for NinjaTrader 8 (C#): [Click Here](../../../downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/Copy%20of%20Strategy_32_NT8.zip "source: https://drive.google.com/file/d/1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/view?usp=share_link")**

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

---

This is what the strategy looks like in chart form. It makes on average .72 trades per day, and has an average net profit of $333 per day or $466 per trade:

![](images/18a9a1ad-0a5e-4f82-9c3b-2d1d26bdc0f1_1886x810.jpg)

---

This is the cumulative profit of Strategy 32 over a 1 year period. It starts off great, but then takes a dip (reaching a cumulative low of -$6,625), but then continues to grow.

![](images/52f6b991-3bc5-45ac-8d30-d7f10b74afea_2197x739.jpg)

---

This is how the strategy breaks down on a day-of-week basis. This chart can help with determining the best time to get into a strategy. The average time of each trade in the market is 1.06 days, so you might want to start the strategy on Tuesday evening at 6pm (EST).

![](images/7276fa6e-2f3d-4834-9095-3413b2365fb8_2100x807.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day, but has a large number of trades in the 2am hour (EST).

![](images/d05b6c87-4b14-448d-a4e5-d037db5af675_2096x806.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy because of its high profitability and low drawdown. It boasts one of the highest profit factors to date, but only makes 181 trades in the year so we’re skeptical of the results. We’re going to backtest this strategy over longer periods of time, but ultimately, we’re looking for a strategy that has high profitability, low drawdown **and** makes at least 500 trades per year. The hunt continues.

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
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
