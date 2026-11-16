---
title: 'The Mudder Report: Weekly Update 01/09/2022 - 01/14/2022 (NT8 Week 3)'
subtitle: Our selection process lost $26,720 last week. In total, we’ve lost $15,145.
date: '2022-01-18'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-01092022
slug: the-mudder-report-weekly-update-01092022
post_id: 47184936
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1678
comments: 0
reactions: 0
description: Our selection process lost $26,720 last week. In total, we’ve lost $15,145.
cover_image: images/e0a90203-687a-426b-8989-895702a4f6cd_1386x863.png
---

# The Mudder Report: Weekly Update 01/09/2022 - 01/14/2022 (NT8 Week 3)

*Our selection process lost $26,720 last week. In total, we’ve lost $15,145.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-01092022) · 2022-01-18 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

This is the 9th post in a weekly series dedicated to tracking our automated strategies at the weekly level (and it was our worst week yet). You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the reporting structure as well as why we decided to give it the name: The Mudder Report.

Just like our annual backtest updates that happen every two months, we’re looking for consistency, but at a more granular level. The goal of the series is two fold:

- to compare weekly stats against annual statistics
- to develop a rubric/framework for a ***strategy selection process***

The latter is based on the premise that the holy grail of automated trade strategy may not be static, but more fluid like a chameleon or rather made up of multiple strategies. It may even be made up of multiple strategies for strategy selection. In other words, our moving target *could be* a moving target within a moving target. It gets tedious, but that’s the nature of the hunt.

### Weekly update analysis

Last week, in the [Mudder Report Analysis](../2022-01-09-mudder-report-analysis/index.md), we did a deep dive into the last 8 weeks of the Mudder Report. We found our original selection criteria to be flawed. We also determined that the selection criteria was not one size fits all and that our new selection process *could be* based on any one, or all, of the following:

1. **trends in net income** from the previous week
2. the **strength of the trend** as measured by profit factor
3. the **individual profile** of the strategy
4. weekly historical **comps**
5. certain **economic announcements** from central banks

Since this is the first Mudder Report for the year, we didn’t have any data from the previous week, so we used comps and the individual profile of each strategy as the basis for our selection process. That left us with Strategies **3, 6, 9, 12, 14, and 40**.

What happened?

![](images/f223861e-dcca-4b56-9660-ff11925430f6_304x179.png)

We got hit in the gut — again. We lost -$27K last week. **It was our worst week yet.**

### Where does this leave us?

Not only was it our worst week yet, but our total profit over all 9 weeks is now negative for the first time at -$15K.

![](images/253fefb3-8d67-4a2f-880c-d1c4c95418ee_196x247.png)

How does this compare to the performance of the entire portfolio? Last week was a flat to negative week for our strategies as a whole—56% were unprofitable and 41% were profitable. The total portfolio had a net loss of -$20K and a profit factor of .98. Here’s the report:

![](images/e0a90203-687a-426b-8989-895702a4f6cd_1386x863.png)

While 41% of the strategies were profitable in the total portfolio, only 16% of the strategies from our selection process were profitable. What does this mean?

**It means we could have done better throwing darts at a wall.**

Are historical comps a bad data point for selecting strategies to run in the coming week? Perhaps, but the overriding issue may have been our own error.

For example, this is the weekly net income distribution for [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) for the entire year:

![](images/45fe6e40-124d-405d-b7d0-eb6ec74720ed_1760x321.png)

Notice there’s a 53rd week (there are usually only 52 weeks in the year), and then it skips to Week 2. That is, there is no Week 1. Here’s a chart that shows how the first weeks of January 2022 were counted for the same strategy:

![](images/1bd44974-84a4-4bb4-ae0d-8f0d19404d44_1760x343.png)

You can see how the beginning of 2022 skipped the first week. So, last week was Week 3 for Ninjatrader 8, not Week 2. All strategies are shown in the same way. I checked and the same is true for the previous year — this isn’t a leap year thing, it’s a Ninjatrader 8 thing. So when we were looking at Week 2 last year for comparison, we should have been looking at Week 3. This is an error, but at least we’re mindful of it now. Going forward, you will see the following used to denote which week we’re on: **NT8 Week X.**

That said, we took a minute to see how we would have done had we gotten the weeks right:

![](images/81eaef26-2e8c-482e-aac3-b7ff8d286ef5_313x162.png)

As you can see, instead of losing $27K, we would have lost $18K. It’s still a bad week.

Based on this, how should we approach this week, also known as NT8 Week 4? Before getting into that, let’s look at some of the other observations that came out of last week’s analysis:

