---
title: Stop Press! New Q2 Backtest Results Posted
subtitle: Plus New Best Practice For Running NT8 Strategy Analyzer
date: '2023-07-22'
updated: '2023-07-22'
url: https://automatedtradingstrategies.substack.com/p/stop-press-new-q2-backtest-results
slug: stop-press-new-q2-backtest-results
post_id: 135356314
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 955
comments: 1
reactions: 4
description: Plus New Best Practice For Running NT8 Strategy Analyzer
cover_image: images/photo-1533742173920-8f24563546c8-12f38ea939.jpg
downloads:
- file: downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png
  source: https://drive.google.com/file/d/1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/view
---

# Stop Press! New Q2 Backtest Results Posted

*Plus New Best Practice For Running NT8 Strategy Analyzer*

> [Original post](https://automatedtradingstrategies.substack.com/p/stop-press-new-q2-backtest-results) · 2023-07-22 · Newsletter · paid subscribers

> ***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*
>
> ---
>
> ![man holding black power tool](images/photo-1533742173920-8f24563546c8-12f38ea939.jpg)
>
> *Photo by [NICO BHLR](https://unsplash.com/@nicobhlr) on [Unsplash](https://unsplash.com)*

***B***acktests—can’t live with them, can’t live without them. They are the bane of my existence when it comes to strategy selection, and yet I live by them. Why? It’s the best tool we have (for now). But, in the same way that a gold detector can give false signals, so can the backtest.

I use each backtest (click [here](../../../downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2%20ATS%20Performance%20Update.png "source: https://drive.google.com/file/d/1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/view") for updated Q2 backtest) as a way to select which strategies to run in the forward test. Some forward tests have been successful, others haven’t. *For more information about the forward test please reference the latest Mudder Report.*

As we learn more about which strategies are successful in the forward test, it also gives clues about which best practices to adopt in the backtest. Still, there are issues. I thought I’d experienced them all, but little did I know last Sunday that I would have a new issue at my door.

What’s the issue?

The data source.

NT8 pulls data and stores it on your local computer every time you run a backtest. The process speeds up the analysis. I knew this. What I did **NOT** know is that this data can become corrupted so you need to “re-pull” data from NTs server every day in order to ensure you have the most “accurate” data for the backtest.

How do you you do this?

Emily, from NTs scripting support team, provided the following instructions:

<!-- paywall-break: everything below was behind the subscriber paywall -->

*In order to start with a clean slate of historical data in your database for testing, please try the following (you may revert back to your previous set of historical data after these steps if you'd like):*

1. *Shut down NinjaTrader*
2. *Open a file explorer window and navigate to the Documents\NinjaTrader 8\db\ directory*
3. *Rename or temporarily move the following folders to another location (such as your desktop):*

   - *cache, day, minute, tick*
4. *Launch NinjaTrader and connect to only your NinjaTrader connection*
5. *Run the backtests*

We followed Emily’s advice and found that in some cases the results were quite different from the backtests reported in the most recent update. The performance chart has since been updated with [new backtest results](../../../downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2%20ATS%20Performance%20Update.png "source: https://drive.google.com/file/d/1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/view"). Overall, however, the net change to the total portfolio was minimal.

When I asked about why this corruption occurs, I was told that it has something to do with the way in which data is stored locally on your computer as opposed to NT’s servers.

**So I’m going to suggest that you clean your database file every day if you run backtests to ensure you have the best data.** I’ve noticed larger discrepancies for instruments that have a monthly contract expiry.

Again, the changes made to the total portfolio are minimal since most of the backtest concentrates on equity futures except HG. In fact, there were no changes made to the strategy overview below:

- *All strategies on the [updated Q2 performance chart](../../../downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2%20ATS%20Performance%20Update.png "source: https://drive.google.com/file/d/1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/view") have a net profit of at least $10K for the year and a profit factor of 1.50 (except for Strategies 1 & 5).*
- *Strategies [44b](../../strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md), [47](../../strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md), [54](../../strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md) and [65](../../strategy-descriptions/2023-04-15-automated-trading-strategy-65/index.md) all have a win rate higher than 90%. I will note that Strategy 47 has an unlimited stop loss and no take profit; the win rate is organic. Those of you that subscribe to the newsletter know what that means. In the past, I’d overlooked this strategy due to the low trade count so I’m looking forward to testing it in the forward test.*
- *Strategies [45](../../strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md) and [51](../../strategy-descriptions/2022-07-15-automated-trading-strategy-51/index.md) have the highest profit per trade at $3,588 and $2,210, respectively.*

There is one strategy variation that showed up that wasn’t there before and I wanted to take a moment to call it out here. Take a look at Strategy 65 (NQ). It has the highest profit factor of all strategies. While the net income is low at $11K it has a win rate of 98% and made 116 trades over the year. While the low drawdown and high profit factor don’t tell us anything about MAE or the strategy’s volatility, it does tell us that at the end of the day, regardless of the MAE, this strategy is profitable. It’ll be interesting to see how Strategy 65 (NQ) plays out in the forward test since it also uses a volume based chart.

As a final note, it is important to remember that forward test data is far superior to backtest performance results. Again, we use backtests to find strategies to run in the forward test. If a strategy has forward test results, good or bad, I would trust those results over the backtest every day and twice on Sunday.

Please let me know if you have any questions and most especially if you have any difficulty duplicating backtest results.

AutomatedTradingStrategies@protonmail.com

---

*Resources:*

*For more details on loading historical data and when NinjaTrader downloads historical data, please see the following help guide page:\
https://ninjatrader.com/support/helpGuides/nt8/loading_historical_data.htm*

*For more details on loading historical data and when NT downloads historical data, please see the following help guide page:\
https://ninjatrader.com/support/helpGuides/nt8/loading_historical_data.htm*

*Another good resource is the following forum post which goes over how data is stored live vs from Nt’s server:\
https://ninjatrader.com/support/helpGuides/nt8/index.html?how_bars_are_built.htm#UnderstandingWhyAChartCanLookDifferentAfterReloadingHistoricalDataFromTheServer*

---

💬 [1 comment](comments.md)
