---
title: 'Automated Trading Strategy #0'
subtitle: 'Strategy 0 is a strategy for strategies. Strategy 0’s net profit and cash flows are a derivative of the underlying strategy and those cash flows are more predictable in both quantity and amount. '
date: '2022-06-03'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-0
slug: automated-trading-strategy-0
post_id: 52828502
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '0'
wordcount: 3825
comments: 2
reactions: 0
description: Strategy 0 is a strategy for strategies. Strategy 0’s net profit and cash flows are a derivative of the underlying strategy and those cash flows are more predictable in both quantity and amount.
cover_image: images/ca7eba4c-4054-48a7-9c62-655f73f0697f_906x438.png
downloads:
- file: downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/Copy of Strategy 0.zip
  source: https://drive.google.com/file/d/1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/view?usp=share_link
---

# Automated Trading Strategy #0

*Strategy 0 is a strategy for strategies. Strategy 0’s net profit and cash flows are a derivative of the underlying strategy and those cash flows are more predictable in both quantity and amount.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-0) · 2022-06-03 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some better. Backtests are based on historical data, not live data. Backtests are used to compare historical strategy performance and are inherently flawed due to the limitations of the simulation. We therefore use backtests as a “first test” to further study and advise you do the same. They should not be traded live unless you are prepared to lose **all of your money**. Trading futures is **extremely risky.** If you trade futures live, be prepared to lose your entire account. **We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.***

---

## For a link to all strategies click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/f6f40960-9d1b-466a-88a2-950ca9fbc385_1437x673.png)

![](images/701d77ab-e4be-436d-848a-6abbedf089d2_1785x704.png)

**[For a list of all strategy descriptions click here](../2021-08-06-strategy-descriptions/index.md)**

Strategy 0 is one of our best yet. Instead of naming what would be Strategy 49, “Strategy 49”, we’ve decided to name it Strategy 0. We refer to it as Strategy 0 because you can use this strategy with any strategy as long as it has a certain profit factor and makes a certain number of trades. We’re using the reliability of the strategy’s cash flows to make trade decisions rather than the reliability of market indicators, which are anything but.

Our primary goal is to find the *holy grail of automated trading strategies*. We’ve defined the holy grail of trade strategy to be the following (based on annual performance):

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily loss is -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We’ve come close to this goal, but have yet to actually find it. One obstacle, as I’ve said before, could be the attributes we’ve defined above. But, what exactly is the holy grail of trade strategy? The attributes above help to quantify it, but if I was to conceptualize the request I would say it is simply a strategy that **never loses money.** I think there’s been a reluctance on my part to make the requirement so simple because it also seems so unattainable, but I think if I had to choose between the two definitions: a) a list of attributes as defined above, or b) a strategy that never loses money, I would choose the latter. That is, if a genie came along and gave me three wishes, one of them would be for a strategy that was always profitable on every trade, not a strategy that meets the attributes we’ve defined as the holy grail. So, while we will continue to use the attributes we created in the beginning of this endeavor, we also want to keep this new definition in mind.

### In Search Of A Strategy That Never Loses Money

One thing you’ll notice if you create enough strategies is the propensity for most strategies to trend toward a profit factor of 1. This means that the gross profit is the same as the gross loss over time. I’m always amazed at this particular attribute of strategy performance, but it makes sense, especially for strategies where the long and short commands are simply the opposite conditional indicators. These strategies tend to outperform in a sideways market and break-even or perform poorly when the market is trending. We can tell if the strategy is trading in a highly positive market by looking at the MACD and its relation to zero. The same is true for a highly negative market. In other words, we can know that a market is setting higher highs or lower lows the further away it is from an MACD of 0. Likewise, a strategy that hovers around 0 is likely trading sideways. Is it possible to use these conditions to create a strategy with predictable cash flows? The answer is yes, but it requires discipline. That discipline is what we’re trying to create in Strategy 0.

Professional traders already know this strategy. They know to get out when you’re up. This is their edge. It’s easy to fall into the rush of a win, however small, but this is a trap. Strategy 0 can help to navigate this trap. It is designed to get out when you’re up. It is the kind of discipline that only professional traders and automated trading strategies have.

Theoretically, Strategy 0 should only end the day if it is profitable and as long as there are enough trades in the day, it will end the day profitably. The only qualification you need to ensure this occurs is a balance of trades.

Before I get into how Strategy 0 works, let’s take a minute to understand what I mean by ‘balance of trades’.

<!-- paywall-break: everything below was behind the subscriber paywall -->

