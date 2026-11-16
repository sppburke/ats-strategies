---
title: 'The Mudder Report 2.0: 11/20/22 - 11/25/22 (Week 10)'
date: '2022-11-29'
updated: '2023-02-14'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-112022-112522
slug: the-mudder-report-20-112022-112522
post_id: 87343067
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1077
comments: 2
reactions: 1
description: As a quick review, the goal of the original Mudder Report was to provide a weekly tracking report of our best strategies (click here for links to all 50+ strategies) based on historical or backtest data.
cover_image: images/b148a933-2efd-44f7-a106-c427ef13685d_1635x644.png
---

# The Mudder Report 2.0: 11/20/22 - 11/25/22 (Week 10)

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-112022-112522) · 2022-11-29 · The Mudder Report · paid subscribers

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 50+ strategies*) based on historical or backtest data. The goal of the revised Mudder Report 2.0 is to provide weekly tracking for our best strategies **based on real-time trade data**. The trades are being made on a simulated account, but the **data driving the simulation is live**.

These are the results from the Mudder Report for last week:

![](images/b148a933-2efd-44f7-a106-c427ef13685d_1635x644.png)

The portfolio came in flat to positive last week at $571 on 180 trades with a profit factor of 1.01. Our shining stars coming into last week were Strategy 2 (CL & MCL) and 13:

- Strategy 2 (CL) was on its 9th week of profitability,
- Strategy 2 (MCL) was on its 7th week of profitability,
- Strategy 13 (CL) was on its 3rd week of profitability.

All three strategies had a break in trend. We’ll see if this is the beginning of new downward trend or just a just a quick adjustment in the coming weeks.

Strategy 3 performed exceptionally well last week, which is a confirmation of a working theory introduced in the Week 7 Mudder Report (2.0). I’ll be looking at ways to combine Strategy 2 and 3 within a single strategy that trades based on rate and non-rate action weeks. We’ll test this theory out in December with the last rate action of the year:

**Dec. 13-14**       FOMC Meeting\
                         Two-day meeting\
                         *Press Conference*

### Portfolio Strategy 54 & 55 Performance (10 weeks, real-time)

In addition to single strategies, we’re also tracking several **portfolios** in real-time. Remember, Portfolio Strategy 54 is a test on strategies that use E-mini contracts and Portfolio Strategy 55 is a test on strategies that use Micro contracts. *Micro contracts are 1/10th the size of Mini contracts.*

When we look at the total portfolio coming into week 10, we have the following:

![](images/c97a6401-b9ec-436a-a3a8-0bc6d9d85ae4_731x284.png)

This is how each portfolio performed ***in*** week 10.

![](images/67097fd5-6f4c-4f49-9bb0-9673e7353bf8_728x280.png)

As you can see, we did better this week than last week. Our working theory coming into Week 10 was that our portfolios tend to do better in rate action/FOMC announcement weeks, *even when those weeks fall during the same week as Thanksgiving.*

And this is how the total portfolio looked after week 10:

![](images/467c9d1e-672e-4d9a-aaab-9acd364db0dc_707x281.png)

In total, the portfolio has made $9K on a profit factor of 1.02, which means we’ve got a slight edge, but not by much. Over the last 10 weeks, only 3 of the 9 portfolios have been profitable (**54a, 54b and 55b)**. **Going forward, these will be the only portfolios we’ll track.** Together, these portfolio made $37K over the last 10 weeks. These portfolios are focused on strategies optimized based on ‘net profit’ and ‘percent of profitable trades’. Portfolios based on strategies with the highest profit factor (54d, 54e, 54f, 55c, and 55d) were not successful.

As a quick reminder, these are the strategies within Portfolios 54a and 54b.

![](images/c7bb6a8d-df3c-4f60-a651-3dda2caefabd_1139x431.png)

And these are the strategies within Portfolio Strategy 55b:

![](images/14f7ec7d-c909-4a9b-99f3-c450435a0984_799x162.png)

### Funding Update:

Last week was the third full week of the evaluation process.

We ran several evaluations concurrently, which should help to better prepare us for the live hunt in January 2023. *T*hese are the single strategies we started with:

- Strategy 2 (CL) 30 min - $100K account (fluid drawdown)
- Strategy 2 (MCL) 30 min - $100K account (static)
- Strategy 6 (NQ) 30 min - $300K account (fluid drawdown)
- Strategy 6 (MNQ) 30 min - $100K account (fluid drawdown)

Strategy 2 (CL) and Strategy 6 (NQ) blew up in the first week, however, both of the micro contract strategies were still in play. We also restarted Strategy 2 (CL) on its best performing day of the week, and time of day historically: Tuesday at 2pm (EST). This is where we are after Week 3:

![](images/397d0098-cac2-44eb-b79d-15116b015acb_809x109.png)

At this point, it looks like the static account is our best bet since we’re closer to the profit goal ($102,000) than we are to our bottom limit or ‘auto-liquidate’ ($99,375) at $100,899.

In general, the more volatile the strategy, the more prone it is to blowing up due to the way in which the drawdown or ‘auto-liquidate’ is calculated for non-static accounts. Instead of using cumulative drawdown (the highest your net profit has ever fallen from its high) as a way to measure the most your account can fall, it uses peak-account value, which has the effect of penalizing you for not taking profit. The good news is that this won’t be an issue once funded. So, once funded, you can level up by contract size or instrument type.

We’re currently looking into funding programs with either:

- a static account with a similar drawdown as the trailing account — i.e. static drawdown of $3K for a $100K account
- an end-of-day trailing drawdown — which is equivalent to our current model for strategies with an end-of-day close.

I’m also looking at a strategy that focuses on a set take profit every day based on block trades. I want to avoid retooling the hunt for an evaluation, but I know this is something many of you are interested in so I’m dedicating research efforts for the next strategy on passing the evaluation. We’re also going to create a section in our Discord channel dedicated to this effort, and then **we’ll get back to our original hunt**. Our goal is the same, but the evaluation is worth a slight a detour. It might also prove to be a framework for building account value to the cumulative drawdown before starting a more profitable (volatile) strategy. I’ll talk more about this approach in Strategy 58.

### Housekeeping

If you have any difficulties duplicating these results or have any suggestions on ways that I can make the process easier for everyone, please let me know. You may also try the following if you’re using NT8:

- Clear the cache: [https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results](https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results).
- Use the same session template (this is most important): CME US Index Futures ETH in Trading Hours within the Strategy Analyzer, [https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters](https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters)

Also, be sure to use the US dating convention. Dates are written in the month–day–year order (e.g. October 5, 2022).

I look forward to your comments.

Contact: AutomatedTradingStrategies@protonmail.com.

---

💬 [2 comments](comments.md)
