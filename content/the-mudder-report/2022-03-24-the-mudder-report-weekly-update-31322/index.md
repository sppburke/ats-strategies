---
title: 'The Mudder Report: Weekly Update 3/13/22 - 3/18/22 (NT8 Week 12)'
date: '2022-03-24'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-31322
slug: the-mudder-report-weekly-update-31322
post_id: 50843886
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1972
comments: 0
reactions: 0
description: We're at a crossroads...
cover_image: images/06526f75-df23-4d7f-b58f-d27838443287_1245x916.png
---

# The Mudder Report: Weekly Update 3/13/22 - 3/18/22 (NT8 Week 12)

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-31322) · 2022-03-24 · The Mudder Report · paid subscribers

*There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

### This is the Mudder Report for the week: 3/13/22 - 3/18/22

![](images/62796770-a026-48b4-923b-0416480e4f2c_1266x751.png)

****Note: only strategies with more than 2 trades for the week are included in the Mudder Report.****

This is the 18th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the reporting structure.

Just like our annual backtest updates that happen every two months (click [here](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md) for the January update), we’re looking for consistency, but at a more granular level. The goal of this weekly series is threefold:

- to compare weekly stats against annual stats
- to develop a rubric/framework for a weekly ***strategy selection process***
- to test backtest results against actual results

### Test Development

At the end of 2021 we looked at the first 8 weeks of the Mudder Report’s weekly analysis. The observations that came from that analysis can be read in the post: [Mudder Report Analysis](../2022-01-09-mudder-report-analysis/index.md). The most salient observation made was that our original selection criteria was flawed. As a result, we decided that our new selection process should be based on any one, or all, of the following:

1. **trends in net income** from the previous week
2. the **strength of the trend** as measured by profit factor
3. the **individual profile** of the strategy
4. weekly historical **comps**
5. certain **economic announcements** from central banks

These are the strategies we ran to test these observations:

1. Test 1: Run all strategies and compare against the prior week.
2. Test 2: Run all negative strategies with a low profit factor.
3. Test 3: Run all strategies with just one positive net profit week.
4. Test 4: Run all strategies with at least two weeks of positive trending data and a high profit factor.
5. Test 5: Run strategies based on individual performance, i.e. weekly trends, etc.

Over the past few months we:

- Turned Test 1 into an observation that we will report on every week.
- Ruled out Test 2, 3 and 4.
- Added three additional tests: 6, 7 and 8.

So last week we ran: **Tests 5, 6, 7 & 8 again:**

- **Test 5** is based on the individual performance of the strategy. We ran Strategy 10 again with 5 contracts. We also ran Strategy 14 on MNQ with 5 contracts.
- **Test 6** is based on strategies that performed well in NT week 8, which was a rough week for equity markets in general. We know these strategies **aren’t skewed positive.**

- **Test 7** is based on a list from a cross-reference between observations made in a review of [annual thumbnail charts](../../ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md), [a recent Mudder Report](../2022-02-21-the-mudder-report-weekly-update-02132022-e8d/index.md) and the [January Review](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md). These strategies share a similar profile as Test 6, but they also passed the annual review (which confers a certain level of consistency upon them) and share a steady upward trend supported by a relatively low drawdown.

- **Test 8 is based on the performance of Strategy 10.** It might be that Strategy 10 GC will always do well in declining or highly volatile equity markets. In other words, for Test 8 we ran Strategy 10 (NQ) and Strategy 10 (GC).

This is how each test performed in the prior week (NT Week 11):

![](images/4109f556-1684-4f2a-86b5-2cf1e2cc057d_881x268.png)

And this is how the same tests performed last week (NT Week 12):

![](images/3f8729e4-d413-47c9-b6ef-508126fc50df_914x262.png)

- All tests performed well this week, but not as good as last week.
- On the whole, portfolio net income increased from $114K to $242K in the prior week, and then decreased to $137K last week. We had every expectation that last week would be our best week ever. While it was a good week, it wasn’t as good as the prior week. I believe this is because the volatility caused by the war in Ukraine peaked in Week 11. Still, in total all three weeks made a little less than $600K.
- Strategy 10 continued its hot streak, but Strategy 14 (MNQ) did not. Still, Test 5 performed well at $39K.
- Test 6 was up $18K.
- Test 7 has many of the same strategies as Test 6 and was up $10K.
- Test 8 also performed well. In total, the test made $9K.

### Test 9: Virtual Server Feeding Collective 2

![](images/06526f75-df23-4d7f-b58f-d27838443287_1245x916.png)

