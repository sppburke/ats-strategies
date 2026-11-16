---
title: 'Wave 3 Update: WK2'
subtitle: A clean reversal, and what the two weeks look like put together.
date: '2026-05-30'
updated: '2026-05-30'
url: https://automatedtradingstrategies.substack.com/p/wave-3-update-wk2
slug: wave-3-update-wk2
post_id: 199868674
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
wordcount: 1010
comments: 1
reactions: 3
description: A clean reversal, and what the two weeks look like put together.
cover_image: images/3598aa65-11d2-4a80-aba6-b0d7bf448b5d_1448x1086.png
---

# Wave 3 Update: WK2

*A clean reversal, and what the two weeks look like put together.*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-3-update-wk2) · 2026-05-30 · ATS Research · paid subscribers

*This is strictly for learning purposes. This newsletter documents my personal journey building automated futures trading strategies. Nothing here is financial advice. Trading futures is extremely risky. I trade sim accounts for testing and real accounts at my own risk. Past performance does not guarantee future results. If you trade based on anything I write here, that is entirely your decision and your risk. Be prepared to lose your entire account. Keep ATS strategies in simulated trading until you and I find the holy grail of trading strategy.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/3598aa65-11d2-4a80-aba6-b0d7bf448b5d_1448x1086.png)

My grandfather used to listen to Dinah Washington every Saturday. I think of him whenever I hear one of her songs, and my favorite is [What a Difference a Day Makes](https://www.youtube.com/watch?v=FFNqTStUDYk&list=RDFFNqTStUDYk&start_radio=1). The song is about how one day can arrive and change everything. I felt some version of that after opening this week's Wave 3 numbers. Last week was the worst forward-test week in twenty, but here we are; one week later. This APM cohort looks like a different set of strategies.

If you are new here, an APM (automated portfolio manager) sits on top of a portfolio of automated strategies and decides, in real time, which signals to execute and which to let pass. [Wave 3](../2026-05-16-wave-3-takes-the-seat-twelve-strategies/index.md) is a three-week experiment running five of them head to head on a shared signal stream of twelve child strategies.

This is the **Wave 3, week 2 update**. We’ll look at the numbers for the last two weeks and have a first look at an up and coming PM cohort for Wave 4.

#### What A Difference A Week Makes

The job of an APM is to ***beat*** the base portfolio. The base portfolio this week made $27,718. Only Hadiya v24 and v26 beat based on net profit, but four out of five beat on profit factor. Here’s a chart with the full breakdown:

![](images/32ff780c-1dae-4d89-b4e8-26bd0381293f_1288x554.png)

<!-- paywall-break: everything below was behind the subscriber paywall -->

The cleanest result of the week is the drawdown. Every single experiment ran a better drawdown than the base portfolio; not one of them came near the drawdown of $23,952.

Sentinel is the APM I’m worried about. It fired the most trades in the cohort by a distance (177) and turned them into $2,539, a profit factor of 1.05 (barely breakeven), and the deepest drawdown of the five at -$21,542. That is two weeks running where Sentinel converts the most activity into the least edge.

The whole week was one big day: Thursday.

![](images/fe64c43d-6d15-4ca5-8d56-ab2aa5b2d9b2_1304x754.png)

Wednesday was the only red day, and Sentinel alone accounted for -$15,614 of it. Thursday was the engine, $116,085 across the five with Hadiya v24 contributing $39,334 of it on its own. Friday closed strong.

By instrument, gold carried the week at $77,390 and NQ was second at $64,155, while ES was the lone drag at -$14,288.

*Note: If your GC or NG strategies looked strange around Tuesday through Thursday,* y*ou probably forgot to roll.*

For those of you who want to see what the child strategies did on their own:

![](images/644d2d16-5cc6-49d8-a014-e980c4f691d5_1322x1190.png)

The two NQ tick-bar strategies, S12 and S6, carried the children almost entirely, and both ES strategies were the bleeders. S115, in its first published run, was the single worst child this week at -$4,695 on a -$12,015 swing.

I know several of you would like to run a micro equivalent APM portfolio. Next week I’m going to share the best way to translate from NQ, ES or GC to MNQ, MES or MGC.

#### Two Week Combined Performance

We’ve been looking at last week’s performance, but it’s the two-week view that matters, so here it is:

![](images/5e309b7f-26c3-4d26-8a38-badb0cea2180_1292x596.png)

Over two weeks **every APM is ahead of the Base Portfolio**. The worst APM, v25, is −$8,815, about $19,000 better than the children on the same signals. v26 and v24 are solidly positive and Contrarian is barely green. WK2 pulled three of the five back above water.

v26 is the one to point at. Over both weeks it has the highest net in the cohort while managing to only lose $6K last week. A week the child portfolio lost $55K. It also has the lowest drawdown at $7,262 cumulative, and $5,762 absolute. That is the combination you want, and it is the per-group HMM with auto-calibration doing the work this experiment was built to test.

## What’s Coming In Wave 4

Wave 3 ran more PMs than the five in the formal cohort, and three of the others made a strong enough opening case that I am naming them as the up and coming cohort for Wave 4.

All three beat the Base Portfolio on net, profit factor, and drawdown this week. Two of them out-earned every PM in the standing cohort except Hadiya v24.

![](images/03d28e7b-b64b-4a88-932b-254417d061ec_1306x330.png)

Carver and Cooper would have placed near the top of the cohort this week. Tomas has **a 10.89 profit factor** and almost no drawdown, but it only traded 47 of the base portfolio’s 243 signals, nineteen percent. Its edge is on a thin slice, so the low drawdown may be as much about how little it took as how well it chose. Either way, it’s exactly what I’m looking for. We need a bigger sample before I say anything firm about any of the three.

As for the current updates in the current APMs, there are still too many dropped trades. I’m testing a new structure that removes this at the root and if it holds up, will be introduced in Wave 4.

## Next Steps

One week left. The experiment runs through Sunday evening, June 7.

For the final week I’m leaving the live cohort exactly as it is. A clean, unchanged final week gives us the best read on the three-week picture without another configuration shift. The dropped-trades fix is a Wave 4 item. Wave 4 starts on June 28th and it’s going to be the best cohort yet.

Questions, observations, or if you want to share your own numbers, reply to this post.

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)

---

💬 [1 comment](comments.md)
