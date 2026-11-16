---
title: 'Automated Trading Strategy #5'
subtitle: 'Strategy #5 made over $13K last year.'
date: '2021-01-14'
updated: '2024-01-09'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-5
slug: automated-trading-strategy-5
post_id: 31499919
type: newsletter
section: Strategy Descriptions
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '5'
wordcount: 572
comments: 17
reactions: 1
description: 'Strategy #5 made over $13K last year.'
cover_image: images/226d2418-0b37-4022-83b4-705e6e086ba5_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/Copy of Strategy_5_NT8.zip
  source: https://drive.google.com/file/d/1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/view?usp=share_link
---

# Automated Trading Strategy #5

*Strategy #5 made over $13K last year.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-5) · 2021-01-14 · Strategy Descriptions · free

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent update to all strategy links.** *Strategy Performance is updated every two months. New strategies are added every two weeks.*

## Backtest Results based on 1 year of trades

![](images/ba1dae77-4786-4bd3-987a-58530b76e6f0_721x174.png)

*\* Assumes no commission*

### Strategy 5

When we first started testing Strategy 5, it had a net profit of $13K and a max drawdown of 23%, which is high. With a profit factor of only 1.06, it is one of our worst performing strategies, but I’m sure you’ll be impressed by Strategy 6.

You can use the description below to duplicate our results. You can also download the strategy for use with the Ninjatrader platform or any other platform that accepts C# as a programming language.

Over time, we’ve evolved our Strategy Descriptions to provide greater detail including cumulative performance, day of week performance and hour of day performance. As an example, click [here](../2021-09-28-automated-trading-strategy-33/index.md) for the public version of Strategy 33. It does not include the strategy description or a download, but you get a chance to see how our reports look today.

**Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent update to see how our best strategies are performing.**

Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all ATS strategies.

Now let’s get into how to create Strategy 5. This is a little harder than [Strategy 1.](../2021-01-14-automated-trading-strategy-1/index.md)

### **Strategy #5 Description:**

Strategy #5 uses the MACD Indicator (MACD), Double Stochastics (DS) and the Relative Spread Strength (RSS).

**Enter Long** - When MACD (MACD plot) crosses above MACD (Avg plot), **with a look back period of 2,** AND, when DS with an RSS input series, is greater than 90.

**Exit Long** - When MACD (MACD plot) crosses below MACD (Avg plot).

**Enter Short** - When MACD (MACD plot) crosses below MACD (Avg plot), **with a look back period of 2,** AND, when DS with an RSS input series, is less than 10.

**Exit Short** - When MACD (MACD plot) crosses above MACD (Avg plot).

*For MACD, use 26 as the Slow parameter, 9 for Smooth, and 12 for fast.*

*For RSS, use 10 for EMA1, 40 for EMA2, and 5 for Length.*

**You can test the strategy by duplicating backtest results.**

**Data Series: Please use the parameters listed in the [most recent performance chart.](../2021-08-06-strategy-descriptions/index.md)**

An example of how the strategy works is below.

![](images/4a2d1c07-49a0-4529-b87a-cd435e61ada1_1238x699.png)

---

## **Download Strategy #5 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/Copy%20of%20Strategy_5_NT8.zip "source: https://drive.google.com/file/d/1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/view?usp=share_link")**

*****Strategies are available for download in Ninjatrader 8 only but you can duplicate the strategy on most platforms based on the strategy description above*****

---

\
**Ninjatrader 8 Download Instructions**

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*
5. *NinjaTrader will then confirm if the import has been successful.*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies.

---

💬 [17 comments](comments.md)
