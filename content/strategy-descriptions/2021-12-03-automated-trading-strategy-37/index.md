---
title: 'Automated Trading Strategy #37'
subtitle: Strategy 37 has a Profit Factor of 1.68 and an annual drawdown of only 2.74%
date: '2021-12-03'
updated: '2023-12-17'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-37
slug: automated-trading-strategy-37
post_id: 44830365
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '37'
wordcount: 1881
comments: 2
reactions: 0
description: Strategy 37 has a Profit Factor of 1.68 and an annual drawdown of only 2.74%
cover_image: images/6bce3417-d885-4afa-b47a-18ec6fe40747_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/Copy of Strategy 37.zip
  source: https://drive.google.com/file/d/1jT_3xiXyCy8szmgMbu157gJV58z0geih/view?usp=share_link
---

# Automated Trading Strategy #37

*Strategy 37 has a Profit Factor of 1.68 and an annual drawdown of only 2.74%*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-37) · 2021-12-03 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/e11f7ed4-a246-4073-af9e-842106dc21fc_1197x761.png)

**See below for Column Definitions*

## **Strategy #37 Description:**

Strategy 37 is based on trends using the inverse relationship of two futures contracts. In general, the stronger the trend, the better the profit factor. Profit factor is calculated by dividing gross profit by gross loss. Strategy 37 has a profit factor of 1.68, which means that the ratio of gross profit to loss is 1.68. In other words, the strategy made 1.68 times more money than it lost during the period. This is why we like to use profit factor as a proxy for the forward strength of a strategy.

Strategy 37 is based on the trading adage, “the trend is your friend”. The algorithm for this strategy looks for a trend using a trend indicator, and then uses the strength of that trend as a guide. As shown below, the stronger the trend, the higher the profit factor and the lower the number of trades made in the time interval.

![](images/71f8feb5-0329-4ed3-950a-a6e4f36910fb_1082x597.png)

So, if you’re looking for the highest profit factor using this strategy, you would need to select the strongest trend.

We selected a trend strength that delivered 310 trades for the year, had a profit factor of 1.68 and an annual drawdown of only 2.74%. We did this by increasing the trend strength…to a point. Every time you increase the trend strength, it’s harder for the strategy to find a trade that meets the requirement so you have fewer trades. In the extreme, you could have a strategy with a profit factor of 99 if you set the trend strength to an extreme and are okay with only making a few trades for the year. It depends on what you’re looking for.

Let’s get into how the strategy works and how to increase/decrease trend strength.

Strategy 37 uses the following indicators:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- nbarsup
- nbarsdown

It also uses 2 different futures contracts and time periods:

- Gold futures contract (GC) - 9000 tick
- NASDAQ futures contract (NQ) - 3600 tick (default data series)

We’re also going to use a stop loss and take profit:

- Stop loss: 50
- Take profit: 550

This strategy also has several variables which we’ve set as follows:

- Barsuplong = 7
- BarsupexitGC = 8
- Barsdownshort = 9
- BarsdownexitGC = 7

These are the levers of trend strength.

Each unit refers to a bar. So a Barsuplong of 7 means 7 consecutive increasing bars in a row.

The following variables are used for long and short **entry commands:**

- *Barsuplong* is the trend strength (number of bars) needed to trigger a long order.
- *Barsdownshort* is the trend strength (number of bars) needed to trigger a short order.

The higher the bars, the higher the trend strength required for entry. You can increase trend strength by increasing the bar count using these two variables.

The following variables are used for **exit commands:**

- BarsupexitGC is the trend strength (number of bars in the GC contract) needed to exit the strategy the long order.
- BarsdownexitGC is the trend strength (number of bars in the GC contract) needed to exit the strategy the short order.

For exit commands we are more concerned with speed rather than trend strength so we’re using a shorter data series (9000 tick instead of 3600 tick). We’re also using the inverse relationship between GC and NQ to trigger the exit command instead of the NQ contract.

**Note: Since we’re using a stop loss of 50, the exit commands don’t have much weight at higher bar counts because the trade has already been stopped out.**

This is the strategy—

