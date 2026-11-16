---
title: 'Using AI To Develop Prop Firm Strategies: Part 4 '
subtitle: Claude is up $25K.
date: '2025-06-08'
updated: '2026-05-12'
url: https://automatedtradingstrategies.substack.com/p/using-ai-to-develop-prop-firm-strategies-86f
slug: using-ai-to-develop-prop-firm-strategies-86f
post_id: 165484501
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
strategies:
- '101'
wordcount: 1742
comments: 0
reactions: 5
description: Claude is up $25K.
cover_image: images/c22bd874-8f2d-4b2d-a744-415c70ad81bb_320x214.gif
downloads:
- file: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/AI Created Strategies (Grok, Manus, OpenAI3,4).zip
  source: https://drive.google.com/file/d/1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/view?usp=sharing
- file: downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/Claude.zip
  source: https://drive.google.com/file/d/1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/view?usp=sharing
- file: downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/Strategy 101.zip
  source: https://drive.google.com/file/d/1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/view?usp=sharing
---

# Using AI To Develop Prop Firm Strategies: Part 4 

*Claude is up $25K.*

> [Original post](https://automatedtradingstrategies.substack.com/p/using-ai-to-develop-prop-firm-strategies-86f) · 2025-06-08 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

One of my favorite Star Trek Next Generation episodes is "Darmok". This episode is known for featuring a unique alien species, the Tamarians, who communicate through allegories and metaphors based on their cultural mythology. The episode "Darmok" revolves around Captain Picard's attempts to establish communication with the Tamarian captain, Dathon, who speaks in these seemingly nonsensical phrases. Examples include:

- **"Darmok and Jalad at Tanagra":** Meaning cooperation or working together.
- **"Shaka, when the walls fell":** Signifying failure.
- **"Temba, his arms wide":** Indicating a gift or offer.

All context and meaning is communicated in just a few words. Through shared experiences and the patient efforts of both captains, Picard gradually begins to decipher the Tamarian language, and the phrase "Sokath, his eyes open" comes to represent a moment of **enlightenment or a breakthrough in understanding**.

Back in [Part 1](../2025-05-03-using-ai-to-pass-funded-trader-evaluations/index.md), I argued that the real edge isn’t *using* AI, but *communicating* with it.\
Dario Amodei’s essay on interpretability suggests that we are “growing” systems we don’t yet understand, so extracting reliable output depends on **how we speak to them**.

That first post shared the five “prompt enzymes” I use every day:

- ask the model to show and review its work
- trigger domain expertise with precise language ***(ie Darmok and Jalad at Tanagra)***
- think in layers, not single dimensions
- ***build*** a decision hierarchy
- **iterate** in small, **testable** chunks

And I’m going to add a 6th one that was inferred, but never said outright—use other LLMs to validate. In other words, I used Claude to help write the code for most strategies. I used Gemini to check that code.

The process seeded five *supposedly* prop-firm-ready strategies—one each from Claude, Manus, Grok 3, OpenAI 3 and OpenAI 4.

[Part 2](../2025-05-18-using-ai-to-pass-funded-trader-evaluations-628/index.md) walked through the *why* of prop evaluations, crowned **Topstep** the cleanest battlefield, and published the first forward-test stats. Claude37 and Grok 3 sprang out front; Manus and the two OpenAI variants wobbled.

[Part 3](../2025-05-25-using-ai-to-pass-funded-trader-evaluations-48d/index.md) dug into *why* Claude and Grok survived. Claude’s edge came from multi-timeframe confirmation and dynamic sizing; Grok’s from an elegantly simple risk-reward module.

Each LLM used a different mathematical framework to balance risk and reward. So far Claude and Grok are the standout strategies, so let’s start by looking at how each strategy is doing today. Here’s a quick overview:

![](images/cf6bce00-d55c-4cf4-949e-8617b1ec6490_1537x240.png)

*OpenAI3 did not perform. Gemini failed to compile.*

Claude still wears the cape, **up $25 ,415** since April 22 on 436 trades. Max MAE is high. **Manus,** the quiet assassin—low count, steady dollars, **pain in check—**outflanked GROK, up **$5 ,025**. Manus’ worst sting is less than $3K and average MAE is $1 ,048, which makes it the only truly viable strategy to use with an evaluation. **GROK3 (aka Shaka, when the walls fell) is coming in flat to positive at** **$275**, but I believe GROK’s issue is in the implementation, not the logic.

Claude nails profit, but still breaks the trailing drawdown by ~$4K. Manus ticks every box *except* the “five active days” rule. The biggest issue with all of these strategies is risk management. Critical risk management gaps include:

- Only Claude explicitly monitors the consistency target requirement.
- Most strategies implement daily loss limits, but fail to properly track the trailing Maximum Loss Limit, which is calculated from end-of-day account balance highs.
- Several strategies use fixed contract sizes without consideration of account growth or position size limits.

**Enter hybrid approach:**

1. Use Claude's entry signals
2. Replace Claude's risk calculation with GROK's risk/reward system (a mathematics lesson disguised as two lines of code).

That’s exactly what I did in Part 3 and it created Strategy 101. Here’s another look at those backtest results for quick reference:

![](images/baf80cf3-1603-4d4e-a1ba-122b0716aa85_2838x1622.png)

I've included this as Strategy 101 for download below. It's fickle—when I ran it in the forward test last week, the trades were poor. I'll be testing it again this week. In the meantime, I've decided to release it early. I welcome your forward test results on this one.

#### ATS Strategies That Fit The Prop Firm Profile

We could end here, but I want to take it one step further. What if we combine the best of LLM-generated strategy logic with logic from [our own strategies](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md). I shared a few strategies that fit the prop firm profile in Part 3. Here’s a quick update of how those strategies are doing after last week:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/d4a3ac4a-8d0d-42a6-9075-ca71d046dbeb_1635x671.png)

