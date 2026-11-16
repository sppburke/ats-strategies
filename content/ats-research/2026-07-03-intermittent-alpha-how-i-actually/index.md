---
title: 'Intermittent Alpha: How I Use Automated Trading Strategies'
subtitle: Why I trade like a prospector, not a portfolio manager
date: '2026-07-03'
updated: '2026-07-04'
url: https://automatedtradingstrategies.substack.com/p/intermittent-alpha-how-i-actually
slug: intermittent-alpha-how-i-actually
post_id: 195773903
type: newsletter
section: ATS Research
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- intermittant alpha
- how to trade
- automated trading
wordcount: 2358
comments: 0
reactions: 3
description: Why I trade like a prospector, not a portfolio manager
cover_image: images/8bf37959-288d-4f89-a214-15b19a773586_820x1093.gif
---

# Intermittent Alpha: How I Use Automated Trading Strategies

*Why I trade like a prospector, not a portfolio manager*

> [Original post](https://automatedtradingstrategies.substack.com/p/intermittent-alpha-how-i-actually) · 2026-07-03 · ATS Research · free

> *“There's gold in them thar hills."*
>
> *—Dr. Matthew Stephenson, an assayer at the Dahlonega, Georgia mint around 1849, who stood on the courthouse steps trying to convince local miners not to leave for the California rush. He was pointing at the Georgia hills, saying the gold they already had was **as good as the gold they were chasing**.*

I spend a lot of time building strategies, backtesting them, forward testing them, and ranking them. It’s not surprising that one of the most common questions I get is: how do I actually trade them. In particular, what do I do with a forward test full of strategies?

It’s a good question that continues to evolve. Here’s my answer.

#### Gold Is Where You Find It

About 10 years ago my husband and I started watching the TV show Gold Rush. We caught the bug and began attending gold mining conferences. We even bought bags of paydirt to practice with the metal detector and sluice we had purchased. Needless to say, when we get into a project, we don’t pan from the bank. We buy the claim.

Five years later I found a YouTube channel called Ask Jeff Williams, and Jeff really upped our game.

Jeff is a certified geologist with forty years in the field. He’s a little ridiculous, but he’s completely brilliant. He hunts placer gold in the rivers and lode gold in the rock. He runs sluice boxes and drops into abandoned drift mines.

My favorite episode is when he runs water through a little model river he built at home (see below), a working tabletop rig, and shows exactly where the gold drops out.

[▶ YouTube video (nXbOy76CFqg)](https://www.youtube.com/watch?v=nXbOy76CFqg)

Underneath all the showmanship, Jeff is teaching one idea. Gold isn’t everywhere and it isn’t nowhere. Gold is somewhere specific, and if you can read the signs, you can go get it. Likewise, alpha (for most strategies) is something that can be found in a specific place, at a specific time, and nowhere else.

I’m a bit like Jeff when it comes to trading. I’m hunting one thing. The biggest mine ever found. The one strategy that prints in every session, in every regime, forever.

That’s the grail.

I haven’t found the grail yet. The closest I’ve come is a few strategies that consistently perform in the forward test and I talk about some of those strategies [here](../../strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md). So what am I doing with all the strategies that never quite made it to holy grail status?

I mine them for alpha.

Most strategies ebb and flow. Markets shift, the edge that was pouring last quarter thins out in the following month. The strategy I thought was a mother lode turns out to be a 3-week pocket. Like gold, alpha is somewhere specific. This is why running a forward test is so important. I mine that data for patterns. So while I’m hunting for the holy grail, I’m also hunting for **intermittent alpha**.

![](images/c1e74411-947a-43f7-b84e-816f7555c82e_1163x180.png)

#### Reading The River

The mistake with automation isn’t picking a bad strategy. It’s thinking a strategy is good or bad.

That’s what Jeff’s river model shows. Every strategy is a new river. He isn’t reading the whole river, he’s reading the inside of the bend, the crack in the bedrock, the slack water behind a boulder where the current slows and drops what it’s carrying. Gold is heavy. It falls out of the flow in the low-pressure zones, and those are the only spots worth working.

Trading sessions are the same. A strategy that prints from 2am to 4am ET will hand every dollar back if I let it run into the open. That isn’t a bad strategy. That’s a strategy working the wrong stretch of river. Turning a strategy ***on*** is deciding where in the river to drop the dredge, and that decision is most of the job.

![](images/5efe59c9-db3c-4834-bbc5-5dc4498d71a4_1149x1089.png)

This idea isn't mine, and it isn't Jeff's. Academics have been circling it for thirty years. [Ferson and Schadt](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1996.tb02690.x) showed back in the 90s that a strategy's alpha, measured without context, is mostly noise, but measured against the state of the market it becomes real and even predictable. They called it conditional alpha. [Hamilton](https://www.jstor.org/stable/1912559) built the regime-switching math that models it, the same family my regime detection descends from. Andrew Lo's [Adaptive Markets Hypothesis](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=602222) gives it the big frame. Markets aren't efficient or inefficient, they're ecologies. Edges appear, get fed on, and thin out, the way a resource waxes and wanes in the wild

**I call it intermittent alpha**. The edge is real, it just isn’t continuous.

#### Mining The Forward Test

The default split for me is automation at night and manual during the day. My hands are on the desk using indicators like the [Auction Translator](../../strategy-descriptions/2026-06-26-the-auction-translator-reading-order/index.md) when the volume and the surprises are, the machines run the overnight stretches where the edge is quiet and mechanical.

During the day the strategies don’t drive. They confirm. I keep the volume on, so when multiple strategies hit at the same time, I can hear it. I think of it as the ATS Ensemble. They’re a second read on a trade I’m already thinking about, which is a different job than trading the signal outright.

Different tools for different ground, same as mining.

Panning is manual. Slow, low throughput, and the thing that teaches you to actually read the material in front of you. That’s me at the screens by hand.

The sluice and the dredge are automated. Higher throughput, they run while you do something else, and they only pay if you’ve placed them in the right water. That’s the overnight book.

The drift mine is the high-payoff, high-risk play. I follow a vein into the side of a mountain, into a space the width of my shoulders, propping the roof as I go. Bigger gold, real danger. Every book needs a little of that, sized so a cave-in doesn’t end the season.

The [automated trading strategy book](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) that I share with you in this newsletter has over 106 strategies. The book leans hard on one idea: Trend/Momentum is nearly half of it at 51 strategies, split across oscillator slope-follows, MACD-confirmed trends, MA/VWMA crossovers, and breakouts.

That’s deliberate. There’s an old rule in prospecting: the best place to find gold is where someone has already found it. It’s why Jeff spends half his episodes in tailings piles and abandoned mines, ground the old-timers worked with tools that missed as much as they caught. My book is built the same way. MACD, stochastics, Fisher, these are claims that have been paying out for decades. I’m not hunting virgin ground. I’m reworking proven ground with better recovery, new sessions, new instruments, and new learning algos the old tools never had.

I also weight recency very high. What a strategy did three years ago is history. What it did last week, or more importantly yesterday, is information. Different strategies have different ways of interacting with the market. Mean reversion strategies (like [106](../../newsletter/2025-12-01-betting-on-the-paradox-automated/index.md)) tend to do well a day or two before big economic releases. Trend based strategies like 6 and 12 tend to do well on the two days following a big number or Mondays. In the forward test I’m running, I can tell what kind of day it is by which strategies are performing well.

#### Day In The Life

Here’s the automated trading playbook with water running through it.

June CPI prints Tuesday, July 14 at 8:30am ET, and it matters more than usual because May came in hot, 4.2% on the year, the highest annual reading since April 2023. So my read for the stretch ahead: Friday the 10th and Monday the 13th are mean reversion water, the market coiling in front of the number, and that’s where Strategies 0, 65, 89 and 106 tend to earn their keep. Tuesday morning I’m flat into the print, that’s the boulder, not the slack water behind it. Wednesday the 15th and Thursday the 16th are trend water, the two days the market digests a big number, and that’s where Strategies 3, 6, 12, 107 and the Enhanced Series tend to wake up.

I don’t know what CPI will say. I don’t need to. I just need to know which tool belongs in which stretch.

What I don’t do is enable a single strategy all day. I used to do that, but soon learned that most strategies have a best time of day. This is not the same as taking all of your strategies and finding the best performing for each hourly slot. I’ve done this. I know a few of you have done this. It’s faulty logic. The better answer is to find the best performing hour for the specific strategy. The former will certainly change, the latter tends to persist. The difference is nuanced, but critical. Also, be sure to run your analysis using time of **entry** because NT8 analytics default to time of **exit**.

This isn’t portfolio management. It requires a different skillset. It’s less like writing a song and more like DJing. The songs are already written. The job is reading the room and knowing what to play next.

#### The Path To A Live Account

The path to the live account is a pipeline, and every rung asks a different question. Backtests run on a minute data series, nothing fancy. Forward tests on live sim ask whether the edge survives out of sample, and that’s where I may add a tick, volume, or range series to see the thing more clearly. Then it runs on a VPS (my current favorite is [Kamatera](https://www.kamatera.com/)) in the real runtime, where fills, latency, and a dropped connection at 3am get a vote the backtest never gave them.

![](images/187a2d6c-f0f9-46c5-b53f-50c2d83c29b6_820x1093.gif)

There’s one more rung before real size, and it’s the one I trust most. I run the strategy through a funded or evaluation account. Not because I need the funding, but because an eval is built to break it. The profit target, the trailing drawdown, the time box, none of those are things the strategy optimized for.

The prop firm/eval account is the one that’s orthogonal to the others. The forward test already told me the edge is real. The VPS already told me it runs. The eval tells me the one thing neither of them can, whether it survives a hard drawdown rule it never saw in training. Different axis, new information.

A strategy that keeps standing through all of it earns a seat in my live account.

My current favorite prop firm is [TradeDay](https://www.tradeday.com/?a_aid=ATS). They allow automated strategies, and they run an end-of-day trailing drawdown instead of an intraday one, which is what you want when the strategy is working a session you’re asleep for.

I am an affiliate for TradeDay, but there are over 20 of these shops listed on [NinjaTrader Prop’s site](https://prop.ninjatrader.com/find-a-prop-firm/). Find the one that works best for you. Read the reviews. Again, the goal is not to get funded, the goal is to test the strategy before you risk large amounts of capital. I’ve lost more money testing strategies on my brokerage account than I care to admit, and this process has greatly reduced the cost of research.

I’ve also made several withdrawals and it’s pretty straightforward, unlike Apex who asked me to provide my trading set-up (with screenshots) before withdrawal. I was informed that if I shared this “compliance” request with anyone (read: you), my account would be closed. I had several thousand in the account at the time, but I closed it MYSELF immediately. No legitimate prop firm will ever ask for your setup before releasing your money. That’s not compliance; it’s claim jumping with paperwork.

It was in that moment that I decided to partner up with AND promote several other prop firms, and TradeDay made the cut. I also like TopStep, but they no longer work with NinjaTrader.

#### There’s More Than One Way to Work a Claim

There are many ways to run this process, and some of you are doing really fascinating things with your own books.

The institutional version is portfolio management, and it’s a different beast. There, a strategy earns its place by how well it fits the current portfolio, whether it uses capital at times the others don’t. It all comes down to efficient allocation of funds. In gold terms, that’s operating the mine. Fixed plant, every machine running at once, capital spread across a book of claims, and the game is yield per ton. That’s exactly where the APMs are headed, so we’ll dig into the institutional playbook when we get there.

What I’m talking about here is not that.

This is prospecting. Nothing runs by default. I read the river, pick the stretch, and commit the right tool to that ground. When the ground changes, so does the tool.

#### Where This Is Headed

If you’ve been following this newsletter, you know that I’m building automated portfolio managers (APMs) with the power to take my place at the desk entirely. The long arc is a fully automated system that selects the best performing child strategies and runs them through the APMs.

The APMs are how I industrialize intermittent alpha, the mine that runs whether I’m at the desk or not. Until it’s built, I prospect.

That’s the hunt. I read the river, I work the nuggets, I keep a little drift mine going for the days the vein runs fat, and I stay in the field long enough to be standing when the big ground opens up.

Jeff built a working river in his garage to find where the gold hides. I built one out of NinjaScript and I’m grateful to be able to share it with you.

If you want to work your own stretch of river, the forward test is the pan. It’s how you learn to read the material in front of you, and it costs nothing but sim time. Start here:

> **[How To Set Up Your Own Forward Test](../2023-12-17-updated-how-to-set-up-your-own-forward/index.md)**  — Automated Trading Strategies, 2023-12-17
>
> Important: There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. Backtests are based on historical data, not real-time data so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is

Questions, comments, suggestions? I’d love to hear them.

Contact: Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

*Disclosure: TradeDay is an ATS partner link. I may receive compensation if you sign up through the link on this page.*
