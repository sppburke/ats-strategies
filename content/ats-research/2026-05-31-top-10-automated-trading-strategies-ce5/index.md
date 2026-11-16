---
title: 'Top 10 Automated Trading Strategies From Last Week & The ATS Weekly Alert: May 31 to June 5, 2026'
subtitle: Momentum bled, mean-reversion bounced, V1.6 is retired, and four rebuilt models go live. Then the whole tape holds its breath for Friday's jobs report.
date: '2026-05-31'
updated: '2026-05-31'
url: https://automatedtradingstrategies.substack.com/p/top-10-automated-trading-strategies-ce5
slug: top-10-automated-trading-strategies-ce5
post_id: 199976088
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
- Automated Trading Strategies
wordcount: 1257
comments: 0
reactions: 2
description: Momentum bled, mean-reversion bounced, V1.6 is retired, and four rebuilt models go live. Then the whole tape holds its breath for Friday's jobs report.
cover_image: images/cb714241-2a61-42a2-a0f4-638e227270f7_1298x404.png
---

# Top 10 Automated Trading Strategies From Last Week & The ATS Weekly Alert: May 31 to June 5, 2026

*Momentum bled, mean-reversion bounced, V1.6 is retired, and four rebuilt models go live. Then the whole tape holds its breath for Friday's jobs report.*