*Prop firm profile —profit over $1K, MAE less than $3K*

The first thing you might notice is that certain strategies appear on the table more than once. Subscribers can scroll to the bottom of this post for the specific variation (data series, frequency) notes on each strategy. The second thing you will notice is that some strategies were started in February and others in May so you may need more than one month to complete the evaluation. I’ll walk you through an example of what that might look like in a moment. First, I want to add some dimension to these strategies by taking a closer look at cash flows.

The first strategy in the list above is [Strategy 41](../../strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md). It has the lowest Max MAE ($250) of all strategies that made over $1K, but why? If we dig deeper, we can see that this strategy also has an extremely low win rate. But, that one win was so large that the strategy is still profitable. These are the actual trades:

![](images/2e7eec9c-a3d4-46c5-adfc-3c4697ed253f_2567x1597.png)

Here’s the equity curve:

![](images/c59d08fb-4ec0-4e3d-a4fd-515b688519cb_1979x1180.png)

In poker terms, this is the guy that just plays the blinds until he gets a pair of aces. Each trade is another blind, payment for the opportunity to hit that home run. So Strategy 41’s entire strategy is a numbers game.

Conversely, we can use a strategy that has a very high win rate like Strategy 94v2 (97%).

![](images/4fb2ee93-8e02-48da-9f83-e6fc1fe5fd4c_1980x1180.png)

This is a great equity curve, but its success is based on an unlimited stop loss, which is also highly risky. Based on the max MAE in the table above, I could have placed a $3K limit on the stop loss and still achieved the same results. Suddenly this seems like a viable strategy, especially for a prop firm account.

Then there’s Strategy 82. I mentioned this strategy in the last post because it has a similar profile to 94v2 (large stop loss). Here’s the equity curve:

![](images/461d3f2f-3605-4b6f-afa7-2f4a7a56ea93_1979x1180.png)

As much as I like the way 82 looks, it has its limitations. The trade log shows **14 trades in 22 trading days** for a net profit of only **$1,435** (one **NQ** contract).\
That works out to:

- Avg daily P & L: $65
- Avg trade risk (MAE): $10
- Worst trade risk (Max MAE): $65

Like 94v2, 82 gets its good looks from an extremely loose stop loss. Based on Max MAE from the table above, however, a limit of $1K would have achieved the same results. It is possible to use this strategy to pass a trading Combine, but it will take you some time. Your best bet may be to add size or possibly additional/uncorrelated instruments.

While not the best looking equity curve, Strategy 47 might be one of the best for passing an evaluation. Here’s a look at the equity curve:

![](images/8811f5a6-bcc5-4ace-bb36-ae84d1324488_1979x1180.png)

Over a three month period, the strategy:

- made 25 trades (14 trading days)
- maintained a Net P&L of **$5,070** → **$360/day** at 1 full-size CL

So depending on your trading style you’ve got a handful of strategies that you can deploy. Now what?

Now you need to think about the approach.

#### The Approach

The riskiest part of the journey is in the beginning (Phase 1). You need to get clear on your target, set some daily goals and determine how many days it’s going to take you to reach that goal. You want to cut your goal into reachable daily targets and base your risk (contract size) on that as well. For example, if we use Strategy 47, you could approach this in three phases based on the Combine you select. Here’s an example of three possible pathways for 47 based on actual trades from the log:

![](images/fa084c1e-0919-4ff1-b6e6-28fdbf0a581b_1998x563.png)

*Daily profit estimates are 70% of the realized average to build in a cushion.*

The *fastest* plan is the 100K Combine (2 weeks of trading). The safest is the micro path (7 weeks, but low risk). The 50K route splits the difference at 3 weeks.

#### Next Steps

One thing I haven’t talked about is start time. In the same way that a person can make it to Wimbledon on an extraordinary serve and awful net game; entering a strategy at precisely the right moment can shield you from ever going below your starting account value. In Part 5, we’ll talk about how to determine the best start time and get an update on how these strategies are performing. We’ll see how all evaluation strategies are performing and I’ll unveil strategy 100. In Part 6, I’ll create a strategy based on the best features of all evaluation strategies. In Part 7, we’ll decide on which strategies to run in our live test and in Parts 8, 9 and 10 we’ll follow-up on how all of these strategies are running in actual Combines.

At the end of this series, I think we’ll have a very good answer to the original question: **Will any ATS strategies pass a funded trader evaluation?**

---

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/AI%20Created%20Strategies%20%28Grok%2C%20Manus%2C%20OpenAI3%2C4%29.zip "source: https://drive.google.com/file/d/1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/view?usp=sharing") to download OpenAI 03, OpenAI 04 mini, Manus & Grok 3 for NT8

### Click [here](../../../downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/Claude.zip "source: https://drive.google.com/file/d/1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/view?usp=sharing") to download Claude

### Click [here](../../../downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/Strategy%20101.zip "source: https://drive.google.com/file/d/1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/view?usp=sharing") to download Strategy 101

### Click [here](../../strategy-descriptions/2026-05-12-strategy-101v2-using-ai-to-develop/index.md) for an updated version of Strategy 101.

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
