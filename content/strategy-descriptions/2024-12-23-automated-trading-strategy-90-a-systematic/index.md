---
title: 'Automated Trading Strategy #90: A Systematic Approach To Solving The Market''s Daily Riddles'
subtitle: 'It''s a Wonderful Trade: The Adaptive Life'
date: '2024-12-23'
updated: '2024-12-25'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-90-a-systematic
slug: automated-trading-strategy-90-a-systematic
post_id: 153161660
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- LLMs
- automated trading
strategies:
- '90'
wordcount: 2453
comments: 0
reactions: 4
description: 'It''s a Wonderful Trade: The Adaptive Life'
cover_image: images/57561348-e348-4f2c-8b2b-6851be4e8a03_320x180.gif
downloads:
- file: downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/Strategy90.zip
  source: https://drive.google.com/file/d/13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/view?usp=sharing
- file: downloads/gdrive/strategy90__16XiqYzp7Z1ioeXqj5JvGNHgC-rdsLHsd/Strategy90.txt
  source: https://drive.google.com/file/d/16XiqYzp7Z1ioeXqj5JvGNHgC-rdsLHsd/view?usp=sharing
---

# Automated Trading Strategy #90: A Systematic Approach To Solving The Market's Daily Riddles

*It's a Wonderful Trade: The Adaptive Life*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-90-a-systematic) · 2024-12-23 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use [backtests](https://www.investopedia.com/terms/b/backtesting.asp) and forward tests to compare historical strategy performance. Backtests are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. **The best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

***A***s a quick reminder, we’re on **the hunt for the holy grail of automated trading strategies**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me directly (AutomatedTradingStrategies@protonmail.com).

All published strategies are linked [here](../2021-08-06-strategy-descriptions/index.md).

Let’s get into it…

> "The real voyage of discovery consists not in seeking new landscapes, but in having new eyes."
>
> Marcel Proust

In [Part 1](../../ats-research/2024-11-02-beyond-binary-rethinking-trading/index.md) of this series, we explored a parallel between machine learning research and trading strategies. We examined how binary trading signals—like crossing above or below a threshold—can create deceptive "sudden" signals. These signals often mask the true *gradual* nature of market movements, leading to false signals and missed opportunities. Through extensive research into automated trading indicators, I developed a framework to address these issues. This framework led to [Strategy 88](../2024-11-24-automated-trading-strategy-88-a-new/index.md)—elegant in theory, but not the best in practice.

[Strategy 89](../2024-12-07-scalping-strategies-501-strategy/index.md) was an attempt to fix Strategy 88. In particular, the challenges created when developing high frequency trading strategies—namely poor backtest results. So today, in Part 3, I want to pivot back to using this framework to develop strategies that produce **the most reliable backtests**.

Which strategies tend to have the most reliable backtests?

After four years of documented backtests, two years of forward tests, and live trading across personal and funded accounts, ***here's the golden rule for getting a more reliable backtest***: focus on low frequency (15 or higher), minute based charts that calculate on bar close.

It’s no surprise that 95% of all strategies in the ATS 2024 Q4 Forward Test (for the latest Mudder Report click [here](../../ats-research/2024-12-09-mudder-report-update-2024-q4-forward-5c4/index.md)) operate on extended minute bars. Put simply: low-frequency, single time series analysis is our target zone because it produces more reliable backtest results.

Enter Strategy 90—the culmination of this work.

### Strategy 90: Same Players, New Angles

Our framework has evolved like a chess game, with each move building on the last:

- Part 1: Continuous vs. discrete indicators (the opening moves)
- Part 2: Trending vs. range-bound indicators (the middle game)
- Part 3: Reactionary vs. predictive signals (the endgame)

Strategy 90 recently completed its initial backtesting phase. I like to backtest strategies on NT8 using the most recent contract when using NT’s historical data. The end of a contract expiration is the best time to run a backtest as I’ve found many data issues tend to occur just before, during and just after contract roll. Using a 53-minute NQ chart with 3 contracts per trade, Strategy 90 generated $111K in profits during the September contract (9/22/2024 to 12/19/2024). From a net profit perspective, the 30 minute chart shows the best results.

With 30 parameters, the optimization of this strategy is on only two variables: the *data series* and *position sizing*. All other parameters are default. Here’s a look at the top ten optimizations by profit factor.

![](images/d80a9964-175e-4063-a121-58879d83db2e_3116x502.png)

*NT8 Strategy Analyzer Results*

The profitability metrics look great, but like any trading system, there's room for growth and refinement—specifically in trade frequency and drawdown management. But, this is a solid foundation to build on and I’ll definitely be adding it the Q1 2025 Forward Test.

