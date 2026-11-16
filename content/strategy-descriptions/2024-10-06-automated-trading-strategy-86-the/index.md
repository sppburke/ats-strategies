---
title: 'Automated Trading Strategy #86: The Three Bar Play & Other Legendary Continuation Strategies'
subtitle: The trend is our friend. We're Taking Profitability To The Next Level
date: '2024-10-06'
updated: '2024-10-28'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-86-the
slug: automated-trading-strategy-86-the
post_id: 149208472
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Strategy 40_rev
- Strategy 40 reverse
- Strategy 40
strategies:
- '86'
wordcount: 2391
comments: 0
reactions: 2
description: The trend is our friend. We're Taking Profitability To The Next Level
cover_image: images/dad7689c-d6ca-45a8-8629-92bee29789bc_1120x1120.jpg
downloads:
- file: downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER LICENSE AGREEMENT (EULA) .pdf
  source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing
- file: downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/ContinuationStrategies.zip
  source: https://drive.google.com/file/d/1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/view?usp=sharing
---

# Automated Trading Strategy #86: The Three Bar Play & Other Legendary Continuation Strategies

*The trend is our friend. We're Taking Profitability To The Next Level*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-86-the) · 2024-10-06 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. If you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. **The best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This material is for educational purposes only and should not be viewed as investment advice.*

---

Before sharing a few of my favorite continuation strategies with you, I want to provide a quick update on the platform search.

The bad news is that I have yet to decide on the next platform. What I *can* tell you is that the goal is to find a platform that can efficiently interface with an LLM. Due to my limited knowledge in all things LLM, the biggest roadblock for me is 1) data transfer/API configurations and 2) developing the best prompts to act as a trigger between systems. I’ve found a few workarounds in the market that allow a novice to embed an LLM into workflow (ie. Lindy.AI), but I don’t think these applications will be necessary shortly, which is the good news. Things are moving so fast that I’m sure we’re going to see some very interesting developments in terms of LLM integration over the next six months. It’s just a matter of time before LLMs like Claude and OpenAI are able to ***carry out the code they create*** with external applications.

I’m churning out strategies at a very fast clip due to LLMs. I hope to create an Incubator portfolio within the next 30 days that is specifically for this next phase of strategies, but I’ve also run into a roadblock with Hurricane Helene. We’re down one week on the forward test and I still don’t have Wifi or cellular at my home office so my writing schedule is precarious. As remuneration for time lost, I’ve given all subscribers one month comped. Please let me know if you have not received it.

With that, let’s get into Strategies 86a, b, and c.

