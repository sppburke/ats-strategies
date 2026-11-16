---
title: Damn It Feels Good To Be A Trader! The Q1 2026 Forward Test Is Up $220K In 5 Weeks
subtitle: It's all about the logic
date: '2026-02-08'
updated: '2026-02-24'
url: https://automatedtradingstrategies.substack.com/p/q1-2026-forward-test-edge-vs-diversification
slug: q1-2026-forward-test-edge-vs-diversification
post_id: 187278227
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Forward test
- ninjatrader
- automated trading
wordcount: 1628
comments: 0
reactions: 3
description: It's all about the logic
cover_image: images/g2iErckaIl8.jpg
---

# Damn It Feels Good To Be A Trader! The Q1 2026 Forward Test Is Up $220K In 5 Weeks

*It's all about the logic*

> [Original post](https://automatedtradingstrategies.substack.com/p/q1-2026-forward-test-edge-vs-diversification) · 2026-02-08 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategies**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

### Damn It Feels Good To Be A Trader

Here’s some comic relief from one of my favorite movies…

[▶ YouTube video (g2iErckaIl8)](https://www.youtube.com/watch?v=g2iErckaIl8)

The Q1 Forward Test is in full stride, and what a quarter it’s turning out to be. If you’re a trader, you’re probably having one of the best stretches in recent memory.

Why? I could speculate and waste our time, but the underlying effect is undeniable: greater volatility and higher intraday swings, especially on the NQ.

We’ve got two portfolios this quarter, both relatively small compared to previous quarters. I’ll show you the exact strategies in each test in a moment.

Here’s a look at the equity curve for both:

![](images/6e19cfe4-af3b-4046-b523-e9eb2bc518f4_1781x758.png)

In total, FT1 is up $138K on 3,654 trades. FT2 is up $220K on 1,721 trades.

Both forward test portfolios operate side by side on the same data, same time period — January 4 through February 7, 2026. FT1 is the original: 10 strategies across NQ, GC, HG, and ZB, generating 3,654 trades. It’s well-diversified, near-zero correlated, and textbook in its construction. FT2 is the challenger: 9 strategies, more concentrated, fewer trades, built around higher-conviction setups.

The early numbers favor FT2:

![](images/f157013d-e5f8-4ca0-9a2d-0535aa49c606_977x672.png)

FT2 trades 53% less and makes 60% more. Average trade jumped from $38 to $128. Max drawdown got shallower. Sharpe went from 4.15 to 6.33.

But look at the last two rows. FT1 wins on correlation, and that’s not a small thing. The question I’m trying to answer over the rest of Q1 is whether that diversification advantage shows up when it matters most: during sustained drawdowns and regime changes.

Here’s where it gets interesting.

FT1 is a beautifully diversified portfolio. Average pairwise correlation of 0.05 — basically zero. 42% of all strategy pairs are negatively correlated. Even as instrument relationships in the broader market break down, ZB (bonds) hedged against GC (gold) at -0.41. MNQ offset NQ at -0.28. Textbook portfolio construction.

FT2 runs hotter. Average correlation is 0.12 with 38% negative pairs. The reason is NQ concentration — some pairs correlate as high as 0.73. Metal strategies provide balance, but it’s a fundamentally more concentrated bet.

So the real question becomes: is that extra diversification worth the drag?

Right now, FT2’s higher edge per trade appears to compensate for its concentration risk. Max drawdown actually decreased 22% despite the higher correlation. You’d expect a more correlated portfolio to draw down harder. When one strategy bleeds, correlated strategies should bleed together.

So why didn’t it?

Because drawdown isn’t just about how many strategies lose at the same time. It’s about how much each strategy loses relative to how much it earns. FT1’s mediocre strategies were contributing to drawdown without contributing proportionally to recovery.

And here’s the real discovery: FT2’s strategies recover faster because they earn more per trade. A strategy making $1,028/trade claws back a $5,000 loss in 5 trades. A strategy making $13/trade needs 385. When your winners are 3.5x larger on a per-trade basis, time spent in drawdown shrinks, even if the drawdowns are correlated. Higher expectancy = faster recovery = shallower peak-to-trough.

So what makes FT2 produce fewer trades and higher profit? What in the logic is driving this?

We’ll get into that in a moment because it’s a very interesting story, and it clearly points to a certain *type* of strategy logic that thrives in this environment.

Before I get into the logic, let me show you the actual strategies in both portfolios.

### Forward Test 1 and Forward Test 2 Portfolio Composition

The chart below shows strategy, trade count, net profit, and profit factor for each strategy in both portfolios. Forward Test 1 is on the left, Forward Test 2 on the right, and the core (shared) strategies are in the middle. *Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all ATS strategies.*

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/2412c58e-fe5f-4edb-9da9-4d5c9f3eded5_1781x1137.png)

## FT2’s Edge: What the Code Reveals

Now let’s get into the logic behind the trades.

The portfolios share three strategies. FT1 has seven that FT2 doesn’t. FT2 has six that FT1 doesn’t.

**Shared (in both FT1 and FT2):** These are the workhorses —the strategies that earned their spot in both portfolios. S3 NQ ($51K, $375/trade), S89 GC ($45K, $46/trade), and S89 HG ($10K, $25/trade). Combined, they produced $106K of FT1’s $138K total. The other seven strategies in FT1 collectively contributed $32K on 2,121 trades—$15/trade average. They were along for the ride.

**FT1 Only (not in FT2):** Collectively, they average $15/trade across 2,121 trades. That’s a lot of activity for very little edge, and the question is whether the diversification they provide is worth the dilution.

**FT2 Only (not in FT1):** FT2’s exclusive strategies are almost embarrassingly simple by comparison. The pattern emerging so far: FT2’s strategies use clean, single-indicator signals with market-adaptive exits. FT1’s strategies tend toward complex, multi-gate entries with fixed stops. Whether that simplicity advantage holds through a real drawdown cycle is exactly what the rest of Q1 will tell us.

Let’s probe deeper. It’s worth understanding *why* the logic in each portfolio produces the results it does —not just that one is simpler than the other, but how the actual code architecture drives performance.

FT1’s logic creates high activity with low capture. Exits compound the problem. But FT1’s logic also has structural advantages that don’t show up in per-trade expectancy.

FT2’s logic does the opposite— it lets the market define the trade. S6’s Range crossover is an always-in reversal system: when Range crosses above 148, it flips direction. The parabolic stop accelerates as the trade moves in your favor, meaning winning trades get progressively tighter protection while the entry signal stays wide. That’s why it captures $1,028/trade— it’s not cutting winners short. SR NQ enters on bounces off swing-derived support/resistance levels and exits when the level breaks. The market structure itself defines both entry and exit, so there’s no fixed target limiting upside and no arbitrary stop ignoring what price is actually doing. S12’s FisherTransform normalizes momentum into a bounded oscillator, so signal quality stays consistent regardless of volatility regime —it doesn’t get louder in high-vol and quieter in low-vol the way raw MACD does.

The exit philosophy is where the performance gap lives. FT1’s fixed tick-based exits create a ceiling on winners and a floor on losers that’s disconnected from current market conditions. In a trending week, S0’s 20-tick target leaves hundreds of ticks on the table. In a choppy week, S65’s 500-tick stop lets losers run far past the point of return. FT2’s adaptive exits —parabolic stops, trailing stops, percent-based targets, structural breaks— scale with the market. They capture more of a trend when one exists and cut losses faster when price structure breaks down. That asymmetry is the main driver of the performance gap.

### So What

I’ve been building trading systems for over ten years. For most of that time, I operated under a belief that edge beats diversification. I decided to try something different for Q1 2026. I wanted to focus on capital efficiency. Diversification first, performance second. Spread across instruments. Mix logic types. Keep correlations low.

FT1 is that philosophy in action. And it works — $138K in five weeks is nothing to complain about — but not as well as FT2, which is a portfolio of strong strategies that happen to be slightly correlated with each other.

The takeaway: a portfolio of high-performing strategies **might** beat a portfolio of weaker strategies perfectly hedged against each other. The early data supports it — 3.5x improvement in expectancy per trade and a shallower drawdown despite higher correlation.

Here’s what I’m watching for the rest of Q1:

First, how does FT2 handle a sustained losing streak? Its higher correlation means strategies are more likely to lose together. The per-trade recovery advantage might not matter if six of nine strategies are underwater simultaneously.

Second, does FT1’s bond and multi-instrument exposure cushion a regime change? If we get a risk-off move where NQ sells off while gold and bonds rally, FT1’s S49 ZB and S89 GC could earn their keep in a single week.

Third, does the expectancy gap close over time? FT2’s $128/trade average is being driven partly by a few low-frequency, high-conviction strategies — S6, SR, S77 — that could be in a favorable stretch. More trades will tell us if the edge is real or lucky.

The honest answer right now: I don’t know which portfolio is better. I know which one has been better *so far*. Time ***will*** tell.

---

If you have any questions feel free to reach out directly: \
Contact [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
