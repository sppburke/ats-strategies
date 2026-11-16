---
title: 'Automated Trading Strategy #56'
subtitle: Strategy 56 is profitable 62% of the time. It made $72K based on a 1 year backtest period using 1 NQ contract. It has a profit factor of 1.96 and a Sortino ratio of 1.88.
date: '2022-10-23'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-56
slug: automated-trading-strategy-56
post_id: 79840072
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '56'
wordcount: 2451
comments: 0
reactions: 2
description: Strategy 56 is profitable 62% of the time. It made $72K based on a 1 year backtest period using 1 NQ contract. It has a profit factor of 1.96 and a Sortino ratio of 1.88.
cover_image: images/ed9a81fe-a58e-4614-b15f-514f42cc32c0_1209x517.png
downloads:
- file: downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/Copy of Strategy 56.zip
  source: https://drive.google.com/file/d/1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/Copy of Strategy 56c.zip
  source: https://drive.google.com/file/d/1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/view?usp=share_link
---

# Automated Trading Strategy #56

*Strategy 56 is profitable 62% of the time. It made $72K based on a 1 year backtest period using 1 NQ contract. It has a profit factor of 1.96 and a Sortino ratio of 1.88.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-56) · 2022-10-23 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. Trading futures is **extremely risky**. If you trade futures live, be prepared to **lose your entire account**. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

Click on the table to enlarge.

![](images/071e527d-fdb1-4794-836a-2611f238bc5c_1627x675.png)

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

### Is the holy grail of automated trade strategy a myth?

What would you do to take a picture of a unicorn or Bigfoot? What would you do to lay eyes on a real alien? If Bigfoot and aliens aren’t your fancy, how about the the ghost of a loved one or a fairy from the Tuatha dé Danann? I wouldn’t mind taking a picture with the demigod Thoth, but I digress.

These are all myths. Some are more real and powerful to us than others. I know that some of you don’t believe that the holy grail of automated trading strategy exists. You say this hunt is a waste of time, but I think you’re wrong.

The truth is, what we’re hunting is more tangible than any of the myths above. We know much more than our critics would like to admit.

#### What do we know?

Let’s take stock of what we already know. We know where the creature called “price” was a moment ago. That moment can be as small as one millisecond (one tick). And, if we’re honest, what we’re looking for isn’t really where the creature is now or even an instant from now. What we want is something that will tell us **where the creature will be some time in the future**. This is what makes the creature so elusive.

The good news is that unlike traders from 100 years ago, we have an incredible amount of data at our disposal. We know the size (volume) of the creature; we know the path the creature generally takes (moving average), and we can even create a kind of radius around this path (standard deviation from the moving average or mean). We also know that there are certain areas in the forest that are harder to pass (rivers, mountains). The creature will only go beyond ***these areas*** when pushed. In trading ***these areas*** are referred to as points of resistance and support and they represent “high value areas”. These are places where traders like to set orders and wait for the price to come to them.

The image below is my attempt at illustrating these relationships.

![](images/ed9a81fe-a58e-4614-b15f-514f42cc32c0_1209x517.png)

These are the relationships that Strategy 56 takes advantage of. It identifies and places trades around high value areas.

The hardest thing about this strategy is defining which moving average to use. You have to find the one that institutional traders use as well for it to work. It should look like the blue line in the chart below:

![](images/a5b7b901-217e-4fb3-9b19-7de090c2aaae_2476x423.png)

As you can see, this line acts as both a point of support and resistance.

Then you’ll need to figure out a way to define the areas of value around this line. That’s what we did with Strategy 56. Then we ran the strategy across a range of futures contracts and optimized based on data series (1-60 minute). Across the board, this strategy shows an edge. The percentage of profitable trades are **all** higher than 55%, average profit factor is 1.61, and the average Sortino Ratio is 1.69 on 2382 trades for the total portfolio.

As a quick review, the Sortino ratio is like the Sharpe ratio — both are considered to be measures of risk adjusted return. You can read about how NinjaTrader defines them [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?statistics_definitions.htm). Ultimately, both are a measure of return based on risk and risk is defined as the standard deviation of your return profile. Higher standard deviation equates to higher risk.

