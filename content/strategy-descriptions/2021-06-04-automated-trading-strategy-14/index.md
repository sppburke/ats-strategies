---
title: 'Automated Trading Strategy #14'
subtitle: Strategy 14 made over $128K the last 12 months and has a Profit Factor of 1.08
date: '2021-06-04'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-14
slug: automated-trading-strategy-14
post_id: 36511370
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '14'
wordcount: 563
comments: 0
reactions: 0
description: Strategy 14 made over $128K the last 12 months and has a Profit Factor of 1.08
cover_image: images/b0a15c72-4294-4b24-ae1c-b81d92cfed0d_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/Copy of Strategy_14_NT8.zip
  source: https://drive.google.com/file/d/1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/view?usp=share_link
---

# Automated Trading Strategy #14

*Strategy 14 made over $128K the last 12 months and has a Profit Factor of 1.08*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-14) · 2021-06-04 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## Backtest Results based on 1 year of trades

![](images/7bad2080-e4cf-4030-9d52-21f6969a49e0_1035x409.png)

**See below for Column Definitions*

## **Strategy #14 Description:**

*Futures Contract: NQ*

Strategy #14 uses the Double Stochastics (DS), RSS, and MACD indicators:

**Enter Long** -

- When DS (Period: 10) is rising
- When RSS (EMA1: 10, EMA2: 40, Length: 5) is rising
- When MACD (Fast: 12, Slow: 26, Smooth: 9) crosses above MACD average (Fast: 12, Slow: 26, Smooth: 9)
- DS (Period: 10) is less than 90

**Exit Long:**

- When MACD (Fast: 12, Slow: 26, Smooth: 9) crosses below MACD average (Fast: 12, Slow: 26, Smooth: 9)

**Enter Short** -

- When DS (Period: 10) is falling
- When RSS (EMA1: 10, EMA2: 40, Length: 5) is falling
- When MACD (Fast: 12, Slow: 26, Smooth: 9) crosses below MACD average (Fast: 12, Slow: 26, Smooth: 9)
- DS (Period: 10) is greater than 10

**Exit Short:**

- When MACD (Fast: 12, Slow: 26, Smooth: 9) crosses above MACD average (Fast: 12, Slow: 26, Smooth: 9)

**You can test the strategy by duplicating backtest results.*

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

This is what the strategy looks like in chart form:

![](images/34b0cd00-830f-4cda-9332-1aecaf10a55d_1310x738.bmp)

---

## **Download Strategy #14 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/Copy%20of%20Strategy_14_NT8.zip "source: https://drive.google.com/file/d/1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/view?usp=share_link")**

---

## Ninjatrader 8 Download Instructions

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
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss

---
