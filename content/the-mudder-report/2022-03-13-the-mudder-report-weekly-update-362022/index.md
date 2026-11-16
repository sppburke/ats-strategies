---
title: 'The Mudder Report: Weekly Update 3/6/2022 - 3/11/2022 (NT8 Week 11)'
date: '2022-03-13'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-362022
slug: the-mudder-report-weekly-update-362022
post_id: 50157371
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1516
comments: 0
reactions: 0
description: There is no guarantee that our strategies will have the same performance in the future.
cover_image: images/f2d52eb0-f960-48b2-8a85-c89a7a6449c8_1050x712.png
---

# The Mudder Report: Weekly Update 3/6/2022 - 3/11/2022 (NT8 Week 11)

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-362022) · 2022-03-13 · The Mudder Report · paid subscribers

*There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

### This is the Mudder Report for the week: 3/6/22 - 3/11/22

![](images/f2d52eb0-f960-48b2-8a85-c89a7a6449c8_1050x712.png)

****Note: only strategies with more than 2 trades for the week are included in the Mudder Report.****

This is the 17th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the reporting structure.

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

Over the past few weeks we:

- Turned Test 1 into an observation that we will report on every week.
- Ruled out Test 2, 3 and 4.
- Added three additional tests: 6, 7 and 8.

So last week we ran: **Tests 5, 6, 7 & 8 again:**

- **Test 5** is based on the individual performance of the strategy. We ran Strategy 10 again with 5 contracts. We also ran Strategy 14 on MNQ with 5 contracts.
- **Test 6** is based on strategies that performed well in NT week 8, which was a rough week for equity markets in general. We know these strategies aren’t skewed positive.

- **Test 7** is based on a list from a cross-reference between observations made in a review of [annual thumbnail charts](../../ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md), [the last Mudder Report](../2022-02-21-the-mudder-report-weekly-update-02132022-e8d/index.md) and the [January Review](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md). These strategies share a similar profile as Test 6, but they also passed the annual review (which confers a certain level of consistency upon them) and share a steady upward trend supported by a relatively low drawdown.

- **Test 8 is based on the performance of Strategy 10.** It might be that Strategy 10 GC will always do well in declining or highly volatile equity markets. In other words, for Test 8 we ran Strategy 10 (NQ) and Strategy 10 (GC).

This is how each test performed:

![](images/4109f556-1684-4f2a-86b5-2cf1e2cc057d_881x268.png)

- All tests performed better this week over last week. This coincides with slight increase in trade count. The portfolio on the whole increased from $114K to $242K last week.
- Both Strategies 10 and 14 (MNQ) continued their winning streak, which put Test 5 up by $121K.
- Test 6 was up $131K.
- Test 7 has many of the same strategies as Test 6 and was up $77K.
- Test 8 performed well as well. In total, the test made $46K.

In general, the portfolio was up $242K last week, $114K in the prior week and $213K in the week prior to that. Next week we’re going to run all the same tests.

### Test 9: Collective 2

Last week, we introduced Test 9. The goal of the test is to compare the difference between a strategy backtest and live trading. As I told you a few months ago, we’ve hired someone to set up five strategies on Collective2. The strategies are private because it is not our intent to sell subscriptions on them. Instead, the plan is to use them to test the accuracy of our backtests in real-time. We plan on posting results here on a weekly basis.

Preliminary observations suggest that:

1. Strategy 3 is officially a high frequency strategy. That is, it made too many trades to trade on C2. As a result, we will no longer be including Strategy 3 in the C2 test. We will also mark it as a high frequency trading strategy.
2. Strategy 10, our star, performed poorly last week on C2, even though it’s been profitable for 17 weeks in a row based on backtest data. We thought the issue might be connected to the historical order fill process which was set on “Standard”. Last week we tested it on “High”. It did not help. We also ran the Strategy in reverse to see if the issue was with the strategy itself or price latency/slippage. The reverse was also negative. In other words, it did not produce an inverse trade. Over time, both Strategy 10 and its inverse had negative profit. We tested this strategy live when we first introduced it so I believe the issue is connected to timing more so than the strategy itself. Unfortunately, this is a challenge with Collective2. Collective2 copies our trades and that copy process creates a lag. Strategies with over 1500 trades per year accentuate this lag. We will be changing the dimension (minute, range, tick) and increasing the frequency (1 minute, 5 minute, 10 minute) of the strategy to see if it produces a stronger signal.

We are still calibrating this test — it will take some time to get it right, but I think it’s worth the effort. As soon as we have the process down, I’ll provide more information. For now, we’ve replaced Strategy 3 with Strategy 44b. We will most likely replace Strategy 10 with Strategy 33 (RTY, ES, NQ) as well. All three data series will be run on the same strategy. We started running this combination last week and the preliminary results are highly promising. We are also running Strategies 44, 41a and 40, however, we will only enable Strategy 40 after it posts one positive week of net income. We will also be looking at Strategy 41aF as it showed the same weekly trend as Strategy 40 based on the March update, which will be coming out shortly. All strategies except Strategy 40 will be enabled this week.

Strategies are set up on a virtual server located in Chicago for minimal interruption/latency. March 16 will be the first real test of this new system.

### The Week Ahead…

A lot happened last week. We saw inflation hit a 40-year high as the CPI hit 7.9%, and the CPI is a conservative estimate. Technology has made things cheaper but it hasn’t made essentials like food, fuel and housing more affordable. According to the CPI report, gas prices are up 38%, meat prices are up 13%, and new cars are up 12%. Meanwhile, though no one is talking about it, many people continue to suffer from the impact of COVID related issues, i.e., lost pay, job loss, illness, etc.

Then of course there was Ukraine.

So last week was big, but nothing like what’s coming this week. For starters, the war in Ukraine continues. Then we have the following from the FOMC on Wednesday, March 16:

![](images/774e53c8-2976-4c64-9ce8-33c735929f2a_448x269.png)

**Excerpt from March 16 Economic Calendar**

On Thursday, we have the BOE rate hike decision and then Thursday evening we have another rate hike decision from the BOJ. And, as if that wasn’t enough, this is a [triple witching week](https://www.nasdaqtrader.com/content/technicalsupport/tradingcalendar.pdf) — on Friday, we’ll see the expiration of equity options, index options and futures. And, the S&P indexes (S&P 500, S&P 400, and S&P 600) will re-balance on Friday as well.

We know that our strategies tend to perform better in highly volatile markets and I made a [prediction](../../ats-research/2021-11-10-2022-could-be-one-of-the-most-volatile/index.md) that this year would be one of the most volatile years in recent history. I’m going to make another prediction…this will be one of the best weeks our strategies will have all year. That said, with increased profits, comes increased risk. Expect **much higher drawdowns** as well.

The next Mudder Report will be published on Monday, March 21, not Sunday. If you have any questions or suggestions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.
