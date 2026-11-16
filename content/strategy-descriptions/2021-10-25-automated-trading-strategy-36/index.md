---
title: 'Automated Trading Strategy #36'
subtitle: Strategy 36 made $92K in the last 12 months, makes $654 per trade and has a Profit Factor of 2.17.
date: '2021-10-25'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-36
slug: automated-trading-strategy-36
post_id: 43035050
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '36'
wordcount: 1325
comments: 0
reactions: 0
description: Strategy 36 made $92K in the last 12 months, makes $654 per trade and has a Profit Factor of 2.17.
cover_image: images/94dfed2c-3c90-4226-9436-cab820b787cd_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/Copy of Strategy 36_update.zip
  source: https://drive.google.com/file/d/1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/view?usp=share_link
---

# Automated Trading Strategy #36

*Strategy 36 made $92K in the last 12 months, makes $654 per trade and has a Profit Factor of 2.17.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-36) · 2021-10-25 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/0ca5e3de-f111-4fe1-94d0-8b55f371ea71_1201x674.png)

**See below for Column Definitions*

## **Strategy #36 Description:**

*Futures Contract: NQ*

Strategy 36 is one our best strategies. Its claim to fame is the low drawdown and high profitability. It has a return on max drawdown of 936%, which is higher than our last 15 strategies. In fact, only Strategies [1](../2021-01-14-automated-trading-strategy-1/index.md), [3](../2021-01-14-automated-trading-strategy-3/index.md) and [10](../2021-05-19-automated-trading-strategy-10/index.md) have a higher return on max drawdown, but unlike these strategies the profit per trade is $654 rather than $15, $11 and $12, respectively. In addition to using two time periods (5 minute and 15 minute), Strategy 36 also enters the trade with a limit order set to the close of the previous bar. We’ve found that this entry command increases the strength of most strategies over a simple “enter long” or “enter short” command, but it also reduces the number of trades. No part of this strategy has been optimized.

This strategy uses Exponential Moving Average (**EMA**) and the Volume Weighted Moving Average (**VWMA**)

This is the strategy—

**Enter Long with a limit order equal to the close 1 bar ago**:

- When EMA (Period 365) is less than EMA (Period 180); *5 minute time period*
- VWMA (Period 45) crosses above VWMA (Period 90) with a look-back period of 1; *5 minute time period*

**Exit Long:**

- When EMA (Period 365) is less than EMA (Period 180); *15 minute time period*
- VWMA (Period 40) crosses above VWMA (Period 90) with a look-back period of 1; *15 minute time period*

**Enter Short with a limit order equal to the close 1 bar ago**:

- When EMA (Period 365) is greater than EMA (Period 180); *15 minute time period*
- VWMA (Period 40) crosses below VWMA (Period 90) with a look back period of 1; *15 minute time period*

**Exit Short:**

- When EMA (Period 365) is greater than EMA (Period 180); *5 minute time period*
- VWMA (Period 45) crosses below VWMA (Period 90) with a look-back period of 1; *5 minute time period*

**Data Series: 5 minute**

**NO EXIT ON CLOSE**

***Update: We no longer use range as it is difficult for the simulation to recreate accurately which results in a large discrepancy between the backtest and real-time results. Please see the most recent performance chart for the recommended data series. Embedded data series have been changed from 36 range to 3600 tick.***

**You can test the strategy by duplicating backtest results.*\

---

## **Download Strategy 36 for NinjaTrader 8 (C#): [Click Here](../../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/Copy%20of%20Strategy%2036_update.zip "source: https://drive.google.com/file/d/1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/view?usp=share_link")**

## Download Instructions

Ninjatrader download instructions are listed below.

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what the strategy looks like in chart form. It makes on average .56 trades per day, and has an average net profit of $364 per day or $654 per trade.

![](images/ef5a9f04-bfda-4c5a-ba79-039608d528fb_1759x716.jpg)

---

This is the cumulative profit of Strategy 36 over a 1 year period. It never falls lower than $1,525, but this is due to timing (when you start the strategy) more so than anything else. You can use the day-of-week chart below to determine the best day to enter. It has a profit factor of 2.17, which means that the ratio of gross profit to loss is 2.17. In other words, the strategy made 2.17 times more money than it lost during the period.

![](images/d4f7cb89-156d-411a-ab34-48b151ec6562_2199x711.jpg)

---

This is how the strategy breaks down on a day-of-week basis. This chart can help with determining the best time to get into a strategy. Tuesday looks like the best day to enter.

![](images/185458de-88bc-45e5-ae84-5000fd073b15_2214x736.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day. The average time in the market for each trade is approximately 1.10 days. The longest flat period is 6.57 days.

![](images/6efce7dd-4dae-4244-a851-7174ff7f045d_2212x719.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like this strategy because of its high profitability and low drawdown. It is profitable over 50% of the time and has a return on max drawdown of 936%. It also has an MAE, MFE and ETD of .49%, .95% and .69%, respectively. In general, the lower the MAE and ETD the better; and, the higher the MFE, the better. This strategy has an MFE that is almost twice as high as the MAE, which means this strategy’s performance can be attributed to its strong entry command. For an overview of how to analyze MAE, MFE and ETD statistics, click [here](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve/index.md).

This strategy fits much of our criteria, and has a **drawdown of only 3.87%,** which is very good given the profitability. The dollar value of max drawdown is -$9,845 so you would want to have at least a $10K account to trade this strategy. Of course we recommend a buffer, so a $15K account would be better.

We’re looking for a strategy that has high profitability, low drawdown **and** makes at least 253 trades per year. This strategy only made 141 trades over the backtest period. We really like this strategy, and will continue to build on its strong entry command, but the hunt continues.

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
