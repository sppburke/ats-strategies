---
title: 'The Mudder Report 3.0: 7/9/23 - 7/28/23 (Week 23-25)'
subtitle: 'The portfolio is up $42K YTD: The Hunt Is At A Crossroads '
date: '2023-08-02'
updated: '2023-08-07'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-7923-72823-week
slug: the-mudder-report-30-7923-72823-week
post_id: 135596999
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 2958
comments: 8
reactions: 3
description: 'The portfolio is up $42K YTD: The Hunt Is At A Crossroads'
cover_image: images/7c8007aa-31b0-4c4b-aa2c-f12b324c8670_1800x751.png
---

# The Mudder Report 3.0: 7/9/23 - 7/28/23 (Week 23-25)

*The portfolio is up $42K YTD: The Hunt Is At A Crossroads*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-7923-72823-week) · 2023-08-02 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

I also want to apologize for taking so long to get this out. I’ve never seen a market like this before, especially in August, so I’ve been trading more than usual. As you probably know by now Fitch downgraded US credit to AA+ from AAA. Traders' sold stocks and got into bonds (an odd move). Needless to say, the volatility has been on some other level.

Getting back to the Mudder Report…

### The Hunt Is At Another Crossroads

![](images/7c8007aa-31b0-4c4b-aa2c-f12b324c8670_1800x751.png)

*Man at the Crossroads (1933), fresco by Mexican painter Diego Rivera*

The goal of the Mudder Report is to track our best backtested strategies (optimized by frequency) **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**.

If I were to rank the reliability of strategy tests it would be:

1) Simulated live,

2) Market replay,

3) Backtest (tick level); and,

4) Backtest (standard).

In general, the more reliable the test, the more time it takes to run.

Nut: Forward tests take time, which is why you rarely see them posted. In fact, if you can find another trader that provides forward test results on strategies, I’ll comp you a month. Not only does it take time, but most people are in the business of trying to sell you a strategy so there’s no payoff in seeing the thing through. **Our goal is to actually find the holy grail of automated trade strategy**, so a forward test is a requirement in the process.

With that, let’s get into it…

A lot has transpired over the last 3 weeks. Here’s a monthly overview of strategy performance from the **forward test.**

![](images/2757ca45-998e-4777-8414-cc81070cdb42_2184x908.png)

*Forward test results; January 1, 2023 to July 30, 2023. Note, not all strategies started at the same time.*

**We were down $108K in July!**

> “Everyone has a plan until they get slapped in the face.” -Mike Tyson

One thing I hate, resent and find truly insulting, is when a financial advisor tells me that everything is fine when gains are tanking. I don’t care to listen to some word salad about ebbs and flows. I want to know what the plan is. What can I expect and when? So what if you’ve been slapped in the face, what’s your next move?!

With that said, and while **I am not a financial advisor in any way**, this is perhaps the most important Mudder Report I’ve written. We’re at a major crossroads. It’s the kind of crossroads we were at when we first started testing Strategy 10, only to find out that the ***calculation used to make each bar*** on the chart would greatly impact the accuracy of backtest results. It was at that point that we switched from range to minutes.

Today, I am making a similar revelation with regard to the ***frequency*** **of the chart’s bar formations**. In particular, I am saying, as we’ve known all along, that strategies are sensitive to changes in frequency (this is why we optimize), but it would seem that **some strategies are more sensitive to changes in frequency than others**? That is, some strategies may benefit from being updated every day, whereas others require no update at all.

If this is the case, then what does it say about the monthly numbers above? While strategies were started at different times, **none of the strategies (including those started in January) have been updated with the most recent optimization results.** I suppose in a perfect world we could have run both an ‘un’-updated and an updated portfolio concurrently—something to think about in the future.

One thing is certain, we went from being up $126K in the last Mudder Report, to up only $42K. Yes, we’re still up, but who can handle that kind of swing? Plus, we should be well over $250K by now.

