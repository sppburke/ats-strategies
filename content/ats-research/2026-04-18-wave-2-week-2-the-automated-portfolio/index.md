---
title: 'Wave 2, Week 2: The Automated Portfolio Managers Are Up; v25 Is Up $72,628 '
subtitle: Week 2 Performance is in...
date: '2026-04-18'
updated: '2026-04-18'
url: https://automatedtradingstrategies.substack.com/p/wave-2-week-2-the-automated-portfolio
slug: wave-2-week-2-the-automated-portfolio
post_id: 194547888
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
wordcount: 1381
comments: 1
reactions: 6
description: Week 2 Performance is in...
cover_image: images/aa494e5c-dcbb-4734-b22f-133794fa1363_1781x1001.png
---

# Wave 2, Week 2: The Automated Portfolio Managers Are Up; v25 Is Up $72,628 

*Week 2 Performance is in...*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-2-week-2-the-automated-portfolio) · 2026-04-18 · ATS Research · paid subscribers

***Disclaimer**: This is strictly for learning purposes. This newsletter documents my personal journey building automated futures trading strategies. Nothing here is financial advice. Trading futures is extremely risky. I trade sim accounts for testing and real accounts at my own risk. Past performance does not guarantee future results. If you trade based on anything I write here, that is entirely your decision and your risk. Be prepared to lose your entire account. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

If you’re new here, I am obsessed with strategy selection. To answer that call I’m building automated portfolio managers, or APMs. An APM sits on a portfolio of strategies and makes decisions about which trades to take. For this Experiment, it is three portfolio managers that govern ten child strategies. Each APM trades its own account.

The child strategies, parameters, data series and instruments used for each strategy are included in the [Wave 2 Reset Guide](../2026-04-04-wave-2-apm-experiment-update-reset/index.md). I tell you everything you need to get set up there and if you have any issues, or get stuck, send me an email.

In addition to strategy selection, APMs also solve a question I get all the time: what happens when you want to run a portfolio of strategies on one brokerage account, ie, one child strategy is long NQ and another is short NQ at the same time?

This is the conflicting-position problem, which becomes a portfolio allocation problem. **Portfolio allocation is about deciding how much capital sits behind each strategy.** If you have $100K and ten strategies, you’re implicitly (or explicitly) deciding how much margin and risk each strategy is allowed to consume. Does Strategy 3 on GC get the same allocation as Strategy 1 on HG? Are you sizing by margin, by expected return, by risk contribution, or trade duration (my personal favorite)?

**For APM’s, the allocation problem is solved with logic and netting in two ways:**

*First, allocation numbers become fictional when strategies net each other out.* If you’ve allocated 10% to Strategy A (long NQ) and 10% to Strategy B (short NQ), and they cancel, your actual NQ exposure is 0%. The allocation framework says you’re deployed, but the reality is you’re flat.

*Second, your effective allocation defaults to whatever the netting math produces, not what you designed.* When two strategies conflict, the one that entered first determines the position. The second one either reduces it or flips it, depending on size. So your actual portfolio composition is shaped by ***signal timing*** rather than by your allocation decisions.

**This is where APMs come in.** An APM is making an allocation decision at every single signal. It is baked into the **selection logic**.

**So how is the Wave 2 Experiment going?**

We’ve got three PMs running side by side: **Hadiya v24, v25, and v26**. Each one manages the same ten child strategies using a slightly different selection logic.

Week 1 result: all three PMs finished green on a week where the raw child portfolio lost $7,424. That is the result I am looking for. Here’s how the child strategies performed that first week:

![](images/0c9dbbe0-f257-47e7-8430-bc4cd0f9bf21_1781x1010.png)

*April 5 - April 10th, 2026*

And this is how the three APMs performed against those child strategies:

![](images/96c0d949-092a-43e6-ac5a-51042e8cd303_1781x580.png)

*April 5 - April 10th, 2026*

v25 was the clear winner. APM Hadiya v25 performed better than the child strategies and the two other Hadiya APMs.

**Where are we after two weeks?** **Is APM Hadiya v25 still performing better than the other two APMs?**

First let’s look at how each of the child strategies performed over the last two weeks combined:

![](images/35700fec-9d8e-4464-a8fc-c37fa7bdcebb_1781x1010.png)

*April 5 - April 17, 2026*

***Note: Be sure to use the data series I give you in the*** [Wave 2 Reset Guide](../2026-04-04-wave-2-apm-experiment-update-reset/index.md) ***to get these results.***

