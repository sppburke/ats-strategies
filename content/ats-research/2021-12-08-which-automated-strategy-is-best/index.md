---
title: 'Which Automated Trading Strategy Is Best For Trading Micro E-mini Futures Contracts '
date: '2021-12-08'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/which-automated-strategy-is-best
slug: which-automated-strategy-is-best
post_id: 44371099
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 930
comments: 0
reactions: 1
description: This post is in response to a question asked by a subscriber.
cover_image: images/89053f4d-c3cb-450d-8546-994d60c144ca_800x1038.jpg
---

# Which Automated Trading Strategy Is Best For Trading Micro E-mini Futures Contracts 

> [Original post](https://automatedtradingstrategies.substack.com/p/which-automated-strategy-is-best) · 2021-12-08 · ATS Research · paid subscribers

![](images/89053f4d-c3cb-450d-8546-994d60c144ca_800x1038.jpg)

*“The Tortoise and the Hare”, from *Aesop’s Fables.* Illustration by [Arthur Rackham](https://en.wikipedia.org/wiki/Arthur_Rackham), 1912*

This post is in response to a question asked by a subscriber. I asked him if we could share the answer with the group and he said yes.

The question was:

> **Which automated trading strategy is best for trading micro e-mini futures contracts and what is the best data series to use with it?**

We’ve answered this a bit in the post: [How Much Do You Need To Start Trading An Automated Trading Strategy?](../2021-10-25-how-much-do-you-need-to-trade-an/index.md), specifically in the section titled, “‘What If I Don’t Have $15K’”, but we want to use this post to tackle it head on because micros are a great way to start out.

**Micro e-mini futures**

Micro contracts are a fraction of the size of their e-mini brethren. Introduced by the [CME Group](https://www.cmegroup.com/markets/microsuite.html#) in 2019, the MNQ is just 1/10th the size of the NQ so you won’t make as much money, but you won’t lose as much either. Instead of a $15K account, you can get started with a $5K account or even smaller.

We like to use the **annual** **max drawdown** of a strategy as the lower limit on the amount required to trade it. Here’s a table providing performance stats for MNQ from 08/01/2020 to 08/01/2021 **sorted by** **annual** **max drawdown**:

![](images/8030cae4-da36-4544-8982-f9392ab84353_1329x566.png)

*click to enlarge*

The **max annual drawdown** for the micro MNQ contract ranges from -$602 ([Strategy 23](../../strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md)) to -$6,167 ([Strategy 4](../../newsletter/2021-01-14-automated-trading-strategy-4/index.md)). Compare that to the NQ contract that has a **max annual drawdown** that ranges from -$3,880 ([Strategy 23](../../strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md)) to -$46,600 ([Strategy 29](../../strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md)) over the same time period.

### **The benefits of scale**

One of the best attributes of the futures market is its scalability. The holy grail of trade strategy for a micro e-mini NASDAQ (MNQ) contract should also work for the e-mini NASDAQ (NQ). These two markets don’t move in perfect tandem, but they are very close. The same can be said for the micro crude oil contract, the micro bitcoin contract and micro treasuries. You can start with one micro contract and then grow to two contracts and so on. When you hit 5 contracts it might be hard to get filled, so you can upgrade.  Micros give traders the ability to scale in and out of positions with more control and accuracy.

It may seem like you’re not making progress when trading micros for the first year, but in futures trading, slow and steady wins the race. Both traders will reach the end, but the turtle doesn’t pay as much to get there. Over time, the hare, while faster, loses ground to losses while the turtle is more profitable through the employment of temperance—which leads to loss mitigation, and scale—which leads to profit growth. As a side note, we’re currently in the process of trying to automate the [Turtles trading strategy.](https://www.investopedia.com/articles/trading/08/turtle-trading.asp)

### **Before getting started…**

We advise running all strategies, even for micros, in simulation mode for a few weeks/months before going live. Watch how it moves. Make sure the trades are in line with expectations and do a backtest at the end of each day for comparison (you can create [multiple simulation accounts](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?multiple_simulation_accounts.htm) in NT8 by the way).

Every strategy is a different animal, and you need to understand how it moves before trading it live. One of the hardest things about running a strategy that doesn’t trade every day is managing expectations through the flat periods. The best way to prepare for this is via live simulation.

### **Now, back to the question…**

Based on some cursory research, it looks like [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md) is the best place to start. In my opinion, it is the most robust/strongest strategy that we have in that it seems to hold up across data series (ticks, minutes, range) and asset types (MNQ, NQ, RTY).

We ran Strategy 33 on several micro contracts using different data series from 11/01/2020 to 11/01/2021. We looked for those contracts that had the:

- highest profit factor with the
- highest number of trades.

That usually brought us to the **MNQ** (Micro E-mini NASDAQ)**, M2K** (Micro E-mini Russell 2000) and **MES** (Micro E-mini S&P 500). **MYM** (Micro E-mini Dow) also deserves some mention. It’s not surprising that these are all equity based.

### What’s the best data series to use?

You will find that the time based (30 second, 1 minute, 5 minute) data series has the highest profit factor/trades/net profitability. We also checked to see if trades from one data series were the same (highly correlated) as others as there might be an opportunity to run several low trade/high profit factor strategies concurrently. Some are perfectly correlated to the day and others are not, meaning that some data series have micro contracts that are highly correlated and others do not. Likewise, some data series are highly correlated with other data series and others are not. This would be the next iteration of this research. You will want to look for negative correlation based on net income making sure to account for all days, not just those with income. You’re looking for data series/micro contracts that tend to trade on alternating days.

As always, let us know if you have any questions.

All charts referenced above are provided below and are based on a one year time frame: 11/01/2020–11/01/2021

Click on the chart to enlarge.

____________________________________________

Strategy 33_Micros_18 Range

![](images/d96fd8d1-a9bf-4364-8442-ad72ef414e47_800x151.png)

Strategy 33_Micros_36 Range

![](images/d54c9bdb-6f89-42b2-96f4-9334a46bc23a_800x200.png)

Strategy 33_Micros_669 Tick

![](images/64a48a63-2c44-46b3-be3b-c6f1718194c6_800x194.png)

Strategy 33_Micros_1000 tick

![](images/7590d082-9a82-49b1-977f-ac32109a0690_800x201.png)

Strategy 33_Micros_500 Volume

![](images/713bcb56-3319-49f6-ab5d-b16168c38bc4_800x197.png)

Strategy 33_Micros_1000 Volume

![](images/d1a7ea0e-12b8-4f32-8a4e-e32dbe3f7569_800x201.png)

Strategy 33_Micros_30 seconds

![](images/5ef65e7a-27e9-4ed5-a02e-fc1c0396718f_800x197.png)

Strategy 33_Micros_1 minute

![](images/26e5c1f6-2002-4430-81e2-2cb7aa3ba12a_800x186.png)

Strategy 33_Micros_5 minute

![](images/0d81efbe-6560-4d37-ba13-5272e26f13da_800x198.png)
