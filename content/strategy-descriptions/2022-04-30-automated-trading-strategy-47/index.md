---
title: 'Automated Trading Strategy #47'
subtitle: Strategy 47 only made $7,555 based on a one year backtest period, but it is profitable 97% of the time and has a profit factor of 108.
date: '2022-04-30'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-47
slug: automated-trading-strategy-47
post_id: 53095437
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '47'
wordcount: 1915
comments: 0
reactions: 0
description: Strategy 47 only made $7,555 based on a one year backtest period, but it is profitable 97% of the time and has a profit factor of 108.
cover_image: images/84b23fe9-5660-4fbb-a7d9-782f50b6043f_810x420.png
downloads:
- file: downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/Copy of Strategy 47.zip
  source: https://drive.google.com/file/d/1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/view?usp=share_link
---

# Automated Trading Strategy #47

*Strategy 47 only made $7,555 based on a one year backtest period, but it is profitable 97% of the time and has a profit factor of 108.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-47) · 2022-04-30 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some better. Backtests are based on historical data, not live data. We use backtests to compare historical strategy performance and backtests can be inherently flawed due to limitations in historical data accuracy. We use backtests as a “first test” to further study and advise you do the same. Trading futures is **extremely risky.** If you trade futures live, be prepared to lose your entire account.*

***We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.***

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/f6f40960-9d1b-466a-88a2-950ca9fbc385_1437x673.png)

![](images/6896527c-6a74-4397-9a70-abf4c1f49449_1436x492.png)

### What is volatility?

Volatility is *fast* price movement. Often referred to as the speed or velocity of price, volatility contains the same market structure, but at a faster rate. As I’ve said before, I believe 2022 is going to be one of the most volatile in recent market history so it makes sense to look for strategies that perform well in volatile markets. The conundrum is that **volatility also tends to increase backtest risk**. Translation: any model that improves with volatility is going to have a high backtest score. Strategies with a high backtest score may need additional help in live simulated trading. For example, adding a limit order or increasing the frequency on the data series.

As a quick aside, the backtest score is a score we give each strategy as an assessment of backtest risk. It is the last column in the performance chart above. **Backtest risk** is a function of slippage and slippage is any deviation from backtest results. As I’ve shown in the past, it is possible for slippage to be both positive or negative, but we’re primarily concerned with negative slippage from a risk perspective. Ideally, we want a backtest score of 0, but certain factors like volatility, net income per trade and the amount of time the trade stays in the market can increase the score. This is because time is an underlying variable of velocity. It is the way in which the movement (distance) is measured over the price change. As a result, any lag in time is going to delay the command to enter or exit the market and this can change results, especially in volatile markets. So, let this be an additional word of caution when running this strategy. That said, **the profit factor for Strategy 47 is so high that there’s room for negative slippage.**

From a trading perspective, volatility shows up in two ways: trends and chop. Volatility is great when it’s trending—it’s every traders dream to get in at the beginning of a fast moving trend—but it can also show up in the form of sideways action or market chop. So volatility that leads to a trend is good; volatility that leads to market chop is bad, but a good trader (and therefore a good strategy) should be able to take advantage of either.

At its heart, Strategy 47 is a scalping strategy that does particularly well in highly volatile markets — trending or chop, but especially chop.

Before we get into how Strategy 47 is formulated, let’s look at the performance results from Strategy 47:

![](images/e17024a2-8dfc-4edb-8b82-56d950b59e17_790x650.png)

- It has a profit factor of 99 (if you calculate profit factor as gross profit/gross loss, it’s actually 108)
- It has a total net profit of $7,555.
- It is profitable 97% of the time
- It made 87 trades from 4/15/2021 to 4/28/2022
- The highest daily net profit is $560
- The lowest daily net profit is -$65

Our main concern with Strategy 47 is the **low trade count** and **low net profit**, so we’re looking for additional ways to increase both. We’ve already found a way to increase net income to 48K and trade count to 444 with a few changes, and I’ll share that strategy with you on May 15 as Strategy 48. I actually like Strategy 48 better than Strategy 47 because it has a lower backtest score, but the profit factor is only 2.67.

### Strategy 47 Performance Charts

This is the cumulative profit of Strategy 47 over a 1 year period (4/15/2021 to 4/28/2022). It never falls lower than $150.

![](images/84b23fe9-5660-4fbb-a7d9-782f50b6043f_810x420.png)

This is how the strategy breaks down on a day-of-week basis. As you can see, it has an even performance throughout the week, but Fridays appear to perform slightly better.