Let’s go back to **analyzing the chart of monthly data above** because there’s a lot of information to unpack.

### What’s The Data Telling Us

It would seem, and this is only a hypothesis, that we are experiencing alpha decay of some kind. I cannot make this claim across the board, but in general.

The chart is color coded to highlight months with gains vs months with losses. Gains are colored coded in green, while losses are coded in red. I’m going to take a minute to walk through each strategy:

- Strategy 2 only had one unfavorable month in March. Strangely, it appears to be improving in performance. In July, it outperformed all other months combined. As a result, Strategy 2 is now the best performing strategy in the portfolio. This is also rather humbling because it’s one of the first (easiest/simplistic) strategies I published. What’s more, **I haven’t changed the frequency since the strategy was started.**
- Strategy 26 performed well in every month except July, where it really struggled. Perhaps this strategy would have benefited from a frequency update? Note, this is the only strategy to use HG, which is a contract with monthly (not quarterly) expiration.
- Strategy 41a is the belle of the ball for July. Up $42K in one month, the strategy now has the second highest net profit for the year even though we’ve only been trading it since April. Again, note, the time series parameter remained the same for the month of July. In other words, **we did not update the frequency in the month of July.**
- Strategy 43 also had a big month in July. It’s up $39K since starting in April with no change to frequency settings.
- Strategy 44 was the belle of the ball coming into July, but hit a wall in July. We know Strategy 44 is highly volatile, but this is unsettling. I’ll come back to Strategy 44 in a moment.
- Strategy 44b also performed well coming into July, but then hit a wall.
- Strategy 49 is volatile. It has a good January and February, but then started to perform poorly in March. Perhaps Strategy 49’s frequency needs to be updated with more regularity?
- Strategy 53 is perhaps the worst performing strategy. I’m not sure why we’re still tracking it, but it did perform well in January and February, which suggests it might benefit from more regular frequency updates.
- Strategy 56 is highly volatile as well. It is the only strategy that started with a negative month, but then corrected the following month, so I kept it in the portfolio.
- Strategy 57 is a bit of an anomaly. I believe it fell through the cracks in some way. For whatever reason, we stopped running it in May when we switched VPS providers. I’ll be adding this strategy back to the portfolio for August.
- Strategy 59 started off well in January and February, but has performed poorly ever since. Based on this performance, it is could be that Strategy 59 requires monthly (possibly weekly) frequency updates.
- Strategy 62 was just started in April. Again, it started well and then performed worse with time. This is another strategy that might benefit from more regular frequency updates.
- Strategy 63 stated in April. It performed poorly, but has been performing well ever since. I’ll continue to trade using the same parameters.
- Strategy 68 was just started in June, but it also performed well in July. I’ll continue to trade using the same parameters.
- Finally, Portfolio BQ123 started off well, but then started performing poorly around March.

What else can we say about the forward test so far?

- In general, January and February were favorable months.
- In general, March was an unfavorable month.
- In general, July was an unfavorable month.
- In general, the best strategies in the forward test are: 2, 41a, 63 and 68.
- In general, the worst strategies are: 26, 49, 53, and 56.

If we put it all together, I would say that I’m shocked at the volatility in performance, especially for July. I think January and February show that the strategies are, or can be, profitable regardless of the frequency (time period) while others can be very sensitive to changes in the time period.

In my opinion, strategies that are successful regardless of the frequency should be considered better or more valuable than strategies that need to be updated or optimized on a regular basis. In a perfect world, we could go back to see what would happen if we optimized all strategies in March and updated with the best performing frequency. We’ll never know, but we can prepare for August and be able to answer this question in September.

Note: Even though I’ll be on vacation in August, someone will be monitoring strategies in the forward test. ***I really want to do this in August because many instruments roll in September, which will likely influence results.***

### Upcoming Changes To the Forward Test

We’ve made a lot of changes for August. This Mudder Report will be used to document/journal those changes, which is the reason for the detail below:

- Strategy 2 - No change.
- Strategy 26 - Update. The current frequency/parameters are below. We’ll be keeping HG the same, but replacing RTY with ES, 53 minute.

![](images/bc5bef70-ff56-4299-8f64-051873260a5b_1433x97.png)

- Strategy 41a - No change.
- Strategy 43 - No change.
- Strategy 44 - Update. The current frequency/parameters are below. We’ll be changing to: ES, 58 minute; HG, 57 minute; NQ, 54 minute; and RTY 58 minute.

  ![](images/ab3d9eab-6a03-44b3-9cad-fe4b465e3f9e_1837x133.png)
- Strategy 44b - Update. The current frequency/parameters are below. We will be changing to ES, 58 minute; NQ, 30 minute.

![](images/567222bf-7a37-451c-9a3c-487956fa8983_1783x138.png)

- Strategy 49 Update. The current frequency/parameters are below. We will be changing to NQ, 55 minute; ES, 42 minute. Note: FDAX results are not included in total.

![](images/5f0a63e9-66f2-41c8-9e5b-1ef875cd1f15_1050x222.png)

- Strategy 53 Update. I’ll be taking Strategy 53 out of the portfolio altogether. It did not make it onto the most recent performance update.

- Strategy 56 Update. I’ll be taking Strategy 56 out of the portfolio altogether. While it did make it onto the most recent performance update, it was the only strategy to perform poorly in January, which was the beginning of the quarter. The strategy is also performing poorly and highly volatile. I feel it is unlikely that it will perform well if we make a change in the frequency/parameters.
- Strategy 57 Update. I’ll be taking Strategy 57 out of the portfolio altogether. It did not make it onto the most recent performance update.
- Strategy 59 Update. The current frequency/parameters are below. We will be changing to NQ, 52 minute; ES, 56 minute.

  ![](images/cfee29e9-1d47-49c1-8685-918742b0e4d9_1329x82.png)
- Strategy 62 Update. The current parameters are below. We will be changing to RTY, 55 minute; ES, 59 minute.

![](images/52680fbc-3478-4add-a282-c7999162d6e6_1334x83.png)

- Strategy 63 Update. I’ll be taking Strategy 63 out of the portfolio altogether. It did not make it onto the most recent performance update.
- Strategy 68 was just started in June, but it also performed well in July. I’ll continue to trade using the same parameters. While the strategy did not make the most recent performance chart, we’re going to continue to trade using the same frequency/parameters (2 contracts - NQ, 40 minute).
- Portfolio BQ123 Update. I’ll be removing this from the portfolio though it is likely that the strategies in the portfolio (mainly Strategy 7) were in need of more regular parameter updates as well.

We’ll also be adding the following strategies from the most recent performance report:

- Strategy 7: (ES, 48 min), (NQ, 29 minute), (RTY, 48 min), (YM, 44 min).
- Strategy 24: (ES, 36 min), (HG, 60 min), (NQ, 36 min), (RTY, 36 min).
- Strategy 25: (ES, 53 min), (NQ, 53 min)
- Strategy 28: (RTY, 52 min) - 2 contracts
- Strategy 29: (HG, 50 min) - 2 contracts
- Strategy 30: (YM, 30 min), (ES, 48 min), (NQ, 45 min)
- Strategy 32: (ES, 35 min) - 2 contracts
- Strategy 36: (ES, 35 min), (HG, 59 min), (YM, 35 min)
- Strategy 37: (GC, 3 min), (SI, 1 minute)
- Strategy 39: (ES, 10 min) - 2 contracts
- Strategy 40: (ES, 13 min), (SI, 1 min)
- Strategy 41: (NQ, 30 min), (YM, 13 min)
- Strategy 45: (ES, 48 min), (NQ, 48 min)
- Strategy 47: (NQ, 3 min) - 2 contracts
- Strategy 50: (HG, 29 min), (RTY, 51 min)
- Strategy 54: (NQ, 52 min), (ES, 26 min)
- Strategy 65: (NQ, 57 min), (ES, 59 min), (HG, 44 min)