Quick side-note: I didn’t come up with this strategy by myself. I had some help from the LLM ChatGPT using the new Open o1 Pro mode model. I’m looking forward to seeing what the o3 model can do with Strategy 90 in January because, as I think you’ll agree, some of the structures used in this version are *truly out of the box.* Working with LLMs is expanding my awareness with a completely different possibility set.

#### Using Conventional Indicators In Unconventional Ways

Strategy 90 is unconventional, at least from anything I’ve seen. It **steps outside** the Cartesian cage of NT8s trading environment. It’s still a code-bound logic system, which can be easily backtested, but it is configured to observe, detect, and limit exposure when conditions become chaotic. It does so using conventional indicators in unconventional ways. That self-awareness mirrors the idea of momentarily escaping the cage of limitations. For example, Strategy 90 uses:

- Hysteresis/Confirmation Logic to avoid reacting to every data point, acknowledging the system’s potential *illusions*.
- Adaptive Sizing in the form of a feedback loop (mini–machine-learning concept) to allocate resources.

This framework didn't emerge fully formed. It evolved through many iterations and three distinct research phases, each revealing something crucial about market behavior.

<!-- paywall-break: everything below was behind the subscriber paywall -->

First, we explored how continuous and discrete indicators behave in automated trading. This showed us something fascinating: markets don't switch states like flipping a light switch—they flow between states like water finding its path. Our second phase investigated how trending and range-bound indicators interact, leading to perhaps our most important (and somewhat unexpected) insight: reactionary signals, though less frequent, often deliver superior profitability compared to predictive signals. The **challenge** is creating a strategy that can adapt to **any scenario**.

At its core, Strategy 90 excels at regime detection using conventional indicators in unconventional ways. The framework adapts through three key components:

1. **Trend Metrics** - If you've been trading long enough, you know moving averages are about as basic as it gets. But, we're not using them the way most traders do. This system employs three EMAs (9, 20, and 50) not as simple crossover indicators, but as market structure readers. When they align hierarchically, we've got a trend. When they start weaving together like a basket, we're in a range. It's simple, but effective.
2. **Directional Filters** - The 20 EMA slope is our market compass. While everyone else is looking for crossovers, we're studying the angle of attack. Positive slopes signal bullish conditions, negative slopes bearish, and flat slopes tell us the market needs time to digest. It's like reading the market's body language.
3. **Volatility Measures** - ATR analysis completes our market view, but again, we're using it differently than most. High ATR with direction shows us trending volatility—that's when the big moves happen. High ATR without direction is choppy waters. Low ATR with flat MAs suggests a stable range—perfect for mean reversion plays.

The magic happens in how these components work together. For example, in the early session (when volatility typically spikes), the strategy leans heavily on responsive signals. We're not trying to predict anything—we're ***reacting*** to what the market is actually doing. As the session matures and regimes become clearer, we can start to incorporate predictive elements.

Think of it like driving a car. In heavy traffic (high volatility), you're reactive—responding to the vehicle right in front of you. On an open highway (established trend), you can look further ahead and plan your moves.

### What Makes Strategy 90 Different?

What makes Strategy 90 different from its predecessors is its ability to weight these signals dynamically. It's not just about identifying market regimes, it's about adjusting the entire trading approach based on what the market is telling us.

Here's where most traders (including myself) miss the plot: we use standard indicators like binary signals, when we should be using them as market structure readers. It's akin to having a high-powered microscope, but only using it as a paperweight.

Take the use of RSI, for instance. While everyone else is buying at 30 and selling at 70, we're studying how RSI behaves in different regimes. In trending markets, RSI can stay overbought or oversold for extended periods—that's not a reversal signal, that's the market telling you about its internal strength. In ranging markets, ***those same readings take on a completely different meaning.***

When the regime detection shows high-confidence conditions—all three components are aligned, like planets in conjunction—we can scale up positions. But, when we're in transition periods, like those tricky mid-morning reversals around 9:28 am and 10:28 am EST, we scale back and wait for clarity.

The real edge isn't in having different indicators—it's in having a different perspective on the indicators everyone already uses.

As you can imagine, Strategy 90 has the largest parameter set we’ve seen since this project started. The goal is to understand each of these parameters intimately. These are more than parameters, they are transducers of market energy; they are a control panel.

### Control Panel Parameters: Transducers of Market Energy

This table summarizes how each parameter influences Strategy 90’s behavior. From left to right, there’s the parameter, the default setting, the impact on performance and some notes to help with context.

![](images/010edc66-90bd-47cd-974d-0d27d5a28ca2_2273x1662.png)

*Note: Only the parameters in italics are variable in the Strategy Analyzer’s UI. They can still be changed inside the code itself, but you won’t be able to vary or optimize them directly in the Analyzer’s parameter grid.*

