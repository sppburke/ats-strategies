---
title: The Mudder Report 2.0
subtitle: Where is the hunt going for the next 3 to 6 months?
date: '2022-08-08'
updated: '2023-02-12'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20
slug: the-mudder-report-20
post_id: 66683375
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1573
comments: 0
reactions: 0
description: Where is the hunt going for the next 3 to 6 months?
cover_image: images/889f25e7-6c26-4731-96f1-a29ed8470741_694x381.png
---

# The Mudder Report 2.0

*Where is the hunt going for the next 3 to 6 months?*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20) · 2022-08-08 · The Mudder Report · paid subscribers

Hi Hunters,

I hope all is well. This is just a quick update on the goals and current objectives of the hunt.

Please remember that our goal is like yours. We are searching for the holy grail of automated trade strategy. Yes, we release some of our favorite strategies every two weeks, but our goal is not to sell strategies. If that was our goal, we wouldn’t be questioning backtest results. This is why you don’t see the subject of backtest accuracy discussed often. If all you’re trying to do is sell strategies, it undermines your goal.

Another reason you don’t see the subject of backtest accuracy discussed often is because backtests are the best defense we have against losing large sums of money, so there’s a real desire to look the other way, to pretend. You’ll see discussions about overfitting, but not backtest accuracy, presumably because the former can be corrected, but the latter takes time to control. You actually have to understand the limitations of the backtest engine and the impact it has on each individual strategy.

What we’ve had to do is focus on something that is rarely discussed: what can we do as traders to make strategies less prone to backtest error? Put another way, what can we do to aid the simulation? Like the game of tennis, you can’t assume that simply swinging the racket is going to get the ball over the net. So, the value we bring is not in our strategies, but in our approach to strategy formulation. With every strategy published, we learn more about the limitations of the simulation. And now, instead of just hitting the ball, we’re using a variety of different strokes depending on what the situation calls for.

For example, when we conduct an optimization, we never optimize on indicator parameter, because this leads to overfitting. However, we do optimize on data series type (minute based) and instrument because these help to identify the best market to trade the strategy in.

As another example, instead of range, tick or Renko based strategies, we’re using minute based strategies. If it’s not minute based, the simulation has a tendency to lag. And, the longer the minute-based data series, the better, because it reduces the likelihood that the strategy creates false or bad signals. I believe this is also why longer or higher frequency minute-based time series tend to have higher profit factors. Of course the trade-off to longer minute-based time series is fewer trade opportunities, but that can be countered with the use of additional contracts. We’re looking at additional contracts using the same strategy now, but our next step is to create a portfolio that uses the best strategy for each contract.

Let’s take a look at [Strategy 49](../../strategy-descriptions/2022-06-16-automated-trading-strategy-49/index.md) and [7](../../strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md) as examples.

<!-- paywall-break: everything below was behind the subscriber paywall -->

First, let’s look at Strategy 49 for an example of how a minute-based data series tends to produce more accurate backtest results.

Strategy 49 is based on a very popular strategy referred to as “the pullback”. Also referred to as a flag, shakeout or a market test/retest, pullbacks, by definition, occur more frequently than breakouts. Some would say that it’s one of the most reliable trading opportunities that you’ll find on the hunt.

When we looked at a variation of Strategy 49 (Strategy 49a3) we found that the backtest results held up as expected. In other words, the standard backtest was a good approximation of the live simulated performance.

These are the standard backtest results for Strategy 49a3. Specifically, we want to compare the three trades made on August 1, 2022 at 8:45 pm, 9:30 am, and 2:00 am:

![](images/af91770d-7f4f-44d3-be66-e1b86dcd7c4b_694x109.png)

These are the live simulated results:

![](images/0a133e12-a573-42d5-a1b4-3f34414d3ca8_567x101.png)

*Please forgive chart formatting.* Instead of 8:45 pm, 9:30 am, and 2:00 am, trades are made 45 minutes earlier at 8:00 pm, 8:45 am, and 1:15 am:

The results are similar, but the backtest enters the trade **45 minutes later than the live simulation**. The backtest is based on a 45 minute time interval so you could also say that backtest signals are delayed by one bar.

In addition to the standard backtest, NT 8 also provides the ability to do a:

