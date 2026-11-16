---
title: 'Automated Trading Strategy #92: Using The Q-learning Algorithm For Analysis'
subtitle: 'Machine Learning Strategy #1'
date: '2025-03-06'
updated: '2025-03-20'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-92-generating
slug: automated-trading-strategy-92-generating
post_id: 157678638
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- ML
- machine learning
strategies:
- '92'
wordcount: 2683
comments: 0
reactions: 3
description: 'Machine Learning Strategy #1'
cover_image: images/1aaed3af-09d0-4dfa-a908-23dd2cdf7b70_1624x1668.png
downloads:
- file: downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/Strategy92.zip
  source: https://drive.google.com/file/d/1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/view?usp=sharing
---

# Automated Trading Strategy #92: Using The Q-learning Algorithm For Analysis

*Machine Learning Strategy #1*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-92-generating) · 2025-03-06 · Newsletter · paid subscribers

*There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

My hope was to get this post out to you on March 5, however, I ran into an issue with the MAE / MFE calculations in NT8. If you’re using NT8, the **MAE and MFE calculations are not calculating properly**. I’ve contacted Ninjatrader about this and they are aware of the issue, however, **there is no set date for when it will be resolved**. I recommend creating your own calculations for these metrics until the issue is resolved. Strategy 92 uses its own custom calculation for tracking Maximum Favorable Excursion (MFE) and Maximum Adverse Excursion (MAE), rather than relying on NinjaTrader 8's built-in functionality.

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

### AI Generated Strategies

A few years ago I started using NT8’s [AI Generate](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?ai-generate.htm) to create strategies. You can find a list of those strategies at the bottom of the [Strategy Description](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) page. Unfortunately, none of those strategies performed well in various Forward Tests so today I want to introduce a new AI Generated Portfolio. Instead of being generated through NT8’s AI Generate, these strategies will be generated with the use of machine learning algorithms.

Before I get started, I want to remind everyone that I’m a trader. As a trader, **what I don’t know about machine learning is a lot**, but I think it’s a critical next step in our hunt. ML gives us a kind of superpower and with those powers comes a deeper level of awareness about market patterns. As I said in the [last post](../../the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/index.md), the challenge is learning how to apply this awareness. The goal of this series is to test the performance of various strategies created with ML. The first strategy is Strategy 92. It was created with a specific reinforcement learning algorithm called **Q-learning**.

#### What is Q-Learning?

**Artificial Intelligence** is the broad field focused on creating systems that can perform tasks that typically require human intelligence. **Machine Learning** is a subset of AI focused on creating systems that improve through experience rather than explicit programming. **Reinforcement Learning** is a type of machine learning where agents learn by interacting with an environment and receiving rewards or penalties based on those actions. **Q-learning** is a specific reinforcement learning algorithm that allows agents to learn optimal behavior through trial and error.

Q-learning is what's called a "model-free" reinforcement learning algorithm—a term that confuses people new to machine learning (like myself). In reinforcement learning, a "model" refers to an understanding of how the environment works—specifically, how states transition to other states when actions are taken. It's essentially a representation of the cause-and-effect relationships in a system.

For trading, a model would mean having equations that predict:

- How the market will respond to certain conditions
- What the probability distribution of next price movements would be
- How different indicators will change based on market actions

So a model-based approach:

- First builds an understanding of how the environment (market) works
- Learns the transition probabilities between states
- Plans ahead by simulating possible future outcomes

Example: "If I enter long here with RSI at 30, there's a 65% chance the price will rise 2% within the next 10 bars".

Trading environments are incredibly complex with countless variables affecting price movement. Building an accurate model of market dynamics is nearly impossible. Q-learning sidesteps these challenges by not trying to model the environment.

#### Model-Free RL (like Q-learning):

- **Skips building a model** of the environment
- Learns optimal actions **directly from experience (trial and error)**
- Doesn't try to predict market movements, but focuses on action values instead (*Action optimization is the trader's edge.)*

Example: "**I don't know** how the market will respond, but I've learned that entering long when RSI is at 30 tends to be profitable in the long run"

Here’s how you can think about Q-learning within the world of ML:

![](images/1aaed3af-09d0-4dfa-a908-23dd2cdf7b70_1624x1668.png)

Unlike "model-based" approaches that try to predict exactly how markets will respond to certain conditions, Q-learning learns directly **which actions tend to be profitable in which situations** through trial and error. Model-based systems try to predict what the market will do next. Q-learning doesn't care what the market will do—it only cares what *you* should do.

## Simulating Real-World Market Conditions

First things first, we need data, and lots of it. Not just any data. We need price action that captures all the nuances of real-world NQ futures trading.

Inspired by Grok3 (trained on synthetic data to refine logic and then evaluated against actual data), I created a model that generated five years of synthetic, intraday NQ futures data. The simulation isn't just random price movement, it incorporates realistic market behaviors like:

- Alternating market regimes (bull markets, bear markets, and consolidation periods)
- Varying volatility clusters (calm vs. turbulent periods)
- Overnight gaps and price jumps
- News-driven events and occasional outliers
- Intraday volume patterns that mirror actual market microstructure
- Mean-reverting tendencies over short timeframes with trending behavior over longer periods

