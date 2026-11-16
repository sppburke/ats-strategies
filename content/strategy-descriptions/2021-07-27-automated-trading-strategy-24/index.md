---
title: 'Automated Trading Strategy #24'
subtitle: 'Strategy 24 made $138K in the last 12 months and has a Profit Factor of 1.60. '
date: '2021-07-27'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-24
slug: automated-trading-strategy-24
post_id: 39126455
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '24'
wordcount: 970
comments: 0
reactions: 0
description: Strategy 24 made $138K in the last 12 months and has a Profit Factor of 1.60. This strategy has not been optimized.
cover_image: images/c3933eaa-2c86-46d8-9708-ff983962e435_2195x654.jpg
downloads:
- file: downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/Copy of Strategy_24.zip
  source: https://drive.google.com/file/d/1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/view?usp=share_link
---

# Automated Trading Strategy #24

*Strategy 24 made $138K in the last 12 months and has a Profit Factor of 1.60.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-24) · 2021-07-27 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## The following is a list of all published strategies to date.

Click [here](../2021-08-06-strategy-descriptions/index.md) for an updated list of all strategies.

![](images/ce1eaaba-2ef5-46ae-9b61-cf04d68809a0_1491x703.jpg)

**See below for Column Definitions*

## **Strategy #24 Description:**

*Futures Contract: NQ*

Strategy #24 uses the Volume-weighted Moving Average (VWMA). This is also the first strategy that uses two time series: 15 min (NQ) and 5 min (NQ). This strategy evolved out of a desire to define the best pathway or condition for the strategy to work within. Put another way, the goal was to create ‘the machine’ and then define the conditional path it takes, all within the strategy. By doing so, we aren’t as concerned with the hyperparameters as we are the conditions of the strategy. In this case, timing is the condition.

This is our best performing (unoptimized) strategy yet, so we think we’re on the right path and will continue to use this method in an attempt to find the holy grail.

This is the strategy—

**Enter Long**:

- When VWMA (45) crosses above VWMA (90). The Input series for both is 5 min or the default time series.

**Enter Short:**

- When VWMA (40) crosses below VWMA (90). The Input series for both is 15 min

**Default Data Series: 5 min.** If you’re using this to trade crypto, and want to match our [results](../../ats-research/2021-09-01-do-our-automated-trading-strategies/index.md), use a 30 minute time interval for the default time series, not 5 min.

IMPORTANT: You will need to update the 5 and 15 min data series (NQ) at contract expiry. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**DO NOT exit on market close at 5pm EST**

**You can test the strategy by duplicating backtest results.*

---

This is the first strategy that **uses two time series, 15 min and 5 min.** It is also the first strategy that **does not exit on market close at** **5pm EST.**

This is what the strategy looks like in chart form:

![](images/47e413f2-115b-4dd9-8186-0aba147e8ced_1749x708.jpg)

---

This is the cumulative profit of Strategy 24 over the year and it’s exactly what we like to see in a strategy—a slow and continuous movement that continues to grow throughout the year.

![](images/45e61d08-6569-4f5d-b64d-adaf0decb364_2195x654.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Tuesday, Wednesday, Thursday and Friday are the best days to trade.

![](images/9e0ceb2c-e059-4a2c-a544-4acb4ce477e8_2198x670.jpg)

---

This is a chart of the strategy by hour of day. Timing is sporadic, and the strategy appears to do best in overnight trading. However, it is important to note that this strategy **does not exit on market close at 5pm EST and therefore may not do as well if you only trade during certain hours of the day.**

![](images/eadd2a17-728a-4381-a989-e3df963b4ec6_2180x655.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

In general, we recommend trading Strategy 24 with a continuous trade starting on Tuesday and ending on Friday.

---

## **Download Strategy #24 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/Copy%20of%20Strategy_24.zip "source: https://drive.google.com/file/d/1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/view?usp=share_link")**

*****This strategy is available for download in Ninjatrader 8 only, but you can duplicate the strategy on all platforms based on the strategy description above*****

---

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop.*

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

Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies.
