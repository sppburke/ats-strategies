---
title: 'The Mudder Report: Weekly Update 01/30/2022 - 02/04/2022 (NT8 Week 6) '
subtitle: ' Test 2 made $44K last week; Test 4 made $29K; Test 5 made $11K'
date: '2022-02-07'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-01302022
slug: the-mudder-report-weekly-update-01302022
post_id: 48218422
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2386
comments: 0
reactions: 1
description: Test 2 made $44K last week; Test 4 made $29K; Test 5 made $11K
cover_image: images/110baaf2-6bb9-4345-b03d-27a3bbf93699_1424x681.png
---

# The Mudder Report: Weekly Update 01/30/2022 - 02/04/2022 (NT8 Week 6) 

*Test 2 made $44K last week; Test 4 made $29K; Test 5 made $11K*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-weekly-update-01302022) · 2022-02-07 · The Mudder Report · paid subscribers

*Risk Disclaimer: There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

This is the 12th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the reporting structure as well as an explanation for the name.

Just like our annual backtest updates that happen every two months (click [here](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md) for the January update), we’re looking for consistency, but at a more granular level. The goal of the series is two fold:

- to compare weekly stats against annual stats
- to develop a rubric/framework for a ***strategy selection process***

The latter is based on the premise that the holy grail of automated trade strategy may not be static, but more fluid like a chameleon or rather made up of multiple strategies. We are currently testing several theories concurrently to see which one performs better over time.

### Weekly update summary

Last week we had a bit of a revelation — blood is thicker than water in the markets. That is, the timing of central bank announcements, and especially rate announcements, might be a better indicator of performance than week-to-week trends. We know that weeks with FOMC rate announcements tend to do very well for certain strategies, but what about BOE, BOJ and ECB rate announcements? All three central banks had rate announcements last week so we’re going to attempt to answer that question here. In particular, we’re going to look at the difference in impact between non-divergence strategies and divergence strategies. Strategies 37 - 42 are considered divergence strategies.

*For links to all strategies, click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).*

---

### Backtest Analysis

At the end of 2021 we looked at the first 8 weeks of the Mudder Report’s weekly analysis. The observations that came from that analysis can be read in the post: [Mudder Report Analysis](../2022-01-09-mudder-report-analysis/index.md). The most salient observation made was that our original selection criteria was flawed. As a result, we decided that our new selection process should be based on any one, or all, of the following:

1. **trends in net income** from the previous week
2. the **strength of the trend** as measured by profit factor
3. the **individual profile** of the strategy
4. weekly historical **comps**
5. certain **economic announcements** from central banks

We ruled out historical comps, but we’re still developing the others. These were the tests for last week:

1. **Test 1a and Test 1b**: For test 1a we compared the performance of NT8 Week 5 with NT8 Week 6. For 1b we ran a test with all strategies that did exceptionally well because there were three large interest rate announcements coming out last week, including the the BOE. We also ran the reverse of all divergence strategies with no stop loss.
2. **Test 2**: We ran all strategies that were negative with a low profit factor.
3. **Test 3:** We ran all strategies with one positive week.
4. **Test 4:** We ran all strategies with at least 2 weeks of positive trending weeks and a high profit factor. *This is the “flawed” selection criteria that we started using in our first week of the Mudder Report.*
5. **Test 5:** We ran Strategy 10 for its individual performance, but with only one contract. We also ran Strategies 12, 13 and 14 in the MNQ.

We ran all tests, and this is how they performed:

![](images/450c82d1-74c8-4f85-a985-d63921ef4c02_1514x305.png)

###### ***Note: only strategies with more than 2 trades for the week are included in the Mudder Report.***

Let’s see what each test told us.

**Test 1a**: We had central banking announcements from:

- NT8 Week 6 = January 30, 2022 - February 4, 2022

  - RBA (AUD) Interest rate decision
  - Canada GDP
  - BOE (GBP) Interest rate decision
  - ECB (EUR) Interest rate decision