Why do I prefer the Sortino ratio? There’s no getting around the inherent risk involved in trading highly volatile markets like the one we’re in now, but you can improve your performance by looking for strategies that reward you for taking on that risk. Unlike Sharpe, the Sortino ratio is more concerned with negative volatility or downside risk than total volatility. In the same way that all slippage isn’t bad, all volatility isn’t bad either. The Sortino ratio only factors in the downside standard deviation in its calculation and is therefore better to evaluate high-volatility strategies, whereas the Sharpe ratio is good for evaluating low-volatility portfolios.

A negative Sortino ratio is bad. It means that the risk-free rate is higher than the portfolio's return — yikes. A ratio between 0 and 1 is considered sub-optimal; higher than 2 is considered very good; and, higher than 3.0 is considered excellent.

Highlights within the portfolio:

- 1 CL futures contract: one year backtest performance (158 trades) - profit factor of **2.47** on $47K (annual), with a **4.54 Sortino ratio**, and **61%** profitable trades
- 1 NQ futures contract: one year backtest performance (142 trades) - profit factor of **1.96** on $72K (annual), a **1.88 Sortino ratio**, and **62%** profitable trades

Now, let’s talk about how to recreate Strategy 56.

### Strategy 56 Description, Command Structure & Download (C#)

Strategy 56 uses two of my favorite indicators:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- VWMA - Volume Weighted Moving Average (period 90 and 180)
- Fisher Transform

We’re going to use the VWMA as the mean or moving average (set to 90 and 180) and Fisher Transform to define the standard deviation from the mean. We can do this by using VWMA as the data series for Fisher Transform. This creates a relative normal distribution around the VWMA. Now we can use 0 as the main “path” and any deviation around that path as the perimeter. The outermost perimeter is defined at 3 or -3. *We’ve found this particular set up to work better than Bollinger Bands.*

This is an example of what the trade looks like:

![](images/1d788521-6854-4e54-9fef-edf96620c84c_2141x820.png)

We created Strategy 56 to work from three different perspectives:

- Strategy 56 (1) - hunting for trade opportunities along the middle path or the VWMA; and,
- Strategy 56 (2) - hunting for trade opportunities along the perimeter
- Strategy 56c - hunting for trade opportunities along the middle path and the perimeter

Strategy 56 (1) enters the trade along the path and exits the trade along the perimeter. Strategy 56 (2) enters the trade along the perimeter and exits the trade at the middle path. Strategy 56c combines the two. For our purposes 0 is the middle, 3 is the upper perimeter and -3 is the lower perimeter.

Strategy 56 represents the first two strategies. The only difference is a change in variables. Strategy 56c represents the combined strategies. The best way to understand the difference between all three strategies is to look at their respective performance.

Here’s the performance of the first strategy: **Strategy 56 (1)** — **enters trades along the middle path and exits along the perimeter:**

![](images/c70fe6a2-bfe4-476d-a22e-d098ee883e86_1989x338.png)

This strategy enters at 0 and exits at 3 or -3.

Here’s the performance of the second strategy: **Strategy 56 (2)** — **enters trades along the perimeter and exits along the middle path:**

![](images/f5119c64-17c5-439f-a202-fe9a025f8aea_1994x335.png)

This strategy enters at -3/3 and exits at 0.

Here’s the performance of the combined strategy: **Strategy 56c** — **enters and exits trades along the middle path and the perimeter:**

![](images/ce0b9ada-190f-41e0-bd11-b27a50beff67_2065x329.png)

This is the performance of the two strategies combined. There are more trades, but the profit factor is lower, which means there might be some interference.

### Command Structure:

The basic structure for Strategy 56 (1) is as follows:

**Enter Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses above 0.

**Exit Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses **above** 3.

**Enter Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses below 0.

**Exit Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses **below** -3.

The basic structure for Strategy 56 (2) is as follows (*remember, we’re looking for opportunities on the perimeter so the strategy is the same, but the variables are different*):

**Enter Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses above -3.

**Exit Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses **above** 0.

