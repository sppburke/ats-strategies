---
title: 'Automated Trading Strategy #1'
subtitle: Momentum-based strategy that tries to capture directional price movements by combining trend analysis.
date: '2021-01-14'
updated: '2026-12-08'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-1
slug: automated-trading-strategy-1
post_id: 31265648
type: newsletter
section: Strategy Descriptions
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '1'
wordcount: 563
comments: 6
reactions: 23
description: 'Strategy #1 made over $215K last year.'
cover_image: images/b5a59f9b-c610-4443-9f24-ba4b0598b0ee_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/Copy of Strategy_1 (NT8).zip
  source: https://drive.google.com/file/d/1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/view?usp=share_link
---

# Automated Trading Strategy #1

*Momentum-based strategy that tries to capture directional price movements by combining trend analysis.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-1) · 2021-01-14 · Strategy Descriptions · free

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

**[To See The ATS Forward Test Click Here](https://atsforwardtest.com/)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

### **IMPORTANT: Strategy 1 has been updated. To read the updated version of Strategy 1 (locked), click [here](../../newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md). Otherwise, the original version of Strategy 1 is unlocked below.**

## **Strategy #1**

The strategy is a momentum-based approach that tries to capture directional price movements by combining trend analysis (Linear Regression) with volume-weighted price action (VWMA).

This trading strategy uses a very simple and straightforward approach:

1. **Strategy Initialization**

   - The strategy starts by setting up two technical indicators:

     - Linear Regression (LinReg) with a 14-period lookback. This indicator creates a straight line that best fits the price data over the specified period (14 bars). It helps identify the trend direction.
     - Volume Weighted Moving Average (VWMA) with a 14-period lookback. Similar to a simple moving average but gives more weight to price moves that occur on higher volume, making it potentially more responsive to significant price movements.
2. **Bar-by-Bar Processing**

   - The strategy updates with each new price bar (candle)
   - Both indicators are recalculated with the new price data
3. **Crossover Signal Detection**

   - The strategy monitors for crossovers between the LinReg and VWMA indicators
4. **Trading Decisions**

   - When LinReg crosses ABOVE the VWMA → Enter a LONG position (buy)
   - When LinReg crosses BELOW the VWMA → Enter a SHORT position (sell)

Here’s a visualization of the workflow.

![](images/c25b46cd-eac6-44b5-9197-6062a3ea5e2f_1320x750.png)

Strategy 1 is not one of our best strategies, but I’m giving it away as an example of how ATS strategies work. You can use the description above to duplicate results. You can also download the strategy for use with Ninjatrader or any other platform that accepts C# as a programming language.

Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all ATS strategies.

---

## **Download Strategy #1 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/Copy%20of%20Strategy_1%20%28NT8%29.zip "source: https://drive.google.com/file/d/1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 8 only, but you can duplicate the strategy on all platforms based on the strategy description above or by plugging into your favorite LLM. My favorite is Claude.*****

---

## **Ninjatrader 8 Download Instructions**

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*
5. *NinjaTrader will then confirm if the import has been successful.*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

💬 [6 comments](comments.md)
