---
title: 'Automated Trading Strategy #3'
subtitle: 'Strategy #3 continues to be one of the best strategies in the portfolio.'
date: '2021-01-14'
updated: '2025-04-20'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-3
slug: automated-trading-strategy-3
post_id: 31499915
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '3'
wordcount: 593
comments: 0
reactions: 2
description: One of the best performing strategies in the portfolio.
cover_image: images/9b266cc8-07df-47f0-bcb8-3ae5415e4ea6_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/Copy of Strategy_3_NT8.zip
  source: https://drive.google.com/file/d/1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/view?usp=share_link
---

# Automated Trading Strategy #3

*Strategy #3 continues to be one of the best strategies in the portfolio.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-3) · 2021-01-14 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

> “*There are a million ways to make money in the markets. The irony is that they are all very difficult to find.*”
>
> -Jack Schwager, Market Wizard book series

Jesse Livermore, the legendary trader, once said he could feel market rhythms in his bones! Modern strategies seek to capture that same essence, but now it's algorithms that feel the beat.

The systematic approach created with Strategy 3:

- Scans the tape
- Reads price action
- Makes the call—bull or bear, long or short
- Executes with precision

Like the old tape readers who could spot patterns in ticker tape, this system reads market character and acts accordingly.

Originally published in 2021, this strategy continues to be one of the best performing strategies today. In fact, it is the foundation of Strategy 93.

Let’s get into it.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 3 is a very simple strategy. It uses a Polarized Fractal Efficiency (PFE) indicator for entry signals, determining whether to go long or short. The PFE indicator is a measure of price efficiency that ranges from -100 to +100 and helps identify trends. When PFE is rising, it suggests the market is becoming more trend-efficient (bullish), and when it's falling, it suggests the market is becoming less efficient (bearish).

The core logic of the strategy is straightforward:

- When the PFE indicator is rising, it enters a long position
- When the PFE indicator is not rising (falling), it enters a short position

This strategy uses:

- PFE indicator with parameters (Close price, period=14, smooth=10)
- Default order quantity for entries
- No profit targets or stop losses are explicitly set in the code
- It will exit positions on session close
- Uses standard order fill resolution
- Requires 20 bars before trading

Here’s a flowchart of the strategy:

![](images/891e5511-1cd2-4962-9dc3-9ecd46d0608b_1638x345.png)

**Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies.**

---

## **Download Strategy #3 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/Copy%20of%20Strategy_3_NT8.zip "source: https://drive.google.com/file/d/1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 8 only, but you can duplicate the strategy on most platforms based on the strategy description above*****

---

## Ninjatrader 8 Download Instructions

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

**Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent update to see how our best strategies are backtesting.**

If you have any questions please contact me here: AutomatedTradingStrategies@protonmail.com\
