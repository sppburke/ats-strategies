---
title: 'Automated Trading Strategy #51'
subtitle: Strategy 51 has a total portfolio net profit of $151K with an average profit factor of 3.55.
date: '2022-07-15'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-51
slug: automated-trading-strategy-51
post_id: 64086838
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '51'
wordcount: 2129
comments: 0
reactions: 0
description: Strategy 51 has a total portfolio net profit of $151K with an average profit factor of 3.55.
cover_image: images/edcf390c-fe4d-4493-b3c9-208b2dd04032_1157x397.jpg
downloads:
- file: downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/Copy of Strategy51.zip
  source: https://drive.google.com/file/d/1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/view?usp=share_link
---

# Automated Trading Strategy #51

*Strategy 51 has a total portfolio net profit of $151K with an average profit factor of 3.55.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-51) · 2022-07-15 · Strategy Descriptions · paid subscribers

*There is no guarantee that any strategy will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. **Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent performance chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/37fd3362-eff4-4699-bf55-a159cde27faf_1701x951.png)

Today, we’re introducing Strategy 51. As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

When used as a portfolio strategy, Strategy 51 meets 6 out of 7 of these attributes.

Strategy 51 is a continuation of [Strategy 50](../2022-07-07-automated-trading-strategy-50/index.md). The primary issue with Strategy 50 is one of low net income. So, the goal of Strategy 51 was to figure out a way to boost net income.

How much did we boost income?

Well, there are two ways to boost net income:

1. by using the strategy as a portfolio strategy based on the highest performing assets (futures contracts in this case)
2. by increasing the number of contracts we use on each trade

You may think that both options necessarily increase risk, but they don’t. In fact the former diversifies your risk and the latter minimizes risk while maximizing profit. I’ll give you an example of how that plays out trade-by-trade in a moment.

So for Strategy 51 we decided to both: increase the number of contracts, and incorporate those contracts into a portfolio strategy based on the highest performing assets.

The first step in our testing process is to run a standard backtest over a one year period. In this case the period is July 1, 2021 to July 1, 2022.

What did the standard backtest yield? This is the performance of the portfolio with the use of only one contract. It shows that we have a total portfolio net profit of $151K and an average profit factor of 3.55 on 590 trades. Average max drawdown is only $1,585, and on average 68% of the trades are profitable.

![](images/b21a936e-7a0d-4e67-9d1a-41776b9893fd_1030x387.png)

This is the performance of the portfolio with the use of up to 5 contracts per instrument based on our risk management system.

![](images/ca6e2878-a7f3-4f2f-9561-1ebea2d39d0b_1036x375.png)

It shows that we have a total portfolio net profit of $656K and an average profit factor of 3.71 on 600 trades. Average max drawdown is only $6,679, and on average 67% of the trades are profitable.

Each contract has been optimized based on a minute-based data series between 1 and 60. What we discovered over the last two months, and discussed in the [July portfolio update](../../newsletter/2022-07-14-automated-trading-strategies-july/index.md), is that unlike optimizing indicator parameters, optimizing minute-based data series does not appear to result in overfitting, so we expect to see these results going forward.

The next test is a backtest using high order-fill, however, you can’t run this test when you’re using more than one underlying contract, which is what we’re doing with Strategy 51. So we had to skip to the next test: market replay.

Market replay results are more accurate than both standard and high order-fill results because there’s more data — more data equates to 1) a better simulation of the market, and 2) a better understanding for how the strategy will perform in the live market.

Unfortunately, due the size of data for market replay it is difficult and time consuming to run market replay data for a year so we just ran it for two weeks from 6/27/2022 to 7/14/2022. The results matched the backtest, which is to say — there were *no trades made over the last two weeks*. The same is true for the simulated live account. We will continue to track this portfolio in the Mudder Report. This isn’t surprising because according to the standard backtest the last trade was made on June 7.

