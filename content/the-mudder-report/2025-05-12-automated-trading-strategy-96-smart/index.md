---
title: 'Automated Trading Strategy #96: Smart Position Sizing With ML'
subtitle: “Edge isn’t just where you trade; it’s when you trade the most.”— Linda Raschke
date: '2025-05-12'
updated: '2025-05-12'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-96-smart
slug: automated-trading-strategy-96-smart
post_id: 160972047
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- futures trading
- ML
- Strategy 96
- Market Regimes
- Automated Trading Strategies
- Forward test
- Persistance
strategies:
- '96'
wordcount: 1259
comments: 0
reactions: 3
description: “Edge isn’t just where you trade; it’s when you trade the most.”— Linda Raschke
cover_image: images/c81e5f3f-99e2-44ed-aef5-8b3a83140d80_3104x2114.png
downloads:
- file: downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/Strategy96.zip
  source: https://drive.google.com/file/d/1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/view?usp=sharing
---

# Automated Trading Strategy #96: Smart Position Sizing With ML

*“Edge isn’t just where you trade; it’s when you trade the most.”— Linda Raschke*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-96-smart) · 2025-05-12 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

We’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

> **“Markets are rarely random, they are just good at hiding their patterns.”**\
> — *Jim Simons* (2024 Bloomberg New Economy Forum)

As we tap into the realm of machine learning to discover hidden market patterns, we are entering a new part of the forest. It may be uncomfortable at times, but the rewards are great.

Let’s go!

### From Finding the Watering Holes to Building an Oasis

Strategy 96 is a continuation from [Strategy 95](../../strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md). It is one of my favorite strategies because we use ML to find non-linear patterns that we always knew were there.

The goal of Strategy 95 was to see if we could improve upon a simple MACD cross strategy using market regimes identified via clustering. We found some really nice watering holes. Now it’s time to see ***how long they persist***.

#### Recap: What Strategy 95 Taught Us

- Clustering is great, but not a crystal-ball, it’s a map showing which local terrains (regimes) have historically been lush.
- We can create clusters based on any metric. Our focus is on high-win-rate clusters (Steady Oasis, Mr Precision, Dynamic Optimist). These clusters repeat across bar sizes and instruments.
- Simply flipping, throttling, or sitting out the MACD in unfavorable clusters already improves the profit factor vs. vanilla MACD.

### We Know *Where*—Now Let’s Ask *How Long:* Why Persistence Matters (and how to measure it)

> **“Edge isn’t just where you trade; it’s** ***when*** **you trade the most.”**\
> — *Linda Raschke* (Traders’ Chat, May 2025)

Strategy 96 is our first well-digging exercise.

1. Identify a lush spot (cluster).
2. Measure how long it persists.
3. Size the trade accordingly.

Clusters say *“this bar is green.”* They don’t say *“green will probably last another seven bars.”* In 96, this is the question we want to answer. We are looking for the probability that green will ‘**persist**’.

It’s important to distinguish between accuracy (win rate) and persistence. Just because a regime is persistent does not mean that it has a high win rate or vice versa. A regime may produce a high win rate for only one bar. Likewise, a regime can be persistent, lasting 7 or 8 bars, but have a low win rate. Best case scenario is a highly profitable regime with a high degree of persistence. That’s what we’re looking for in Strategy 96.

Strategy 96 uses six market regimes. The six regimes come from a **k-means clustering run** (k = 6) on the standardized 30-minute-bar feature matrix. They are as follows:

![](images/837e8ca8-9154-4fc9-840e-4ba85119f8f9_1526x1350.png)

I then measured the performance of each regime by profit factor. An ***extremely*** good argument can be made for using win rate given the nature of the command (MACD cross up) and I plan on adding a version of that strategy to the Incubator. Meanwhile, here’s the impact of toggling each regime by profit-factor.

![](images/4e74964f-923b-474d-91a5-ea6be95f7bf9_1314x601.png)

Regimes 3 and 4 are the heavy lifters—turning them **on** boosts profit factor an order of magnitude compared with runs where they’re off. Regimes 0-2 act like noise filters—keeping them **off** correlates with much higher PF.

So we’re going to **enable Regimes 3 and 4** because they have the highest profit factor.

Now let’s measure the persistence of Regimes 3 and 4.

To measure persistence, I quantified how long Regimes 3 & 4 normally last (e.g., R3 holds 2 bars ≈ 100 %, 3 bars ≈ 78 %), and then converted those odds into rules. Here’s a transition matrix for Regimes 3 and 4:

![](images/b57091ca-85e1-4dd6-aa1e-ef3617149b70_1618x322.png)

R3 is sticky (85% hold rate); when it flips, most often to R2 (8%). R4 is less stable—60% chance to stay, 25% chance it degrades into choppy R2.

How can we use this information to size?

![](images/75421ce6-1874-4954-a29f-6bcbac9833fa_1518x742.png)

So the dynamic sizing is as follows:

- BaseQty input sets your normal size.
- Regime 3 ups size by +1 after two bars and +2 after three.
- Regime 4 ups size by +1 after two bars.
- All other regimes revert to BaseQty.

#### How does Strategy 96 use this data?

<!-- paywall-break: everything below was behind the subscriber paywall -->

1. MACD Cross up — the classic long trigger fires when the MACD line pops above its signal line.
2. Check the Regime — every new 30-min bar the strategy records five numbers: ATR-14, EMA (3-7) gap, 1.5 h VWAP slope, 5-bar range-compression, and relative volume. Each feature is z-scored, then the code measures the squared distance to six fixed k-means centroids stored in the script. The nearest centroid’s index (0-5) is the regime used to gate trades and drive position sizing.
3. Size the entry — First bar in a hot regime is the BaseQty. If the same regime survives:

   - Regime 3:

     - after 2 bars ⇒ +1 contract
     - after 3 bars ⇒ +2 contracts.
   - Regime 4:

     - after 2 bars ⇒ +1 contract.
     - Flip to a new regime → size snaps back to BaseQty.
4. Risk Management — ATR stop

   - Immediately attaches a stop at 2.5 × ATR(14) ticks, capping loss if the regime call is wrong or the market jolts.
5. MACD cross-down — Position is closed when MACD crosses back below its signal—or earlier if the ATR stop is hit.

### *Next steps*

This strategy’s primary weakness is in drawdown and trade count. Future installments will seek to remedy these issues. For example, we can add a short leg or see how it works in other instruments. We can connect more wells (ES ↔ NQ ↔ GC) into a cash-flow map. For example, when ES drops into its high-momentum state, NQ answers in kind 60% of the time. We can take advantage of this pattern. I’d also like to use a Gaussian Mixture or HMM to create a live transition-matrix model that updates position size or enables/disables trading based on the live probability that R3 or R4 will persist the next bar.

Because this strategy only uses the long version of an MACD cross it provides a good example of what can be done with any strategy. It may be that the entire portfolio runs better in Regime 3 and 4.

I’d also like to apply the concept of persistence to candlesticks in general.

As always, if you have any questions, please send an email or leave a comment below.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Download Strategy 96 for NinjaTrader 8 (C#):

**Download & compile**

**Run on SIM.**

### Click [here](../../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/Strategy96.zip "source: https://drive.google.com/file/d/1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/view?usp=sharing") to download Strategy 96 for NT8

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
