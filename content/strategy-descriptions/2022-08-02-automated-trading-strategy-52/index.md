---
title: 'Automated Trading Strategy #52'
subtitle: 'Today we’re introducing Strategy #52 on ATS, and Strategy #7 on ATS Mini.'
date: '2022-08-02'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-52
slug: automated-trading-strategy-52
post_id: 65633613
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '52'
wordcount: 2293
comments: 8
reactions: 1
description: 'Today we’re introducing Strategy #52 on ATS and Strategy #7 on ATS Mini.'
cover_image: images/89d7b91f-89b3-47b4-808e-e449bbb47457_1013x769.png
downloads:
- file: downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/Copy of Strategy52.zip
  source: https://drive.google.com/file/d/1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/view?usp=share_link
---

# Automated Trading Strategy #52

*Today we’re introducing Strategy #52 on ATS, and Strategy #7 on ATS Mini.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-52) · 2022-08-02 · Strategy Descriptions · paid subscribers

*There is no guarantee that any strategy will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. **Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent performance chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/8f9009e0-6990-4b46-8418-a60694c92cdd_1570x914.png)

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

Today, we’re introducing Strategy 52 on [ATS](../../README.md) and Strategy 7 on [ATS Mini](https://atsmini.substack.com/).

Over the last 18 months we’ve learned a lot about automated trade strategy. We’ve learned what works and what doesn’t. Perhaps the hardest lesson of all — backtests aren’t always accurate. After all, without the backtest function, we would have to test all strategies live, which means we’d probably run out of time and money before finding the holy grail. I’m sure many similar expeditions have suffered this fate.

So, it is the backtest function that allows us to be on the hunt without getting killed. It is a kind of shield **if used correctly**.

![](images/89d7b91f-89b3-47b4-808e-e449bbb47457_1013x769.png)

**Picture taken from the award winning documentary My Octopus Teacher. This amazing octopus has found an ingenious way to use shells to form a shield.**

We’ve used our mistakes to make us stronger. Every failure has been twisted into a lesson. Today, our strategies cater to the limitations and strengths of NT8’s backtest engine. That’s essentially what we’ve been doing over the last 4 months — *developing a strategy for creating a strategy within a simulation*. This has led to an appreciation for portfolio-based strategies that use multiple instruments over various time-based periods. In general, the longer the time period, the better. This is our shield within the backtest. We’ve found that it not only reduces alpha decay, but backtest risk as well.

In addition to a certain set of attributes that improve performance, we’ve also found that certain strategic concepts work better than others. In particular, strategies that exploit the extremes. In other words, we’ve noticed that strategies that signal orders in extreme trading conditions tend to perform better over time. They also tend to perform well across multiple contracts. Since these strategies produce fewer trade signals, the use of multiple contracts increases the diversification of trades, which reduces risk.

We’re publishing Strategy 52 as a portfolio based on 10 contracts:

- 6B - British Pound, 29 minutes
- 6E - Euro, 65 minutes
- CC - Cocoa, 44 minutes
- CL - Crude Oil, 58 minutes
- ES - E-Mini S&P 500, 49 minutes
- GE - Eurodollar, 35 minutes
- HG - Copper, 43 minutes
- KC - Coffee, 41 minutes
- NQ - E-Mini NASDAQ 100, 60 minutes
- ZN - 10Year Note, 27 minutes

Each instrument is optimized based on a minute based time series. The data series is the first number in the Parameters column. So the time series for 6B is 29 minutes, the time series for 6E is 65 minutes, the time series for CC is 44 minutes, and so on.

![](images/1bb25f26-83f2-4548-8d2d-f220944b7b2f_1061x290.png)

You can trade any of these contracts alone, i.e., only trade NQ, or together as a portfolio as we’ve done.

In total, there are 359 total trades with a net profit of $209K and profit factor of 2.88. You’ll also notice that the number of profitable trades is 42%, which is low. This is because Strategy 52 has an average win/loss ratio of 3.49. That means the average winning trade is 3.49x more than the average losing trade. Here’s a look at the performance summary:

![](images/c3058f37-c022-47c4-8955-ef199cbc8938_886x861.png)

You’ll notice the average losing trade is $600 while the average winning trade is $2,092. You’ll also notice that the Average MAE is $762 compared to an average MFE of $1,834 (for an overview of MAE, MFE statistics, click [here](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md)). All together, this is telling us that this strategy is ***very good at cutting losses and increasing gains***. I’ll talk about how and why that is in the strategy description.

Now, let’s get into how to recreate Strategy 52. I’ll also show you the command structure within Ninjatrader 8’s strategy builder. The strategy is also available for download (C#) below. Remember, you can test all strategies by duplicating our backtest results above and if you need help, just send me an email.

*For links to all strategies available within the ATS subscription, click [here](../2021-08-06-strategy-descriptions/index.md).*

*For links to all strategies available within the ATS Mini subscription, click [here](https://atsmini.substack.com/p/ats-mini-strategy-links).*

---

### Strategy 52 Description

Strategy 52 is a simple strategy. Our preliminary testing (standard backtests, market replay and live simulated) are very promising.

<!-- paywall-break: everything below was behind the subscriber paywall -->

It is the first strategy in which we’ve used Bollinger Bands. Bollinger Bands consist of a moving average (MA) with an **upper band** at *K* times a standard deviation above the moving average (MA + *Kσ*), and a **lower band** at *K* times a standard deviation below the moving average (MA − *Kσ*). The goal of Strategy 52 is to buy/sell when price goes above/below the upper/lower bands.

For example, if the price falls below the lower band, it creates a sell signal, and then when price pushes above the lower band it exits the trade with a buy to cover. This is why losses are small and profits are large. Here’s an example:

![](images/5b0ca061-df61-4bb4-93e0-79b5fb5e1af1_1342x853.png)

As you can see, the first trade is a loss, but the loss is small at $585. The trade enters because price drops below the lower band, and then quickly exits when it pushes back above the lower band. The second trade of the day is a win with a profit of $3,185. The trade enters a short because price drops below the lower band, and then stays in the trade until the price finally pushes above the lower band.

We’ve found that extremes perform better over time, especially when those extremes are identified on high time period charts. The more extreme the better in terms of profit factor, but you also reduce trade count. The trick is to find a nice middle ground. So, we’re going to set standard deviation to 3, and the period to 150.

#### Strategy Command Structure

**Enter Long**

- Current bid price greater than the Upper Bollinger Band (150 period, 3 standard deviations)
- Middle Bollinger Band 1 bar ago is less than current Middle Bollinger Band

**Exit Long**

- Closing price is less than the Upper Bollinger Band (150 period, 3 standard deviations)

**Enter Short**

- Current ask price less than the Lower Bollinger Band (150 period, 3 standard deviations)
- Middle Bollinger Band 1 bar ago is greater than current Middle Bollinger Band

**Exit Short**

- Closing price is greater than the Lower Bollinger Band (150 period, 3 standard deviations)

*Parameters:*

- BollingerPar: 150
- Standev: 3
- Time Period: Varies by contract type
- Contract type: Various as shown in the performance chart above

In addition to this fundamental strategy, we’ve also placed a risk management system within the strategy that connects the number of contracts traded to system performance (cumulative net income). To do this, we created a variable referred to as “Order Quantity”. We then created four inputs to connect to this variable. They are:

- Two_Contract_Minimum: $200
- Three_Contract_Minimum: $300
- Four_Contract_Minimum: $400
- Five_Contract_Minimum: $500

*Note: You can disable the risk management system, thereby never going above 1 contract, by creating a very high two contract minimum, like $1 million.*

The next section shows you how to recreate the strategy using NT8’s strategy builder. This is how to recreate each tab:

**Inputs and Variables**

![](images/42fa7363-72e7-4f80-92fd-f24d897defb6_827x654.png)

The last four inputs (Two_Contract_Minimum, Three_Contract_Minimum, Four_Contract_Minimum, Five_Contract_Minimum) and the Variable “Order Quantity” are related to the risk management system and will be used with the Conditions and Actions section.

**Conditions and Actions**

The first four tabs of the conditions and actions section must be the risk management system in order for it to work properly. The first tab sets a minimum cumulative net income for two contracts.

![](images/ae50dbd7-108c-41f7-a6c7-21b8c412a51d_824x653.png)

The second tab sets a minimum and maximum cumulative net income for three contracts.

![](images/b2346206-1a13-4c6d-8bde-e8509e724143_819x647.png)

The third tab sets a minimum and maximum cumulative net income for four contracts.

![](images/1a4578c5-e2f1-419f-9730-ba73730a93be_825x653.png)

The fourth tab sets a minimum and maximum cumulative net income for five contracts

![](images/fa3eac5f-b307-420a-be0e-d92871c7d5f9_825x653.png)

The fifth tab sets a maximum cumulative net income for five contracts, which is the highest number of contracts for the strategy.

![](images/8382e227-578c-4525-9f07-39734f606d17_811x649.png)

The next 4 tabs are signal tabs that introduce the strategy as described above. You’ll notice that we substituted the default order quantity with the “Order Quantity” variable we created.

**Enter Long**

![](images/e4b95742-5ba0-4eb9-8419-95e091a8ecfd_824x653.png)

**Exit Long**

![](images/4bc584d3-8ef9-42ec-9fdf-76e6f3ed6946_823x645.png)

**Enter Short**

![](images/46983267-673e-449f-a87d-e5706a092b15_822x645.png)

**Exit Short**

![](images/8c9295e0-de03-4e73-b292-6608daf9cd24_821x651.png)

Now, instead of only using 1 contract through the duration of the system, it uses 2 contracts once the strategy’s cumulative net income hits $200, 3 contracts once cumulative net income hits $300, 4 contracts once cumulative net income hits $400, and 5 contracts once the cumulative net income reaches $500. **It will also level down with cumulative net income.** You can change the cumulative net income minimums as you see fit, but we’re finding that low minimums create higher profit/lower loss opportunities.

---

#### **What’s up next?**

Most strategies don’t perform the same in all markets. The few that do tend to rely on market extremes. Strategy 52 is a strategy that relies on extremes. Extremes provide opportunities regardless of the market, but they are generally found in trending or directional markets rather than sideways markets. This is the case with Strategy 52 as well. It’s one of our favorite strategies because it has a built in 3.5x win/loss rate. The higher the standard deviation, the greater the rate.

In addition to extremes, a trader could also make a lot of money by being able to identify when a strategy is trending or moving sideways. This is very hard to do, but we’re exploring ways to do it with Strategy 53. In particular, we’re comparing the rate of change (ROC) of price and the ROC of volume as a way to identify trending opportunities.

Strategy 53 will be published on August 15. I’ll also be publishing a general update for all subscribers on Sunday, August 7. It will tell you where we are in the hunt and provide a quick overview of what’s to come over the next five months.

If you have any questions or feedback for us, let me know.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy 52 for NinjaTrader 8 (C#):**

### [Strategy 52](../../../downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/Copy%20of%20Strategy52.zip "source: https://drive.google.com/file/d/1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/view?usp=share_link")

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

---

💬 [8 comments](comments.md)
