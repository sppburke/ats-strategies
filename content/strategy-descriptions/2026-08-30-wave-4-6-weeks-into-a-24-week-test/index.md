---
title: '(Resend) Wave 4, 6 Weeks Into A 24-Week Test: The Intermittent Portfolio Is Up $13K, The APM’s Are Down $8K'
subtitle: Gold Fell $105 in Three Hours on Warsh's First Jackson Hole, One Child Trade Cost Every Gate Manager $10,590, and the Two Exit Managers Are Leading The Pack
date: '2026-08-30'
updated: '2026-09-01'
url: https://automatedtradingstrategies.substack.com/p/wave-4-6-weeks-into-a-24-week-test
slug: wave-4-6-weeks-into-a-24-week-test
post_id: 213282982
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Intermittant Portfolio
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 1837
comments: 0
reactions: 3
description: Gold Fell $105 in Three Hours on Warsh's First Jackson Hole, One Child Trade Cost Every Gate Manager $10,590, and the Two Exit Managers Were Out of It in Four Minutes
cover_image: images/a4a2cdb9-c7ec-4cfb-881e-bd2841101944_1672x941.png
---

# (Resend) Wave 4, 6 Weeks Into A 24-Week Test: The Intermittent Portfolio Is Up $13K, The APM’s Are Down $8K

*Gold Fell $105 in Three Hours on Warsh's First Jackson Hole, One Child Trade Cost Every Gate Manager $10,590, and the Two Exit Managers Are Leading The Pack*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-6-weeks-into-a-24-week-test) · 2026-08-30 · Strategy Descriptions · paid subscribers

*Important: ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)*

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

*Housekeeping:*

First, testing on the “big surprise” is complete. Thank you to everyone who kicked the tires. The best feedback so far was that “it was too analytical,” which was affirming. Calling a technical analyst too analytical is bit like calling a tech CEO neurodivergent—it’s a given. Another trader said he was looking for a speedboat and all he found was a set of directions—LMAO. Jokes aside, all feedback is highly appreciated. Look for a general announcement mid-week.

