---
title: 'Beyond Binary: Rethinking Trading Indicators Through The Lens Of AI Research'
subtitle: When Binary Thinking Meets Fluid Markets
date: '2024-11-02'
updated: '2024-11-03'
url: https://automatedtradingstrategies.substack.com/p/beyond-binary-rethinking-trading
slug: beyond-binary-rethinking-trading
post_id: 151045480
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- LLMs
- automated trading
wordcount: 3220
comments: 1
reactions: 4
description: When Binary Thinking Meets Fluid Markets
cover_image: images/photo-1509541206217-cde45c41aa6d-7fe2bffd55.jpg
---

# Beyond Binary: Rethinking Trading Indicators Through The Lens Of AI Research

*When Binary Thinking Meets Fluid Markets*

> [Original post](https://automatedtradingstrategies.substack.com/p/beyond-binary-rethinking-trading) · 2024-11-02 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use [backtests](https://www.investopedia.com/terms/b/backtesting.asp) and forward tests to compare historical strategy performance. Backtests are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

Let’s get into it…

As you all know, I’ve been obsessed with Large Language Models (LLMs) lately. Recent advancements have demonstrated **remarkable** capabilities in contextual analysis, suggesting potential applications in market behavior interpretation. This is why I’ve been spending a lot of time trying to understand how LLMs “think”. Understanding these models serves two critical purposes: 1) to optimize prompt engineering for maximum effectiveness, and 2) to enhance the contextual awareness of ATS systems.

