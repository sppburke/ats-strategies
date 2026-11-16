---
title: 'The Last Mudder Report of 2023: ATS Forward Test (Simulated Live) Update '
subtitle: 'Forward Tests Are King '
date: '2023-12-26'
updated: '2024-02-26'
url: https://automatedtradingstrategies.substack.com/p/the-last-mudder-report-of-2023-ats
slug: the-last-mudder-report-of-2023-ats
post_id: 139925887
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
tags:
- simulation
wordcount: 2271
comments: 2
reactions: 7
description: Forward Tests Are King
cover_image: images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg
downloads:
- file: downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf
  source: https://drive.google.com/file/d/1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/view
- file: downloads/gdrive/65rev__1bycGqC5WdJzCxDw76E8UwoWV4sbfzmuY/65rev.zip
  source: https://drive.google.com/file/d/1bycGqC5WdJzCxDw76E8UwoWV4sbfzmuY/view?usp=drive_link
---

# The Last Mudder Report of 2023: ATS Forward Test (Simulated Live) Update 

*Forward Tests Are King*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-last-mudder-report-of-2023-ats) · 2023-12-26 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

![](images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg)

*Edouard Manet 053, The Races at Longchamp, 1864, Art Institute of Chicago*

### Forward Tests Are King

If I were to rank the reliability of testing methods on the simulation it would be:

1. Live Forward Test (live data on a live account)
2. Simulated Forward Test (live data on a simulated account)
3. Market replay Simulation (backtested on historical data)
4. High-order resolution Simulation (backtested on historical data)
5. Standard Simulation (backtested on historical data)

*For more detail on each of these tests, please see this [previous Mudder Report](../2023-10-03-the-mudder-report-40-forward-test/index.md).*

In general, the more reliable the test, the more time it takes to run. In other words, accuracy takes time. So there’s no way to get around it—**the best way to test strategies before going live is with a forward test,** using live data on a simulated account. I am fairly certain that one of the main reasons people lose so much money on the hunt is because they skip this critical step. Here’s a post I recently published on how to do it:

> **[How To Set Up Your Own Forward Test](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md)**  — Automated Trading Strategies, 2023-12-17
>
> Important: There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. Backtests are based on historical data, not real-time data so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live,

ATS was started three years ago, but the ATS forward test didn’t start until a year ago. I regret that. It is the single most important tool in our arsenal. A great way to learn from my error is to start your own forward test today. We started with only a few strategies and then continued to add more throughout the year. Today, I’m going to show you **the full year ATS forward test.**

Once we get the forward test results, then what? Well, we can see if the strategies really **are** profitable or if the backtest was faulty in some way. For example:

1. historical data may be corrupted
2. the optimization model may be flawed or over-fitted
3. bar formation frequency may be wrong or highly volatile

For the first time, we’ll be able to compare the one year forward test performance against the backtest performance from 1) the [original](../../../downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS%20Mudder%20Report%2C%20Q3%20Backtest%20Performance%20Chart.pdf "source: https://drive.google.com/file/d/1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/view") backtest period, *and* 2) the forward test period. I think you’ll find the results very interesting, especially since the strategy I’m going to use in the example is the **best performing strategy of the year** ***in the forward test***.

Now that we have 1 year of forward test data, it’s time to take the test to the next level. It’s time for a live test! A real live test. Not a test on a simulated account or a funded account, but a test on a real live account. Even if it fails, I think we’ll learn a lot from the process.

**The live test will begin on January 14, 2024—the day of our 3 year anniversary.**

What strategies are we going to use?

I don’t know yet, but it will be based on the results of the forward test. There will also be a six month embargo on the actual strategies being used (and why) as a control, but I *will* share performance information with all paid subscribers on a weekly basis. ATS Research will also help to validate.

Before showing you the best performing strategies in the ATS 2023 Forward Test, I’d like to ask you a question:

> **Poll:** How Should We Handle Updates To The Data Series (frequency of bar formation) For Each Strategy?
>
> - Update every 3 months
> - Never update after 1st optimization
> - Update once a year
> - Use 60 minutes for all strategies
> - Use 45 minutes for all strategies
>
> 16 votes · published 2023-12-26

