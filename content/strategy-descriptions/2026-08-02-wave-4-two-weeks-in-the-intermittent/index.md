---
title: 'Wave 4: The Intermittent Portfolio Is Up $48K, The APMs Are Up $163K'
subtitle: Cary Conformal Leads The Pack at $23K, Up from $15K last week
date: '2026-08-02'
updated: '2026-08-02'
url: https://automatedtradingstrategies.substack.com/p/wave-4-two-weeks-in-the-intermittent
slug: wave-4-two-weeks-in-the-intermittent
post_id: 209399372
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Intermittant Portfolio
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 1558
comments: 0
reactions: 2
description: Cary Conformal Leads The Pack at $23K, Up from $15K last week
cover_image: images/0bfda9dd-4687-4b55-b64b-fc27b8c73f33_1672x941.png
---

# Wave 4: The Intermittent Portfolio Is Up $48K, The APMs Are Up $163K

*Cary Conformal Leads The Pack at $23K, Up from $15K last week*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-two-weeks-in-the-intermittent) · 2026-08-02 · Strategy Descriptions · paid subscribers

*Important: ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)*

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

Before the numbers this week, some reader mail:

> ![](images/15e28212-62b5-480d-b934-4c582250951b_1187x483.png)

First, I want to say thank you to Tim for taking the time to provide feedback. It really does make a difference and I truly enjoy reading about how the experiment is going for everyone. Second, this is the exact question this whole quarter is built to answer. It’s really three questions stacked on top of each other.

**The first is margin.** Wave 4 children were picked partly on how they fit the **time-of-day chart (**thus the name Intermittent Portfolio**)**, and at most 13 of the child strategies are aligned in any one period. None carry overnight. So you’re sizing against day margin on a 13-strategy peak, not a 46 strategy peak. That was one of the two goals of the intermittent design, the other being finding the highest probability window in the first place.

**The second is the initial drawdown.** Margin gets you in the door. Drawdown is what keeps you in the room. On the automated portfolio managers (APMs) specifically: they track strategies from the Intermittent Portfolio, so **mitigating drawdown is part of what they’re for.** The hypothesis Wave 4 is testing is precisely that the managers give you a lower drawdown and a better profit factor than the child strategies the**y** track. And I want to be clear here, because I’ve received this question several times: the APMs can be used with an**y** NT8 strategy, but the better the strategy, the better the APM is going to perform.

**The third is the one Tim is really asking about when he says “a chance to run correctly.”** If the edge is intermittent, showing up in patches rather than continuously, then being undercapitalized isn’t only a risk-of-ruin problem. It’s a sampling problem. You get stopped out of the experiment before the sample finishes. Once again, this is what the windows are meant to resolve. A windowed book holds positions for less of the session, so it should tie up less capital than an all-session book, and I’m actually running the non-windowed version of the portfolio so we’ll have a chance to know if this is truly the case or not.

These are truly exciting times!

Now, Wave 4 performance.

Here’s a look at the win rate, trade count and equity curve for the top three APM performers over the last two weeks:

![](images/fd2ccfcb-b632-4ee9-a9b3-4b11c1fd82e6_3060x607.png)

A handful of strategies in the child portfolio did real work this week as well…

![](images/a8ad325f-c2b6-4960-99a8-d3854a0d4d09_3059x621.png)

Strategy 132 is now the account to watch in this whole test. It led week one at +$6,540 on 46 trades and week two at +$18,920 on 27: two weeks, same name on top, +$25,460 for the test. Strategy 3 on the NQ 88-minute made +$16,640 on six trades this week. Strategy 120a took four trades for +$11,680.

Here’s the scoreboard for all APMs from the last two weeks:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/3464cf92-8340-4a5a-a9f7-3f7be396568b_1193x795.png)

***Week one*** belonged to the APMs. Cary Conformal led at +$15,214 with three of the four Hadiyas right behind, Sentinel finished dead last at −$3,573 after blocking more signals than any other gate, and the raw book lost $5,227. All nine managers cleared that low hurdle.

***Week two*** belongs to the Intermittent Portfolio. It made $53,224 at a 1.51 profit factor. Cary led the managers again at +$22,737. Contrary Carl put up +$19,329. Every one of the four Hadiyas finished green, bunched between +$11,837 and +$17,724. Eight of nine managers made money, up from six, and Tessa Target was the only red at −$9,663, which makes her the only manager down in both weeks. On the cumulative board that leaves eight of nine in the black, with Tessa the only book below zero.