If a strategy has a profit factor of 1, it means cumulative net profit keeps coming back to 0. In this case, 0 or better will do. If we know the profit profile always leads back to 0, then we can create a strategy that always/only stops when net profit is greater than 0. In this way, we’re taking advantage of the cash flow stream rather than trying to pick which trade is going to be negative or positive. We’re choosing to walk away only when strategy performance is up. As illustrated in the picture below, where $0 cumulative net income (profit factor = 1) is represented by the black horizontal line, you want to enter the strategy when cumulative cash flows are negative and exit when positive.

![](images/ca7eba4c-4054-48a7-9c62-655f73f0697f_906x438.png)

We can further isolate or control cash flows by adding a take profit and stop loss. This allows us to carve a semi-predictable cash flow stream out of net profit.

So Strategy 0 is an underlying strategy with another strategy placed on top of it. That strategy is to stop trading the underlying strategy once the cumulative net income hits $50 (or whatever you set it to be). This does not mean that you will exit the trade after you reach $50. It means the strategy will turn off *(not exit)* after the cumulative net income is higher than $50.

### Strategy 0 Performance

We were unable to run a traditional backtest on this strategy so we ran a manual test over a **75-day period**. That is, you have to disable and then enable the strategy at the start of every session so it can’t be backtested over a period longer than a day unless it is done manually. This is because the strategy is programmed to stop after the cumulative net profit reaches a certain amount that we refer to as MaxPnL. For this example, MaxPnL is set to $50. The strategy is also programmed to stop if it reaches MaxLossPnL, which is set to -$1,000. As soon as the strategy’s recorded cumulative net profit for the day is $50 or -$1,000, the strategy will make one final trade before turning itself off. It won’t reset until you disable and then enable the strategy again.

How did Strategy 0 perform over a 75 day period?

- The version of Strategy 0 we’re highlighting made $5,300 with 98 trades in 75 days.
- Of those 75 days, **only 3 days were negative**, with a loss of -$1,265 on each of the negative days.
- On average, the strategy makes $100 a day on one contract. With commission of $.59 per side, that comes to $115 ($.59 * 2 sides of the trade * 98 trades) in commissions. Most days saw only one round trade, but some saw more with the highest being 7.

So we’re taking an underlying strategy with a profit factor of 1, and placing take profits and targets around the cash flows to isolate the risk. Then we’re entering the trade during a time of price indecision and exiting when we’ve made a profit.

The goal of the underlying strategy is to isolate the trade path between a very narrow sliver of MACD “forest” — between MACD 1 and MACD -1, and between an MACD differential of 1 and -1, which means that the differential between MACD and MACD average is small. A small MACD differential is indicative of narrow price action. We are trying to capture a time of indecision marked by short price movements. *In other words, we’re looking for a place in the river with an abundance of small fish.* Then, we’re only going to take one or two fish. Just one or two fish a day makes our goal easier to reach. In 75 days of fishing, we only walked away hungry 3 days. The goal is to figure out a way to never walk away hungry and we’re working on it. I’ll talk about one way we’re trying to achieve this manually in a moment.

### Strategy 0 Description, Command Structure & Download (C#)

I'm going to try something a little different for this strategy description. Instead of just describing the strategy, I'm going to provide you with a screenshot of the command structure with **[Ninjatrader Strategy Builder](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?strategy_builder.htm)**. We're using some unusual commands for this strategy so I want to make sure that doesn't get lost in translation as well. If you have any questions, let me know.

The underlying strategy makes use of three different indicators:

- MACD
- MACD Differential
- MACD Average

Then Strategy 0 places a limitation on the cash flows from the underlying.

This is a snapshot of the **Inputs and Variables** tab of the **Ninjatrader Strategy Builder**:

![](images/188d8aa5-d3e2-4f37-8eda-7c023d536fd6_826x616.png)

The inputs as shown above are as follows:

- **MACDtop** - The upper limit of MACD = 1
- **MACDbottom** - The lower limit of MACD = -1
- **MaxPnL** - The upper limit of the DailyLimit = $50
- **MaxLossPnL** - The lower limit of the DailyLimit $1,000
- **SL** - Stop loss = 60 (changes to 250 for Test 1)
- **TP** - Take profit = 20
- **MACDDifftop** - The upper limit of MACD differential = 1
- **MACDDiffbottom** - The lower limit of the MACD differential = -1

One thing that’s different about this strategy is the creation of our own variable. The name of the variable is “**DailyLimitReached**” and we use it to represent a condition. That condition is that ‘one of two conditions’ have been met:

- The first condition is that the cumulative net profit is greater than $50 (MaxPnL > $50).
- The second condition is that the cumulative net profit is less than -$1,000 (MaxlossPnL < -$1,000)

The first one is referred to as the MaxPnL ($50), the second is referred to as the MaxlossPnL (-$1,000). The DailyLimitReached is referred to as a variable, while the MaxPnL and MaxlossPnL are referred to as inputs. Also, be sure to set the variable to type **bool as circled in yellow.** This allows for a True or False output rather than an integer.

