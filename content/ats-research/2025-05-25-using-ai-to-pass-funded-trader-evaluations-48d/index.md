---
title: 'Using AI To Beat Funded Trader Games: Part 3'
subtitle: '"Knowing is not enough; we must apply. Willing is not enough; we must do." -Bruce Lee'
date: '2025-05-25'
updated: '2025-06-01'
url: https://automatedtradingstrategies.substack.com/p/using-ai-to-pass-funded-trader-evaluations-48d
slug: using-ai-to-pass-funded-trader-evaluations-48d
post_id: 164385032
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- funded-trader evaluation
- Live Test
- prop firms
- Top Step Trader
wordcount: 1473
comments: 1
reactions: 2
description: Knowing is not enough; we must apply. Willing is not enough; we must do. -Bruce Lee
cover_image: images/ec104be2-52bf-495c-a074-d0c00770f7ef_1536x1024.png
downloads:
- file: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/AI Created Strategies (Grok, Manus, OpenAI3,4).zip
  source: https://drive.google.com/file/d/1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/view?usp=sharing
- file: downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/Claude.zip
  source: https://drive.google.com/file/d/1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/view?usp=sharing
---

# Using AI To Beat Funded Trader Games: Part 3

*"Knowing is not enough; we must apply. Willing is not enough; we must do." -Bruce Lee*

