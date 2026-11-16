---
title: 'First Mudder Report of 2024: ATS Forward Test Update '
subtitle: Strategy 57 made $68K yesterday.
date: '2024-02-02'
updated: '2024-02-03'
url: https://automatedtradingstrategies.substack.com/p/first-mudder-report-of-2024-ats-forward
slug: first-mudder-report-of-2024-ats-forward
post_id: 141239186
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
tags:
- simulation
wordcount: 2045
comments: 0
reactions: 1
description: Strategy 57 made $68K yesterday.
cover_image: images/photo-1446769357257-5aa1b1bfcd65-f86884e68e.jpg
downloads:
- file: downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf
  source: https://drive.google.com/file/d/1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/view
- file: downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx
  source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit#gid=1820706563
---

# First Mudder Report of 2024: ATS Forward Test Update 

*Strategy 57 made $68K yesterday.*

> [Original post](https://automatedtradingstrategies.substack.com/p/first-mudder-report-of-2024-ats-forward) · 2024-02-02 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

![](images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg)

*Edouard Manet 053, The Races at Longchamp, 1864, Art Institute of Chicago*

Backtests are what they are. Some are better than others. For example, backtests based on: high frequency bar formations; minute and tick based data series, and; the close of the previous bar as a data point, are generally more reliable. But that’s not what this post is about.

This post is about the results of the **ATS forward test**. The ATS forward test was started in January of 2023 because we realized that backtests are largely unreliable unless you know how to stack the deck in your favor by using some of the observations I provided above.

If you’re a trader on the hunt, you know the struggle. Here’s a quote from the [B/O Trading Blog](https://algorithmictrading.substack.com/p/learning-quantconnect-part-i-account?) on a post that came out just this morning:

![](images/ec0e6da1-44ae-4186-b998-72e719712030_1620x219.png)

I could NOT agree more. You do all this work and analysis and at the end of the day, it’s all just a bunch of mental masturbation.

![person in yellow coat standing on top of hill](images/photo-1446769357257-5aa1b1bfcd65-f86884e68e.jpg)

*Photo by [Justin Luebke](https://unsplash.com/@jluebke) on [Unsplash](https://unsplash.com)*

So you have two options when you come to this realization. You can spend time trying to make your backtests more accurate by 1) improving your data and 2) finding a better market simulation. Both of these will most certainly improve the accuracy of your backtests. In the world of algo and automated trading, this is its own little holy grail—the ability to create backtests that are 100% accurate. **If you have a platform that can do this, please let me know.**

The other option you have is to focus on forward tests. Unlike backtests, the payoff is **not** instant. You have to ***earn*** the data, but like most things with any value, it’s worth the wait.

And, while it looks like we’re going to be migrating to another platform as well, we’re also putting more focus on the forward test. This is hard, I know. That’s why you rarely see it. Anyone can show you a backtest, but very few are willing to create a forward test and those that do turn into a trader version of Gollum.

I get it. That’s what I want to do as well, but I can also tell you that sharing the data has its advantages. I would say they outweigh the disadvantages, but that’s a discussion for a future post. The focus of this post is on forward test results.

What’s changed in the forward test from Q4 of 2023 to Q1 of 2024?

A lot. We went from modeling out [this](../../../downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS%20Mudder%20Report%2C%20Q3%20Backtest%20Performance%20Chart_Public%20Version.pdf "source: https://drive.google.com/file/d/1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/view") backtested portfolio, to [this](../../../downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS%20Q1%202024%20Backtest%20%28Public%29.xlsx "source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit#gid=1820706563") one. To be clear, these are backtests that are used to create the forward test. Changes were made based on lessons learned from the forward test as well the addition of new strategies that are designed to backtest with more accurate results.

In the forward test results I’m about to show you, you’ll see that some strategies did well and others did not. What tends to happen is that performance ebbs and flows through the year. Just like anything else, these strategies appear to move in cycles. I’ll talk a bit more about these cycles in the upcoming Live Test Update. The live test is even better than the forward test, but you have to start somewhere. What you don’t want to do is go straight from the backtest to the live test. If I were to rank the ability of testing methods on the market simulation it would be:

1. Live Forward Test (KING - live data on a live account)
2. Simulated Forward Test (live data on a simulated account)
3. Market replay Simulation (backtested on historical data)
4. High-order resolution Simulation (backtested on historical data)
5. Standard Simulation (backtested on historical data)

*For more detail on each of these tests, please see this [previous Mudder Report](../2023-10-03-the-mudder-report-40-forward-test/index.md).*

In general, the more reliable the test, the more time it takes to run and ‘there’s the rub’, as Shakespeare would say. In other words, accuracy takes time. So there’s no way to get around it—**the best way to test strategies before going live is with a forward test,** using live data on a simulated account. I am fairly certain that one of the main reasons people lose so much money on the hunt is because they skip this critical step. Here’s a post I recently published on how to do it:

> **[How To Set Up Your Own Forward Test](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md)**  — Automated Trading Strategies, 2023-12-17
>
> Important: There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. Backtests are based on historical data, not real-time data so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live,

ATS was started three years ago, but the ATS forward test didn’t start until a year ago. I regret that. It is the single most important tool in our arsenal. A great way to learn from my error is to start your own forward test today. I started with only a few strategies and then continued to add more throughout the year.

Once we get the forward test results, then what? Well, we can see if the strategies really **are** profitable or if the backtest was faulty in some way.

Most of you saw the results of the forward test in the last Mudder Report, but the question I keep getting from subscribers is, “What about profit factor?” It’s a good question. The following forward test results **include profit factor** as well.

Before showing you the best performing strategies in the ATS 2023 Forward Test, I want to follow up with survey answers from the last Mudder Report. The first question was: *How should we handle updates to the data series (frequency of bar formation) for each strategy?*

- 44% of you said that you want to continue the update every 3 months
- 25% of you said that we should never update after the first optimization; and,
- 19% of you said we should just use 60 minutes for all backtests.

All make sense to me. There are advantages to each. We will be continuing the update every 3 months.

Here’s a second question I asked that received more votes than the first: *Do you think sharing strategies hurts or helps our mission?* This is a bit like a chicken asking the man with the knife if it’s better to run away fast or slow, but I’m counting on your honesty.

- 53% of you said it helps
- 26% said both, but helps more than hurts
- 21% said it hurts.

Thank you for your input. I will take it into consideration over the coming months. I think the truth is likely somewhere in the middle. The trick is carving out those parts that hurt.

I have one more question for you:

> **Poll:** What do YOU think the holy grail is?
>
> - It does not exist
> - A scalping based, pivot strategy
> - A strategy based on chaos theory
> - A maching learning based strategy
> - A moving target of multiple algos
>
> 27 votes · published 2024-02-02

If you have another idea, send it to me.

In addition to reviewing the forward test results, I’m also going to give you an **update on the election day strategy**: [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md).

Now let’s get into the forward test results.

### The Forward Test Is Evolving

These are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. Note, this does not cover all weeks of the year. Also note that strategy variations vary by instrument, data series, parameter setting and contract size. The charts below provide the: 1) strategy, 2) net profit, 3) start date (not all strategies were started at the same time), 4) trade count; and, 5) profit factor for all strategies in the forward test. I’ll also provide a quick overview of which strategies performed the best in the first two weeks of 2024.