All of these strategies, including the changes/updates are currently being tested in the forward test. I’ll have a similar review of each strategy at the beginning of September to see if these changes made a difference.

Going forward, I will also keep all strategies in place unless they get pulled after a quarterly review. I think this will help to better document the process/framework we’re building, which is evolving into something that may require weekly updates for some strategies and no updates for others.

### So What?

At a high level, we saw some strategies that performed well and others that did not. We’re leaving the strategies that performed well alone. Some of the strategies that performed poorly performed well at the beginning of the year and worse towards the end of the testing period. If that’s the case, we should see an improvement in August by updating those strategies to the most recent frequency.

For those that don’t know, you can do this for yourself as well. You can even update the strategy frequency on a daily basis if you want by using the NT8 Optimization Model. We only optimize the time series or frequency, not the parameters within the indicators. I’m currently using the walk-forward optimization tool on NT to see if it can help model out what ***daily*** optimizations might look like (thanks for reminding me about that tool Steve). My hope is to compare optimization models on Strategy 44 in September or October to see if those tests perform better over time. This might be especially beneficial for strategies that performed well in the beginning of the year.

I know there’s a tool on the market that auto-optimizes using the last 20 periods, but it optimizes based on indicator parameter, not the frequency. If anyone knows of a tool, please let know.

Meanwhile, we’ve developed a critical question that has the potential to drastically change the hunt: How important is the frequency of bar formation in performance results? I think it’s also safe to say, regardless of the answer, that those strategies that perform well regardless of frequency are closer to the holy grail than others; that is, **‘frequency sensitivity’ is a measure of strategy robustness**. To be clear, there may be other attributes that go along with highly sensitive strategies, so I don’t want to make any assumptions about overall performance, but it does seem that the higher the sensitivity, the lower the robustness or strength of the strategy.

### Housekeeping

A few of you have asked for a trading group of some kind on Discord or Telegram. I will not be doing that, but if anyone has a group they would like to share, please let me know or feel free to post in the comments below for others to see. I don’t want to lose any of you, but I know we are all on our own path and there are many resources on both Substack and the web in general that may be better for you. Likewise, if you have a resource/book/blog that you want to share with the group, please post it below as well. I’m also a big fan of [Adam Mancini's S&P 500 (SPX/ES Futures) Trade Companion](https://tradecompanion.substack.com/) and [Trading On The Mark](https://tradingonthemark.substack.com).

As some of you know, I’m personally using this newsletter to document our process and progress, so I’m talking to my future self. I know that my future self would ask the question—why aren’t you focusing more on forward tests? Looking at forward tests also helps to understand the limitations of the backtest. To that end, I’ll be winding down the strategy development portion of the hunt in the fall of 2024 (~100 strategies) — that’s a little over a year from now. The goal will be to transition to a greater focus on forward testing analysis and research like we’re developing in the Mudder Report. I know it seems like a ways off from now, but it’ll be here before you know it and I want to plant a seed for change now. If you have any suggestions, please let me know.

There’s a lot on deck for September and October to include:

1. 4 more strategies (convergence, divergence, regression and the first strategy to make use of 6 frequencies)
2. HWR strategy update
3. Update to the “election year” strategy
4. Preliminary answers to questions around frequency sensitivity
5. For those of you in the working group: my apologies for being MIA, but I’ll be making it up to you in August.

As I’ve said in earlier posts, I will be traveling and will not publish anything in August. I will be available to answer questions throughout the month, however, it might take a few days to respond. **All subscribers as of August 1 have received 1 month comped.**

The next strategy will be posted on September 1.

Until then, trade well.

Contact: AutomatedTradingStrategies@protonmail.com

---

💬 [8 comments](comments.md)
