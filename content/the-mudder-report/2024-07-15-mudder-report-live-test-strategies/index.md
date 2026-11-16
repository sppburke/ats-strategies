---
title: 'Mudder Report: Live Test Strategies & Q3 Forward Test Update '
subtitle: 'The 2024 Q3 Forward Test made $381K over the last two weeks on 1,525 trades. '
date: '2024-07-15'
updated: '2024-07-16'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-live-test-strategies
slug: mudder-report-live-test-strategies
post_id: 146162297
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 2036
comments: 2
reactions: 1
description: The 2024 Q3 Forward Test made $381K over the last two weeks on 1,525 trades.
cover_image: images/2062a9b4-39d1-42d0-9b72-e293dd7b95e8_1456x742.webp
---

# Mudder Report: Live Test Strategies & Q3 Forward Test Update 

*The 2024 Q3 Forward Test made $381K over the last two weeks on 1,525 trades.*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-live-test-strategies) · 2024-07-15 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future (good or bad)—that’s what makes the hunt for the holy grail so difficult. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

A few weeks ago I published the results of the Live Test.

> **[ATS 2024 Live Test Final Tally: Up 196% after Six Months and 42 Trading Days](../../ats-research/2024-06-18-ats-2024-live-test-final-tally-up/index.md)** — Automated Trading Strategies, 2024-06-18
>
> Important: There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. Backtests are based on historical data, not real-time data so the results shared are hypothetical, not real. Forward tests are based on real-time data, but past performance is never indicative of future performance. There are no guarantees that any performance will continue in the future. This is why trading futures is extremely risky and the results you see here are not typical. If you trade futures live,

I won’t go into the results or the psychology behind running certain strategies in the Live Test since I did that in the update referenced above. In this post I want to review the actual strategies ***used*** in the Live Test. In particular, I’m going to review:

- which strategies were used in each segment of the live test. In total, I updated the portfolio five times.
- what changes were made to the Q3 Forward Test based on lessons learned from the Live Test.
- which strategies are performing well in the first two weeks of the Q3 Forward Test based on these changes. In total, the Q3 Forward Test made $381K over the last **two weeks**. I’ve never seen numbers like this before, but I’ve made a lot of changes as well and we’ll review what those changes are below. *Note: ATS Subscribers can find the **Q3 Forward Test portfolio** at the bottom of the [Strategy Description](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) page.*

Now, let’s get into the strategies used in the Live Test.

### Live Test Strategies

