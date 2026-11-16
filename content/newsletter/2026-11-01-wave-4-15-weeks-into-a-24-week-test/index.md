---
title: 'Wave 4, 15 Weeks Into a 24-Week Test: Wrong Thesis, Right Question'
subtitle: Big Changes This Week
date: '2026-11-01'
updated: '2026-11-02'
url: https://automatedtradingstrategies.substack.com/p/wave-4-15-weeks-into-a-24-week-test
slug: wave-4-15-weeks-into-a-24-week-test
post_id: 222939177
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
tags:
- Selection models
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 1264
comments: 0
reactions: 4
description: Big Changes This Week
cover_image: images/e9e9189d-bd9c-40e3-99f0-910582e7a9a6_1672x941.png
---

# Wave 4, 15 Weeks Into a 24-Week Test: Wrong Thesis, Right Question

*Big Changes This Week*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-15-weeks-into-a-24-week-test) · 2026-11-01 · Newsletter · paid subscribers

![](images/4d9b9bf0-28d1-44f0-892d-51d9d0452b54_1323x561.png)

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

**Housekeeping***:*

The Christmas Package goes out this year on December 25. That includes full source code for a handpicked set of strategies from the front page of atsforwardtest.com. **The package goes to paid subscribers as of November 9.**

Several of you have asked about The Seed. The Seed is only available to Founding subscribers ($12,733 annual subscription). It includes the top 50 strategies on atsforwardtest.com, and takes about 5 minutes to install on NT8. Testing takes about a week once strategies are selected, and deliveries are made every Friday.

Okay, let’s get into it…

---

#### In Brief

- The last two weeks were the worst of the test.
- The volume thesis got graded.
- The diagnosis moved: not which days to trade, which strategies to run.
- So the test changes. New Selection Model for Wave 4.
- We’ll also get a quick update on the selection model picks from last week

---

We’re on the hunt for the holy grail of automated trading strategies, and these two weeks were the hardest test yet.

- The W4 portfolio lost $22K and then $32K, four straight red weeks, cumulative now −$60K.
- The Automated Portfolio Managers (APMs) lost $73K, and then $150K.

The hope at the start was that the APMs would make money **no matter what**, even when the book underneath them was losing. Fifteen weeks say that was too ambitious: management multiplies the book it’s handed, and no manager in the fleet has turned a losing stretch green. The better flywheel is simpler: an APM that beats the book’s selected picks. Selection picks the strategies; management runs them.

What is that new strategy selection layer?

It’s simple, and run retroactively it turns the same fifteen losing weeks into $63K at a 2.84 profit factor. I’ll share the exact model logic and the new child strategy picks for the Wave 4 Portfolio in a moment, first let’s take a look at volume.

Two weeks ago I said volume was the defining feature of the best market. What we found this week is that the conditions these strategies were built for (busy market, no news pending), paid $29 a trade for thirteen weeks and then *charged* $214 a trade for two. New regime or minority conditions? It’s hard to say without more data, but when the filter says the market is ‘good’ and the book still loses, the question is no longer which days to trade, it’s which strategies to run.

#### What Happened?

***Week 14*** opened the way the forecast wanted, modest volume Monday through Wednesday, then Meta reported Wednesday night, and dropped 7%. Thursday ran 65M shares **down** 2.9%, and Friday faded on an oil driven decline.

***Week 15*** was the Fed and the earnings tail. The Fed held at 3.75% to 4.00% on Wednesday, with a December hike still priced. Ten voted to hold the rate at 3.75% to 4.00%, and two voted *against* the hold. The split itself was news because September’s hike passed unanimously. For traders, the hold was expected, but the vote count told everyone **December is live**. That gives lots of weight to Friday’s jobs report and the November 10 CPI.

Week 15 ended with Thursday’s selloff, Apple and Amazon mixed after the close, and Friday the Nasdaq slid toward correction territory on **the heaviest volume this test has ever seen**:

![](images/b3e41d64-898e-48a9-a517-b4a0f5ccfeea_1073x468.png)

> *“October. This is one of the peculiarly dangerous months to speculate in stocks. The others are July, January, September, April, November, May, March, June, December, August, and February.”*
>
> Mark Twain, from *Pudd’nhead Wilson*

#### Where Do the Single Strategies Stand?

