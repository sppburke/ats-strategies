---
title: 'Wave 2, Week 1: The Automated Portfolio Managers Are WORKING!'
subtitle: Week 1 Performance is in...
date: '2026-04-11'
updated: '2026-04-11'
url: https://automatedtradingstrategies.substack.com/p/wave-2-week-1-the-automated-portfolio
slug: wave-2-week-1-the-automated-portfolio
post_id: 193898616
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
wordcount: 961
comments: 0
reactions: 8
description: Week 1 performance is in...
cover_image: images/16c58a06-a0c5-462b-b42b-6f0aeb9037e8_640x360.gif
---

# Wave 2, Week 1: The Automated Portfolio Managers Are WORKING!

*Week 1 Performance is in...*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-2-week-1-the-automated-portfolio) · 2026-04-11 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

As you all know, I am obsessed with strategy selection. In addition to building a weekly alert system, we’re also in the process of building automated portfolio managers or APMs. An APM sits on a portfolio of strategies and makes decisions about which trades to take.

The first experiment was a failure. Wave 2 resulted in a reset due to bad logic related to connection issues. Last week we started over with the [Wave 2 Reset](../2026-04-04-wave-2-apm-experiment-update-reset/index.md)— all fixes were applied.

How did it go?

**All three PMs ended Week 1 in the green on a week where the underlying ten-strategy portfolio lost $7,424.** Here is how the 10 child strategies performed last week:

![](images/b5b78fef-846c-4131-b2c9-0ccfb008daaa_924x646.png)

Here is the Week 1 APM comparison.

![](images/f52f65b5-2471-4c52-998d-014892c525d6_906x269.png)

All three versions beat the child total portfolio, and they did it on a week where the underlying portfolio lost money. That is the result we’re looking for. The loss queue, the clustering detection, the Trap state, the exposure caps, the risk modulation— all of that machinery exists to answer one question: does an automated portfolio manager have the ability to outperform the underlying portfolio? After one week, the answer is yes for all three versions, and the spread between them is telling us which selection logic works best.

#### What’s the difference in selection logic?

All three APMs share the same logic, with a slight variation. v25 was by far the winning logic system. So what’s the difference between each system and what’s so special about 25?

<!-- paywall-break: everything below was behind the subscriber paywall -->

- **v24 is a Portfolio-Level State machine PM.** It looks at ALL recent losses across every instrument and decides whether the whole PM is in Steady, Isolated, Clustering or in a Trap. When the portfolio enters Trap, it filters every signal regardless of instrument. This is best when strategies are highly correlated.
- **v25 is a Per-Instrument-Group State machine PM.** It has the same 4 states as v24, but they are tracked independently per instrument group (EquityIndex, Metals, Energy, Rates, FX). What does this mean? It means Metals can be in Trap while EquityIndex is in Steady. Filtering only blocks signals for groups that are actually in trouble.
- **v26 is a Per-Group + Auto-Calibrating Thresholds PM.** It has the same per-group architecture as v25, plus the clustering threshold is learned from the group’s own loss-spacing history instead of being a fixed parameter. So Metals (which loses fast and clustered) gets a different “what counts as clustering” definition than Rates (which loses slowly and sparsely). The data sets its own thresholds.

#### What I am watching next week

Three things.

The first is whether v26 starts to pull away from v25 as the Energy and FX groups accumulate enough losses for auto-calibration to kick in. If v26 is going to differentiate, the second half of the Reset is when it will happen.

The second is whether v24 keeps degrading as the Energy losses compound. If the cross-asset bleed is real, v24 should keep falling behind, not catch up.

The third is whether the trade-count gap between v25 and the others holds or closes. If v25 is truly running more inclusive and producing better results, that is a finding I did not expect and one I want to understand before the experiment ends on April 24.

#### Wave 3 & 4 updates

After Wave 2 completes, we’ll apply all lessons learned to Wave 3. Then, in Wave 4, we’ll introduce five additional PMs.

The most important thing to understand is that the v24, v25, and v26 builds are not just about filtering logic. They’re about surviving NinjaTrader’s disconnects without losing track of state. The whole reason for the Reset was that the original Wave 2 run was contaminated by duplicate trades caused by reconnections being handled badly. I also have a big change to starting behavior at the child and PM level that I’ll share with you. It has greatly improved performance, especially when enabling over 30 strategies.

A fix is also going in for Wave 3 which makes the APMs wait until 50 child trades have accumulated before they start copying. This is a warmup buffer. The fix only affects the opening of any given run, but it is an important early-game feature that should greatly improve the initial drawdown. I went back and ran the Week 1 numbers with the warmup applied. These are the results:

![](images/21074f64-73e9-472c-ac07-3c488b6b10c6_964x245.png)

About $1,170 added to each, and zero change to the ranking. The warmup matters more in spirit than in this particular week’s data, because Week 1 happened to front-load its trade count. In a slower opening week the buffer would do real work.

Two and a half weeks to go. I will post the next update after Week 2 closes.

Please let me know if you have any questions/comments/concerns.

— Celan

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