I’ll be posting the Q4, 2023 Performance Report shortly after the new year. To read the Q3 Performance Report, click [here](../../newsletter/2023-09-27-automated-trading-strategies-q3-2023-6f7/index.md). We currently update the report every quarter (every 3 months), but I’m questioning the value of the process so I could really use your input.

Here’s a second question I could use your help with:

> **Poll:** Do You Think Sharing Strategies Hurts Or Helps Our Mission?
>
> - Hurts
> - Helps
> - Both, but helps more than hurts.
> - Both, but hurts more than helps.
>
> 20 votes · published 2023-12-26

Thank you for your input.

In addition to reviewing the forward test results, I’m also going to give you an **update on the election day strategy**: [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md), and [Strategy X](../../strategy-descriptions/2023-11-08-automated-trading-strategy-x/index.md).

Now let’s get into the forward test results.

### The Forward Test Is Evolving

These are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. Note, this does not cover all weeks of the year. December 15 was the last day of the 50th week of 2023, and as of today **we’ve captured 43 of those 50 weeks in the forward test.** Also note that strategy variations vary by instrument, data series, parameter setting and contract size. The chart below provides the: 1) strategy, 2) net profit, 3) start date (not all strategies were started at the same time); and, 4) trade count for all strategies in the forward test. I’ll also provide a quick overview of which instruments performed the best and which instruments—across the board—we’re going to stay away from in 2024.

The purpose of the Mudder Report 3.0 was to track real-time performance, **not to maximize performance.** In 2024, however, I will be tracking six additional forward tests aimed at getting a better understanding for how to maximize performance. Portfolio 1 will be the standard master forward test that we’ve been tracking for the last year, however, Portfolio’s 2 - 7 will focus on a specific category or type of strategy as follows:

- Portfolio 1: the standard master forward test based on backtest results from Ninjatrader’s historical data server
- Portfolio 2: standard forward test based on backtest results from Tick Data, LLC’s historical data (cleaned)

- Portfolio 3: top performing strategies (from 2023 forward test)
- Portfolio 4: worst performing strategies after being flipped (from 2023 forward test)
- Portfolio 5: AI Generated strategies
- Portfolio 6: HWR strategies or scalping strategies
- Portfolio 7: Best performing strategy from each instrument (from 2023 forward test)

I will share the performance of these portfolios with you in the Mudder Report.

<!-- paywall-break: everything below was behind the subscriber paywall -->

All tests will be based on one instrument: NQ. You’ll see why in a moment.

The following forward test represents Portfolio 1:

![](images/e015e60c-3c36-47c0-a9d9-f23d1d603c97_748x1460.png)

That’s a total of -$13K for the year on 12K trades. This does not include commission. What happens when we only look at NQ?

![](images/e18295dd-f32e-4df4-93d2-7a0f25eeb46e_733x1268.png)

NQ makes up a third of the total trades, and made $147K last year in the forward test. Strategy 44 wins the title of best performing strategy (by net income). It actually performed worse in the forward test than it did in the original backtest or the backtest over the forward test period. This could be because the forward test does not include all weeks of the year or slippage. Here’s an overview of performance:

- **Backtest (original backtest comparison):** If we look at the [September backtest](../../../downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS%20Mudder%20Report%2C%20Q3%20Backtest%20Performance%20Chart.pdf "source: https://drive.google.com/file/d/1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/view"), we would expect a net income of $97K on 228 trades with a profit factor of 1.53.
- **Backtest (forward test comparison):** If we look at the backtest over the same period as the forward test, we would expect a net income of $73K, 233 trades and a profit factor of 1.48.
- **Forward test performance:** What actually happened? Strategy 44 made a net income of $57K on 216 trades, and had a profit factor of 1.39. This is one of the few strategies that was forward tested for the full year.

Silver also did well, especially for Strategy 49:

![](images/56859eaf-9a56-4e7a-8739-a8e5467e2042_735x217.png)

RTY performed relatively well:

![](images/0566c268-c842-46ae-af70-6a82573dd40d_737x864.png)

BTC did well considering it was only traded on a few strategies:

![](images/12eb8589-c7f9-47c2-b75d-4c407ae0ce1c_742x220.png)

What we won’t be trading in 2024:

- NKD (down $75K),
- YM (down $22K),
- EMD (down $17K),
- MNQ (down $14K),
- HG (down $15K); and,
- ES (down $17K).

