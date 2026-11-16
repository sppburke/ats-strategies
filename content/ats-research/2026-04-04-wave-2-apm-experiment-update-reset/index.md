---
title: 'Wave 2 APM Experiment Update (Reset): Same Questions, Cleaner Machine'
subtitle: Updated APMs and a few changes to the parameter set.
date: '2026-04-04'
updated: '2026-04-04'
url: https://automatedtradingstrategies.substack.com/p/wave-2-apm-experiment-update-reset
slug: wave-2-apm-experiment-update-reset
post_id: 193169420
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
wordcount: 818
comments: 0
reactions: 6
description: Updated APMs and a few changes to the parameter set.
cover_image: images/cfecd340-b971-47a2-b406-876d64119105_2816x1536.png
downloads:
- file: downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).pdf
  source: https://drive.google.com/file/d/1VGqGO7igehELrxzfKRZke1itWr1YHlGr/view?usp=sharing
- file: downloads/gdrive/portfoliomanagerhadiya-lic-v3__1Ux-vtodTwpsx0tUAo-NNEaFbkbZ587gt/PortfolioManagerHadiya_LIC_v3.zip
  source: https://drive.google.com/file/d/1Ux-vtodTwpsx0tUAo-NNEaFbkbZ587gt/view?usp=sharing
---

# Wave 2 APM Experiment Update (Reset): Same Questions, Cleaner Machine

*Updated APMs and a few changes to the parameter set.*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-2-apm-experiment-update-reset) · 2026-04-04 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/cfecd340-b971-47a2-b406-876d64119105_2816x1536.png)

This post is for those of you participating in the Wave 2 experiment for APMs. It’s not too late to join because we’re starting over.

If you are new here, a quick orientation. ATS runs a three-tier testing system: the Incubator (live data on simulated accounts), the Forward Test (live data on simulated account), and the Live Test (real funded accounts). Automated Portfolio Managers, or APMs, sit on top of individual strategies and decide in real time which trades to copy and which to filter. They are the layer between having edge and knowing when to use it. Wave 2 is a head-to-head test of three versions of our primary APM, Hadiya, to answer how that filtering should be scoped.

A number of you have come to me with great questions over the last two weeks. The test group also had a **big** finding that in hindsight should have been most obvious, so we need to reset.

The original Wave 2 started on March 22 with a clean signal pipeline and three versions of Hadiya running head to head across ten strategy slots and eight instruments. The contamination problem from [Wave 1](../2026-03-12-automated-portfolio-manager-apm-wave/index.md) was solved. The blocked entry tag filter, the anti-cascade prefix filter, and the exit signal filter were all in place. The experiment was finally asking the right question: which version of the Automated Portfolio Manager Hadiya is best?

Then NinjaTrader 8 reminded us it has a mind of its own.

I love NinjaTrader 8, but it is fragile. Connections drop. The platform crashes. When it comes back online, it does not always come back cleanly. Over the first two weeks of Wave 2, even with the use of a VPS, this was happening more often than expected, and the result was duplicate trades.

<!-- paywall-break: everything below was behind the subscriber paywall -->

So the issue wasn’t signal contamination this time, it was execution contamination. Trades that should have fired once were firing twice, and the P&L data was no longer a clean read.

That has now been fixed. The updated Hadiya builds (v24, v25, v26) now include guards against duplicate execution on reconnect.

Before importing the new builds, remove the old _LIC assemblies first (Control Center > Tools > Remove NinjaScript Assembly). NT8 can hold onto compiled versions of prior imports and skip what it thinks is a duplicate. Removing first guarantees a clean install. The 29-minute data series has been replaced with a 33-minute series. Starting account values are set to $999,999 across all PM accounts. Contract months are already updated in the new builds.

The research questions have not changed. Does group-based HMM avoid the over-filtering problem that portfolio-level HMM creates? Does auto-calibration in v26 outperform the fixed threshold in v25? Which asset group pair produces the most useful HMM signal contrast? Does selectivity beat volume?

The experiment runs April 6 through April 24. Same three APMs. Same ten slots. Same four asset class groups. Cleaner machine.

The subscriber guide with full setup instructions is below. Please let me know if you have any questions.

Questions? Reply to this post or reach out directly.

**Automated Trading Strategies:** AutomatedTradingStrategies@protonmail.com

---

### Download

📥 **[DOWNLOAD FULL WAVE 2 EXPERIMENT OVERVIEW](../../../downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide%282%29.pdf "source: https://drive.google.com/file/d/1VGqGO7igehELrxzfKRZke1itWr1YHlGr/view?usp=sharing")**

📥 **[DOWNLOAD 3 HADIYA APMS](../../../downloads/gdrive/portfoliomanagerhadiya-lic-v3__1Ux-vtodTwpsx0tUAo-NNEaFbkbZ587gt/PortfolioManagerHadiya_LIC_v3.zip "source: https://drive.google.com/file/d/1Ux-vtodTwpsx0tUAo-NNEaFbkbZ587gt/view?usp=sharing") (V24, 25, 26)**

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

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
