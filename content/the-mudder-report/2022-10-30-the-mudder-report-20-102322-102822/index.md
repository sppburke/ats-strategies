---
title: 'The Mudder Report 2.0: 10/23/22 - 10/28/22 (Week 6)'
subtitle: The funding evaluation starts this week. We've selected a portfolio strategy as well as a few single strategies to run on several funding evaluations at the same time.
date: '2022-10-30'
updated: '2023-02-14'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-102322-102822
slug: the-mudder-report-20-102322-102822
post_id: 81588185
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 820
comments: 0
reactions: 0
description: The funding evaluation starts this week. We've selected an overall portfolio strategy as well as a few single strategies to run on several funding evaluations concurrently.
cover_image: images/0601d2a5-bb00-42b1-8e81-23901c67c288_672x672.png
---

# The Mudder Report 2.0: 10/23/22 - 10/28/22 (Week 6)

*The funding evaluation starts this week. We've selected a portfolio strategy as well as a few single strategies to run on several funding evaluations at the same time.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-102322-102822) · 2022-10-30 · The Mudder Report · paid subscribers

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 50+ strategies*). The goal of the revised Mudder Report 2.0 is to provide weekly tracking for our best strategies **based on real-time trade data instead of backtest or historical data**. The trades are being made on a simulated account, but the **data driving the simulation is live**.

These are the results from the Mudder Report for last week:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/628d7b45-9088-4d5f-88a5-ff0c1a9a165f_1288x674.png)

In total, the portfolio lost $3K on 219 trades with a profit factor of .95.

**Our shining stars coming into last week were Strategy 2 (CL), 6 (NQ) and 13 (CL). This week the trend continued with 2 & 6, but not for 13:**

- Strategy 2 (CL) is on its 6th week of profitability,
- Strategy 6 (NQ) is on its 4th week of profitability, but
- Strategy 13 (CL) ***was*** on its 6th week of profitability coming into last week, but lost $3,780.

This week we can add the following to the list of stars:

- Strategy 2 (MCL) is on its 4th week of profitability, and
- Strategy 56 (ES) is on its 6th week of profitability,

Hopefully we’ll see a similar performance from 2, 6 and 56 next week. I’ll continue to monitor Strategy 13 (CL).

### Portfolio Strategy 54 & 55 Performance (6 weeks, real-time)

In addition to single strategies, we’re also tracking several portfolios in real-time.

This is how each portfolio performed in Week 1:

![](images/ae68cc88-50dd-44e5-8379-c55f783fdf04_504x182.png)

Week 2:

![](images/eafcab17-c888-4e07-b21f-02d3c80d5e43_508x205.png)

Week 3:

![](images/b23a34c9-880d-42e9-b1cc-e339a2682141_506x208.png)

Week 4:

![](images/dafb695b-2b9e-4b49-95d0-96d5bf6d2e00_649x277.png)

Week 5:

![](images/13d34af9-a949-44c7-8f16-98cd5ef541f8_686x283.png)

Finally, this is how each portfolio performed in Week 6:

![](images/beb68bb5-2104-4339-ac41-6b8c5977ac2c_727x279.png)

As you can see, we had more portfolios in profit than out of profit this week, but overall there was a loss of $6,441. Our star strategy, 54b, finally had a negative week, but is still up $11,861 over the entire test period with a profit factor of 5.25. Perhaps the most interesting contrast is that all micro portfolios performed well last week, especially 55b, which uses the same portfolio strategy as 54b— both are selected based on the **strategies with the highest percentage of profitable trades.**

And, when we look at the **last six weeks** combined we get the following:

![](images/e551cf89-9aa7-4084-9681-c5058078ecc3_730x279.png)

Over the last 6 weeks, only four of the nine portfolios have been profitable (**54a, 54b, 55b and 55c)**. In total, the portfolio has made $16K on a profit factor of 1.07. *A description of each portfolio is provided in previous Mudder Reports.*

For the most part, our strategies do well in trending days/weeks, which isn’t really a big surprise. There are a few that perform better on consolidating or tight days/weeks. I’m working on developing a strategy that combines these two “types” of strategies for Strategy 57.

**Baseline Assessment**: Portfolio strategies 54d, 54e, 54f, 55a and 55d are *performing poorly*, while 54a and 55c are *barely performing*, and 54b is *performing well*. This suggests portfolio strategies based on strategies with the lowest drawdown and/or the highest profit factor will *perform poorly*, while portfolio strategies based on net profit will *barely perform*, and those based on the highest percentage of profitable trades will *perform well*.

Every week we’ll continue to build on this as a preliminary baseline for what strategies we’ll use in the evaluation. I plan on starting the evaluation process this week.

- **We will be running portfolios 54b and/or 55b.**
- **We will also be running several single contract strategies: Strategy 2 (CL & MCL), Strategy 6 (NQ), and Strategy 56 (ES)**.

I’m going to run several evaluations concurrently, which should help to better prepare us for the live hunt in January 2023.

### Housekeeping and Next Steps

If you have any difficulties duplicating these results or have any suggestions on ways that I can make the process easier for everyone, please let me know. You may also try the following if you’re using NT8:

- Clear the cache: [https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results](https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results).
- Use the same session template (this is most important): CME US Index Futures ETH in Trading Hours within the Strategy Analyzer, [https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters](https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters)

Also, be sure to use the US dating convention. Dates are written in the month–day–year order (e.g. October 5, 2022).

Next week, we’re running the same portfolios/strategies as last week, however, I’ll be removing Strategy 11 (ZN) from the portfolio. I’ll also provide a full overview on the evaluation process, the funding company we’re using and any issues we had with set up.

Look for Strategy 57 to be published on November 1. Finally, thanks for your feedback on the post [How To Set Up & Manage Automated Trading Strategies On A Virtual Server With NT8](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md). I’ve already made a few updates to the post.

Contact: AutomatedTradingStrategies@protonmail.com.
