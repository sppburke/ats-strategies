---
title: 'Automated Trading Strategy #42'
subtitle: 'Strategy 42 made $161K in the last 12 months. It has a Profit Factor of 1.85 and an annual drawdown of -3.55%. '
date: '2022-02-02'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/strategy-42
slug: strategy-42
post_id: 47989971
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '42'
wordcount: 2354
comments: 0
reactions: 0
description: Strategy 42 made $161K in the last 12 months. It has a Profit Factor of 1.85 and an annual drawdown of -3.55%.
cover_image: images/2bf1e709-e861-4527-9b59-d79d50f8f770_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/Copy of Strategy 42.zip
  source: https://drive.google.com/file/d/1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/view?usp=share_link
---

# Automated Trading Strategy #42

*Strategy 42 made $161K in the last 12 months. It has a Profit Factor of 1.85 and an annual drawdown of -3.55%.*

> [Original post](https://automatedtradingstrategies.substack.com/p/strategy-42) · 2022-02-02 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/e65bafa7-e88f-49a0-89de-773d5a4f4546_884x648.png)

*Scroll to the bottom for Column Definitions*

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

But, we’re also hunting for the attributes of “the best” strategy. It’s important to remember that the most important attribute of “the best” strategy is the one that **you** feel personally comfortable with. In this way, you may have different attributes for the holy grail than we do.

### Strategy 42

We found Strategy 42 while researching divergence theory. In this strategy, we’ll be looking at the use of creating variables to represent a certain price based on a previous event. **This allows us to compare prices and indicator values at a divergent event and then to use the outcome of that comparison as the basis for entry.**

### Price Divergence

A divergence is simply when the direction of the indicator diverges from the price trend. So, a divergence strategy is a strategy that looks for divergence as an indication to take an action.

Once you identify the divergence, then what? What does it mean? A price divergence generally tells you one of two things:

- the price trend is **about to change** and go in the direction of the indicator; or,
- the price trend is going to continue, but at a low rate of change **(continuation pattern)**

The former tends to happen quickly. It works well with a data series that is not dependent on time, like Range. With strategies 38 through 41a we exploited the “about to change” divergence scenario.

For Strategy 42, we’re looking to identify the latter divergence scenario: **a price trend that is going to continue, but at low rate of change**. In other words, we’re trying to identify a slow moving price trend up or down.

Let’s talk a bit about how this specific divergence is created and then we’ll show you how to recreate the strategy.

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### MACD Divergence - Slow Moving Trend

This specific divergence is created because MACD is the difference between two exponentially driven moving averages. You can read more about how MACD is calculated [here](https://www.investopedia.com/terms/m/macd.asp). At a high level, this means that recent price changes carry more weight than in a traditional moving average. This allows for the indicator to move sideways even though the price is going up or down. So, for a continuous trend, we’re looking for a sideways market. And, the longer it takes for the pattern to present itself, the more likely the divergence is due to a sideways market, which is our signal for a continuation pattern. This is why we used a 30 minute data series instead of a 36 range data series for Strategy 42.

### Strategy 42 Description —

***Before we get into the description, we need to have a quick primer on user variables. User variables*** in Ninjatrader 8 are different from ***user inputs***. User inputs allow you to define a user input for a parameter (like the period). User variables allow you to attach a variable to a specific action. In other words, instead of creating a variable out of the parameters that have already been defined by a specific indicator, you are creating a variable to represent a certain action (like an MACD cross). User variables are more powerful, in my opinion, because they don’t lead to overfitting. Ninjatrader provides a quick tutorial [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?builder_screens.htm) under the Inputs and Variables screen layout section.

For our purposes, we’re going to create four variables based on a prior MACD cross. The variables will represent the bid price or the MACD value when the MACD cross occurred.

First, you need to create the variables. Then you need to set each variable to an action. If you have any issues with this step, let us know.

### These are the variables and actions we created for Strategy 42:

**PreviousCrossupBid** = The bid price the last time the MACD crossed above the MACD average.

**PreviousCrossdownBid** = The bid price the last time the MACD crossed below the MACD average.

**PreviousCrossaboveMACD** = The value of MACD the last time the MACD crossed above the MACD average.

**PreviousCrossdownMACD** = The value of MACD the last time the MACD crossed below the MACD average.

Each variable can then be used in a comparison with any other variable. In Strategy 42 we use variables to help compare the price after an MACD cross to see if a divergence has occurred.

Now, let’s get into how the strategy is created. Note, there are two “Enter Long” commands and two “Enter Short” commands. There are no exit commands.

### Strategy Command Structure

**Enter Long when:**

- Current bid is greater than **PreviousCrossdownBid**
- Current MACD less than **PreviousCrossdownMACD**
- MACD cross above MACD average

**Enter Long when (new tab):**

- Current bid is less than **PreviousCrossupBid**
- Current MACD greater than **PreviousCrossaboveMACD**
- MACD cross above MACD average

**Enter Short when:**

- Current bid is greater than **PreviousCrossupBid**
- Current MACD less than **PreviousCrossaboveMACD**
- MACD cross below MACD average

**Enter Short when (new tab):**

- Current bid is greater than **PreviousCrossupBid**
- Current MACD greater than **PreviousCrossaboveMACD**
- MACD cross below MACD average

#### ***Additional parameters:***

- Data Series: 30 minute, NQ contract
- Stop loss: Unlimited
- Take profit: Unlimited
- Limitlong = 0
- Limitshort = 0

### Strategy 42: Performance Stats

The strength of Strategy 42 is its **high net income given its low number of trades.** It made $161K from January 1, 2021 to January 1, 2022 and had a profit factor of 1.85 on one contract. It is the fourth highest net profit of all strategies on our performance chart. Unlike our last 16 strategies, this is also an “exit on close” strategy, so initial (exchange) margin requirements do not apply — in other words, you can trade it with less capital.

That said, the drawdown is significant at $19,270. This means the most the account value has ever lost from its high is $19,270, which is a lot compared to some of our other strategies. We refer to this statistic as the ‘Max Drawdown’ on the performance chart. It also means that you will always want to have at least $20K in your account to trade one contract. That said, the account value (Lowest Daily Cumulative Profit) never fell below $4,900, which means that the strategy made $4,900 on the first day it traded. This is a testament to **when** the strategy was started *and* the ***profitability*** of the strategy in general. We’ll provide our thoughts on the best time to enter this strategy below.

What can we do to help mitigate the impact of the drawdown? We can look at how the strategy performs based on trading the MNQ contract. Since MNQ is 1/10th the size of NQ, we expected for it to make less net income, but that also lowers the drawdown. Here’s the MNQ chart:

![](images/a74c8357-2eab-4d06-97e5-46c0a9472da0_1406x728.png)

While trading Strategy 42 on the MNQ lowers the max drawdown to $2,769, it also lowers the profit factor from 1.85 to 1.61, but the profit per trade is still high at $38, which more than covers commissions

---

### Strategy 42 Performance Charts

This is what Strategy 42 looks like in chart form. It makes on average 1.32 trades per day, and has an average net profit of $638 per day or $483 per trade on one NQ contract.

![](images/cf3c84a2-c428-46e7-8d52-33fd27803096_1870x715.png)

---

This is the cumulative profit of Strategy 42 over a 1 year period (01/01/2021 - 01/01/2022). It never falls lower than $4,900, but this is due to timing (when you start the strategy) more so than anything else.

![](images/b55fb2f9-0b92-4763-a13e-cd52c2de4a9e_1756x347.png)

---

This is how the strategy breaks down on a day-of-week basis. Based on this chart, the strategy is profitable every day of the week.

![](images/f065adda-639e-4ba4-8cae-89b95cc64ccc_1768x377.png)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy closes at the end of the day and has no stop loss or exit command. The goal of the strategy is to catch slow moving trends up or down. As a result, an end-of-day exit is common.

![](images/6e3fff7c-514e-4193-87e6-c756f523080a_1766x342.png)

---

Due to insights found in the [Mudder Report](../../the-mudder-report/README.md) (documentation of weekly strategy performance) we’ve decided to pay closer attention to weekly trends by adding a weekly chart to all strategy descriptions. We’re doing this for two reasons:

1. It might help with our weekly strategy selection process
2. It might help to determine the best time for entry, with the goal being a cumulative low greater than $0

In this case, the chart gives us an idea for what a normal high or low week looks like.

This is the **weekly** profile of Strategy 42.

![](images/df6e59c8-84ac-464d-8c44-71362636e36c_1765x339.png)

As you can see, the strategy didn’t do well last week which was an FOMC rate announcement week. This is not surprising as most divergence strategies do poorly in FOMC announcement weeks. We’re looking forward to seeing if this theory holds true for this week since both the ECB and BOE have scheduled interest rate announcements.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like Strategy 42. The best time to start this strategy is on a Sunday at the start of the week’s trading session. You also want to avoid big trading weeks like major central banking announcements. These weeks are known for fast moving trends, not slow trend movements like we’re using Strategy 42 to find. It might also be that the day prior to a major central banking announcement does well, but we have yet to research this possibility. At any rate, ‘starting well’ is key to running this strategy successfully due to the drawdown.

Strategy 42 fits three attributes on our list:

- Profit factor greater than 3
- Annual drawdown less than 3%
- **Annual return on max drawdown greater than 500% (837%)**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

But, the max drawdown is prohibitive. So where does this leave our hunt?

We are going to continue to build on this strategy. In particular, we’re going to see what happens when we **add a stop loss.** We’re also going to **introduce a faster data series (36 range)** within the strategy. The default data series will be 36 range, however, all commands will be based on the 30 minute range. In this way, the longer data series triggers the faster data series to enter a long or short based on the longer data series, which is more reliable for a strategy that is attempting to capture a slow moving upward/downward trend using an exponential moving average. Finally, we’re going to see what happens when you **add/subtract 10 ticks to the price of the current bid** before comparing it to the bid on the previous cross. It is our belief that it will result in a higher profit factor with fewer trades.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy 42 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/Copy%20of%20Strategy%2042.zip "source: https://drive.google.com/file/d/1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/view?usp=share_link") (G-Drive)**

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