1. High Fill Resolution backtest - Backtest based on data at a more granular level by providing greater order-fill resolution in strategy backtests.
2. Tick replay - Tick replay can be used to ensure **historical** market data (bid/ask/last) is loaded in the exact sequence of market data events so strategies are calculated tick by tick instead of based on OHLC.

Both offer a different approach to a more rigorous backtest. A High Fill Resolution backtest is going to be better for minute-based backtests, where bar calculation is not a concern. A tick replay backtest is better for range or Renko based strategies, where bar calculation is critical.

So which backtest produced results more in line with the live simulation?

These are the results:

![](images/889f25e7-6c26-4731-96f1-a29ed8470741_694x381.png)

***Key Takeaway:** Only the High Tick /Resolution Backtest gets rid of the delay and triggers a trade signal at the same time as the actual live simulation. This applies to both entry and exit signals. That said, because we’re using a minute-based time series, i.e., 45 minute rather than 36 range, the results of all backtests are fairly in line with the Live Simulation.*

This is also an example of how you can audit your own strategies.

#### Where is the hunt going for the next 3 to 6 months?

If forced to identify the holy grail of automated trade strategy I would say that it’s a portfolio based strategy that either uses the same strategy on multiple contracts or multiple strategies on multiple contracts. Both offer greater backtest accuracy, less alpha decay, greater diversification, increased profitability (net profit and profit factor). Additionally, implementing a risk management system that increases contract quantity based on cumulative net income acts as a profitability boost without the increased risk.

Our biggest obstacle has been backtest accuracy, but these strategies appear to be passing the simulated live test much better than our original set of strategies. This was our goal when we switched to minute-based data series, so it’s good to see the hypothesis hold. The hypothesis was, if we place fewer requirements on the backtest engine (read: easier historical bar calculations) it will produce more accurate results, and we were right.

In July, we released ATS Mini. **A subscription to ATS Mini is included with ATS, so if you would like to be signed up for the subscription, please let me know by responding to this email.** ATS Mini releases one strategy every two weeks as well, but it’s one of our older strategies. Last week we published Strategy 52 for ATS and Strategy 7 for ATS Mini. By doing so, it’s allowing us to reanalyze our old strategies with the benefit of hindsight.

For example, we ran Strategy 7 as a portfolio and found the results to be quite impressive. It’s actually a good example of what we were talking about above — a portfolio based on the same strategy using multiple instruments/contracts. These are the results:

![](images/74258153-3c54-44fb-b63b-c6de6bca5434_1038x652.png)

The top is Strategy 7, the bottom is Strategy 7 with a risk management system. These are really impressive results. It begs the question: Is there an optimal portfolio made up of the best performing instruments from all of our strategies? For example, Strategy 7 (FDAX, 120 minute) and Strategy 52 (ES, 60 minute), and Strategy 51 (NQ, 15 minute), etc. As we work our way back through our old strategies, we’ll be keeping this master portfolio in mind.

#### Summary

If you have enough money, you can find the holy grail, but most people on the hunt run out of money on the trail. That’s the reason I started this newsletter. It’s an attempt at finding the holy grail without going broke. The only way to do that is to eliminate the risk of backtest inaccuracy. I mean, if we knew that the backtest was always right, finding the holy grail could be done without the loss of any money. Not only are we focusing our efforts on strategic attributes that are less prone to backtest inaccuracy, but we’re analyzing the results of simulated live trades. By focusing on attributes that increase backtest accuracy, we’ve figured out a way to leapfrog others on the hunt. Preliminary live simulated results suggest we’re getting close to the holy grail. If all goes well, I hope to be running our first live strategy on January 1, 2023.

#### The New Mudder Report

We are in a constant state of iteration, testing and refining. By the end of August our goal is to have a weekly report that can be used to monitor the simulated live results of our best strategies. I will unveil a template of the report in two weeks.

In addition to the “revised” Mudder Report, I am also researching other backtest platforms to see if we can find a platform that provides more accurate backtest results. So, just in case our simulated live results fail, and preliminary results suggest they will not, we’ll be ready to move to another platform. It sounds drastic, and I doubt it will come to pass, but we need to be prepared for all possibilities.

*If you have any questions, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.*
