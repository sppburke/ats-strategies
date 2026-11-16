---
title: Where We Have Been and Where We Are Going
subtitle: Q2 Is Here. Here Is What's Coming
date: '2026-04-02'
updated: '2026-04-02'
url: https://automatedtradingstrategies.substack.com/p/where-we-have-been-and-where-we-are
slug: where-we-have-been-and-where-we-are
post_id: 192937865
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1484
comments: 0
reactions: 1
description: Q2 Is Here. Here Is What's Coming
cover_image: images/ddd4711b-f25f-482c-aff8-03d874ba2550_720x405.gif
---

# Where We Have Been and Where We Are Going

*Q2 Is Here. Here Is What's Coming*

> [Original post](https://automatedtradingstrategies.substack.com/p/where-we-have-been-and-where-we-are) · 2026-04-02 · ATS Research · paid subscribers

![](images/ddd4711b-f25f-482c-aff8-03d874ba2550_720x405.gif)

Hellooooo ATS,

I wanted to take a moment at the start of Q2 to do two things. First, to say thank you. Second, to tell you where this is going.

**Where we have been.**

The last five months have been the most productive stretch in the history of this publication. If you have been here for all of it, you know. If you joined recently, here’s a quick overview of some of my favorite publications since November:

- [Long Watts](../../newsletter/2025-11-21-long-watts-my-favorite-trade-set/index.md): the macro case for commodity trades heading into 2026. AI data centers are rewiring energy markets. That thesis has been playing out.
- [The Dog](../../newsletter/2025-09-27-automated-trading-strategy-103-the/index.md) and [The Cat](../../newsletter/2025-11-24-automated-trading-strategy-105-the/index.md): Two strategies designed to teach trading concepts first and generate returns second. The Dog teaches where to trade. The Cat teaches when. I run both concurrently and they remain two of my favorites.
- [Strategy 106 (The Barbell)](../../newsletter/2025-12-01-betting-on-the-paradox-automated/index.md): a dual-pod system born from a search across 96,506 trades and 410 negatively correlated pairs. That post is also a deep dive into how to think about portfolio construction from first principles.
- I ranked [every portfolio filter](../2025-12-15-automated-trading-portfolio-filters/index.md) from the 2025 Forward Test and showed how filtering took the portfolio from $319K to $696K. Those findings were used to build the [Q1 2026 Menu](../2025-12-19-a-la-ats-the-q1-2026-menu/index.md).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

- Core library updates: [Strategy 77c](../../newsletter/2025-12-29-strategy-77c-update/index.md), 83c, [Strategy 2 with HMM Filtering](../../newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md) ($38K on 18 trades), [Strategy 1 Revisited with Persistent Filters](../../newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md), and [Strategy 3 Enhanced](../../strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md), the strategy that talks back, have all been updated. Strategy 3 Enhanced is not AI, but it tells you in plain English what it sees, why it is or is not trading, and what the current regime looks like. It is designed to show you how the logic is “thinking” about trading while it trades.
- [Tobacco Plant](../../strategy-descriptions/2026-01-03-introducing-tobacco-plant-an-automated/index.md): the first Automated Portfolio Manager (APM) released to subscribers.
- [Wave 1 of the APM Experiment](../../strategy-descriptions/2026-02-15-the-apm-race-46-automated-portfolio/index.md): Forty-six portfolio managers. 120,173 trades. Thirty-three days. A 13% survival rate. Discovered that between 40 and 63 percent of all trades were contamination. Fixed it. Found Maryam. Found that loss-pattern detection outperforms regime classification. Shared every failure and every lesson openly. I’ll share the final iteration of V2 with you soon.
- I built the [NinjaTrader Database Backup Tool](../../newsletter/2026-02-18-if-ninjatrader-has-ever-eaten-your-ab3/index.md) so none of us ever have to rebuild a Strategies tab from a screenshot again. If you have not installed this yet, do it before your next crash. You will thank me.
- The [Q1 Forward Test finished up $252,328](../../strategy-descriptions/2026-03-23-the-mudder-report-live-test-20-busted/index.md). The [Live Test hit $16K on one strategy](../../strategy-descriptions/2026-02-19-live-test-update-up-16k-on-one-strategy/index.md) running three micro instruments…before it crashed. A Live Test 3 is already underway.

Then in March, two things happened that I think will define the next chapter of ATS.

[The Bar Frequency Curve](../2026-03-18-the-bar-frequency-curve/index.md) answered a question I have been asking for years: why this bar frequency? The indicator maps autocorrelation across bar sizes and shows where mean reversion ends and momentum begins. Bond traders have the yield curve. Now futures traders have something too. This is my favorite indicator, and I think it has the potential to meaningfully change how we select strategies.

Then there’s [Strategy 108](../../strategy-descriptions/2026-03-27-automated-trading-strategy-108-detecting/index.md) which opened a new branch of research. The thesis: the market is a distributed computer, and a good strategy does not predict direction. It detects when price is wrong. Strategy 108 is a four-gate error detection system for NQ futures. Forward test results came in better than the backtest. Look for updates on this version shortly.

And I am just getting started…

**Where we are going.**

Here is the roadmap for Q2 and beyond. Some of this is already in motion. Some of it is on the whiteboard.

- The Bar Frequency Curve Strategy. I am building a strategy that reads the curve in real time and adapts its logic to the prevailing market regime. When autocorrelation supports momentum, the strategy trades momentum with full conviction. When the structure shifts to mean reversion, the strategy adjusts. This should be out in a month or two.
- Wave 2 continues, but there will be a reset which starts on April 7. Three versions of APM Hadiya are running live across 10 strategy slots and 8 instruments. The four research questions driving the experiment remain open: Does group-based HMM avoid the over-filtering problem? Does auto-calibration outperform fixed thresholds? Which asset group pair produces the most useful signal contrast? Does selectivity beat volume? We will have answers by late April. I also want to think the test group. A critical finding was made last week that I will share with you before Wave 2 reset.
- Wave 3. Once Wave 2 concludes, the fixes and architecture improvements get applied to additional portfolio management systems. Cross Momentum, Conformal Prediction, Entropy, and others that showed promise in Wave 1, but were running contaminated code. Wave 3 gives them a fair test on clean infrastructure.
- Deep dives on error correction. Strategy 108 used four gates. I want to explore additional error-correction mechanisms like divergences in order flow and price. The goal is not one strategy, but several concurrent mechanisms, each detecting a different class of pricing error.
- New indicators. Next up: an indicator that tracks the average pullback for any instrument at any bar frequency. If you know the average pullback, you know where to place your stop and when to enter a trend. Simple idea. Enormous practical value.
- The Enhanced Series. Strategy 3 Enhanced was the beginning. The plan is to apply the standard template across all 100+ strategies in the library. Every strategy gets the same structural filters that turned the 2025 Forward Test from $319K to $696K. This will unfold over the coming months, and each update will be published as it is completed.
- Continued weekly alerts. The three-layer scoring model is live and improving. The accuracy target is 90%.
- New strategies. I am always building. Some come from the data. Some come from ideas I cannot let go of. Some come from conversations with you. If you have a concept you want tested, send it to me. The best ideas in this publication have come from subscribers willing to ask “what if?”
- More APMs. The long-term vision is a portfolio layer where human judgment sets the thesis and automated systems execute the filtering. Hadiya was the first one that worked. She will not be the last.
- AI and Agentic Tools. I am continuously looking for ways to apply the latest agentic features available from frontier AI models: Anthropic’s Scheduled Tasks for continuously monitoring market prices; Computer Use for extracting financial data from sites without APIs. I am most excited about the use of various databases to store information rather than CSVs. A database adds a **queryable memory layer.** Instead of a snapshot that restores state, it is a database that accumulates context over time and lets you (or an agent) ask open-ended questions against it. A scheduled agent could run a query overnight and surface the finding before you open the platform. Those questions are multi-dimensioal as is the database. We can even have all APMs connected to the same database. The CSV solves persistence, but databases solve intelligence. Hadiya already remembers where she was. A database would help her understand what she has seen.

And whatever else the data tells me to build next.

If there’s time, I might get into DeFi this summer, but we’ve got a lot on our plates and I can only cover so much.

**A note on what this is.**

I am a trader, not a quant or a programmer. I come from an investment banking and sales and trading background, and I build these strategies and tools with the help of frontier AI. While perhaps naive, the hunt for the holy grail is not a marketing slogan. It is the actual project. It is what I wake up thinking about.

A common question I get asked is: can you provide strategies in other languages? I could, but it is not a priority. I understand it would bring in more subscribers, but that is not my ultimate goal. The primary goal is to find the holy grail of automated trading stratgies, not grow my subscription base. While I use subscription growth to gauge overall acceptance of my ideas, it is not

I started ATS as a way to document the hunt. I have stayed with it because of you. The subscribers who run strategies alongside me, who send me trade logs at midnight, who catch bugs I missed, who ask questions that change the direction of the research. A small group of you were in the trenches during Wave 1 when 63% of the data was garbage and it looked like the entire APM concept might be dead on arrival. You stayed. That matters to me more than I can say.

Q2 is here. The best work is still ahead.

Glad you are here,

Celan

If you have questions, reach out at **AutomatedTradingStrategies@protonmail.com**.
