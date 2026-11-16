---
title: 'Top 10 Automated Trading Strategies From Last Week & The ATS Weekly Alert: April 19 – 24, 2026'
subtitle: Three overlays are shaping this week. FOMC blackout, Oil & Tesla Earnings; Kevin Warsh Senate Banking Hearing on Tuesday
date: '2026-04-19'
updated: '2026-04-20'
url: https://automatedtradingstrategies.substack.com/p/top-10-performing-strategies-from
slug: top-10-performing-strategies-from
post_id: 194618818
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
- Automated Trading Strategies
wordcount: 1422
comments: 0
reactions: 7
description: Three overlays are shaping this week. FOMC blackout, Oil & Tesla Earnings; Kevin Warsh Senate Banking Hearing on Tuesday
cover_image: images/a997c919-c53a-46cf-a210-a79897ecae49_1149x293.png
---

# Top 10 Automated Trading Strategies From Last Week & The ATS Weekly Alert: April 19 – 24, 2026

*Three overlays are shaping this week. FOMC blackout, Oil & Tesla Earnings; Kevin Warsh Senate Banking Hearing on Tuesday*

> [Original post](https://automatedtradingstrategies.substack.com/p/top-10-performing-strategies-from) · 2026-04-19 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

**4 of 5 calls were hits for the second week in a row on this V1.5 model!**

![](images/3982381e-9b95-4bfb-b0b1-56f43d0f1ded_841x216.png)

Net P&L: Up +$49,648 across the five calls this week. If you had followed [last week’s alert](../2026-04-12-best-performing-strategies-from-last-f64/index.md) and the [one before it](../2026-04-04-best-performing-strategies-from-last/index.md), that is 8 hits on 10 calls and +$90,228 cumulative, which is either a model finding its footing or the setup for a very educational third week. Here’s a look at the equity curve.

![](images/6d7c8b79-3ebd-41cd-b685-6132ece7c134_982x624.png)

The $30K hole was entirely house money. It was profit earned Monday, partially given back Tuesday, then re-earned by Friday. Max drawdown is the standard metric used to describe this hole, but it is not the whole picture. The same curve looks very different depending on which definition you use.

![](images/6661d866-3d94-430e-99af-0a9a42afe9ad_853x220.png)

Two weeks, 10 calls, 8 hits, +$90K net against a max drawdown of roughly $31K. Roughly three dollars made for every dollar underwater. Three-to-one return over drawdown is a respectable ratio.

#### Calls For 4-19 through 4-24

Before getting into this week’s calls, I want to share an answer to a question that someone asked me last week. They asked, “what is all of this about; what’s the end goal?”

That is an evolving answer, but here’s my elevator pitch…

I am in the process of developing two parallel approaches to strategy selection with the hope that they may both feed into the best live executions. The first is automated: a family of portfolio managers (APMs) that manage live signals in real time. You can read more about that [here](../2026-04-18-wave-2-week-2-the-automated-portfolio/index.md). The second is ***this*** weekly alert, an AI assisted model that scores every strategy in the forward test and selects the highest probability candidates for the coming day/week.

![](images/a7a5cc3d-f9c9-472f-a12b-0662a31fbd5e_960x400.png)

Each week the Weekly Alert is scored against actual results.

So how’s the project coming along?

For the second week in a row, we’re at 80 percent for the weekly alerts. If you had followed [last week’s alert](../2026-04-12-best-performing-strategies-from-last-f64/index.md) and the [one before it](../2026-04-04-best-performing-strategies-from-last/index.md), that is 8 hits on 10 calls or $90,228. What about the APMs? The flagship APM (Hadiya v25) is the clear winner over the last two weeks in the [Wave 2 Experiment](../2026-04-18-wave-2-week-2-the-automated-portfolio/index.md), producing $73K while the underlying portfolio produced $56K. The best part is that the APM did this with **58% less drawdown**.

The APM is getting these result from the first three strategies ATS published (Strategies 1, 2 and 3). They were chosen for simplicity more so than anything else. What will happen when we use the Weekly Alert strategies as the underlying portfolio for the APMs? Fun times ahead!

We’re not there yet, but I wanted to share the vision as it stands today.

Now let’s get into the picks for this week…

<!-- paywall-break: everything below was behind the subscriber paywall -->

What were the picks, hits and misses from last week’s Weekly Alert?

![](images/34f92f00-52a9-467b-8c7b-f76445c21f65_869x361.png)

- **Hit rate:** 80 percent, matching last week’s record
- **Net P&L:** +$49,648 across the five calls
- **Two-week running total:** 8 of 10 calls hit

The one miss, Strategy42 ES, came in on just 3 trades during scoring week. Its signal week had only 4. That was the thinnest sample size in the call list, and it was the one that missed. That observation is the reason for what I am doing differently this week.

#### The Experiment: Two Versions of the Top 5

After last week’s Strategy42 ES miss, I want to conduct a quick A/B test to see if a minimum trade count filter improves accuracy. So this week you get two candidate lists.

**Version A is strict V1.5.** Top 5 in-band, regardless of how many trades fired in the signal week. This is the model as published.

**Version B adds a floor of 5 trades in the signal week.** Same bands, same rules, but anything with fewer than 5 signal-week trades is dropped as statistically thin.

![](images/200e00e5-5894-42be-8a2a-6a57189f11e6_865x512.png)

**The difference comes down to one strategy.** Version A takes Strategy77 NQ, which printed +$6,810 on just 2 trades this year. A 100 percent win rate across 2 trades is the statistical equivalent of flipping a coin twice. Version B drops it in favor of Strategy42, which printed +$4,205 on 5 trades and was a hit last week.

Two philosophies are in tension here.

Version A says: the band already does the quality work. That is the signal, and trade count is just another lever to overfit on.

Version B says: A minimum trade floor is a guard against noise, not an overfit.

**Vote below. Next week I score both lists and we see who was right.**

> **Poll:** Which Weekly Alert will be better?
>
> - Version A
> - Version B
>
> 4 votes · published 2026-04-19

I’m torn because I know Strategy 77 is one of my best. When it fires, it’s usually a winner. But, it has only had two trades this year, so the model’s skeptical. We’ll try them both and see which one works best.

#### The Week Ahead

Three overlays are shaping this week. First, we are inside the FOMC blackout period from **April 18 through April 30** ahead of the **April 28–29** meeting. That means no scheduled Fed commentary, and every data print will be read through the lens of what it may imply.

Second, oil remains the wildcard.

Third, this is a heavy Q1 earnings week, with **Tesla on Wednesday after the close** and **Intel on Thursday after the close** as the two reports most likely to matter for NQ sentiment.

And then there is the **Kevin Warsh Senate Banking Committee confirmation hearing on Tuesday at 10:00 AM ET**, which adds a rate-expectations overlay on top of the usual data flow.

- **Monday, April 20.** Light U.S. calendar. **New York Fed SCE Labor Market Survey at 11:00 AM ET.**
- **Tuesday, April 21.** The biggest U.S. data day of the week. **Retail Sales for March at 8:30 AM ET. Pending Home Sales at 10:00 AM ET.** The **Kevin Warsh hearing begins at 10:00 AM ET** before the Senate Banking Committee.
- **Wednesday, April 22.** Light U.S. macro calendar. **U.K. CPI overnight at 2:00 AM ET. Tesla reports after the close.**
- **Thursday, April 23.** Another cluster day. **Weekly Jobless Claims at 8:30 AM ET. S&P Global Flash Manufacturing and Services PMI for April at 9:45 AM ET. Intel reports after the close.**
- **Friday, April 24.** **Final University of Michigan Consumer Sentiment at 10:00 AM ET. Japan CPI overnight.**

#### Final Thoughts

Two weeks of 4 out of 5. That is encouraging, but the next two weeks will be the real test.

See below for the top performing strategies from last week.

If you have questions or suggestions reach out at AutomatedTradingStrategies@protonmail.com.

---

![](images/327aa1cb-7314-40f8-becf-97ae0171147b_1149x164.png)

#### Top 10 Performers: April 13 – 17

These strategies are from the Q2 Forward Test and Incubator. The selection model pulls from this universe each week.

1. **Strategy94 NQ**: +$32,105. 152 trades, 64% WR, PF 1.73. The standout of the week.
2. **Strategy12 NQ**: +$21,505. 34 trades, 50% WR, PF 2.65. Last week’s call, hit big.
3. **Strategy3 NQ**: +$19,815. 39 trades, 41% WR, PF 2.68. Last week’s call, hit big.
4. **Strategy106 TheBarbell MNQ**: +$19,372. 43 trades, 88% WR, PF 10.74. Outlier-grade PF.
5. **Strategy89 GC**: +$17,150. 214 trades, 65% WR, PF 1.27. Still printing, still moderate PF.
6. **Strategy6**: +$14,050. 13 trades, 38% WR, PF 2.21.
7. **Strategy107 NQ**: +$12,670. 16 trades, 38% WR, PF 2.03.
8. **Strategy3 NW**: +$9,235. 10 trades, 60% WR, PF 1.71. Enabled this week.
9. **Strategy89 NQ**: +$7,330. 131 trades, 56% WR, PF 1.19. Enabled this week.
10. **Strategy77 NQ 70min**: +$6,810. 2 trades, 100% WR. Enabled in Version A only.

New strategies are added to the Incubator every day. I am not forward testing all published strategies. Some have been forward tested, others have not. If you have found a high performing variation, let me know and I will add it to the test.

**AutomatedTradingStrategies@protonmail.com**

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