The purpose of the Mudder Report 3.0 was to track real-time performance, **not to maximize performance.** In 2024, however, I’ve decided to focus on performance. This is why you will see that some strategies are not in the Q1 2024 backtest. This is also why some strategies contain more than one variation. The hope is to gain some understanding around the profitability of different configurations. This is especially salient for strategies with a high win rate and small trade count. A great example of this is Strategy 57, which the Q1 Backtested portfolio shows only made ~30 trades for the year on any given variation. As you’ll see from the chart, Strategy 57 actually has 6 different variations and in order to increase the trade count, I’m also trading 3 contracts on each leg. In other words, if all variations trigger, we’re trading 18 contracts.

That’s exactly what happened yesterday when Poor Powell came out and did what he’s done for the last 2 years—thrown a wet blanket on the party—causing [Strategy 57](../../strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md) to trigger and break all Mudder report records to date for best performance in a single day at $68,680. No, I can’t blame that on Powell—that was a technical downturn and Powell took it well.

Of course Strategy 57 has an advantage by being able to essentially ‘run more horses’. The disadvantage is that it does not trigger often, which is why we need to ‘run more horses’ when it does. Still, it proves that the best way to take advantage of a low trade count, high win rate strategy is to push when it hits.

Strangely enough, I would have preferred to see how Strategy 57 responded when the market went against it, but hopefully we’ll have ~29 or so more opportunities to do just that in 2024.

Now let’s see what the entire portfolio did. Here are the results of the Forward test from January 1 of 2023 to January 16 of 2024:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/0f7240bc-4bd3-4b64-b9ba-9fcba8e055c7_805x2065.png)

And these are the results based on profit factor, which helps to equalize the results of the test above by taking the number of contracts used in the test out of consideration. Note, some strategies have only been running since the beginning of 2024. You can use the first table to see when the strategy was started.

![](images/4df5a6b7-7e91-4432-86a0-13a0af1cc7f1_477x1818.png)

What happens if we just look at the first two weeks of January?

![](images/13649fa2-f15e-4e11-8d1a-3f9afb3661d1_814x1125.png)

And these are the results by profit factor:

![](images/92435bf0-bde9-425b-bd80-ee74ca78b088_641x972.png)

#### Strategy 73, Election Day Strategy Update

I also wanted to provide a quick update on [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md). It hasn’t changed since the last update because this strategy does not go long again until April 1. As a quick update, this is where it was at the end of December:

***Data Series: 60 minutes***

The Martingale (unlimited stop loss/1000 tick take profit):

- Net income: $32K
- Profit Factor: 1.26
- Trades: 45
- Avg. % Profitable: 58%
- Drawdown: $73K

The Martingale (unlimited stop loss/$1K take profit(200 tick)):

- Net income: $44K
- Profit Factor: 1.27
- Trades: 108
- Avg. % Profitable: 73%
- Drawdown: $45K

The Natural (1000 tick stop loss/unlimited take profit):

- Net income: $38K
- Profit Factor: 1.29
- Trades: 46
- Avg. % Profitable: 52%
- Drawdown: $80K

The Natural ($1K (200 tick) stop loss/unlimited take profit):

- Net income: $21K
- Profit Factor: 1.10
- Trades: 106
- Avg. % Profitable: 30%
- Drawdown: $71K

No risk management except for contract size (unlimited stop loss/unlimited take profit):

- Net income: $44K
- Profit Factor: 1.35
- Trades: 43
- Avg. % Profitable: 56%
- Drawdown: $73K

So far results are positive across the board.

The election day strategy is largely based on the notion that the market goes up in election years due to massive spending, and it does so in cycles. If you read Strategy 73, you’ll get a better understanding for what those cycles are.

From a technical perspective, this is where we were at the end of December:

![](images/6fe7b81d-d36e-417f-b4e4-7d923a32a847_2848x2038.png)

This is where we are now:

![](images/c36bfdc7-dfcb-4c8c-b97c-65b98033673d_3588x2088.png)

I expect the trend to continue up after bouncing off a trend line of support or two.

We learned a lot in 2023 and we’ve got a lot on deck for 2024! These are truly exciting times! Expect an update on the Live Test soon.

Please let me know if you have any other questions or suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
