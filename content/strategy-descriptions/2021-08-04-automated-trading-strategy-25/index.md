---
title: 'Automated Trading Strategy #25 '
subtitle: Strategy 25 made $80K in the last 12 months and has a Profit Factor of 1.45. This strategy has not been optimized and is marked by large swings.
date: '2021-08-04'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-25
slug: automated-trading-strategy-25
post_id: 39262917
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '25'
wordcount: 1089
comments: 3
reactions: 0
description: Strategy 25 made $80K in the last 12 months and has a Profit Factor of 1.45. This strategy has not been optimized.
cover_image: images/6771f175-d5c2-4653-bbe0-381799cc6562_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/Copy of Strategy_25_NT8.zip
  source: https://drive.google.com/file/d/1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/view?usp=share_link
---

# Automated Trading Strategy #25 

*Strategy 25 made $80K in the last 12 months and has a Profit Factor of 1.45. This strategy has not been optimized and is marked by large swings.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-25) · 2021-08-04 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## The following is a list of all published strategies.

Click on chart to enlarge.

![](images/4a2a37b7-4e1b-4d1b-b629-3f07b6adfd5b_1393x736.jpg)

**See below for Column Definitions*

## **Strategy #25 Description:**

*Futures Contract: NQ*

Strategy #25 uses the Volume-weighted Moving Average (*VWMA*). This is also the second strategy (the first was [Strategy 24](../2021-07-27-automated-trading-strategy-24/index.md)) that uses two time series: 15 min and 5 min. This strategy evolved out of a desire to define the best pathway or condition for the strategy to work within. Put another way, the goal was to create ‘the machine’ and then define the conditional path it takes within the strategy. By doing so, we aren’t as concerned with the parameters of the indicators within the trade as we are the conditions of the strategy. In this case, timing is the condition. To read more about conditional strategies, read the following post: [Research Request - Part 1: Can you create strategies that only trade during certain market conditions?](../../ats-research/2021-08-03-research-request-can-you-create-strategies/index.md)

This is the strategy—

**Enter Long**:

- When VWMA (90) crosses above VWMA (180). The Input series for both is 5 min. or the default data series.

**Enter Short:**

- When VWMA (90) crosses below VWMA (180). The Input series for both is 15 min.

**Default Data Series: See most recent [performance chart](../2021-08-06-strategy-descriptions/index.md)**

**DO NOT exit on market close at 5pm EST**

IMPORTANT: You will need to update the 5 and 15 min data series (NQ) at contract expiry. If you need help with this, send me an email. This strategy does make a good portfolio strategy because the data series is static.

**You can test the strategy by duplicating backtest results.*

---

This is the second strategy that **uses two time series, 15 min and 5 min.** It is also the second strategy that **does not exit on market close at 5pm EST. Click on any image below to enlarge.**

This is what the strategy looks like in chart form. It makes on average .6 trades per day and has very large swings:

![](images/8a3735ae-a11f-4588-a582-1dcb2a2587f1_1753x712.jpg)

---

This is the cumulative profit of Strategy 25 over the year. It starts off slow, but then continues to grow. Max drawdown is 11% or $31K, which is pretty high for a strategy that only makes $80K for the year.

![](images/b38933da-3a94-44f7-acf7-91701e4a77fd_1743x629.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Clearly, the best day to trade this is Friday, but that’s also because Friday is the end of the week and this is a strategy does not end at the close of day. So, the best way to take advantage of this may be to isolate the strategy on Wednesday, Thursday and Friday, especially because we know that (on average) there are only .6 trades made per day.

![](images/ad28ff2b-ae64-4ce9-b4c2-205a5b926e92_1743x639.jpg)

---

This is a chart of the strategy by hour of day. Since this strategy makes less than one trade per day, this isn’t telling us much. Timing is sporadic. Again, it is important to note that this strategy **does not exit on market close at 5pm EST and therefore may not do as well if you only trade during certain hours of the day.**

![](images/0dcffa02-0db3-405f-ad1e-ca0982fdab2c_1730x623.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We are adding this strategy to our list, but **we do not recommend trading.** If you are going to trade, focus on trading towards the end of the week (Wed-Friday). Due to the high swings in this trade, we are going to place another conditional on it using stop loss and take profit orders based on the strategy’s avg daily loss/profit and the strategy’s highest daily loss/profit. More to come on that later.

For a list of all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy #25 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/Copy%20of%20Strategy_25_NT8.zip "source: https://drive.google.com/file/d/1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/view?usp=share_link")**

*****This strategy is available for download in Ninjatrader 8 only, but you can duplicate the strategy on all platforms based on the strategy description above*****

## Download Instructions

Ninjatrader download instructions are listed below.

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
- **Return on Max Drawdown** - We’ve added a dollar value for max drawdown along with a measure of return (return on max drawdown), which is calculated by dividing net profit by the max drawdown. In this way, max drawdown is considered the max capital investment. You can use the dollar value of max drawdown as a proxy for how much capital you need to trade the strategy. And, the higher the return on max drawdown, the better the strategy is in terms of risk/reward.
- **Percent Profitable** - This is a metric that shows the number of winning trades divided by the number total trades.
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss

---

💬 [3 comments](comments.md)
