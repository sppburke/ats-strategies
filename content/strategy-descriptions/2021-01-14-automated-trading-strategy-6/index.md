---
title: 'Automated Trading Strategy #6'
subtitle: 'Strategy #6 made over $135K last year.'
date: '2021-01-14'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-6
slug: automated-trading-strategy-6
post_id: 31499920
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '6'
wordcount: 667
comments: 0
reactions: 1
description: 'Strategy #6 made over $135K last year.'
cover_image: images/3502b40b-8fd9-4b16-a0d9-5ba52e5b39cb_700x700.png
downloads:
- file: downloads/gdrive/doublestochasticsinput__1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/DoubleStochasticsinput.zip
  source: https://drive.google.com/file/d/1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/view?usp=sharing
- file: downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/Copy of Strategy_6_NT8.zip
  source: https://drive.google.com/file/d/1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/view?usp=share_link
---

# Automated Trading Strategy #6

*Strategy #6 made over $135K last year.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-6) · 2021-01-14 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## Backtest Results based on 1 year of trades

![](images/ba1dae77-4786-4bd3-987a-58530b76e6f0_721x174.png)

*\* Assumes no commission*

## **Strategy #6 Description for NT7:**

Strategy #6 uses the Double Stochastics (DS) and the Polarized Fractal Efficiency Indicator (PFE) Indicator.

**Enter Long** - When DS with an PFE input series, is greater than 90**,** AND, when DS is rising.

**Enter Short** - When DS with an PFE input series, is less than 10**,** AND, when DS is falling.

*For PFE, use 14 as the period and 10 as the Smooth statistic.*

For DS, use 10 as the period and K as the plot.

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

*You can test the strategy by duplicating backtest results.*

## **Strategy #6 Description for NT8:**

This strategy is slightly different in NT8 than NT7, but only in the script. You will need to download the following indicator for Double Stochastics Input (DSI) because it does not come with NT8:

[Double Stochastics Input Indicator (DSI)](../../../downloads/gdrive/doublestochasticsinput__1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/DoubleStochasticsinput.zip "source: https://drive.google.com/file/d/1V8x9SHDnFn4wUYUDWHgEnfLCeiFTbvg8/view?usp=sharing")

Strategy #6 uses the Double Stochastics (DS), Double Stochastics Input Indicator (DSI) and the Polarized Fractal Efficiency Indicator (PFE) Indicator.

**Enter Long** - When DSI with an PFE input series is greater than 90**,** AND, when DS is rising.

**Enter Short** - When DSI with an PFE input series is less than 10**,** AND, when DS is falling.

*For PFE, use 14 as the period and 10 as the Smooth statistic.*

For DS, use 10 as the period and K as the plot.

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

*You can test the strategy by duplicating backtest results.*

An example of how the strategy works is below.

![](images/e888f59d-d975-47d1-9919-7bb2b702f3b0_1236x697.png)

---

## **Download Strategy #6 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/Copy%20of%20Strategy_6_NT8.zip "source: https://drive.google.com/file/d/1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 7 and 8 only but you can duplicate the strategy on most platforms based on the strategy description above*****

---

## Ninjatrader 8 Download Instructions

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

### Column Definitions:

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

Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies.\