I’ve got four more planned APM debuts for Q3: Selective Selene, Cathi Consensus, VolRegime Vic and Mr. Carver. Here’s the updated leaderboard:

![](images/0bfda9dd-4687-4b55-b64b-fc27b8c73f33_1672x941.png)

The 46 children are the Intermittent Portfolio. Of the 46, 33 traded this week and 13 stayed dark, against 27 and 19 last week; 37 have now traded at least once. Sans management, the book made $53,224 this week and stands at $47,997 for the entire test period.

Last week every APM cleared the Intermittent Portfolio. This week, no single manager has caught it: Cary is closest at +$37,951. The all-nine total of +$163,464 sits well above the book, but that’s nine accounts added together, not any single manager outrunning the children. Here’s the Intermittent Portfolio compared to all nine APMs:

![](images/8858e2e9-8026-4149-a081-512711874153_1124x727.png)

Net P&L answers one question, but what about risk per dollar of profit.

Max drawdown is the deepest peak-to-trough hole each book dug on its way to its result, and it’s the number that sizes an account, because your capital has to fund the hole, not the profit. Net/DD is dollars earned per dollar of that hole, so it’s return on the pain required to hold through it. And dollars per trade is the thickness of the edge on each decision taken.

Here’s every APM/Portoflio on all three metrics, **ranked by dollars per trade**:

![](images/d9c047d4-f7fe-466c-a0d0-afb6ceff71a4_1133x852.png)

The Hadiya family owns the top of the per-trade column, all four in the top five. That is the gate thesis in its purest form: trade seldom, keep what you take.

Cary sits sixth on edge thickness and first by a mile on net per drawdown dollar, **at 2.15**. It wins by **volume of decent decision**s rather than density of great ones, and its decisions stack into the shallowest hole on the board.

#### Next Steps

The Intermittent Portfolio is one forward test of several. The beauty of AI is that it’s allowing me to run several experiments at the same time. Here’s the full map of what’s running and what’s coming:

![](images/28af5b36-f55a-4f08-9c47-bc98f6cc39da_986x990.png)

- The Wave 4 book you’re reading about is the Intermittent Portfolio, top left. Wave 4 Unwindowed is the same strategies with the windows stripped out. It’s the control. Whatever the windowed book earns above it is the measured value of the windows, and after a week like this one, that measurement matters more, not less.
- Wave 3 is 12 children strategies on a different instrument mix that never got switched off.
- Archive is 37 of my best backtested strategies that have never seen a forward test.
- The SSF Pilot is two strategies pointed at ten single stock futures, armed and flat while the SSF market grows up a bit.

The dashed boxes aren’t running yet. The Selection Portfolio would be built by the weekly selection models and re-cut every week, which makes it the only book where membership itself is the experiment. The selection models along the bottom are from a quasi-failed experiment from Q2 that I’m continuing to track.

- V1.5, the magnitude-filtered momentum model, is picking now.
- The Loser-Book, which deliberately buys the book's recent losers, needs three weeks of history and starts next week; and,
- V1.7, the dip-buyer, needs four and starts the week after.

The APM netting question stays open. A book like the Intermittent Portfolio can copy every child trade one for one, or net opposing signals into a single per-instrument position. Several manager variations have been built to test netting models and are now running live in their own accounts. Each runs in three sizing variants:

- Top5 nets only the positions of the trailing-24-hour top five children,
- P6 nets every child’s position at NQ-equivalent notional weight; and,
- P6cap2 does the same, but caps any one instrument at two contracts.

All variants net to per-instrument targets across the child accounts. They aren't on the board, but the experiment has moved from queued to running.

#### Final Thoughts

So there’s a lot going on, but I think we’ll have some definitive answers by the end of the test.

One more thing. A big surprise is coming. Subscribers will be the first to see it. It won’t change what’s being tested, but it ***will*** change how easy it is to watch. And look for an order flow indicator update soon. Developed using loops to collect novel data, the indicator is becoming my favorite tool to gain insight on the current state of the market.

If you have any question, comments or concerns, please contact me here: Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