This approach provided the dataset required to use Q-learning. The next step was to run the analysis.

This is where things get really interesting.

Based on a comprehensive analysis of 5 years of **synthetic** NQ futures data, here are the strongest 10 signals identified through Q-learning and statistical analysis:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/ebb50cb0-da53-4434-98d0-8e6233107833_1328x1126.png)

How did Q-learning discover these patterns?

Q-learning builds a table (or function) that estimates the *expected future reward* for taking each possible action in each possible state. These are the primary variables:

1. **States**: Market conditions (indicator readings, price patterns, etc.)
2. **Actions**: Trading decisions (enter long, enter short, exit, hold)
3. **Rewards**: Profit/loss outcomes from trades
4. **Q-values**: Expected future reward for each state-action pair

The algorithm continually updates Q-values based on actual trading outcomes, gradually converging toward an optimal trading ‘policy’.

Q-learning is particularly well-suited for developing trading strategies because it continually updates expectations based on recent results, tries new actions while favoring proven profitable ones, and perhaps most importantly, directly optimizes for what matters (profit) without making any assumptions about market behavior.

Now let’s move on to Strategy 92.

### Automated Trading Strategy: #92

Strategy 92 builds on lessons learned from several automated trading strategies. In particular, it uses the top 10 strongest signals identified by Q-learning (above) and creates an asymmetric, bi-directional system based on the highest performing entry and exit systems. This allows each system to be optimized.

![](images/82033ace-31fb-4849-bd64-aed6751de198_1323x594.png)

#### Entry Logic

The entry system is designed to find high-probability reversal points with minimal expected drawdown. It uses:

- **RSI(2)** - An extremely short-period RSI to catch oversold/overbought conditions that often precede quick reversals
- **Bollinger Bands** - To identify when price has moved to statistical extremes
- **VWAP Distance** - To measure how far price has moved from the Volume Weighted Average Price
- **Volume Confirmation** - Ensuring there's sufficient liquidity for the reversal

For long entries, the strategy looks for:

- RSI(2) below the oversold threshold (default 20)
- Price touching or below the lower Bollinger Band
- Price below VWAP but within configurable distance parameters
- Above-average volume

For short entries, it looks for the opposite conditions:

- RSI(2) above the overbought threshold (default 80)
- Price touching or above the upper Bollinger Band
- Price above VWAP but within configurable distance parameters
- Above-average volume

#### Exit Logic

The exit system uses completely different indicators, optimized for detecting when a favorable move is losing momentum or reversing:

- **CCI** - To identify when momentum has reached extreme levels
- **Parabolic SAR** - For trend reversal signals
- **Stochastics** - To detect when a move is becoming exhausted
- **EMA Slope** - To measure if the trend strength is weakening
- **ATR-based Trailing Stop** - To lock in profits after achieving target MFE

This approach allows the strategy to ride trends longer while still having protection against reversals.

#### Risk Management

Strategy 92 includes multiple risk control mechanisms:

- Percentage-based stop losses
- Percentage-based take profits
- Time-based exits to avoid holding positions too long
- Position tracking for MFE/MAE
- Adaptive trailing stops based on ATR and MFE targets
- Daily trade limits
- Direction control (can enable/disable long or short trades)

#### Distinctive Features

- **Asymmetric Design**: Most strategies use the same or related indicators for both entry and exit. This strategy completely separates these functions, allowing for optimization of each.
- **MFE/MAE Tracking**: A key feature is the real-time tracking of MFE and MAE during trades:

  - The strategy records entry price and time when entering a position
  - It continuously updates MFE (maximum profit seen) and MAE (maximum loss seen)
  - Once MFE reaches a target threshold (parameter MFE Target), the trailing stop logic activates
  - This adaptive approach gives positions room to develop initially, then tightens protection as profits build
- **Multiple Exit Pathways**: Rather than relying on a single exit approach, the strategy has several independent exit conditions, any of which can trigger an exit.
- **Excursion-Based Adaptation**: The trailing stop only activates after the trade has achieved a target level of profitability, allowing more room for initial development.
- **Highly Parameterized**: The strategy includes numerous configurable parameters that can be optimized for different markets or time frames.

I used the genetic model in NT8 to optimize due to the large number of parameters. Based on some preliminary analysis, these are the ranges I’ll be looking at testing in the Q2 Incubator.

#### Entry Parameters to Test:

- **RSI Period**:

  - Test 7-10 range to maintain the quick responsiveness
- **RSI Oversold/Overbought**:

  - Keep 40/60 which seems optimal across top configurations
- **Bollinger Period**:

  - Test 20-25 range, as the longer 22-period shows better win rates vs. the 12-period
  - This is a critical parameter based on the performance difference
- **Bollinger Std Dev**:

  - Keep at 1.0 which appears optimal
- **VWAP Distance**:

  - Min: 0.3-0.5
  - Max: 1.2-1.5
  - These ranges appear in the better performing configurations
- **Volume Multiplier**:

  - Test 1.0-1.3 range
  - The top configurations use 1.2, but slightly higher values might capture more trades while maintaining quality