These are the strategies (strategy #, time series, instrument, parameters) I started with in the January/February time frame:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/2b2c8d50-1f7b-4d12-bb43-bc700696ff4a_720x202.png)

Note, the only instrument used is NQ, one of the most volatile instruments in the futures basket. I’m not sure what I was thinking here (they are all traded on the same account), but for the most part the strategies didn’t bump up against/wash one another out. Strategies 32, 15c, 77c, 7 and 62 all have rare triggers (core strategies), while most AI generated strategies (denoted as “AutoStrategyX”) trigger trades every day. *For an overview of core vs non-core strategies read [this](../2024-03-10-live-test-update-were-up-20k/index.md) Live Test Update.* After a few over-exposure lessons, I added MNQ on March 20th. This was the updated portfolio:

![](images/86f6223a-7953-46f6-b2c0-cd9656478f98_720x564.png)

At this point, the portfolio was composed of 20% core and 80% non-core strategies; that is, 20% of the portfolio wasn’t as sensitive to changes in market fluctuations and 80% of the portfolio was highly dependent on a **long** market. To read more about where I was at this point, read [this](../../newsletter/2024-02-26-ats-live-test-update-2/index.md) Live Test Update.

In May, I decided to pull back and condense the number of strategies enabled so the portfolio turned into this:

![](images/aade7fdd-5d47-43cf-acc4-0d60f10913c3_719x279.png)

You can read more about the thought process for this change [here](../2024-04-15-live-test-update-a-renewed-focus/index.md). And, here’s a quick quote from that post in summary of the changes made:

> It can be tempting, especially after a big win in the forward test portfolio, to run as many strategies as possible, but issues arise with regard to conflicting trades (on the same instrument), prioritization and account drawdown. What begins as a desire to hedge can turn into an [irrational](../../strategy-descriptions/2023-12-11-automated-trading-strategy-76-part/index.md) addiction for more trade action followed by overexposure and regret. At some point, I had to realize that I was putting my desire to ‘trigger a position’ ahead of my desire to make the most profit.
>
> [Live Test Update: A Renewed Focus On Strategy Performance & Anomalous Markets](../2024-04-15-live-test-update-a-renewed-focus/index.md)

So I went from running 29 strategy variations to only 15 as a way to focus on those strategies with the strongest signal.

Two weeks later, in an attempt to continue digging myself out of the Day 14 hole, I also became more *granular* about what side of the strategy (long/short) was performing better and decided to run Strategy 32, long side only. As you can see, at this point I was only trading MNQ and ES.

![](images/150c515e-e24e-404a-8b7e-d21a31e5d035_898x218.png)

Finally, in the last leg of the test I switched to the following:

![](images/bc2a072a-9bde-4b10-9fbe-b42f9c904e01_720x589.png)

In addition to ES and MNQ, I’m also trading NQ, RTY, NG, and HG. The goal for the next Live Test is to run more instruments on more strategies using various time periods to help diversify trade opportunities on stronger signals. Needless to say, the Q3 Forward Test contained more instruments and strategy variations than ever before.

### Q3 Forward Test Update

So we learned a lot of lessons from the Live Test and it’s already paying dividends. In addition to adding more instruments, I also:

- Removed all strategies that did not perform well over the last 6 months.
- Created individual accounts for each strategy variation (Strategy/Instrument/Data Series/Parameters). Unfortunately NT8’s trade performance data does not have data series and parameter data so we lose that data every quarter. The only way to make sure we collect this **very important information** is to include it **in the account name**. So instead of all strategy variations funneling into one Strategy account, **each variation has its own account**. This is a tedious process, but necessary. If anyone knows of a better way to do this and/or is working on a platform that captures this level of trade metric, I’d love to hear it.
- Added more **low volatility** instruments.
- Adding instruments with a **high dollar value per tick**. These instruments have been shown to be less volatile since tick movements are made in higher increments.
- Added the reverse of [Strategies 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) and [AIStrategy 9](../../newsletter/2023-11-16-automated-trading-strategy-75-development/index.md). Both performed exceptionally bad in Q1 and Q2 of this year so I want to see what happens if we reverse the command structure.
- Added Strategies 4b and 4c to the forward test. Strategies 4b and 4c are variations on 4a. To read more about what these strategies are and where they came from, click [here](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-4-restoration "not in this archive: the post was deleted from the site (HTTP 404 on 2026-11-16)").
- Added [Strategy 84](../../newsletter/2024-06-29-automated-trading-strategy-84-dormancy/index.md) (time filter) on multiple contracts optimized by time of day, including RTY, SI, MES, QO, MNQ, MES, M2K, ES, HG and BTC. My hope is to create time of day filters for all strategies in the Q4 portfolio.

As a final note, each strategy is set to **honor a trade signal up to five times**. This is different from quarters in the past where all strategies were enabled (by default) to only trade one contract per strategy. So even if another trade opportunity triggered from the same strategy, the strategy would not take the trade. This quarter, I’ve changed the settings to take the trade opportunity up to five contracts per account. This has greatly increased the position size of certain strategies, especially AI generated strategies. And, if we make the assumption that each successive trigger is stronger than the next, it also has the effect of scaling up based on what is generally a stronger signal.

I was amazed at the first week of forward testing. In total, the forward test made a record $520K on 625 trades; that’s $838 profit per trade and a profit factor of 11.45. That happened in ***one*** week. If we were sitting eyeball to eyeball right now, I’d be leaning in hard. ***These are highly unusual results.***

I wasn’t going to start with the 4th of July holiday week as the first week in the Q3 Forward Test because holiday weeks generally aren’t the best weeks for ATS strategies, but this quarter was **very** different. Here’s an overview of individual strategy activity over Week 1.

![](images/a1ac2e2c-75fd-4e78-adf2-7f1bd5746c4b_1921x2048.png)

*Week 1 Q3 Forward Test*

I think the reason it did so well is because there are three big changes to this portfolio:

1. this is the first time I’ve used forward test data to create a forward test.
2. this is the first time I’ve allowed a strategy to trigger a trade while already in a position.
3. the portfolio is more diverse by instrument, time of day, and data series (tick/minute), risk management plan.

From a record-keeping perspective, I’m also able to drill down on the exact version of the strategy that is performing well. Instead of funneling the performance of all variations into one sim account, I’m including the variation details in the sim account name. By doing this, I’m able to see which variations have the most trade opps, highest profit factor, highest net profit, etc.

Of course this is only one week, so I couldn’t wait to see what happened in Week 2.

Well, in Week 2 things didn’t go so well. In total, the forward test **lost** $124K on 918 trades, with -$135 loss per trade. Of the 98 strategies enabled, only 48 were profitable. Here’s an overview of strategy performance in Week 2.

![](images/2dc63959-661e-457f-a74e-a95e936334d2_1336x2048.png)

*Week 2 Q3 Forward Test*

Looking back on the week, the market performed well on Monday, Tuesday and Wednesday and then tanked on Thursday after the CPI report came out. Most of the week’s losses occurred on Thursday as well, which shows there’s a positive bias to an upward trending market, especially for non-core (mostly AI generated) strategies.

Yes, the portfolio gave back $124K last week, but that’s not bad after a $520K week, especially if that’s the extent of the drawdown. What I’m even more interested in is which strategies performed well in both Week 1 *and* 2.

This chart provides an overview of weeks 1 and 2 combined:

![](images/a29a6ef4-1aea-4d74-b69b-6ab2cae1affd_1125x2048.png)

*Week 1 & 2 Q3 Forward Test*

Over the last two weeks, the forward test made $381K on 1,525 trades or $250/trade. In total, 106 different strategy variations were triggered and 71 were profitable over the given period.

#### Final Thoughts & Next Steps

Based on the results from the last two weeks, we’re on the right track. What I like most about these results is the level of detail we have about which variation of the strategy is being run. Not only do we know the strategy, but we know the instrument and the data series used on that strategy. This level of detail required the creation of a different sim account for each strategy variation (at least it does for NT8), but I think the effort is worth it. I’m really looking forward to the insights it provides.

For example, AIStrategy13_NQ9min made $13K over the last 2 weeks, however, AIStrategy13_NQ1min lost $20K. Before, the performance of both was flowing into the same account for AIStrategy13. Now, we can see that AI Strategy 13 run on NQ on a 9 minute chart is actually much more profitable than it is if run on a 1 minute chart. For some, this means the strategy lacks robustness. Others see it as a testament to the importance of the time series. Either way, it is the same strategy with two very different results and I’m excited to really be able to see which variation is creating the best/worst results.

Where do we go from here? Next steps include:

- identifying **which strategies** performed well on Thursday, [July 11](https://www.investopedia.com/dow-jones-today-07112024-8676382) a day that the NASDAQ shed 2%. I also want to research **which instruments** performed well.
- conducting a profit factor analysis: net profit only tells one part of the story.
- identifying strategy variations with an MAE less than $500: If I were to weight the importance of certain performance indicators on the selection process I would say MAE is second only to profit factor. A strategy can have a high net profit and a high number of trade opportunities, but only strategies with a low MAE get my attention.
- identify which bar types are performing better than others (minute vs tick).
- identify which frequencies (high/low) are performing better.

Things are really starting to click guys. I can’t wait to see what the next two weeks bring. Please let me know if you have any questions. Due to the time of year, it may take a few days for me to get back to you.

Contact: Celan at AutomatedTradingStrategies@protonmail.com

---

💬 [2 comments](comments.md)