****Stańczyk during a ball at the court of Queen Bona in the face of the loss of Smolensk***, by [Jan Matejko](https://en.wikipedia.org/wiki/Jan_Matejko) finished in 1862.*

Two weeks ago we introduced Test 9. The goal of the test is to compare the difference between a strategy backtest and live trading. As I told you a few months ago, we’ve hired someone to set up strategies on Collective2. The strategies are private because it is not our intent to sell subscriptions on them. Instead, the plan is to use them to test the accuracy of our backtests in real-time.

This is perhaps the most important test we’ve conducted. As a result, it merits more attention than all other tests. And, based on preliminary results it would appear that the results of our backtest are not duplicating in real trades. This is not the case for all strategies, but it ***is*** the case for Strategy 10.

#### Why is this so alarming?

Strategy 10 is our star performer. If someone asked me to show them the strategy that has performed the best over the last 18 weeks, I would say Strategy 10. This is because Strategy 10 is the only strategy to post 18 straight weeks of profitable trades. Why is it then that the strategy posts negative results when traded live on a simulated account? And, the same thing happens when we reverse the commands for the strategy? It’s disturbing. Let me make this question plain?

**Why are the results we’re getting from the simulated live trade so different from backtest results?**

We’ve asked this question before when testing out the performance of Renko bars over Range bars. The issue was in the way in which the backtest engine calculated bars. The discovery resulted in a complete overhaul (as it should have) and we got better results. You can read more about that [here](../../ats-research/2021-07-06-what-are-we-doing-to-ensure-backtest/index.md).

#### What’s the issue now?

Strategy 10 posts negative results in both the simulated live trade as well as the copy trade projected to Collective2. When I took a closer look at what was happening, the simulated live trade and Collective2 made the same trades. So, the issue is not due to the lag or delay caused by copy trading or the latency in data (the data feed is on a virtual server located in Chicago). **The difference is in the backtest performance.**

#### What’s causing the discrepancy?

I looked at several individual trades and in a nutshell, longs are entered into at a higher bid and exited at a lower ask in live trades. The same is true of short trades; that is, they are entered into at a lower ask and exited at a higher bid. The difference is usually one or two ticks, but these ticks add up to a measurable shortfall.

So the bad news is that this proves that backtests, at least for some strategies, can be completely unreliable. If this is the case, what’s the point of any of this? You can imagine my dismay. Mentally it feels as though I’ve been pounding sand.

Alas, all is not lost. We aren’t talking about all strategies. In particular, we’re talking about strategies with more than 3 trades per day. To get even more particular, we’re talking about strategies that get into and out of a trade quickly. That said, other strategies like 41aG have been doing much better than expected. And, I’m not convinced that Strategy 10 should be disregarded just yet. Some strategies are more susceptible to slippage than others. Perhaps Strategy 10 is good at finding quartz and we need to throw a limit order on it to find gold? This is something I’m testing now.

### What’s the best way to approach this going forward?

We always knew that backtests were hypothetical, but they’re the best tool we have to point us in the right direction. Like the experience of using a metal detector, some of what we find will be trash, but some of what we find might be treasure. We’ve done everything we can to improve the function of the detector (read: improve backtest accuracy), but it still has its faults. We need a way to test what we believe to be treasure. Going forward, we’re going to have three tests:

- The first test is the backtest.
- The second test is a simulated live run on a virtual server.
- The third test is Collective2.

Only strategies that pass all three tests can qualify as the holy grail.

I like to work backward. And, what I want to see is at least 10 strategies that are performing as expected in the Collective2 test — then we can go back to analyzing weekly results. So, if this is our end point, how do we get there?

Starting next week we will be running at least 10 strategies on the virtual server in a simulated live environment. Those strategies that perform consistently on the virtual server will move on to Collective2. I’ll be keeping notes on the performance of each strategy and hope to develop a framework for tracking this process/progress over the next week or so.

Meanwhile, I’ll be tracking the performance of each strategy throughout the day myself. I’ll also be updating you on challenges faced when using a virtual server to run strategies on Collective2. For example, it’s important to ‘sync’ all strategies at the end of the session. We’ll talk more about this later. I also need to develop a rollover strategy. As a day trader I trade whatever contract has the best market, and I’ve never held a position overnight, so this has never been an issue. Collective2 suggests rollover should happen on the week before contract expiry, but some contracts haven’t developed a market at this point. It may be that we don’t trade during rollover to avoid confusion. If you have any thoughts on the subject, I’d like to hear them.

### We’re putting the Mudder Report on hold for a moment…

Sometimes you have to go sideways before you can go forward, so we are going to take a break from the original focus of the Mudder Report, which was to develop a weekly selection process. Instead, look for updates on our new testing process. When we’ve vetted at least 10 strategies, we’ll return to finding the best selection process.

Also, as I pointed out in a previous post, some strategies need to be updated manually (for now) to the most recent contract month. All strategies with “***” next to them on the [performance report](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md), must be updated to the most recent contract month. You can do this yourself manually or re-download the strategy. All updates will be completed by the end of the week.

Finally, many of you have reached out to me personally to complain about rigged or unfair markets. For those of us in the game, what you are referring to is a “trap”. You can either play the traps or sit out. I have no idea how good the following webinar is going to be, but it might help to better explain and identify what I’m talking about. I’ll be listening as well.

https://ninjatraderecosystem.com/webinar/avoiding-traps/

If you have any questions or suggestions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.
