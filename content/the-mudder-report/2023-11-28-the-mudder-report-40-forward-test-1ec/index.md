---
title: 'The Mudder Report 4.0: Forward Test Update '
subtitle: 'The forward test is evolving... '
date: '2023-11-28'
updated: '2023-11-28'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-40-forward-test-1ec
slug: the-mudder-report-40-forward-test-1ec
post_id: 139207024
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
tags:
- simulation
wordcount: 2073
comments: 0
reactions: 2
description: The forward test is evolving...
cover_image: images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg
downloads:
- file: downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx
  source: https://docs.google.com/spreadsheets/d/1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/edit?usp=sharing
---

# The Mudder Report 4.0: Forward Test Update 

*The forward test is evolving...*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-40-forward-test-1ec) · 2023-11-28 · The Mudder Report · paid subscribers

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
3. Market replay Simulation
4. High-order resolution Simulation
5. Standard Simulation

*For more detail on each of these tests, please see this [previous Mudder Report](../2023-10-03-the-mudder-report-40-forward-test/index.md).*

In general, the more reliable the test, the more time it takes to run. That’s the conundrum. In other words, accuracy takes time, but **backtest risk decreases with accuracy**. So there’s no way to get around it—the best way to test strategies before going live is with a forward test using live data on a dummy account.

> **[How To Set Up & Manage Automated Trading Strategies On A Virtual Server With NT8](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md)** — Automated Trading Strategies, 2022-10-26
>
> One thing that differentiates our hunt from the others is that we’re testing many of our strategies using live data. The account is simulated, but the data is live. We’ve set this up on a virtual server and we’re currently in our sixth week of tracking the weekly performance of some of our best strategies and portfolios. You can read more about our real…

Once we get the forward test results, then what? Well, we can see if the strategies really **are** profitable or if the backtest was faulty in some way. This is a hard thing to test because there are so many possibilities. For example:

1. historical data may be corrupted
2. optimization model may be flawed
3. bar formation frequency may be wrong

After some preliminary research, we found some very interesting points of interest, including a **possible arbitrage opportunity**. If you’ve ever found one of these, then you know they are their *own* holy grail of sorts. I’ll tell you what I found and where to look to find it yourself. I’m also going to give you an **update on the most recent forward test results as well as our election day strategy**: [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md). I’m also going to walk you through the **best performing strategies in the forward test** so far and tell you which three strategies we’re **running live**. At the end of the post I’ll share **my personal daily chart** with you (including points of support and resistance to look for) and illustrate how I think NQ might push above 17,000 by EOY.

Let’s get started…

### The Forward Test

These are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. Note, this does not cover all weeks of the year. November 24 was the last day of the 47th week of 2023, and as of today **we’ve captured 40 of those 47 weeks in the forward test.** Also note that strategy variations vary by instrument, data series, parameter setting and contract size. The attached report provides the: 1) net profit, 2) instrument, and 3) start date for all strategies in the forward test.

<!-- paywall-break: everything below was behind the subscriber paywall -->

The purpose of the evolved Mudder Report is to track real-time performance, **not to maximize performance.** Those goals were conflated in the past and I don’t think the final output served us well.

If you ***do*** want to select a portfolio of strategies to maximize performance, the next step is to take the best performing strategies in the Mudder Report (by strategy and instrument):

1. set up a forward test of your own,
2. set up a selection process (highest net profit, highest profit factor, lowest drawdown),
3. develop a risk management program based on a set of attributes (percentage of profitable trades, trade count and profit factor),
4. assign contract sizing and develop a risk management program (stop loss/take profit) to wrap it in. It could be unlimited on both sides or limited on one side or the other.

Strategies in the forward test are started at different points throughout the year. You’ll also find a **break down by** **instrument.** Some instruments perform well across the board, while others perform poorly, regardless of strategy. Here’s a snapshot of the test results:

![](images/cb7daea8-c1c0-4883-b4cb-367e42c929cb_735x1522.png)

Of the 38 Strategies in the forward test, only 16 are profitable. There are another 21 strategies that haven’t triggered a trade yet, for whatever reason. This is something we’ll be working on over the next week. While some strategies have a low trade count, all strategies should have at least one trade by now.

The best performing strategy is Strategy 41a, up $50K after an April 10 start this year. Strategy 69A and 43 also performed well, up $41K and $40K, respectively. Strategy 25 performed well despite not starting until 9/25. While 41a, 69A and 43 all performed better throughout the entire year, Strategy 25 is performing the best in the current quarter. AI Strategy 6 is the best performing AI generated strategy, up $11K since August 25th.

It can be tempting to only look at the strategies that are performing well, but it doesn’t take individual instrument performance into consideration. For example, the worst performing strategy is Strategy 65, however, NKD is the poor performer, down $54K, while HG performed well, up $7K. Also, note that even though Strategy 40 has a low net profit, all instruments are profitable. Also note that AI Strategy 4 is negative across the board, which suggests that strategy might perform well if the command structure were reversed.

Click [here](../../../downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder%20Report%2011_27.xlsx "source: https://docs.google.com/spreadsheets/d/1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/edit?usp=sharing") for the full spreadsheet with forward test results.

#### Strategy 73, Election Day Strategy Update

I wanted to provide a quick update on [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md). I’ll provide a quick overview of where I think the market is headed over the next few months in a moment, but first let’s look at the performance of Strategy 73 so far:

***Data Series: 60 minutes***

