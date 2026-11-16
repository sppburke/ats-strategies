---
title: 'Automated Trading Strategy #88: A New Framework For Automated Trading Strategy Development'
subtitle: LLMs are taking automated trading strategy development to a new level...
date: '2024-11-24'
updated: '2024-11-25'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-88-a-new
slug: automated-trading-strategy-88-a-new
post_id: 151625312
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
- '88'
wordcount: 2419
comments: 2
reactions: 5
description: LLMs are taking automated trading strategy development to a new level...
cover_image: images/cd7608be-a45b-48f4-8f3b-b3a7da85a8a1_1024x768.jpg
downloads:
- file: downloads/gdrive/strategy88__1fEIvnCHDaUexFm31PfNZ1bC-P0U3tFu9/Strategy88.zip
  source: https://drive.google.com/file/d/1fEIvnCHDaUexFm31PfNZ1bC-P0U3tFu9/view?usp=sharing
---

# Automated Trading Strategy #88: A New Framework For Automated Trading Strategy Development

*LLMs are taking automated trading strategy development to a new level...*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-88-a-new) · 2024-11-24 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use [backtests](https://www.investopedia.com/terms/b/backtesting.asp) and forward tests to compare historical strategy performance. Backtests are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

***A***s a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me directly (AutomatedTradingStrategies@protonmail.com).

A list of all published strategies is available [here](../2021-08-06-strategy-descriptions/index.md).

The Q4 Forward Test Results for the week ending November 15th was published via [ATS Chat](https://substack.com/chat/259909) on the 17th. Look for results for the most recent week to be published shortly. Subscribers, if you aren’t receiving these updates, please make sure ATS Chat is enabled on your account.

> **[Subscriber chat on Substack](https://automatedtradingstrategies.substack.com/chat)** — live chat, not part of this archive

Let’s get into it…

---

![](images/cd7608be-a45b-48f4-8f3b-b3a7da85a8a1_1024x768.jpg)

In [Part 1](../../ats-research/2024-11-02-beyond-binary-rethinking-trading/index.md) of this series, we explored an intriguing parallel between machine learning research and trading strategies. Drawing insights from the paper "[Are Emergent Abilities of Large Language Models a Mirage](https://arxiv.org/pdf/2304.15004)?", the discussion centered around the limitations of binary trading signals, such as crossing above or below a threshold, and how they might inadvertently generate "sudden" signals. These signals often misrepresent the gradual nature of underlying market movements, leading to two key problems:

- False signals, resulting in direct trading losses.
- Missed moves, causing opportunity costs.

Both scenarios can put a dent in your trading account. So, what can we do to mitigate these issues?

I conducted a literature review of effective indicators for automated trading strategies. This review led to ***five essential factors*** for building more ***robust*** indicator pairs:

1. **Embracing continuous movement**: Recognizing gradual trends rather than reacting to abrupt changes.
2. **Implementing range-based signals**: Avoiding rigid binary thresholds in favor of dynamic ranges.
3. **Trading probabilistically**: Shifting from deterministic signals to probabilistic frameworks.
4. **Using smart smoothing techniques**: Balancing signal noise with responsiveness.
5. **Focusing on market structure**: Prioritizing indicators that align with the underlying market behavior.

With these principles in mind, I’ve developed a new framework. I used this new framework to develop Strategy 88 (*available for download below)*. Here’s a snapshot of final performance results from the backtest.

![](images/959a8bd0-457c-4865-924d-2dd91dea9e73_1456x236.webp)

*1 NQ futures contract, January 4, 2024 through November 18, 2024*

While the net profit is modest, the low drawdown makes this strategy highly scalable for trading multiple contracts and instruments. Impressively, the highest Maximum Adverse Excursion (MAE) is just $45, and the longest trade duration is only 7 minutes. Strategy 88's core focus is executing numerous small trades to capture that one big winner. In general, the strategy hits a ball every five tries, and every now and then one of those hits turns into a home run. If you’ve been following ATS, you know this is the profile I’ve been hunting for. Needless to say, I’m eager to see how it performs in forward testing!

I believe this evolving framework is leading us into rich hunting ground. In this post, I’ll walk you through the entire process so you can not only replicate my results, but apply this framework to your own strategies.

### A New Framework Is Developing

![](images/0995e900-9333-4599-9c93-d3f9f5ec5051_1024x768.jpg)

A more structured approach to automated trading development is taking shape for ATS. This emerging framework follows six key steps:

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### Step 1: Regime Detection

Why is regime detection so important? It’s simple: **strategies that perform well in one regime may fail in another.** For example, a trend-following strategy works poorly in a range-bound market and vice versa. Volatile markets demand tighter stops and lower position sizes, while low-volatility markets allow for more relaxed conditions. Matching strategies to the market regime can **significantly** improve the consistency of returns and reduce drawdowns. So the indicator or strategy you select should be driven by the market.

Regime detection has the illusion of being hard to do. This is because there are so many types of markets. For example, there are:

- **Trending Markets**

  - **Behavior:** Prices move in a sustained direction (uptrend or downtrend).
  - **Characteristics:** Higher momentum, clear support/resistance levels, moving average alignment.
  - **Example:** Bull or bear markets.
  - **Best Strategies:** Trend-following strategies like moving averages, breakout strategies.
- **Range-Bound Markets**

  - **Behavior:** Prices oscillate between defined support and resistance levels.
  - **Characteristics:** Low volatility, no clear long-term direction.
  - **Example:** Consolidation phases.
  - **Best Strategies:** Mean-reversion strategies, oscillators (e.g., RSI, Bollinger Bands).
- **High-Volatility Markets**

  - **Behavior:** Rapid and large price swings, often in both directions.
  - **Characteristics:** Wide bid-ask spreads, increased uncertainty, news-driven moves.
  - **Example:** Market crashes, major news events.
  - **Best Strategies:** Scalping, option strategies like straddles/strangles.
- **Low-Volatility Markets**

  - **Behavior:** Stable and subdued price movements.
  - **Characteristics:** Tight ranges, low volume.
  - **Example:** Pre-news announcement periods, holidays.
  - **Best Strategies:** Long-term trend strategies, volatility breakouts.
- **Liquidity-Driven Markets**

  - **Behavior:** Movement driven by capital flows, often linked to central bank actions or large institutional trades.
  - **Characteristics:** High correlation across assets, sharp directional moves.
  - **Example:** Quantitative easing periods.
  - **Best Strategies:** Macro or flow-driven approaches.
- **Event-Driven Markets**

  - **Behavior:** Reactions to major geopolitical, economic, or corporate events.
  - **Characteristics:** Unpredictable, short-lived spikes in activity.
  - **Example:** Earnings announcements, interest rate decisions.
  - **Best Strategies:** News-based strategies, event arbitrage.

When you really think about it, however, most of these fall into ***trending or range-bound*** regimes. So I think we can cover a lot of ground by focusing on these two markets. Here’s a quick reference chart to understand which strategies and key characteristics of each sub-regime roll up into trending, range-bound or some hybrid/overlapping regime.

![](images/2e156b96-2574-4757-9e58-87c7da08ff46_1938x468.png)

There are elements of both trend and ranging signals in all five indicator pairs so it’s hard to rank, but if I had to it would be:

![](images/b99d4bb1-9fde-48e3-8881-c6e014b70463_1432x420.png)

Keep this ranking in mind as we process the performance of each indicator pair. The hope is to transform the best pair into Strategy 88.

#### Step 2: Strategy Goals

Right, so that was Step 1. Step 2 is deciding whether the strategy is **responsive** or **predictive**.

- **Responsive** strategies react to current market conditions, offering lower risk but also lower reward.
- **Predictive** strategies anticipate market moves, carrying higher risk, but also the potential for greater reward.

We’ll take a closer look at this step in Part 3.

#### Step 3: Indicator Selection

Choose the most effective indicators for the detected market regime.

- **Trending markets**: Moving averages and momentum indicators perform well.
- **Range-bound markets**: Oscillators like RSI or Stochastics are more reliable.

#### Step 4: Strategy Creation

Build strategies around the selected indicators by breaking them into component signals. Test and label each signal to determine its effectiveness in specific market regimes.

#### Step 5: Apply Probabilistic Weighting

Assign weights to strategies based on:

1. The detected market regime.
2. Historical performance in that regime.

   - Example: In a strong trend, prioritize moving-average-based strategies. In range-bound conditions, give more weight to oscillator-based strategies.

#### Step 6: Risk Management

Develop a risk management system considering:

1. Signal strength.
2. Market volatility.
3. Strategy type (responsive vs. predictive).

This framework is not linear. It requires iteration and refinement as strategies evolve, but I believe following this approach is the key to improving our results.

### From Theory To Practice: Indicator Pair Performance

As a quick recap, these are the five indicator pairs we started with in Part 1.

- **Combination #1**: ATR + Linear Momentum
- **Combination #2**: Smoothed RSI + CMF
- **Combination #3**: VWAP + ROC
- **Combination #4**: HMA + OBV
- **Combination #5**: Keltner Channels + MACD

Each combination was selected for a specific purpose, which I detailed in Part 1. Without repeating those details here, let’s revisit how these combinations performed when evaluated against the ***five essential factors*** listed above:

![](images/76412f11-16f8-43d8-8f26-677fd44bc870_1456x779.webp)

Clearly, the main thing we need to work on is **probabilistic trading** and I’ll address that in Part 3.

After evaluating multiple indicator pairs, two combinations under-performed in the backtests:

- **ATR + Linear Momentum**
- **Keltner Channels + MACD**

The focus was then narrowed to three high-performing combinations:

1. **ATR + Linear Momentum**
2. **Smoothed RSI + CMF**
3. **VWAP + ROC**

---

### Combination #2: Smoothed RSI + CMF Strategy

**Signals and Sequences**:

- **Oversold RSI + Positive CMF**: Suggests potential bottom formation, likely reversal or bounce.
- **Overbought RSI + Negative CMF**: Indicates a potential top, signaling distribution or bearish reversal.
- **RSI Divergence + CMF Divergence**: Early clue of a possible trend change.
- **RSI Returning to Neutral + Weak CMF**: Indicates trend exhaustion, with possible consolidation ahead.
- **RSI Trending Toward Extremes + Consistent CMF**: Suggests likely continuation of strong momentum.

![](images/b83cf49a-8844-4a1b-8242-92fda006a78e_1480x884.png)

And here’s the backtest:

![](images/a129763c-502b-450d-a463-c40d7c710c64_3046x508.png)

*1 NQ futures contract, January 4, 2024 through November 18, 2024*

I think this strategy would benefit from more robust smoothing techniques. Since it ranked #1 for range-bound combinations, it might also benefit from a range-bound filter, i.e., ADX less than 20. In general, however, I’m unhappy with the number of trades. It doesn’t give us much to work with.

### Combination #4: MA + OBV Strategy

**The Sequence and the Signal: MA + OBV**

- Rising MA + Increasing OBV = Trend Confirmation; Strong buying pressure aligns with an upward trend.
- Falling MA + Decreasing OBV = Trend Confirmation; Selling pressure aligns with a downward trend.
- MA Flattening + Diverging OBV = Potential Reversal; OBV divergence signals accumulation or distribution, even as price stalls.
- Price Near MA + Spiking OBV = Breakout Potential; Increased volume near a key level often precedes a breakout.
- Price Crossing MA + Strong OBV = Trend Acceleration; Momentum builds as price aligns with volume, indicating a new trend phase.

![](images/36fe496b-dbfb-468d-a05f-9bca9c436fe6_1462x866.png)

And here’s the backtest:

![](images/6b3e3c5b-9185-4c4e-8331-1936e1f264e1_3100x512.png)

*1 NQ futures contract, January 4, 2024 through November 18, 2024*

We’ve got a good number of trades, but a lower profit factor and a much higher drawdown.

### Combination #3: VWAP + ROC

I saved the best for last.

The Sequence and the Signal:

- Price above VWAP + Rising ROC = Strong Institutional Buying
- Price below VWAP + Falling ROC = Strong Institutional Selling
- Price/VWAP Divergence + ROC Divergence = Potential Reversal Setup
- VWAP Compression + ROC Expansion = Breakout Potential

![](images/18538d16-2c57-4bfc-b5f2-053107b45317_1460x824.png)

And these are the backtest results:

![](images/421d25c3-1eeb-46ba-bb91-946197f40cf7_3090x510.png)

*1 NQ futures contract, January 4, 2024 through November 18, 2024*

Given the large number of trades, low percentage of profitable trades, and low max drawdown, I had high hopes for this combination and that hope paid off. It also ranked high on both trend and range-bound systems. After applying the filter, these were the results:

![](images/77e4446a-8b50-4313-9f8f-fc2d4211a473_1456x236.webp)

*1 NQ futures contract, January 4, 2024 through November 18, 2024*

Again, while the net profit is modest, the low drawdown makes this strategy highly scalable for trading multiple contracts and instruments. The highest Maximum Adverse Excursion (MAE) is just ~$45, and the longest trade duration is only 7 minutes. The biggest issue with strategies like this is not just slippage (we could fix that with limit orders), but missed trades altogether.

### Overview of Strategy 88 Parameters

The **first** parameter in the strategy is the Period, which is in minutes. Due to the low MAE and trade duration, my biggest concern with this strategy is slippage so I’ll also be forward testing on tick data.

The **second** parameter is the ADX Threshold

- Definition: Sets the threshold for the Average Directional Index (ADX), used to measure trend strength.
- Range: 10 to 50
- Default Value: 25
- Purpose: Filters trades based on the **strength of the trend**. For example:

  - If ADX > AdxThreshold, the market is considered trending.
  - If ADX < AdxThreshold, the market is considered range-bound.

The **third** parameter is the Net Percent Change Threshold. ***Note: This parameter is set to 0 for NQ, but it might be useful for other instruments.***

- Definition: Sets the threshold for the net percentage change in price between consecutive bars.
- Range: 0.0 to 1.0 (as a percentage)
- Default Value: 0.1
- Purpose: Identifies whether the market is exhibiting enough movement to qualify as trending. For example:

  - A large percentage change indicates a stronger trend.
  - Smaller changes suggest a lack of directional momentum.

The **fourth** parameter is the ROC Threshold.

- Definition: Specifies the threshold for the Rate of Change (ROC) indicator, which measures momentum.
- Range: 0.01 to 1.0
- Default Value: 0.5, but I like 0.6.
- Purpose: Confirms the momentum of a trend or reversal. For example:

  - Positive ROC above the threshold suggests upward momentum.
  - Negative ROC below the threshold suggests downward momentum.

The **fifth** parameter is one of the most interesting/novel: VWAP Buffer

- Definition: Determines the allowable ***buffer zone*** around the Volume Weighted Average Price (VWAP) for trade entries.
- Range: 0.001 to 0.05
- Default Value: 0.01
- Purpose: Ensures that entries occur ***close to*** the VWAP level, avoiding overly aggressive or distant entries.

The **sixth** parameter is the ROC Period

- Definition: Specifies the lookback period for the ROC indicator.
- Range: 5 to 50
- Default Value: 14
- Purpose: Adjusts how the ROC indicator calculates momentum:

  - Shorter periods respond more quickly but may be noisy.
  - Longer periods are smoother but may lag.

Finally, the **seventh** and last parameter is the ADX Period

- Definition: Specifies the lookback period for the ADX indicator.
- Range: 5 to 50
- Default Value: 14
- Purpose: Determines the calculation window for measuring trend strength:

  - Shorter periods react faster to trend changes.
  - Longer periods provide a more stable assessment of trend strength.

The only thing this strategy is missing is a probabilistic risk management system and I’ll be working on that for Part 3.

### Looking Forward: Putting It All Together

As I said in the beginning, a new framework is emerging. Part 1 started with a lens on continuous *vs* discreet indicators, and which ones are best for automated trading. Then we moved on to binary *vs* fluid thresholds. In Part 2 we focused research on the impact of trending *vs* range-bound indicators. In Part 3, we’ll take a deeper dive into the impact of reactionary and predictive signals and their impact on risk management. The former reduces probabilities, but increases profitability. The latter increases probabilities, but decreases profitability.

I’ll be sending Q4 Forward Test update shortly, and please let me know if you have any questions/comments/suggestions.

Contact: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Download Strategy 88 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the end user agreement.

### Click [here](../../../downloads/gdrive/strategy88__1fEIvnCHDaUexFm31PfNZ1bC-P0U3tFu9/Strategy88.zip "source: https://drive.google.com/file/d/1fEIvnCHDaUexFm31PfNZ1bC-P0U3tFu9/view?usp=sharing") to download Strategy 88.

Download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

💬 [2 comments](comments.md)
