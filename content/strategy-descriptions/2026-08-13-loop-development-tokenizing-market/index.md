---
title: Tokenizing Market Auction Mechanics
subtitle: Can We Teach An Indicator to Speak the Market
date: '2026-08-13'
updated: '2026-08-14'
url: https://automatedtradingstrategies.substack.com/p/loop-development-tokenizing-market
slug: loop-development-tokenizing-market
post_id: 210351036
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Intermittant Portfolio
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 1903
comments: 0
reactions: 3
description: Can We Teach A Ninjatrader 8 Indicator to Speak the Market
cover_image: images/abb1347c-5a5e-457a-9df3-6e2edf842e7c_3824x2232.png
downloads:
- file: downloads/gdrive/auctiontranslatorv2__1cZWvgLu8TQ5U0RtE_-n6UOSHnJz-Xc0x/AuctionTranslatorV2.zip
  source: https://drive.google.com/file/d/1cZWvgLu8TQ5U0RtE_-n6UOSHnJz-Xc0x/view?usp=sharing
---

# Tokenizing Market Auction Mechanics

*Can We Teach An Indicator to Speak the Market*

> [Original post](https://automatedtradingstrategies.substack.com/p/loop-development-tokenizing-market) · 2026-08-13 · Strategy Descriptions · paid subscribers

*Important: ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)*

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

> *“There is nothing new in Wall Street.”*
>
> Jesse Livermore, *Reminiscences of a Stock Operator*, 1923

A market is an argument. Every second, buyers and sellers haggle over the right price, and the number you see on the screen is just the last thing that was agreed on. You have options when entering the argument. You can grab whatever's offered right now, or you can sit back, rest your orders, and let the market come to you.

Modern data lets you watch that whole fight in detail: who pushed, at what price, how hard, and whether the price actually moved when they did. Traders call this record **<mark>the order flow</mark>**. Think of it as the transcript of the argument.

There’s a catch, however. That transcript is *exhaustive*. **Thousands of numbers** an hour, far more than any human can read while a market is moving.

Enter AI.

Language models, the ChatGPT/Claude kind, work by chopping writing into small pieces called tokens, then learning which runs of pieces carry meaning. That’s the core trick. A few months ago I pointed the same trick at the order flow. I taught a chart tool to squeeze that *fire hose* of numbers down to a small set of plain word labels, one for each move the argument tends to make. What came back wasn’t really an indicator. It was a loop.

![](images/42f4ce6a-97bc-4274-a408-4f68157cd44d_1350x266.png)

If you’ve never thought in loops, here’s the whole idea, and you already run one every day. Driving, you drift toward the shoulder, you feel it, you nudge the wheel, you check again.

Do a thing. Measure what actually happened. **<mark>Adjust</mark>.** Go again.

Norbert Wiener worked out the math of this in the 1940s and named the field after the Greek word for a ship’s steersman. He made the following observations:

- Feedback that only shoves you back on course is control.
- Feedback that changes how you steer in the first place is, in his words, “a process which may well be called learning.”

So a thermostat controls; a driver who notices she keeps drifting and changes how she holds the wheel is learning. I wanted the second kind on a price chart.

#### Loop Development

The ordinary way to get an AI to do something is to prompt it. You type an instruction, it answers, and you cross your fingers. That’s fine for a birthday poem. It’s a poor way to build anything that has to survive the real world, because a prompt is a single guess with no way of ever finding out if it was wrong. A loop is **<mark>that same guess with a grade and a data request stapled to it</mark>**.

A prompt is a request; a loop is a goal.

![](images/04b00090-873f-4f5a-aab2-dd8930bd24ac_1388x564.png)

Remember Wiener’s line. One instruction is control. A result that changes what you do next is learning. I never prompted this tool into being. I built the loop and let it *grind* until a single label could prove it had earned its keep. What you’re seeing below is the loop’s output run for a 5 hr block on 100x market speed:

**🎬 Video:** [AuctionTranslator_v2_chart_659am_to_11am.mp4 (3:45)](media/auctiontranslator-v2-chart-659am-to-11am.mp4)

The tool watches the transcript and makes an observation about what just happened. It writes that observation down with the exact price and time. A few minutes later it looks at what price actually did and hands its own observation a grade. It is holding itself accountable. Observations that score well earn a louder voice and vice versa. Then it goes around again.

![](images/89be6bf5-28b5-4dc2-b607-5c2a3c5de6d8_900x900.gif)

Every day the loop runs, it banks another stack of graded calls, and every graded call is a vote on which words have earned their voice and which are bluffing.

The Auction Translator you’re getting today is not the same version that ran on day five ([original post](../2026-06-26-the-auction-translator-reading-order/index.md)). Back then it spoke up at nearly everything, trusted labels that have since been benched. By the one measure I actually trust, how often it’s right when it decides to speak, it is many times sharper now than it was that first week. The only thing that changed it was time on the tape.

That’s the quiet promise of a loop, and it runs opposite to how market indicators and strategies tend to *age*: a frozen opinion peaks the day it’s made and fades from there. A loop starts at its worst and climbs, like AI.

![](images/7a238a32-6074-4ca2-a3b7-b7bfacfbe5c2_1350x870.png)

The market has a language, and that language continues to grow. My goal is to teach a machine to speak it fluently.

#### The Auction Translator: 2.0

This is the second iteration of the Auction Translator. The first was based on 1 week of data, **now we have 7 weeks of looped data. 7 weeks of learning.**

<!-- paywall-break: everything below was behind the subscriber paywall -->

