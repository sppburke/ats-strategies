---
title: 'The Mudder Report 4.0: Forward Test Update & The Challenges of Working With Market Simulators?'
subtitle: 'The forward test has evolved; we’ve gone from ~35 strategy variations in the forward test to ~120. '
date: '2023-10-03'
updated: '2023-10-04'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-40-forward-test
slug: the-mudder-report-40-forward-test
post_id: 137620604
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
strategies:
- '73'
wordcount: 1474
comments: 0
reactions: 0
description: The forward test is growing; We’ve gone from ~35 strategy variations in the forward test to ~120.
cover_image: images/photo-1638544581890-92e56a3cfc85-4fa7bec288.jpg
downloads:
- file: downloads/gsheet/ats-forward-test-ending-9-29__1JoYpoTSyp9cJ9kwzVs4YU3FB_uzY38q_RKKg3UfBmas/ATS Forward Test Ending 9_29.xlsx
  source: https://docs.google.com/spreadsheets/d/1JoYpoTSyp9cJ9kwzVs4YU3FB_uzY38q_RKKg3UfBmas/edit?usp=sharing
---

# The Mudder Report 4.0: Forward Test Update & The Challenges of Working With Market Simulators?

*The forward test has evolved; we’ve gone from ~35 strategy variations in the forward test to ~120.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-40-forward-test) · 2023-10-03 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

![](images/60b47be9-c15a-4981-a279-527f555f01ff_1920x979.jpg)

*Edouard Manet 053, The Races at Longchamp, 1864, Art Institute of Chicago*

### The Mudder Report is Evolving

If I were to rank the reliability of strategy tests on the simulation it would be:

1. Live Forward Test - Live data using a live account. Provides the best data to use. No part of this test makes use of a simulation, however, you run the risk of losing your entire account, so the risk is great.
2. Simulated Forward Test - Live data using a dummy or simulated account. Provides the most accurate data you can use before going live. The account is simulated, so there’s still some degree of market risk, but there’s no risk of losing your account.
3. Market replay simulation - Provides greater accuracy than high-order resolution, but lower accuracy than the use of real-time data.
4. High-order resolution simulation - Provides less accuracy than market replay, but greater accuracy than the standard simulation.
5. Standard simulation - Provides the fastest results in exchange for lower accuracy. This is only an issue where detail is required. For example, a strategy that uses daily data is going to require less detail than a strategy that calculates bar data every 5 minutes. You still need to verify the trade matches the command.

For an overview on the difference between high-order resolution and standard simulation, click [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?understanding_historical_fill_.htm).

#### Which one is best to use?

I think we can all agree that the best is always live, but it also puts your capital at risk. Second best is to conduct a simulated live forward test, but how do you decide which strategies to forward test?

Our process has evolved over time. Today ATS uses the ***standard simulation to find strategies for the simulated live forward test***. You can read more about how to start your own forward test [here](../../newsletter/2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md).

In general, the more reliable the test, the more time it takes to run. That’s the conundrum. In other words, **backtest risk decreases with accuracy**. In the same way that the hunt for faster, low-latency data fueled the hunt for ML tools that can predict the future, the pinnacle of the simulation is to approach reality as much as possible, without having to trade live. This is why we’re running a forward test using live data on a dummy account.

Before sharing the results of the forward test, I want to talk a bit about backtest risk and the challenges of working with an equity simulator.

### Working With Market Simulators? Verify, Verify, Verify

![a couple of black cats sitting next to each other](images/photo-1638544581890-92e56a3cfc85-4fa7bec288.jpg)