- We expected this to be a positive week and it was. We really wanted to know if it would be better than the previous week. What did we find? Last week had a higher net income than the prior week, but the number of trades fell from 17K to 7K. Last week’s central bank announcements did not appear to be as impactful on our strategies (as measured by trade count) as the prior week’s announcement from the FOMC.
- Based on the first test, which looks at the difference between last week and this week, net profit is actually up — net profit was $56K this week, up from $36K in the prior week. But this number is somewhat misleading because if we had only traded non-divergent strategies in the prior week, we would have been up $112K.

**Test 1b**: Test 1b is an extension of 1a. It builds on the observation that certain strategies do very well during FOMC announcements, others do not.

- The first part of this test was to run strategies that did exceptionally well (high profit factor) to see if they performed as well last week. This is the first time we’ve done this test. We were up $13K. The selection chose 5 strategies and all but 1 was profitable. This is also somewhat of an extension of Test 4, which was up $29K this week.
- The second part of this test was to run the reverse of all divergence strategies with no stop loss. This is the first time we’ve done this test. Every strategy was negative. We were down $42K.

**Test 2:** For Test 2 we ran all strategies that were negative with a low profit factor. We were up $44K. In the prior Mudder Report, the same test was down $64K.

**Test 3:** For Test 3 we ran all strategies with one positive week. We were down $7K. The same test was up $119K in the prior Mudder Report.

**Test 4:** For Test 4 we ran all strategies with at least 2 weeks of positive trending weeks and a high profit factor last week. We were up $29K. In the prior Mudder Report, the same test was down $21K.

**Test 5:** For Test 5 we ran Strategy 10 (again) for its individual performance, but with only one contract. We also ran Strategies 12, 13 and 14 on the MNQ. Test 5 made almost $12K last week. In the prior Mudder Report, the same theory was up $101K. This is because we ran 3 contracts on Strategy 10 last week.

In summary, we have some mixed messaging:

- Both Tests 1b and 4 were up, which suggests this week (for whatever reason) was better than the previous week for those strategies that did well last week. In other words, strategies that did well last week, also did well this week.
- The prior week definitely performed better for non-divergent strategies (Strategies 1 - 36). It also had a high number of trades, which impacts commissions. This is only if you trade the entire portfolio as opposed to selecting a few strategies within the portfolio.
- Test 2 & 3 provided no additional insight.
- Test 4 provides the same insight as the second part of Test 1b.
- Test 5 continues to shine, up $57K last week after being up $101K in the prior week.

There’s a lot going on here. Net profit was better, but this was primarily because divergence strategies did so well. If we just look at non-divergence strategies, they were up $112K in the prior week (FOMC announcement) and down $1,600 last week (ECB, BOE announcement). Conversely, divergent strategies were down $76K in the prior week and up $57K last week. Here’s an overview of how divergence strategies performed last week:

![](images/e08184ea-2d4f-4212-a0de-219b925d9f49_155x245.png)

As you can see, all divergence strategies were positive. In other words, most of the improvement in net income this week over last week came from divergence strategies.

At a glance, it would seem that FOMC announcements are good for non-divergence strategies and that other central bank announcements don’t have the same impact as the FOMC. This theory will take more time to develop, but if we use trade count as a measure of market impact, the FOMC announcement is stronger and tends to create extreme conditions for most indicators. **These extreme conditions cause divergence strategies to lose their edge.**

Based on the FOMC calendar below, **the next announcement is on March 15-16.** We’re going to use the next month or so to conduct additional research to refine this theory.

![](images/be3d656c-b067-4eba-881f-440253407d43_689x665.png)

*[FOMC Announcements](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)*

Next week, we’ll be looking at how last year’s March rate announcement did. If our theory holds, we could have 7 more rate announcements throughout the year to exploit.

### Where does this leave us?

Well it depends on which test we look at. This is the third week that we’ve run different tests for a selection process concurrently. Test 1 was a general portfolio test, not a test for a certain selection process. This is why Test 1 is not included in the results below. Additionally, this is the first week we ran 1b, and we won’t be running it again next week, so it is also not included. If we look at the impact that all other tests had on our overall profits since we began this experiment we come up with the following:

![](images/143c8da2-c617-4ff2-a79f-e1e6f378460f_417x288.png)

**Based on Tests 2 through 5, our total net profit is between -$54K and $105K**, with Test 3 and 5 at the front. We will continue to run these tests this week.

Here’s an update of where each strategy stands on weekly performance. The following Report shows NQ on the left and MNQ on the right.

![](images/110baaf2-6bb9-4345-b03d-27a3bbf93699_1424x681.png)

Unlike the prior week where MNQ performed better than NQ (average net profit for MNQ was half the size of NQ instead of 1/10th the size), this week both the drawdown and net profitability are in line with expectations at 1/10th the amount of the NQ. Still, there are observations from NQ that do not carry over to MNQ. For example, MNQ had unprofitable divergence strategies, whereas NQ did not.

### What Tests Are We Running For Next Week?

- we will continue to select strategies that were unprofitable with a low profit factor in the previous week.
- we will continue to test our original selection criteria:

  - 2+ weeks of positive profitability
  - High profit factor
  - 2+ trades for the week
- we will continue to monitor if GDP or central bank announcements impact the larger portfolio. A large/small number of GDP or central bank announcements is telling us to run more/less strategies. For example, this week we have the following announcements:

  - **NT8 Week 7** = February 6, 2022 - February 11, 2022

    - Brazil Central Bank Announcement
    - Reserve Bank of India Announcement
    - **BOE Governor Speaks**
    - GBP GDP
    - **US Fed Monetary Policy Report** - This is a semi-annual report written by the Fed to the Senate Committee on Banking, Housing, and Urban Affairs and to the House Committee on Financial Services, along with testimony from the Federal Reserve Board Chair. It contains discussions of "the conduct of monetary policy and economic developments and prospects for the future."
  - We’ve got a lot of activity next week, including the semi-annual report to Congress on Friday the 11th at 10am (EST), but a quick glance at strategy performance on the week of the last report saw little impact on trade count.
- we will continue to look at individual performance. Strategy 10 continued its hot streak last week ($12K) and now has 12 profitable weeks in a row so we’re going to run Strategy 10 again, but only on 1 contract. We will also continue to run Strategies 13 and 14 in the MNQ for the same reason. Both have 6 positive trending weeks in a row. We’ll be running 5 contracts on each. Finally, we’re going to press on Strategy 40. **We know Strategy 40 traditionally has 3 positive weeks in a row.** Last week was a positive week so we’re expecting 2 more.

### What actions are we going to take this week (NT8 Week 5)?

Based on the framework/observations above, we are going to run several tests concurrently again this week:

1. We will continue to test the overall performance of the portfolio **(Test 1)**, but we have no expectations based economic announcements.
2. We’re going to run all strategies that were negative last week with a low profit factor (**Test 2**).
3. We’re going to run all strategies with one positive week last week (**Test 3**).
4. We’re going to run all strategies with at least 2 weeks of positive trending weeks and a high profit factor last week. This is the selection criteria that we started using in our first week of the Mudder Report (**Test 4)**
5. We’re going to run [Strategy 10](../../strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md) for its individual performance, but with only one contract. We’re also going to run [Strategies 13](../../strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md) and [14](../../strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md) with the MNQ on six contracts. **We’re also going to run [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) on 5 contracts.**

### Summary

At the end of this week, we’ll publish the fifth Mudder Report for 2022 to analyze how the tests outlined above went and if they can tell us anything about the best framework for strategy selection going forward.

We are also going to continue to develop the theory that the timing of economic announcements is key to strategy performance and that divergent strategies tend to perform better in normal trading conditions. It may also be that our trend dependent theories of selection work best in normal trading conditions as well.

Next week we are going to look at how our strategies performed in the week of:

- January 24 - January 30th, **2021**
- March 14 - 19th, **2021**

These were both FOMC announcement weeks last year.

In the future, we are going to see if we can narrow our focus to a certain day of week, i.e., the day of the FOMC announcement or the day after the announcement.

If you have any questions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.
