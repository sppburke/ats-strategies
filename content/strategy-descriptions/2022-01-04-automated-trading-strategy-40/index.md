---
title: 'Automated Trading Strategy: 40'
subtitle: Strategy 40 made $76K in the last 12 months. It has a Profit Factor of 1.62 and an annual drawdown of only 2.79%.
date: '2022-01-04'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-40
slug: automated-trading-strategy-40
post_id: 46330832
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '40'
wordcount: 2090
comments: 3
reactions: 0
description: Strategy 40 made $76K in the last 12 months. It has a Profit Factor of 1.62 and an annual drawdown of only 2.79%.
cover_image: images/378436b0-072e-4fbb-b661-854a8804a541_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/Copy of Strategy 40.zip
  source: https://drive.google.com/file/d/1j398ojmet40_vRM0BMsdgHSTKYjTItO0/view?usp=share_link
---

# Automated Trading Strategy: 40

*Strategy 40 made $76K in the last 12 months. It has a Profit Factor of 1.62 and an annual drawdown of only 2.79%.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-40) · 2022-01-04 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/ea7c06b5-8fd1-4fbb-9709-c0e557db9f6b_1026x768.png)

**Scroll to the bottom for Column Definitions*

We found Strategy 40 while researching divergence theory — it builds on [Strategy 39](../2021-12-30-automated-trading-strategy-39/index.md). To be clear, a divergence is simply when the direction of the indicator diverges from the price trend.

As a quick reminder, our goal is to find the holy grail of automated trade strategy, but we’re also hunting for the attributes of a high performing strategy. So, a secondary goal is to see if we can increase profitability and/or reduce risk by building onto a previous strategy. For Strategy 40, we’re seeing what happens when we build on Strategy 39.

What we created as Strategy 40 has a much better performance than Strategy 39.

We saw:

- a decrease in max drawdown from **-3.24%** to **-2.79%**
- an increase in return on max drawdown from **648%** to **927%**
- an increase in % of winning trades from **54%** to **63%** (*Note: Strategy 40 has the second highest % of profitable or winning trades of all strategies.)*
- an increase in net profit from **$64K** to **$76K**
- an increase in the cumulative net income low from **$20** to **$1,315** *(read: the account value never fell below $1,315 from its original account value)*
- an increase in profit factor from **1.52** to **1.62**

Later on in the post we’ll continue this analysis with a few visuals. Specifically, we’ll look at what income distribution by:

- day (cumulative)
- day-of-week (net profit)
- hour-of-day (net profit)
- weekly (net profit)

can tell us about the performance of the strategy.

Perhaps the most interesting attribute of Strategy 40, as you will see in the **weekly income distribution chart**, is that there’s *always* a trend for profitable weeks, at least over the backtest period. In other words, the first profitable week after an unprofitable week was always followed by a second profitable week.

![](images/60ae112e-2f45-4294-b061-e154a6e5d741_1760x401.jpg)

This is an example of how, when combined with a day-of-week income distribution chart, we can greatly improve our timing for entry. You can use this as a way to identify the best weeks to trade or you can use it to find the “ideal time” for starting a strategy.

What is the “ideal time” to enter a strategy? The ideal strategy is one that never drops below the account value on the first day of trading. It starts making a profit on Day 1. The “ideal time” is a start time (day) that helps to achieve this.

We use the metric ‘cumulative net income low’ as a way to measure the strength of a strategy’s **day of entry**. We like to see strategies with a cumulative net income no lower than $0. Indeed, the low for Strategy 40 is $1,315. As you can see from the chart below, this means that the value of the account, **regardless of the starting account value**, never fell below $1,315.

![](images/ec42888e-a1dc-4639-b6de-d2b269650f6e_1759x402.jpg)

Again, this is due to timing or entry point more so than the strength of the strategy itself, but it shows the importance of timing in building account value. In the same way that it might be possible for a slower tennis player with a good serve to beat an agile tennis player with a mediocre serve, a good entry point is one of the most deterministic variables in the performance of an automated strategy.

