---
title: 'Automated Strategy Development: High Win Rates & Correlation Studies '
subtitle: ISO rational and irrational models to find the holy grail.
date: '2023-05-16'
updated: '2023-05-16'
url: https://automatedtradingstrategies.substack.com/p/automated-strategy-development-high
slug: automated-strategy-development-high
post_id: 121561179
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
tags:
- trading strategies
- ninjatrader
- automated trading
wordcount: 1458
comments: 2
reactions: 4
description: ISO rational and irrational models to find the holy grail.
cover_image: images/8fb22739-ab89-4833-a78a-c11455039006_860x900.png
---

# Automated Strategy Development: High Win Rates & Correlation Studies 

*ISO rational and irrational models to find the holy grail.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-strategy-development-high) · 2023-05-16 · ATS Research · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy.

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

---

### The Holy Grail of Automated Trading Strategy

Now that we’re over two years in, I can’t help but wonder if the holy grail of automated trading strategy even exists.

In a perfect world, the holy grail is a strategy that forecasts every movement the market makes, but we’d settle for a strategy that had a 100% win rate. The former is the unicorn, a fiction, rarely *if ever* seen. The latter is much more tangible. It feels more rational. Hunting for a unicorn is by its very nature irrational. Still, if given such a choice, I would choose the irrational option every day and twice on Sunday.

I think it’s time to approach this question from both a rational ***and*** what some would call an **irrational** or biological perspective. In the first group are “strategies with a high win rate”. In the second group, we’re going to look at a few “irrational models” in sub-atomic physics and AI/ML to see if they can help find the unicorn.

### Rational Hunt: How to Create Strategies With A High Win Rate

From a rational perspective, finding the holy grail is about identifying the best times to trade. That may be a time of day or day of week. It may be a certain market condition. Ultimately, from a rational perspective, the best time to trade is also the most predictable. In the same way that a ‘mudder’ refers to a horse that runs faster in the rain, we’re hunting for a strategy that does best under certain conditions.

We’ve learned a lot from our forward testing over the last two quarters. The most salient takeaways are as follows:

<!-- paywall-break: everything below was behind the subscriber paywall -->

1. **the highest performing strategies tend to have the highest win rate**. While profit factor and net profit are important, strategies with the highest win rate have better forward tests. Why? A high win rate gives the backtest more room for error. A strategy with a low win rate and a high profit factor might perform well in backtests, but one missed trade can throw off strategy performance considerably.
2. **strategies with the highest win rate tend to have a tight take profit.** While natural stops and take profits are always preferred, you can force a higher win rate on any strategy with a tight take profit (20 ticks).
3. **strategies with the highest win rate take advantage of high performing/high probability time periods.** One way to force a higher win rate is to only trade during those time periods with the highest win rate. Another way to force a higher win rate is to reverse (flip) the command on those time periods with the lowest win rate.
4. **strategies with the highest win rate may take advantage of market extremes**. Yet another way to force a higher win rate is to focus on indicator/parameter extremes like we did in [Strategy 66](../../strategy-descriptions/2023-05-04-strategy-66/index.md).

Based on these observations, we’re going to take a slight detour over the next 3 months. Instead of introducing 6 new strategies, we’ll be creating “high win rate” versions of all strategies based on the attributes above. Then we’ll select the highest win rate strategies with the lowest MAE.

Over the next two weeks I’ll be developing a template for use in this project. Thank you to our prodigy Steve for getting us started here. The goal is to have a “High Win Rate” template that includes:

- day of week filters
- time period filters
- standard stop loss of 500 and 20
- contract selection (native)
- parameter extreme options

If you can think of anything else to include in the template, please let me know so I can send to Jim asap.

### Irrational Hunt: The Unseen World of Market Correlations

![](images/8fb22739-ab89-4833-a78a-c11455039006_860x900.png)

*Alchemist symbol for gold, symbol of the sun and godhead in many religions, symbol for zero point energy*

At this point in the hunt, I think it’s important to recognize the limitations of rational models, especially with regard to tracking and identifying something that is inherently irrational.

I have always been intrigued by the study of sub-atomic physics. It is a study of the unseen laws of nature. Newton’s laws captured the world we see, but could not explain what was happening beyond the veil.

It’s no surprise that I’m a fan of sub-atomic physics. Technicians are masters of finding patterns in the unseen. We use trend lines, pivots, support and resistance levels, OHLC and a host of other indicators to help create a technical price map.

A good technician can turn the following price chart:

![](images/59dd5a62-4eb6-44b3-988d-ec508ac117cb_2536x607.png)

..into this:

![](images/fc4f7c26-bb89-4aa5-982a-8cdf85a04043_2531x585.png)

A previously unseen pattern emerges and exposes a goldmine of opportunity.

Experiments in quantum physics seem almost magical, and yet can be duplicated. One of the most famous of these is the double-slit theory, which suggests that all light exists as a wave of potential until we lock eyes on or “observe” it.

Another fascinating experiment, and arguably the most famous, utilizes the phenomenon Albert Einstein referred to as ‘spooky action at a distance’, also referred to as quantum entanglement. The experiment shows that if you “observe” a particle in one place, another particle—even a light-year away—will instantly change its properties, as if the two are connected. Incidentally, the trio that created the experiments that proved this connection were awarded the Nobel Prize for Physics in 2022.

In both scenarios, the observer is at the center of the model. In the same way that the double slit theory places attention on the observer to focus potential into a single mass or particle, so does the market by distilling all potential values for an asset into a single price for the observer. In the same way that quantum entanglement takes an observed particle and relates it to some other particle in the universe, asset prices in the market tend to become locked or correlated with one another.

[Researchers](https://www.allaboutcircuits.com/news/inspired-by-pavlov-researchers-use-light-to-bring-classical-conditioning-to-ai/) at the University of Oxford applied the use of correlations to simplified neural circuitry. The goal was to use the basic associative learning process of classical conditioning (think Pavlov’s Dog) to advance AI/ML. While traditional AI/ML processes require significant datasets during the learning process, this new process uses “memory material to learn patterns and associate similar features in datasets”. Conventional AI systems recognize a rabbit after assimilating 10,000 images. This new process can achieve similar results with five correlated image pairs. The researchers observed that correlating two different inputs can generate a similar output if the inputs are simultaneously applied. “The association between these inputs could allow the association of multiple data streams, including various wavelengths over a single element…”

According to the University of Oxford, this research may be the next step in machine learning algorithms and architecture innovations.

### Development Takeaways & Next Steps

There’s a lot to unpack here in terms of practical application, but I think it’s clear that the next step requires a deeper knowledge of the market than most rational indicators can provide. Rational thinking can uncover a few hacks for a high win rate, but it can never truly uncover the secrets of the holy grail of automated trading. For that, we need to figure out a way to resonate with the market.

I believe this resonance can be achieved with the use of correlations. This is where I could use your help. The question is, correlation with what? Should we be correlating returns or prices? Perhaps we should be more concerned with strategy correlations rather than price correlations. Maybe correlation refers to the way in which different time periods (1 min, 5 min, 30 min) or bar types (minute, volume, range, tick) correlate with one another? Perhaps, as they did with the AI/ML experiment, we should be measuring the substrate or the price differential between markets. Perhaps R squared is a better model of Pearson correlation than the native indicator found in NT8?

I want to be clear, instead of using correlation as a measure of diversification, we want to use it as a measure of relationship.

We’re in new territory here. I look forward to your thoughts/feedback below or by email.

---

💬 [2 comments](comments.md)
