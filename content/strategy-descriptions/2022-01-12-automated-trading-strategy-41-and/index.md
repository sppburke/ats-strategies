---
title: 'Automated Trading Strategy: 41 & 41a'
subtitle: Strategy 41a (G) made $69K in the last 12 months. It has a Profit Factor of 3.11 and an annual drawdown of only 1.85%. We are close...
date: '2022-01-12'
updated: '2024-04-03'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-41-and
slug: automated-trading-strategy-41-and
post_id: 46330934
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '41'
- 41a
wordcount: 2884
comments: 2
reactions: 0
description: Strategy 41a (G) made $69K in the last 12 months. It has a Profit Factor of 3.11 and an annual drawdown of only 1.85%. We are close...
cover_image: images/cb36db2c-1e29-4141-995d-c5f371937ba9_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/Copy of Strategy 41.zip
  source: https://drive.google.com/file/d/1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/Copy of Strategy 41a.zip
  source: https://drive.google.com/file/d/1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/view?usp=share_link
---

# Automated Trading Strategy: 41 & 41a

*Strategy 41a (G) made $69K in the last 12 months. It has a Profit Factor of 3.11 and an annual drawdown of only 1.85%. We are close...*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-41-and) · 2022-01-12 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/ea7c06b5-8fd1-4fbb-9709-c0e557db9f6b_1026x768.png)

**Scroll to the bottom for Column Definitions*

We found Strategy 41 while researching divergence theory — it builds on [Strategy 40.](../2022-01-04-automated-trading-strategy-40/index.md) A divergence is simply when the direction of the indicator diverges from the price trend. So, a divergence strategy is a strategy that looks for divergence as an indication to take an action.

As a quick reminder, our goal is to find the holy grail of automated trade strategy, but we’re also hunting for the attributes of “the best” strategy. It’s important to remember that the most important attribute of “the best” strategy is the one that **you** feel personally comfortable with. We were reminded of this by the following comment from a subscriber:

![](images/5c420880-6954-444c-8bed-defd1c2e8e50_731x393.png)

This is so true. After all, comfort is indirectly correlated with risk, but some portion of that risk can be allayed with high performing risk metrics. So, instead of focusing on premium, we’re doing a deep dive into risk by looking at what happens to trade statistics when we add a stop loss to Strategy 40. We’re also going to restrict the number of days that we can enter a trade to the best performing days of the week. The following risk metrics will be used to discuss and compare the performance of Strategy 41 with its predecessor:

- lowest daily net profit (largest daily drop in net profit)
- cumulative daily low (largest drop from starting account value — when this is positive it means the account value never dropped below the starting account value)
- max drawdown (largest drop from highest account value)

These risk metrics can be confusing and even misleading if you don’t know how they apply to the strategy. We use them as a way to quickly:

- develop a tangible narrative around the strategy’s performance
- understand the impact of small changes in strategy formulation

I’m going to do my best to relate our findings to you in a way that gives these stats body.

### Strategy 41: Risk Mitigation Stats

Strategy 41 has some of the best risk mitigation stats we’ve seen. When thinking about risk metrics, the most important consideration is where you’re starting from. This is often a point of confusion for traders. For example:

- the **daily net profit loss** low for Strategy 41 was -$1,015. In other words, the *daily account balance* (the one that resets to $0 at the end of each trading day) never dropped more than -$1,015 on any given day.
- Strategy 41 also has a **cumulative net income** low of -$1,225, which means that the value of the total account never dropped more than -$1,225 from its *starting account value*.
- the **max drawdown** for Strategy 41 is also one of the lowest at 2.15% or $5,645, which means that the account value never dropped more than $5,645 from its *account high*.

If our starting account value is $50K, that means the daily account balance never dropped below $48,775 ($50,000 - $1,225) and on any given day it is unlikely that a loss will be more than $1,015 (daily loss low). We also know that the most the account value ever fell from an account high is $5,645 so if the account high after six months is $65K, it is unlikely that it will ever fall below $59,355 ($65,000 - $5,645) going forward. Again, this is my attempt at putting a story around the statistics to make them easier to digest.

The amount you need to trade is also inextricably linked to the riskiness of the strategy. So, when we’re thinking about how much we need to trade a strategy, we’re looking at max drawdown (plus a certain amount as a proxy for slippage and commissions). This is because max drawdown is looking at the most the strategy dropped from its **cumulative** **high**, rather than its **starting value**. The former is for the duration of the backtest, the latter is in relation to a single point in time—the starting value. They are both important, but in different ways.

In terms of trading the strategy for a year, because the daily cumulative low never went below -$1,225 from its starting value, you can start off with less than the max drawdown in your account, but you need to build your net profit to at least the max drawdown ($5,645 with a buffer for commissions and slippage) before you withdraw money from the account. In this way, you can look at max drawdown as a proxy for breakeven. This is also why we measure return based on max drawdown as opposed to max cumulative loss or starting account value.