The Auction Translator sits on an NQ 5-minute Order Flow Volumetric chart and does one job: it translates raw order flow, who bought, who sold, at what price, and whether it worked, into plain English, in real time. It is a teaching aid. It names what the auction just did, states the measured odds of what usually comes next, and grades every claim it makes against the tape. Here are some possible trade ideas to come out of the 3 hrs covered in the video above:

![](images/abb1347c-5a5e-457a-9df3-6e2edf842e7c_3824x2232.png)

Three places to look: the **translation panel** (top left), the **auction clues** stamped on bars, and the **key** (bottom left) that decodes them.

#### The Translation Panel (Top Left)

![](images/0aa3f76e-2ac0-4505-aad0-6cce0d5d256a_2192x500.png)

Read it top to bottom. It’s one paragraph of thought, refreshed every bar:

- TRADE IDEA: the one-line takeaway; how to treat this auction (trade with it, fade it only on scalps, stand aside). New in V2: when the bigger auction and the current bars disagree, this line downgrades itself; “Bigger auction DOWN, but near-term two-way; stand down / scalps only until it picks a direction.” The headline is no longer allowed to out-shout its own evidence.
- STATE: what kind of auction we’re in right now, and what it implies. The possible states: Topping / Bottoming (an exhaustion read at an extreme), Imbalance UP / DOWN (one side initiating, seeking new value), Two-way (a push one way failed and price is rotating back), and Balanced (rotating inside value, no initiative).
- CONTEXT: the bigger picture; what the last 50 bars and the last 20 bars have been doing, so one loud bar doesn’t drown out the day.
- ACCEPT: the question that separates real moves from fake ones: is value (where volume is actually concentrating) following price, or is price stretching away from it alone?
- STORY: the last few bars as a sentence; what led to what.
- EVIDENCE: what the current footprint literally shows: delta, absorption, stacking, where the bar closed.
- VOL AHEAD: appears when the last bar’s volume-pressure was in the top 20%. On our measured tape, such bars ran ~65% larger next-bar ranges.
- NEXT: the newest line, and the one I’m proudest of. The Translator treats each bar as a word and states the measured odds of the next word: reject↑ 32% · accept↑ 27% · inside 12%. They’re frequencies learned from our own logged tape, tested on days the model never saw, and calibrated to within about 3.5 points (when it says 27%, it happens about 27% of the time).
- WATCH: what would change the read…the next thing on the chart that decides it.
- KEY: the decoder ring, one line at the bottom: t = price ticks, |delta| = contracts of net aggression, “two-sided” = neither side dominant, and 50/20/5 bars = the slow / medium / fast lenses the panel reads through.

#### The Auction Clues (Stamped on Bars) and the Key (Bottom Left)

![](images/dcbc3920-07c0-444d-9e55-de176abb44dc_620x506.png)

Every clue is an **observation about the auction**. Two footer rules in the key decode everything:

- **TEXT SIZE = PRIORITY.**
- Bold-and-boxed = a structural event worth acting on.
- Plain = context.
- Small and faded = narration.
- **COLOR = which side the evidence favors.** Green means the evidence leans with buyers, red with sellers.
- **“17/26 (30d)”** on a tag = that label’s live report card: right 17 of its last 26 calls over the trailing 30 days. More on this below. It’s the heart of the system.

The clues themselves, in plain English:

![](images/eb78f228-54b2-4c49-b4b0-bb3d5aefa0c2_1162x1774.png)

#### What’s Coming Next

Well it took a summer to get this V2 out. Expect a V3 in late fall. What’s the new goal of the next loop? A new alphabet for the<mark> intrabar </mark>language. I tested whether the *sequence* of steps inside a bar predicts the next bar, and it failed. The current intrabar letters mostly transcribe tick noise (94% of them say “mild buy” or “mild sell”), and the absorption letter turned out to be mute. So the letters are being created from **events**: big prints hitting the book, sweeps through levels, absorption that actually held, using the large-order data stream I’ve been recording all along. Then the sequence test runs again, unchanged. If sequences of real trades can spell the next move, that’s how we’ll find out.

The capture engine resumes at Sunday’s open. Every week of new data makes the next recalibration of the grammar sharper.

Questions, comments, concerns: send them in so I can add to the next update.

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)

---

#### [Download the Auction Translator V2 here (click here)](../../../downloads/gdrive/auctiontranslatorv2__1cZWvgLu8TQ5U0RtE_-n6UOSHnJz-Xc0x/AuctionTranslatorV2.zip "source: https://drive.google.com/file/d/1cZWvgLu8TQ5U0RtE_-n6UOSHnJz-Xc0x/view?usp=sharing")

The Auction Translator V2 is a NinjaTrader 8 indicator, not a strategy. It needs an Order Flow Volumetric data series to run. I run it on 5 minute. If it isn’t on a volumetric chart it’ll say so on screen: right-click the chart, go to Data Series, and set Type to Order Flow Volumetric.

It’s a compiled, licensed build, so you install it as a NinjaScript Add-On. There’s no source file to compile by hand.

### Install

1. Download the `.zip` from the link above. Keep it zipped. Do not unzip it.
2. In the NinjaTrader Control Center, go to `Tools > Import > NinjaScript Add-On`.
3. Select the downloaded `.zip` file and complete the import. NinjaTrader compiles it automatically.
4. Right-click any chart, choose `Indicators`, and confirm it appears.

### License Key

This build is license-gated. Add it to a chart, open its settings, and paste your key into the **License Key** field (the first input). Without a valid key it won’t run. If you don’t have a key, reply to this post or email [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

Once the key is in, drop it on a 5-minute Order Flow Volumetric chart and the panel, the on-bar tags, and the key appear on their own.

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**