**Enter Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses below 3.

**Exit Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses **below** 0.

This is the basic structure for Strategy 56c. In this strategy we combined the two strategies above (56(1) and 56(2)) to form 56c.

**Enter Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses above 0.

**Exit Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses **above** 3.

**Enter Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses below 0.

**Exit Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses **below** -3.

**Enter Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses above -3.

**Exit Long when:**

- Fisher Transform (Data Series: VWMA (period 90)) crosses **above** 0.

**Enter Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses below 3.

**Exit Short when:**

- Fisher Transform (Data Series: VWMA (period 180)) crosses **below** 0.

***Additional parameters:***

- **Data Series: depends on the contract, see performance chart**
- Stop loss: Unlimited (10,000)
- Take profit: Unlimited (10,000)

### Creating the strategy in NT8 Strategy Builder

This is the Inputs and Conditions tab from the strategy. It shows all the variables we’ve added to create variables around entry, exits, stop loss and take profit.

![](images/3d9667b6-a262-4bc7-9092-ebaff02cb1dd_1153x715.png)

This is the first tab in the strategy from the Strategy Builder. It’s saying:

Enter Long when Fisher Transform (Data Series: **VWMA 90**) crosses above the variable “EnterLongFischer”.

![](images/2f60642e-bad6-48ef-978c-9d988befe3c9_1152x717.png)

This is the second tab in the strategy from the Strategy Builder. It’s saying: Enter Short when Fisher Transform (Data Series: **VWMA 90**) crosses below variable “EnterShortFischer”:

![](images/0bb79e36-d892-4232-a368-97df632b9901_1151x709.png)

This is the Exit Long tab:

![](images/e1dd3ab7-e2c3-4e50-9229-b48c68304c95_1149x720.png)

This is he Exit Short tab:

![](images/3a5e87a2-f36d-409c-8a88-1f650384d859_1153x714.png)

Then we want to start the next part of the strategy 56(2):

**Enter long when** Fisher Transform (Data Series: VWMA (period 90)) crosses above -3.

![](images/76249655-150a-4180-bce8-b71d0ac0b333_1152x715.png)

**Exit long when** Fisher Transform (Data Series: VWMA (period 90)) crosses **above** 0

![](images/f2769c90-14ec-4b47-8fd7-dd0030f5d9dc_1145x716.png)

**Enter short when** Fisher Transform (Data Series: VWMA (period 180)) crosses below 3.

![](images/b5b5b191-b976-4df0-bbf0-36e7f8af3223_1150x715.png)

**Exit Short when** Fisher Transform (Data Series: VWMA (period 180)) crosses **below** 0.

![](images/d54052ad-ca68-411b-8b6e-c33473ced7bd_1155x713.png)

Finally, here’s the last tab for stops and take profit orders that are currently set to 10,000 ticks or unlimited:

![](images/75c0d97c-654c-4b4e-9fbf-8f504e16aa58_1151x712.png)

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 56 and we’re looking forward to testing it out further on the virtual server. The combined strategy has more trade opportunities, but the net profit and profit factor are lower so you might prefer Strategy 56 (1) over Strategy 56c depending on your goals. Still, the best thing about the strategy is the high trade count given the profit factor. The higher the trade count, the more you can trust the profit factor. It also has a high percentage of profitable trades. Our main concern with Strategy 56 and 56c is that they will likely perform poorly during periods of high volatility. I’m also concerned that there’s some interference or overlap from the two strategies when actually run together, so it will be interesting to see how the strategy runs live. I’m also looking forward to testing the strategy using other parameters and it may also be best to limit the strategy to off peak hours of the day.

The hunt continues…

Strategy 57 will be published on November 1. If you have any questions, please let me know.

---

---

## **Download Strategy 56 (1 & 2) for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/Copy%20of%20Strategy%2056.zip "source: https://drive.google.com/file/d/1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/view?usp=share_link") (G-Drive)**

## **Download Strategy 56c (1 & 2 combined) for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/Copy%20of%20Strategy%2056c.zip "source: https://drive.google.com/file/d/1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/view?usp=share_link") (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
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