Now let’s review Strategy 41 and 41a. As a quick reminder, when we created Strategy 40, we tightened parameters to increase performance variables across the board.

We saw:

- a decrease in max drawdown from **-3.24%** to **-2.79%**
- an increase in % of winning trades from **54%** to **63%**
- an increase in net profit from **$64K** to **$76K**
- an increase in profit factor from **1.52** to **1.62**

Strategy 41 is a risk optimization of Strategy 40, and Strategy 41a is essentially a risk optimization of Strategy 41.

**It is important to note that we did not optimize the hyper-parameters within the indicators.** ***That would result in overfitting.*** **Instead, we optimized the best place for the strategy to take trades.** That is, we didn’t optimize the forest, we optimized the path. Only time will tell if our logic holds, but Strategies 41 and 41a have narrowed the target area for the hunt (especially 41a G & H variation).

- Strategy 41a (G) made $69K in the last 12 months. It has a Profit Factor of 3.11 and an annual drawdown of only 1.85%.
- Strategy 41a (H) made $129K in the last 12 months. It only has 85 trades, but has a Profit Factor of 2.92 and an annual drawdown of 3.63%.

We’ll provide a performance chart with comparison metrics for all variations below.

Now let’s describe how to create each strategy and its variations. We’ll also provide a link to download both Strategies 41 and 41a (C#). All other strategy variations referenced here are based on these two strategies.

## **Strategy Descriptions: 41 & 41a**

<!-- paywall-break: everything below was behind the subscriber paywall -->

As a quick refresher, Strategy 41 is built on Strategy 39 and 40. Strategy 39 uses MACD in the extreme. That is, trades are only taken on the extremes (above **MACD 12** and below **MACD -18**). This is a good place to hunt for profitable divergence trades. These areas are illustrated in the picture below:

![](images/924a3d22-ca01-4c71-84c5-397df4afa3d5_1169x763.png)

So, we’re hunting for extremes. Specifically, we’re hunting for places to buy on an MACD cross down and places to sell on an MACD cross up. To read more about Strategy 39 as a foundation for Strategy 40, [click here](../2021-12-30-automated-trading-strategy-39/index.md).

[Strategy 40](../2022-01-04-automated-trading-strategy-40/index.md) was the same as Strategy 39 in every way, except we changed the exit strategy to move away from MACD = 0, specifically Long MACD = 2 and Short MACD = -2. Here’s an illustration of the change:

![](images/8987ff98-87ad-4dc4-b320-afc2c2aa0c82_1169x763.png)

Based on the day of week chart for Strategy 40, it looks like Fridays, on average, are unprofitable days. What happens if we tell the strategy to stop entering trades on Friday?

![](images/ba870cfd-a9a4-4df7-80cd-91c2781af358_2205x479.png)

While eliminating the worst performing day didn’t have much of an impact on the strategy with an unlimited stop loss, it had a large impact on the profit factor of the strategy with a stop loss of 25. In fact, it increased the profit factor from 1.49 to 1.63. We refer to this strategy as Strategy 41.

### Strategy 41 Description —

**Enter Long:**

- When MACD Average is greater than 12
- When MACD crosses below MACD average
- Do not trade Friday

**Exit Long:**

- **When MACD crosses above 2**

**Enter Short:**

- When MACD Average is less than -18
- When MACD crosses above MACD average
- Do not trade Friday

**Exit Short:**

- **When MACD crosses below -2**

**Default Data Series: See [updated performance chart](../2021-08-06-strategy-descriptions/index.md).**

**No exit on close, Stop loss of 25**

**You can test the strategy by duplicating backtest results.*

Here’s the new day of week performance chart for Strategy 41:

![](images/75469318-3a3a-4b53-a22d-62d8ff5cf17f_1760x398.jpg)

This is great, but now Sunday is negative. Remember, trades don’t exit on close for this strategy AND the exit strategy is not restricted by day of week, so we’re going to see *some* trades exit on days that the strategy is not entering trades on. What happens when we don’t enter trades on Sunday? This is the new day of week performance chart:

![](images/dce46013-7630-4b47-a0ea-c340bd411054_2206x431.jpg)

Much better. We’re going to refer to this strategy as Strategy 41a.

### Strategy 41a Description —

**Enter Long:**

- When MACD Average is greater than 12
- When MACD crosses below MACD average
- Do not trade Sunday and Friday

**Exit Long:**

- **When MACD crosses above 2**

**Enter Short:**

- When MACD Average is less than -18
- When MACD crosses above MACD average
- Do not trade Sunday and Friday

**Exit Short:**

- **When MACD crosses below -2**

**Default Data Series: See [updated performance chart](../2021-08-06-strategy-descriptions/index.md).**

**No exit on close, Stop loss of 25**

**You can test the strategy by duplicating backtest results.*

---

## **Download Strategy 41 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/Copy%20of%20Strategy%2041.zip "source: https://drive.google.com/file/d/1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/view?usp=share_link") (G-Drive)**

## **Download Strategy 41a for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/Copy%20of%20Strategy%2041a.zip "source: https://drive.google.com/file/d/1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/view?usp=share_link") (G-Drive)**

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what Strategy 41 looks like in chart form. It makes on average 1.57 trades per day, and has an average net profit of $110 per day or $70 per trade.

![](images/0d6a5c50-9285-48e9-945c-fe53c3d60b20_1755x683.jpg)

---

This is the cumulative profit of Strategy 41 over a 1 year period (11/1/2020 - 11/1/2021). It never falls lower than -$1,225, but this is due to timing (when you start the strategy) more so than anything else.

![](images/932cd92e-d865-4b60-a970-e9965fac00a9_1761x401.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Based on this chart, the strategy is profitable every day of the week except Friday.

![](images/75cd87c4-d5b2-4113-8505-31a387e292db_1760x398.jpg)

In Strategy 41a, we turned off the ability for the strategy to enter trades on Sunday or Friday. This is how Strategy 41a breaks down on a day-of-week basis:

![](images/bf95411a-9baf-42d8-9e66-052ea2c74722_2206x431.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day. It looks like there may be an opportunity to restrict trades to the middle of the day.

![](images/5a876bef-26e9-44b1-b68d-857ac250acb4_1765x389.jpg)

---

Due to insights found in the [Mudder Report](../../the-mudder-report/README.md) (documentation of weekly strategy performance) we’ve decided to pay closer attention to weekly trends by adding a weekly chart to all strategy descriptions. We’re doing this for two reasons:

1. It might help with our weekly strategy selection process
2. It might help to determine the best time for entry, with the goal being a cumulative low greater than $0

In this case, the chart gives us an idea for what a normal high or low week looks like.

This is the **weekly** profile of Strategy 41.

![](images/999cefea-c88d-4d67-8a50-9437f706c65e_1755x402.jpg)

*Strategy 41 weekly net income distribution*

As you can see, the strategy never loses more than $1,520 in any **one week**. This is in contrast to Strategy 40, which had a max weekly low of $5,300 over the backtest period.

![](images/1d8bb980-a1ff-42f6-9717-04791722ba39_1760x401.jpg)

*Strategy 40 weekly net income distribution*

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like these strategies. It serves as a reminder that risk is always on the other side of reward. In particular, we hope it shows how small changes in strategy formulation can change the performance of a strategy.

Strategy 41 fits much of our criteria for the holy grail of automated trade strategy, and has a **drawdown of only 2.15%.** We’ve defined the holy grail of automated trade strategy as having the following attributes:

- Profit factor greater than 3
- **Annual drawdown less than 3%**
- Annual return on max drawdown greater than 500% (almost at 493%)
- Maximum daily net loss of -$1,000 (almost at -$1,015)
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

At present, Strategy 41 only meets 3 out of 7 of our criteria.

The biggest issue with Strategy 41 (B) is the low net profit. This is the tradeoff with risk mitigation — like any insurance policy, it costs money. So we decided to create Strategy 41a (C) — performance was better, but only by a small amount. So, we decided to optimize Strategy 41a on the stop loss and found that 9 ticks (E) and 45 ticks (D) performed better than 25 ticks as a stop loss (see below for variation performance). We even looked at Strategy 41a with an optimization on exit strategy (G). Finally, we came full circle to see how Strategy 41a would perform without a stop loss, but *with* an optimization on exit strategy (H). The performance of these variations is below:

![](images/bb87af22-3f06-4003-9c19-713b62546725_1677x440.png)

- Looking at Strategy 41a (E) with an optimized stop loss, we see a strategy with 431 trades and a stop loss of 9 ticks. It only made $21K for the year, but has a profit factor of 2.17 and never had a daily profit lower than -$405. It also has an incredibly low drawdown at .89%, which is phenomenal.

- Another gem (approaching holy grail status) is Strategy 41a (G) with an optimized exit strategy. Trade count drops to 280, which is still above the holy grail requirement. Max drawdown is only 1.85%, which meets the holy grail requirement. Return on max drawdown is an amazing 1,158% and it has a profit factor of 3.11. While it wins less than 7% of its trades, the net profit is still an astounding $69,510 and the cumulative net profit never drops below -$2,125. This is incredibly hard to do with a stop loss in place.
- Finally, we have a variation that only made 85 trades for the year (Strategy 41a (H)), but had a net profit of $129,885 and a profit factor of 2.92. Note, drawdown is higher.

So where does this leave our hunt? Variation G wins — it meets 5 out of 7 of our criteria. We are close, but the hunt continues.

Our next strategy will continue to build on divergence theory, but we’re going to work off a completely different command structure. We’ll be looking at the use of creating variables to represent a certain price based on a previous event. This allows us to **compare prices** at a **divergent event** and then to use the outcome of that comparison as the basis for entry. We’ve been working on this strategy for the last 3 months and finally had a breakthrough.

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
