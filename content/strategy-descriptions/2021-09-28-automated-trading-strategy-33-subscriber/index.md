---
title: 'Automated Trading Strategy #33 '
subtitle: 'Strategy 33 made $159K in the last 12 months, makes $514 per trade and has a Profit Factor of 1.62. '
date: '2021-09-28'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-33-subscriber
slug: automated-trading-strategy-33-subscriber
post_id: 41721682
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '33'
wordcount: 1443
comments: 0
reactions: 0
description: Strategy 33 made $159K in the last 12 months, makes $514 per trade and has a Profit Factor of 1.62.
cover_image: images/d9a9227b-954e-4f6d-919a-4e9c7e1feecc_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/Copy of Strategy_33_NT8.zip
  source: https://drive.google.com/file/d/1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/view?usp=share_link
---

# Automated Trading Strategy #33 

*Strategy 33 made $159K in the last 12 months, makes $514 per trade and has a Profit Factor of 1.62.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-33-subscriber) · 2021-09-28 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/cf08dd36-5459-4c7b-b1fc-5294114714cd_1201x674.png)

*Scroll to the end for Column Definitions*

This is one of our best strategies to date. We are amazed at its functionality, especially across different data series types (range, minute, tick and volume). This strategy performs well across the board, including other futures contracts. The chart below shows how some of the most popular futures contracts performed based on a 1000 tick data series over a 1 year backtest period.

**(click to enlarge)**

![](images/47bb2a01-4bf0-4198-bc7a-0877939b38e7_2181x343.jpg)

All futures contracts were net positive. Perhaps the biggest surprise is RTY, with a net profitability of $66K and a profit factor of 2.59. ES also has an amazing profile with a net profitability of $109K and a profit factor of 2.20.

As for the NQ futures contract, we ran several backtests and found that three data series’ performed exceptionally well. There are more, but these are the three that we’ve decided to post as Strategy 33 (36 range), Strategy 34 (1000 tick) and Strategy 35 (669 tick). We are listing Strategy 35 as an optimized strategy. We did not find this data series through optimization, but it is an odd number that was found, tested and subsequently discovered by accident so we advise caution.

***Update: We no longer use range as it is difficult for the simulation to recreate accurately which results in a large discrepancy between the backtest and real-time results. Please see the most recent performance chart for the recommended data series. Embedded data series have been changed from 36 range to 3600 tick.***

## **Strategy #33 Description:**

*Futures Contract: NQ*

None of the commands used in this strategy are new, but we are using two commands that might be confusing so we want to be clear about what they are:

- *Look Back Period* - Ninjatrader uses a look back period as a way to represent the number of bars back the command needs to look to see if the condition has occurred. In this case, the condition is a cross signal. To be clear, it isn’t looking at a number at x bars ago (a specific time period), it is “looking back at” the last x number of bars. So if you have a strategy that has a look back period of 3, it means you want the strategy to make a trade if the command triggers **within** the last 3 bars, not exactly three bars ago. \
- *Bars ago* - Contrarily, and following the example above, Ninjatrader uses “bars ago” to look back **exactly** 3 bars ago. The current bar is a value of 0, while the previous bar is a value of 1 and so on.

So look back is for the action (cross above, cross below, greater than, less than, etc), while bars ago is used for the indicator to define a period.

In this strategy, we use a *look back period* of 1 for the cross and a *bars ago* of 1 for the volume.

This strategy uses Moving Average Convergence Divergence (MACD), Double Stochastics (DS), Relative Spread Strength (RSS) and Volume.

This is the strategy—

**Enter Long**:

- When MACD crosses above MACD average - look back period of 1
- When DS crosses above RSS - look back period of 1
- Volume (3600 tick data series) is 100% greater than Volume (3600 tick data series) 1 bar ago.

**Enter Short**:

- When MACD crosses below MACD average - look back period of 1
- When DS crosses below RSS - look back period of 1
- Volume (3600 tick data series) is 100% less than Volume (3600 tick data series) 1 bar ago.

**Data Series: see the most recent [performance chart](../2021-08-06-strategy-descriptions/index.md)**

MACD parameters: 12 (fast), 26 (slow), 9 (smooth)

DS parameters: Period 10

RSS parameters: 10 (EMA1 period), 40 (EMA2 period), 5 (Length)

**EXIT ON CLOSE**

**You can test the strategy by duplicating backtest results.*

---

## **Download Strategy 33 for NinjaTrader 8 (*****C#*****): [Click Here](../../../downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/Copy%20of%20Strategy_33_NT8.zip "source: https://drive.google.com/file/d/1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/view?usp=share_link")**

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what the strategy looks like in chart form. It makes on average 1.23 trades per day, and has an average net profit of $630 per day or $514 per trade.

![](images/9df83edb-f35b-446f-b958-66ccbcf402f7_1779x799.jpg)

---

This is the cumulative profit of Strategy 33 over a 1 year period. It never falls lower than $5,150, but this is due to timing more so than anything else. Still, it has a profit factor of 1.62, which means that the ratio of gross profit to loss is 1.62. In other words, the strategy made 1.62 times more money than it lost during the period. *Note: Our next three strategies all have a profit factor greater than 2.00.*

![](images/cbba02a4-e1e0-4e58-ad97-7e07ec7bc6b1_1767x561.jpg)

---

This is how the strategy breaks down on a day-of-week basis. This chart can help with determining the best time to get into a strategy. Wednesday looks like the best day to enter.

![](images/76b11e3a-911b-4e51-8f93-e8c8616a5cbf_1762x572.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day, but has a large number of profitable trades in the most volatile hours of the day (EST).

![](images/5f1b4191-18a4-4012-a2b7-68d7817a62fd_1764x544.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy because of its high profitability. It is profitable over 52% of the time and has a return on max drawdown of 853%. This strategy fits much of our criteria, but has a drawdown of $18,675, which isn’t bad if you get into the strategy on a good day, but it is still higher than what we’re looking for. You would want to have at least a $25K account to trade this strategy. We’re looking for a strategy that has high profitability, low drawdown **and** makes at least 253 trades per year. We really like this strategy, but the hunt continues.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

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
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
