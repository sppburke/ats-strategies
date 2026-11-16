---
title: 'Wave 3 & Selection Model Update: The APMs Are Working, The Weekly Alert Was Noise'
subtitle: Jobs, inflation, ECB Rate Decision and Warsh's first FOMC in focus.
date: '2026-06-07'
updated: '2026-06-07'
url: https://automatedtradingstrategies.substack.com/p/wave-3-and-selection-model-update
slug: wave-3-and-selection-model-update
post_id: 200922783
type: newsletter
section: ATS Research
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
- Automated Trading Strategies
wordcount: 973
comments: 2
reactions: 1
description: Jobs, inflation, ECB Rate Decision and Warsh's first FOMC in focus.
cover_image: images/abc58c8a-deab-4271-9394-7e148e002a92_1538x1544.png
---

# Wave 3 & Selection Model Update: The APMs Are Working, The Weekly Alert Was Noise

*Jobs, inflation, ECB Rate Decision and Warsh's first FOMC in focus.*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-3-and-selection-model-update) · 2026-06-07 · ATS Research · free

***Important:** ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.*

If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

I’ve been running two major experiments in Q2: (1) Automated Portfolio Managers ([Wave 3](../2026-05-16-wave-3-takes-the-seat-twelve-strategies/index.md)) and (2) Weekly Alert Models.

First, let’s talk about the Weekly Alert Models.

Since early April, the Weekly Alert has published a short list of strategy picks for the coming week. Here’s a weekly heatmap in Net P&L of how each model performed. Numbers are in thousands:

![](images/5906bd5e-0476-43d6-9fe3-d685065c6b63_2934x580.png)

*Green = positive, red = negative, intensity by magnitude. **Gold underline = live forward-test weeks**; everything before is backtest. Click here for a description of each model’s logic*

The V1 models look strong on the full run, but are flat-to-negative once you count **only live weeks**. There *are* two bright spots: 1) all V1 models had a positive week last week (W23), and 2) the live run includes week 21, the worst performing week of the year so far. There’s one glaring negative, however. I don’t believe a weekly prediction has edge. It may expose a level edge (*which* strategies are durably better), but the timing edge loses value on day 1. It’s hard enough to predict which strategy will lead in the next hour, let alone for the entire week.

**So where do we go from here?**

I will continue to track all seven models above, but what the data supports is a rolling, 6-month list of the best performing strategies from the forward test. We should be focusing on where prediction is actually possible: in the moment, at the trade level, which is what the Automated Portfolio Managers (APMs) do.

Do you think this is the right move? Should we continue with the weekly alert models or just use the top performing strategies over the last 6 months?

> **Poll:** Should we continue with the weekly alert models or just use the top performing strategies over the last 6 months?
>
> - Use Models for strategy selection
> - Use 6 month top performers
>
> 8 votes · published 2026-06-07

#### Where The Edge Actually Is: Wave 3 Review

This is the last week of the Wave 3, APM experiment. If you are new here, an APM sits on top of a portfolio of automated strategies. It decides which trades to execute and which to let pass based on its own internal logic. Here’s a heatmap of performance over the last three weeks:

![](images/abc58c8a-deab-4271-9394-7e148e002a92_1538x1544.png)

*Net P&L by week across the three-week Wave 3 run. Green = positive, red = negative, intensity by magnitude.*

After a brutal launch week, every APM finished the three weeks in the black. Hadiya v26 led (once again) at **+$48,350**, and even the laggard, Sentinel, ended green.

Here’s an equity curve of the base/child portfolio compared to each APM.

![](images/be91cf9f-b9d8-4ef1-89cf-e43b1d7bd7a5_1738x976.png)

The raw children netted +$35,294, but rode a far deeper drawdown to get there; every APM held its drawdown to less than half the raw book’s. That’s the in-the-moment edge. Hadiya v26 returned **$2.71 for every dollar of drawdown**; the raw children, **$0.45**.

This week I also ran the next-generation **Wave 4** (W4) cohort **concurrently** with W3 as a preview. Same five manager types, newer builds that have no dropped trades. What happened? The W4 builds posted similar or better net at roughly half the drawdown. The **W4 cohort roughly doubled W3 in the same week: up $155,669 vs the W3 cohort’s at $77,775**. I can’t wait to share these with you for Wave 4.

And the Wave 4 strategy pool won’t just re-run the current strategies or rotate strategies based on a weekly model. I’ll be seeding it with the top 10 **strategies from the full forward test** (last six months) and I’ll share those strategies with you in the Wave 4 Guide.

#### Economic Week Ahead

Last week was jobs, this week is **inflation**. Wednesday CPI and Thursday PPI are the two big scheduled volatility events. This week’s CPI and PPI carry more weight than a *normal* inflation week because the FOMC is the following week, and there is no Fed speaker to fade a surprise.

![](images/83ba6522-a09f-47a9-bc82-cbf78e1e317f_1578x1352.png)

May payrolls came in at 172,000 against a forecast near 85,000, and stocks, gold, and crypto all sold off right after the release, but I believe the bears are looking at the wrong data. The market sold off because traders read a hot jobs number as sticky inflation and fewer cuts, but I think what’s driving this is productivity, not a tight labor market. That said, I don’t know if that translates into rate cuts and Warsh has yet to utter a word either way so the market is on edge. Expect high volatility this week.

#### What’s Next

The hope was to use the selection models to find the best child strategies to run the APMs on, but I think the best child strategies are the top performing strategies from the Forward Test over the last 6 months. So I’m closing out the Weekly Alert experiment, and shifting focus to the APMs.

The full Wave 4 cohort launches in three weeks. Look for the Wave 4 guide in approximately two. The guide will include: 1) top 10 (year-to-date) strategies from the forward test, 2) five updated W4 APMs tested in Wave 3, and 3) three new APMs.

Questions, comments, suggestions: Celan @ AutomatedTradingStrategies@protonmail.com

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)

---

💬 [2 comments](comments.md)
