---
title: 'Top 10 Automated Trading Strategies From Last Week & The ATS Weekly Alert: May 3 - 10, 2026'
subtitle: V1.6 launches today. Meta-labeling per López AFML. NFP Friday. ISM Tuesday.
date: '2026-05-03'
updated: '2026-05-03'
url: https://automatedtradingstrategies.substack.com/p/top-10-automated-trading-strategies-795
slug: top-10-automated-trading-strategies-795
post_id: 196320361
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
- Automated Trading Strategies
wordcount: 1031
comments: 0
reactions: 6
description: V1.6 launches today. Meta-labeling per López AFML. NFP Friday. ISM Tuesday.
cover_image: images/8ed346ed-5adf-401e-ad27-9e34dc027188_960x457.png
---

# Top 10 Automated Trading Strategies From Last Week & The ATS Weekly Alert: May 3 - 10, 2026

*V1.6 launches today. Meta-labeling per López AFML. NFP Friday. ISM Tuesday.*

> [Original post](https://automatedtradingstrategies.substack.com/p/top-10-automated-trading-strategies-795) · 2026-05-03 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

ATS publishes automated trading strategies (C#). Some of those strategies are in the forward test. The Weekly Alert (V1.5.) selects which of those strategies in the forward test (and Incubator) look like the strongest candidates for the coming week. The following week, every call gets reviewed against actual P&L. Bad weeks get reported the same way good ones do. That is the point of a public model.

This week is a launch week. V1.6 goes live today. Both will be scored side by side. V1.5 stays the headline until V1.6 has at least eight forward weeks of its own.

The goal: use the model to select strategies for automated portfolio managers (APMs) to follow. To learn more about APMs and where we are in the testing process, click [here](../2026-04-25-wave-2-is-over-and-the-best-performing/index.md).

Here’s what we’re going to cover:

- V1.5’s performance picks: how did they do last week?
- The new model: V1.6
- Methodology fixes.
- The macro week ahead.
- Picks for this week from both V1.5 and V1.6
- The top ten strategies overall from last week.

So how did V1.5’s picks do last week?

<!-- paywall-break: everything below was behind the subscriber paywall -->

Two of five calls were hits. Net was negative $21,920.

![](images/9d906567-e072-403b-85e1-5e08b4199339_986x433.png)

Two consecutive miss weeks, but cumulative is still positive.

![](images/2d863905-07ca-4ada-a899-7fcf573b3918_902x132.png)

This is the regression to mean pattern after the early April peak. It was always going to land somewhere.

#### Introducing V1.6

V1.6’s core architecture, *[meta-labeling](https://ssrn.com/abstract=3104816)*, is straight out of Marcos López de Prado, *[Advances in Financial Machine Learning](https://ssrn.com/abstract=3104847)* (Wiley, 2018), chapter 3.6. The validation discipline rolling out with it, purged k-fold cross-validation, is from chapter 7.

V1.6 is one piece of his framework. Chapters 2 (information bars), 4 (sample weights), and 5 (fractional differentiation) are on the roadmap for a future V1.7.

Last month I announced V1.6 as a regime conditional model. The honest update is that regime conditional did not beat V1.5 cleanly. I tested pure momentum at several lookbacks. I tested Sharpe ranking. Win rate ranking. Mean reversion. Passive equal weight. None of them beat V1.5 on the F2026 walk forward.

So I went the other direction. I worked backwards from outcomes.

I built a feature matrix per strategy and per week with thirty-five features, ie. P&L magnitude, MAE and MFE risk shape, lifetime stats, trade activity, regime proxies. Then I trained a gradient boosted tree to predict whether each V1.5 pick would hit.

What V1.6 actually does: V1.6 does not change V1.5’s selection. Same five picks every week. It adds a skip or sizing layer on top.

![](images/8ed346ed-5adf-401e-ad27-9e34dc027188_960x457.png)

Top five features:

![](images/4f7a8d67-b5dc-41c1-84fb-15afbc6320a5_904x357.png)

V1.6 is essentially a meta-filter. **In plain English this means** we’re going to keep strategies that either had a quiet last week or have at least one twelve thousand dollar week somewhere in their history. Skip strategies with recent drawdown stress and no big historical week.

Here is what V1.6 would have done last week, scored against what V1.5 actually did.

![](images/1c8800bc-4b23-4947-b7dc-1d7a826cb99a_962x350.png)

V1.6 advantage was plus $22,970.

#### The Week Ahead (May 4 to May 8)

The main event is NFP Friday. Data on Tuesday, Wednesday, Thursday, and Friday. Friday morning carries the most weight.

![](images/c3b19734-32a6-4e8a-aecd-1df03a0612a8_978x672.png)

Disney and Lyft both report after the close. Lyft on Tuesday. Disney on Wednesday. Neither moves NQ on the print, but both can shape opening tone the next morning.

RE FOMC: The April 28-29 meeting that just wrapped was Powell’s last as chair. His term ends May 15. Kevin Warsh is the nominee. Senate confirmation timing is open. Fed speakers come out of blackout starting Tuesday.

For tight stop scalpers and anything that does not tolerate news spike whipsaw you may want to disable during high volatility. Friday is one continuous volatility regime through 10:30. The 8:30 NFP print plus the 10:00 Michigan release does not leave a quiet pocket between them.

![](images/c666c9a4-77e7-44da-b3c4-9ac835611aa1_968x426.png)

#### Picks For This Week

![](images/cc685f9e-1025-40c9-8dc7-4c30f120f4ca_1002x442.png)

Fun line up this week, but V1.6 is telling me to skip the entire set. A complete pass on this week’s V1.5 picks.

![](images/b271e59f-dfd0-46d2-bb57-92dd23c74645_1025x437.png)

The model’s read is that the regime that produced last week’s signal-week winners is unlikely to persist. This is the most aggressive stance the model can take. I’m not sure what to think of this, but I’m willing to run these two models concurrently for a few weeks to see what happens.

Two ways to read it.

- **Trust the meta.** Do not enable any of the five this week.
- **Trust V1.5.** Enable all five at normal size and treat V1.6 as advisory until it has more forward-tested weeks under its belt.

Until next week plays out, neither answer is right. I will publish the V1.5-B list as the call of record this week, with V1.6 as the adjacent advisory. Both will be scored at the end of next week.

#### Final Thoughts

V1.5 and V1.6 will be scored head to head every Sunday. Same scorecard table.

Wave 3 APMs launch May 10. One week after V1.6. Hadiya v24, v25, v26 plus Selene. All four running on the same ten child strategies as Wave 2.

Two launches in two weekends. Then the data does the talking.

Questions, comments, suggestions: AutomatedTradingStrategies@protonmail.com

---

![](images/1d53e26e-5692-4ae9-8ff3-be4df15c0106_1149x164.png)

![](images/bddc85b2-dce8-4baa-8ef6-1962aff0d1e0_1006x1068.png)

New strategies are added to the Incubator every week. I am not forward testing all published strategies. Some have been forward tested, others have not. If you have found a high performing variation, let me know and I will add it to the test.

**AutomatedTradingStrategies@protonmail.com**

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
