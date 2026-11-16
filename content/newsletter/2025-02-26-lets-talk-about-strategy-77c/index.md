---
title: Let's talk about Strategy 77c
subtitle: It had to happen...
date: '2025-02-26'
updated: '2025-02-26'
url: https://automatedtradingstrategies.substack.com/p/lets-talk-about-strategy-77c
slug: lets-talk-about-strategy-77c
post_id: 157683904
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Forward test
strategies:
- 77c
wordcount: 1292
comments: 0
reactions: 1
description: It had to happen...
cover_image: images/85fd8c3e-6cc2-4e46-b4ea-68e7ac01bdb3_2547x855.png
---

# Let's talk about Strategy 77c

*It had to happen...*

> [Original post](https://automatedtradingstrategies.substack.com/p/lets-talk-about-strategy-77c) · 2025-02-26 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

Note: Strategy 77c is no longer available through the ATS subscription. Click on the button below to view all strategies included in the subscription.

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

> *“The markets teach you humility and self-awareness.”* – Ray Dalio

I’ve been away from my desk for most of the last two weeks, but I did make a point to check in on the Q1 2025 ATS Forward Test periodically. **Last week was brutal**, which makes now a great time to reflect. I’m also going to tell you what changes I’ll be making to the Q2 Forward Test in response.

The [last Mudder Report](../../the-mudder-report/2025-02-09-the-first-mudder-report-of-2025/index.md) covered Weeks 1 through 5—net profit was $84K, profit factor was 2.58 on 113 trades.

In Week 6, the Q1 2025 Forward Test made another $16K on a profit factor of 3.46 and 32 additional trades.

So in the first 6 weeks of this year, the portfolio made $100K with a 2.67 profit factor on 145 trades. The bulk of that was from Strategy 77c, but which 77c?

<!-- paywall-break: everything below was behind the subscriber paywall -->

### Strategy 77c Parameter Settings: (a) vs (b)

Let’s take a closer look at the difference between 77c under the two parameter sets: (a) and (b).

![](images/0f89bf2c-9c74-413c-9d01-319793286e29_1534x470.png)

#### Configuration (a) — (3 / 1 / -1 / 1 / 3)

Entry Conditions:

- Enter Long when: NetChange > 1 (Strong upward movement) OR NetChange ≤ -1 (Significant downward movement) AND MACD crosses above the signal line. This means trades only trigger during high volatility or breakouts.
- Exit Long when: NetChange is between -1 and 1 (indicating a neutral or consolidating market) AND MACD crosses below the signal line.

This configuration favors breakouts, meaning trades trigger on strong price movements. Fewer trades overall, but they catch momentum moves.

#### Configuration (b) — (3 / -1 / 1 / 1 / 3)

Entry Conditions:

- Enter Long when: NetChange > -1 (Even a slight upward movement) OR NetChange ≤ 1 (Even a slight downward movement) AND MACD crosses above the signal line. This means trades can trigger on almost any bar, *even without strong trends.*
- Exit Long when: NetChange is between 1 and -1 (neutral market state) AND MACD crosses below the signal line.

Let’s be honest ATS family—this strategy doesn’t even make sense under (b) settings. Net change is greater than -1? What does that even mean? Isn’t that everything?

**Million dollar question:** So why are we trading it in Q1 2025 Forward Test?

**Answer:** I fat fingered the parameter settings, but the strategy was doing so well that I let it ride (HODL tribute). What could go wrong with an aggressive strategy that has a seemingly unlimited stop loss and only goes long?

**Last week the portfolio lost ~$30K. That’s almost a third of net profit.**

Most of the damage was due to 77c (b) which was traded on multiple variations. These are actual forward test results for one of those variations: 77c_NQ_74min. It made $8,725 on 20 trades for a profit factor of 1.35:

![](images/075caea9-f8ff-436b-b45a-da7d51dec236_1359x754.png)

And these are the actual trades from the forward test:

![](images/b3495a51-6146-4690-992b-f4bebc2f4214_3272x902.png)

Key Observations:

- All trades exited via session close, meaning the strategy is holding trades **too long** without reaching TP or SL.
- Max Favorable Excursion (MFE) shows that trades experience large unrealized profits, but never lock them in due to a wide TP.

Now let’s compare this to the original parameters (a). Since I didn’t actually run this version of the strategy, I’m using a backtest to compare 77c (a). Here’s a backtest of 77c using (a) parameters over the same time period:

![](images/85fd8c3e-6cc2-4e46-b4ea-68e7ac01bdb3_2547x855.png)

We’ve got $4,800 net income on 3 trades with a 100% win rate and an incredibly low average MAE. These are the trades:

![](images/1bb14df0-9c8b-42e8-a210-cfe1102b7b6c_2184x125.png)

So 77c (b) has a higher net income, but 77c (a) has an almost perfect risk profile.

### **Now What?**

I’ve been at this too long to change course mid-quarter, but I do think changes need to be made for Q2. We’ve got a few options in terms of risk management, ie, fixed stops, trailing stops, adaptive stops based on ATR or a % of median MFE, but let’s start by looking at the best performing variation of 77c (b) so far this year.

This is a comparison of actual results by variation over the last 7 weeks:

![](images/69521c00-569e-454f-9807-b097e306a05c_1056x302.png)

The 43 minute version performed the best, with a profit factor of 2.09 and a net profit of $23,150. Given the data, I will likely continue to run the best variation of 77c (b) in Q2, along with the **original 77c** (a) using more contracts to make up for lack of trade volume. I will also make changes to 15c. Here’s an overview:

- Changing: SimAccount77_NQ43min_31-113 (b): increase to 2 contracts.

  - Adding a stop loss and take profit based on Q1 MAE/MFE trade data
- Remove: SimAccount77_NQ70min_31-113 (b): 1 contract
- Remove: SimAccount77_NQ74min_31-113 (b): 1 contract
- Adding: SimAccount77_NQ43min_311-13 (a): 3 contracts.
- Adding: SimAccount77_NQ70min_311-13 (a): 2 contracts.
- Adding: SimAccount77_NQ74min_311-13 (a): 2 contracts.
- Reducing Size: SimAccount15_ES54min_1090 on 5 contracts to 1 contract
- Adding: SimAccount15_ES55min_1090 on 1 contract
- Adding: SimAccount15_ES46min_1090 on 1 contract
- Adding: SimAccount15_ES74min_1090 on 2 contracts
- Changing: SimAccount15_NQ57min_811 on 5 contracts to 1 contract
- Adding: SimAccount15_NQ20min_811 on 2 contracts
- Adding: SimAccount15_NQ75min_811 on 2 contracts

I’ve also noticed that 77c (b) has a higher win rate during ***trending, low volatility*** markets (strong trend, but smooth price movement). So I’ll be running an enhanced version of 77c (b) that only trades based on a defined market regime. I think we can identify this market regime with the use of ADX and ATR. I don’t have the strategy completed yet, but here’s the logic:

- ADX (Trend Strength) Threshold:

  - Trending: ADX > 25
  - Ranging: ADX ≤ 25
- ATR (Volatility) Threshold:

  - High Volatility: ATR above the median ATR of all trades.
  - Low Volatility: ATR below the median ATR.

Using these two conditions, trades can be categorized into:

- Trending-LowVol (Strong trend but smooth price movement)
- Trending-HighVol (Strong trend with sharp volatility swings)
- Ranging-LowVol (Sideways market, slow movement)
- Ranging-HighVol (Sideways market with whipsaws)

So the regime filter would:

- Skip trades if ATR is above its median (High Volatility)
- Skip trades if ADX is below its median (Weak Trend)
- Only trade in favorable conditions, which is Trending-LowVol.

I’d also like to add a short version of 77c—(a) settings only—for Q2.

What are your thoughts?

Stay tuned for the unveiling of the Incubator portfolio shortly—it contains over 70 strategy variations. There are a few new strategies, but most have already published. I’ll also be sending Strategy 83c out by email on February 28 and I have a fun surprise for you on March 5. Let’s just say I finally figured out how to create my own little [Exocomp](https://en.wikipedia.org/wiki/The_Quality_of_Life_(Star_Trek%3A_The_Next_Generation)). Fun times!

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below.
