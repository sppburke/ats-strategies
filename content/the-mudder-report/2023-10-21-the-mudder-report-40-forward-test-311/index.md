---
title: 'The Mudder Report 4.0: Forward Test Update '
subtitle: 'The forward test is evolving... '
date: '2023-10-21'
updated: '2023-10-22'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-40-forward-test-311
slug: the-mudder-report-40-forward-test-311
post_id: 138133732
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1619
comments: 0
reactions: 1
description: The forward test is evolving...
cover_image: images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg
downloads:
- file: downloads/gsheet/ats-forward-test__1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/ATS Forward Test.xlsx
  source: https://docs.google.com/spreadsheets/d/1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/edit?usp=sharing
---

# The Mudder Report 4.0: Forward Test Update 

*The forward test is evolving...*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-40-forward-test-311) · 2023-10-21 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

![](images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg)

*Edouard Manet 053, The Races at Longchamp, 1864, Art Institute of Chicago*

### The Mudder Report is Evolving

If I were to rank the reliability of strategy tests on the simulation it would be:

1. Live Forward Test
2. Simulated Forward Test
3. Market replay simulation
4. High-order resolution simulation
5. Standard simulation

*For more detail on each of these tests, please see the [previous Mudder Report](../2023-10-03-the-mudder-report-40-forward-test/index.md).*

In general, the more reliable the test, the more time it takes to run. That’s the conundrum. In other words, accuracy takes time, but **backtest risk decreases with accuracy**. So there’s no way to get around it—the best way to test strategies before going live is with a forward test using live data on a dummy account.

> **[How To Set Up & Manage Automated Trading Strategies On A Virtual Server With NT8](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md)** — Automated Trading Strategies, 2022-10-26
>
> One thing that differentiates our hunt from the others is that we’re testing many of our strategies using live data. The account is simulated, but the data is live. We’ve set this up on a virtual server and we’re currently in our sixth week of tracking the weekly performance of some of our best strategies and portfolios. You can read more about our real…

Once we get the forward test results, then what? Well, we can see if the strategies really **are** profitable or if the backtest was faulty in some way. This is a hard thing to test because there are so many possibilities. I’m working with some of you that have ideas about the best approach, but after much meditation I think there are three main areas of concern that we need to focus on to improve the forward test:

1. historical data: unfiltered vs filtered data
2. backtest method: generative vs brute force
3. frequency: aggregated vs unique

So we’ll be adding several forward tests to the original shortly.

Before providing more detail on these new forward tests, let’s get into the results of the current forward test, which we’ve been running since the beginning of the year. I’m going to show you several charts including my favorite chart that breaks down net income by strategy and instrument. I’m also going to share my personal daily NQ chart with you, which maps out where I think price is headed “technically” over the rest of the year.

### The Forward Test

These are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. Note, this does not cover all weeks of the year. October 13 was the last day of the 41st week of 2023, and as of today **we’ve captured 34 of those 41 weeks in the forward test.** Also note that strategy variations vary by instrument, data series, parameter setting and contract size.

<!-- paywall-break: everything below was behind the subscriber paywall -->

The purpose of the evolved Mudder Report is to track real-time performance, **not to maximize performance.** Those goals were conflated in the past and I don’t think the final output served us well.

If you ***do*** want to select a portfolio of strategies to maximize performance, the next step is to take the best performing strategies (by strategy and instrument):

1. set up a [forward test of your own](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md),
2. set up a selection process (highest net profit, highest profit factor, lowest drawdown),
3. develop a risk management program based on a set of attributes (percentage of profitable trades, trade count and profit factor),
4. assign contract sizing and develop a stop loss/take profit program to wrap it in. It could be unlimited on both sides or limited on one side or the other.

Strategies are started at different points throughout the year. You’ll also find a **break down by** **instrument.** Some instruments perform well across the board, while others perform poorly, regardless of strategy. For example, NKD and EMD account for $100K of gross losses.

I’ve included MAE, MFE and ETD statistics to give you an understanding for how efficient entry and exit signals are with each strategy. In the future I’d like to split this into long/short commands, which should really provide some useful insights.

![](images/2da4b4c4-e0d8-4da7-8a57-aa23722f8aa8_1440x1515.png)

So what does the forward test tell us?

Well, when you take individual strategy performance with certain instruments some interesting trends emerge.

- Strategy 65 and 71 performed the worst with -$55K and -$19K. When we do a deeper dive it looks like $54K of the loss from Strategy 65 is due to NKD alone, which again, performed poorly across the board.
- Even though we’re at the beginning of the contract period, ES is the best performing instrument on DEC contracts followed by RTY. Also note that while equities did not perform well with Strategy 71, metals and energy did. It’ll be interesting to see if this performance continues for the duration of the contract period.