#### Exit Parameters to Test:

- **CCI Period**:

  - Keep at 14 which appears optimal
- **CCI Exit Levels**:

  - Long: 100-125
  - Short: -160 to -170
  - These appear to be the sweet spots in the data
- **Stochastic Settings**:

  - K Period: 6-9
  - D Period: 5-8
  - Keep Overbought/Oversold at 80/20
- **ATR Multiplier**:

  - Test 1.8-2.2 range
  - This might help capture larger moves while maintaining protection
- **EMA Period**:

  - Test 12-15 range
  - The top configurations use 13-14
- **EMA Strength**:

  - Test 0.7-0.9 range
  - This appears to be a critical parameter for exit quality

### Risk Parameters to Test:

- **Stop Loss/Take Profit Ratio**:

  - Test pairs that maintain a balanced approach:

    - Stop Loss: 0.3-0.5%
    - Take Profit: 0.3-0.6%
  - The tighter risk-reward ratio seems to work better with this strategy's precision entry approach
- **MFE Target**:

  - Test 0.25-0.35 range
  - The top configurations use 0.3-0.32
- **Time-Based Exit**:

  - Keep at 60 minutes which appears consistent across configurations

### Specific Parameter Sets to Test Out:

These are the results of an optimization using NT8’s Strategy Analyzer from 9/19/2024 to 3/05/2025:

![](images/daf3fbf9-1936-427d-97fe-2fc549b000cf_2733x1791.png)

*Test period: 9/19/2024 - 3/6/2025; The first number in the parameter set is the data series the strategy is run on in minutes.*

Looking at the top two rows:

**Row 1 (Highest Net Profit):** Over the last 6 months, this strategy made $20K on one NQ contract and 36 trades. It was profitable 39% of the time and has a drawdown of less than $4K. **Note: the first variable is the time series in minutes.**

```
65/7/40/60/12/1/0.5/1.4/1.2/14/124/-169/8/7/80/20/2/14/0.6/0.1/1.7/60/14/True/True/True/0.31
```

**Row 2 (Higher Win Rate):** Over the last 6 months, this strategy variation made $18K on one NQ contract and 33 trades. It was profitable 75% of the time and has a drawdown of less than $2K.

```
65/7/40/60/22/1/0.5/1.4/1.2/14/124/-169/8/7/80/20/2/13/0.8/0.4/0.3/60/14/True/True/True/0.3
```

The critical differences that explain the performance variation are:

1. **Bollinger Period**: 12 vs 22

   - The second configuration uses a longer Bollinger period (22 vs 12), which creates a smoother, less responsive band
   - This likely reduces false signals by filtering out short-term noise
   - More stable bands lead to more reliable entry points with less immediate drawdown
2. **EMA Strength**: 0.6 vs 0.8

   - Higher EMA strength threshold (0.8 vs 0.6) means the second configuration requires stronger trend weakening before exiting
   - This helps avoid premature exits during small pullbacks
3. **Stop Loss/Take Profit Ratio**:

   - First configuration: Stop Loss 0.1%, Take Profit 1.7% (17:1 ratio)
   - Second configuration: Stop Loss 0.4%, Take Profit 0.3% (3:4 ratio)

This explains the dramatically higher win rate (75.76% vs 38.89%) in the second configuration. The strategy is taking smaller, more reliable profits rather than trying to catch larger moves with tighter stops, so the drawdown is smaller, but MAE’s are larger. Personally, I prefer Row 1 over Row 2, but it depends on your personal preference.

The key insight from my analysis is that the strategy's strength lies in its precision rather than its aggressiveness. The better parameter set (Row 1 in my opinion) achieves its superior performance through more accurate entries and more appropriate exits, rather than through trying to capture larger moves.

For further optimization, I would recommend focusing primarily on the Bollinger Band settings, VWAP distance parameters, and the risk-reward ratio, as these appear to be the most critical factors in determining the strategy's performance.

## Looking Ahead: The Q2 Incubator Portfolio

As I mentioned in my previous post, I'm running a Q2 Incubator Portfolio with 70+ variations of ATS strategies to gather more data for machine learning models. Q-learning is just the beginning. As we gather more data from the Incubator Portfolio, we'll continue refining the approach to:

1. Optimize entry signals for minimal MAE
2. Develop asymmetric exit signals for minimal ETD
3. Create adaptive strategies that respond to changing market conditions

This is the art and science of automated trade strategy development when powered by machine learning. Look for more of these strategies in the coming months. I’d also like to use Deep Q-Networks (DQN) to see if we get the same patterns.  I’m also working on several prediction models with the use of an indicator that uses neural networks.

What else is in the pipeline:

- trading psychology hacks
- agentic workflows/frameworks for traders
- funded trader evaluation strategies
- high win rate/scalping development
- time series optimization

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Download Strategy 92 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the end user agreement.

### Click [here](../../../downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/Strategy92.zip "source: https://drive.google.com/file/d/1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/view?usp=sharing") to download Strategy 92 for NT8

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

*What challenges have you faced in developing automated trading strategies? Have you experimented with machine learning techniques in your trading?*