The next tab is the **first tab** of the **Conditions and Actions** section:

![](images/14c59b9f-0b8b-40ea-8ed7-b6eaafd76e4a_822x625.png)

There are 5 lines of this conditional set. Lines 2 through 5 are the underlying strategy. Line 1, (‘Dailylimitreached’ = false) is part of Strategy 0. You’ll notice the ‘Dailylimitreached’ variable is set to false, which means that the strategy will only enter the short if the daily MaxPnL and MaxLossPnL have **not** been reached. So as long as the ‘Dailylimitreached’ has not been reached, the strategy runs. As soon as the ‘Dailylimitreached’ is reached, the strategy stops.

This is the **second tab** of the **Conditions and Actions** section:

![](images/c0413747-96dc-4ad7-87b1-6c6ca1cb3dcd_822x620.png)

Again, the strategy is lines 2 through 5. Strategy 0 is the first line of the strategy (‘Dailylimitreached’ = false).

This is the third tab of the Conditions and Actions section:

![](images/d156142c-92ca-40cb-9ef9-b321fa42695e_818x617.png)

This tab of the Conditions and Actions section is the essence of Strategy 0. This is the tab you need to add to the underlying strategy. This is also where we set the conditions for the variable ‘Dailylimitreached’ discussed above. The variable is defined here and is set to “True” when the strategy meets ANY of the conditions outlined. Remember to change the logic in the box circled in yellow to “If Any” from “If All”. The variable, Dailylimitreached, is only true if **one of the two** conditions have been met. If you leave it on “If All”, the condition will never be met and the strategy will never trade.

This is the final tab of the builder, Stops and Targets. It is also a necessary part of Strategy 0 because it creates steady cash flows out of the underlying strategy.

![](images/f706af04-938f-4ca8-9a17-56d78cb1b756_825x626.png)

What do I mean by steady cash flows? I mean that by putting a stop loss and take profit on the strategy we create cash flows that are predetermined in terms of amount. We don’t know what the cash flows will be, but we know it will be -$300 (stop loss of 60 ticks) or +$100 (take profit of 20 ticks). We also know that tighter targets and stops get hit first, so all things equal, we have a greater chance of hitting +$100 than -$300.

This is what the cash flows look like on day 1 of our test (1/31/2022):

We hit the MaxPnL of $50 on one trade.

![](images/745f1884-4c3c-4418-a9d2-4b05fdb0997b_1264x622.png)

This is what the cash flows look like on day 45 of our test (4/1/2022):

We have 7 trades before we hit the MaxPnL and make $100.

![](images/0c3a48b1-cf86-47ef-b0ad-09f8880277ae_1252x621.png)

Most days we see 1 trade, maybe 2. Only 1 out of the 75 days in the test saw more than 2 trades for the day before the target (MaxPnL) was hit and that’s the day shown above with 7 trades.

There are many different permutations of Strategy 0, and we’ll talk about some of them in a moment, however, these are the inputs required to achieve the results discussed above:

### Test 1:

- **MACDtop** - The upper limit of MACD = 1
- **MACDbottom** - The lower limit of MACD = -1
- **MaxPnL** - The upper limit of the DailyLimit = $50
- **MaxLossPnL** - The lower limit of the DailyLimit -$1,000
- **SL** - Stop loss = **250**
- **TP** - Take profit = 20
- **MACDDifftop** - The upper limit of the MACD differential = 1
- **MACDDiffbottom** - The lower limit of the MACD differential = -1
- **Data Series:** 36 range

### Applying Strategy 0 to Other Strategies & Other Ways To Increase Net Income

The underlying strategy we use is ideal for Strategy 0, which is why we chose it, but you don’t have to use it. You can apply Strategy 0 to any strategy. Ideally, you want a strategy with a low MAE, 50%+ probability, 5K+ trades per year and a profit factor of at least 1.

We’ve talked a bit about how to add Strategy 0 to another strategy above. In a nutshell, you want to add the ‘Dailylimitreached’ *variable* as well as the ‘MaxPnL’ and ‘MaxLossPnL’ *inputs* to the underlying strategy as shown above in Tab 1 and 2 of the **Conditions and Actions** section. You also want to add the third tab of the **Conditions and Actions** section, as well as the **Stops and Targets** section. You are using the variable and its inputs as a way to place a limit on the performance of the strategy. In other words, **Strategy 0’s net profit and cash flows are a derivative of the underlying strategy and those cash flows are more predictable in both quantity and amount.** I understand this might be confusing so please reach out if you have any questions about this.