**Enter Long:**

- When the number of consecutive bars going up = Barsuplong = 7
- For ninjatrader, this is the ***nbarsup*** indicator.
- Use default data series

**Exit Long:**

- When the number of consecutive bars going up = BarsupexitGC = 8
- GC data series (9 range)

**Enter Short:**

- When the number of consecutive bars going down = Barsdownshort = 9
- For ninjatrader, this is the ***nbarsdown*** indicator.
- Use default data series

**Exit Short:**

- When the number of consecutive bars going down = BarsdownexitGC = 7
- GC data series (9 range)

**Default Data Series: See performance chart; since this strategy has two data series it might have less accurate backtest results. The contracts within the strategy (GC) also need to be updated to the most recent front month.**

**No exit on close**

***Update: We no longer use range as it is difficult for the simulation to recreate accurately which results in a large discrepancy between the backtest and real-time results. Please see the most recent performance chart for the recommended data series. Embedded data series have been changed from 36 range to 3600 tick.***

**You can test the strategy by duplicating backtest results.*\

---

## **Download Strategy 37 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/Copy%20of%20Strategy%2037.zip "source: https://drive.google.com/file/d/1jT_3xiXyCy8szmgMbu157gJV58z0geih/view?usp=share_link") (G-drive)**

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what the strategy looks like in chart form. It makes on average 1.23 trades per day, and has an average net profit of $177 per day or $144 per trade.

![](images/f25587b3-d7b0-47e1-9227-e44a9b05e6c8_1672x831.jpg)

---

This is the cumulative profit of Strategy 37 over a 1 year period (11/1/2020 - 11/1/2021). It never falls lower than $1,500, but this is due to timing (when you start the strategy) more so than anything else.

![](images/08dd7534-2948-4426-8262-a0bbdda033cd_1331x480.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Tuesday looks like the best day to enter.

![](images/185458de-88bc-45e5-ae84-5000fd073b15_2214x736.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day. The average time in the market for each trade is approximately 148 minutes. The longest flat period is ~10 days.

![](images/8411a283-bb4d-4a46-8b3f-5ef5eabfa6d2_1340x513.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like this strategy because of the high profit factor and low drawdown, but it is only profitable 14.52% of the time, which means there’s a lot of opportunity here.

It also has an MAE, MFE and ETD of .09%, .28% and .22%, respectively. So the entry commands are great, but the exit commands could be improved. In general, the lower the MAE and ETD; and, the higher the MFE, the better. This strategy has an MFE that is three times as high as the MAE, which means this strategy’s performance can be attributed to its strong entry command. For an overview of how to analyze MAE, MFE and ETD statistics, click [here](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve/index.md).

This strategy fits much of our criteria, and has a **drawdown of only 2.74%,** which is very good given the profitability. The dollar value of max drawdown is -$8K so you would want to have at least a $10K account to trade this strategy. Of course we recommend a buffer, so a $15K account would be better.

We’re looking for the holy grail of automated strategy which we’ve defined as having the following attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net profit of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

At present, Strategy 37 only meets 4 out of 7 our criteria, but we’re looking at other ways to improve performance. For example, there is an argument to be made that another contract other than gold might be better to use in a divergence strategy against the NQ contract. As we found in the [Gold backtest](../../ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md), a few strategies like Strategy 10 performed well, but most had a lot of noise marked by a higher drawdown and lower net profit. Perhaps bond futures would work better. There are also several different settings on the nbars up indicator that we’re going to play around with.

- If bar down or up is enabled, each bar’s close must be higher than the open.
- If lower high or higher high is enabled it means that consecutive lower highs/lows and higher highs/lows is required.

![](images/b992102a-e904-4495-95e7-46326b878040_702x506.jpg)

All three should increase trend strength, but the only way to know is to backtest each.

Finally, we’re going to look at the impact of using ticks as a data series for exit commands, the impact of timing, limit orders and a more surgical exit command like ‘exit on the close price of the previous bar’.

We really like this strategy, and will continue to build on its strong entry command, but **the hunt continues.**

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

---

💬 [2 comments](comments.md)
