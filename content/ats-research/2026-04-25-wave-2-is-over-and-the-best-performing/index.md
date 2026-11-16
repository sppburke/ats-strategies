---
title: 'Wave 2 Is Over: And The Best Performing APM Is....'
subtitle: A new APM logic has been found; Net/DD of 11.79. Wave 2 Found the Tracks. Selene Goes Hunting.
date: '2026-04-25'
updated: '2026-04-25'
url: https://automatedtradingstrategies.substack.com/p/wave-2-is-over-and-the-best-performing
slug: wave-2-is-over-and-the-best-performing
post_id: 195446024
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
wordcount: 1351
comments: 0
reactions: 9
description: A new APM logic has been found; Net/DD of 11.79. She made $11.79 of profit for every dollar of max drawdown.
cover_image: images/a4f16a34-a378-437b-9a31-67133424add8_978x590.png
---

# Wave 2 Is Over: And The Best Performing APM Is....

*A new APM logic has been found; Net/DD of 11.79. Wave 2 Found the Tracks. Selene Goes Hunting.*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-2-is-over-and-the-best-performing) · 2026-04-25 · ATS Research · paid subscribers

***Disclaimer**: This is strictly for learning purposes. This newsletter documents my personal journey building automated futures trading strategies. Nothing here is financial advice. Trading futures is extremely risky. I trade sim accounts for testing and real accounts at my own risk. Past performance does not guarantee future results. If you trade based on anything I write here, that is entirely your decision and your risk. Be prepared to lose your entire account. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

Well that’s a wrap on Wave 2. Time to talk lessons learned, and what is changing for Wave 3, which starts on May 10.

If you are new here, I am obsessed with portfolio management/strategy selection. To answer that obsession I am building automated portfolio managers, or APMs. An APM sits on top of a portfolio of automated trading strategies and decides which trades to actually take based on an internal logic. For this Wave 2 Experiment, three APMs (Hadiya v24, v25, and v26) are sitting on the same ten child strategies, each governing its own simulated account. You can read more about it by downloading the Wave 2 guide, which can be found [here](../2026-04-04-wave-2-apm-experiment-update-reset/index.md).

So how did it go? In this post we’re going to look at:

- what the child portfolio did;
- how Hadiya v24, v25, and v26 performed;
- what Week 3 exposed;
- why Selene v1 is joining Wave 3.

By the end of this post, I think you’ll agree that we are on the brink of something big. It’s the feeling of seeing tracks before seeing the animal.

Let’s get into it…

Here is the per-account weekly P&L for the full three-week run. This is based on running 1 contract of each instrument:

![](images/29700c7f-6510-4be8-986f-8602a79d8cdb_913x725.png)

The children gave back $19K in Week 3. S3 on GC bled almost exactly $11,000 every single week.. The only strategy in the cohort that never had a green week. There is something almost noble about it.

Worth noting on the other side of the trade: Crude was the second-best child strategy this month. If you traded crude in April 2026 and you did NOT make money, write down what you were doing and stop doing that.

So what about our APMs: Hadiya v24, v25 and v26? How did they perform? Did they outperform the children? Will we have a repeat of W1 where child strategies underperformed, but all three PMs still landed positive? Or did the PMs crash?

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/1e09333e-8e29-4e5f-a61d-61a932a7e566_916x265.png)

**Cumulative ranking after three weeks:**

1. **v25 ($41,175)** still on top, exactly like Weeks 1 and 2 said it would be
2. v24 ($31,939) most capital-efficient, Net/DD of 1.12
3. children, raw ($28,925)
4. v26 ($9,685) still the cousin who keeps showing up to family dinners

So v25 won the cumulative race. That’s the good news.

The less-good news: every PM lost money in Week 3. v25 actually had the worst single week of *any* of them, which is what happens when your highest-volume trader takes *more* signals into a failed regime. The root cause is that the PMs were not assimilating information fast enough. Week 3 made this flaw quite visible.

We need a finer-grained filter: a rolling **per-instrument**, **per-direction** win rate:

- For every entry signal, look at the most recent N trades on that exact instrument-and-direction combination (NQ short, GC long, etc.)
- If the recent win rate is below a threshold and the cell has accumulated enough samples, **filter the trade**.