These parameters are like our own transducers: eyes, skin, hair, the brain, all transducers to the world around us. Each one affects and assists the other to form a complete picture, which is our unique perception of the world. Every data point adds to our awareness. The more we use our senses, the more aware we become. In similar fashion, the defaults are just a starting point—the edge comes from understanding how to fuse them together in such a way that allows for the kind of flexible adaptation found in nature.

### Next Steps: Parameter Audit & Scenario Analysis

I’d like to take the experiment one step further by incorporating an additional level of awareness using alignment scenarios. For example, if you’re looking for short-term or intraday trades, you’ll want to adjust for tighter periods and thresholds (e.g. FastEMAPeriod = 10, BreakoutLookbackBars = 5). This will lead to more trades, and more whipsaws. Likewise, if you’re looking for long-term swing or position trades, you’ll want to adjust for larger periods (SlowEMAPeriod = 100), bigger thresholds (RegimeSlopeThreshold = 0.3), and wider stops (ATRStopMultiplierTrend = 6) to help filter noise and reduce over‐trading.

Each parameter can help to define the scenario rather than the perfect iteration. In this way, there is no ideal optimization for the strategy as a whole, but there may be for each scenario. For example:

- Regime Detection Parameters: Tweak these first when adjusting how quickly the strategy detects new trends or reverts to a range regime.
- Strategy Weighting Parameters: If you’re seeing too many or too few trades in trending versus ranging conditions, adjust these dynamic weights or thresholds.
- Position Sizing Parameters: Critical for controlling risk. You can use PositionSizingAdjustmentFactor and the dynamic VolatilityAdaptiveFactor to throttle position sizes when the market gets volatile or RSI is extreme.

I also want to make sure some of the more complex parameters are integrated and working properly. In particular, the TrendWeight/RangeWeight parameter that adjusts dynamically based on recent performance (highlighted in yellow in the chart above). It is essentially a resource allocation mechanism that is unlike anything I’ve seen before.

In general, the strategy categorizes trades by regime and signal type. Every time a trade closes, the system notes:

1. if the trade was triggered during a trending regime or a range regime; and,
2. if it used a trend signal or a range (mean-reversion) signal.

The system keeps a list of recent trade outcomes for each regime/signal combination and uses this information to calculate TrendWeight and RangeWeight. If recent trend trades have been more profitable, TrendWeight will be higher, so the system allocates more position size to trend signals. If range trades have dominated returns, it shifts that weight to *mean-reversion* signals instead. If TrendWeight is 0.75, for instance, it allocates 75% of the position size to a trend-based entry and 25% to a range-based entry. This ensures the system invests more in the signals that have been performing better (measured by higher recent profit factor).

This is effectively a mini–machine-learning concept: it’s not complicated analysis, but it is a feedback loop that allocates resources to the best signals on average, measured over the last X trades (the “LookbackPeriodForPerformance”).

I’d also like to integrate Fibonacci or golden ratio concepts into the framework. For example:

- **Golden Ratio Multipliers**: Instead of a flat 5.0 for an ATR multiplier, we could try 1.618 or 2.618.
- **Fibonacci Periods**: Use 8, 13, 21, 34, 55 in place of standard periods.
- **Fibonacci Retracement/Projection Levels**: Add logic referencing typical fib levels (e.g., 23.6%, 38.2%, 61.8%, 161.8%) to shape entries and exits.

By experimenting with these parameters, we can develop alignment scenarios. I envision multiple versions of this strategy running at the same time. It may even become necessary to rename each version by a particular scenario. Then we can optimize each scenario. Whatever the case, the goal is to achieve alignment for each scenario, not alignment for *any or all* scenarios. We want to learn the book, not the answers to the test. The former results in high quality trade opportunities, the latter in over-fitted unicorns waiting to impale us.

#### The Final Piece of the Puzzle

This framework isn't just a trading strategy—it's a systematic approach to solving the market's daily riddles. By weaving together regime detection, appropriate indicators, and probabilistic weighting, we've built something more than a simple strategy—we've created an adaptive market navigator.

The Last Mudder Report of 2024 is coming out soon. Until then, keep solving those market puzzles, and remember what Jesse Livermore said: "The market is like a giant jigsaw puzzle...except the pieces keep changing shape while you're trying to solve it!"

Stay tuned, stay sharp! May your drawdowns be shallow and your profit factors be high. *Cheers!*

Please let me know if you have any questions/comments/suggestions.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Download Strategy 90 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the end user agreement.

### Click [here](../../../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/Strategy90.zip "source: https://drive.google.com/file/d/13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/view?usp=sharing") to download Strategy 90 for NT8

### or

### [here](../../../downloads/gdrive/strategy90__16XiqYzp7Z1ioeXqj5JvGNHgC-rdsLHsd/Strategy90.txt "source: https://drive.google.com/file/d/16XiqYzp7Z1ioeXqj5JvGNHgC-rdsLHsd/view?usp=sharing") for a txt file.

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
