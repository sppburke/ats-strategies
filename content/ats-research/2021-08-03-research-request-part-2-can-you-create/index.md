---
title: 'Research Request - Part 2: Can you create strategies that only trade during certain conditions?'
subtitle: Strategies Based on Volume and Time Conditionals
date: '2021-08-03'
updated: '2022-01-21'
url: https://automatedtradingstrategies.substack.com/p/research-request-part-2-can-you-create
slug: research-request-part-2-can-you-create
post_id: 39523117
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 527
comments: 0
reactions: 1
description: Strategies Based on Volume and Time Conditionals
cover_image: images/f010fb2b-da88-4a1b-9683-2b7f75d6b30c_480x480.gif
---

# Research Request - Part 2: Can you create strategies that only trade during certain conditions?

*Strategies Based on Volume and Time Conditionals*

> [Original post](https://automatedtradingstrategies.substack.com/p/research-request-part-2-can-you-create) · 2021-08-03 · ATS Research · paid subscribers

This is a follow up to a previous post on the creation of conditional strategies based on time and volume constraints. If you haven’t done so already, please take a moment to read [Part 1](../2021-08-03-research-request-can-you-create-strategies/index.md) first.

> **[Research Request: Can you create strategies that only trade during certain conditions?](../2021-08-03-research-request-can-you-create-strategies/index.md)** — Automated Trading Strategies, 2021-08-03
>
> The following research requests were sent in by our subscribers: Can you create strategies that only trade during certain conditions? Is there a way to discern a choppy, high volume session from a normal, high volume session? Question 2 is a subset of Question 1 so we’re going to answer them together as a 3 part post.

What Part 1 tells you is that we are well on our way to finding the holy grail of trade strategy, especially as we use different methodologies that help boost strategy performance. This post is going to make a few observations about the strategies we’ve found that use conditionals rather than optimizations to boost profitability and reduce risk.

The first conditional we’re going to talk about is time. Specifically, we focused on creating a strategy that only trades if certain conditions were met at a higher time frame like the 30 or 60 minute chart. Then we created a strategy to operate within a 5 or 15 minute data series as long as conditions were met at the higher (or lower in one case) time frame first.

The second conditional we’re going to talk about is volume. Specifically, we focused on creating a pathway that only allows a strategy to enter trades when volume decreases by 100% from the previous bar.

**Both conditionals had the effect of boosting profit factor and net profit.**

Click on the table to enlarge.

![](images/db28fdee-fd08-4711-9808-b97bd56a358d_1393x736.jpg)

[Strategy #31](../../strategy-descriptions/2021-09-07-automated-trading-strategy-31-subscribers/index.md) uses volume as the conditional. In this case, it takes [Strategy 8](../../strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md) and adds a volume conditional that only allows the strategy to enter a trade if the volume on the current bar is less than 100% of the volume of the previous bar. In other words, we only want to trade after a large drop in volume. We thought a volume expansion would be a better signal, but it turned out, at least with Strategy 8, that a volume contraction is a more profitable constraint. It produced a profit factor of 1.58 and a net profit of $120K for the year.

[Strategy #32](../../strategy-descriptions/2021-09-14-automated-trading-strategy-32-subscribers/index.md) is the same as #31, but only takes trades between the hours of 1 am and 11am EST. The result is a strategy with less trades, but a profit factor that jumps to 1.93 and a net profit of $84K. The result is a profit per trade that is nearly twice as much as Strategy #31. On average, it makes less than 1 trade a day.

These are the best strategies that came out of our research for conditional strategies. Ultimately, what we’ve found is that isolating a strategy by only entering a trade based on volume and/or time can boost profitability without increasing risk or the probability of overfitting. Instead of changing the parameters of the indicators within the strategy, we are creating conditionals around dimensions of the market like volume and time. Put another way, instead of only preparing for one path or possibility in the [Dark and Scary Forest](../../newsletter/2021-06-13-trading-is-a-dark-and-scary-forest/index.md) of trading, we’re preparing for every eventuality by focusing on ways to survive the hunt regardless of the chosen pathway.

Not all strategies are mentioned above. We are in the process of testing them now and will continue to look for ways to use time and volume to improve strategy performance going forward.