The Martingale (unlimited stop loss/1000 tick take profit):

- Net income: $18K
- Profit Factor: 1.17
- Trades: 36
- Avg. % Profitable: 58%
- Drawdown: $74K

The Martingale (unlimited stop loss/$1K take profit(200 tick)):

- Net income: $27K
- Profit Factor: 1.21
- Trades: 88
- Avg. % Profitable: 74%
- Drawdown: $45K

The Natural (1000 tick stop loss/unlimited take profit):

- Net income: $23K
- Profit Factor: 1.21
- Trades: 37
- Avg. % Profitable: 51%
- Drawdown: $80K

The Natural ($1K (200 tick) stop loss/unlimited take profit):

- Net income: $30K
- Profit Factor: 1.19
- Trades: 86
- Avg. % Profitable: 30%
- Drawdown: $71K

No risk management except for contract size (unlimited stop loss/unlimited take profit):

- Net income: $30K
- Profit Factor: 1.28
- Trades: 34
- Avg. % Profitable: 56%
- Drawdown: $72K

So far results are positive across the board. I’ve also added a drawdown stat, so you can see the impact of each risk management system on max drawdown. Remember, drawdown refers the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

*Drawdown = single largest Drawdown*

As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that **drawdown does not necessarily have to correspond with a loss in your original account principal, but it can be used as a proxy for the size of the account you’ll need to trade the strategy.**

The election day strategy is largely based on the notion that the market goes up in election years due to massive spending so let’s take a look at what the daily chart is telling us for the rest of the year.

This is a daily chart of NQ since the beginning of the year. It ends where we left off in the last Mudder Report at the **end of October**.

![](images/8dc8abba-ed69-4377-8790-5315adeac94b_3676x1962.png)

What will happen next?

I mapped out the following potential pathways in the last Mudder Report.

![](images/a05df859-a42a-4c66-b01b-46b90a6b6842_3316x1937.png)

We could have gone lower or higher. So what happened?

We went lower, touched the trend line, and then rebounded: *follow the blue dots on the chart below*. I’ve also mapped out some possibilities for how we’re going to end the year. I think it’s highly possible that we could push above 17,000.

![](images/bcc66c67-c88a-41cf-9a8e-a5214820538d_3402x1939.png)

I’ll update this chart again at the beginning of the year.

### Next Steps

I’m not as happy about forward test results as I want to be. Based on the backtest run rate, we should be doing better than we are. There are several reasons this could be the case:

1. the strategy has lost its edge
2. the frequency of bar formation is wrong and/or over-fitted
3. the historical data fueling the simulation is bad
4. we aren’t using the best methodology to backtest the strategy

As I mentioned in a previous Mudder Report, we need to start testing backtest results based on various types of:

1. **historical data: unfiltered vs filtered data** - I’ve conducted some preliminary testing to understand what the needs are here. We’re going to use three different companies for data: Kinetic, Ninjatrader and Tick Data, LLC. Kinetic and Ninjatrader are supposed to be the same, however, Tick Data, LLC advertises data as filtered by some sort of algorithm. That said, I’ve noticed some very real differences between Kinetic and Ninjatrader. I’ve also noticed some very real differences between live data for Continuum and Ritmic live data. **This is very unusual, but I have the trades to back it up. This also opens the possibility for arbitrage.**
2. **backtest methods:** **generative backtest vs brute force** — I’ve been doing a lot of work with the generative optimization (GO) model. To read more about how the GO works, please read [Strategy 75](../../newsletter/2023-11-18-automated-trading-strategy-75-the/index.md). What’s interesting is that you will never get the same answer twice. The most you can hope for is some convergence. This makes sense, however, since not all possibilities are being taken into consideration like they are in the brute force model. The GO is good for testing strategies with too many variables to optimize via the general optimization, but the results are probably going to be less reliable and should therefore be further analyzed in the default model.
3. **frequency of bar formation**: **aggregated vs unique** — There are two ways that you can ask NT8 to help you find the best data series to run with a strategy: aggregate and unique. If you want to find the same data series to use across a basket of instruments, this is what you want. To learn more about this from NT8, click [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?optimize_a_strategy.htm). While aggregated (optimizing for one data series to use on all contracts) may seem like a way to get stronger results, unique is more reliable. Each data series is going to depend greatly on the market, so you’re actively losing information by aggregating. IMO, the more tailored the strategy can be to a particular market, the better.

So, we need to continue to test the accuracy of both historical *and* live data. We can also use both optimization models (GO and default), but the general optimization (brute force) is going to provide the most accurate results. Finally, I am fairly certain that the unique data series is better than the aggregate for our purposes.

**Next Steps/Action Items:**

- Set up a test for both historical and live data based on at least three different data providers. In particular, we want to see if 1) ‘cleaned’ historical data makes a difference in backtest results and 2) there might be an opportunity to arb live data between providers. If there is, it won’t last long.
- Use the GO as a tool to narrow results, and the default optimization model for primary backtest results.
- Use a unique data series rather than aggregated. A better way to confer strength is to use several of the highest performing data series at the same time, especially if they are consecutive.
- Research the 21 strategies in the forward test that have not triggered any trades.
- Run Strategy 25, X, and AI Strategy 6 in a live account.

Finally, I’ve also got some really exciting news to tease regarding a new newsletter. The author is one of our own and he’s already shared some really insightful posts. I think he has the ability to take this to a place that many of you have been asking for. Look for more information soon….

Please let me know if you have any questions or suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