Not all is bad news. There does appear to be a consistent top 10 on the leaderboard. Together, these ten are up $146K at a 1.36 profit factor on a $26K drawdown. The strategies that have performed well regardless of the market, kept doing exactly that. This is the foundation for the selection model. Here’s a look at the top 10 strategies on the leaderboard:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/d7f16d2a-10b1-4781-bb00-8e9f4e97765a_1076x767.png)

Strategy 3 is the new leader of the whole test: up $11,500 in the repricing week, and $8,490 through the last two weeks. 42 added $5,500 and now sits third all time at a 2.32 profit factor on 22 trades, 130 added $3,650, and 108v2 stayed green.

#### The W4 Selection Model

Anyone can pick the top 10 strategies in hindsight, but what kind of forward looking selection model would have gotten us here? I looked at the performance of several models. Here’s the break out:

![](images/03817165-5680-40b3-bd3d-6cf20fc3b642_1076x603.png)

The winning selection model is S6 **‘positive to date, and not red last week**’. S4, ‘**top 5, last 4 weeks**’ is also running hot.

So, on the record for the week of November 2 to 6, there are no changes to the APMs, but these are the only strategies that will be enabled.

S4’s five, by recent form:

- Strategy 3
- Strategy 42 (NQ)
- Strategy 130
- Strategy 108v2
- Strategy 121A

S6’s shelf, positive for the test and not red last week, the full enable list:

- **Strategy 3**
- **Strategy 42 (NQ)**
- **Strategy 108v2**
- **Strategy 99**
- **Strategy 130**
- **Strategy 14 (ES)**
- **Strategy 14 (GC)**
- **Strategy 44**
- **Strategy 121A**
- **Strategy 49**
- **Strategy 42 (ES)**
- **Strategy 47 (CL)**
- **Strategy 41**
- **Strategy 47 (RTY)**

The two rules merge into one list, and since every S4 name is already on S6’s shelf, the merged list is **S6’s fourteen.**

#### The Trading Derby Update

The last two weeks spared nobody.

![](images/fab201fb-07b0-497a-a955-9f8b64371cea_1672x941.png)

Tessa and Tracy gave back $39,260 and $34,528 in week 15 alone. Ricky went from $41,721 to −$865 in ten sessions. Sydney, Greta, and Charlie are out of the lineup, but from the parking lot they lost another $98,772 these two weeks, which makes *not* counting them our best trade of the stretch.

#### The Selection Models Scoreboard

Last Saturday’s post introduced the atsforwardtest.com selection models and featured several that had never had a red week. That changed last week. Here’s the update:

![](images/93881677-1487-42e9-bd19-614b9767818d_1080x882.png)

Two perfect selection model records survived: V2.7 and A4. My favorite is A4.

What’s A4’s secret?

A4’s rule is to **pick the lowest profit factor among strategies that have won half their weeks**, so you will never find them on the Front Page of atsforwardtest.com. These strategies are not available on the front page.

Picks for A4, V2.7 and A3 are below, but can also be found on the Selection Models tab. If you have any difficulty viewing the page, please send me an email.

![](images/304b47d2-3f64-4aed-8337-2d110c76aac7_1232x1752.png)

![](images/ee4bfdc1-dae1-48e3-93f8-443461a5b14e_1234x1490.png)

![](images/e49fbf53-4713-4210-a614-8bfb722f03f0_1234x1520.png)

#### Final Thoughts

The volume thesis explained thirteen weeks of losses and then met two weeks it couldn’t (read: the fleet lost in the market it was built for).

The question this test was asking has moved: not when to trade, but what to run.The maître d’ and the chef were introduced last week as separate experiments connecting in Q1. These two weeks are the argument for connecting them sooner: APMs managing the picks of the best selection models, participation rules on top of selection rules.

The forecast for week 16, Monday brings ISM manufacturing at 10:00 and Wednesday ISM services; Thursday is the weekly claims print at 8:30; and Friday is the week’s main event, the October jobs report at 8:30, the first of the two numbers the Fed’s December decision waits on.

V4.1’s two picks, 134B and 149, are on the record, and so is our own merged list of fourteen for Wave 4, which **as of Monday is the Wave 4 book.**

Nine full trading weeks plus a stub remain.

If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com.

---

These are the exact account names to enable for this week:

![](images/ebc5cc3d-af51-4d25-944c-3e9c7841bb58_732x893.png)
