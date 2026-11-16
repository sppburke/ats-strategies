---
title: How Well Do Our Strategies Work On Gold (GC) Futures?
subtitle: Is The Holy Grail of Automated Trade Strategy Really About Gold (GC)?
date: '2021-11-27'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/how-well-do-our-strategies-work-on
slug: how-well-do-our-strategies-work-on
post_id: 44188236
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1141
comments: 0
reactions: 0
description: Is The Holy Grail of Automated Trade Strategy Really About Gold (GC)?
cover_image: images/0d3c42ba-95d5-45b7-8785-3e08ce8b2140_1243x791.jpg
---

# How Well Do Our Strategies Work On Gold (GC) Futures?

*Is The Holy Grail of Automated Trade Strategy Really About Gold (GC)?*

> [Original post](https://automatedtradingstrategies.substack.com/p/how-well-do-our-strategies-work-on) · 2021-11-27 · ATS Research · paid subscribers

![](images/0d3c42ba-95d5-45b7-8785-3e08ce8b2140_1243x791.jpg)

****Illustration of giant ants chasing Indian gold-hunters.** The gold-digging ant is a mythical insect described in classical documents as being dog- or fox-sized. These ants are said to dig up gold in sandy areas. According to some versions of the Physiologus, they came from Ethiopia. Herodotus claimed they came from India.**

In a previous life I lived in Chandler, Arizona. It’s impossible to live in Arizona without catching a bit of gold fever and that’s exactly what happened. I purchased a metal detector and went to every gold hunting event in the area. You’d think my love of gold would transfer to the futures market, but the gold market is hard to trade. It has its own movement. Personally, I think the gold market is easier to manipulate because it’s not an index. I won’t even go into the impact of [fake](https://www.reuters.com/article/us-gold-swiss-fakes-exclusive/exclusive-fake-branded-bars-slip-dirty-gold-into-world-markets-idUSKCN1VI0DD) or counterfeit gold bars in the market. As a result, (and this is just my opinion) many of the market structure triggers I look for in the NQ or equities market don’t exist in the gold market. But, the same reasons that make it difficult for ***me*** to trade, might also make it perfect for someone else. That’s why you have to find your market.

On November 5, we published the post: [Which Equity Index Will Lead To The Holy Grail Of Automated Trade Strategy: NQ Vs. RTY](../2021-11-05-which-equity-index-will-lead-to-the/index.md). We compared the performance of the NQ futures contract to the RTY futures contract. In this post we’re going to look at a backtest of our strategies on the GC (Gold) futures contract.

### GC Backtest: The Results

In general, our strategies did not perform well with the GC futures contract. This isn’t particularly surprising as gold (like bonds) tends to have an inverse relationship with equities. This is because gold is viewed as a safe haven when stock prices fall. There are a few exceptions to this rule, and we’ll talk about them in a moment, but **in general our strategies performed worse when backtested on the GC contract compared to the NQ futures contract.**

These are the backtest results:

![](images/4c893b76-a66b-4f98-be86-34dc15100568_1539x725.png)

**[Our apologies for the small font, but you can enlarge by clicking on the table.]**

First, a bit about how we selected the data series to use for each strategy. This is always hard to gauge. We decided to use the number of trades in the NQ backtest as a basis for comparison. So, each backtest is based on the data series that gets us closest to the number of trades in the NQ backtest.

Second, we removed most of the optimized strategies with less than 100 trades.

Third, Strategy 16, 17 and 35 were optimized using the GC contract. We have found optimized strategies to be less reliable and won't be publishing any additional optimized strategies, but wanted to include a few here for good measure and comparison.

Now, let’s get into the analysis:

- On the whole, every performance indicator performed poorly. Some strategies, like Strategy 26, 32 and 36 performed so poorly that it’s worth looking into the inverse Strategy. When we reversed Strategy 26, the profit factor was 1.12 (compared to .77). Likewise, the net profit was $28K (compared to -$29K). While much better, the profit factor is still low.
- It makes sense that strategies that performed well using equity based instruments perform better than gold (because of the inverse relationship between gold and stock prices) there’s also an expectation that a good strategy would work regardless of the market. It’s hard to say at this point in our research which expectation is the right one to have. What we do know is that how well a strategy performs across multiple asset classes and data series’ can be an indicator of forward strength. Strategies 10, 16, 17, 30, 33, 34, and 35 all performed well in the GC backtest. Strategies 16, 17 and 35 are optimized so we expect for them to be better, but inconsistent. Strategies 10, 30, 33 and 34 are all worth looking into more, especially Strategy 10.
- [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) made over 10K trades for the year and makes ~48 trades per day. As a result, it has a profit per trade of only $8, so it’s best to trade with a flat rate commission plan. Still, with 10K trades it continues to have a profit factor of 1.20. In general, the larger the sample size of trades, particularly if they are in the same year, the stronger strategy. The most interesting attribute of this strategy is that it has a drawdown of only $4,970 or -2.85%, giving it the highest return on max drawdown at 2025%. So, this strategy made $100K over the last 12 months with a cumulative drawdown of only $5K.
- [Strategy 30](../../strategy-descriptions/2021-08-27-automated-trading-strategy-30-subscribers/index.md) only made 192 trades, which is less than our cutoff of 253. In other words, we like to see at least 253 trades for the year. It has a high drawdown at ~$20K, but made $80K for the year and had a profit factor of 1.62 — the highest profit factor of all unoptimized strategies.
- [Strategies 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md) and [34](../../strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md) are the same strategy with two different data series. 33 is based on a 9 range data series and 34 is based on 250 tick data series. We already know that Strategy 33 and 34 are two of our strongest strategies (both did well with NQ and RTY backtests), but it’s nice to have it confirmed with a GC backtest. That said, the drawdown is large (almost $30K). So, while the profit factor is 1.29 and 1.42, respectively, the return on max drawdown and the amount of capital you need to stay in this strategy makes it prohibitive when backtested with a GC contract.

## Summary & What’s next?

![](images/cdbeb30c-fd3f-4c69-872e-cadee4a7fef3_800x932.png)

**[The Mercator,](https://en.wikipedia.org/wiki/Mercator_1569_world_map) 1569 world map. Contains the text* Formicae hic aurum effodientes homines sunt (Here there are men who unearth the gold of ants). Text *is located between Çardand and Mien.**

We are on the hunt for the holy grail of trade strategy. Every now and then we like to veer off the path. In this hunt, we decided to join the hunt for gold.

What did we find? We found that some of our expectations coming into this backtest were met and others were not. We had some surprises and ran into a few booby traps. Some strategies performed as expected or better (like Strategy 10), but **most performed worse.** It’s hard to say why that is, but it does imply that those strategies that performed worse (Strategies 26, 32 and 36) are heavily driven by the structure of the NQ market.

Next, we’re going to backtest ES and CL. We’ll also be updating our [crypto backtest](../2021-09-01-do-our-automated-trading-strategies/index.md) shortly. From a volatility perspective, index futures are treading water compared to commodities so it will be interesting to see what the results are. If this backtest is any indication, it suggests volatility is not a driver of success for our strategies, but it’s hard to say without more research into other assets. It could be that the inverse relationship that gold has with equities is creating a kind of headwind.

Don’t fret. The hunt for gold is not over yet. We have created hundreds of strategies. Only our best strategies have been published here:

> **[Strategy Links](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)** — Automated Trading Strategies, 2021-08-06
>
> Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures…

We are in the process of backtesting those strategies that didn’t do so well with NQ using other contracts. We’ll let you know if we have any success.
