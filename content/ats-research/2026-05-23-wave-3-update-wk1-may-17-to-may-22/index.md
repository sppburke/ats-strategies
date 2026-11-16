---
title: 'Wave 3 Update: WK1 (May 17 to May 22, 2026)'
subtitle: A first look at how five PM philosophies handled an abnormal regime week.
date: '2026-05-23'
updated: '2026-05-23'
url: https://automatedtradingstrategies.substack.com/p/wave-3-update-wk1-may-17-to-may-22
slug: wave-3-update-wk1-may-17-to-may-22
post_id: 198968209
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
wordcount: 682
comments: 0
reactions: 7
description: A first look at how five PM philosophies handled an abnormal regime week.
cover_image: images/f5750f11-cfc5-4506-ab1b-753157e67547_1672x941.png
downloads:
- file: downloads/gdrive/w3-052326__1euq81wkrhMPyg0SWdiabNifQbIr2kLpw/W3_052326.zip
  source: https://drive.google.com/file/d/1euq81wkrhMPyg0SWdiabNifQbIr2kLpw/view?usp=sharing
---

# Wave 3 Update: WK1 (May 17 to May 22, 2026)

*A first look at how five PM philosophies handled an abnormal regime week.*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-3-update-wk1-may-17-to-may-22) · 2026-05-23 · ATS Research · paid subscribers

***Disclaimer**: This is strictly for learning purposes. This newsletter documents my personal journey building automated futures trading strategies. Nothing here is financial advice. Trading futures is extremely risky. I trade sim accounts for testing and real accounts at my own risk. Past performance does not guarantee future results. If you trade based on anything I write here, that is entirely your decision and your risk. Be prepared to lose your entire account. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/f5750f11-cfc5-4506-ab1b-753157e67547_1672x941.png)

If you are new here, an APM (automated portfolio manager) sits on top of a portfolio of automated strategies and decides, in real time, which signals to execute and which to let pass. Wave 3 is a three-week experiment running five of them head to head on a shared signal stream of twelve child strategies.

The setup, the cohort, and the case for the whole thing are in the Wave 3 launch post [here](../2026-05-16-wave-3-takes-the-seat-twelve-strategies/index.md).

This is the WK1 update. The numbers, what they mean, what is changing for WK2 (along with downloads), and what you need to do before Sunday’s open are below.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Well, I picked a hell of a week to start Wave 3, but here we are. WK1 closed in the middle of **the worst forward-test week in twenty weeks of data**. Twenty-five percent of accounts finished positive, against a prior 18-week median of forty-four percent. W17, W18, and W21 are now three of the top-five worst weeks in the 20-week dataset, so the regime stretch since early May is real and W21 was *hopefully* the climax.

The children netted -$55,800 across 449 trades. The five APMs netted between -$3,839 and -$31,305 each, with every APM finishing meaningfully better than the unfiltered children (so that’s something).

![](images/be4b2701-91e6-461e-a4c2-ef60f617f3bc_1384x256.png)

Sentinel and Hadiya v26 finished close to flat. Hadiya v24, Hadiya v25, and Contrarian landed in a tight band around -$25,000 to -$31,000.

Here’s a breakdown by day:

![](images/3fb8dfd2-6990-4f35-8c89-0eb9f9c61e0a_1428x726.png)

The good news is that all five PMs performed better than the child strategies, which in the grand scheme of things is actually quite promising. Here’s a look at performance by child strategy:

![](images/9c807d83-3b1d-411d-93ed-e1aa5b675660_1414x1172.png)

## Next Steps

Three changes in the updated files below. Refreshed APM file drop, same filenames, drop-in replace. The new files ship with Source Account Patterns set to `SimAccount*` and Exclude Accounts empty. The per-instrument gross exposure cap is raised from 3 to 15 so that netting can run without a position-count ceiling getting in the way, though I doubt this will lead to a material change in performance.

Two actions, in order. Both before Sunday evening:

- **Action 1: Download the new APM files.** Filenames are unchanged. Drop them into the standard NinjaTrader strategy folder; they replace the existing files cleanly. Back up the current .cs files first with a `_WK1_BACKUP` suffix moved out of the strategies folder, then recompile in NT8 (F5), then disable and re-enable every APM. NT8 only picks up changes through an enable cycle; recompile alone is not enough.
- **Action 2: Audit Source Account Patterns and Exclude Accounts on every APM.** The new files have Source Account Patterns set to `SimAccount*` and Exclude Accounts empty as the in-code defaults. NT8 does not push new in-code defaults into existing chart instances on recompile. Whatever is at the chart level wins, and your chart level still carries whatever it had during WK1. The audit has to happen by hand. For each APM, right-click on the chart, Properties, scroll to “1. Accounts,” set Source Account Patterns to exactly `SimAccount*`, clear Exclude Accounts entirely, click OK, then disable and re-enable the APM.

The experiment runs through Sunday evening, June 7. Two weeks left.

Questions, observations, or if you want to share your own audit findings, reply to this post and I will roll them into next week’s report.

### To download the updated PMs click [here](../../../downloads/gdrive/w3-052326__1euq81wkrhMPyg0SWdiabNifQbIr2kLpw/W3_052326.zip "source: https://drive.google.com/file/d/1euq81wkrhMPyg0SWdiabNifQbIr2kLpw/view?usp=sharing").

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
