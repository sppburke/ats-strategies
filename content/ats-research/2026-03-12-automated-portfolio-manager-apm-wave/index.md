---
title: 'Automated Portfolio Managers (APMs): Wave 2 Is Going Live March 22. Join The Wave!'
subtitle: 'Three versions. Eight instruments. Three strategies. One question: which brain wins?'
date: '2026-03-12'
updated: '2026-03-14'
url: https://automatedtradingstrategies.substack.com/p/automated-portfolio-manager-apm-wave
slug: automated-portfolio-manager-apm-wave
post_id: 190515313
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 894
comments: 0
reactions: 4
description: 'Three versions of Hadiya. Eight instruments. One question: which brain wins?'
cover_image: images/168bad5a-c54c-446c-bacf-cc81c8906733_480x270.gif
downloads:
- file: downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).pdf
  source: https://drive.google.com/file/d/1VGqGO7igehELrxzfKRZke1itWr1YHlGr/view?usp=sharing
- file: downloads/gdrive/pmhadiya-lic__1R8NHMsQKjxSLZ-tPcdPo_NLekFkcznTN/PMHadiya_LIC.zip
  source: https://drive.google.com/file/d/1R8NHMsQKjxSLZ-tPcdPo_NLekFkcznTN/view?usp=sharing
---

# Automated Portfolio Managers (APMs): Wave 2 Is Going Live March 22. Join The Wave!

*Three versions. Eight instruments. Three strategies. One question: which brain wins?*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-portfolio-manager-apm-wave) · 2026-03-12 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

One of the hardest aspects of automated trading is strategy selection. I am hoping that the weekly [anomaly model](../2026-03-08-ats-strategy-alerts-model-march-8/index.md) will greatly assist in this effort and I look forward to the day when the scorecard can boast 90%+ accuracy.

I have also created automated portfolio managers (APMs) to assist with this effort.

An APM is a meta strategy that runs above your strategies and decides which signals to act on and which to ignore. Rather than letting every strategy fire freely, an APM watches execution patterns across the portfolio and filters trades based on what the market is actually doing.

The question was never just whether a strategy had edge. **The question was when to let it trade.** APMs are the answer to that question. APM Hadiya is our current best attempt at one.

#### Who Is APM Hadiya?

Wave 1 of the APM Experiment ran 46 automated portfolio managers head to head for 33 days across 120,173 trades. The core failure was contamination: between 40 and 63 percent of all trades were NinjaTrader housekeeping events being misread as entry signals. That problem is now solved along with a dozen or so other issues dealing with phantom trades.

Not all APMs failed. Six survived profitable. APM Hadiya was the most profitable.

Hadiya is a loss-pattern detection system built on a Hidden Markov Model with four hidden states. Wave 2 runs three versions of the APM simultaneously.

A small group of you have been in the trenches with me on this review process. It has been demanding work, and I do not take that lightly. On behalf of everyone who will benefit from what gets built here, **thank you**.

Based on their feedback, three versions of Hadiya have been created. Wave 2 runs three versions simultaneously. Each one has the same logic, but deploys in a different way. The full setup guide below provides detail on the difference between v24, v25 and v26.

Wave 2 starts clean on March 22, the week after contract roll. The goal is to ask the question: which version of the Hadiya brain performs best at filtering live signals across multiple instruments and asset classes?

![](images/ffb6476a-16d1-4322-8d91-ed6de4da8dc8_800x450.gif)

The full setup guide is available for download below. It covers account creation, contract months, roll schedule, APM configuration, and what to watch in the Output window. If you are running alongside me, that is your starting point.

#### What We Hope to Answer

Running the same setup across multiple subscriber machines is not just about sharing results. It is about finding out whether the mechanics hold. Does the anti-cascade filter behave the same way on every NT8 instance? Do the filter decisions match across different environments running identical configurations? If two people running the same setup get different results, that is a mechanics problem, not a strategy problem. The mass experiment is the stress test.

Beyond that, four research questions drive the HMM side of the experiment.

- Does group-based HMM avoid the over-filtering problem that portfolio-level HMM creates?
- Does auto-calibration in v26 outperform the fixed threshold in v25?
- Which asset group pair produces the most useful HMM signal contrast?
- Does selectivity beat volume?

The APM that filters most aggressively should, in theory, produce the best risk-adjusted return. Wave 1 suggested this was true. Wave 2 is a much cleaner test. Wave 3 is where the real fun happens. We’ll apply fixes learned via APM Haidya to additional automated portfolio management systems like cross momentum, conformal prediction and entropy.

Fun times!!!

Questions? Reply to this post or reach out directly.

**Automated Trading Strategies:** AutomatedTradingStrategies@protonmail.com

<!-- paywall-break: everything below was behind the subscriber paywall -->

---

### Download

📥 **[DOWNLOAD FULL WAVE 2 EXPERIMENT OVERVIEW](../../../downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide%282%29.pdf "source: https://drive.google.com/file/d/1VGqGO7igehELrxzfKRZke1itWr1YHlGr/view?usp=sharing")**

📥 **[DOWNLOAD 3 HADIYA APMS](../../../downloads/gdrive/pmhadiya-lic__1R8NHMsQKjxSLZ-tPcdPo_NLekFkcznTN/PMHadiya_LIC.zip "source: https://drive.google.com/file/d/1R8NHMsQKjxSLZ-tPcdPo_NLekFkcznTN/view?usp=sharing") (V24, 25, 26)**

All three child strategies used in Wave 2 are available for download via the original Strategy Description below. We are using the original versions of each strategy, not the Enhanced variants. The goal is simplicity and ease of replication.

- [Strategy 1 — Momentum: LinReg and VWMA crossover](../../strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md)
- [Strategy 2 — Momentum and trend strength: MACD with ADX/ADXR](../../strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md)
- [Strategy 3 — Price action and tape reading](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md)

### Installation Instructions

1. Click on the link above to download the file.
2. Download the Strategy to your desktop, keep it in the compressed .zip file.
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your desktop

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).
