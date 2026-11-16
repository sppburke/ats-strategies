---
title: 'Automated Trading Strategy #12'
subtitle: Strategy 12 made over $95K the last 12 months and has a Profit Factor of 1.06
date: '2021-05-23'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-12
slug: automated-trading-strategy-12
post_id: 36511340
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '12'
wordcount: 530
comments: 0
reactions: 0
description: Strategy 12 made over $95K the last 12 months and has a Profit Factor of 1.06
cover_image: images/498a416f-68c8-4369-aef7-221ea38b04ca_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/Copy of Strategy_12_NT8.zip
  source: https://drive.google.com/file/d/1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/view?usp=share_link
---

# Automated Trading Strategy #12

*Strategy 12 made over $95K the last 12 months and has a Profit Factor of 1.06*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-12) · 2021-05-23 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## The following is list of all published strategies.

## Backtest Results based on 1 year of trades

![](images/7bad2080-e4cf-4030-9d52-21f6969a49e0_1035x409.png)

**See below for Column Definitions*

## **Strategy #12 Description:**

*Futures Contract: NQ*

Strategy #12 uses the FisherTransform (Period 10) and Variable Moving Average (VMA) indicator:

**Enter Long** -

- When FisherTransform (use VMA as data series) 1 bar ago is greater than FisherTransform (use VMA as data series)

**Enter Short** -

- When FisherTransform (use VMA as data series) 1 bar ago is less than FisherTransform (use VMA as data series)

**Parameters:**

FisherTransform Period: 10

*Note: We are using VMA as the data series for FisherTransform*

Variable Moving Average Period: 9

Variable Moving Average Volatility Period: 9

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

**You can test the strategy by duplicating backtest results.*

This is what the strategy looks like in chart form:

![](images/3a4a5f8b-29ce-4a03-93de-027db86506d8_1321x750.png)

---

## **Download Strategy #12 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/Copy%20of%20Strategy_12_NT8.zip "source: https://drive.google.com/file/d/1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 7 & 8 only but you can duplicate the strategy on all platforms based on the strategy description above*****

---

## Ninjatrader 8 Download Instructions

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
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss

---
