---
title: 'Automated Trading Strategy #2 '
subtitle: This strategy combines momentum with trend strength analysis.
date: '2021-01-14'
updated: '2026-01-08'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-2
slug: automated-trading-strategy-2
post_id: 31499914
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '2'
wordcount: 547
comments: 2
reactions: 1
description: 'Strategy #2 made over $55K last year.'
cover_image: images/a23b6230-8750-4c39-b0c4-000e96605766_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/Copy of Strategy_2 (NT8).zip
  source: https://drive.google.com/file/d/1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/view?usp=share_link
---

# Automated Trading Strategy #2 

*This strategy combines momentum with trend strength analysis.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-2) · 2021-01-14 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

Strategy 2 was updated on January 8, 2026. For the updated version, click [here](../../newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md).

---

This strategy combines momentum analysis (MACD) with trend strength analysis (ADX/ADXR) to identify potentially strong trend movements. The theory is that:

1. For long trades, you want bullish momentum (MACD above signal) combined with increasing trend strength (ADX crossing above ADXR)
2. For short trades, you want bearish momentum (MACD below signal) combined with decreasing trend strength (ADX crossing below ADXR)

This approach aims to find stronger, more reliable trends by confirming momentum signals with trend strength indicators.

<!-- paywall-break: everything below was behind the subscriber paywall -->

## **Strategy #2 Description:**

Strategy 2 uses a combination of momentum and trend-strength indicators to generate trading signals:

- **MACD (Moving Average Convergence Divergence)**: A momentum oscillator that shows the relationship between two moving averages of a security's price.

  - Fast EMA: 12 periods
  - Slow EMA: 26 periods
  - Signal Line: 9-period EMA of the MACD line
- **ADX (Average Directional Index)**: Measures the strength of a trend (regardless of direction) with a period of 14.
- **ADXR (Average Directional Index Rating)**: A smoothed version of ADX calculated as the average of the current ADX value and the ADX from 14 periods ago, with a lookback period of 10.

## Strategy Logic

Here’s a visualization of how the strategy works:

![](images/606fa9dc-7602-4c67-bd88-522778f10346_1830x1720.png)

**Trading Logic**:

- **Long Entry**: Two conditions must be met:

  - MACD line is greater than or equal to its signal line (bullish momentum)
  - ADX crosses above ADXR (increasing trend strength)
- **Short Entry**: Two conditions must be met:

  - MACD line is less than or equal to its signal line (bearish momentum)
  - ADX crosses below ADXR (decreasing trend strength)

---

## **Download The Original Strategy #2 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/Copy%20of%20Strategy_2%20%28NT8%29.zip "source: https://drive.google.com/file/d/1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 8, but you can duplicate the strategy on all platforms based on the strategy description above or plugging into your favorite LLM. My favorite at the moment is Claude.*****

---

## Ninjatrader 8 Download Instructions

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

💬 [2 comments](comments.md)