- GDP and central bank announcements bode well for our strategies
- if we’re looking at a basket of profitable strategies, running strategies in reverse is a bad idea
- perhaps the positive trend really starts with an unprofitable week or a low in profit factor
- if we’re looking at a basket of profitable strategies, perhaps all we need is ‘one unprofitable week’ to select the strategy
- the best week to start a strategy might be **after** a profit factor low rather than a high

So how do we create a framework around this for strategy selection ***this*** week?

- we could continue to use comps to select strategies, however, it appears to be a poor source of data even if the weeks are aligned. At least we’ve developed a way to ensure alignment on which week we’re in. For example, this week is NT8 Week 4 (January 16, 2022 - January 21, 2022).

- we could only select strategies that were unprofitable with a low profit factor in the previous week
- we could only select strategies with one profitable week
- we could go back to the original selection criteria:

  - 2+ weeks of positive profitability
  - High profit factor
  - 2+ trades for the week
- we could use GDP or central bank announcements as a multiplier. A large/small number of GDP or central bank announcements is telling us to run more/less strategies. For example, this week we have the following announcements:

  - **NT8 Week 4** = January 16, 2022 - January 21, 2022

    - China GDP
    - BOJ Monetary Policy Statement
    - BOE Governor Baily Speaks
    - ECB Monetary Policy Statement
    - ECB Statement & Rate Decision
    - MXN Statement & Rate Decision
    - JPY Statement & Rate Decision
- we could look at individual performance. One strategy did particularly well: [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md). As you can see from the weekly chart below, Strategy 10 is on a hot streak with 9 profitable weeks in a row.

![](images/f5355d1e-8c2b-4b7a-96ad-ab4cedc360cd_1764x338.png)

- Finally, as we discovered a few weeks ago, [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) has a discernible trend: The first profitable week after an unprofitable week was always followed by a second profitable week.

![](images/60ae112e-2f45-4294-b061-e154a6e5d741_1760x401.jpg)

- As you can see from the weekly chart for Strategy 40 below, last week was the second of two profitable weeks so we’re expecting another profitable week for Strategy 40.

![](images/45fe6e40-124d-405d-b7d0-eb6ec74720ed_1760x321.png)

### What actions are we going to take this week?

Based on the framework/observations above, we are going to run several tests concurrently this week:

1. We don’t see any dominant trends for NT8 Week 4. So, instead of looking at comps, we’re going to lean on economic announcements as a multiplier. There are a large number of announcements this week, which suggests this week is going to be a profitable week. **Test: total net profit of the total portfolio for NT8 Week 3 vs total net profit of the portfolio for NT8 Week 4.**
2. We’re going to run all strategies that were negative last week with a low profit factor. **Test: Run Strategies 1, 3, 9, 10 (GC), 12, 13, 14, 23, 30, 32, 37, 38, 39, 41a (G), 41a (H).**
3. We’re going to run all strategies with one positive week last week. **Test: Run Strategies 2, 7, 8, 16, 17, 20, 41, 41a, 41a (D), 41a (E), 41a (F).**
4. We’re going to run all strategies with at least 2 weeks of positive trending weeks and a high profit factor last week. This was our original selection criteria. **Test: Run Strategies 10, 15, 31 & 40**
5. We’re going to run Strategies 10 and 40 for their individual performance as explained above. **Test: Run Strategies 10 and 40**

*For a link to all strategies, click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).*

### Summary

> “Everyone has a plan until they get hit in the face.”
>
> Mike Tyson

This was a rough week, but we learned a lot. It makes me think of the scene in the HBO TV series Succession when one of the workers spits in Kendal’s face — Kendal’s response was, “Is that all you got?” Last week our strategies spit in our face, but hard weeks make us stronger than the good weeks.

I spent most of this post talking about what we learned and our next plan of action so I want to be clear about what happened here because it’s important, especially for anyone that’s thinking about purchasing our strategies or subscribing to our newsletter. We (ATS) made a selection of strategies to run based on our selection process. That selection process was based on looking at historical comps and individual strategy performance. What happened? While the net profit of all strategies was largely flat, the strategies selected from our selection process were negative. We had *the worst week ever.* There is more that can be said, but that’s the bottom-line. Now what?

I’ve read dozens of books about super traders — from Jesse Livermore to William Delbert Gann. The common trait among them was the ability to translate a loss into a gain. They were masters of turning a knock-out into a win.

At the end of this week, we’ll publish the second Mudder Report for 2022 to analyze how the tests outlined above went and if they can tell us anything about the best framework for strategy selection going forward.
