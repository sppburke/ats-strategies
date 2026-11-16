---
title: 'Automated Trading Strategy #59'
subtitle: 'In 1-yr Strategy 59 net a profit of $174K on a portfolio of equity-based futures. Portfolio profit factor is 4.39, and 73% of trades are profitable. '
date: '2022-12-16'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-59
slug: automated-trading-strategy-59
post_id: 90863094
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '59'
wordcount: 1609
comments: 0
reactions: 1
description: In 1-yr Strategy 59 net a profit of $174K on a portfolio of equity-based futures. Portfolio profit factor is 4.39, and 73% of trades are profitable.
cover_image: images/d2ec4e88-b1fc-43ea-978b-c820706fe07c_2204x591.png
downloads:
- file: downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf
  source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/Copy of Strategy 59.zip
  source: https://drive.google.com/file/d/1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/view?usp=share_link
---

# Automated Trading Strategy #59

*In 1-yr Strategy 59 net a profit of $174K on a portfolio of equity-based futures. Portfolio profit factor is 4.39, and 73% of trades are profitable.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-59) · 2022-12-16 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. See below for the most recent performance chart, which provides:

- the strategy,
- the instrument to use for the strategy and the data series (all of our strategies are backtested on a minute-based data series from 1 - 60)
- the parameters,
- the trade count, and
- the max drawdown.

The max drawdown is the cumulative drawdown, not absolute. In other words, it is the most the account balance has ever fallen from its high (not $0), which is why we use ***it*** to calculate return rather than *absolute* drawdown.

You’ll also find the percentage of profitable trades, net profit (broken down by gross profit and loss), along with a few stats like # of trades per day, profit per day, profit per trade and profit factor.

The performance chart below is based on backtest results from December 1, 2021 to December 1, 2022.

![](images/936272ec-2229-4235-a4b5-f14080b2cb72_1878x685.png)

![](images/2a3ca2c7-593a-4bbf-943d-d37ec8432f6d_1883x663.png)

![](images/fae6023d-64b1-4011-b618-e87a766e51a3_1882x666.png)

![](images/fd0ae1d2-6178-4e61-87f3-dc85d864d4c7_1882x262.png)

*Click [here](../../../downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf "source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link") for the pdf*

For links to all strategies click [here](../2021-08-06-strategy-descriptions/index.md).

---

---

We usually focus our process on capturing strategies that are based on market structure rather than just indicators. We may use indicators to capture the action, but the rationale behind the action is market driven. This requires more knowledge of markets than programming, which is our groove. In this way, I like to think of our strategies as being more ‘automated’ than ‘algorithmic’.

That being the case, Strategy 59 is the most “algorithmic” strategy we’ve ever published because it came about by merging three other *indicator-based* strategies together.

We’ve tracked these three strategies over time using both backtests and real-time tests. In the weekly Mudder Report, **these three strategies perform well, but never in the same week**.

So, we know the following about these three strategies: they are profitable based on backtest and real-time results, but never at the same time.

The three strategies I’m referring to are:

- [Strategy 2](../2021-01-14-automated-trading-strategy-2/index.md)
- [Strategy 3](../2021-01-14-automated-trading-strategy-3/index.md)
- [Strategy 6](../2021-01-14-automated-trading-strategy-6/index.md)

