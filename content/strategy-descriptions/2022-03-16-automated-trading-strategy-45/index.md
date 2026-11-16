---
title: 'Automated Trading Strategy #45'
subtitle: Strategy 45e made $317K based on a one year backtest period and a risk management system that uses 1 to 5 contracts.
date: '2022-03-16'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-45
slug: automated-trading-strategy-45
post_id: 49745793
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '45'
wordcount: 2836
comments: 0
reactions: 0
description: Strategy 45e made $317K based on a one year backtest period and a risk management system that uses 1 to 5 contracts.
cover_image: images/79234819-5894-4545-a233-571ba076ab01_700x700.png
downloads:
- file: downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.pdf
  source: https://drive.google.com/file/d/1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/view?usp=sharing
- file: downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/Copy of Strategy 45.zip
  source: https://drive.google.com/file/d/1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/view?usp=share_link
---

# Automated Trading Strategy #45

*Strategy 45e made $317K based on a one year backtest period and a risk management system that uses 1 to 5 contracts.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-45) · 2022-03-16 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data, so these results are purely hypothetical. There are no guarantees that this performance will continue in the future. Trading futures is **extremely risky**. If you trade futures live, be prepared to **lose your entire account**. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/2a17bf14-8b3f-43fa-a196-66d0c239668b_1371x659.png)

![](images/3c2d1070-d015-4210-92d4-3fe4901c8725_1373x455.png)

***[Click here for the PDF](../../../downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS%20StrategyPerformance.pdf "source: https://drive.google.com/file/d/1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/view?usp=sharing")***

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

I recently received a question about these attributes that I wanted to disregard, but it’s a fair question — do you really need to define attributes for the holy grail? Well, I was trained to create measurable goals and these attributes are a by-product of that training, but I understand the question. If we’re going to use the holy grail to conceptualize our goal, then we’re talking about a strategy that’s simple and resembles perfection. Perhaps we’re complicating the issue. What if the best way to define the holy grail of automated trade strategy is simply: **a strategy that doesn’t lose money.** One way to do that is to incorporate a risk management system into the strategy.

Traders employ many different types of risk management systems for themselves. It’s not enough to have an edge, but you need a way to shield yourself from large drawdowns until you’ve made enough money to cover it. Best case scenario — the true holy grail of automated trade strategy — you want a strategy that pays for its max drawdown.

The kind of risk management system you employ depends on your account and temperament. Personally, I only allow myself to lose $500/day. I start off with a few trades in MNQ (Micro E-mini Nasdaq-100 futures contract) and then graduate to NQ (E-mini Nasdaq-100 futures contract) if those go well. If I’m having a really good day, I’ll use more than 1 contract. So, Strategy 45 is my attempt at incorporating certain aspects of this system into a strategy.

Before we get into how Strategy 45 is formulated, let’s look at the performance results from Strategy 45 and its variations:

![](images/f3e2d51f-5798-493f-898f-96fc571c3485_1203x209.png)

First, I want to apologize for the variation ‘labels’. We started off with three variations and then it ballooned to nine so I had to make changes without changing the labels that were already created.

Second, you will notice that the last two variations are for MNQ. As a quick reminder, MNQ trades at one tenth the size of NQ. While it only gets you to $28K net profit for the year, it can be used as a way to build up to NQ. In the same way that Strategy 45g starts off with one MNQ contract and then slowly ramps up to 5, Strategy 45e starts off with one NQ contract and then slow ramps up to 5 as well. So, once you hit $10K in cumulative net income for MNQ, you can switch over to NQ. We use max drawdown on one NQ contract as a proxy for minimum starting account value. For example, the max drawdown on Strategy 45.1 is $9,370, so you’ll want to have $10K (at a minimum) to trade before leveling up from MNQ to NQ.

As you can see, this strategy doesn’t make many trades throughout the year, but we don’t think this will impact consistency. This is because we’ve used the strategy to carve out the best part of the cake. While it’s not a big piece, it’s the best. And, we’ve defined the best using market structure, not trends. Profit margins range from $25K to $317K depending on the variation used. And, profit factors range from 2.03 to 2.64.

### Strategy 45 Performance Charts

This is what Strategy 45.1 looks like in chart form. It makes on average .27 trades per day, and has an average net profit of $266 per day or $990 per trade on one NQ contract.

![](images/c2d35bec-85c0-4c35-9547-062a43b38bd4_1339x699.png)

Strategy 45e ramps Strategy 45.1 up from 1 to 5 contracts based on the strategy’s net income. It still only makes on average .27 trades per day, but it makes an average net profit of $1,256 per day or $4,672 per trade on 1 to 5 NQ contracts. Strategy 45g is the MNQ version of this strategy.

---

This is the cumulative profit of Strategy 45.1 over a 1 year period (3/01/2021 - 3/01/2022). It never falls lower than $1,755.

