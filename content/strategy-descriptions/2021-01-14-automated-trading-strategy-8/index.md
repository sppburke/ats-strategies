---
title: 'Automated Trading Strategy #8'
subtitle: 'Strategy #8 made over $95K last year.'
date: '2021-01-14'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-8
slug: automated-trading-strategy-8
post_id: 31499923
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '8'
wordcount: 794
comments: 0
reactions: 1
description: 'Strategy #8 made over $95K last year.'
cover_image: images/f3f843c4-1cf7-43fe-9556-fad149748a80_700x700.png
downloads:
- file: downloads/gdrive/doublestochasticsinput__1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/DoubleStochasticsinput.zip
  source: https://drive.google.com/file/d/1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/view?usp=sharing
- file: downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/Copy of Strategy_8_NT8.zip
  source: https://drive.google.com/file/d/1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/view?usp=share_link
---

# Automated Trading Strategy #8

*Strategy #8 made over $95K last year.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-8) · 2021-01-14 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## Backtest Results based on 1 year of trades

![](images/ba1dae77-4786-4bd3-987a-58530b76e6f0_721x174.png)

*\* Assumes no commission*

## **Strategy #8 Description for NT7:**

Strategy #8 uses the Double Stochastics (DS) Indicator, the Relative Spread Strength (RSS), and the Polarized Fractal Efficiency Indicator (PFE) Indicator.

**Enter Long** - When DS is falling, AND, when DS with an RSS input series is falling, AND, when DS with a PFE input series is falling, AND, when PFE is falling, AND, when RSS is falling.

**Enter Short** - When DS is rising, AND, when DS with an RSS input series is rising, AND, when DS with a PFE input series is rising, AND, when PFE is rising, AND, when RSS is rising, AND, **it’s between 10:30 am and 11:30 am.**

*For PFE, use 14 as the period and 10 as the Smooth statistic.*

For DS, use 10 as the period and K as the plot.

*For RSS, use 10 for EMA1, 40 for EMA2, and 5 for Length.*

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

*You can test the strategy by duplicating backtest results.*

## **Strategy #8 Description for NT8:**

This strategy is slightly different in NT8 than NT7, but only in the script. You will need to download the following indicator for Double Stochastics Input (DSI) because it does not come with NT8:

[Double Stochastics Input Indicator (DSI)](../../../downloads/gdrive/doublestochasticsinput__1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/DoubleStochasticsinput.zip "source: https://drive.google.com/file/d/1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/view?usp=sharing")

Strategy #8 uses Double Stochastics (DS), Double Stochastics Input Indicator (DSI), the Relative Spread Strength (RSS), and the Polarized Fractal Efficiency Indicator (PFE) Indicator.

**Enter Long** - When DS is falling, AND, when DSI with an RSS input series is falling, AND, when DSI with a PFE input series is falling, AND, when PFE is falling, AND, when RSS is falling.

**Enter Short** - When DS is rising, AND, when DSI with an RSS input series is rising, AND, when DSI with a PFE input series is rising, AND, when PFE is rising, AND, when RSS is rising, AND, **it’s between 10:30 am and 11:30 am.**

*For PFE, use 14 as the period and 10 as the Smooth statistic.*

For DS, use 10 as the period and K as the plot.

*For RSS, use 10 for EMA1, 40 for EMA2, and 5 for Length.*

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

*You can test the strategy by duplicating backtest results.*

An example of how the strategy works is below.

![](images/d8f07e60-e31b-40a8-87f3-2b8243548a4b_1237x710.png)

---

## **Download Strategy #8 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/Copy%20of%20Strategy_8_NT8.zip "source: https://drive.google.com/file/d/1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 7 & 8 only but you can duplicate the strategy on most platforms based on the strategy description above*****

---

## Ninjatrader 8 Download Instructions

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

Column Definitions:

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

---

Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies.