#### Strategy 73, Election Day Strategy Update

I also wanted to provide a quick update on [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md):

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

The election day strategy is largely based on the notion that the market goes up in election years due to massive spending. So far that notion is true. Is the Santa Claus rally over or will the trend continue?

Here’s a look at how I see the trend continuing into 2024.

![](images/6fe7b81d-d36e-417f-b4e4-7d923a32a847_2848x2038.png)

It’s hard to say, but the market’s been on a tear. I expected a little pullback after [blockages](https://www.ft.com/content/274fac45-7f38-493f-8ce8-7b7ea3e54ad0) in both the Suez and Panama Canal—either bottleneck could push up inflation—but that may have already happened.

### Follow Up On Next Steps From Previous Reports

This next part may seem tedious to some of you, but I need to close some of these open-ended action-items before the end of the year.

First, I want to give a quick update on [Strategy X](../../strategy-descriptions/2023-11-08-automated-trading-strategy-x/index.md) including the arb opportunity. The arb opportunity lasts for about a quarter of a second—so that is not the issue or an opportunity. The issue is skipped trades. Two live data streams, Rithmic and CQG, were getting very different results for the same strategy. CQG was getting better results than Rithmic. In particular, Rithmic was skipping trades altogether. This does not bode well for Rithmic, but all of this is a moot point because Strategy X had several bad days in a row. Net income is still positive, but highly erratic. It either does very good or very bad, which we should be able to take advantage of. Meanwhile, as promised if it failed, I’ll share the strategy with you below so you can study it for yourself. Scroll to the bottom of the post for the download.

**Now, let’s close out some action items from the last Mudder Report:**

- **Action:** Set up a test for both historical and live data based on at least three different data providers. In particular, we want to see if 1) ‘cleaned’ historical data makes a difference in backtest results and 2) there might be an opportunity to arb live data between providers. If there is, it won’t last long.

  - The opportunity was non-existent, especially without the ability to be more surgical with trade price.
  - We’ll be conducting a backtest using cleaned historical data to see if it yields better forward test results.
- **Action:** Use the GO as a tool to narrow results, and the default optimization model for primary backtest results.

  - This is currently being used in development of strategies as a way to narrow down on a set of variables to run in the brute force model.
- **Action:** Use a unique data series rather than aggregated. A better way to confer strength is to use several of the highest performing data series at the same time, especially if they are consecutive.

  - Current forward tests are focused on this strategy. **This is the new standard.**
- **Action:** Run Strategy 25, X, and AI Strategy 6 in a live evaluation/funded account.

  - All three strategies were run on a live evaluation account.

    - Strategy 25 had the worst performing days of the year and the account blew up.
    - Strategy X, our rising star, experienced a number of issues. Not only did the strategy blow up *a few times*, but the net income from Rithmic was always lower than it was from Ninjatrader or CQG. This was not due to price slippage in the traditional sense, but skipped trades. One would think it was a liquidity issue if they weren’t running concurrently, but I digress. At present, Strategy X, which was Strategy 65 in reverse, is the latest unicorn to impale the hunt. But, all is not lost. The strategy has some interesting characteristics that I’m studying.
    - AI Strategy 6 hasn’t taken a trade since the evaluation started, which is odd.
  - Net/net, we’re a bust on all three, but we’re better for it and we’ve got a few coals left in the fire:

    - a true live test in January. I think this will give us the ability to track the performance of a strategy without restriction. If it fails, we’ll know it was due to the strategy’s true live performance. Look for more details about the live test in the coming weeks. My hope is to start the test on January 14, but that is not a hard date.

We learned a lot in 2023 and we’ve got a lot on deck for 2024!

If you have a background in pattern recognition I’d like to talk to you.

Please let me know if you have any other questions or suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com

---

### Download Strategy X for NinjaTrader 8 (C#):

### Click [Here](../../../downloads/gdrive/65rev__1bycGqC5WdJzCxDw76E8UwoWV4sbfzmuY/65rev.zip "source: https://drive.google.com/file/d/1bycGqC5WdJzCxDw76E8UwoWV4sbfzmuY/view?usp=drive_link") To Download Strategy X

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

💬 [2 comments](comments.md)