Before getting into how you can use performance charts to help find the optimal day of entry, let’s review how to create Strategy 40. We’ll also provide a link to download the strategy (C#).

<!-- paywall-break: everything below was behind the subscriber paywall -->

## **Strategy 40 Description:**

As a quick refresher, Strategy 39 uses MACD in the extreme. That is, trades are only taken on the extremes (above **MACD 12** and below **MACD -18**). This is a good place to hunt for profitable divergence trades. These areas are illustrated in the picture below:

![](images/924a3d22-ca01-4c71-84c5-397df4afa3d5_1169x763.png)

So, we’re hunting for extremes. Specifically, we’re hunting for places to buy on an MACD cross down and places to sell on an MACD cross up. To read more about Strategy 39 as a foundation for Strategy 40, [click here](../2021-12-30-automated-trading-strategy-39/index.md).

Now let’s get into what makes Strategy 40 different.

Strategy 40 is the same as Strategy 39 in every way, except we’re changing the exit strategy. Instead of exiting the long/short when the MACD crosses above/below the MACD 0 line, we’re exiting the long/short when the MACD crosses above/below the MACD -2/2 line. Here’s another illustration:

![](images/8987ff98-87ad-4dc4-b320-afc2c2aa0c82_1169x763.png)

The ‘new exit on long’ is above MACD 0, and the ‘new exit on short’ is below MACD 0. When we set ‘new exit on long’ to 2 and the ‘new exit on short’ to -2, it improved drawdown, net profit, and profit factor, all while increasing the total number of trades.

This is Strategy 40—

**Enter Long:**

- When MACD Average is greater than 12
- When MACD crosses below MACD average

**Exit Long:**

- **When MACD crosses above 2**

**Enter Short:**

- When MACD Average is less than -18
- When MACD crosses above MACD average

**Exit Short:**

- **When MACD crosses below -2**

**Default Data Series: See [updated performance chart](../2021-08-06-strategy-descriptions/index.md).**

No exit on close

Again, it might seem counterintuitive to go long when MACD crosses below the average and to go short when MACD crosses above the average, but the opposite is true in the land of the extremes.

What happens when we add a stop loss of 25 and reduce the number of days in which the strategy trades? That’s what we’ll be looking at with Strategy 41 — to be published shortly.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)\

---

## **Download Strategy 40 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/Copy%20of%20Strategy%2040.zip "source: https://drive.google.com/file/d/1j398ojmet40_vRM0BMsdgHSTKYjTItO0/view?usp=share_link") (G-Drive)**

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what Strategy 40 looks like in chart form. It makes on average 1.65 trades per day, and has an average net profit of $302 per day or $183 per trade. That’s in contrast to Strategy 39 that made on average 1.60 trades per day, and has an average net profit of $254 per day or $159 per trade.

![](images/992b60ba-15c8-40b9-89a8-e5f3866e6da4_1761x683.jpg)

---

This is the cumulative profit of Strategy 40 over a 1 year period (11/1/2020 - 11/1/2021). It never falls lower than $1,315, but this is due to the day of entry (when you start the strategy) more so than the strength of the strategy. Still, it shows how ‘when you start’ a strategy can make all the difference in the world. We’ll discuss how you can use these charts to improve timing of entry in a moment.

![](images/92a23bab-bc52-4ee3-abbe-e2d482613155_1759x402.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Based on this chart, the strategy is profitable every day of the week except Friday. In Strategy 41, we’ll look at what happens when we tell the strategy to only trade Sunday through Thursday.

![](images/7a8d4e71-6b60-450d-aadc-d04cc609b4a9_1752x411.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day.

![](images/0eddb6a1-ac58-49a8-a88e-4d44e94d4446_1769x403.jpg)

---

Due to insights found in the [Mudder Report](../../the-mudder-report/README.md) (documentation of weekly strategy performance) we’ve decided to pay closer attention to weekly trends by adding a weekly chart to all strategy descriptions. We’re doing this for two reasons:

1. It might help with our weekly strategy selection process
2. It might help to determine the best time for entry, with the goal being a cumulative low greater than $0

In this case, the chart gives us an idea for what a normal high or low week looks like. It shows that there were more profitable weeks than unprofitable weeks, which is to be expected. From a trend perspective, it also shows that there’s always a trend for profitable weeks. In other words, the first profitable week after an unprofitable week was ***always*** followed by a second profitable week in the backtest. This is true for the following week as well. In other words, each profitable weekly trend lasted for at least 3 weeks. If this pattern holds, it could greatly improve our timing for entry.

Based on this weekly chart, as well as the performance charts above, it looks like the best time to start Strategy 40 is the Sunday or Monday after a new profitable week.

![](images/5b2769f7-2b22-4f8c-aff4-01963d2dc2a8_1760x401.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like this strategy. In addition to meeting 4 out of 7 of our criteria for the holy grail of automated trade strategy, it has the second highest % of profitable trades of all strategies at 63%.  In other words, it has the second highest number of winning trades as a percentage of total trades.

We’ve defined the holy grail of automated trade strategy as having the following attributes:

- Profit factor greater than 3
- **Annual drawdown less than 3%**
- **Annual return on max drawdown greater than 500%**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

At present, Strategy 40 only meets 4 out of 7 of our criteria (**marked in bold print**). This is better than Strategy 39, which only met 3 out of 7 of our criteria, but the hunt continues…

Our next three strategies will continue to build on divergence theory. We’ll also be looking at the use of creating variables to represent a certain price based on an event. This is an important command for divergence strategies because it allows us to compare prices based on a previous cross.

Please let us know if you have any suggestions/comments/questions by responding to this email or emailing us at automatedtradingstrategies@substack.com.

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

💬 [3 comments](comments.md)