In my research, I came across the paper: *"[Are Emergent Abilities of Large Language Models a Mirage?"](https://arxiv.org/pdf/2304.15004)* Also given the "Best Paper Award" at the 2023 NeurIPS (Neural Information Processing Systems) Conference, the paper argues that "emergent abilities" in large language models (LLMs) might be an illusion caused by the way researchers...(wait for it)...measure performance.

I wasn't expecting that.

It finds that what appears to be sudden "emergent" behavior may actually be smooth, continuous improvements. It goes on to say that using different metrics on the same model outputs can make emergent abilities either appear or disappear. In other words, emergent abilities might be a mirage caused by using the wrong benchmark metrics rather than fundamental changes in the model.

![](images/887df690-c351-486f-a5d6-60be0a85742d_810x1024.jpg)

*The Scream, 1893 by Edvard Munch*

It’s that last part that caught my attention because it has huge implications for our hunt. Just as traders watch for false breakouts in price action, these researchers spotted something similar in how we evaluate LLMs — they found that what looked like breakout performances might actually be false signals created by our measurement tools. By extension, the indicators we use might be masking smooth market movements by using threshold-based or discontinuous measurements.

The paper demonstrates how switching from discontinuous metrics (like pass/fail tests) to continuous ones reveals smooth performance improvements. This suggests that those strategies that use binary trading signals (like crossing above/below a threshold) might be artificially creating "sudden" signals when the underlying market movement is actually gradual, which could be leading to two types of errors:

1. False Signals: These are the head-fakes of the trading world—when indicators trigger an entry or exit, but the expected move never materializes. Think of those times when RSI shows oversold, but the up/downtrend continues r-e-l-e-n-t-l-e-s-s-l-y.
2. Missed Moves: These are the trades that got away when indicators fail to trigger on legitimate opportunities. Like waiting for that "perfect" moving average crossover.

Both scenarios hit our trading accounts in different ways: one through direct losses, the other through opportunity cost. This insight from LLM research has huge implications for our hunt. While we've been focusing on finding the perfect combination of indicators, perhaps we should instead be questioning how we're measuring market movements in the first place.

### What Are The Best Indicators To Use

This isn’t the first time this has been studied. Anyone in data science is most likely aware of more seminal studies like Neftci's [work](http://reversal-patterns.technicalanalysis.org.uk/Neft91.pdf) on continuous indicators (1991). It revealed something every trader needs to understand: binary trading rules (think simple crossovers) often miss the market's underlying structure— like trying to track a complex trend with just support and resistance lines. His research showed that ***probabilistic indicators, which read the market more like a moving average than a simple price cross, delivered more reliable signals***.

Fast forward to 2000, and we see Lo, Mamaysky, and Wang's [landmark study](https://www.cis.upenn.edu/~mkearns/teaching/cis700/lo.pdf), "Foundations of Technical Analysis," confirming this thesis. They discovered that many of our favorite chart patterns might be more like mirages in the desert—artifacts of how we're measuring rather than true market signals. Their work demonstrated that ***continuous pattern recognition produces more actionable trading insights.***

Through this research, two major types of problematic indicators emerged:

- Nonlinear metrics: These are like using multiple time frame analysis where the relationships between signals aren't proportional
- Discontinuous metrics: These create binary yes/no signals, similar to how a simple price cross of a moving average either triggers or doesn't, with no middle ground

Just as a choppy market can create false breakouts, these indicators can create an illusion of sudden pattern changes when the underlying market movement is actually smooth and continuous.

So what? The next section examines how these insights apply to ATS strategies.

### What Does This Mean for Your Strategy

Let's chart out the practical implications for automated trading systems. Just as experienced traders know that noise in the market can create false signals, what these papers are telling us is that certain types of indicators might be adding unnecessary noise to our analysis. When your RSI and Double Stochastic are showing overbought, but your ADX is still trending strong — which signal do you trust?

This dilemma explains why smoothing indicators like moving averages are so popular in trading systems. However, every trader faces the classic smoothing trade-off: less noise means more lag, and more lag means missed entries and exits. It's like trying to catch a breakout—wait too long for confirmation, and you've missed the damn thing.

Here's where the research gets interesting. By carefully selecting and combining specific indicators in a particular way, we might be able to achieve what every trader dreams of: ***the noise reduction of smoothing without the delayed signal***.

![](images/7c05f458-2764-4b68-a8f7-8b823cecf550_220x220.gif)

Imagine catching trends early while still avoiding false breakouts. This could be a game-changer for how we:

- Identify valid trade setups earlier
- Filter out false signals more effectively
- Optimize entry and exit timing

Now I want to take this a step further by discussing the practical implications of this research and the specific indicator combinations you can use to improve your trading. I think you’ll be surprised at how simple some of these changes are, but they are nuanced. We are about to get very detailed because in a non-binary world, the ***sequence*** that you do something and the ***degree*** with which you do it ***matter***.

Before we dive into specific examples of problematic indicators and their alternatives, I want to share something that helped crystallize these concepts for me. I've curated a podcast reviewing the "[Are Emergent Abilities of Large Language Models a Mirage](https://arxiv.org/pdf/2304.15004)" paper, specifically tailored for traders. The insights from Gemini about pattern recognition are particularly insightful.

<!-- paywall-break: everything below was behind the subscriber paywall -->

**🎧 Audio:** [ATS_ Emergence.wav (12:54)](media/ats-emergence.mp3)

### Reading Between the Lines: Understanding Indicator Traps

Let's examine two common indicator patterns that might be costing you trades. As a trader, you're probably familiar with both, but understanding why they can mislead is crucial for improving your strategy.

- **Nonlinear Indicators**: Think of these as your "everything must line up perfectly" indicators. While this approach might sound conservative and safe, it can actually work against you. Let's analyze a classic example that many traders use: the "Golden Cross" with confirmation, which requires:

  - 50 SMA crossing above the 200 SMA (the traditional Golden Cross)
  - Price must remain above both MAs for five consecutive bars
  - No dips below either MA during this confirmation period

On paper, this looks like a robust setup, right? But here's what typically happens in real market conditions:

- A strong uptrend develops
- The Golden Cross forms
- Price action moves strongly, but has a minor pullback during the confirmation period
- Your system resets, waiting for another "perfect" setup
- Meanwhile, the trend continues ***without you (bye bye!)***

Sound familiar? But here's the reality check: markets rarely line up like this.

This brings us to an even more fundamental issue in trading system design: discontinuous metrics. These are the "on/off switch" indicators we've all used, including in [Strategy 87](../../strategy-descriptions/2024-10-27-automated-trading-strategy-87-machine/index.md). Here's why they're problematic:

Imagine price hovering around a key level:

- RSI at 69.8 = No Signal
- RSI at 70.1 = Full Signal

Does this make sense in real market terms? Markets don't suddenly shift from "no trend" to "full trend" at arbitrary levels. They build momentum gradually, like a car accelerating—not like flipping a light switch.

Think about how often you've seen:

- An RSI of 69 presenting better trades than RSI at 71
- A MACD just below zero showing stronger momentum than one just above
- Price action telling a different story than your threshold indicators

This binary approach is like trading with just a market order or no order—you're either all-in or all-out, missing all the profitable territory in between where limit orders and scale-ins live.

### The Threshold Whipsaw Effect

One of the most common threshold traps in technical analysis is traditional RSI. Every trader knows the standard rules - overbought above 70, oversold below 30. But let's think about what's really happening at these levels. Consider this scenario:

- RSI reading: 69.9 = No trade signal
- RSI reading: 70.1 = Full trade signal

Are these readings truly telling us different stories about market conditions? Of course not. The market doesn't suddenly transform at the 70 level any more than support becomes resistance at the exact penny of a breakout.

To really understand the problem, let's analyze a simple price-based strategy that many traders have tried:

- Buy Signal: Price closes above 100
- Sell Signal: Price closes below 100

Sounds straightforward, right? But here's what typically happens in real market conditions:

- Price closes at 100.05 → Buy Signal
- Next bar dips to 99.95 → Sell Signal
- Bounces to 100.10 → Buy Signal again
- Dips to 99.90 → Another Sell Signal

Before you know it, you're caught in what experienced traders call the "chop zone," racking up transaction costs and whipsaw losses. This isn't trading - it's death by a thousand cuts. And it's all because we're treating fluid market movements like an on/off switch.

### Trading the Gray Areas: Building Better Systems

Let's upgrade our trading toolkit. Instead of relying on rigid, binary signals, here's how we can build more market-responsive systems:

1. Embrace Continuous Movement: Think of price action like market breathing—it's continuous, not stop-and-start. Our indicators should reflect this reality. Instead of asking "Is RSI above 70?", we’ll start asking "How is RSI changing relative to price movement?"
2. Implement Range-Based Signals: Rather than pinpoint levels, we need to start thinking in zones:

   1. Traditional Approach: RSI > 70 = Overbought
   2. Enhanced Approach: RSI 68-72 = Building Overbought Pressure
   3. This creates a "transition zone" where your system can begin scaling into or out of positions based on strengthening or weakening conditions.

3. Trade Probabilistically: This is where professional traders separate themselves from amateurs:

   1. Amateur Approach: "This setup is valid or invalid"
   2. Professional Approach: "This setup has a 65% probability of success, so I'll size my position accordingly"

4. Smart Smoothing: Yes, smoothing typically creates lag, but we can be strategic:

   1. Apply smoothing techniques to indicators, **not decisions**
   2. Use adaptive smoothing that responds to volatility
   3. Layer different smoothing periods for confirmation

5. Focus on Market Structure: We need to stop hunting for perfect indicator crosses and start integrating:

   1. Order flow patterns
   2. Volume profile development
   3. Price action characteristics
   4. Market microstructure changes

Think of these adaptations like building a suspension bridge instead of a rigid steel beam. Just as a skilled trader reads the market's "mood" rather than just its levels, we need our indicators to sense market behavior, not just cross arbitrary lines.

### The Evolution of Strategy 87

![vehicle gear shifter](images/photo-1509541206217-cde45c41aa6d-7fe2bffd55.jpg)

*Photo by Franz Harvin Aceituna on [Unsplash](https://unsplash.com)*

I've identified several powerful indicator combinations that align with these principles. I'll be testing each pairing for Strategy 87's ‘evolution’ which will incorporate what I call the "Continuous Core" methodology—where at least one component provides smooth, continuous market feedback while the other adds contextual precision.

Think of these combinations like having both a market overview and a precision tool:

- The continuous indicator tracks the market's current in the river; and,
- The precision tool identifies optimal entry and exit points, ie the best places to cross the river.

Let's examine each combination in detail, understanding not just what they are, but why they work together and how they avoid the threshold traps we've discussed.

#### Combination #1: ATR + Linear Momentum

Think of this combination as your market navigation system.This pairing gives you crucial information about market conditions and directional pressure.

ATR (Average True Range): Market Volatility Gauge

- Functions like a market thermometer
- No arbitrary hot/cold thresholds
- Adapts naturally to market conditions
- Tells you if the market is running hot or cooling off without artificial boundaries

Instead of using ATR as a binary, stop-loss calculator, we’ll use it to:

- Scale position sizes (larger ATR = smaller positions)
- Adjust profit targets dynamically
- Filter out low-volatility traps
- Anticipate volatility expansions

Linear Momentum: Market Force Gauge

- Measures raw directional pressure
- Calculated simply: Current Price - Previous Price
- Provides immediate feedback
- Shows genuine price movement without the lag of traditional oscillators

The Sequence: Picture this setup in action

- Rising Linear Momentum + Expanding ATR = Strong Trend Potential
- Rising Linear Momentum + Contracting ATR = Potential Failed Move
- Falling Linear Momentum + Expanding ATR = Possible Trend Reversal
- Falling Linear Momentum + Contracting ATR = Market Exhaustion

For example, instead of waiting for a traditional breakout signal, you might:

1. Notice ATR beginning to expand from a low base
2. See Linear Momentum turning positive
3. Start scaling into positions as momentum builds
4. Use ATR expansion *rate* to adjust position sizing

This combination helps our system to trade like a market veteran.

#### Combination #2: VWAP + ROC

If you’ve been with ATS for a while, you know this is already one of my favorite combinations because it pairs institutional trading insights with a momentum measurement. From a tool-set perspective, think of it as having both a radar map and a velocity gauge.

VWAP (Volume-Weighted Average Price): Institutional Trading Radar

- Acts like a price magnet where big money operates
- Self-adjusting based on actual trading activity
- Shows you where real money is actively trading

The Change: Rather than using VWAP as just a reference line, we’ll use it to:

- Identify institutional support/resistance zones
- Spot potential reversal areas where big players might step in
- Filter trades based on which side of VWAP we're trading
- Gauge overall market efficiency (***distance from*** VWAP)

ROC (Rate of Change): Market Velocity Meter

- Measures price momentum as a percentage
- More stable than absolute price changes
- Automatically adjusts for different price levels
- Provides comparable readings across different market conditions

Why is this a **power couple**? Here's what we're watching for:

- Price above VWAP + Rising ROC = Strong Institutional Buying
- Price below VWAP + Falling ROC = Strong Institutional Selling
- Price/VWAP Divergence + ROC Divergence = Potential Reversal Setup
- VWAP Compression + ROC Expansion = Breakout Potential

For example, you might:

1. Watch for price holding above/below VWAP during the first hour
2. Confirm direction with ROC momentum
3. Use VWAP rebounds as entry points in trend direction
4. Scale positions based on ROC strength
5. Use VWAP crosses with weak ROC as exit signals

This combination helps to align with institutional order flow while confirming real directional momentum—like drafting behind the market leaders.

There are many other examples of pairs that I’ll be testing for Strategy 87, including:

- Hull Moving Average (HMA) and On-Balance Volume (OBV)
- Smoothed RSI and Chaikin Money Flow (CMF)
- EMA and Stochastic Oscillator
- MACD Histogram and Bollinger Bands
- ADX and Price Rate of Change (PROC)
- Keltner Channels and MACD

I have the most hope for the Keltner Channels + MACD combination because:

1. It most directly addresses our core problem of threshold-based trading
2. It combines volatility-adjusted boundaries with a momentum measurement
3. It's less likely to give false signals than the other combinations
4. It provides clearer entry and exit ***zones*** rather than points

I think this combination will be particularly relevant to Strategy 87’s development since it offers a more sophisticated way to handle the breakout scenarios that often trigger false signals in threshold-based systems. So let’s take a closer look at this last combination.

#### Combination #3: Keltner Channels + MACD

Think of Keltner Channels as Bollinger Bands with a PhD in volatility studies:

- Center Line: EMA provides dynamic trend reference
- Bands: **ATR-based**, adjusting to real market volatility
- No more fixed-width channels that become meaningless in volatile conditions

Instead of using static support/resistance levels, we use Keltner Channels to:

- Define dynamic trading ranges that breathe with the market
- Identify potential reversal zones based on volatility
- Scale position sizes as channels expand/contract
- Spot potential breakout setups when channels narrow

Rather than using MACD for simple crossovers, we're using it to:

- Confirm directional pressure
- Spot momentum divergences
- Measure trend strength
- Shows momentum building or fading before price confirms

The Magic in the Marriage:

- Channel Expansion + Rising MACD = Strong Trend Confirmation
- Channel Contraction + MACD Divergence = Potential Trend Reversal
- Price Hugging Channel Edge + Strong MACD = Continuation Likely
- Channel Breakout + Weak MACD = Potential False Break

Consider this sequence as a trading example:

1. Channels begin narrowing (volatility compression)
2. MACD starts building momentum in one direction
3. Price breaks channel boundary with MACD confirmation
4. Channel expansion confirms trend strength
5. Position size scales with channel width

This combination effectively solves the "threshold trap" by:

- Replacing fixed breakout levels with dynamic boundaries
- Confirming moves with real momentum, not just price crosses
- Adapting automatically to changing market conditions

Of course the reason why this hasn’t been done before is because it’s harder to capture fuzzy logic, but that’s what has be done to get the best results and that’s what I’m striving for in future iterations of Strategy 87. It’s a process, but I think we’re on the right track.

### Looking Forward: The Evolution of Strategy 87

As I wrap up Part 1 of this analysis, let's preview where we're heading.

In Part 2, we'll put these concepts to work, specifically targeting improvements to Strategy 87. I’ll be testing each of these configurations to see which one works best over time.

This research has opened up exciting possibilities for upgrading our trading approach. By moving from rigid, threshold-based systems to this fluid, multi-layered architecture, we're building something that better matches real market behavior.

Key Takeaways:

- Binary indicators often create false precision
- Market movement is continuous, our analysis should be too
- Layered interaction is as important as individual signals

What's Next: I'm particularly excited about testing these concepts with Strategy 87. The potential for reducing false signals while catching more genuine moves could be a game-changer for our trading results.

1. Part 2 will compare the performance of pairs listed above.
2. It will update Strategy 87 with new combinations.
3. It might (fingerscrossed) introduce a new framework that builds weighted sequencing into each factor.

Look for the Q4 Forward Test update shortly, and please let me know if you have any questions/comments/suggestions.

Contact: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

💬 [1 comment](comments.md)