> “The strongest bull markets I've been in are built on walls of worry.”
>
> Cathie Wood, $60 billion (assets) [ARK Invest](https://www.ark-invest.com/our-team/)

Most successful traders share the following three cycles: lose money, break-even, make money. Then you have those traders that knock it out of the park. They aren’t just traders, they are super-traders that have a highly profitable strategy.

I’ve made it to the minor “makes money” stage, but I *never* have BIG days and I’m trying to figure out why so I’ve been using LLMs to help analyze my manual trade performance to see if it can give insights on any blind-spots I might have. I gave it my actual trade data for the last three years and asked it to critique my performance from the perspective of my favorite super-traders: Richard Wyckoff, Jesse Livermore, Linda Bradford Raschke, William J. O'Neil, Cathie Wood, Nicolas Darvas, Raghee Horner and Mark Minervini. I then loaded the feedback into [NotebookLP](https://notebooklm.google.com) and listened to the podcast it created. It was one of the most enlightening experiences I’ve had in a long time. The common feedback was that I was stuck in **grinder mode.**

Who are grinders?

***We*** are:

- Risk-Averse: I typically take very calculated, low-risk bets. I’m not looking for the big score, but rather consistent, small wins.
- Tight: I only take trades with very clear, high-probability setups.
- Disciplined: I am rarely tempted by the potential for larger gains.
- Volume-Based: My strategy generally relies on making many small, profitable trades rather than a few big ones.
- Profit-Focused, Not Win-Rate Focused: My goal is not to win every trade, but to be profitable over time.
- Risk-Reward Conscious: I typically look for trades where the potential reward outweighs the risk, **even if the rewards are modest.**

I would say this is my trading style 80% of the time. While this approach is profitable, and personally a lot of fun, it has never delivered a BIG day. If you read in-between the lines, grinders don’t have BIG days. It isn’t our ‘way’. But, I’m ready to make that leap from grinder to super-trader mode and I want to create strategies that support that effort as well.

So what else can we learn from the super-traders of history?

Wyckoff’s method focused on the concept of "springs" and "upthrusts" which often signaled **the beginning of a trend.** He would then use the pullback as a point of entry for the continuation.

> "The trend of the market is the most important single element in a speculative situation."
>
> - Richard Wyckoff

Livermore was also known for his trend-following strategies, which often involved continuation trades. Livermore's "pivotal point" strategy involved waiting for a stock to break out of a trading range, then entering in the direction of the breakout after the pullback, anticipating a continuation of the move.

Linda Bradford Raschke, best known for her publications on the basic 80-20 formula, uses elements of both trend and swing trading.

> Expect a swing trade to last 2-3 days, but let it run 10 days or more when it is a big winner.
>
> - Linda Bradford Raschke

William J. O'Neil, the founder of Investor's Business Daily, developed the CAN SLIM system, which includes elements of continuation trading. O'Neil looked for stocks breaking out of chart patterns on high volume.

Nicolas Darvas developed a box theory that often involved continuation trades. He would buy stocks as they broke out of their "boxes" (trading ranges) to new highs, anticipating a continuation of the uptrend.

[Raghee Horner](https://www.youtube.com/user/ragheehorner) is best known for her experience as a trend trader in the futures market. She says that identifying a dominant or trending market is the first step in trading.

[Mark Minervini](https://www.youtube.com/@c4949001/videos) looks for strong stocks showing "constructive price action," often involving continuation patterns like **bull flags** or the **three bar play**.

[Ross Cameron](https://www.youtube.com/@DaytradeWarrior) looks for stocks on an uptrend on volume (confirmed by news). I’ll talk more about Ross Cameron’s approach in an upcoming post on risk management.

What do these super-traders all have in common? They had BIG wins and they all recognize(d) the power of trends. Each of these traders developed ways to identify and capitalize on the continuation of these trends using various price patterns, technical indicators and risk management schemes. When traded properly, this allows for 1) **higher win rates**, and 2) the ability to **build a cushion**, which 3) allows for **greater risk taking when the opportunity presents itself.**

The following three strategies use the same patterns, indicators and risk management schemes that have allowed super-traders to make the move from grinder to legendary.

<!-- paywall-break: everything below was behind the subscriber paywall -->

All continuation strategies are based on the Three Bar Play (or some version of it), so I’m going to start there, but before I dissect this price pattern, I want to share the following audio file with you. It is an **AI generated podcast from Google’s Notebook LP** that includes **my last 10 posts**. Don’t fret, it’s only 14 min in length. Some of you have complained about having too much information to digest and I thought this might be easier for some of you. At the very least, it might provide some context. Again, this is meant to provide a quick overview of how this post fits into the larger body of content on ATS. I hope to add more posts to the knowledge-base going forward.

**🎧 Audio:** [ATS #1.wav (14:51)](media/ats-1.mp3)

Let’s get started…

### The Three Bar Play

The **Three Bar Play** pattern has been around for a long time, especially at higher frequencies. It is at the heart of every continuation strategy. Some, like Wyckoff, use it as part of a larger theory or pattern.

The challenge has been trying to create an automated or semi-automated strategy around it that performs well. Defining a strategy is one thing, but trying to figure out a way to automate it is something else entirely.

Why is this?

The "Three Bar Play" is like most signals, it can be used as a reversal ***or*** continuation signal. They are two sides of the same coin.

In other words, this price pattern can be indicative of a market testing price levels and failing ***or*** the beginning of a breakout. It is impossible to know until the next bar, but there are certain situations that can make it more inclined to be one side or the other. This post is about the continuation side of the coin, so I’m going to focus on lessons learned from super-traders to identify the ‘breakout’ or ‘continuation’ version of the signal, though a strategy that incorporates both—i.e., buy/sell NQ on the breakout and buy/sell MNQ on the reversal—might be a more comprehensive approach.

The continuation version of the three bar strategy is as follows:

For long (buy) setups, look for:

- A bullish bar followed by a bearish bar
- Each bar's low is higher than the previous bar's low
- The current bar breaks above the highest high of the last two bars

For short (sell) setups, look for:

- A bearish bar followed by a bullish bar
- Each bar's high is lower than the previous bar's high
- The current bar breaks below the lowest low of the last two bars

Here’s a visual foundation for the pattern, but is it a continuation or a reversal?

![](images/f4cc2943-b3f9-4395-a43c-75b2e7d7d508_1332x742.png)

What can we do to isolate the continuation signal? I’ve created three strategies: The Continuation Strategy (Basic), the Wyckoff Continuation Strategy and The Livermore Continuation Strategy to help with this task.

### Continuation Strategies: A Comparison

Now, let's compare each of these strategies. Note: All three are available for download below. I hope to add a few more by the end of the quarter.

- **The Continuation Strategy (Basic)—**Like the Three Bar Play, this strategy is designed to trade in the direction of the prevailing trend by entering positions *after a minor pullback*. Unlike the Three Bar Play, it uses indicators instead of a specific candlestick pattern. It also uses **volume** as a confirmation. In general, a higher volume threshold, leads to a higher profit factor, which also limits trade opportunities.
- **The Wyckoff Continuation Strategy—**This strategy is based on Richard D. Wyckoff's trading principles, focusing on identifying **specific price patterns**. These patterns are indicative of potential trend reversals or continuations and are associated with **institutional** buying or selling. Like the Three Bar Play it uses pattern recognition and combines it with **volume** analysis. The goal is to enter trades at **pivotal points** where significant price movements are likely to occur.
- **The Livermore Continuation Strategy—**This continuation strategy is inspired by Jesse Livermore's trading principles, focusing on trend following, pivotal points, *and* **pyramiding** positions. By combining trend analysis with volume confirmation and pyramiding, the strategy aims to **maximize gains**. In general, a higher volume multiplier leads to a higher profit factor.

While there are similarities with the Three Bar Play — all strategies look for ways to win BIG on market trends — the Continuation Strategy, Wyckoff Strategy, and Livermore Strategy *add to* the Three-bar Play with the use of indicators (moving averages, pivot points and volume) and pyramiding versus pure price action. I’m looking forward to seeing which strategy works best in the Incubator. These strategies will be labeled as Strategies 86a, 86b and 86c, respectively.

### A Quick Note For Manual Traders

All of these continuation strategies perform “better” on higher volume, which is intuitive, but if you’re going to use these strategies to trade manually, there are a few things you’ll want to consider that are not so intuitive. For example, while increased volume often confirms a continuation, some of the strongest trend continuations occur on *declining* volume, especially in longer-term trends.

It’s also counterintuitive that the best continuation trades come after a period of decreased volatility, *not* increased volatility. Low volatility can be seen as a period of energy build-up in the market. Like a coiled spring, the longer the market stays calm, the more potential energy it stores for a future move. When markets finally break out of a low volatility period, it often attracts a lot of attention. Traders who have been waiting for a signal jump in, which only amplifies the move. Likewise, some of the best or strongest continuations occur after a sharp move in the direction of the counter-trend. Also keep in mind that time is not always correlated with strength—sometimes a quick formation can lead to a powerful continuation.

### Next Steps

In the coming weeks I’ll be looking at risk management structures to use with these continuation strategies. The goal will be to build a cushion, and then use that cushion to pyramid up when the best opportunity presents itself. I’ll also be looking at ways to use the Wyckoff and Livermore Strategy as prediction mechanisms to strengthen the signal for the Continuation Strategy. From a workflow perspective, the Three-Bar play *could be* used to confirm the reversal OR the pullback after a Wyckoff reversal. Finally, I’d like to add the use of support and resistance lines in the form of breakouts on both diagonal and horizontal trend lines.

The hunt continues…

Please let me know if you have any question/comments/suggestions.

Contact: AutomatedTradingStrategies@protonmail.com

---

### Download Strategies 86 a, b, c for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the [end user agreement](../../../downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER%20LICENSE%20AGREEMENT%20%28EULA%29%20.pdf "source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing").

### Click [here](../../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/ContinuationStrategies.zip "source: https://drive.google.com/file/d/1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/view?usp=sharing") to download The Continuation Strategy (86a), The Livermore Strategy (86b), and The Wychokff Strategy (86c).

Download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
