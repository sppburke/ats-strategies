---
title: 'AI and Agentic Workflows in Algorithmic Trading Systems: The Evolution of Alpha (Part 3)'
subtitle: 'From Rigid Rules to Agentic Alpha: Thinking Like AI'
date: '2025-02-04'
updated: '2025-02-06'
url: https://automatedtradingstrategies.substack.com/p/ai-and-agentic-workflows-in-algorithmic-ddf
slug: ai-and-agentic-workflows-in-algorithmic-ddf
post_id: 156320513
type: podcast
section: Podcast
audience: only_paid
entitlement: full
tags:
- podcast
- ai agents
wordcount: 1002
comments: 2
reactions: 6
description: 'From Rigid Rules to Agentic Alpha: Thinking Like AI'
cover_image: images/transcoded-1738705925.png
---

# AI and Agentic Workflows in Algorithmic Trading Systems: The Evolution of Alpha (Part 3)

*From Rigid Rules to Agentic Alpha: Thinking Like AI*

> [Original post](https://automatedtradingstrategies.substack.com/p/ai-and-agentic-workflows-in-algorithmic-ddf) · 2025-02-04 · Podcast · paid subscribers

**🎧 Audio:** [LLMs as Reasoning Agents in Algorithmic Trading.wav (21:32)](media/llms-as-reasoning-agents-in-algorithmic-trading.mp3) · [transcript](media/908de739-d668-4b74-8632-e0eefabd9427.transcript.md)

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. If you do trade live, **be prepared to lose your entire account.** This is for educational purposes only. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

### To Trade, Or Not To Trade—That Is No Longer The Question

Trading is evolving at a rapid pace and it’s doing so with the help of AI. We’re no longer using simple “if / then” statements to automate a command structure. Now we have the ability to transform a simple crossover strategy into something that can also add market context and machine precision. To trade, or not to trade—***that is no longer the question***. Markets aren't rigid. They flow, they adapt, they surprise us.

That's where our journey into agentic workflows begins. We're moving from the world of strict binary decisions into a realm where our strategies can think, adapt, and even explain themselves.

In [Part 1](../2025-01-24-ai-and-agentic-frameworks-in-algorithmic/index.md) and [Part 2](../2025-01-29-ai-and-agentic-workflows-in-algorithmic/index.md) of this series, we explored how AI agents are proving to be a democratizing force—giving a single person the ability to have a team of analysts. We also looked at some example workflows. Today, we’re going to get personal. We’re going to see how we might be able to apply AI agents and agentic workflows to ATS strategies. In particular,

- What is the best way to use machine learning (ML) in the command structure workflow?
- What is the best use of LLMs and generative AI in the command structure workflow?
- What about a hybrid approach?

Before you listen to Part 3 of the Podcast, I want to give a quick primer using ATS Strategy 1 as an example.

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

## Strategy 1: The Evolution of Alpha

[Strategy 1](../../strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md) was the first strategy to be published on ATS on Jan 14, 2021. Given the [performance milestone](../../the-mudder-report/2025-01-11-we-found-some-champions-whats-next/index.md) reached in 2024, it seems only fitting that we revisit it now.

Strategy 1 is a simple strategy that uses the Linear Regression Indicator (LinReg) and the Volume Weighted Moving Average (VWMA).

- **Enter Long** - When LinReg crosses above VWMA.
- **Enter Short** - When LinReg crosses below VWMA.

Admittedly, Strategy 1 is simple, but it gives us: a solid foundation, a slight edge, and a nice sample size of trade opportunities to work with.

Here’s what the workflow for Strategy 1 looks like now:

![](images/96e74b22-ce85-45b2-b2a8-472377799d2e_682x946.png)

- **Signal:** "LinReg crossed VWMA? Send it!"
- **Decision Making:** Pure if/then, no questions asked
- **Risk Management:** As basic as a broker's weekend wardrobe

What happens if we add ML? ML takes our crossover and turns it into a **probability playground.** Here’s how the workflow might look if we add ML:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/91052cab-0e88-406f-9b24-1c09c9817752_514x884.png)

- Signal: Not just "crossed" but "crossed with 87% confidence"
- Decision Making: Threshold-based, but quantitative.
- Risk Management: **Dynamic**

And what does the workflow look like if we use LLM logic instead of ML?

This is where it gets interesting.

LLMs don't just see crosses—they see **context; they make connections**. It's like having a veteran trader whispering in your ear, minus the alcohol breath.

![](images/31407bce-125b-4834-8f9a-e65bf815c369_570x606.png)

- Signal: "LinReg crossed VWMA during low volatility while JPow was speaking"
- Decision Making: Contextual analysis
- Risk Management: Narrative-aware position sizing

What happens when we cross an ML prediction model with an LLM?

"Behold! It's alive!" This is where the magic happens. ML's precision meets LLM's context awareness, wrapped in an agentic natural language bow. It's like combining your most articulate analyst, most experienced trader, and most reliable algorithm into one superhuman system.

![](images/d582bc76-aff9-49f2-97db-b75abe1aa90c_580x840.png)

- Signal: Multi-dimensional analysis that turns traditional crossovers into cave paint
- Decision Making: ML confidence scores are now enriched with market context and market awareness
- Risk Management: Adaptive and explanatory—it knows when to trade, why, and how much

Performance enhancements are across the board. The LLM can factor in market conditions (consider volatility, news, and market) before interpreting crossovers; identify additional setups *beyond simple crossovers* and then adjust the strategy based on changing market conditions. In a nutshell, the LLM can reduce false signals and increase size on top performing signals just by analyzing the broader context. It takes all the indicators and parameters we use and distills them down into a simple “reasoning” prompt that makes an assessment of the broader market and applies that assessment as a weighting mechanism to a signal.

Now, take a moment to listen to Part 3 of this podcast series. It provides a deeper overview of the potential LLMs and ML have in agentic workflows. It also provides a brief overview of the different use cases for these tools (ABM, AI Agents, ML, LLMs, NLMs, RL, DL, and generative AI) because it’s easy to get them confused—at least it was for me. Many of these methods use or overlap on the other. I was just starting to get my head around the application of machine learning methods when LLMs hit the scene.

In Part 4, we'll review and compare AI-centric trading platforms.

Stay tuned for these upcoming dates/posts:

- February 9 - Q1 Forward Test Update
- February 19 - Unveiling of the Q2 2025 Incubator Portfolio
- February 28 - Sending email to all current subscribers as of February 28 (with at least 30 days of membership) an email with: 1) Strategy 83c and 2) a link to all strategies in the Q1 2025 Forward Test.
- March 5 - Special announcement
- March 8 - Evaluation strategies
- March 11 - Last day of Q1 Forward Test
- March 16 - Q1 Forward Test Performance Review and Q2 Portfolio Strategy Selection
- March 20 - Strategy 90 Scenario Update

If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

💬 [2 comments](comments.md)
