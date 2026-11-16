---
title: Forward Test Update
subtitle: The forward test is up $182K since the beginning of the 2024.
date: '2024-04-11'
updated: '2024-04-11'
url: https://automatedtradingstrategies.substack.com/p/forward-test-update
slug: forward-test-update
post_id: 143466657
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 957
comments: 2
reactions: 6
description: The forward test is up $182K since the beginning of the 2024.
cover_image: images/photo-1561720000-29ba434f1b2c-c06952b3c4.jpg
downloads:
- file: downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx
  source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit#gid=1820706563
- file: downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx
  source: https://docs.google.com/spreadsheets/d/1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/edit#gid=0
---

# Forward Test Update

*The forward test is up $182K since the beginning of the 2024.*

> [Original post](https://automatedtradingstrategies.substack.com/p/forward-test-update) · 2024-04-11 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**Housekeeping:**

ATS is changing. To read more about the change, click [here](../../newsletter/2024-04-01-ats-is-changing-focus/index.md).

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

---

![gray figure](images/photo-1561720000-29ba434f1b2c-c06952b3c4.jpg)

*Photo by [Brett Jordan](https://unsplash.com/@brett_jordan) on [Unsplash](https://unsplash.com)*

### Analysis Paralysis

By far the most common question I get is:

> Which automated trading strategy is the best?

My standard answer to anyone asking the question is: how do you define ‘best’?

The answer to this question is never the same and can change along the journey. So if you haven’t done so already, the best way to answer this question is to create your own forward test. It takes some effort, but it’s the best thing you can do to leapfrog a year or two of the hunt. To read more about how to create your own forward test, click [here](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md).

Once you create your forward test, then you want to use certain metrics to help select the best strategies to use. It’s not hard. What’s hard is losing your entire account because you didn’t do your homework.

The second part of the question is:

> Which metrics do I use to analyze the forward test?

Net profit is good, but doesn’t tell you anything about risk or return. I tend to like strategies with a low MAE ([Max Adverse Excursion](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md)) and average trade time. I also like to look at efficiency ratios and cumulative drawdown.

You can go into analysis paralysis with these things, so keep it simple. Focus on the obvious. The:

- ***first cut*** is simply those strategies with a net profit greater than $0.
- ***second cut*** is strategies with at least $100 earnings per trade.

Then, I look at a host of different factors to “value” strategies. Subscribers can look at an example framework for valuing strategies at the end of [this](../2024-03-10-live-test-update-were-up-20k/index.md) post.

Today, I’m going to show you the results of my own forward test. Specifically, I’m going to show you:

1. The net profit of all strategies in the forward test
2. Strategies with a net profit greater than $0
3. Top 3 strategies in the forward test based on earnings per trade

First, I want to step back for a quick overview of how we got here.

**The ATS Forward Test**

ATS started with a simple nine strategy backtest published in January of 2021. Those initial backtests led to the development of better strategies that were used to create the ATS Forward Test. The forward test is based on live data rather than historical data. So, the forward test takes longer to run because it’s in real-time, but the results are **more reliable**. That does not mean that the forward test is indicative of future results, only that it is a better model of how a strategy performs over the test period.

The forward test I’m about to share with you was created from the [Q1 2024 Backtest](../../../downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS%20Q1%202024%20Backtest%20%28Public%29.xlsx "source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit#gid=1820706563"). It shows forward test results for the last three months:

- The first chart shows all strategies in the forward test that have taken a trade in the last 3 month. Total net profit is: **$182K.**
- The second chart shows all strategies in the forward test with a net profit greater than $0. Total net profit is: **$378K**.

So, if you’re looking for a place to start, you’ll want to look at the second chart:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/7c5572a3-898d-4986-aeb9-97c1038fe787_3009x1692.png)

It is important to note that not all strategies are in the forward test, only the strategies in the [Q1 Backtest](../../../downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS%20Q1%202024%20Backtest%20%28Public%29.xlsx "source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit#gid=1820706563") made it to the forward test. More importantly, if a strategy is not included in the backtest, it does not mean it is a bad strategy. Unfortunately, the number of strategies I can backtest/forward test is limited.

I also want to point out that not all strategies are run on the same number of contracts, so a better measure of performance is the average net profit per trade.

Here’s a look at the trade level profit per strategy:

![](images/9ce5d03a-eec3-46e3-b730-b7e1c285e179_3009x1692.png)

Strategies 32, 15 and 59 have the best performance in terms of profit per trade, followed by 71, 25, and 4. Incidentally, Strategy 4 had a big day today, up $30K on four contracts (see [Q1 backtest results](../../../downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS%20Q1%202024%20Backtest%20%28Subscribers%29.xlsx "source: https://docs.google.com/spreadsheets/d/1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/edit#gid=0") to see the time series and parameters used in the forward test).

#### What’s Next?

Look for the Q2 backtest shortly. It’s taking a bit longer this quarter because I’m running two forward tests: one that is based on a 1-year backtest, and another that is based on a backtest over the first quarter of 2024. I’m also adding a few additional metrics like largest trade loss, average time in the market and several efficiency ratios.

Why am I doing this?

I want to see how different the data series / parameter optimizations are for a 3 month vs 1 year backtest. The closer they are, the more I trust the backtest and the robustness of the strategy. I also want to let the *data* lead me to the holy grail, not my expectations. It can be tempting to focus on strategies that I *expect* to perform well even when the data is telling me a different story. I am currently sorting through this mental exercise with live test data.

I hope to have a Live Test update for you in the next two days or so.

Please let me know if you have any questions/feedback/suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com

---

💬 [2 comments](comments.md)