![](images/281e9022-4905-4a15-8b30-12440d8d9a28_1333x600.png)

---

This is how the strategy breaks down on a day-of-week basis. The strategy is designed to only enter a trade on Monday. Some of those trades don’t close until Tuesday. Monday was chosen because it was the best performing day for Strategy 44, which is what this strategy is based on.

![](images/34d64159-9afd-44f9-b71f-97bbf5a5b54d_1359x643.png)

---

Due to insights found in the [Mudder Report](../../the-mudder-report/README.md) (documentation of weekly strategy performance) we’ve decided to pay closer attention to weekly trends by adding a weekly chart to all strategy descriptions. We’re doing this for two reasons:

1. It might help with our weekly strategy selection process
2. It might help to determine the best time for entry, with the goal being a cumulative low greater than $0

In this case, the chart gives us an idea for what a normal high or low week looks like.

This is the **weekly** profile of Strategy 45.1.

![](images/fae19947-1897-4781-9c36-0cdcfb88873f_1337x604.png)

There is no discernible trend, but you’ll notice that the weekly high is more than twice the amount of the weekly low.

---

Now, let’s talk about how to recreate Strategy 45 and its variations for yourself. The risk management system we’ve incorporated into the strategy can be used on/added to any of our strategies. If you need help with that, please let me know.

### Strategy 45 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 45 is based on Strategy 44, except it’s set to only enter trades on Monday. Strategy 45 uses a 36 range data series and Strategy 45.1 uses a 1 minute data series. The 1 minute data series performs better.

### Strategy 45 Command Structure

These are the variables and actions we created for Strategy 44 that we are also using for Strategy 45:

**PreviousCrossupBid** = The bid price the last time the MACD crossed above the MACD average. (30 minute MACD)

**PreviousCrossdownBid** = The bid price the last time the MACD crossed below the MACD average. (30 minute MACD)

**PreviousCrossaboveMACD** = The value of MACD the last time the MACD crossed above the MACD average. (30 minute MACD)

**PreviousCrossdownMACD** = The value of MACD the last time the MACD crossed below the MACD average. (30 minute MACD)

Each variable can then be used in a comparison with any other variable. For an illustration on the best way to understand this command structure, please see the description for [Strategy 43](../2022-02-15-automated-trading-strategy-43-and/index.md).

The command structure for Strategy 45.1 is the same as Strategy 44, but we’re limiting the strategy to only trade on Monday. We’ve also widened the MACD limitation to 50 and -50. Finally, we increased the LimitLong parameter to -10. Here’s the full command structure:

**Enter Long when:**

- Current bid is greater than PreviousCrossdownBid
- Current MACD (30 minute) is less than PreviousCrossdownMACD
- MACD (30 minute) cross above MACD average (30 minute)
- MACD Avg (30 minute) < 50
- MACD Avg (30 minute) > -50
- Day of week: Monday

**Enter Long when:**

- Current bid is less than PreviousCrossupBid
- Current MACD (30 minute) is greater than PreviousCrossaboveMACD
- MACD (30 minute) cross above MACD average (30 minute)
- MACD Avg (30 minute) < 50
- MACD Avg (30 minute) > -50
- Day of week: Monday

**Enter Long when:**

- Current bid is greater than PreviousCrossupBid
- Current MACD (30 minute) is less than PreviousCrossaboveMACD
- MACD (30 minute) cross above MACD average (30 minute)
- MACD Avg (30 minute) < 50
- MACD Avg (30 minute) > -50
- Day of week: Monday

**Enter Long when:**

- Current bid is less than PreviousCrossdownBid
- Current MACD (30 minute) is greater than PreviousCrossdownMACD
- MACD (30 minute) cross above MACD average (30 minute)
- MACD Avg (30 minute) < 50
- MACD Avg (30 minute) > -50
- Day of week: Monday

**Enter Short when:**

- Current bid is greater than PreviousCrossupBid
- Current MACD (30 minute) is less than PreviousCrossaboveMACD
- MACD (30 minute) cross below MACD average (30 minute)
- MACD Avg (30 minute) < 50
- MACD Avg (30 minute) > -50
- Day of week: Monday

**Enter Short when:**

- Current bid is greater than PreviousCrossupBid
- Current MACD (30 minute) is greater than PreviousCrossaboveMACD
- MACD (30 minute) cross below MACD average (30 minute)
- MACD Avg (30 minute) < 50
- MACD Avg (30 minute) > -50
- Day of week: Monday

***Additional parameters:***

- **Data Series: 1 minute, 1 NQ contract**
- Stop loss: Unlimited
- Take profit: Unlimited
- Limitlong: -10
- MACD_Max: 50
- MACD_Minimum: -50

