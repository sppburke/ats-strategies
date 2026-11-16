---
title: 'Automated Trading Strategy: #2 (Updated) '
subtitle: MACD/ADX Crossover With HMM Filtering ($38K on 18 trades and 1 contract in 4 months)
date: '2026-01-08'
updated: '2026-04-14'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-2-updated
slug: automated-trading-strategy-2-updated
post_id: 183938774
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Strategy 2
strategies:
- '2'
wordcount: 1126
comments: 4
reactions: 7
description: MACD/ADX Crossover With HMM Filtering ($38K on 18 trades and 1 contract in 4 months)
cover_image: images/c31132c4-0f85-4ae2-98fc-18e6e9edc6aa_2752x1536.png
downloads:
- file: downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/Copy of Strategy_2 (NT8).zip
  source: https://drive.google.com/file/d/1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/view?usp=share_link
- file: downloads/gdrive/strategy2-enhanced-licn__1WbXrVqtThN1g4eirdmxjTIepfjSUpWDA/Strategy2_Enhanced_LICN.zip
  source: https://drive.google.com/file/d/1WbXrVqtThN1g4eirdmxjTIepfjSUpWDA/view?usp=sharing
---

# Automated Trading Strategy: #2 (Updated) 

*MACD/ADX Crossover With HMM Filtering ($38K on 18 trades and 1 contract in 4 months)*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-2-updated) · 2026-01-08 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategies**. If you have any questions, start with the [FAQs](../2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

Strategy 2 was originally published four years ago on January 14, 2021. For the original version, click [here](../../strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md).

The goal of this series is to update strategies with a core set of features/filters that are used as a standard template today (when the strategy allows).

Strategy 2 Enhanced takes the original MACD/ADX crossover system introduced in Strategy 2, and adds filtering layers to improve trade selection. The core logic remains simple: enter long when MACD crosses above its signal line while ADX crosses above ADXR, and vice versa for shorts.

What makes this version “enhanced” are the configurable filters that have been learned over the past four years. For example, here’s a backtest of Strategy 2 from **September 21, 2025 through January 7, 2025**:

![](images/e00c72f0-dcee-4c10-9229-17668ffa68be_3126x478.png)

The edge is there, but not enough to justify the capital churn.

And here’s a backtest from Strategy 2 Enhanced over the **same time period**.

![](images/4a5a97fd-8256-433b-aba1-f9ea9bdd8eac_3104x463.png)

The filters drastically decrease trade count, while increasing profit factor and win rate. This is a much better trade-off for the capital outlay.

Both the original Strategy 2 and the enhanced Strategy 2 are available for download below.

So what are the added filters?

## Filters Explained

We are in the process of updating all strategies with a standard template that I’ve adopted over the years. It includes the following filters:

- Session
- Risk Per Trade

  - Trailing Stop
  - Account Limits
- Position (long/short)
- Week of Month
- HMM Regime - Some strategies like Strategy 2 include an HMM option that is based on forward tested data.

These filters come from years of forward testing. We already know Strategy 2 has edge, but that edge needed some refinement:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- Session Filter—Restrict trading to specific hours. Useful for avoiding overnight sessions, news events, or low-liquidity periods.
- Per-Trade Risk Controls

  - **Stop Loss (Ticks):** Fixed stop distance from entry
  - **Take Profit (Ticks):** Fixed profit target
  - **Trailing Stop:** Activates after reaching trigger threshold, then trails price by specified distance
- Account-Level Risk Controls—These meta-filters stop all trading for the day once limits are hit:

  - Control Description

    - **Daily Profit Target** Lock in gains—stop trading after hitting target
    - **Daily Stop Loss** Prevent blowouts—stop trading after max loss
    - **Max Daily Trades** Avoid overtrading on choppy days
    - **Max Drawdown %** Protect against intraday equity erosion
- Position Filters—Allows you to only take long or short trades. Helpful for portfolio management.

- HMM Regime Filter- - The Hidden Markov Model (HMM) filter scores current market conditions on a scale from -2 (unfavorable) to +2 (favorable). You set a minimum score threshold—trades only execute when conditions meet or exceed your standard.

  - **Four HMM Modes**

    - **Time Only** Scores based on hour-of-day patterns learned from historical performance
    - **Volatility Only** Compares current ATR to its 50-period average. Low volatility = favorable
    - **Time + Volatility** Combines both scores for a comprehensive view
    - **Adaptive** Emphasizes volatility in extreme conditions, otherwise uses both
  - The **Adaptive Direction** feature biases toward longs in favorable regimes—useful when backtesting reveals a directional edge.
- Week of Month Filter —Markets often behave differently at the start, middle, and end of each month due to fund flows, payroll cycles, and options expiration. This filter lets you enable or disable trading for each week:

  - **Week 1:** Days 1-7
  - **Week 2:** Days 8-14
  - **Week 3:** Days 15-21
  - **Week 4:** Days 22-28
  - **Week 5:** Days 29-31

#### Optimization Results: NQ 03-26

We ran an optimization on NQ futures testing different bar periods and HMM modes. Here are the top 5 configurations by net profit:

![](images/d07fd56c-a844-4e62-adbe-a50bbe2e8665_866x352.png)

#### Key Insights

- **Volatility-based filtering dominated** — The top 2 performers both used “Volatility Only” mode, suggesting that ATR-normalized regime detection is particularly effective for this strategy.
- **36-minute bars appeared most frequently** — Three of the top 5 used 36-minute periods, indicating a sweet spot for this timeframe.
- **Trade-off: Profit vs. Consistency** — The 40-period Adaptive configuration had a perfect 100% win rate, but fewer trades ($28,985 on just 7 trades). The 36-period Vol Only had more trades and higher total profit, but lower win rate. You might try the Adaptive configuration on a lower data series to increase trade count since the win rate is so high.
- **Drawdown is manageable** — Even the highest-profit configuration kept max drawdown under $5,000.

#### Getting Started

1. Import the strategy into NinjaTrader 8
2. Start with all filters OFF to establish baseline performance
3. Enable filters one at a time and compare results
4. Use Strategy Analyzer to optimize parameters for your instrument
5. Forward test on sim before going live

Here’s a look at the settings used in the NT8 Strategy Analyzer:

![](images/385d9b2c-c675-49eb-9041-37560e508ebc_642x2174.png)

**1/12/26 Addition** - After I published this strategy, a subscriber asked about the parameter settings for the backtest that produced the results in the screenshot. Here’s a look at the screenshot for the $38K result. Both 1 and 2 in Settings are optimized along with the Data Series. 3, 4, 5, 6, 7 are default.

![](images/d7c8cf5e-f816-47dc-9d66-2ce19383c022_642x2202.png)

---

## Ninjatrader 8 Download

### **Download The Original Strategy #2 for NinjaTrader 8: [Click Here](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/Copy%20of%20Strategy_2%20%28NT8%29.zip "source: https://drive.google.com/file/d/1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/view?usp=share_link")**

### **Download The new Strategy #2 Enhanced for Ninjatrader 8: [Click Here](../../../downloads/gdrive/strategy2-enhanced-licn__1WbXrVqtThN1g4eirdmxjTIepfjSUpWDA/Strategy2_Enhanced_LICN.zip "source: https://drive.google.com/file/d/1WbXrVqtThN1g4eirdmxjTIepfjSUpWDA/view?usp=sharing")**

You will need a license for Strategy 2 Enhanced. This is the same license you will use for all strategies and APMs. Send me a Substack DM or email with a request. The license expires with the subscription.

1. *Click on the link above to download the file.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*

   ![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

*Questions? Reply to this post or reach out directly.*

---

💬 [4 comments](comments.md)
