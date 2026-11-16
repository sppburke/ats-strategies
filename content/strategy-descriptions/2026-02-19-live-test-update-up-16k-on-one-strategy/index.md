---
title: 'Live Test Update: Up $16K On One Strategy'
subtitle: 'Five weeks in. Three micro instruments. 2,634 trades. One strategy. '
date: '2026-02-19'
updated: '2026-02-19'
url: https://automatedtradingstrategies.substack.com/p/live-test-update-up-16k-on-one-strategy
slug: live-test-update-up-16k-on-one-strategy
post_id: 188285787
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Automated Trading Strategies
- Live Test
wordcount: 978
comments: 0
reactions: 3
description: Five weeks in. Three micro instruments. 2,634 trades. One strategy.
cover_image: images/482f36b5-857f-4875-b074-bbb8bacc2c12_540x304.gif
---

# Live Test Update: Up $16K On One Strategy

*Five weeks in. Three micro instruments. 2,634 trades. One strategy.*

> [Original post](https://automatedtradingstrategies.substack.com/p/live-test-update-up-16k-on-one-strategy) · 2026-02-19 · Strategy Descriptions · paid subscribers

*This is not financial advice. I’m sharing the results of a live forward test experiment — not a recommendation to trade, invest, or replicate any of this. Past performance doesn’t predict future results. There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

---

Two years ago, I started the first ATS Live Test with $10K and a prayer. I remember that first week; no trades, just silence and self-doubt. By week three I was on the phone with my mentor, “have I lost my mind?” By the time we hit $30K, I had cycled through every emotion a trader can feel, most of them on the floor of my home office doing my best James Brown impression: “Please, please, please, please…”

That test taught me something I couldn’t learn from any backtest or forward test: automation doesn’t remove the emotion; it removes your ability to act on it.

Well, it took two years, but I’m back in the arena. Welcome to ATS Live Test 2.0 baby!

![](images/482f36b5-857f-4875-b074-bbb8bacc2c12_540x304.gif)

If you’re new here, ATS runs a three-tier testing methodology. The **Incubator** is where 200+ strategies compete for survival using micro-sizing on live market data in simulated accounts. The **Forward Test** takes the elite survivors and runs them on simulation accounts with real-time data. Both of those are playing with house money. The **Live Test** is different. The Live Test is real capital, real risk, real emotion. It’s the difference between sparring and stepping into the ring.

This time around, because I learned my lesson last time, I’m starting out with micros. What’s really different is that **I’m running them across a single strategy.**

**Why one strategy?**

The first live test taught me that running a portfolio of strategies on a single instrument creates problems that no backtest can prepare you for. Conflicting signals, overlapping entries, exit logic from one strategy interfering with another. It’s a mess that compounds under live conditions. I spent more time managing the interactions *between* strategies than I did managing risk.

So this time I flipped the equation: one strategy, multiple instruments. Instead of asking “which strategies work on NQ?”, I’m asking “where does *this* strategy work?”

The advantages are significant. No signal conflicts. No overlapping positions fighting each other. Clean attribution. And, scaling is straightforward. Not only does the strategy have its own scaling mechanism, but if an instrument proves itself, I can move from micros to minis. If it doesn’t, I cut it.

I started all three instruments during the second week of January. Every instrument has been running continuously since then, same parameters, same timeframe. The only variable is the instrument itself.

Five weeks and 2,634 trades later, these are the numbers you’ve been waiting for…

<!-- paywall-break: everything below was behind the subscriber paywall -->

## The Numbers

![](images/ff9cac4e-c0ff-4a41-9cb6-f316462a6d47_948x344.png)

MNQ is carrying the portfolio. MES is pulling its weight. M2K is underwater.

The core edge on MNQ and MES comes down to a favorable average win-to-average loss ratio. On MNQ, the average winner is $151.64 versus an average loser of $132.26. The win rate is barely above a coin flip at 50.9%, but when your wins are 15% larger than your losses, you don’t need to win often, you need to win *enough*.

MES shows a similar profile: $124.73 average win against $101.10 average loss. The win rate actually dips below 50% at 48.2%, but the payoff ratio more than compensates.

Both instruments show a long-side bias. On MNQ, longs produced $7,773 versus $6,139 from shorts. On MES, the skew is more pronounced: $4,483 from longs, just $620 from shorts. Something to watch as the market *character* evolves.

M2K is the problem child. The win rate (49.3%) isn’t far off the other two, but the payoff ratio inverts: average win of $36.53, average loss of $41.76. When your losses are bigger than your wins *and* you’re losing more than half the time, the math doesn’t work.

This is why I like to test across instruments. Same strategy, same timeframe, different results. The Russell trades differently than the Nasdaq and S&P. Lower liquidity, different participant mix, wider relative spreads on the micro contract. The edge does not translate.

M2K is getting cut. Five weeks, 985 trades, negative expectancy, and no month in the green. There is no reason to keep bleeding on a contract where the edge clearly does not exist. The strategy will continue running on MNQ and MES, where the first 1,649 combined trades suggest a real, *if modest*, edge. I will start forward testing with YM and Copper micros in Week 7.

If you’ve been following this series, you know I’m not going to disclose the strategy until the Live Test is over in June, but I ***can*** tell you that it’s already been published.

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

### Final Thoughts…

What I love about this strategy: it allows us to size into what works. Right now I’m at $16K. I’ll convert to mini contracts, ie NQ and ES, at $30K.

If you have any questions feel free to reach out directly: \
Contact [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---
