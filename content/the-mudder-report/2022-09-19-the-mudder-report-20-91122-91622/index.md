---
title: 'The Mudder Report 2.0: 9/11/22 - 9/16/22'
subtitle: Things are starting to heat up…
date: '2022-09-19'
updated: '2023-02-13'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-91122-91622
slug: the-mudder-report-20-91122-91622
post_id: 73649665
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1375
comments: 0
reactions: 1
description: Things are starting to heat up…
cover_image: images/6bb51c41-2ff8-4f38-ba90-affe0b4da990_1204x616.png
---

# The Mudder Report 2.0: 9/11/22 - 9/16/22

*Things are starting to heat up…*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-91122-91622) · 2022-09-19 · The Mudder Report · paid subscribers

We’ve got a lot going on this week.

The goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of our best strategies. The data that populated the report came from weekly **backtests** rather than actual data, which led to poor decision making — to say the least.

The goal of the new and revised Mudder Report is to provide weekly tracking of our best strategies based on **real-time trade data**. The trades are being made on a simulated account, but the data driving the simulation is live.

So that’s the new process. We’re using backtests as a way to find strategies, then we test those strategies by running them on a virtual server located in Chicago. If the strategies pass the test for the week, they are included in the Mudder Report.

What does it mean to “pass the test”? It means real-time results are the same as backtest results. *(If those words don’t make you want to shed a mental tear, you haven’t been on the hunt for very long.)*

So, we’ve already greatly improved backtest accuracy by making a few changes to the development process, now we’re getting as close as we can to real life without ‘disengaging safety protocols’.

What are we hoping to learn in this latest venture?

What are we looking for in the Mudder Report?

What are my biggest concerns?

Ultimately, we’re trying to run our portfolio live, so we’re looking to answer some very specific questions with the Mudder Report before we do. In particular:

- **Is our optimization logic profitable?** Preliminary results suggest that the way we’re optimizing strategies (based on time series rather than indicator parameter) does not lead to overfitting. Over the next 6 months we will be able to collect real-time information about the performance of portfolio strategies optimized in this method.
- **Are certain high volatility days more prone to backtest inaccuracy?** If so, should we look into removing those days or should we use our highest performing strategy that plays to market extremes on these days?
- **How does drawdown work in a portfolio?** One deficiency of NT8 is that it can only run strategies as separate instances rather than concurrently, so I don’t know how the strategies will impact total drawdown when run together. My hope is that it smooths out risk and lowers portfolio drawdown. I’m looking at several options to help understand what’s happening at the portfolio level, including an NT8 add-on with a very interesting portfolio filter. I’ll share the name of the application as well as the information it told us about total portfolio drawdown with subscribers below.
- **Are our strategies really uncorrelated?** Another reason we wanted to diversify strategies, instruments and time series is because it diversifies trade opportunities, so I believe the portfolio is naturally uncorrelated (for the most part), but that is a huge assumption. We’ll be looking to see how many trades occur every week with the new portfolio analysis add-on as well.

These are the results from the Mudder Report for last week:

![](images/6bb51c41-2ff8-4f38-ba90-affe0b4da990_1204x616.png)

*Real-time results*

These are the actual results of all strategies from last week and all 20 of these strategies had real-time strategy results that were in line with backtest results.

- Strategy 2 did well with NQ.
- Strategies 13, 15 and 16 also did well with CL, ZS and ZS, respectively.
- It was a week of extremes so it’s not surprising that Strategy 41 and its variations did well.

*Strategies 3, 12 and 14 were removed as single strategies because actual results did not perform like the backtest.*

This gives more credibility to the annual backtest results of the strategies that passed. To view the most recent performance chart with annual backtest results, click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).

We’ll be tracking these strategies again next week and adding to the list. We are also tracking all strategies in the portfolios created with [Strategy 54](../../strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md).

The goal of Strategy 54 was to create a master list of our best strategies for use in a live test in January. One way to prepare for that live test, as well as obtain possible funding for the live test, is to apply for funding with a funding partner.

### Funding Partner Evaluation

