---
title: Mudder Report Analysis
subtitle: How to select the best automated trade strategies for the upcoming week...
date: '2022-01-09'
updated: '2023-09-01'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-analysis
slug: mudder-report-analysis
post_id: 46414862
type: newsletter
section: The Mudder Report
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2843
comments: 2
reactions: 0
description: How to select the best automated trade strategies for the upcoming week...
cover_image: images/fb51310d-2ced-4815-94a7-78e65f45324e_800x924.jpg
---

# Mudder Report Analysis

*How to select the best automated trade strategies for the upcoming week...*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-analysis) · 2022-01-09 · The Mudder Report · free

![](images/fb51310d-2ced-4815-94a7-78e65f45324e_800x924.jpg)

*Oil painting (c. 1625) by [Peter Paul Rubens](https://en.wikipedia.org/wiki/Peter_Paul_Rubens) of the goddess Thetis dipping her son Achilles in the [River Styx](https://en.wikipedia.org/wiki/River_Styx). She dipped all of him but his heel. In the myths surrounding the Trojan war, Achilles was said to have died from a wound to his heel, which was his only vulnerability.*

This is a follow up post for the weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports so far. The original post provides an overview of our approach/intent along with an explanation of the reporting structure. Just like our annual backtest updates that happen every two months, we’re looking for consistency here, but at a more granular level.

The goal of the series is two fold:

- to compare against annual statistics
- to develop a rubric for a weekly ***strategy selection process***

The latter is based on the premise that the holy grail of automated trade strategy may not be static, but more fluid like a chameleon or rather made up of multiple strategies.

In this post, we’re going to take some time to document our analysis of the first 8 weeks of the Mudder Report — what went well, what didn’t and why? Most importantly, what is the best approach going forward?

### Where Are We Now

We started this series in the week beginning 10/24/2021. **In total, we’ve made $11,575 based on our selection process.** Here’s a quick overview of where we are so far:

![](images/15ff6e87-e7fc-4450-bf6c-2214e795b671_204x237.png)

So, we’re not in the hole, but we had some bad weeks. And, this happened **after** tightening our *criteria for selection* after a **bad hit in** **Week 7**. These things happen, but now we need to hold ourselves accountable by answering a few questions:

- What if we only made a selection based on the number of profitable weeks?
- What if we only made a selection based on profit factor?
- What if we focused on the direction or strength of the trend (increasing or decreasing) instead of just the number of profitable weeks or the profit factor?
- Are certain weeks (i.e., last trading week in December) inherently better or worse for all strategies?
- And, perhaps the most obvious question, what if we just go back to our **original selection criteria?**

We’re going to use this post to develop a few theories that attempt to answer these questions.

### Working Theories

One of our goals in developing the Mudder Report is to aid in the development of a few working theories for the holy grail of automated trade strategy, which we believe could be any one or more of the following:

- static
- a moving target (uses multiple strategies)
- made up of multiple contracts using a static strategy
- made up of multiple contracts using multiple strategies

What we’re looking at now is a new theory, it’s one in which even the selection process may change from week to week. It suggests that our new selection process *could be* based on any one, or all, of the following:

1. **trends in net income** from the previous week
2. the **strength of the trend** as measured by profit factor
3. the **individual profile** of the strategy
4. weekly historical **comps**

In other words, our moving target *could be* a moving target within a moving target.

It has even been suggested by one of our subscribers that we should throw out all the “cherry-picking” (his word, not ours) and just run all strategies using micro contracts like the Micro E-mini Nasdaq-100 futures (MNQ). It’s not a bad theory. But, the more strategies you run, the more money you must have to survive the drawdown. This is why the subscriber suggested we run the strategies on a micro contract like the MNQ rather than the E-mini Nasdaq-100 futures (NQ). So, if we took his advice, what would the drawdown be?

Here’s a chart from the last Mudder Report:

![](images/0b787efe-e647-43bf-be6c-b88e9ffd8b13_728x305.png)

*Click on chart to enlarge*

We know that an MNQ contract is 1/10th the size of an NQ contract. So we can estimate that the drawdown for running all strategies in the Mudder Report with MNQ would be 1/10th of $108,800 or ~$10,880. This is only an estimate. We’ll confirm this estimate in the next Mudder Report by looking at weekly backtests for both the NQ and the MNQ.

Clearly, we have a lot of working theories. We’re going to spend the rest of this post analyzing and rating them. Then we’re going to select which strategies to run next week based on those theories that show the most promise.

#### Theory #1: Trends from the previous week

When we first started, this was our **selection criteria:**

- **2+ weeks of positive profitability**
- High profit factor
- 2+ trades for the week

We also ran reversal strategies with the following criteria:

- **2+ weeks of negative** **profitability**
- Low profit factor
- 2+ trades for the week

We did well with this selection process, until we didn’t (*we’ll share why we think that is in a moment)*. In the final week we tightened our criteria by adding downward limits on profit factor and drawdown. This was the new criteria:

- 2+ weeks of positive profitability
- **Profit factor greater than 1.40.**
- 2+ trades for the week
- **Drawdown less than $5K**

And this was the criteria for running reversal strategies:

- 2+ weeks of negative profitability
- **Profit factor less than .70.**
- 2+ trades for the week
- **Drawdown less than $5K**

The change did not help. In fact, we would have done better had we not changed the criteria.

So how would we have done if we used the original criteria? As you can see in the table below, we would have made the following selection:

- Run strategies 4, 9, 10, 12, 31
- Run reversal strategy on 1, 2, and 5

![](images/a86f025d-2a5d-4e92-8673-e7cda05ac7b4_277x259.png)

Summary: We lost -$5K with the new selection process, but we made $35K with the old one. And, we would have made $70K without running reversal strategies.

In many ways, reversal strategies are betting against the curve — after all, all of our strategies trend toward profitability, so when we run the reverse of the strategy, there’s a high probability that we’re making the wrong bet. **Going forward, we will not be running any strategies in reverse.**

So is this the answer? Should we just go back to the original selection criteria? It is one possibility. Perhaps, as we’ll see after looking at trend *strength*, we should only be looking for one trending week instead of two. That is, instead of only selecting strategies with two profitable weeks, we should select strategies with only one profitable week. For example, for Strategy 40 we found that the first profitable week is always followed by a second (and third) profitable week. The best way to illustrate this is with weekly net income performance charts like the one for [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) below:

![](images/73b525e0-2ad0-4ca5-bd9d-1602f4ca6c91_1760x401.jpg)

You can view weekly charts for all strategies **[here](../2022-01-09-mudder-report-analysis-weekly-net/index.md).**

1. Take a few minutes to compare them.
2. Do you notice any weeks that seem to do well for all strategies?
3. Do you notice any weeks that seem to do poorly for all strategies?

We did. While we didn’t see any weeks that were bad across all strategies, which isn’t surprising, we did notice that weeks 5, 6, 9 and 51 are particularly good weeks for most (not all) strategies, especially weeks 9 and 51. When we looked into why this is from an economic indicator perspective we found the following overlaps:

- Week 5 = February 1, 2021 - Feb. 7, 2021

  - European Central Bank
  - BoE Interest Rate Decision
  - BoE MPC Minutes
- Week 6 = February 8, 2021 - Feb. 14, 2021

  - European Central Bank (ECB) President Speaks
  - BOE Governor Speaks
  - Fed Chair Speaks
  - GBP GDP

  **Week 9 = February 28, 2021 - March 6, 2021**

  - ECB President Speaks
  - AUD Interest Rate Decision
  - CAD GDP
  - AUD GDP
  - GBP Annual Budget Release
  - ECB Governor Speaks
  - NZD Governor Speaks
  - Fed Chair Powell Speaks
- **Week 51 = December 12, 2021 - December 18, 2021**

  - NZD Governor Speaks
  - FOMC Statement & Rate Decision
  - CHF Statement & Rate Decision
  - GBP BOE Statement & Rate Decision
  - ECB Statement & Rate Decision
  - MXN Statement & Rate Decision
  - JPY Statement & Rate Decision

Clearly, GDP and central bank announcements bode well for our strategies. It would be even more interesting to see how this breaks down on a day of week basis as it would give a better understanding for how net income is distributed pre- and post-announcement.

The shining star is Week 51 — it saw interest rate announcements from **seven** central banks. Week 51 also had total net income of $198K on all strategies referenced in the Mudder Report. Going forward, we will view central bank announcements as an indication of an upcoming high performance week.

This is just the beginning of what we’re going to look at from a historical studies perspective. Any major economic event that comes with a pre-announcement is fair game.

So, trends are important, especially when they apply across the board, but they are more important for some strategies than others. This brings us to our next theory — perhaps we should be making decisions based on trend strength.

#### Theory #2: Strength of the trend (profit factor)

The second theory that we analyzed is the strength of the trend. In other words, perhaps we should select strategies based on the strength of the trend in the previous week rather than the number of profitable weeks. To analyze this we compared graphs that illustrated trend strength as measured by profit factor since 10/24/2021. Here’s an example of the trend strength for Strategies [1](../../strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md), [4](../../newsletter/2021-01-14-automated-trading-strategy-4/index.md) and [5](../../strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md) (both strategies 1 & 5 are public):

![](images/c42d6439-d1f3-48e8-aa36-9788feddf8a5_941x260.png)

![](images/95cea1da-efec-4b03-967e-e5f3ae64e966_930x229.png)

![](images/0d0eb5e6-ff69-47f8-8080-6926c61fdb7c_1025x240.png)

After looking at the charts for all strategies, we came to the conclusion that trend strength, like most trade data, has ‘reversion to the mean’ qualities—with the mean being a profit factor of 1. Perhaps you could say that a trend strength ‘high’ is followed by a correction. What implications does this have on our analysis? It suggests that **if we define our selection process by only selecting strategies with two or more profitable weeks and a high profit factor, we may be getting in at the top of a trend—just before a pullback.** This observation has two implications:

- if we’re looking at a basket of profitable strategies, all we need is ‘one unprofitable week’ to select the strategy.
- the best week to buy is **after** a profit factor low rather than a high.

We’ll continue to develop these two theories going forward to see if there’s any merit.

#### Theory #3: The individual profile of the strategy

We’ve looked at trends from the following week, specifically trend strength and the number of profitable weeks in a row. We’ve also looked at weeks that were good across strategies, but what about individual strategies? Maybe the selection process comes down to the profile of the individual strategy rather than blanket criteria.

For example, by looking at the weekly net profit charts, you can get a sense for which strategies are more volatile on the downside than others. You can drill down even further to get a sense for which *day of the week* the strategy does best on. Crossing the two strengthens the case.

For example, by comparing the weekly performance chart of all strategies you can visually see why [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md), with only 13 unprofitable weeks in 2021, also has the highest return on max drawdown. Cumulative net income is spread across the year. [Strategies 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md) and [40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) also look good. How can we use this to our benefit? It means that if you come in after an unprofitable week with Strategy 3 and 10, you’re more likely to enter into a profitable week. You can strengthen your case by looking at the annual distribution of net income by day of week.

So looking at the individual profile of a strategy has its merits. The challenge is in the automation. Another way to continue this line of research is to look at **comps from the same week in the previous year.**

#### Theory #4: Weekly Comps

In a past life I was the financial analysts for the largest pet supply company in the US. One of my tasks was to forecast sales for the following week based on ‘comps’. This is common for the retail industry. It refers to sales in the previous year. So if week 43 had a good week last year, we expect a good week this year, plus 5% as a proxy for growth. This usually worked unless a promotion or some kind of weather event hurt sales. What if we applied this same logic to forecasting trade strategy? In other words, what if the performance of a strategy on a certain week last year can tell us how it’s going to perform this year?

My gut tells me that **next week is going to be a good week for all strategies across the board**, but we can do better than my gut. Based on last year’s “comps”, for strategies referenced in [the last Mudder Report](../2021-12-20-the-mudder-report-weekly-update-12122021/index.md), only 3 out of 21 strategies did poorly in the second week of the year.

### Mudder Report Forecast for January 9th through the 14th

If we had to rate each approach/theory, it would be as follows:

1. **# of Profitable weeks** - trends in the previous week; *better than fair, but not great.*
2. **Profit factor** - the strength of the trend as measured by profit factor; *fair.*
3. **Individual profile** - the individual profile of the strategy; *good*
4. **Comps** - weekly historical comps; *very good*

Keep in mind that we can use all four theories concurrently - it depends on the week. In other words, **the selection criteria is not one size fits all, which is the Achilles' heel of automation.**

Let’s take a minute to understand why our original selection criteria may not have worked so well. Based on our original selection criteria:

- we were using 2+ profitable weeks as a reason to select a strategy.
- we were using high trend strength (profit factor) as a reason to confirm the selection of the strategy.

What’s wrong with this approach?

Strategy performance ebbs and flows like the underlying trade data. We see peaks and troughs. If we know that our strategies have more profitable weeks than unprofitable weeks, some more than others, we might not need to wait 2+ weeks to get in on a trend. **Perhaps the positive trend really starts with an unprofitable week or a low in profit factor**. If we carry this logic forward, 1) we should never run the strategy in reverse, and 2) our current (old) selection process might be setting us up for a huge fall, as it did in week 7. Needless to say, this will be a primary consideration going forward. We may even run the current selection concurrently with other theories for shits and giggles.

