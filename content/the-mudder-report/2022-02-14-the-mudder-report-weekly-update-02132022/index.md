---
title: 'The Mudder Report: Weekly Update 02/06/2022 - 02/11/2022 (NT8 Week 7)'
subtitle: In total, Test 3 is up $118K, while Test 5 is up $124K.
date: '2022-02-14'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-02132022
slug: the-mudder-report-weekly-update-02132022
post_id: 48664672
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2000
comments: 0
reactions: 0
description: In total, Test 3 is up $118K, while Test 5 is up $124K.
cover_image: images/b63852d7-e4c3-454b-96f7-961cdb274c8b_1350x673.png
---

# The Mudder Report: Weekly Update 02/06/2022 - 02/11/2022 (NT8 Week 7)

*In total, Test 3 is up $118K, while Test 5 is up $124K.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-02132022) · 2022-02-14 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

### This is the Mudder Report for the week: 02/06/22 - 02/11/2022

![](images/b63852d7-e4c3-454b-96f7-961cdb274c8b_1350x673.png)

This is the 13th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the reporting structure.

Just like our annual backtest updates that happen every two months (click [here](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md) for the January update), we’re looking for consistency here, but at a more granular level. The goal of the series is two fold:

- to compare weekly stats against annual stats
- to develop a rubric/framework for a ***strategy selection process***

The latter is based on the premise that the holy grail of automated trade strategy may not be static, but more fluid like a chameleon or rather made up of multiple strategies. We are currently testing several theories concurrently to see which one performs better over time.

### Weekly update summary

Before getting into the results of this week’s Mudder Report, I want to take a moment to stress that the results are from backtests, not live data. We are not trading any of these strategies live. If you use any of our tests as way to select strategies for live trading, please be aware that you **could lose your entire account**. The goal of the hunt is to develop a backtest into a viable strategy, or a combination of strategies, that is so **reliable and predictable** that you can trade it live with little risk of losing your entire account. Even then, nothing is ever guaranteed and you shouldn’t believe anyone that tells you otherwise.

We’ve defined the holy grail as having the following attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum cumulative daily low of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

It has been over one year and we are making progress. Where possible, we are also attempting to improve return by looking for high probability opportunities. For example,

- [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) always has three weeks of profitability — see below for the weekly net income chart. In the prior week, Strategy 40 had “week 1” of profitability. So, based on our observation, we expected the strategy to be profitable again. It was. **Last week Strategy 40 made $1,465 on 16 trades.** We expect it to do the same this week. In a future post, we’re going to see if we can link negative weeks to a specific economic announcement.

  ![](images/1c028bb1-afb5-4f1f-b131-7ab03d90d4d6_1758x334.png)

- Strategy 10 was also profitable *for the 13th week in a row*. Last week it made $10,525 on 645 trades.

- Three weeks ago we decided to focus on the timing of central bank announcements as well as trends, realizing that the former, when present, is a stronger influence on the markets than the latter. We’ve found that all non-divergence strategies perform better under the extreme conditions created by FOMC announcements. In this week’s Mudder Report we’re going to see how our strategies performed during last year’s **January** and **March 2021** FOMC announcement. In the weeks to come, we’ll see if we can narrow our hunt to a single day (n, n-1, n+1) within the week of the announcement, with n being the day of the announcement.

*For links to all strategies, click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).*

---

### Test Development

At the end of 2021 we looked at the first 8 weeks of the Mudder Report’s weekly analysis. The observations that came from that analysis can be read in the post: [Mudder Report Analysis](../2022-01-09-mudder-report-analysis/index.md). The most salient observation made was that our original selection criteria was flawed. As a result, we decided that our new selection process should be based on any one, or all, of the following:

1. **trends in net income** from the previous week
2. the **strength of the trend** as measured by profit factor
3. the **individual profile** of the strategy
4. weekly historical **comps**
5. certain **economic announcements** from central banks

We ruled out historical comps, but we’re still developing the others. This week we’ve ruled out two other theories. Before sharing which tests have been ruled out and why, let’s review which tests we ran last week:

1. We continued to test the overall performance of the portfolio **(Test 1)**, but we had no expectations based on economic announcements.
2. We ran all negative strategies with a low profit factor (**Test 2**).
3. We ran all strategies with one positive week (**Test 3**).
4. We ran all strategies with at least 2 weeks of positive trending weeks and a high profit factor. This is the selection criteria that we started with in the first week of the Mudder Report (**Test 4).**
5. We ran [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) for its individual performance, but with only one contract. We ran [Strategies 13](../../strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md) and [14](../../strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md) with the MNQ on six contracts for individual performance. We also ran [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) on 5 contracts for its individual performance **(Test 5).**

This is how each test performed:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/f007af54-2cdd-41b8-95fd-405d3ebcd7a9_1118x298.png)

###### ***Note: only strategies with more than 2 trades for the week are included in the Mudder Report.***

Let’s see what each test told us.

**Test 1a**: On the whole, portfolio performance was down $33K this week compared to last week at $22K. We went from 62% of all strategies being profitable to 59%.

