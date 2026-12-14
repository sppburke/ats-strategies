---
title: 'Automated Trading Strategy #28'
subtitle: 'Strategy 28 made $67K in the last 12 months, makes $579 per trade and has a Profit Factor of 1.85. '
date: '2021-08-10'
updated: '2026-11-20'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-28
slug: automated-trading-strategy-28
post_id: 39570997
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '28'
wordcount: 905
comments: 0
reactions: 0
description: Strategy 28 made $67K in the last 12 months, makes $579 per trade and has a Profit Factor of 1.85.
cover_image: images/5a05dd57-f1e9-459e-8921-961ca499b768_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/Copy of Strategy_28_NT8.zip
  source: https://drive.google.com/file/d/1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/view?usp=share_link
---

# Automated Trading Strategy #28

*Strategy 28 made $67K in the last 12 months, makes $579 per trade and has a Profit Factor of 1.85.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-28) · 2021-08-10 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

The following is a list of all published strategies. This is not a static list — updates are made weekly. For a link to all strategies, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #28 Description:**

*Futures Contract: NQ*

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy #28 is a duplicate of Strategy #26, except it uses a longer time frame — 60 min instead of 30 min. This strategy is the fourth to evolve out of our conditional strategies segment. To read more about conditional strategies, read the following post: [Research Request - Part 1: Can you create strategies that only trade during certain market conditions?](../../ats-research/2021-08-03-research-request-can-you-create-strategies/index.md)

This is the strategy—

**Enter Long**:

- When VWMA (36) crosses above VWMA (72) using 15 minute data series.

**Exit Long:**

- When VWMA (36) crosses below VWMA (72) using 60 minute or default data series.

**Enter Short:**

- When VWMA (36) crosses below VWMA (72) using 15 minute data series.

**Exit Short:**

- When VWMA (36) crosses above VWMA (72) using 60 minute or default data series.

**Data Series: 60 minute**

IMPORTANT: You will need to update the 15 min data series (NQ) at contract expiry. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**Exit on market close at 5pm EST**

**You can test the strategy by duplicating backtest results.*

---

This is what the strategy looks like in chart form. It makes on average .46 trades per day, and has an average net profit of $265 per day or $579 per trade:

![](images/c6b9e1cd-39bd-4db6-b9c0-161f8c3a0ad9_1769x699.jpg)

---

This is the cumulative profit of Strategy 28 over the year. It starts off slow, reaching a cumulative low of $6,100, but then continues to grow. Max drawdown is only 4.41% or $10K for the year, which is much lower than Strategy 26.

![](images/dbc19089-1136-4f40-8eb0-822571ff472e_2206x713.jpg)

---

This is how the strategy breaks down on a day-of-week basis. It is rare that strategies perform well every day of the week.

![](images/01789d2b-c0b5-4221-ab8d-5a1da962f94d_2211x712.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy closes at the end of day, which is why the bulk of the trades close at 5pm (EST).

![](images/d5e60202-e37d-42d0-ab37-d046224c7a1c_2205x714.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy because of its low drawdown and high profit factor, however, it only makes 116 trades per year, which is lower than what we’re looking for. If you’re going to trade this strategy, start on a Monday.

For a list of all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy #28 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/Copy%20of%20Strategy_28_NT8.zip "source: https://drive.google.com/file/d/1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/view?usp=share_link")**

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
