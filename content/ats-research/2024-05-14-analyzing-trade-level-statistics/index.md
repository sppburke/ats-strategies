---
title: 'Analyzing Trade Level Statistics To Identify The Best Entry & Exit Signals in the ATS Portfolio: Part I'
subtitle: ATS Research
date: '2024-05-14'
updated: '2024-05-19'
url: https://automatedtradingstrategies.substack.com/p/analyzing-trade-level-statistics
slug: analyzing-trade-level-statistics
post_id: 141968715
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1499
comments: 0
reactions: 1
description: ATS Research
cover_image: images/type-set-88b45b4a9e.jpg
downloads:
- file: downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx
  source: https://docs.google.com/spreadsheets/d/1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/edit?usp=sharing
---

# Analyzing Trade Level Statistics To Identify The Best Entry & Exit Signals in the ATS Portfolio: Part I

*ATS Research*

> [Original post](https://automatedtradingstrategies.substack.com/p/analyzing-trade-level-statistics) · 2024-05-14 · ATS Research · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Even with forward tests, there is no guarantee that performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**Housekeeping:**

**As a quick reminder, the goal of ATS Research is to add value to strategies in ATS and the goal of ATS is to find the holy grail of automated trade strategy.**

![](images/0db151ed-6c2a-40f8-939d-079ef53349b5_319x298.png)

**All subscribers of ATS have access to ATS Research. This post is published in both [ATS Research](https://atsmini.substack.com/?utm_source=homepage_recommendations&utm_campaign=259909) and [ATS](../../README.md). If you are a subscriber to ATS and haven’t done so already, please be sure to sign up to receive updates/emails from the ATS Research newsletter. By default, everyone is added to the ATS Research Newsletter on sign up. You can manage your subscription by visiting your account Settings and choosing which newsletters to receive.**

**You can also "unsubscribe" from any newsletter at the bottom of any email from ATS, which takes you to a page where you can choose what sections in ATS to subscribe to.**

***IMPORTANT: All strategies will be removed from ATS Research on May 15. You will only be able to access strategies on ATS after May 15.***

---

My training did not begin in trading. Like most schools, trading was not a course offering. The closest I could get was finance. If you show a trader your MBA as a testament to your ability, they will laugh at you. The only thing that defines your ability is your account size.

I lucked up in my career in trading by participating in a rotational banking program that required all corporate bankers to learn capital markets products for deeper sales knowledge. My rotation included financial derivatives, in particular FX. It was a coveted rotation.

Prior to that rotation, I was placed in the food and beverage group. I knew my work had be stellar to get the FX rotation. That’s when I reached out to a mentor and he suggested the [Dupont Analysis](https://www.investopedia.com/terms/d/dupontanalysis.asp). It’s an old equation that deconstructs Return on Equity (ROE) into three parts: profitability (net profit margin), efficiency (asset turnover), and leverage (equity multiplier) like so:

![](images/afc619cb-b482-48db-af6b-1ccaba6d60c3_1933x171.png)

The equation can be further broken down as follows:

![](images/8eb61c7f-5a4f-4f3c-8dea-6976b4402970_1933x534.png)

The more you dissect, the more you learn which levers of business need more attention to boost profitability.

I received group recognition for introducing the equation into the credit risk framework and secured my seat on the FX derivatives floor. Twenty years later, I’m a full-time trader with a dream of sharing this incredible profession with as many people as I can.

In the same way that the DuPont Formula uses ROE, ROA and leverage to find strengths and weaknesses in corporate financial performance, my hope is to use the components of trade profitability (trade efficiency, risk management and execution effectiveness) to create a better strategy via **targeted improvements**.

This is the first post in a series to develop a ‘DuPont-like Formula’ for automated trading strategies. In [Part II](../2024-05-17-strategies-with-the-best-entry-and/index.md), we’ll dissect the strategies identified in Part I to create a master strategy with the “best” entry and exit stats. That strategy will be shared on ATS.

Let’s get started…

We’re going to start with the use of three trade stats: MAE, MFE and ETD

- MAE - Maximum Adverse Excursion: *peak* **potential** **profitability** during a trade.
- MFE - Maximum Favorable Excursion: *peak* **potential loss** during the trade.
- ETD - End Trade Drawdown: final **loss** from the *peak* value of the trade.

For a deeper understanding of each metric, take a look at [Ninjatrader’s](https://ninjatrader.com/support/helpGuides/nt8/index.html) statistical definition page or click [here](../2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md) to read a post I wrote about trade level stats on ATS. Each metric represents a different **leg of the trade** and we’re going to use these stats to deconstruct, and then reconstruct, a strategy—hopefully for the better.

In a nutshell, MAE and ETD are the intra-day **trade loss potential**, while MFE is the **trade gain potential**. So on a per trade basis, the game is: minimize potential loss and maximize potential gain. Naturally, you want the trade with the highest potential gain (MFE) and the lowest drawdown (MAE or ETD).

You could look for times/trading conditions when the MAE and ETD are naturally lower, i.e. high volatility, prior to a big economic release, after a big economic release, etc. However, *this research series* is about looking at those strategies with better trade stats in general. It is about **identifying those strategies in the ATS portfolio with the best entry and exit stats.**

### What Is An Efficient Trade?

In the same way that a car is more efficient if it uses less energy, a trade strategy is more efficient if it requires less capital to make a profit. The amount of capital it takes to run a trade is captured in the MAE and ETD. Our ability to reduce these amounts can make any strategy more profitable.

I am currently using two different types of trade efficiency ratios in my own research:

- MFE−MAE/ETD
- (MAE / MFE) + (ETD / MFE)

The former you’ve likely seen before, but not the latter.

The first metric is all about net efficiency and closure. It provides a direct measure of how effectively a trade has been managed from a **net potential** perspective, particularly at the point of closing, focusing on maintaining gains in the face of potential losses. It’s about maximizing net gain efficiency relative to end-of-trade conditions.

The second metric is more about risk control and minimization relative to the best outcomes observed. It focuses on the **relative risk** throughout the trade, emphasizing the proportion of adverse and ending losses to potential gains.

Whether it's overall risk throughout the trade lifecycle or the efficiency of the trade's exit in capturing and retaining gains against end of trade risk, both measures can give clues about the comparative performance of different strategies, in particular which strategies have the best performance on entry/exit and what is it that gives them that edge. We’ve got 80+ strategies to deconstruct. ***Subscribers: scroll to the bottom of this post for a deconstruction of those strategies in the most recent backtest.***

<!-- paywall-break: everything below was behind the subscriber paywall -->

Now let’s take a deeper dive into these ratios by looking at the MFE/MAE ratio and the MFE/ETD ratio.

### MFE/MAE Ratio

The MFE to MAE ratio is often used to identify trades or strategies that offer high reward relative to the risk taken. A higher MFE to MAE ratio indicates that the potential maximum gain in a trade is greater than the potential maximum loss, suggesting a favorable risk to reward scenario. Naturally, the higher the better.

This is *one* measure we will use to gauge a strategy’s risk profile from an entry perspective. Strategies 4, 32, & 80Long all have high ratios so I’m going to take a closer look at the entry signals for these strategies in Part II. We might be able to take a strategy with an inefficient (read: low MFE to MAE ratio) and make it better by applying these entry commands. We might also be able to take the strategy with the best exit stats and blend it with strategies that have the best entry stats. We could also take the strategy with the highest MFE, and apply a better entry *and* exit command. There are many options.

While the MFE to MAE ratio help to determine the strategy with the best entry stats, the MFE to ETD ratio determines the strategy with the best exit stats.

### MFE/ETD

The MFE to ETD ratio measures the maximum potential gain against the drawdown at the trade’s closure. It provides insight into the *effectiveness* of the exit strategy. A higher MFE to ETD ratio is generally better, indicating that the maximum favorable profit potential during the trade is greater than the drawdown at the *end* of the trade. This suggests efficient trade management where a significant portion of the potential gains were realized before the trade deteriorated significantly. It is also a good indicator of successful profit-taking strategies.

In general, the higher the ratio, the better the exit strategy is for the trade. Strategies 80long, 76, 15, and 58 have the highest ratios and by extension may have the best exit strategies. In Part II, I’m going to dissect these strategies to create a strategy with the “best” entry and exit stats.

Look for Part II shortly.

---

Click [here](../../../downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS%20Research%20Trade%20Stats.xlsx "source: https://docs.google.com/spreadsheets/d/1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/edit?usp=sharing") for a spreadsheet with trade efficiency metrics from the backtest. I will provide trade efficiency metrics from the forward test in Part 2. I’m hoping those metrics lead us to the same strategies. If not, I’ll defer to the strategies identified with the forward test.
