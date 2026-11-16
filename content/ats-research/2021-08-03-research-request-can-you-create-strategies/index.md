---
title: 'Research Request - Part 1: Can you create strategies that only trade during certain conditions?'
subtitle: The Hunt For Conditional Strategies
date: '2021-08-03'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/research-request-can-you-create-strategies
slug: research-request-can-you-create-strategies
post_id: 39315389
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1121
comments: 0
reactions: 1
description: The Hunt For Conditional Strategies
cover_image: images/ed8dc098-338b-4733-864d-a5622c0f53b2_500x210.gif
---

# Research Request - Part 1: Can you create strategies that only trade during certain conditions?

*The Hunt For Conditional Strategies*

> [Original post](https://automatedtradingstrategies.substack.com/p/research-request-can-you-create-strategies) · 2021-08-03 · ATS Research · paid subscribers

**The following research requests were sent in by our subscribers:**

1. **Can you create strategies that only trade during certain conditions?**
2. **Is there a way to discern a choppy, high volume session from a normal, high volume session?**

Question 2 is a subset of Question 1 so we’re going to answer them together as a 3 part post.

In Part 1, we’ll be doing some housekeeping and talking about our approach and the use of conditional strategies.

In Part 2, we’ll be reviewing the strategies we created using conditional strategies based on time and volume constraints. (subscribers only)

## Housekeeping

Just a few things to share…

1) It’s taken a while, but all three of us are finally fully functional on NT8, which has a more robust backtesting methodology — click [here](../2021-07-21-july-update-our-automated-trading/index.md) to read more about why we made that transition.

2) We’ve also updated all strategies to NT8 and are very pleased with backtest results, especially with regard to backtest accuracy. We test our backtests by comparing the actual trade results against the backtest average. If we trade a strategy for a week and the average numbers are the same or better than the backtest, we publish it. If they aren’t, we test another week that is not adjacent to the first. So we would test week 1 and week 3, not week 1 and week 2.

3) We’ve added a few more strategies to the table below and they are currently being tested. I will be publishing descriptions for how to duplicate and/or download strategies 25 through 33 in the following weeks.

Click on the table to enlarge. For a list of all strategies click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).

![](images/aecca25f-43d9-4c33-af72-f49f2ccb0153_1393x736.jpg)

4) You will notice that almost all strategies after Strategy 22 have a profit factor that is higher than our average of 1.26. Since we’re able to create and test strategies faster, we’ll be publishing more strategies, but we won’t be publishing any strategies with a profit factor below 1.30 going forward. This is consistent with our goal — a profit factor greater than 3. It is our hope that we continue to raise this threshold.

## The Hunt For Conditional Strategies

Back to the research question: **Can you create strategies that only trade during certain conditions?**

In a way, this is what we’re already doing. In particular, ***we’ve decided to focus on the conditions of the market rather than the parameters of the indicators within the strategy***. Most of our strategies build on one another. And, we’ve found that the strategies that build on one another — without optimizing the parameters of the indicators within the strategy — tend to be more reliable.

## Our Approach

As a quick callback to an earlier [post](../2021-04-17-i-found-the-holy-grail-of-automated/index.md) — we decided to stop using stops and take profit orders in strategies after being impaled by a unicorn (read: one of our earliest strategies was a dud).

What happened?

We thought we found the holy grail. We couldn’t wait to test this strategy live. About half way in, we realized there was an issue. What we learned is that due to the methodology used to calculate historical data, the back-tester on Ninjatrader 7 did not have the ability to accurately depict market movements when tight take profits and stop losses are used. Later on, when trying to test the use of [Renko bars over Range bars](../2021-07-05-research-question-what-if-we-use/index.md), we ran into a similar issue. What followed was a massive overhaul of our backtesting process. This is an excerpt from a [post](../2021-06-25-overfitting-what-is-it-and-what-can/index.md) we wrote about some of the changes in our process that put us in search of conditional strategies. Number two on the list was a change in the conditions of the strategy, not the parameters:

> **Change the conditions of the strategy, not the hyper-parameters:** We don’t just want to create the machine, we want to change the surroundings or the environment of the machine. We want to create resistance to overfitting **within** the strategy itself. Put yet another way, we want to create the machine **and** define the conditional path it takes within the strategy. By doing so, we aren’t as concerned with the hyper-parameters as we are the conditions of the strategy. For example, we aren’t as concerned with optimizing the hyperparameters of MACD (*slow parameter, smooth, and fast)* as much as we are with creating a condition that triggers an action (MACD cross when volume is higher than 3000). The trader can then update the volume accordingly rather than the hyperparameters of MACD. Volume sets the condition. In this way, the holy grail could be a moving target.

I like the way statistics help us to describe the performance of strategies, but it has limitations in terms of optimization. Ultimately, we’re trying to find the best way to optimize a strategy without optimizing its parameters and we think the use of stacked conditionals is the best way to proceed.

**Conditional Strategies**

A conditional strategy is a strategy that works within a set of conditions. The strategy itself creates the signal, i.e. MACD cross above MACD (avg) and then the set of conditions creates the pathway in which that strategy can travel. Presumably, by only trading in a conditional pathway, the strategy will eliminate more bad trades than good, thereby increasing profitability. The goal is to stack each of these pathways on top of each other in search of an optimal pathway. So we are in search of optimal pathways as much as we are the optimal strategy to trade within it.

![](images/1e55640c-f03e-4940-bda0-8b03bfa76851_480x480.gif)

And within each block, the following process is happening:

![](images/b2336e6f-06ea-472a-852c-bccbe510c96c_500x210.gif)

We’ve tried many different pathways in the search for conditional constraints that boost strategy performance, including day of week, time of year, time of month, number of ticks, range of price, and speed of price movement, but the best conditionals, **the most effective,** were based on creating a conditional with volume and timing (data series and time of day). We’re also looking at creating a pathway on top of these conditionals that’s based on stops and losses.

So you can think of it like Lego pieces.

![](images/6da688f0-2142-4424-9b6e-93cb07de7aca_480x270.gif)

The first piece is the strategy itself. Then we place limitations or conditionals on the strategy with volume and timing and then we refine with stops and take profit orders based on backtest results. Specifically, you want to put your take profit just inside the average dollar amount per trade and your stop loss at the extreme (per the backtest). This works particularly well for strategies that are profitable at least 50% of the time.

Now let’s move on to the actual strategies. In Part 2, we’ll be discussing the strategies we created using conditionals based on time and volume constraints.

**Click [here](../2021-08-03-research-request-part-2-can-you-create/index.md) to continue on to Part 2 or click on the post below.**

> **[Research Request - Part 2: Can you create strategies that only trade during certain conditions?](../2021-08-03-research-request-part-2-can-you-create/index.md)** — Automated Trading Strategies, 2021-08-03
>
> Our goal is to find the holy grail of trade strategy and every building block is getting us closer to that goal. Our strategies are a way of documenting the progress made. This is a follow up to a previous post on the creation of conditional strategies based on time and volume constraints. If you haven’t done so already, please take a moment to read Par…