![](images/1bc38c77-cdd6-49a4-94ab-0c55ce9c6f0f_800x421.png)

This is the **weekly** profile of Strategy 47. You’ll notice that the strategy does not trade every week. You’ll also notice that the performance is increasing with volatility throughout the year. This is also confirmed in the cumulative net income chart above.

![](images/3b2d8c02-3913-4873-b793-98a7b23fc2e8_804x417.png)

This is the hourly profile of Strategy 47. **It shows that the strategy is more profitable during the more volatile hours of the day.**

![](images/a4b34502-75d7-4810-846c-c46a9f6d4632_815x426.png)

Here’s a chart showing average MAE over the life of the backtest. There are ~7 outliers.

![](images/8c9ec488-7a17-4615-874d-70906f0fa7ed_808x454.png)

As a word of caution, the highest max adverse excursion (MAE) is $5,145. It’s anomaly, but it exists nonetheless. This means that the daily drawdown can be large even though the max drawdown is only $65. In this way, even though it is an anomaly, the highest MAE can be used a proxy for starting account value rather than the max drawdown.

---

Now, let’s talk about how to recreate Strategy 47.

### Strategy 47 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 47 uses a 36 range data series because it adds to volatility by removing time. As a warning, this is one of the most complex strategies we’ve ever published. It makes use of several different types of moving averages:

- VWMA - Volume weighted moving average
- EMA - Exponential moving average
- SMA - Simple moving average

### Strategy 47 Command Structure

**Enter Long when:**

- VWMA (period 180) two bars ago is greater than EMA (period 180) two bars ago
- EMA (period 180) two bars ago is greater than EMA (period 360) two bars ago
- Lowest price on the current bar is less than the current VWMA (period 180)
- Close price one bar ago is greater than the current VWMA (period 180)
- VWMA (period 180) five bars ago is greater than EMA (period 180) five bars ago
- EMA (period 180) five bars ago is greater than EMA (period 360) five bars ago
- Close price one bar ago is greater than the current close price
- Close price one bar ago is greater than the current VWMA (period 14)
- Lowest price two bars ago is greater than the current VWMA (period 180)
- Close price one bar ago is greater than the current SMA (period 90)
- SMA (period 90) is greater than the current VWMA (period 90)
- EMA (period 180) one bar ago is less than the current EMA (period 180)

**Enter Short when:**

- VWMA (period 180) two bars ago is less than EMA (period 180) two bars ago
- EMA (period 180) two bars ago is less than EMA (period 360) two bars ago
- Highest price on the current bar is greater than the current VWMA (period 180)
- Close price one bar ago is less than the current VWMA (period 180)
- VWMA (period 180) five bars ago is less than EMA (period 180) five bars ago
- EMA (period 180) five bars ago is less than EMA (period 360) five bars ago
- Close price one bar ago is less than the current close price
- Close price one bar ago is less than the current VWMA (period 14)
- Highest price two bars ago is less than the current VWMA (period 180)
- Close price one bar ago is less than the current SMA (period 90)
- SMA (period 90) is less than the current VWMA (period 90)

**Exit Long when:**

- Close price is greater than the entry price (“position.Averageprice” in NT8)

**Enter Short when:**

- Close price is less than the entry price (“position.Averageprice” in NT8) \

***Additional parameters:***

- **Data Series: see more recent [performance chart](../2021-08-06-strategy-descriptions/index.md)**
- Stop loss: Unlimited
- Exit on session close

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Strategy 47 fits five out of seven attributes on our holy grail list of attributes:

- **Profit factor greater than 3**
- **Annual drawdown less than 3%**
- **Annual return on max drawdown greater than 500%**
- **Maximum daily net loss of -$1,000**
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually (297)**
- More than 253 trades annually (297)

Clearly we like Strategy 47. We are close, but the hunt continues…

---

## **Download Strategy 47 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/Copy%20of%20Strategy%2047.zip "source: https://drive.google.com/file/d/1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/view?usp=share_link") (G-Drive)**

#### *Download Instructions*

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
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
- **Backtest Score** - The backtest score is a score we give each strategy as an assessment of backtest risk. Backtest risk is a function of negative slippage. Slippage is any deviation from the backtest results. Ideally, we want a backtest score of 1, but certain factors like volatility, net income per trade and the amount of time the trade stays in the market can increase the score. Strategies with a high backtest score may need additional help to work in live simulated trading. For example, adding a limit order or increasing the frequency on the data series can help.