> [Original post](https://automatedtradingstrategies.substack.com/p/using-ai-to-pass-funded-trader-evaluations-48d) · 2025-05-25 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

In the evolving landscape of automated trading, Large Language Models (LLMs) are increasingly used to generate trading strategies. This analysis examines five LLM-created strategies designed specifically to pass a prop firm evaluation.

For those just joining us, a proprietary ("prop") trading firm trades its own capital, not client funds. Traditional firms hire salaried traders; modern "remote" firms allocate capital to independent traders and split the profits instead.

My approach: I interviewed five leading AI systems (Claude.ai, Manus, Grok3, OpenAI3, and OpenAI4.5) using the prompting techniques described in [Part 1](../2025-05-03-using-ai-to-pass-funded-trader-evaluations/index.md). Each AI developed a strategy tailored to specific prop firm parameters. The code revealed risk management features I hadn't considered before. One in particular is my **new favorite** “go to” for systems in general. It has the ability to give any strategy a mathematical edge and is perhaps the slickest bit of risk management code I’ve ever seen. When I show you how it works, you’ll be shocked at the simplicity.

#### Performance Results

Last week I published [Part 2](../2025-05-18-using-ai-to-pass-funded-trader-evaluations-628/index.md) of this series, which provides preliminary performance stats for all five LLM created strategies. This is where we are as of today:

![](images/e172daaa-3d96-4724-812f-2462d66c52d0_2076x366.png)

*Grok, Manus, OpenAI03 and OpenAI04MINI were shared in Part 2. Claude is available for download below.*

Week-over-week, Claude took a bit of a hit, but continues to be profitable. Grok 3 improved, and Manus pulled a Biggie Smalls (*went from negative to positive*).

**Key Finding**: Even though all strategies backtested well, real-world testing revealed that only three of the five strategies (Claude37, GROK3 and Manus) achieved profitability, with Claude demonstrating superior performance. This outcome strongly correlates with risk management implementations. It is also important to note that the issue may be in trade mechanics rather than strategy logic, especially for OpenAI03. If anyone figures out what the issue is, let me know and I’ll comp you a free month.

**Where to from here…**

The biggest issue with all of these strategies is risk management. Critical risk management gaps exist across strategies:

- Only Claude explicitly monitors the consistency target requirement.
- Most strategies implement daily loss limits, but fail to properly track the trailing Maximum Loss Limit, which is calculated from end-of-day account balance highs.
- Several strategies use fixed contract sizes without consideration of account growth or position size limits.

The goal is to create a master strategy that is both profitable and remains within the risk parameters of the prop firm. Each LLM used a different mathematical framework to balance risk and reward. So far Claude and Grok are the standout strategies, so let’s start by looking at what makes both models so special.

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### **Success Factors**: Claude Vs. Grok

The strategy created by Claude has several success factors:

1. **Dynamic Position Sizing**: Unlike the others, Claude calculates position size based on actual trade risk (entry-to-stop distance) rather than using fixed contracts. This ensures consistent dollar risk per trade regardless of market volatility.
2. **Conservative Consistency Management**: The 40% daily profit target provides a crucial safety buffer, preventing the profit target increases that plague less sophisticated strategies.
3. **Adaptive Risk Scaling**: The strategy scales position size based on account growth, allowing compounding while maintaining risk control—a feature completely missing in the unprofitable strategies.
4. **Multi-Timeframe Validation**: Claude requires multiple confirming signals (EMA alignment, RSI, VWAP, volume) before entry, reducing false signals that destroyed the other strategies.

While Claude has many success factors, Grok’s claim to fame is based on a singular feature, but it’s a doozy. It is perhaps the **most valuable discovery to come out of this experiment** so far. Grok’s risk reward system is so simple and yet extremely slick. It takes all the guess work out and can be applied to any strategy for a mathematical edge.

**How GROK's Risk-Reward Works:**

- **Risk Per Trade**: Adjustable from 8 points ($160) to 20 points ($400) or whatever you prefer
- **Reward Ratio**: Adjustable from 1.5:1 to 3:1 or higher

Let’s look at a few examples of how this risk-reward system works in practice.

- *Scenario 1:*

  - Risk: 8 points ($160 per contract)
  - Ratio: 2:1
  - Target: 16 points ($320 profit potential)
  - **Breakeven: Need 34% win rate**
- *Scenario 2:*

  - Risk: 12 points ($240 per contract)
  - Ratio: 2:1
  - Target: 24 points ($480 profit potential)
  - **Breakeven: Need 34% win rate**
- *Scenario 3:*

  - Risk: 12 points ($240 per contract)
  - Ratio: 3:1
  - Target: 36 points ($720 profit potential)
  - **Breakeven: Need only 26% win rate**

**The Magic of Ratios:** When you change GROK3's ratio from 2:1 to 3:1, here's what happens:

- **Your risk stays the same**: Still 12 points ($240)
- **Each winner pays more**: $720 instead of $480
- **You need fewer winners**: Only 26% win rate vs 34%
- **You need fewer winners**: Only 26% win rate vs 34%
- **You need fewer winners**: Only 26% win rate vs 34%

Oops, I got stuck on that last point because it’s so important. The higher the ratio, the lower your win rate can be.

**Trade-off**: Targets are harder to reach, requiring a tight entry command with a high MFE.

#### What if we combined Claude's entry logic with GROK's risk management?

How this hybrid approach would work:

1. Use Claude's entry signals (EMA alignment, RSI, VWAP, volume confirmation)
2. Replace Claude's risk calculation with GROK's risk/reward system.

That’s exactly what I did and it created Strategy 101. I’ll be adding it to the Incubator this week and look forward to sharing results with you in the coming weeks. Here’s a look at backtest results for the last year.

![](images/baf80cf3-1603-4d4e-a1ba-122b0716aa85_2838x1622.png)

*NQ, 1 yr, 5 contracts*

We’ve got 148 trades over a time period of one year. Notice the amazing trade stats (MAE, ETD, MFE). All point to efficient entry ***and*** exit commands.

I will share Strategy 101 with you once I get some forward test data to confirm performance. Meanwhile, see below for downloads from all five LLM-generated strategies.

#### Conclusion

This real-world testing of LLM-generated strategies provides proof that risk management directly correlates with profitability. While LLMs demonstrate impressive understanding of basic risk management principles and Topstep's requirements, the performance results reveal they struggle with:

- **Integration complexity**: Combining multiple risk management layers coherently (Manus failure)
- **Real-world execution**: Handling market stress and unexpected scenarios (OpenAI03 issues)
- **Strategy logic validation**: Ensuring fundamental approach makes sense (OpenAI04 gaps)
- **Simplicity vs. sophistication balance**: Finding the sweet spot between comprehensive and executable

**The Bottom Line**: LLM-generated strategies can provide excellent foundational frameworks, but the performance data proves that well-integrated risk management is the primary determinant of success. Claude's victory stems from superior entry logic. Grok’s second place victory stems from its superior risk management logic. Both models were able to create profitable systems.

For traders considering LLM-generated strategies, the lesson is clear: evaluate the risk management framework first, strategy logic second. The most elegant entry signals are worthless without proper position sizing, stop placement, and capital preservation protocols.

---

#### What’s next

The end goal: a master strategy that combines the strongest elements from each strategy/approach.

- See below for downloads of OpenAI 03, OpenAI 04 mini, Manus & Grok 3. I’ve also added Claude.
- See below for settings for both Claude and Grok. If you would like to see screenshots of other strategy settings, please let me know.
- In Part 4 we’ll review the performance of Claude, Grok and Strategy 101. I’ll also give you an update on a few other strategies introduced in Part 2 that fit the profile of an “evaluation” strategy (Strategies 98, 99, 100).
- Parts 5, 6, 7 and 8 will share full code for Strategies 98, 99, 100, and 101 respectively.
- These guidelines are subject to change.

As always, your questions and insights are welcome.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/AI%20Created%20Strategies%20%28Grok%2C%20Manus%2C%20OpenAI3%2C4%29.zip "source: https://drive.google.com/file/d/1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/view?usp=sharing") to download OpenAI 03, OpenAI 04 mini, Manus & Grok 3 for NT8

### Click [here](../../../downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/Claude.zip "source: https://drive.google.com/file/d/1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/view?usp=sharing") to download Claude

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

#### **Settings for Grok 3**

![](images/f5b6745c-0347-4493-8621-e6d3aa691557_1858x2046.gif)

### **Settings for Claude**

![](images/1545a8f4-aeb0-45df-957c-0e48f91bbc30_1844x2055.png)

---

💬 [1 comment](comments.md)
