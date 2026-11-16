---
title: 'The Mudder Report 2.0: 11/13/22 - 11/18/22 (Week 9)'
subtitle: 'This ''should'' be a big week. '
date: '2022-11-21'
updated: '2023-02-14'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-111322-111822
slug: the-mudder-report-20-111322-111822
post_id: 85625939
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1487
comments: 0
reactions: 1
description: This 'should' be a big week...
cover_image: images/63d8d1f4-8e4e-4f93-805d-e14b76ff749a_1800x1200.jpg
---

# The Mudder Report 2.0: 11/13/22 - 11/18/22 (Week 9)

*This 'should' be a big week.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-111322-111822) · 2022-11-21 · The Mudder Report · paid subscribers

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 50+ strategies*) based on historical or backtest data. The goal of the revised Mudder Report 2.0 is to provide weekly tracking for our best strategies **based on real-time trade data**. The trades are being made on a simulated account, but the **data driving the simulation is live**.

These are the results from the Mudder Report for last week:

![](images/4fa1491e-715a-4cef-9697-7ca40838c634_1469x643.png)

Last week was a rough week for both the portfolio and my own ego, but we do have a few bright spots.

The portfolio lost $22K on 174 trades with a profit factor of .69. Our shining stars coming into last week were Strategy 2 (CL & MCL) and 13. This week the trend continued:

- Strategy 2 (CL) is on its 9th week of profitability,
- Strategy 2 (MCL) is on its 7th week of profitability,
- Strategy 13 (CL) is on its 3rd week of profitability.

Strategy 13 (CL) ***was*** on its 6th week of profitability coming into week 6, but lost $3,780. The next week, it reversed that loss to make $3,930. Last week, it was profitable again, but only by $120. This week it was profitable by $550. So, if we take out the one bad week, Strategy 13 was profitable for 9 weeks in a row as well.

Strategy 6 (NQ) was on its 5th week of profitability two weeks ago, but took a dive in the prior week and an even larger dive last week. This strategy is seeing red. Incidentally, this is one of the strategies we used for the evaluation.

### Portfolio Strategy 54 & 55 Performance (8 weeks, real-time)

In addition to single strategies, we’re also tracking several portfolios in real-time. Remember, Portfolio Strategy 54 is a test on strategies that use E-mini contracts and Portfolio Strategy 55 is a test on strategies that use Micro contracts. *Micro contracts are 1/10th the size of Mini contracts.*

When we look at the total portfolio coming into week 9, we get the following:

![](images/e56974f7-6ebe-48e0-9866-49f07db07fd5_729x281.png)

This is how each portfolio performed ***in*** week 9.

![](images/c97a6401-b9ec-436a-a3a8-0bc6d9d85ae4_731x284.png)

And this is how the total portfolio looked after week 9:

![](images/eaacc236-aa28-4468-b7ed-ed900692d425_733x279.png)

Last week was an awful week, not only for single strategies, but for all portfolios except 55b. It wiped us out from a net profit perspective and this is where the bruising occurred. In total, the portfolio has made $3K on a profit factor of 1.01, which means we’re barely breaking even. Over the last 9 weeks, only 2 of the 9 portfolios have been profitable (**54a and 54b)**.

Our working theory coming into this week was that Portfolio Strategy 54b is the better strategy in general, but Strategy 54a is the better strategy during weeks in which the FOMC has a rate announcement. **To use a race horse analogy, Portfolio Strategy 54a was the ‘mudder’.**

This week did nothing to help this theory. All it did was support the idea that our portfolio theories don’t work, which is hard to admit. At this point, I feel more comfortable with our single strategies than *any* of the portfolio strategies save 54a and b.

Still, we plan on testing this theory through the following dates:

##### Upcoming Dates

**Nov. 23**          FOMC Minutes\
                         Meeting of Nov. 1-2

**Dec. 13-14**       FOMC Meeting\
                         Two-day meeting\
                         *Press Conference*

One of those dates is this Wednesday. We also have an interest rate decision by the RBNZ (NZD) on Tuesday (Wednesday trading session), a rate decision by the Bank of Korea on Wednesday (Thursday trading session), the ECB’s “FOMC” publishes their minutes on Thursday; and, Germany drops their GDP on Friday. It’s a big week.