The chart above includes strategy performance from the beginning of the year. This is how strategies are performing since 9/15/2023:

![](images/2dab70c2-b428-4015-863f-96f960ec04d5_1724x1402.png)

What are some interesting takeaways from this chart?

- Strategy 25 (ES and NQ) and AI Generative Strategy 6 (MNQ and NQ) performed the best.
- MAE to MFE stats for AI Generative Strategy6 ***confirm performance***. ETD to MFE is also favorable, speaking to the strategy’s efficient exit strategy.

Click [here](../../../downloads/gsheet/ats-forward-test__1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/ATS%20Forward%20Test.xlsx "source: https://docs.google.com/spreadsheets/d/1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/edit?usp=sharing") for the full spreadsheet with forward test results.

#### Strategy 73 Update

I just wanted to provide a quick update on [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md). October started out with a bang and then started trending down again. I’ll provide a quick overview of where I think the market is headed over the next few months in a moment, but first let’s look at the performance of Strategy 73 so far:

***Data Series: 60 minutes***

The Martingale (unlimited stop loss/1000 tick take profit):

- Net income: -$26K
- Profit Factor: .61
- Trades: 16
- Avg. % Profitable: 50%

The Martingale (unlimited stop loss/$1K take profit(200 tick)):

- Net income: -$2K
- Profit Factor: .97
- Trades: 43
- Avg. % Profitable: 74%

The Natural (1000 tick stop loss/unlimited take profit):

- Net income: -$28K
- Profit Factor: .61
- Trades: 17
- Avg. % Profitable: 41%

The Natural ($1K (200 tick) stop loss/unlimited take profit):

- Net income: -$18K
- Profit Factor: .78
- Trades: 47
- Avg. % Profitable: 25%

No risk management except for contract size (unlimited stop loss/unlimited take profit):

- Net income: -$24K
- Profit Factor: .64
- Trades: 15
- Avg. % Profitable: 46%

So far results are negative across the board. That’s because the election year strategy is based on the notion that the election year tends to be a boon year for stocks due to massive spending. We’ll see if the year continues down or if this is just a pull back. At this point it could go either way, but it’s good to know that history is on our side.

We’ll see how the rest of the year goes and I’ll continue to track performance. Meanwhile, this is a daily chart of NQ since the beginning of the year. I’ve added some trend, support and resistance lines for clarity.

![](images/8dc8abba-ed69-4377-8790-5315adeac94b_3676x1962.png)

It’s hard to say what we can expect to see next, but I’ve mapped out some potential pathways in the daily chart of NQ below:

![](images/a05df859-a42a-4c66-b01b-46b90a6b6842_3316x1937.png)

We may even see a bounce on the 600 handle, which means next week will be a positive week. I’ll continue to update this chart from month to month.

### Next Steps

I’m not as happy about forward test results as I want to be. Based on the backtest run rate, we should be doing better than we are. There are several reasons this could be the case:

1. the strategy has lost its edge
2. the frequency of bar formation is wrong and/or over-fitted
3. the historical data fueling the simulation is bad
4. we aren’t using the best methodology to backtest the strategy

My hope was to wait until we hit 100 strategies and then tackle some of these issues head on, but we need to start now. That may throw strategy production off a bit, but I think it will be for the best.

At a high level, these are my thoughts:

- Alpha decay: The best way to fight alpha decay is to focus on strength, which we’re working on via strategy development. Another way to focus on strength is to focus on those strategies that aren’t as sensitive to changes in the frequency of bar formation.
- Backtest method: At least one of the AI generated strategies has shown that it may have some redeeming value. It might also be interesting to see what frequencies we come up if we run the backtest based on a generative model rather than the brute force model. I’ve never used this tool before so it will be interesting to see if provides better frequencies to run strategies on. This may prove especially useful for tick based backtests.

So as much as I don’t want to do it, we need to start testing backtest results based on various types of:

1. historical data: unfiltered vs filtered data
2. backtest methods: generative backtest vs brute force
3. frequency of bar formation: aggregated vs unique

In other words, we need to make sure that the data we’re basing the backtest on is accurate, that the backtest methodology used is the most efficient, and that the gear or frequency we’re using to run each strategy on is the best one to use. There’s no real way to know any of these things without additional forward tests. I’ll start the process of developing these tests shortly.

We’ve got a lot going on. Please let me know if you have any questions or suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