*Photo by [Viktor Talashuk](https://unsplash.com/@viktortalashuk) on [Unsplash](https://unsplash.com)*

Backtest risk is a catchall for anything that creates a divergence between the backtest and what actually happened or the backtest and what you expect to happen. This includes:

1. alpha decay/changing markets
2. inaccurate historical data
3. inaccurate data pulls
4. inaccurate bar calculation

I recently published [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md). The results are based on a standard backtest, however, we’ve eliminated 75% of the backtest risk (nothing we can do about alpha decay). That includes correcting for an inaccurate data pull, which is what was happening in [Strategy 46](../../strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md) (its predecessor). That doesn’t mean the strategy will perform the same in the future — there’s always risk, especially when trading futures — but that risk is not associated with the simulation.

So, the lesson of Strategy 73 (and its predecessor 46), is to always verify with trade data. It exposes a truth about working with market simulators that we should all be mindful of.

Here’s an interesting conversation between Peter Brown (Renaissance Technologies) and Raj Mahajan (Goldman Sachs)

[▶ YouTube video (hWX8V9KSZM8)](https://www.youtube.com/watch?v=hWX8V9KSZM8&t=745s)

The most relevant segment is around 10 minutes in. Brown recounts his early days with Renaissance Technologies. He says that after he studied the trading system he realized "***the equity simulator made money, but the trading system lost money.***"

Sound familiar?

So Brown thought about ways to improve the code in the simulator.

He asked the coders: “***How are you going to be sure that the trading algo produces the same answers as the simulator?*** “

The coders said, “That’s not a problem. We’ll just read over the code very carefully.”

“At that point”, according to Brown, “I realized what the problem was. **You can’t verify if a computer program gets the right answer simply by reading it over.**” So he and his partner rewrote the entire equity system.

If you were to ask the creators of NT8 the same question asked by Brown, they would most likely point you to the page: [Discrepancies: Real-Time Vs. Backtest](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?backtest_a_strategy.htm), which is a good reference point, but it’s primarily focused on explanations rather than fixes.

In the end, the best way to verify if an automated system gets the *right* answer is to analyze the trade data, not the code. In fact, this is the ***only*** way to verify.

To be clear, a backtest is based on historical data that is often flawed. The further back you go, the more detail is lost, and the more flawed it becomes. There is no way to get around that unless you have a team of people cleaning data and you have a large amount of memory for trade objects. The only way to get around the inherent challenges of the simulation is to use actual live data instead of historical data in a forward test. The results are still hypothetical, but you don’t have to worry about the simulation’s ability to store and recall historical data.

Now, let’s get into the forward test.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### The Simulated Forward Test

These are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. Note, this does not cover all weeks of the year. September 29 was the last day of the 39th week of 2023, and as of today we’ve captured 32 of those 39 weeks in the forward test.

The hope has always been to grow the forward test to the size of the [backtest](../../newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md). **That hope is now a reality.** For the last two weeks almost all of the strategy variations listed in the backtest have been tracked in the forward test. We’ve gone from ~35 strategy variations in the forward test to ~120.

Strategy variations vary by instrument, data series, parameter setting and contract size. Each of the 120 strategy variations roles up into 36 strategies. This will give us a good understanding for which strategy variations and instruments have the best performance.

When I first started the Mudder Report, the goal was to find a group of strategies to trade at the end of the year, so I removed strategies that were performing poorly. I listened to your suggestions and I think we’re better for the change.

#### How To Maximize Performance

The purpose of the evolved Mudder Report is to track real-time performance, **not to maximize performance.** Those goals were conflated in the past and I don’t think the final output served us well.

If you want to select a portfolio of strategies to maximize performance, the next step is to take the best performing strategies (by strategy and instrument), set up a forward test of your own, set up a selection process (highest net profit, highest profit factor, lowest drawdown), develop a risk management program based on a set of attributes (percentage of profitable trades, trade count and profit factor), assign contract sizing and develop a stop loss/take profit program to wrap it in. It could be unlimited on both sides or limited on one side or the other.

Note, strategies are started at different points throughout the year. The first column is the strategy, second is the net profit, third is the start date and fourth is the strategy end date. You’ll also find a **break down by** **instrument**. This is by far my favorite chart. Some instruments perform well across the board, while others perform poorly across the board, regardless of strategy. It’s also interesting to note which strategies/strategy variations (new and old) performed well over the last two weeks.

These are fun times…

Please let me know if you have any questions or suggestions.

Contact Celan at AutomatedTradingStrategies@protonmail.com

Click on the link below to access the forward test.

[ATS Forward Test Performance](../../../downloads/gsheet/ats-forward-test-ending-9-29__1JoYpoTSyp9cJ9kwzVs4YU3FB_uzY38q_RKKg3UfBmas/ATS%20Forward%20Test%20Ending%209_29.xlsx "source: https://docs.google.com/spreadsheets/d/1JoYpoTSyp9cJ9kwzVs4YU3FB_uzY38q_RKKg3UfBmas/edit?usp=sharing")
