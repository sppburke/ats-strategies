---
title: 'The Mudder Report 2.0: 11/27/22 - 12/02/22 (Week 11)'
subtitle: In total, portfolios 54a, 54b and 55b are up $29K over the 11 week test period. These results are based on real-time (not backtested) data.
date: '2022-12-05'
updated: '2023-02-15'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-112722-120222
slug: the-mudder-report-20-112722-120222
post_id: 88643458
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 825
comments: 3
reactions: 0
description: In total, portfolios 54a, 54b and 55b are up $29K over the 11 week test period. These results are based on real-time (not backtested) data.
cover_image: images/7f779e48-2f4d-4ce3-9863-bb3128a8a201_1684x662.png
---

# The Mudder Report 2.0: 11/27/22 - 12/02/22 (Week 11)

*In total, portfolios 54a, 54b and 55b are up $29K over the 11 week test period. These results are based on real-time (not backtested) data.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-112722-120222) · 2022-12-05 · The Mudder Report · paid subscribers

We’ve got a few new folks this week, so I want to say welcome.

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 50+ strategies*) based on historical or backtest data. The goal of the revised Mudder Report 2.0 is to provide weekly tracking for our best strategies **based on real-time trade data**. The trades are being made on a simulated account, but the **data driving the simulation is live**.

These are the results from the Mudder Report for last week:

![](images/7f779e48-2f4d-4ce3-9863-bb3128a8a201_1684x662.png)

The portfolio came in positive last week up $9K on 189 trades with a profit factor of 1.22. This is the second week the entire portfolio has been profitable in a row.

- Strategy 2 (MES) is on its 4th week of profitability,
- Strategy 3 (MCL) is on its 4th week of profitability,
- Strategy 3 (NQ) is on its 3rd week of profitability.

Strategy 3 performed well last week again and will probably continue to perform well for the rest of December, **especially the week after next (12/11 - 12/16) with the FOMC Meeting on 12/13-14**. Strategy 3 tends to do well in periods of high price volatility and several equity indexes crossed above their 200-day moving average last week, which is like a smoke signal for traders. I’m also expecting big things from Strategy 2, though it seems to have teetered out a bit over the last two weeks (except for the MES contract).

For Strategy 59, we’ll either be introducing a strategy that combines Strategy 2 and 3 or a block trade strategy.

### Portfolio Strategy 54 & 55 Performance (11 weeks, real-time)

In addition to single strategies, we’re also tracking several **portfolios** in real-time. Remember, Portfolio Strategy 54 is a test on strategies that use E-mini contracts and Portfolio Strategy 55 is a test on strategies that use Micro contracts. *Micro contracts are 1/10th the size of Mini contracts.*

When we look at the total portfolio coming into week 11, we have the following:

![](images/67097fd5-6f4c-4f49-9bb0-9673e7353bf8_728x280.png)

Over the first 10 weeks, only 3 of the 9 portfolios have been profitable (**54a, 54b and 55b)**. Together, these portfolio made $37K.

What did they have in common?

These portfolios are focused on strategies optimized based on ‘highest net profit’ and ‘highest percent of profitable trades’. Portfolios based on strategies with the highest profit factor (54d, 54e, 54f, 55c, and 55d) were not successful. So, we decided to stop tracking these portfolios. This week and going forward, we’ll only be reporting on 54a, 54b and 55b. This is how these three portfolios performed last week.

![](images/77ea3831-8bc1-4256-8143-ebe7d82e5a1e_675x132.png)

54a had a brutal week, but is still up $19K for the 11 week period as the chart below shows.

![](images/655516cc-3af3-485b-a47b-b585571545f0_670x129.png)

54b had a good week, up $4K on a profit factor of 2.10. In total, all three portfolios were down $8K last week, but up $29K over the entire 11 week period. At the end of the month, I’ll run the total portfolio through the analyzer to get a better understanding for drawdown.

As a quick reminder, these are the strategies, instruments and time periods used for Portfolios 54a and 54b.

![](images/c7bb6a8d-df3c-4f60-a651-3dda2caefabd_1139x431.png)

And these are the strategies within Portfolio Strategy 55b:

![](images/14f7ec7d-c909-4a9b-99f3-c450435a0984_799x162.png)

### Funding Update:

Last week was the 4th full week of the evaluation process.

We ran several evaluations concurrently, which should help to better prepare us for the live hunt in January 2023. *T*hese are the single strategies we started with:

- Strategy 2 (CL) 30 min - $100K account (fluid drawdown)
- Strategy 2 (MCL) 30 min - $100K account (static)
- Strategy 6 (NQ) 30 min - $300K account (fluid drawdown)
- Strategy 6 (MNQ) 30 min - $100K account (fluid drawdown)

Strategy 2 (CL) and Strategy 6 (NQ) blew up in the first week, however, both of the micro contract strategies were still in play. We also restarted Strategy 2 (CL) on its best performing day of the week, and time of day historically: Tuesday at 2pm (EST). This is where we are after Week 4:

![](images/d33dadee-fe75-42e3-8829-7ac694ba2695_1007x96.png)

Strategy 2 (MCL) lost ~$400, while Strategy 6 gained ~$50.

We’ll be starting several strategies this week, including Strategies 56 and 58.

### Housekeeping

If you have any difficulties duplicating these results or have any suggestions on ways that I can make the process easier for everyone, please let me know. You may also try the following if you’re using NT8:

- Clear the cache: [https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results](https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results).
- Use the same session template (this is most important): CME US Index Futures ETH in Trading Hours within the Strategy Analyzer, [https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters](https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters)

Also, be sure to use the US dating convention. Dates are written in the month–day–year order (e.g. October 5, 2022).

Contact: AutomatedTradingStrategies@protonmail.com.

---

💬 [3 comments](comments.md)