Incidentally, all of these strategies are available for [ATS Mini](https://atsmini.substack.com/) subscribers as well.

For Strategy 59, we merged all three strategies together and got the following results:

![](images/723cb4c2-103f-49ae-a2a2-3bdbbe98eff5_1310x281.png)

*Results are based on a 1 year backtest and optimized based on a 1-60 minute data series. The data series used for the instrument is in the second column.*

Strategy 59 nets a profit of $174K on a portfolio of equity-based futures. Portfolio profit factor is 4.39, and 73% of trades are profitable. If we isolate the NQ contract we see a profit factor of 3.90 on 77% of profitable trades.

These are great preliminary results. One of the biggest lessons of our real-time test over the last 12 weeks is that ***a high percentage of profitable trades is just as critical as a high profit factor and Strategy 59 has both.***

This is what the strategy looks like in chart form over a 17-day period. Keep in mind, this is just one contract that closes at the end of the trading session.

![](images/a9eab897-0807-4e15-b407-cd31e1e640a7_2204x591.png)

*NQ 45 minute*

---

### Strategy 59: The Merge

Now let’s talk about how to create this strategy. It takes a little more finesse than just merging all three together.

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### The process:

The first step was to combine all of the conditions and actions on the long tab for all three strategies and then to do the same for all the conditions and actions on the short tab. Then, we optimized each strategy from 1 to 60 on the NQ contract. For Strategy 2, it was the 31 minute chart. For Strategy 3, it was 120 minute chart. For Strategy 6, it was 35 minute chart. See below for the additional data series we had to add to the Additional Data tab:

![](images/f847bf1a-24e2-4d34-9e23-e14c8e9eabbf_823x546.png)

Then we added the only parameters for all three strategies to the Inputs and Variables tab.

![](images/e7917e23-c1ce-4658-bb56-09767d362436_825x551.png)

Now, we have the first tab of the Conditions and Actions sections:

![](images/ce9b6856-7752-40ac-880f-6df3021ba760_824x554.png)

As you can see, it starts out with Strategy 6, then adds Strategy 3 and then 2.

IMPORTANT: You will also notice that only Strategies 3 and 2 (last three lines in the Conditions and Actions section) have an embedded data series. Strategy 6 uses the *default data series*, which allows us to optimize the entire strategy. Instead of optimizing the data series for all three strategies we’ve embedded 2, and 3 with the optimal minute based NQ chart, and will optimize 6. This approach allows for better performance overall.

And, this is the second tab (Short command). The same goes for the second tab with regard to the embedded data series.

![](images/816ca5b5-150d-4a7a-9a08-b76c1e27c4c2_822x545.png)

### Strategy 59 Description, Command Structure & Download (C#)

#### Command Structure:

**Enter Long** -

- When Double Stochastics (DS) with an Polarized Fractal Efficiency Indicator (PFE) input series, is greater than 90
- Double Stochastics (DS) is rising
- When MACD (MACD plot) is greater than MACD (Avg plot)
- When ADX crosses above ADXR
- When the Polarized Fractal Efficiency Indicator (PFE) is Rising (Use 14 as the period and 10 as the Smooth statistic)

**Enter Short** -

- When Double Stochastics (DS) with an Polarized Fractal Efficiency Indicator (PFE) input series, is less than 10
- Double Stochastics (DS) is falling
- When MACD (MACD plot) is less than MACD (Avg plot)
- When ADX crosses below ADXR
- When the Polarized Fractal Efficiency Indicator (PFE) is Falling (Use 14 as the period and 10 as the Smooth statistic)

***Additional details:***

- *ADXR bottom: 14*
- *ADXRtop: 10*
- *ADXtop: 14*
- *MACD1: 12*
- *MACD2: 26*
- *MACD3: 9*
- Data Series: NQ, 45 minute. See performance chart for variations. You can run this strategy on any instrument, but it will perform better on equities.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 59. It is the most ‘algorithmic’ strategy that we’ve published in that it is not based on any principal of trading or market structure. All we know for certain is that all of its components are profitable.

Future research on Strategy 59 includes:

- Replacing the embedded data series (based on NQ optimization from 1 - 60 minutes) with the best optimizations for each **instrument**. For example, instead of using the highest performing NQ contract, use the highest performing **instrument** for that Strategy.
- Instead of setting the Actions and Conditions page to All, set to Any. You will have **many** more trades, but you will also have many more opportunities to concentrate/focus your trading to the best performing time of day or day of week.
- Backtest the strategy on other futures classes, including energy, agricultural, interest rate, Crypto and FX futures.

The hunt continues…

Strategy 60 will be published on January 1. If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 59 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/Copy%20of%20Strategy%2059.zip "source: https://drive.google.com/file/d/1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/view?usp=share_link") (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

*Performance Chart Column Definitions:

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
