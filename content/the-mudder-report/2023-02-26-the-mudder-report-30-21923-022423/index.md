---
title: 'The Mudder Report 3.0: 2/19/23 - 02/24/23 (Week 8)'
subtitle: We’re up $114K year to date.
date: '2023-02-26'
updated: '2023-02-26'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-21923-022423
slug: the-mudder-report-30-21923-022423
post_id: 105096726
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1045
comments: 2
reactions: 0
description: We're up 114K year to date.
cover_image: images/6ead1b1c-d292-461a-b440-69090ad8c2a8_1920x1184.jpg
downloads:
- file: downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf
  source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link
---

# The Mudder Report 3.0: 2/19/23 - 02/24/23 (Week 8)

*We’re up $114K year to date.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-21923-022423) · 2023-02-26 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions.

As a quick review, the goal of [the original Mudder Report](../README.md) was to provide a weekly tracking report of some our best strategies (*click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all 60+ strategies*) based on **historical** or **backtest data**. The goal of the *revised* Mudder Report is to provide weekly tracking of some of our best strategies **based on real-time trade data**. In other words, these are the results of our forward test. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**.

These are the results for the **8 week** time period **January 1, 2023 to February 24, 2023**:

![](images/8acd2fbc-5c45-4bfc-973e-356045837c6d_2391x689.png)

We’re up $114K year to date on ~1,360 trades, with a profit factor factor of approximately 1.36. This isn’t bad, but there’s definitely room for improvement. I’ll talk a bit about what I have planned in a moment.

Note, the SimAccount is connected to the Strategy #, so SimAccount13 is Strategy 13; SimAccount15 is Strategy 15, and so on.

Since we’ll be adding strategies at various times throughout the year, the following chart shows when the first trade was made for each strategy. We’ll use these dates as a proxy for start date on the strategies represented above.

![](images/dd8190e1-5683-48bd-bef5-f2fd189dcc64_2066x542.png)

Strategies 2, 26, 44, 44b, 49, 53, 56, 56c, 59 and Portfolio BQ123 have all posted gains. Here’s a chart with the data series, instrument and parameter settings for each strategy as it is currently being run in the SimPortfolioBQ12 portfolio:

![](images/54dc4a6e-d374-4588-8573-dc8b735a9e47_673x190.png)

Note, we’ve removed Strategy 50c1 from SimPortfolioBQ12 due to what I believe is a variation error. *Thank you to Steve for spotting the error.*  While the strategy has performed well over the last 8 weeks (up $3K), it is not the same strategy that was originally included in this portfolio, which defeats the purpose of the test so I’m removing it. As a quick reminder, SimPortfolioBQ12 is a test for a portfolio strategy based on the strategy variations from the [master equity futures portfolio](../../../downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf "source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link") with **the highest percentage of profitable trades**. This portfolio strategy was also successful in our Q4 real-time test.

Over the next three weeks I’ll be thinking about ways to improve overall performance. For example, several instruments appear to be performing poorly across the board. I generally attribute this to a market with more manipulation than others, but this is purely conjecture. It could just as well be a function of the market’s volatility or just the strategy itself, but keep in mind, we’re running strategies on markets that were optimized by instrument. Either way, I’ll be taking a closer look at GC, ZB and ZS as some low hanging fruit for possible cuts in the future.

### Apex Interim Forward-test

In addition to tracking the forward-test above, we’re also tracking a few strategies on Apex. In this way, we’re using Apex in a dual capacity; it is both sandbox and potential funding partner. It also provides another way to gain and share trade performance from a different data source. The biggest difference between the Apex test and the real-time test above is the trailing stop, which makes the Apex test more rigorous/rules based.

If one of the strategies passes the evaluation, we’ll continue to run it through to the live test, however, it will continue to serve as a ***learning experience*** for the test in April. The live test in April will be conducted under a specific framework that will be developed using information gathered with these interim tests.

#### Where are we this week?

As a quick recap, Portfolio C passed the evaluation for a $150K account in week 7. Here’s what we ran last week and where we started at the beginning of the week 8:

![](images/10db7006-e401-4e63-90dc-6afa08f71013_1195x173.png)

Throughout the week two changes were made and posted in the evaluation thread on Substack chat:

1. Added Strategy 53 (HG, 26 min) to Portfolio B based on early week performance.
2. Disabled Strategy 44 (MNQ) in the funded account until we push above $155,100. This is where the trailing stop ends for $150K funded accounts. In other words, we can either withdraw funds at this point or we can continue, but the trailing stop will never go above $155,100.

In week 8, Portfolio B passed the evaluation for a $150K account as well and is now funded. Portfolio A is less than $1,500 away from the $9,000 target.

We’ll be starting this week with the following strategies:

![](images/0a7c7185-a35d-440c-bad5-bc2579350357_1271x245.png)

---

### Housekeeping

Now I need to be a bit of a wet blanket. I’ve said this before, but it’s worth repeating. Just because these strategies are automated does not mean you should just run them and walk away. Whenever I make a live trade, *it is being monitored*. I also have alerts set as insurance. In other words, we’ve automated the decision making process in many ways, but you shouldn’t use these strategies as a way to check out. This is especially the case for funded accounts. Yes, funding partners represent a way to minimize risk, but that doesn’t mean you should disrespect the opportunity to trade on someone else’s account by engaging in riskier behavior than you would if you were trading your own account. If anything, it’s a reason to trade with even greater caution.

In other news, Thursday early morning hours (2am to 7am EST) should be a fun time.

Also, as a heads up, I’ll be taking two weeks off at the end of March for a medical procedure. All subscribers as of March 15 will receive two weeks comped.

Trade well

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

💬 [2 comments](comments.md)
