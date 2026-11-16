---
title: 'Analyzing Trade Level Statistics To Identify The Best Entry & Exit Signals in the ATS Portfolio: Part II'
subtitle: ATS Research
date: '2024-05-17'
updated: '2025-08-01'
url: https://automatedtradingstrategies.substack.com/p/strategies-with-the-best-entry-and
slug: strategies-with-the-best-entry-and
post_id: 144635284
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1183
comments: 4
reactions: 1
description: ATS Research
cover_image: images/5566fa3e-cc1f-4f27-9cfb-00ef0459423d_1102x611.png
downloads:
- file: downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx
  source: https://docs.google.com/spreadsheets/d/1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/edit?usp=sharing
- file: downloads/gsheet/24__1rL0IuvsRXX9_N84C5XUmnCjDg4mHNdfnyErwZ-O9r_Y/24).xlsx
  source: https://docs.google.com/spreadsheets/d/1rL0IuvsRXX9_N84C5XUmnCjDg4mHNdfnyErwZ-O9r_Y/edit?usp=sharing
---

# Analyzing Trade Level Statistics To Identify The Best Entry & Exit Signals in the ATS Portfolio: Part II

*ATS Research*

> [Original post](https://automatedtradingstrategies.substack.com/p/strategies-with-the-best-entry-and) · 2024-05-17 · ATS Research · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Even with forward tests, there is no guarantee that performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**As a quick reminder, the goal of [ATS Research](https://atsmini.substack.com/?utm_source=homepage_recommendations&utm_campaign=259909) is to add value to strategies in [ATS](../../README.md) and the goal of ATS is to find the holy grail of automated trade strategy.**

**[FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

---

![](images/5566fa3e-cc1f-4f27-9cfb-00ef0459423d_1102x611.png)

*Stone relief from the throne room of Ashurnasirpal II at Nimrud in northern Iraq. Originally positioned behind the king’s throne, some believe it is a depiction of the architects of humankind, genetically engineering our species to serve as laborers.*

This post is a continuation of Part I.

> **[Analyzing Trade Level Statistics To Identify The Best Entry & Exit Signals in the ATS Portfolio: Part I](../2024-05-14-analyzing-trade-level-statistics/index.md)** — Automated Trading Strategies, 2024-05-14
>
> Important: There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. Backtests are based on historical data, not real-time data so the results shared are hypothetical, not real. Even with forward tests, there is no guarantee that performance will continue in the future. Trading futures is extremely risky. If you trade futures live,

The goal is to ‘re-engineer’ a better strategy by identifying the best components of each. The first area for improvement is trade efficiency, which can be measured based on entry and exit commands using the metrics MAE, MFE and ETD:

- MAE = Maximum Adverse Excursion: *peak* **potential** **profitability** during a trade.
- MFE = Maximum Favorable Excursion: *peak* **potential loss** during the trade.
- ETD = End Trade Drawdown: final **loss** from the *peak* value of the trade.

You can think of MFE as a whole pizza pie. MAE takes a few pieces from one half of the pie, and ETD takes a few pieces from the other. So, the more pizza you’re left with, as a percentage of the whole, the more efficient the strategy.

We are trying to use this logic to re-engineer a more efficient strategy by not only looking for strategies with more pizza, but smaller slices. Looking at the ratio of MFE to MAE and MFE to ETD, we get a relative measure for not only the profit potential, but the risk involved with each trade. In general, the larger the slices, the greater the risk.

### Backtest Vs The Forward Test

In [Part I](../2024-05-14-analyzing-trade-level-statistics/index.md) we identified several strategies with the highest MFE/MAE ratio and the highest MFE/ETD ratio based on the **Q2 2024 Backtest**. In other words, we found those strategies with the best entry and exit signals so we could match the best entries with the best exits. Those strategies were:

- Strategies 4, 32, and 80Long for **entry** (the highest MFE/MAE ratio)
- Strategies 80long, 76, 15, and 58 for **exit** (the highest MFE/ETD ratio)

Strategy 4 is performing well this year, as is 15, 32, 58, and 76, but 80Long hasn’t been trading long enough to tell.

Still, one thing we’ve learned by now is that relying on a backtest to provide correct information is preparing to fail. I’d say the information provided by a backtest is correct ~60% of the time. It’s just a map, and is not to be confused with the real thing.

So what is the real thing?

The real thing in trading is always ***trading live***, but testing strategies live requires the loss of a great deal of risk capital. There ***is*** a hybrid form of testing—one that’s safer than a live test, but more reliable than a backtest: a simulated live test. This is a test that uses a simulated account, but that account is driven by live data. That’s what the ATS Forward Test is. Click [here](../2023-12-17-updated-how-to-set-up-your-own-forward/index.md) to learn how to create a forward test of your own.

The ATS Forward Test is currently running over 150 strategies to see if any of the strategies in the ATS Backtest are worth trading live. So, I’m going to use **forward test data from January 1, 2024 through May 14, 2024** to see which strategies have the best entry and exit stats.

As an example, I “re-engineered” the following strategies and ran them through a data series optimization **from January 1, 2024 through May 14, 2024**. These are the top 6 results from equity futures contracts ES, NQ, RTY, YM. I’ll be running the top three from each in the forward test.

#### Strategy 83a

![](images/f99f9bcf-62f5-4937-ac24-36f76eb98d3e_2970x1266.png)

#### Strategy 83b

![](images/ebf9d5e9-6c94-4879-8d1f-597bee474f3d_3008x1253.png)

#### Strategy 83c

![](images/0e0845d3-aacf-48ac-b5e1-d7d9f0388c39_2990x1307.png)

There are many options: these are only three possible combinations.

Subscribers of ATS can **download Strategy 83a** in the Download section of the [Strategy 16](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md)**.**

Subscribers of ATS can can also **download Strategy 83b** in the Download section of the [Strategy 7](../../strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md) **or** [Strategy 16](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md) strategy description on ATS.

### Trading Efficiency Chart

The following chart shows the entry and exit values associated with each strategy in the 2024 Forward Test. You can also download this as a spreadsheet at the bottom of this post.

There are two colors noted on this chart: green is favorable and yellow is unfavorable. In other words, strategies with green are highly efficient and/or have highly efficient entry and exit commands, whereas strategies with yellow are highly *in*efficient. You can use **both** to help “construct” a better strategy. For example, in addition to matching highly efficient *entries* with highly efficient *exits*, you can also create strategies with high MFE’s and low ETDs or swap out those strategies with high MAEs for low MAEs. And remember, these stats are based on forward test results, which means they are based on live, *not historical* data:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/ad6e9fc0-0d69-416e-86d1-a70f9bdc8ace_2290x1713.png)

There’s a lot of information in this chart. Ultimately, it’s trying to find those strategies with the best entry and exit metrics.

If you look at the chart, you’ll find three groups of data.

- The first group is the first three columns which provide the MAE, MFE and ETD stats for each strategy.
- The next three columns are calculations for MFE/MAE, MFE/ETD, and (MFE-MAE)/ETD based on the values of **each trade**.
- The next three columns are calculations for MFE/MAE, MFE/ETD, and (MFE-MAE)/ETD based on the averages provided in the first three columns.

I believe the latter group (manual calculation) best describes the data, but I wanted to provide both.

Not all strategies can be matched in this way, but this chart gives you an idea for where best to start your search.

### Next Steps

The next step is to trade these in the forward test, which I started on 5/15. I have a lot of hope for this trio, especially 83c. What I love the most is that this strategy is made up of entry and exit commands that have already proven themselves to be highly efficient (read: profitable).

You can use this process with any portfolio of strategies. Only time will tell if it actually works, but the backtests are certainly promising.

In Part III (tbd in ~3 weeks), I will provide an update on how these strategies are performing live. I’ll also look at those strategies with the highest absolute MFE as possible “breakout” strategies. Those strategies with the highest absolute MFE have also been highlighted in the Trade Efficiency spreadsheet based on the 2024 ATS Forward Test.

As always, please let me know if you have any questions.

---

Click [here](../../../downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS%20Research%20Trade%20Stats.xlsx "source: https://docs.google.com/spreadsheets/d/1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/edit?usp=sharing") for a spreadsheet with trade efficiency metrics from the **ATS Q2 2024 Backtest.**

Click [here](../../../downloads/gsheet/24__1rL0IuvsRXX9_N84C5XUmnCjDg4mHNdfnyErwZ-O9r_Y/24%29.xlsx "source: https://docs.google.com/spreadsheets/d/1rL0IuvsRXX9_N84C5XUmnCjDg4mHNdfnyErwZ-O9r_Y/edit?usp=sharing") for a spreadsheet with trade efficiency metrics from the **2024 ATS Forward test.**

---

💬 [4 comments](comments.md)
