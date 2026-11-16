---
title: Do Our Strategies Work On The E-Mini S&P 500 Futures Contract (ES)?
subtitle: Still hunting for clues...
date: '2021-12-22'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/do-our-strategies-work-on-the-e-mini
slug: do-our-strategies-work-on-the-e-mini
post_id: 45541571
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2198
comments: 0
reactions: 0
description: Still hunting for clues...
cover_image: images/667da1d3-a36d-410c-9876-6e38f70c6d31_348x408.jpg
---

# Do Our Strategies Work On The E-Mini S&P 500 Futures Contract (ES)?

*Still hunting for clues...*

> [Original post](https://automatedtradingstrategies.substack.com/p/do-our-strategies-work-on-the-e-mini) · 2021-12-22 · ATS Research · paid subscribers

![](images/28e71c4f-e0ff-4c35-9e93-3a69eae0a829_352x599.jpg)

*In the mystery story "[A Study in Scarlet](https://en.wikipedia.org/wiki/A_Study_in_Scarlet)", detective [Sherlock Holmes](https://en.wikipedia.org/wiki/Sherlock_Holmes) examines a clue which is later revealed to be intentionally misleading.*

The hunt for the holy grail of automated trade strategy is an evolutionary process. Our success is tied to the development of every clue. The hope is to then use those clues to unlock some basic truths about strategy development.

Most of our research is concentrated on the E-mini NASDAQ futures contract (NQ). For an overview of backtest results on the NQ contract, click [here](../2021-11-13-automated-trading-strategies-november/index.md). In this series, we’re looking at how our strategies perform when backtested against other futures contracts.

In this post, we’re asking the question:

**Do Our Strategies Work On The E-Mini S&P 500 Futures Contract (ES)?**

Before getting into the answer, let’s look at the research that came before it.

### Predecessor Research

The following research came about after the discovery of [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33/index.md). Based on preliminary results, Strategy 33 is one of our most robust strategies. One surprise that came out of this research was the performance of the E-Mini Russell 2000 Index Futures (RTY) contract. It posted a profit factor higher than anything we’ve seen from the E-Mini NASDAQ 100 Index Futures (NQ) contract.

The next step was to conduct a backtest on RTY to see if the performance for all strategies is comparable to Strategy 33 or if Strategy 33 is an anomaly.

#### RTY Backtest: The Results

The chart below is the RTY backtest from November of 2020 to November of 2021. It is based on trading 1 RTY contract.

![](images/23afb129-7b69-4252-9802-c52cca560052_1489x773.png)

**All strategies marked in yellow have been optimized.**

The results varied. On the whole, RTY posted lower net income and higher drawdowns, but there were a few noteworthy developments: Strategies 17 and 33.

**The strategy with the highest profit per trade for RTY is:** [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md). With only 57 trades for the entire year, it was profitable 65% of the time. It also had the highest net profit at $78K, a profit factor of 3.29 and a cumulative drawdown low that never went below $7,645.

**The strategy with the highest profit factor and return on max drawdown for RTY is:** [Strategy 17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md). With only 31 trades, it was profitable 61% of the time. It also has a profit factor of 4.99. This is quite remarkable. It means that the ratio of gross profit to loss is nearly 5x. In other words, the strategy made 5 times more than it lost during the period. Perhaps the most interesting attribute of Strategy 17 is that it has the lowest max drawdown percentage at -1.24% — in dollar terms that’s -$1,450 — which gave it the highest return on max drawdown at 1,237%. It also has a cumulative max drawdown low of $1,615. What does this mean: it means the account value never dropped below $1,615 (cumulative max drawdown), and the most the account value ever dropped from its high was -$1,450 (max drawdown).

The next step was to conduct a backtest on E-Mini Gold Futures (GC) to see how our strategies might perform with a non-equity based contract.

#### GC Backtest: The Results

In general, our strategies performed worse when backtested on the GC contract compared to the NQ futures contract. It could be that the inverse relationship that gold has with equities is creating a kind of headwind ‘noise’. We tested this theory out on Strategy 38 and it confirmed our suspicions. To read more about that click [here](../../strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md).

The chart below is the GC backtest from November of 2020 to November of 2021. It is based on trading 1 GC contract.

![](images/4c893b76-a66b-4f98-be86-34dc15100568_1539x725.png)

**[Our apologies for the small font, but you can enlarge by clicking on the table.]**

The results varied, but there were a few noteworthy developments: Strategies 10, 30, 33 and 34 are all worth looking into more, especially Strategy 10.

- [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) made over 10K trades for the year and makes ~48 trades per day. As a result, it has a profit per trade of only $8, so it’s best to trade with a flat rate commission plan. Still, with 10K trades it continues to have a profit factor of 1.20. In general, the more trades, particularly if they are in the same year, the more consistent performance metrics tend to be. The most interesting attribute of this strategy is that it has a drawdown of only $4,970 or -2.85%, giving it the highest return on max drawdown in the GC backtest at 2025%. So, this strategy made $100K over the last 12 months with a cumulative drawdown of only $5K.

Next, we decided to go back to equities with a backtest using the ES contract. What did we find?

#### ES Backtest: The Results

On the whole, we found less volatility, lower net incomes, and lower drawdowns. In total, our strategies made $1.1M for ES compared to $3.1M for NQ over the same period. Likewise, the average profit factor is 1.41 for ES and 1.50 for NQ.

The chart below is the ES backtest from November of 2020 to November of 2021. It is based on trading 1 ES contract.

![](images/f00e0d7a-5c4e-4d1a-bc85-1009706fac5f_1287x657.png)

The results varied, but there were a few noteworthy developments:

- You will notice a lower trade count for ES compared to NQ. The number of average trades per day is 3 for ES and 12 for NQ. And, this is after we used 18 range instead of 36 range for the data series as a way to increase trade count.
- On the whole, average drawdown is less. Average drawdown for NQ is -6.85%, whereas average drawdown for ES is -5.50%. In dollar terms, that equates to an average of $19K and $11K, respectively.
- If we had to choose one shining star for ES, it would be [Strategy 34](../../strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md). It only has 175 trades for the year, but it also has a profit factor of 2.28 and a net income of $92K — the highest net income of all strategies tested with ES.
- Another interesting note is the ‘lowest daily net profit/loss’. [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) has a ‘lowest daily net loss’ of -$1,887 with 2259 trades, $44K net profit and 1.21 profit factor. A low ‘lowest daily net loss’ is normal for a strategy with a low trade count, but not for a strategy with over 2,000 trades like Strategy 10. Strategy 10 was a star with the GC contract so we’re not surprised to see this performance under ES. **We’re going to add Strategy 10 (ES) to our [primary performance chart](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) to track over time in our next update.**

### **Holy Grail Comparison**

Our goal is to find the holy grail of automated trade strategy. With each backtest we grow closer, but we’re still on the hunt.

It’s been a year. Where do we stand now?

**When backtested with NQ**, Strategies [37](../../strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md) and [38](../../strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md) met four out of seven of our criteria for the holy grail of trade strategy (marked in bold print).

- Profit factor greater than 3
- **Annual drawdown less than 3% ***
- **Annual return on max drawdown greater than 500% ***
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually ***
- **More than 253 trades annually ***

**When backtested with RTY,** Strategy [17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md) met five out of seven of our criteria for the holy grail of trade strategy (marked in bold print).

- **Profit factor greater than 3 ***
- **Annual drawdown less than 3% ***
- **Annual return on max drawdown greater than 500% ***
- **Maximum daily net loss of -$1,000 ***
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually ***
- More than 253 trades annually

**When backtested with GC**, Strategy [10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) met four out of seven of our criteria for the holy grail of trade strategy (marked in bold print).

- Profit factor greater than 3
- **Annual drawdown less than 3% ***
- **Annual return on max drawdown greater than 500% ***
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually ***
- **More than 253 trades annually ***

**When backtested with ES**, Strategies [6](../../strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md) and [10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) met three out of seven of our criteria for the holy grail of trade strategy (marked in bold print).

- Profit factor greater than 3
- Annual drawdown less than 3%
- **Annual return on max drawdown greater than 500%** *
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually** *
- **More than 253 trades annually ***

So, we’ve achieved the following attributes:

- **Annual drawdown less than 3%**
- **Annual return on max drawdown greater than 500%**
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

But, we always seem to be three to four criteria away from the holy grail of automated trade strategy. In particular, we’re having a hard time with the following attributes:

- Profit factor greater than 3
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000

Several strategies have a profit factor over 3, like Strategy [17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md) (RTY) and Strategy [33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md) (RTY), but both make less than 253 trades annually and have an average daily profit that is much lower than $1,000.

Strategy [3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md) (NQ) makes a daily average profit greater than $1,000, but it only has a profit factor of 1.12.

Strategy [17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md) (RTY) also has a maximum daily net loss of -$680, but again, it only makes 31 trades annually.

Clearly, there’s something we’re missing when it comes to unlocking the relationship between net profit, profit factor and number of trades. The issue is frequency. We know how to find profitability, but not on a frequent basis. We know where to hunt, but it could take weeks or months before we find something. Is there a way to leverage what we ***do*** know in an effort to increase the frequency of profitable trades?

### What are we missing?

> **When you have eliminated the impossible, whatever remains, however improbable, must be the truth**. – *Sir Arthur Conan Doyle, stated by Sherlock Holmes.*

We’re hunting something that isn’t intuitive. So, we must rely on our observations to steer us in the right direction, wherever that may lead. We haven’t found the holy grail, but we can leverage what we’ve found along the way. What we’re finding are clues that help to inform a logic around the physics of strategy formulation.

We started creating this list of clues in the post: [How Can You Tell If An Automated Trading Strategy Will Perform Well Over Time?](../2021-10-10-how-can-you-tell-if-a-trading-strategy/index.md) Now that we’ve backtested NQ, GC, RTY and ES, we can add a few more clues to the list:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- in most cases, optimizing strategies based on parameters, inputs and chart types weakens a strategy
- in most cases, optimizing strategies based on fundamental attributes like start date and asset class can add to the strength of a strategy
- in most cases, strategies that perform well across multiple chart types and asset classes tend to be more robust
- in most cases, the higher the trade count, the more robust the strategy is
- in most cases, decreasing the data series creates a higher trade count and vice versa
- in some cases, you can increase the profit factor by increasing the data series

  - So, if you’re running the strategy at 36 range, you can reduce the number of trades by increasing the data series from 36 range to 72 range. Likewise, you can increase the number of trades by decreasing the data series from 36 to 18, or 9 range.
- in most cases, the lower the trade count, the higher the profit factor and vice versa
- in most cases, all strategies tend to trend toward a profit factor of 1

We’ll continue to build onto this list as we analyze the results of our upcoming backtests. We’ll also be discussing the implications of these clues in the upcoming annual report. For example, since we know we can achieve a high profit factor with low trade strategies, maybe we can create a strategy that fuses several low trade strategies together.

There’s also an interesting phenomenon with profit factor that we’ve been working on exploiting for the last 7 months. This research started with the post:

> **[Can We Maximize The Profit Factor By Focusing On Timing?](../2021-05-28-can-we-maximize-the-profit-factor/index.md)** — Automated Trading Strategies, 2021-05-28
>
> This is the first of a series of posts based on research requests submitted by subscribers. While we share our answer with all subscribers, only paid subscribers can request research. This subscriber wanted to know what the impact of optimizing strategies based on time period would be.

It pertains to the last clue in our list of clues above: If you run enough strategies, you’ll notice that many trend toward a profit factor of 1. So, it’s not unusual to see a strategy with an annual $1 million gross profit and $1 million gross loss. If we dig a little deeper into what this is telling us, it’s that the holy grail of automated trading strategy may be opposite sides of the same coin. In other words, perhaps the best way to carve into the “loss” side of the equation is to simply “flip” the strategy command at a certain point — then the loss becomes a profit. So, the holy grail of automated trade strategy isn’t really the strategy itself, but a function of knowing **when to reverse or flip the command structure on** ***any*** **strategy**.

What little progress we’ve made here can be summed up in the paragraph above, but we continue to research this phenomenon. Perhaps you’ll have better luck. Please let us know if you have any insights here.

### What’s Next

Next, we’re going to:

- backtest the E-mini Dow Futures contract (YM) and the E-mini Crude Oil Futures contract (CL).
- update our [crypto](../2021-09-01-do-our-automated-trading-strategies/index.md) backtest and start looking into FX
- continue to identify strategies that perform well regardless of the data series or asset that we backtest it on, i.e., [Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md), [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md), [Strategy 23](../../strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md), [Strategy 30](../../strategy-descriptions/2021-08-27-automated-trading-strategy-30-subscribers/index.md), [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md), and [Strategy 38](../../strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md) .
