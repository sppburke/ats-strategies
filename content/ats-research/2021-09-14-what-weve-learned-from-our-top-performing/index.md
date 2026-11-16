---
title: What We've Learned From Our Top Performing Strategies
date: '2021-09-14'
updated: '2021-09-16'
url: https://automatedtradingstrategies.substack.com/p/what-weve-learned-from-our-top-performing
slug: what-weve-learned-from-our-top-performing
post_id: 41310427
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1005
comments: 0
reactions: 0
description: This is a follow up to our September Update and a review of how we’re using our top performing strategies to develop the holy grail of trade strategy.
cover_image: images/d8ebc1b6-65a4-4829-9d07-5938febfbe4f_1800x1200.jpg
---

# What We've Learned From Our Top Performing Strategies

> [Original post](https://automatedtradingstrategies.substack.com/p/what-weve-learned-from-our-top-performing) · 2021-09-14 · ATS Research · paid subscribers

![](images/d8ebc1b6-65a4-4829-9d07-5938febfbe4f_1800x1200.jpg)

**The Thinker* in *[The Gates of Hell](https://en.wikipedia.org/wiki/The_Gates_of_Hell)* at the [Musée Rodin](https://en.wikipedia.org/wiki/Mus%C3%A9e_Rodin)*

This is a follow up to our [September Update](../2021-09-14-automated-trading-strategies-september/index.md) and a review of how we’re using our [top performing strategies](../2021-09-14-our-top-5-automated-trading-strategies/index.md) to develop the holy grail of trade strategy.

In summary, these are our top performing strategies by performance.

- **[Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md)** has the highest net profitability at $331K.
- **[Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md)** has the highest profit per day at $1,311.
- **[Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md)** has the highest daily cumulative profit at $331K.
- **[Strategy 8](../../strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md)**has the highest percent profitability at 58%.
- **[Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md)** has the highest return on max draw at 1958%.
- **[Strategy 23](../../strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md)** is the only strategy in this range with a drawdown of less than 1%
- **[Strategy 23](../../strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md)**has the lowest daily net profit at $1,675.
- **[Strategy 25](../../strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md)** has the highest daily net profit at $19K.
- **[Strategy 28](../../strategy-descriptions/2021-08-10-automated-trading-strategy-28/index.md)**has the lowest daily cumulative profit at $9,690.
- **[Strategy 28](../../strategy-descriptions/2021-08-10-automated-trading-strategy-28/index.md)**has the highest profit per trade at $525/trade.
- **[Strategy 32](../../strategy-descriptions/2021-09-14-automated-trading-strategy-32-subscribers/index.md)** has the highest profit factor at 1.93.

(For links to all strategies and an updated table, click [here.](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md))

[Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md) continues to have the highest profitability and number of trades. As you can see from the chart below taken from our first publication, the Strategy also continues to perform better.

![](images/ba1dae77-4786-4bd3-987a-58530b76e6f0_721x174.png)

When we first started, we published backtest results for the period 1/6/2020 to 1/6/2021, as shown in the chart above. Strategy 3 had the highest net profit and number of trades then, and still does. Interestingly, the number of trades has actually decreased while profitability has increased, which increased net profit per day from $763 to $1,311, and profit per trade from $8 to $11.

Strategy 3 uses a simple algorithm that goes long when the Polarized Fractal Efficiency Indicator (PFE) is rising and short when it’s falling. The same is true for [Strategy 8](../../strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md), but is also continues to have a large max drawdown.

When we first started, [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) had a profit factor of only 1.02, and a net profitability of less than $19K, but as of the latest backtest, the profit factor is 1.16 and net profitability is one of the highest at 172K (see below).

![](images/9d5b1fbb-2566-43a6-9b99-eff0e1b0f856_1497x700.png)

*[Our apologies for the small font, but you can enlarge by clicking on the table.]*

It is important to note that most of the increase is due to the adoption of a better backtesting methodology, so the strategy has been consistently profitable throughout the year (you can read more about our switch from NT7 to NT8 and the impact it had on our backtest results by reading the July update [here](../2021-07-21-july-update-our-automated-trading/index.md)).

In addition to high profitability, Strategy 10 also has a surprisingly low drawdown at 3%, which is why it has the highest return on max draw at 1958%.

What makes Strategy #10 so unique? It uses the FisherTransform (Period 10) indicator and is looking for a sharp reversal with the following commands:

**Enter Long** -

- When FisherTransform 2 bars ago is greater than FisherTransform 1 bar ago.
- When FisherTransform 1 bars ago is less than FisherTransform current.
- When FisherTransform current is greater than 0.

**Exit Long:**

- When FisherTransform is falling.

**Enter Short** -

- When FisherTransform 2 bars ago is less than FisherTransform 1 bar ago.
- When FisherTransform 1 bars ago is greater than FisherTransform current.
- When FisherTransform current is less than 0.

**Exit Short:**

- When FisherTransform is rising.

We will continue to study the attributes of Strategy 10 to see if we can use them to create a master strategy.

**[Strategy 23](../../strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md)** has the lowest drawdown percentage and the lowest daily net profit loss, but it also low in net profit so we’re **not** going to focus on this strategy going forward.

**[Strategy 25](../../strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md)** has the highest daily net profit at $19K and an annual profit factor of 1.4. What makes Strategy #25 so special? It uses the Volume-weighted Moving Average (*VWMA*). It also uses two time series: 15 minute and 5 minute, using the following commands:

**Enter Long**:

- When VWMA (90) crosses above VWMA (180). The Input series for both is 5 min. or the default data series.

**Enter Short:**

- When VWMA (90) crosses below VWMA (180). The Input series for both is 15 min.

While we like this strategy, it has a low number of trades, which means the current results might not be consistent. We will continue to monitor and study this strategy to see if we can increase the number of trades while utilizing the unique attributes that make this strategy so powerful - namely, the use of two time periods and the Volume-weighted Moving Average. Our first attempt at this was with **[Strategy 28](../../strategy-descriptions/2021-08-10-automated-trading-strategy-28/index.md). Like Strategy 25, it uses both VWMA and two time periods, but it does so under slightly different conditions.** This might be why it has the lowest daily cumulative profit at $9,690 and the highest profit per trade at $525/trade. Unlike Strategy 25, Strategy 28 splits the trade into four commands and tightens the parameters of the indicator:

**Enter Long**:

- When VWMA (36) crosses above VWMA (72) using 15 minute data series.

**Exit Long:**

- When VWMA (36) crosses below VWMA (72) using 60 minute or default data series.

**Enter Short:**

- When VWMA (36) crosses below VWMA (72) using 15 minute data series.

**Exit Short:**

- When VWMA (36) crosses above VWMA (72) using 60 minute or default data series.

Again, the biggest issue with Strategy 28 is the low number of trades, which makes the backtest results unreliable. We need to study this strategy and its attributes more to gain a better understanding of its long term performance.

## What Next?

What can we glean from our best performing strategies? FisherTransform and the Volume-weighted Moving Average have emerged as powerful indicators. The use of multiple time periods is also powerful. Since Strategy 3 and 10 are both marked by a large number of trades and Strategy 25 and 28 are marked by a low number of trades, we’re going to see if we can merge the attributes found in all four in hopes of finding a strategy that has a higher number of trades and greater profitability with a low drawdown.