> [Original post](https://automatedtradingstrategies.substack.com/p/top-10-automated-trading-strategies-ce5) · 2026-05-31 · ATS Research · paid subscribers

***Important:** ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live.*

*ATS “alerts” are research notifications that identify strategies, posts, tests, or market conditions that may be worth reviewing in simulation. They are not live trade signals.*

*Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading.*

*Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation.*

*There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.*

---

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

ATS publishes automated trading strategies (C#). Some of those strategies are in the forward test. The Weekly Alert is an attempt to find models that select which of those strategies in the forward test (and Incubator) look like the strongest candidates. The following week, every call gets reviewed against actual P&L. Bad weeks get reported the same way good ones do. That is the point of a public model.

In this week’s Weekly Alert we will:

1. Score last week’s picks (W22: May 24 to May 29), and retire V1.6
2. Review where we stand, eight weeks in, with the full per-week scoreboard
3. Explain what’s changed
4. Unveil the rebuilt (research based) models
5. Break down the W22 inversion, where the shock receded and the models split
6. Publish this week’s W23 picks (V1.5, plus experimental V1.7 and V1.8)
7. Walk the economic week ahead (full five days, jobs Friday)
8. Close with the Top 10 strategies from last week

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### Last Week’s Score (W22: May 24 to May 29)

**V1.5 went 2 of 5. Net P&L: −$13,356.** A losing week, but a fraction of W21's −$50,920.

![](images/cb714241-2a61-42a2-a0f4-638e227270f7_1298x404.png)

Here’s the full hit or miss list for V1.5:

![](images/e7e985d8-b61a-4b9b-a322-9560bbba24fc_1300x476.png)

The top momentum signal (Strategy89 NQ) reversed hard again, $5,425 to −$15,255, the same continuation-into-reversal pattern that defined W21. The rest of the book held: the HG (copper) variant of S89 was the week's best pick at $7,375, and Strategy1 Enhanced scraped a hit. One bad NQ name drove almost the entire loss.

V1.6 went 0 of 3 sized, net −$32,243, its worst week, and its last. **I am retiring it.**

![](images/941524c9-075c-47f2-b820-b38efa03af83_1296x458.png)

The classifier put its three highest-confidence OVERSIZE bets (0.86 to 0.94 p_hit) on the three losers, and skipped the two that worked, including the $7,375 winner. That is not a bad week of luck. It is a model doing the opposite of its job, **consistently**. So there’s only one thing to do.

Retire V1.6.

V1.6’s whole premise was that a machine-learning classifier *could* size the V1.5 picks, bet big on the ones likely to hit, skip the ones likely to miss. Its backtest was spectacular. The only test that counts is what happens after it goes live, however. So I took all 20 of V1.6’s live picks (W19 to W22) and asked one question: did its confidence predict reality? Here’s the answer:

![](images/5abb308c-5142-483b-a48a-c592ad60a79d_1292x232.png)

The picks it was most sure about hit 14% of the time. The picks it wanted to throw away hit 60%. Statistically, its confidence is negatively correlated with outcomes (−0.43). You would have done better betting against it.

**V1.7 went 3 of 5, net $13,320.** Its first winning week, and a clean one.

![](images/15160ef5-78c2-4dfa-9b9e-79c62838da2e_1316x658.png)

**V1.8 went 3 of 6, net $12,080.** Same bounce, one extra name.

So where do we stand with all models as of today? Here’s a heat map showing net income for each model over the test period.

![](images/871dc1d1-d554-48a6-90af-85d37ebf248d_1302x386.png)

*Values in thousands. Gold underline marks the live-forward-test rows. Green = positive week, red = negative, intensity by magnitude.'*

Clearly we’re in need of a pivot, especially for V1.6, which just couldn’t make the leap from great backtest to great forward test.

#### What’s The Problem?

Every model we’ve looked at so far was validated by asking one question: did it make money over the test period? Every one of them could answer yes, because the test period happened to suit. The backtest was measuring ‘did this make money in early 2026,’ not ‘does this have a real, repeatable edge.’

Each of those models was selected on the strength of its backtest. That was the root error. So the process has changed. Every candidate now has to clear four tests before it earns its place.

![](images/ffb7643a-fad9-49eb-8aed-a30e45d2f841_1294x558.png)

That first one is the heart of it. Past models would have been rejected by this bar alone. These models have already cleared the one test its predecessors never even took, beating random, out-of-sample, across weeks. Now it has to prove it live.

### This Week’s Picks

#### V1 Generation Picks

These are the old models and their picks for the week.

![](images/3c437b49-07c0-4bcf-b5fe-6acc841b115d_1400x626.png)

![](images/0a296be3-be75-44e3-acd6-51406fc9eda2_1326x592.png)

![](images/da6de6dc-42f6-4cd2-9f93-dee496faaad6_1324x698.png)

**V1.8, experimental (not advice):** Same rule as V1.7 with no family cap and no top-5 trim. This week the loser pool is small enough that V1.8 equals V1.7, 5 picks, identical list.

#### V2 Generation Picks

The V2 generation is what survived a research sprint in mid-May. I put four families of method, scored on weeks they were never built on: free-selection machine learning, slope ranking, APM-logic overlays, and the portfolio-theory canon. Most of it washed out, the free-selection ML worst of all.

Four ideas cleared the bar, and they are the four models below. The strongest single configuration in the lockbox: **slope ranking paired with conviction-based sizing, returned $103,357 at a 1.51 profit factor and a 68.2% hit rate across W16 to W20, all weeks held out from the build**. That is still a backtest.

![](images/24569358-7985-4c86-a8e9-0e45461d1dd3_1320x810.png)

![](images/c2942e86-476e-44dc-93a7-afc6a2ed5d14_1338x390.png)

![](images/c309d944-8df9-4880-ad2d-d9a69b046c52_1328x534.png)

![](images/ad28285a-acac-4ac0-b4c0-b9dde6520b8c_1326x530.png)

![](images/14750139-e810-49d0-b2c1-1b1b63a07f3f_1342x592.png)

I will post each model's result here next week alongside the original stack and a random-pick benchmark.

#### The Economic Week Ahead

Full five-day week, and it ends on the jobs report.

![](images/a13d0403-ead8-40b6-b147-79ac0320a273_1344x754.png)

**The setup:** a normal five-session week, front-loaded with ISM and back-loaded with the jobs number. Wednesday and Friday (NFP) are the two biggest volatility nodes, with JOLTS giving Tuesday a catalyst and Thursday carrying two 8:30 prints of its own. It is also the last data-heavy week before the Fed blackout, which begins Saturday June 6 ahead of the June 16 to 17 FOMC. That makes Friday's report the last clean labor read Chair Warsh sees before his first meeting. Everything Monday through Thursday is setup.

Friday is the trade.

Trade well.

Questions, comments, suggestions: Celan @ AutomatedTradingStrategies@protonmail.com

---

#### Top 10 Strategies From Last Week (W21: May 17 to May 22)

![](images/3cdb7380-b291-4b4a-a6fb-02715a568ff0_1358x976.png)

**Two strategies cleared $10K this week** (Strategy2 Enhanced and Strategy107 NQ), up from just one in W21, another sign of improving breadth. Both sit above V1.5's $10K band cap, so neither is eligible as a momentum pick, the same band-edge cutoff that excluded S89 GC last week. Note the contrast in trade counts: the number-one winner ran 138 trades while the number-three (Strategy9) made $9,925 on just 3. And number-two Strategy107 was last week's dip-buy hit, it shows up here on its own merit, $12,180

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
