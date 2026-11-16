---
title: Do Better
subtitle: Farming Trade Data To Feed AI For Better Strategy Performance
date: '2025-06-22'
updated: '2025-07-01'
url: https://automatedtradingstrategies.substack.com/p/do-better
slug: do-better
post_id: 166254120
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- ML
- Automated Trading Strategies
wordcount: 1806
comments: 0
reactions: 3
description: Farming Trade Data To Feed AI For Better Strategy Performance
cover_image: images/954ad396-00e2-43f6-b58a-e323a854e052_320x480.gif
downloads:
- file: downloads/gdrive/strategy-94v3__1tgX9nrgsA0HYkOc--W4YxzYkAsDjcJxC/Strategy 94v3.zip
  source: https://drive.google.com/file/d/1tgX9nrgsA0HYkOc--W4YxzYkAsDjcJxC/view?usp=sharing
---

# Do Better

*Farming Trade Data To Feed AI For Better Strategy Performance*

> [Original post](https://automatedtradingstrategies.substack.com/p/do-better) · 2025-06-22 · Strategy Descriptions · paid subscribers

*There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

I’m not just developing strategies—I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) first, then feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

> “AI will create a new science.”
>
> [Sam Altman](https://youtu.be/DB9mjd-65gw?si=Pp8Q-FojiNHjK1u-), CEO of OpenAI

#### The AI Arms Race

It’s official, the AI race is on. Sam Altman, the CEO of OpenAI is teasing Chat GPT 5’s release *this summer* and I’m one of the idiots that’ll be paying whatever it costs to access. I’m currently spending ~$1K a month on AI related models/products and I use them for everything. In addition to building an RL Strategy Prediction Model for ATS, I also use it for bird identification, cooking, bushcraft, ancient text translations and legal analysis. I’m even using it as a way to store, track and analyze bloodwork for my family (including pets) —[longevity escape velocity](../../newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md) here we come.

I use multiple AI models to prevent hallucinations and echo chamber errors, but I’m also just curious about how each model differs, especially with regard to tool-set and automated strategy development.

Not surprisingly, the competition is heating up. From infrastructure build out to AI talent, all that dry powder out there is finding its way to AI. According to Altman, Mark Zuckerberg is offering members of OpenAI’s research team $100M sign-on bonuses. And last week, Meta officially purchased a 49% stake in ScaleAI for a whopping $15 billion. Why?

Well in addition to the obvious buyout of talent, the “D” word. It’s all about DATA—labeled data in particular.

This is no surprise because I’m finding the same needs in my own research. Market data is great for initial strategy development, but trade data, actual trade data, can help turn an unprofitable strategy into a winner. It’s not just about finding the holy grail, it’s about finding the strategies that are most likely to be profitable on any given day.

The more data I collect, the better the analysis gets, which is why I’ve added two forward test Incubators in Q2, and I’ll be adding a third in Q3 and Q4. I’m currently running over 200 strategy variations.

And don’t forget about derivative data points. My new favorite metric is ‘% of trades greater than average MAE’. I’ve got one strategy in the Incubator with 7%. That means that only 7% of trades had an MAE that was greater than the avg MAE, which in this case was $400. This is risk management gold. You’ll be hearing a lot about this metric in the future, especially with regard to stop placement.

And yet today, as I roll out Strategy 94v3, I know that only 50% of the strategies have been forward tested. In Q2, I started forward testing strategies 1 through 50. In Q3, I’ll add strategies 51 through 100. The data file is growing. The AI models are getting better. The analysis is getting better. The testing is better. The output is better. And, my overall performance is getting better. Today, I can ask questions like, “which strategies are 100% profitable on Wednesdays” or “which strategies have a 100% win rate between 10 am and 11:30 am, or one of my favorites, “which strategies have an 80%+ chance of mean reverting after a negative day”?

This is why the first thing I tell everyone to do is: start a forward test. I know it’s not what folks want to hear. I suppose you *could* use backtest data, but garbage in garbage out. If your prediction fails, you won’t know where to concentrate your effort: did it happen because of poor historical data, a bad simulator, or bad prediction logic? There is nothing better than actual trade data, especially for high frequency or scalping strategies like Strategy 94v3.

#### Scenario’s 5 & 6: The Evolution Continues

Trading strategy development has traditionally relied on intuition, backtesting, and incremental adjustments. ML has given us the ability to study a different approach: using comprehensive trade data analysis to completely rebuild a strategy from its core principles. Strategy 94 was the second iteration of this attempt, but with every attempt, we get more data and ML loves more data.

The transformation of Strategy 94 into Strategy 94v3 represents a continuation of a data-first development process that lets performance metrics—not assumptions based on backtests—drive design decisions.

In total, there were 23 variations of 94v2 running in various forward tests in Q2. Each scenario varies with the use of different filters. I’m going to share their performance with you today. We’ll look at:

- which filters performed the best and why.
- which bar calculation (bar close or each tick) performed the best and why.
- which time series performed the best and at what times.

We’re also going to get into trade duration statistics because 75% of Strategy 94v2’s trades hit the target profit in under 5 minutes. Strategy 94v3 incorporates this stat into the trade logic. *Strategy 94v3 is available for download at the bottom of this post.*

## Understanding Strategy 94v3 Filters & Features

Based on the analysis of 4,523 trades across 23 Strategy 94 variations, I've identified critical performance drivers and optimal configuration settings based on actual trade data. Here’s an overview of performance metrics from all variations.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/443876fc-a3d1-49bc-a4f6-47425aae8763_1781x1779.png)

The most significant finding is that **OnEachTick calculation method dramatically outperforms OnBarClose**, making it the single most important configuration choice.

Strategy 94v2 featured:

- Four predefined scenarios
- Twelve different entry signals
- Multiple overlapping filters
- Adaptive stop-loss mechanisms

But before diving into the transformation, let's examine what distinguished each scenario. Each scenario was basically the same except for the use of certain filters as follows:

- **Time Filtering** (Scenario 3 only)

  - Purpose: Restricted trading to certain hours of the day
  - How it worked: Created time windows marked as "optimal" or "high-risk"
  - Implementation: Complex logic with MAE multipliers for different periods
  - Result: Scenario 3 showed promise, leading to deeper dive into hourly data
- **Signal Quality** (Scenarios 1, 2, 3)

  - Purpose: Rated each signal type and filtered based on quality
  - How it worked: Had a dictionary of signal ratings (0.5 to 1.0)
  - Signals included: LongEnhancedMomentum, ShortStrongMomentum, LongValue, etc.
  - Problem: High-rated signals like LongEnhancedMomentum actually lost money
- **Adaptive Stops** (Scenario 2 only)

  - Purpose: Adjust stop losses based on conditions
  - How it worked: Tightened stops during volatility (multiplied by 0.7-0.8)
  - Different multipliers for different signals
  - Adjusted based on "volatility clusters"
  - Fatal flaw: Tightening logic worked against us.
- **Range Filter** (Scenarios 1 and 2)

  - Purpose: Detect if market was ranging or trending
  - How it worked: Compared 2-day range to 5-day range
  - Logic: If recent range < 70% of 5-day range, market is "ranging"
  - Result: No clear correlation with performance
- **Trend Filter** (Scenarios 1, 3, 4)

  - Purpose: Only trade in direction of trend
  - How it worked: Required Close > SMA20 > SMA50 for uptrend
  - Success: This was one of the few filters that actually helped
- **Early Partial Exit** (Scenarios 1 and 3)

  - Purpose: Take partial profits before full target
  - How it worked: Exit 40% of position at 50 ticks profit
  - Benefit: Locked in some gains while letting rest run to target
- **Cycle Optimization** (All scenarios)

  - Theory: Markets have 3-day momentum cycles
  - Purpose: Adjust position size based on 3-day trading cycles
  - How it worked:

    - Day 1: 5 contracts
    - Day 2: 8 contracts
    - Day 3: 10 contracts
    - Reset period: 5 contracts
  - Result: The 3-day cycle theory doesn't hold consistently even for top performers. So the 3-day cycle pattern was real in Strategy 44's data, but didn't translate to Strategy 94. This perfectly illustrates why continuous validation with new data is so important.
- **Time Exit** (Default FALSE)

  - Purpose: Exit trades after X minutes regardless of profit/loss
  - Parameters: TimeExitMinutes (21), ScaleOutPercentage (50%)
  - Logic: Don't let trades linger too long
  - Result: For whatever reason this was defaulted to False. But according to the most recent data, trade duration reveals the REAL Pattern:

    - **0-5 minutes: 3,260 trades, +$407,710 profit ($125 average)**
    - 5-10 minutes: 379 trades, -$4,390 profit
    - 10-20 minutes: 325 trades, -$800 profit
    - 20-30 minutes: 162 trades, -$53,695 profit
    - 30-60 minutes: 112 trades, -$112,255 profit
    - 60+ minutes: 285 trades, -$354,745 profit (-$1,245 average)
  - **94v2 is essentially a momentum scalper disguised as a swing trader**. When signals work, they work FAST:

    - 37% hit profit in under 30 second
    - 49% hit profit in under 1 minute
    - 75% hit profit in under 5 minutes
  - Key Insight: Trades that exit within 5 minutes are highly profitable, while trades lasting over 30 minutes are a disaster. This suggests a time exit at 5-10 minutes might actually improve performance. **I’ll be enabling this filter for Scenario 5. I also want to see how Scenario 5 performs with Cycle Optimization disabled and will call this Scenario 6.** Both scenarios are included in Strategy 94v3.

Here’s a comparison of each scenario:

![](images/fc13b23b-209c-4d6c-aff5-e507a9f294fd_1744x1365.png)

- **Scenario 5:** Combines Scenario 3's successful features with aggressive 5-minute time exits and full position exits (100% scale out). Uses cycle-based position sizing (5→8→10 contracts).
- **Scenario 6:** Identical to Scenario 5, but with cycle optimization disabled, meaning it uses a fixed position size of 5 contracts regardless of trading day patterns. Good for more consistent risk management.
- Both Scenarios 5 & 6 use **Calculate.OnEachTick** for real-time exit monitoring

Scenario 5 & 6 Advantages:

- Captures 71.7% of winning trades that hit profit within 5 minutes
- Avoids the average 98-minute drawdown period of losing trades
- OnEachTick calculation ensures precise time-based exits
- Combines proven filters from Scenario 3 with time exit
- 100% position exit maximizes quick profit capture

Creating a new scenario is one thing, but what if we use the data obtained by these strategies to build a completely new strategy? That’s Strategy 102 and I’ll share it with you in the next week or so. It reduces from 12 to 3 proven entry signals, eliminates redundant filters, and is focused on measurable edge periods. It also employs a multi-factor position sizing model based on: trade quality, day of week, performance, volatility and time of day. I look forward to sharing it with you. Meanwhile, both Strategy 94v3 and Strategy 102 will be tracked in the Q3 Incubator. See below for 94v3 download.

Look for the Q3 Portfolio release later this week. It’s the best portfolio yet.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/strategy-94v3__1tgX9nrgsA0HYkOc--W4YxzYkAsDjcJxC/Strategy%2094v3.zip "source: https://drive.google.com/file/d/1tgX9nrgsA0HYkOc--W4YxzYkAsDjcJxC/view?usp=sharing") to download Strategy94v3

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