I tested this filter (via simulation) two ways: as an overlay on top of each existing Hadiya, and as a standalone PM with the HMM removed entirely.

These are the overlay results:

![](images/4dce1c2e-c296-4a5f-bbd1-29198ea666d6_906x216.png)

Every Hadiya gets meaningfully better. More profit, dramatically tighter drawdown. v25’s Net/DD jumps from 0.92 to 5.61. Even v26, the family disappointment, looks semi-employable again.

Then there’s **Selene.** Selene is a standalone APM. She was created based solely on this new filter logic. Selene is the stripped-down version of the lesson. No HMM. No broad regime model. No complicated ensemble. Just one question: has this exact instrument-and-direction combination been working recently? Here’s a comparison of Selene with the Child portfolio and Hadiya v25:

![](images/9da8dcf3-a5ed-45bb-87f5-eecb05e91bf5_900x218.png)

*Important caveat: Selene trades are simulation results on the Wave 2 trade set, not live-forward results yet.*

She **is** the only configuration that finished Week 3 in the green. Net/DD of 11.79.

Every Hadiya APM dipped in Week 3, where Selene keeps climbing.

![](images/a4f16a34-a378-437b-9a31-67133424add8_978x590.png)

Selene is also the most selective of the bunch. 126 trades over three weeks, which is about 19% of available signals.

Are you curious about what those trades were? Are you curious about what this new instrument-AND-direction filter (NQ short/GC long) can do? So was I. Here’s what the simulation showed:

![](images/33da664b-9d9e-4acc-8cb1-538e5e43e99d_921x388.png)

Every short side, rejected. While only three weeks of simulated data, these results floored me. They appear too clean to believe.

The rolling-20 win rate on shorts never cleared 0.55, so Selene quietly refused to take any of them. That alone avoided about $108K of losing children trades. She also kept roughly half of the long winners.

The important part is not that Selene avoided shorts after the fact. The important part is that the rule is simple, measurable, and testable going forward.

There is our edge. In a regime where the S&P closed at 7,165 and the Nasdaq printed an all-time high while crude was up nearly 4% on a single Iranian resignation, the short side of these instruments was structurally toxic. Selene gives the decision logic the ability to filter based on both instrument and direction.

![](images/170772e6-cdc6-4636-9a6d-7b0b28cfedc5_1093x693.png)

Strip automated trading down to one goal and it goes something like this: find a measurable edge, deploy capital where the edge lives, stay flat where it does not. Ed Thorp built two careers on that idea, first at the blackjack table and then at Princeton/Newport. Renaissance built one of the great track records in finance on it. Selene is that same idea expressed at the trade level, with a window of twenty observations and a threshold of 0.55. She says no to roughly 81% of available trades.

I am not comparing Selene to Ed Thorp or Renaissance, but the underlying principle is the same: identify where the edge exists, size or participate there, and stay flat where the evidence disappears.

#### What is Changing for Wave 3

I want time to test these changes carefully before I share them with you. **Wave 3 will start May 10**.

Here is what is getting deployed with Wave 3:

1. All three Hadiya APMs get the rolling-WR overlay (default ON)
2. A new PM joins the cohort: Selene v1: She is the simplest portfolio manager in the cohort. Fewer moving parts, easier to reason about, and the most extreme capital efficiency in the simulation.
3. A separate setup guide is coming next week. It will cover:

   - The four new Hadiya parameters and where to find them in NinjaTrader
   - How to add Selene to your account
   - The full Wave 3 cohort: Hadiya v24, v25, v26, and Selene
   - Per-PM account names and any data-series differences
4. Dashboards for both individual and combined APM performance.

#### Final thoughts

Week 3 hurt, but it earned its keep. It exposed exactly the kind of regime change the group-level HMM was structurally blind to, and it handed us a clean, testable filter for Wave 3. There is something to be said for losing weeks that pay you in information.

Wave 2 exposed a failure mode. Selene is the cleanest testable response to that failure mode. Wave 3 will tell us whether this was an artifact of one three-week sample or the beginning of a real portfolio-management edge.

That is Wave 2. Three weeks, ten children, three Hadiyas, one new moon goddess, and one losing week that taught us more than the two winning ones combined.

Wave 3 starts **May 10**. Setup guide ships before then.

Questions, comments, concerns: send them in.

Until then,

Celan

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
