---
title: 'Automated Trading Strategy #23'
subtitle: Strategy 23 made $18K in the last 12 months and has a Profit Factor of 1.50. This strategy has not been optimized.
date: '2021-07-23'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-23
slug: automated-trading-strategy-23
post_id: 39004260
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '23'
wordcount: 754
comments: 0
reactions: 0
description: Strategy 23 made $18K in the last 12 months and has a Profit Factor of 1.50
cover_image: images/a51a8272-77f8-42f8-89cd-5e906d0753a0_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/Copy of Strategy_23.zip
  source: https://drive.google.com/file/d/1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/view?usp=share_link
---

# Automated Trading Strategy #23

*Strategy 23 made $18K in the last 12 months and has a Profit Factor of 1.50. This strategy has not been optimized.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-23) · 2021-07-23 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## The following is a list of all published strategies.

## Backtest Results based on 1 year of trades

![](images/e360d9eb-111a-4818-a935-dcf3f83675c0_1685x599.jpg)

**See below for Column Definitions*

## **Strategy #23 Description:**

*Futures Contract: NQ*

Strategy #23 uses the Current Bid, VWMA (Period 180) and MACD (Fast: 12, Slow: 26, Smooth: 9) indicators:

**Enter Long**:

- When Current Bid Price crosses above VWMA (180)

**Exit Long:**

- When MACD crosses below MACD average

**Enter Short:**

- When Current Bid Price crosses below VWMA (180)

**Exit Short:**

- When MACD crosses above MACD average

**Data Series: refer to performance chart**

**Exit on market close at 5pm EST**

**You can test the strategy by duplicating backtest results.*

---

This is what the strategy looks like in chart form:

![](images/914fe169-50fc-432e-8693-e3cf87d58f6b_1463x609.jpg)

---

This is the cumulative profit over the year. The beginning of the year starts out shaky, but then we get a strong bump and it continues to build throughout the year.

![](images/ca05237b-7735-4ba5-b8cc-0192bf4bb6aa_1751x648.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Monday, Wednesday, Thursday and Friday are the best days to trade.

![](images/8072335c-7fb3-4b4e-81b2-587c42774118_1757x654.jpg)

---

This is a chart of the strategy by hour of day. There’s a nice window from 10 am to 4pm.

![](images/df032c89-beed-4a0f-9df8-62c7a0257ae6_1765x642.jpg)

---

In general, Strategy 23 trades best on Wednesdays and Fridays between the hours of 10 am and 4 pm EST.

---

## **Download Strategy #23 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/Copy%20of%20Strategy_23.zip "source: https://drive.google.com/file/d/1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/view?usp=share_link")**

*****This strategy is available for download in Ninjatrader 8 only, but you can duplicate the strategy on all platforms based on the strategy description above*****

---

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file from GoogleDrive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop\*

**All strategies have the following attributes:**

1. Are based on trading the most recent *NQ futures contract.*
2. Are based on trading 1 contract, but you can use as many contracts as you want by changing the parameters in the strategy.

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