In an attempt to learn more about the world of funding (something many of you have asked about) I am going to use one of our portfolio strategies to apply for funding. I want to see if it might serve as a tool for the hunt.

Which strategy/portfolio do we use?

- **Portfolio 54e** - $201K net income, 4.93 profit factor, 8.76 weighted average profit factor, 535 trades
- **Portfolio 54f** - $47K net income, 4.14 profit factor, 18.44 weighted average profit factor, 364 trades

**Portfolio 54e** is a list of the best strategies for each instrument. All strategies have a profit factor greater than 3 and made at least 20 round trades for the year:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/056835db-6a96-4d44-9fd4-19fb572b63b3_1122x409.png)

There are 17 strategies in this portfolio.

The funding partner we’re using doesn’t trade all instruments so we can only use the strategies with instruments that are supported. This is the revised portfolio I’m going to run:

![](images/560e7b1c-3d66-4729-b917-1f567a3ccbdb_1025x229.png)

If this fails to pass the test, I’ll do a reset and try Portfolio Strategy 54f, which focuses on the strategies within our master list that have the highest performance with the lowest drawdown. Again, I can only use the instruments supported by the funding partner. These are the strategies in the revised portfolio:

![](images/68474c32-2f3f-46e0-97bf-5efc22bbc37a_1010x169.png)

And, if that doesn’t work, I might try switching to micros using the same portfolio strategy.

Look for updates about the evaluation for the funding partnership in future Mudder Reports.

### Portfolio Analytics

One critical tool in this process is the ability to have greater transparency into the portfolio. I’ve been testing several platforms/apps to see if we can gain greater insight into portfolio analytics. In particular, drawdown. With NT8, the strategies are run in a portfolio, but as separate instances. I need a way to find out what the drawdown will be if all strategies are running concurrently.

The app is called Portfolio Architect and it was created by Trading Indicators to work with NT8. There are better systems out there, but the interface on this was the easiest to integrate. Within minutes I was able to see what the portfolio would look like if the trades from each strategy were run concurrently rather than as separate instances.

The app showed that the cumulative net income is slowly increasing throughout the year with Portfolio Strategy 54e, but we knew this:

![](images/1ebf3710-0361-444a-b001-ca98d9c72886_1143x461.png)

*Starting capital is $100K*

Based on the chart below, Wednesday seems like the best day to start the evaluation with Portfolio Strategy 54e. This is insight that is unavailable with NT8 without the tool.

![](images/a3e2aa61-b0bf-44e3-8f20-2dddfc7fc4d5_1139x470.png)

Portfolio Strategy 54e was profitable every month except February.

![](images/93a8788a-b0cc-44c8-91d5-5e7e85f4e724_1146x426.png)

And finally, the most important metric that NT8 gives little insight about from a portfolio perspective: drawdown. Based on this chart, Portfolio Strategy 54e never went below -$3K, which is less than 3%. This is exactly what we’re looking for.

![](images/6f837c1b-b788-43bb-b7d7-19ec698b69b0_1138x462.png)

It does suggest that there’s some overlap on drawdown in the first three months of the year so there may be higher correlation than previously thought. There might be an opportunity here to reduce risk.

In total, the portfolio made $88K due to a slight change in the risk parameters for Strategy 51. Drawdown remains low at 2.31%, profit factor is 4.68, and a total of 230 trades were made throughout the year.

![](images/4b57b121-24ba-4dea-9d0a-856728f1b909_1133x422.png)

The evaluation with the funding partner will start on Tuesday at 6pm EST.

The evaluation period for the funding partnership is 10 days and trades must be closed by 4:59 pm EST. It’s important to note that not all contracts, i.e. Ag products, close at 4:59 pm EST, so this is something I need to be mindful of when setting up the strategy.

I can trade up to 17 contracts (34 micros), but I’m only going to go with the strategies as outlined above. The goal is to make $9,000 without going over a $5K cumulative drawdown.

Look for Strategy 55 to be published on October 1.

If you have any questions, comments or recommendations, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.

**Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for strategy links.**