There are many different permutations of Strategy 0. Keep in mind that trade probability goes up when MaxPnL goes down and vice versa. So the higher your daily net income limit, the lower your trade probability will be, but you might be able to make up for it with higher net profit. Again, you have to work this out through manual backtests, but it gives us a way to control or take advantage of the cash flows from a particular strategy rather than guess the direction of the market.

So you can potentially increase net income by: 1) increasing take profit, 2) increasing MaxPnL, 3) increasing stop loss. All three come with trade-offs, however. We looked at some of these trade-offs depending on which inputs are changed. Each test below is slightly different from Test 1 above.

### Test 2:

- MACDtop = 1
- MACDbottom = -1
- MaxPnL = $50
- MaxLossPnL = -$1,000
- SL = 60 ticks
- TP = 20 ticks
- MACDDifftop = 1
- MACDDiffbottom = -1
- Data Series: 36 range

  - **Net income increases slightly from $5,375 to $6,225 over a 75 day period.**
  - **The number of trades increases from 98 to 237.**
  - **The number of negative days increases from 3 to 4.**

### Test 3:

- MACDtop = 1
- MACDbottom = -1
- MaxPnL = $50
- MaxLossPnL = -$1,000
- SL = 100 ticks
- TP = 20 ticks
- MACDDifftop = 1
- MACDDiffbottom = -1
- Data Series: 36 range

  - **Net income decreases slightly from $5,375 to $5,205 over a 75 day period.**
  - **The number of trades increases from 98 to 132.**
  - **The number of negative days increases from 3 to 4.**

### Test 4:

- MACDtop = 1
- MACDbottom = -1
- MaxPnL = $50
- MaxLossPnL = -$1,000
- SL = 250 ticks
- TP = 20 ticks
- MACDDifftop = 2
- MACDDiffbottom = -2
- Data Series: 36 range

  - **Net income decreases slightly from $5,375 to $5,293 over a 75 day period.**
  - **The number of trades increases from 98 to 173.**
  - **The number of negative days increases from 3 to 4.**

### Test 5:

- MACDtop = 1
- MACDbottom = -1
- MaxPnL = $200
- MaxLossPnL = -$1,000
- SL = 250 ticks
- TP = 20 ticks
- MACDDifftop = 2
- MACDDiffbottom = -2
- Data Series: 36 range

  - **Net income increases from $5,375 to $8,940 over a 75 day period.**
  - **The number of trades increases from 98 to 433.**
  - **The number of negative days increases from 3 to 7.**

### Test 6:

- MACDtop = 1
- MACDbottom = -1
- MaxPnL = $1,000
- MaxLossPnL = -$1,000
- SL = 60 ticks
- TP = 30 ticks
- MACDDifftop = 2
- MACDDiffbottom = -2
- Data Series: 1 Minute

  - **Net income increases dramatically from $5,375 to $40,617 over a 75 day period.**
  - **The number of trades increases dramatically from 98 to 1843.**
  - **The number of negative days increases dramatically from 3 to 23.**

There are dozens of ways to look at this without having to worry about the traps of optimization.

You can also consider starting the strategy **after one or two negative trades**. This takes advantage of the strategy’s proclivity toward a net income of 0 or a profit factor of 1. While this needs to be done manually, it will help to increase the probability of a positive trade. In fact, I believe this has the potential to eliminate negative days altogether, **so you walk away with a fish every day**. This is something I’m personally working on and hope to share with you for the next publication. What makes this so hard is that we need a way to measure the number of negative trades leading up to the trade. At present, this is something I can only achieve manually. I’ve asked the Ninjatrader script team for help and they seemed to think it was impossible so I’m working with a few of you that have reached out over the year to see if this is something we can do, but as of today we’ve had no luck.

You can also add a limit order to either side of the trade and/or add a risk management program that increases contract size when a certain cumulative net income is reached, but again, this will have to be manual until we find someone who can write this for us outside of the strategy builder.

---

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Strategy 0 has the most potential of any strategy we’ve ever published. I could start another newsletter just studying its applications and I look forward to working with Strategy 0 more in the future. There are four main issues with Strategy 0, however:

1. It is not fully automated and must be enabled/reset every day.
2. It only makes around $100 / day on 1 contract. The only way to get to $1,000 avg daily profit would be to trade 10 contracts or to increase the MaxPnL, which increases risk.
3. Backtesting is difficult/manual.
4. Testing the strategy takes time and is prone to error due to semi-automation

Until we resolve some of these issues, the hunt continues…

---

## **Download Strategy 0 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/Copy%20of%20Strategy%200.zip "source: https://drive.google.com/file/d/1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/view?usp=share_link") (G-Drive)**

#### *Download Instructions*

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

*Column Definitions For Performance Chart:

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

💬 [2 comments](comments.md)