Now, I’m going to get into how to recreate Strategy 51. The strategy is also available for download (C#) below.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### Strategy 51 Description:

We found Strategy 51 as a continuation of our research on divergence theory. It builds on [Strategy 50](../2022-07-07-automated-trading-strategy-50/index.md) and uses variables to represent prices and MACD values at a previous cross up and/or down. For an overview on creating variables, start with the [Strategy 43](../2022-02-15-automated-trading-strategy-43-and/index.md) description. We also explain why we’re using MACD to find the slow moving trend.

These are the variables and actions we created for Strategy 51. Note that the underlying contract is the 60 minute RTY futures contract for all variables.

**Strategy 51** is the same as Strategy 50, but it adds a risk management system. We first introduced how to create this system with [Strategy 45](../2022-03-16-automated-trading-strategy-45/index.md).

First let’s review the variables

### Variables

The first variable is the previouscrossupbid:

- **PreviousCrossupBid** = The bid price the last time the MACD crossed above the MACD average on the 60 minute RTY.

![](images/1fecfe46-d343-41fe-a004-2f496bfbe7bc_830x611.png)

The second variable is the previouscrossdownbid:

- **PreviousCrossdownBid** = The bid price the last time the MACD crossed below the MACD average on the 60 minute RTY.

![](images/7bfd48d6-0198-4b45-9fce-b3be436ba6d9_826x612.png)

The third variable is the previouscrossaboveMACD:

- **PreviousCrossaboveMACD** = The value of MACD the last time the MACD crossed above the MACD average on the 60 minute RTY.

![](images/53696052-54d5-4b52-9800-e3d3582049b6_819x607.png)

The fourth variable is the previouscrossdownMACD:

- **PreviousCrossdownMACD** = The value of MACD the last time the MACD crossed below the MACD average on the 60 minute RTY.

![](images/6e8829fb-79cd-4f55-bc65-51ec4273c6e6_826x611.png)

Then we can use these variables to create the following command structure for Strategy 51.

### Strategy 51 Command Structure

**Enter Long when:**

![](images/878a2575-a361-4a75-92aa-d5c491d6b761_826x608.png)

- Current bid for 60 minute RTY is greater than the **PreviousCrossdownBid variable**
- MACD for the 60 minute RTY crosses above MACD Avg for the 60 minute RTY
- Current MACD for the 60 minute RTY is less than **PreviousCrossdownMACD**
- **PreviousCrossaboveMACD < PreviousCrossdownMACD**

**Exit Long when:**

![](images/ab39e1e5-8466-4860-93b6-fec9cb1935f5_820x614.png)

- MACD for the **default data series** crosses above MACD Avg for the **default data series.**

***Additional parameters:***

- Time period varies by contract, see performance chart above for the time series used to create performance results.
- Limitlong and Limitshort = 0

#### Strategy 51 Risk Management System

Now let’s get into the risk management system. We first introduced how to create this system with [Strategy 45](../2022-03-16-automated-trading-strategy-45/index.md). The system is based on a cumulative net profit that connects the number of contracts traded to system performance. To do this we created another variable referred to as “Order Quantity”. We then created four inputs to connect to this variable. They are:

- Two_Contract_Minimum: $200
- Three_Contract_Minimum: $300
- Four_Contract_Minimum: $400
- Five_Contract_Minimum: $500

Next, we want to create the “Order Quantity” variable and then connect that variable to an input based on the cumulative net profit of the system. Here’s an example of how we connected the “Two_Contract_Minimum” input to the “Order Quantity” in the Conditions and Actions window:

![](images/c04673eb-77a6-4ed0-b54b-5f94cd011662_604x548.png)

Now, instead of only using 1 contract through the duration of the system, it uses 2 contracts once the strategies cumulative net income hits $200, 3 contracts once the strategy cumulative net income hits $300, 4 contracts once the strategy cumulative net income hits $400, and 5 contracts once the strategy cumulative net income reaches $500. It will also level down with cumulative net income.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 51. It is the culmination of several attributes that we’ve found to perform well. We’re giving Strategy 51 a backtest score of 5, which is pretty high for a strategy with an average time in the market over 100, but since we’re unable to perform a high order-fill backtest, we’re adding a buffer for caution. Again, we’ll be tracking this portfolio live in the Mudder Report so we’ll get an idea for how the strategy performs live over time.

It’s also important to note that when we look at each individual contract compared to the same strategy run without the risk management system, the risk is the same, if not lower. This means you trade more contracts (increase profitability) without having to worry about increasing risk.

Based on the standard backtest, this is the best strategy I’ve seen. Strategy 51 meets six out of seven attributes on our holy grail list of attributes:

- **Profit factor greater than 3**
- **Annual drawdown less than 3%**
- **Annual return on max drawdown greater than 500%**
- ~~Maximum daily net loss of -$1,000~~
- **Avg Daily profit greater than $1,000**
- **Less than 5,000 trades annually (297)**
- **More than 253 trades annually (297)**

Clearly we like Strategy 51. We are close, but the hunt continues…

The next step is to run the portfolio strategy on a simulated live account on a virtual server located in Chicago (the closer you can get to the actual exchange, the better), which is what we’re doing now. We started the live test on 7/11. Over the next few months we’ll know if this strategy is actually as good as the standard backtest suggests it is. It’s too soon to tell just yet, but subscribers can follow results of this portfolio in the Mudder Report.

What’s up next? Strategy 52 (coming out August 1) is our first strategy based on Bollinger Bands. Preliminary tests are showing an annual profit factor of ~2.58. If you have any questions or feedback for us, let me know.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy 51 for NinjaTrader 8 (C#):**

### [Strategy 51](../../../downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/Copy%20of%20Strategy51.zip "source: https://drive.google.com/file/d/1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/view?usp=share_link")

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
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
- **Backtest Risk Score** - The backtest risk score is a score we give each strategy as an assessment of backtest risk. Backtest risk is a function of negative slippage. Slippage is any deviation from the backtest results. Ideally, we want a backtest score of 1, but certain factors like volatility, net income per trade and the amount of time the trade stays in the market can increase the score. Strategies with a high backtest score may need additional help to work in live simulated trading. For example, adding a limit order or increasing the frequency on the data series can help.