Second, I’ve received some bad reviews about the prop firm TradeDay. My own experience there was fine, withdrawals included, but several of you wrote in with poor experiences that were similar in nature. The process I wrote about still stands. The shop I pointed at changes. NinjaTrader Prop lists twenty-plus firms [here](https://prop.ninjatrader.com/find-a-prop-firm/). Read the reviews and make the best decision for your situation.

Here’s how I see the whole category. A prop firm that hands you a virtual account instead of a real one is **not** your pal. Your losses are their revenue and your profits are their expense, so the rules are built to align with this goal, which means they are not aligned with your goals. Their goal is to make sure most people never see a payout. That’s the business model, not a scandal. It also makes them *useful* as a limited hangout for traders. I think of them as a driving range. For $49 to a few hundred dollars you get a bucket of balls, posted rules, and somebody else’s ledger on the line while you test a swing, and that’s a fair trade as long as you don’t mistake the range for the course.

On that note, Topstep’s Labs division just dropped [the $3K Challenge](https://www.topstep.com/blog/how-to-get-into-prop-trading): $49 entry, two rounds, each from $0 to a $3K target with a $1K static max loss, capped at 10 micros or 1 mini. No daily loss limit, no consistency rule, no minimum days. Clear both and a fixed $3,000 payout closes the account. **I like it because it’s a challenge, not an evaluation**. An evaluation wears a costume and talks like a job interview; a challenge posts a fixed prize, and **you can** ***price*** **a game that** ***admits*** **it’s a game.**

The napkin: I haven’t tried the $3K Challenge myself and don’t have plans to, but at the cap, either size is $20 a point, so a round is 150 points of profit before 50 points of loss. Even a zero-edge (coin flip) trader taking the whole round as one bracket clears it about one time in four, both rounds about one in sixteen.

Topstep doesn’t run on NT8, so that’s another challenge. You could keep the strategy on local sim and execute its signals by hand in TopstepX, or look into using their API. I expect to see more “prop firms” develop products in this space. Fun times to be a trader!

Okay, that’s it. Let’s get into it...

### Wave 4, 6 Weeks Into a 24 Week Forward Test

Three red weeks in a row for the automated portfolio managers (APMs), and this one was the worst of the test. Through Wednesday morning the nine seats on the board were up $188K for the week. Thursday took back $47K. Friday took back $151K. The board finished the week at −$65.5K.

The Intermittent Portfolio (child strategies feeding the APMs) ran the same path at a fraction of the size: up $19.9K at the same Wednesday high, down $23.9K by Friday’s close. Same signals, same shape, less damage.

![](images/bd3cc30f-f2cf-45d1-be2b-4ae75def657b_1094x524.png)

*Board high for the week was +$187.8K early Wednesday.*

Here’s what happened…

Kevin Warsh gave his first Jackson Hole speech Friday morning and said inflation isn’t slowing enough.

The dollar bid, gold sold.

Dec gold went from $4,656 at the open to a $4,495 low, about 3%, most of it inside three hours.

Strategy 1 on GC went long at 10:36 AM CT at 4611.4, exited at 1:32 PM CT at 4505.8. One contract, −$10,560, the single worst child trade of the test. Here’s a comparison view of how each APM handled that trade:

![](images/3fa06967-7749-42a8-8516-b36de58ae2a7_1081x797.png)

The board lost $48.4K in the 9 AM hour and $52.8K in the 1 PM hour, and the two hours are the same story: gold into the speech, gold out of the child’s exit. Gold was $95.8K of the board’s $65.5K week, meaning the board was positive everything else combined. ZN was the bright spot at $44.3K across the nine seats.

Here’s a look at the top three APMs so far:

![](images/7e644751-5619-44f7-b277-e062006a828b_3103x609.png)

Where do the single strategies stand?

The single strategies beat the managers **again**, and this week the gap is the widest it’s been.

Of the 41 children on the roster, 30 traded this week.

The two size-ups I made in Week 5 both went red the week they went live (of course), but his week both paid. Strategy 134 at five contracts took two trades, both winners, $8,010. Strategy 3 on ZN at ten contracts went six for seven, $5,188. Strategy 104 on NQ went ten for ten, $7,955, and is now at $16,605 for the test on a $3,655 max drawdown. Strategy 3 on NQ added $2,875.

The gap isn't only net. It's what each dollar of profit cost in drawdown. Strategy 104 made $16,605 and never drew down more than $3,655. Tracy Trail made $26,877 and drew down $28,853 to get there. Same order of profit, eight times the pain. That pattern holds across the board: the four best single strategies have each earned at least two and a half times their worst drawdown.

![](images/3df7f09a-739a-46a4-9371-35b80a92cc50_1087x787.png)

Here’s a look at the top 3 single strategies over the last 6 weeks:

![](images/868d283c-b9b4-42da-bca8-659d3b5d0e03_3098x618.png)

And here’s a look at the top 10:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/4868972d-ea14-43ac-b523-23ded6d7fedb_1073x811.png)

#### The Trading Derby Update

Nine seats, five incumbents, four rookies.

![](images/a4a2cdb9-c7ec-4cfb-881e-bd2841101944_1672x941.png)

Rookies start at zero, incumbents carry their full test.

![](images/e5591c1b-4b53-42d3-b335-8255a9f5aa9e_1094x857.png)

Tracy Trail and Tessa Target were the only two managers in the black, $8,738 and $5,139, and they now hold the top two seats by $13K over third. That’s two straight weeks the Exit family has been green while every Gate seat was red.

![](images/f947822f-2781-4501-827f-71f40c715922_1098x652.png)

#### The Rookies

All four went red on their first week.

**Sydney Sessions** was the fleet’s best account on Wednesday, $15.2K on the day, and the fleet’s worst on Friday, −$36K. Since her first trade, she has copied nearly every child at twice the size. Monday, 14 of her 14 entries were doubled. For the week, 69 of 105.

**Charlie Chop** ran unstopped and ungated for most of the week, which is the warm-up, and the warm-up landed on the wrong five days. We’ll see how he does next week.

**Nettles** never held gold. The net-target engine had no GC in its total all week, so he skipped the $10,590 trade, and ***still*** finished −$16,297, about even with Cary. He lost $10,855 in NQ and $5,442 in MGC holding to the net total through Thursday and Friday chop. The netting engine wasn’t the problem this week, and it wasn’t the fix either.

**Greta Guardrail** hasn’t applied a stop yet. Every child runs unstopped until she has enough completed trades on her ledger, and five days wasn’t enough for most of them, so her week is Charlie’s week to the trade: 129 trades to his 128, −$13,656 to his −$13,619, correlation 1.00. The stops start landing this week and that’s when she becomes a different manager.

#### The Challenger

Waiting on the bench is Ricky RiskGate. He’s still off the board, but this week he would have been the best account in the fleet: up $10,563 on 116 trades, PF 1.35. Since going live August 9 he’s up $11,322 on 592 trades.

I’m also still monitoring the retired managers. Contrary Carl finished −$13,439, Hadiya v27 −$16,772 (still trading Cary’s book to the minute), Hadiya v25 −$3,653, and Hadiya v24 was the only retiree in the black, $1,978, on the week the other three Hadiyas lost.

#### Final Thoughts

Six weeks in, the single strategies are doing what they were built to do and the managers aren’t. Nine seats, five of them underwater, none of them above the book. I put a lot of time into the APMs, and the scoreboard says the children would be better off without them.

That said, the children in the Intermittent portfolio were always the ‘co’-equal experiment, not just the signal feed, and a test that only ever confirms what I hoped would be worth two dimes.

But, we still have 18 trading weeks to go (Aug 30 through Dec 27). Seventeen full weeks plus a stub. That puts Wave 4 at week 24 by year end if it runs straight through, with Thanksgiving (Nov 26) and Christmas (Dec 25) each shortening a week.

And with ever week, we get more data because each APM runs on a ledger that currently has over 15K trades on it, every copy timestamped against its child, every exit priced against the child’s exit. That ledger is the asset and I plan on mining it.

So the next step isn’t a tenth manager. It’s the studies that produce the managers. What the copy timing costs, what the exits are worth, and whether the answer to netting is a better engine or fewer children per book.

One of those studies already has a name. This week I start testing a new APM called Quinn. Quinn was inspired by the robots participating in the Robot Olympics.

[▶ YouTube video (M5PcIBeMIvI)](https://www.youtube.com/watch?v=M5PcIBeMIvI)

He comes from the idea that machines can discover strange, non-human trading behaviors that are more durable than the strategies humans design. Instead of optimizing for maximum backtest profit, Quinn rewards out-of-sample stability, robustness, and persistence, then attacks the survivors with perturbations, higher entry costs, regime changes, and cross-market tests. The looped goal: find the trading equivalent of the robot that runs funny, but faster.

If you have any questions, comments or concerns, please contact me here: Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
