---
title: 'Using Machine Learning To Accelerate Trading Strategy Discovery '
subtitle: The Hunt For Alpha & The Q2 Incubator
date: '2025-03-02'
updated: '2025-04-12'
url: https://automatedtradingstrategies.substack.com/p/using-machine-learning-to-accelerate
slug: using-machine-learning-to-accelerate
post_id: 157407378
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 2227
comments: 4
reactions: 4
description: The Hunt For Alpha & The Q2 Incubator
cover_image: images/ef16073f-98c0-4976-8a53-ca65bf207294_1550x1074.png
downloads:
- file: downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/Q2 2025 Incubator.xlsx
  source: https://docs.google.com/spreadsheets/d/16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/edit?gid=656146786#gid=656146786
---

# Using Machine Learning To Accelerate Trading Strategy Discovery 

*The Hunt For Alpha & The Q2 Incubator*

> [Original post](https://automatedtradingstrategies.substack.com/p/using-machine-learning-to-accelerate) · 2025-03-02 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

I know we’ve had an influx of new subscribers over the last month. So as a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

The Nobel Prize in Chemistry was divided in 2024: one half was awarded to David Baker "for computational protein design"; the other half jointly to Demis Hassabis and John Jumper "for protein structure prediction".

Demis Hassabis is also Google Deepmind’s CEO, and he gave a fascinating lecture in acceptance of the award. The title of the lecture: "[Accelerating scientific discovery with AI](https://www.youtube.com/watch?v=YtPaZsasmNA)".

This is the slide that caught my eye.

![](images/738d7e0c-9c3c-4ed9-bdf1-fb0c1b1e188f_788x659.png)

This slide is showing three criteria that make a problem well-suited for AI:

- **Massive combinatorial search space**
- **Clear objective function (metric) to optimize**
- **Either lots of data and/or an accurate and efficient simulator**

While hardly as noble as computational protein design or protein structure prediction, the requirements map directly onto automated/algorithmic trading: lots of possibilities to explore, a clear objective (returns), and abundant data.

Financial markets present a huge range of possible trades. AI systems can sift through countless permutations—across various instruments, time frames, and economic conditions. Likewise, traders typically have a very clear objective—maximize returns, minimize losses. This provides an explicit signal that an AI can optimize against. And we have so much data it’s hard to find a file format that can handle it all.

The simulator part is a work-in-process, however. I’m currently testing the use of machine learning models to develop strategies based on **simulated** market data and then verifying the answer with actual data, which triggers an adjustment to the simulation. The idea was inspired by Grok 3, which used simulated data to train on, and actual data to verify against.

So the good news is that our hunt is a natural application for AI methods. The challenge is in the application.

> “But *your weakness is not your technique*.”
>
> Morpheus, From ‘The Matrix’

### Applying ML To The Strategy Creation, Selection & Improvement Process

At the beginning of 2024 I started my first Live Test. I hope to conduct another, but this year I wanted to devote more time to studying the application of ML to trading. I believe it has the ability to take our hunt to new heights.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Let’s use Strategy 83c as an example for how we can next-level the strategy creation process with ML. As a quick side-note, Strategy 83c is NOT published with the ATS subscription. It was emailed out to subscribers on 2/28 (*subscribers, please let me know if you did not receive it*). It has become one of the best performing strategies in the Q1 Forward Test and I’m looking forward to running additional variations of it in Q2.

**Strategy 83c’s rare success is due to the** ***process*** **in which it was created and its use of asymmetric exit signals.** The entry/exit signals for Strategy 83c aren’t random. They were the best performing entry and exit stats in the forward test based on MAE, MFE and ETD statistics.

Before I get into how I’m going to use ML to duplicate and improve this process I want to take a moment to review the metrics:

- **Maximum Favorable Excursion (MFE)** measures how far a trade moved in your favor before closing. This is an entry stat. A large MFE indicates significant profit potential. Think of **MFE** as the magnificent Bahama Nuthatch you discovered while walking in the forest—the ultimate prize that makes your expedition worthwhile. The rarer the bird (higher MFE), the more rewarding your journey.

  ![](images/ef16073f-98c0-4976-8a53-ca65bf207294_1550x1074.png)

  *Photo source: [Audubon](https://www.audubon.org/news/the-bahama-nuthatch-thought-be-lost-hurricanes-not-extinct-yet), https://rarest.org/animals/birds, **The Bahama Nuthatch is considered one of the rarest birds in the world as none have been seen since 2018.***
- Maximum Adverse Excursion (MAE) shows the worst drawdown experienced during a trade. This is an entry stat. A small MAE suggests your entry timing is effective and risk is well-controlled. **MAE** represents the treacherous swamp you had to cross immediately after starting out on your journey—where you nearly lost your supplies and had to fight off alligators. This is the dangerous territory that threatened your expedition **from the beginning**.
- Excursion-to-Drawdown (ETD) quantifies the retracement from the MFE. This is an exit stat. A small ETD indicates you're capturing most of the available move and exiting efficiently. **ETD** is like the rockslide that’s blocking your direct path back after discovering the Bahama Nuthatch. Instead of returning with a picture of your bird directly, you had to navigate around steep cliffs and dense underbrush. You almost lost your camera! The more dense the underbrush, the higher the ETD.

The ideal scenario combines a small MAE and ETD with a large MFE. To evaluate trade efficiency at a glance, the ratio MFE/(MAE+ETD) is also an objective function—the higher the value, the more efficiently your strategy captures available market moves while minimizing drawdown. We want to maximize this ratio—we want to find the Bahama Nuthatch ***while*** minimizing both initial dangers and return complications.

This isn’t just theory—I’ve tested it and the process works (read: 83c). That is, using these metrics as a way to *Frankenstein* a strategy together is highly effective.

In addition to using ML to help optimize returns based on MFE/(MAE+ETD), what else can ML help us with? Here are a few examples:

- **Clustering Analysis for Market Regime Detection:** I’d collect MFE, MAE, and ETD data across all trades, then apply unsupervised machine learning to identify distinct clusters. Each cluster likely represents different market regimes (trending, ranging, volatile). By analyzing when the efficiency ratio (MFE/(MAE+ETD)) performs best, we can develop regime-specific entry and exit rules.
- **Dynamic Time-Based Exit Optimization:** Rather than using fixed take-profit levels, I'd analyze the time-series pattern of how MFE develops relative to ETD. This could reveal optimal holding periods for specific setups. For example, if data shows that after reaching 70% of historical MFE, the ETD typically begins to grow rapidly, I'd program exits that trigger at that specific threshold.
- **Trade Sequencing Algorithm:** Many traders miss that trade statistics have sequential patterns. I'd analyze if positive MFE/(MAE+ETD) ratios tend to cluster or distribute evenly. If they cluster (suggesting momentum), I could program rules to increase size after wins with good metrics and reduce size after sub-optimal trades.

### The Q2 Forward Test Vs. The Q2 Incubator

What next? ML requires data. The current Forward Test is only running 7 strategies on 19 variations. I need more data. That’s where the Q2 Incubator Portfolio comes in. It is currently running 70 variations of ATS strategies.

#### Incubator Rollout Timeline

The Q2 Incubator Portfolio will run strategies 1 through 50. This does not include strategies with embedded contracts. Here's the planned rollout:

- Q2 2025: Strategies 1-50 (current incubator portfolio)
- Q3 2025: Strategies 51-91 will be run in a separate portfolio
- Q4 2025: Embedded strategies.

![](images/c54ae54c-8f77-43d4-8543-03a3cdb54a79_1750x834.png)

This comprehensive testing across the entire strategy library will provide invaluable data for ML models.

To be clear, the goal of the Forward Test is to create a viable portfolio of strategies that we can trade live. This is where I will apply ML to improve strategy selection, position size and portfolio strategy. The goal of the Incubator is to identify the best strategies to add to the Forward Test AND to collect data that ML can use to re-engineer/improve current strategies.

In addition to optimizing on MFE/(MAE+ETD), I’ve created a system that can do many things with this data including:

- **Linear and Non-linear Pattern Recognition:** I use ML algorithms to detect subtle patterns across multiple timeframes and instruments simultaneously.
- **Event-Based Pattern Recognition:** ML can identify how strategies perform around specific economic events like FOMC announcements, employment reports, or earnings seasons, revealing non-linear relationships that might not be obvious through traditional analysis. By analyzing when strategies tend to perform well or poorly, ML helps identify optimal trading windows and avoid periods of likely drawdowns.
- **Cyclical Behavior Analysis:** I use ML to help detect if certain strategies follow cyclical patterns (such as three weeks up followed by three weeks down) or seasonal tendencies that could be exploited.
- **Portfolio Construction Insights:** By analyzing the correlation between different strategies, ML can help us to identify which strategies complement each other, which have negative correlation (providing hedging benefits), and which can be effectively stacked for enhanced returns.

The most novel approach would be combining these methods into an adaptive system that continuously re-iterates based on recent trade performance metrics.

### The Strategy Optimization Process

The centerpiece of this approach is a systematic process that applies ML techniques to the development process. This is a four-step process that creates a continuous improvement cycle:

- Forward Testing: We begin with minute-based timeframes (most are 30+ minutes for accuracy) across multiple instruments to gather real-world performance data.
- Data Collection: We track not just P&L, but also key metrics like MAE, MFE, and ETD to understand the nuances of strategy behavior.
- ML Pattern Recognition: This is where AI truly shines—identifying complex patterns in strategy performance that would be impossible to detect manually.
- Strategy Optimization: We refine parameters, adjust timing, and implement filters based on ML insights to carve out gross loss and enhance performance.

The magic happens when this becomes a continuous cycle, with each iteration improving strategy performance.

![](images/1769b4c0-0d09-4740-940d-81929911cdbd_1652x1550.png)

This approach isn't about predicting if the S&P 500 will go up tomorrow; it's about identifying when Strategy 3 historically generates positive cash flow and when it doesn't.

## Analysis of Top Strategy By Net Income

Q2 doesn’t officially start for another two weeks, but I’ve been running the Incubator for the last two weeks to work out any issues. Even though this is a short period of time, I’d like to share a few early performance highlights with you. The best performing strategy is Strategy 3:

#### SimStrategy3 ($44,955)

**Performance Highlights:**

- Trades: 23
- Win Rate: 43.48%
- Profit Factor: 4.70
- Win/Loss Ratio: 6.11 (Avg Win: $5,711.50 vs Avg Loss: $935.38)
- Largest Win: $18,025.00
- Largest Loss: $2,090.00

**Key Strengths:**

- Exceptional profit factor (4.70) despite moderate win rate
- Very large win/loss ratio (6.11) indicates excellent reward/risk profile
- Winning trades tolerate higher drawdowns (MAE) than losing trades
- Concentrated in NQ 03-25 (Nasdaq futures)

**Time-Based Patterns:**

- Strongest during Hour 8: +$45,830.00 (66.67% win rate)

**Strategy Characteristics:**

- Most profitable entry: "Sell short" (+$29,475.00, 50% win rate)
- Most profitable exit: "Close" (+$14,835.00, 100% win rate)
- Average trade duration: 497.58 minutes (8.3 hours)

This strategy's exceptional performance comes from its ability to capture large moves (high average win) while maintaining relatively small losses, despite tolerating significant adverse excursions on winning trades.

**ML Enhancement Opportunities:**

- Develop a way to predict when large adverse excursions are likely to resolve favorably
- Use ML to filter out poor-performing time periods (Hours 0, 5, 9)
- Optimize entry timing to reduce initial adverse excursions

### Observed ML Patterns Across The Incubator

- Among profitable strategies, two distinct MAE patterns are emerging:

  - **Pattern 1 (SimStrategy3, SimStrategy11, SimStrategy47):** Higher MAE on winning trades than losing trades. These strategies allow trades to experience significant drawdowns before ultimately becoming profitable, suggesting they correctly identify strong directional moves that often retrace before continuing.
  - **Pattern 2 (SimStrategy49, SimWyckoff):** Lower MAE on winning trades than losing trades. These strategies have better entry timing and tighter risk control, with winning trades showing immediate positive movement.

- **Hour 8 (8:00 AM)** shows consistently strong performance across multiple strategies

- **Most profitable strategies specialize in specific instruments:**

  - SimStrategy3: NQ 03-25 (Nasdaq)
  - SimStrategy49: ZB 03-25 (Treasury Bonds)
  - SimStrategy47: CL 04-25 (Crude Oil)
  - SimStrategy11: GC 04-25 (Gold)

- The strategies show wide variation in average trade duration which can be used to determine position sizing for portfolio management. Strategies with a shorter trade duration also have less risk and should be allocated more capital. Likewise, strategies with a long trade duration should be allocated less capital.

  - SimWyckoff: 6.38 minutes
  - SimStrategy47: 14.69 minutes
  - SimStrategy3: 497.58 minutes (8.3 hours)
  - SimStrategy11: 1,338.96 minutes (22.3 hours)

Imagine what patterns we’ll be able to identify at the end of 2025? This is a large project, but I think it’s the obvious next step.

What else is in the pipeline:

- trading psychology hacks
- agentic workflows/frameworks for traders
- machine learning strategies
- funded trader evaluation strategies
- high win rate/scalping development
- time series optimization

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below.

---

### Click [here](../../../downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/Q2%202025%20Incubator.xlsx "source: https://docs.google.com/spreadsheets/d/16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/edit?gid=656146786#gid=656146786") for the Q2 2025 Incubator

---

💬 [4 comments](comments.md)