But, what about next week…

We don’t want to make any decisions based on last week’s data because the first week in the year is traditionally a low volume week. That eliminates theories 1 (# of Profitable weeks) and 2 (Profit factor). So, we’re going to use a combination of theories 3 (Individual profile) and 4 (Comps) for the upcoming week. We’re going to do this because historically the trend for all strategies is strong for the second week of the year. Then, we looked at the individual profile of each strategy to help narrow the selection. That left us with Strategies **3, 6, 9, 12, 14, and 40**. These also align with those weeks that have the highest number of profitable weeks.

[Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md) - 13 unprofitable weeks.

![](images/87ad28ff-c891-4488-be52-589a8e6d6e5f_1100x413.jpg)

[Strategy 6](../../strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md) - 21 unprofitable weeks

![](images/44e28cbd-ae76-4796-a282-a2cbc8f2ea9b_1100x414.jpg)

[Strategy 9](../../strategy-descriptions/2021-01-14-automated-trading-strategy-9/index.md) - 19 unprofitable weeks

![](images/77b572b8-3327-48a2-b7db-066a4bacbd6c_1098x412.jpg)

[Strategy 12](../../strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md) - 21 unprofitable weeks

![](images/262fb796-b494-47e7-9e4b-a2af9b8ebee3_1105x407.jpg)

[Strategy 14](../../strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md) - 20 unprofitable weeks

![](images/edfce8fb-058f-4901-8998-c84ea45e61b7_1094x420.jpg)

[Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) - 11 unprofitable weeks.

![](images/68c39262-aaea-4210-9221-9930b4271dda_1760x401.jpg)

To view all weekly net income charts click [here](../2022-01-09-mudder-report-analysis-weekly-net/index.md).

---

### What’s Next?

It can be easy to feel like you’re in the weeds with technical analysis. That’s why it’s important to stop and look up every now and then. It may slow us down a bit, but we’re looking for larger truths about the hunt—supporting evidence in the form of a pattern—and it’s the analysis that allows the turtle to leapfrog over the hare. What have we learned so far:

- GDP and central bank announcements bode well for our strategies
- if we’re looking at a basket of profitable strategies, running strategies in reverse is a bad idea
- perhaps the positive trend really starts with an unprofitable week or a low in profit factor
- if we’re looking at a basket of profitable strategies, all we need is ‘one unprofitable week’ to select the strategy
- the best week to start a strategy might be **after** a profit factor low rather than a high
- you can strengthen your case by looking at the annual distribution of net income by day of week

Next week, we’ll see how we did with our new selection criteria, which is turning into more of a checklist than a rubric. Instead of looking at which strategies fit the criteria, we’re looking at several factors that ‘tend to’ influence strategy performance in hopes of coming up with a better forecast. At the end of this week, we’ll publish the first Mudder Report for 2022 to analyze how we did.

Starting January 15, the Mudder Report will be published under the ATS Research subscription. To read more about upcoming changes, click [here.](https://automatedtradingstrategies.substack.com/p/big-announcement "not in this archive: the post was deleted from the site (HTTP 404 on 2026-11-16)")

---

💬 [2 comments](comments.md)