**Test 2:** For Test 2 we ran all strategies that were ***negative with a low profit factor*** in the prior week. We were up $14K. In the last Mudder Report, the same test was up $44K.

**Test 3:** For Test 3 we ran all strategies with ***one positive week***. We were up $13K. The same test was down $7K in the prior Mudder Report.

**Test 4:** For Test 4 we ran all strategies with at least ***2 weeks of positive trending weeks and a high profit factor*** last week. We were up $11K. In the prior Mudder Report, the same test was up $29K.

**Test 5:** For Test 5 we ran **Strategy 10** (again) for its individual performance, but with only one contract. We also ran Strategies 13 and 14 on the MNQ (MNQ results are on the right side of the Mudder Report). Test 5 made almost $19K last week. In the prior Mudder Report, the same theory was up $12K.

Where do we stand on Test 2 through Test 5:

![](images/bcf73994-535f-46e2-af0e-6434d1dd3379_397x274.png)

- **We will continue to look at the overall performance of the portfolio as a whole (Test 1).** It is our theory that weeks with no major announcements from the FOMC tend to have a lower trade count than other weeks, and in general, the higher the trade count, the more profitable the strategy is. Divergent strategies continue to perform well in more normal/low trade count weeks as well. Last week divergence strategies made $17K.
- We **will no longer be running Test 2**. It has had two positive weeks in a row, but it is still down $39K on the whole.
- We **will continue to run Test 3.** It is up $118K.
- We **will no longer run Test 4.** This is the first selection process that we used. While we are net positive, it is not sufficient to continue.
- We **will continue to run Test 5.** It was up $19K, after being up $12K last week and $101K in the prior week.

### Week 8 Economic Announcements

This week we have the following economic announcements:

- **NT8 Week 8** = February 13, 2022 - February 18, 2022

  - ECB President Lagarde Speaks
  - JPY GDP
  - RBA meeting minutes
  - FOMC meeting minutes
- In addition to FOMC rate announcements that happen every other month, there are also FOMC minute announcements. This is when the minutes to the previous FOMC rate meeting are released to the public. The report comes out roughly two weeks after the rate announcement. This week, the announcement comes out on the 16th of this week.

  ![](images/a4690df9-964e-498d-8255-6584a964a1ef_214x308.png)

  A quick look at the February 17 release from last year (NT8 week starting 2/15/2021 or NT8 Week 8 backtest purposes) found that the minutes had little impact on the NQ market so we’re not expecting a bump in trade count. If we do see one, it will likely be from minor changes in language in the minutes. It could also be from Lagarde - when Lagarde speaks, markets listen.
- To continue our investigation into the impact of FOMC announcements on our strategies, we decided to pull data for the January and March FOMC announcements from last year. The following table provides an overview of how our strategies performed in the week of **January 24 - January 30th, 2021,** the week of the January 2021 FOMC announcement.

  ![](images/3dd6f87b-53eb-4470-acc6-a29fa90ab6dd_880x653.png)

  - As expected, January 24th through January 30th was a big week. The entire portfolio was up $194K on 5,438 trades. Only 6 strategies were unprofitable. Note, both divergent and non-divergent strategies did well, however, overall trade count is down considerably.
  - The following table provides an overview of how our strategies performed in the week of **March 14 - 19th, 2021**, 2021, the March 2021 FOMC announcement.

  ![](images/83000472-71d2-4f07-b90b-587559a60aad_881x650.png)

  - As expected, this was also a big week. The entire portfolio was up $131K. Only 8 strategies were unprofitable.

  There’s a lot of data here. We will continue to study what these tables are telling us in the weeks to come. For now, it’s enough to say that they confirm our theory with regard to FOMC announcements and profitability. It also suggests that divergence theories are less impacted by FOMC announcements than originally thought. The only thing we can say is that non-divergent strategies appear to do well during FOMC announcement weeks.

### What actions are we going to take this week (NT8 Week 5)?

Based on the framework/observations above, we are going to run several tests concurrently again this week:

1. We will continue to test the overall performance of the portfolio **(Test 1)**, but we have no expectations based economic announcements.
2. We’re going to run all strategies with one positive week last week (**Test 3**).
3. We will also continue to run Strategies 13 and 14 with the MNQ for the same reason. Both have 7 positive trending weeks in a row. We’ll be running 5 contracts on each. Finally, we’re going to run Strategy 40. **We know Strategy 40 traditionally has 3 positive weeks in a row.** Last week was the second positive week so we’re expecting at least one more.

### Summary

In addition to being on a hunt for “the holy grail of trade strategy” we are also looking for the attributes of the best strategy selection process. As it stands, FOMC announcements (meetings and minutes) and individual performance are the two most important attributes of weekly strategy selection. Within individual performance is the potential to find opportunities based on trends, but these trends should take second seat to FOMC announcements.

At the end of this week, we’ll publish the sixth Mudder Report for 2022 to analyze how the tests outlined above went and if they can tell us anything more about the best framework for strategy selection going forward. We’ve narrowed our process to 3 tests. We’ve also focused our attention on FOMC announcements and the performance of individual strategies. We are also going to continue to develop the theory that the timing of economic announcements is key to strategy performance.

If you have any questions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.