**IMPORTANT: This strategy has more than 1 data series so it may be more prone to backtest inaccuracies. Also, be sure to update all data series to the most recent front month.**

Then we decided to see what happens when we implement a risk management system. The system is based on a cumulative net profit that connects the number of contracts traded to system performance. To do this we created another variable referred to as “Order Quantity”. We then created four inputs to connect to this variable. They are:

- Two_Contract_Minimum: $1,000
- Three_Contract_Minimum: $1,500
- Four_Contract_Minimum: $4,000
- Five_Contract_Minimum: $8,000

Each input can be changed within settings. For instance, when we use an MNQ contract, the recommended inputs change to:

- Two_Contract_Minimum: $500
- Three_Contract_Minimum: $1,000
- Four_Contract_Minimum: $1.500
- Five_Contract_Minimum: $2,000

This is a simple risk management system that can be added to any strategy. Create the Order Quantity variable and then connect that variable to an input based on the cumulative net profit of the system. Here’s an example of how we connected the Two_Contract_Minimum input to the Order Quantity in the Conditions and Actions window:

![](images/c04673eb-77a6-4ed0-b54b-5f94cd011662_604x548.png)

Now, instead of only using 1 contract through the duration of the system, it uses 2 once the strategy net income hits $1K, 3 once the strategy net income hits $1,500, 4 once the strategy net income hits $4K and 5 contracts once the strategy net income reaches $8K.

These are the settings for Strategy 45e, which boosted net income from $67K to $317K when we added the risk management system:

![](images/894aa855-6932-4f83-bbdf-b00c0b6e33b1_309x860.png)

These are the notes for Strategy 45 and its variations:

![](images/99dff920-52c6-4ab0-89a8-52651536740a_1382x598.png)

The writing is small. If you have any issues reading, please let me know.

The last two variations are for MNQ. The profit factor drops slightly, but we get a strategy with a daily cumulative low of -$180 and a daily net profit low of $2,627. While it only gets us to $28K net profit for the year, it can be used as a way to build up to NQ. For example, once you hit $10K in cumulative net income for MNQ, you can switch over to NQ.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like Strategy 45 and we’re looking forward to testing it (and its variations) out further on Collective2. Our main concern with Strategy 45 is the low trade count, but the trade count has been reduced as a way to isolate the days that we can get the highest probability trades.

What else do we like about Strategy 45 and its variations? Well, this is our first strategy to use more than one contract. It gives us a way to get in on a strategy and slowly build up account value. When the strategy loses money, it automatically scales back on the number of contracts it trades until it builds the account back up again. In this way, there’s an automatic risk management system at work that helps to maximize the balance between risk and reward throughout the life of the system and it can be applied to all of our strategies. If you have any questions about how to apply it, let us know.

Strategy 45.1 fits three attributes on our holy grail list of attributes:

- Profit factor greater than 3 (close at 2.64)
- **Annual drawdown less than 3% (2.93%)**
- **Annual return on max drawdown greater than 500% (718%)**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually (297)**
- More than 253 trades annually (297)

Strategy 45e fits four attributes on our holy grail list of attributes:

- Profit factor greater than 3 (close at 2.60)
- **Annual drawdown less than 3% (2.93%)**
- **Annual return on max drawdown greater than 500% (678%)**
- Maximum daily net loss of -$1,000
- **Avg Daily profit greater than $1,000 ($1,256)**
- **Less than 5,000 trades annually (1,269)**
- More than 253 trades annually (1,269)

Both strategies have their strengths and weaknesses, but neither meets the requirements for the holy grail so the hunt continues…

We have a few strategies on deck, but we’re still trying to refine them. These are the strategy ideas/concepts we’re working on:

1. We’re continuing to study our best performing strategies from the Mudder Report to see if we can apply alternative conditions to improve performance.
2. We’re continuing to study the individual performance of strategies at the weekly level to see if we can find more trends like we did with Strategy 40. We found a similar pattern in Strategy 41aF which we’re hoping to exploit.
3. We’re continuing to see how we can add the ability to ramp up from one strategy to another based on realized and/or unrealized account value with other strategies as well. Strategy 45 may be skewed positive, so we’re going to use the same ramping process on another strategy that performed well in NT8 Week 8. That said, it’s worth noting that Strategy 45 (and its variations) made no trades on NT8 Week 8, the week the market took a severe downturn.
4. We’re also still working on the possibility that the holy grail of automated trade strategy could be the same strategy that flips entry signals based on a certain condition. It could also be the same strategy based on complementary markets, i.e. gold and equities.

The next strategy will be posted on April 1. We’ve also got our March update coming up soon.

---

## **Download Strategy 45 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/Copy%20of%20Strategy%2045.zip "source: https://drive.google.com/file/d/1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/view?usp=share_link") (G-Drive)**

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