This was a great week for child strategies. Especially Strategy 1 and 3 (NQ). The raw child portfolio put up **$63,149 on 210 trades**. Friday alone contributed $24,385. The best PM (v24) managed $43,171 on 191 trades. v25 came in at $43,000, and v26 managed only $14,509.

And this is how each PM performed over the same two week period:

![](images/52971a20-9eae-427c-9d00-6384cffbd3f8_1781x580.png)

*April 5 - April 17, 2026*

v25 is still the clear winner over the two week period producing $72,628 while the underlying portfolio produced $55,725. The best part is that APM Hadiya v25 did this with **58% less drawdown**.

What exactly does that mean?

Let’s take a minute to review a few drawdown definitions to make sure we’re on the same page:

- **Max Drawdown (Max DD):** The largest peak-to-trough decline in the equity curve. If equity goes from +$50K to +$23K, that is a $27K drawdown. It measures the worst fall from your best point, the deepest hole you had to sit through.
- **Absolute Drawdown:** How far the account dropped below its starting value. If you started at $0 and equity hit -$7K before recovering, absolute drawdown is $7K. This answers: did I go underwater, and by how much?
- **Active Drawdown:** Where you are right now relative to your equity peak. If your peak was +$50K and you are currently at +$40K, active DD is $10K. It is the live version of drawdown. Are you in a hole right now, and how deep?

These numbers together tell you something net P&L alone just can’t: how much pain did it take to get here?

As you can see from the chart below, the children strategies made $55,725, but to get there, they endured a **$65,099 max drawdown**, meaning at one point, the equity curve was $65K below its peak. In contrast, v25 made **more** money ($72,628) with **less than half the drawdown** ($27,258).

![](images/06241f23-a5ec-4b81-b369-a2a90e6f1171_982x297.png)

*Max DD and Absolute DD match here because every account went underwater before recovering, making the starting $0 the pre-trough peak in all four cases.*

And, its Net/DD ratio is 2.7, which means that for every dollar of max pain, we get $2.70 in profit. That is 3x more capital-efficient than child strategies alone.

![](images/089cf491-9d67-4876-8484-19006cbd84d4_1781x1156.png)

***Net/DD Ratio:** Net P&L divided by Max Drawdown. For every dollar of max pain you endured, how many dollars did you make? Above 1.0 is good. Your profit exceeded your worst drawdown. Below 1.0 means you suffered more pain than you earned.*

v25 did not just beat the children on net. It beat them on every risk metric.

Here’s an equity curve to help further illustrate the difference in drawdown. As you can see, the child strategies experience the greatest trough at -$65K.

![](images/aa494e5c-dcbb-4734-b22f-133794fa1363_1781x1001.png)

So the next obvious question is: what is the logic for each of these APMs and what’s so different about v25?

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/8fc2d9f1-f295-46ac-b4b2-816d47929ddd_2896x1590.png)

**The three APM versions, in plain English:**

- **v24 is portfolio-wide.** One state machine runs across everything. The four states are Steady, Isolated, Clustering, and Trap. When losses start clustering anywhere in the portfolio, the whole PM enters Trap and isolates every signal regardless of instrument. Best when strategies are highly correlated.
- **v25 is per-instrument-group.** Same four states, but tracked independently per group (EquityIndex, Metals, Energy, Rates, FX). Metals can be in Trap while EquityIndex keeps trading. Filtering only blocks signals for the groups that are actually in trouble.
- **v26 is per-group plus auto-calibrating.** Same architecture as v25, but it learns what counts as “clustering” from each group’s own loss-spacing history instead of using fixed thresholds. Metals (loses fast and clustered) gets a different clustering definition than Rates (loses slowly and sparsely). The data sets its own rules. v26 was supposed to be the flagship. Auto-calibrating thresholds, learning from recent trade history, adapting its filters in real time. Two weeks in, it is the only PM that did not beat the children cumulatively.

v24 makes the allocation decision portfolio-wide. v25 makes it per instrument group. v26 tries to make it adaptively per group. The APM logic is also an allocation engine. When v25 puts Metals into Trap while EquityIndex stays in Steady, it is re-allocating away from Metals toward whatever EquityIndex is doing. The allocation is dynamic, driven by regime, and handled automatically instead of being a static percentage set once a quarter.

This does not mean auto-calibration is a dead idea. It means the current implementation needs work. I have already identified the root cause. A fix has been applied. These changes will take effect in the next run.

#### Final Thoughts

All three PMs beat the children on the losing week. None beat the children on the winning week, but cumulatively, v25 finished ahead, and it did it with a fraction of the pain.

Two weeks down. One to go.

Please let me know if you have any questions/comments/concerns.

— Celan

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)

---

💬 [1 comment](comments.md)