The expectation is for our strategies and portfolios to do much better next week than this past week. That said, I also had every expectation for Strategy 54b to perform well on the “off” or non-rate action weeks, and that is not the case. At this point, I also think it’s safe to say that our optimization strategy (optimization based on contract and minutes (1-60)) may be a good way to find viable data series to test for, but that doens’t mean the performance will continue.

For example, if you backtest Strategy 2 (CL) on a 60 minute data series over the last 9 weeks you lose $6K, but in our live test Strategy 2 (CL) on a 30 minute time interval made $20K over the last 9 weeks and has a profit factor of 2.57. We found the 30 minute time interval using an optimization. The strategy has been profitable for the last 9 weeks, and unlike Strategy 10, it works in both historical and extended live testing. Strategy 13 (CL) at the 30 minute data series posted a similar performance.

### Funding Update:

Last week was the second full week of the evaluation process.

We ran several evaluations concurrently, which should help to better prepare us for the live hunt in January 2023. *T*hese are the single strategies we started with:

- Strategy 2 (CL) 30 min - $100K account (fluid drawdown)
- Strategy 2 (MCL) 30 min - $100K account (static)
- Strategy 6 (NQ) 30 min - $300K account (fluid drawdown)
- Strategy 6 (MNQ) 30 min - $100K account (fluid drawdown)

Strategy 2 (CL) and Strategy 6 (NQ) blew up in the first week, however, both of the micro contract strategies were still in play. *Note: I didn’t realize we were using a static account in the last Mudder Report. My apologies for the error.*

This is the total breakdown of performance for the last two weeks:

- Strategy 2 (MCL) 30 min - $100K account static account ($675 flat [not trailing] drawdown; **Current balance $100,806**. Auto-liquidate balance is static at $99,375. **Profit goal: $102K.**
- Strategy 6 (MNQ) 30 min - $100K account with a trailing balance; **Current balance $98,496.** Auto-liquidate value is currently $97,209, but this will increase if the account balance goes above $100K. **Profit goal: $106K.**

We also restarted Strategy 2 (CL) on its best performing day of the week, and time of day historically: Tuesday at 2pm (EST). These are the results:

- Strategy 2 (CL) 30 min - $100K account with a trailing balance; **Current balance $103,194**. Auto-liquidate value is currently $100,900. **Profit goal: $106K.**

It’ll be interesting to see what the following week brings.

The evaluation also requires at least 10 days of trading. We’re on day 15 with Strategy 2 (MCL) and Strategy 6 (MNQ), and day 5 with Strategy 2.

**It is important to note that the two accounts that blew up did so because evaluation accounts use a tricky way to measure your drawdown. It’s the kind of thing that makes the world of funding more like a carnival game than a real funding evaluation. Instead of using cumulative drawdown (the highest your net profit has ever fallen from its high) as a way to measure the most your account can fall, it uses peak-account value. So, instead of using actual performance (net income), it uses your fluid account balance to measure your drawdown. This has the effect of penalizing you for not taking profit. It also penalizes you for highly volatile strategies and instruments. What makes matters worse (or better depending on your point of view) is that once funded, your trailing drawdown stops at $100 plus your starting account value. The good news is that this won’t be an issue once funded, but why the hoops? There’s a good conversation in the comments section of [the last Mudder Report](../2022-11-14-the-mudder-report-20-110622-111122/index.md) with some additional recommendations/observations.**

We’re currently looking into funding programs with either:

- a static account with a similar drawdown as the trailing account — i.e. static drawdown of $3K for a $100K account
- an end-of-day trailing drawdown — which is equivalent to our current model for strategies with an end-of-day close.

I am also considering using my own funds for the live test in January as well. What I want to avoid is retooling the hunt for an evaluation. Our goal is the same, the evaluation is a means to an end.

### Housekeeping

If you have any difficulties duplicating these results or have any suggestions on ways that I can make the process easier for everyone, please let me know. You may also try the following if you’re using NT8:

- Clear the cache: [https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results](https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results).
- Use the same session template (this is most important): CME US Index Futures ETH in Trading Hours within the Strategy Analyzer, [https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters](https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters)

Also, be sure to use the US dating convention. Dates are written in the month–day–year order (e.g. October 5, 2022).

I look forward to your comments.

Contact: AutomatedTradingStrategies@protonmail.com.
