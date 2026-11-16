---
title: 'Automated Trading Strategy 112 (108v2): Compression Boosts Profit Factor'
subtitle: What TurboQuant Can Teach Us About Automated Trading
date: '2026-04-22'
updated: '2026-04-22'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-112-108v2
slug: automated-trading-strategy-112-108v2
post_id: 192613237
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '112'
wordcount: 2175
comments: 0
reactions: 10
description: What TurboQuant Can Teach Us About Automated Trading
cover_image: images/650092c8-1ad0-4eab-92a8-52109ead8fe8_1440x1150.png
downloads:
- file: downloads/gdrive/strategy112-licn__1MwJNaRlw5dwgQ9TvAG78G6HOSJXRoBJg/Strategy112_LICN.zip
  source: https://drive.google.com/file/d/1MwJNaRlw5dwgQ9TvAG78G6HOSJXRoBJg/view?usp=sharing
---

# Automated Trading Strategy 112 (108v2): Compression Boosts Profit Factor

*What TurboQuant Can Teach Us About Automated Trading*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-112-108v2) · 2026-04-22 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

> “The history of science is a history of compression progress.”
>
> —Jürgen Schmidhuber, *Driven by Compression Progress* (2009)

This is the second post in the error-correcting codes series. If you missed the first one, [Automated Trading Strategy 108: Detecting Pricing Errors Instead of Predicting Direction](../2026-03-27-automated-trading-strategy-108-detecting/index.md), the short version is this: I argued that markets are error-correcting systems and that a trading strategy is best understood not as a prediction machine, but as an error detector that steps in behind the correction.

That post ended with a teaser about order-flow divergences, and I’m still going to write that one, but then something happened.

Google published a paper called: [TurboQuant: Redefining AI efficiency with extreme compression](https://research.google/blog/turboquant-redefining-ai-efficiency-with-extreme-compression/?utm_source=chatgpt.com)

By the end of that week, memory chip stocks were down sharply. CNBC called it a panic, which admittedly is what CNBC calls everything between commercial breaks, but the narrative was that TurboQuant compresses AI model weights by 6x with zero accuracy loss, so the world will need 6x fewer memory chips. Efficiency creates demand; it does not destroy it (Jevons’ Paradox), but the panic was real and it moved NQ.

What I could not stop thinking about was the application of TurboQuant to trading. If we apply the same logic to an automated trading strategy, it is a process that could be used to compress (focus) the signal with zero accuracy loss. Not predict more. Compress better. And this is a process that can be applied to any strategy.

That distinction changed the design of Strategy 108 and led to Strategy 112.

#### Strategy 108 Vs Strategy 112: The Numbers

Let’s take a look at Strategy 108 before and after compression.

![](images/650092c8-1ad0-4eab-92a8-52109ead8fe8_1440x1150.png)

One trade every four trading days. That is what compression looks like—most of the noise is removed before the entry decision.

Same market. Same bars. Same underlying signal.

- The raw version fires 22 times, wins 45%, and grinds out a 1.3 profit factor with a -$2,400 drawdown.
- The compressed version fires 7 times, wins 86%, and produces a 4.26 profit factor with -$1,200 max drawdown.

The difference is fewer entries, because the noise has been removed before the decision. And you would be wrong to assume that less noise equals simplicity, it’s just telling you where to focus the complexity. Instead of a strategy that has ten parameters with five indicators, you have ten parameters for two indicators. The complexity is focused on what matters.

Here are the full numbers for Strategy 112 (108v2), running on NQ continuous, 90-second bars, January through April 2026:

![](images/22934661-83af-4446-9b7b-b94f1ccdf12d_3148x490.png)

+$9,050 net on a single contract. 8.5:1 reward-to-risk. 7.5:1 net-to-drawdown ratio. Twenty-four trades in three and a half months; roughly one every four trading days.

Twenty-four trades is a small sample. I know. The person who is still going to send me an email telling me it is a small sample also knows it, but it’s a start. Unlike 108, I haven’t had an opportunity to forward test this yet, but I’ll let you know when the results come in.

The rest of this post is about how I got to these numbers. It ends with a download of Strategy 112.

#### Compression in Plain Terms

The principle is broader than Morse code. Compression works by reducing the cost of representing what is repetitive.

That same logic applies to indicator stacks.

If multiple indicators are largely restating the same market condition, then the strategy is carrying unnecessary representational overhead. The issue is not simply aesthetic complexity.

In Strategy 112, this led to a reduction of the original feature set into two higher-level coordinates:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/93f96fe4-58d2-47b0-b632-0320c52b6a67_1440x886.png)

- **Magnitude** — an estimate of how much market energy is present.
- **Direction** — an estimate of where that energy is resolving.

Magnitude and direction are the E and T of the indicator stack. They carry most of the information and they get full weight. ATR, volume, OBV, bar structure; these four are saying the same thing as each other. They get folded into magnitude and direction, not read separately. Six indicators compress to two numbers. One bar of data compresses to one bit of decision: +1, -1, or no trade.

### Why Redundancy Matters

There is a deeper principle underneath Morse code and it is worth sitting with for a moment, because it changes how you should think about every indicator on your chart.

Claude Shannon proved in 1948 that the information content of a signal is inversely proportional to how predictable it is. He gave this a precise name: **entropy**. Entropy is surprise, measured in bits. If entropy is surprise or unpredictability, then maximum compression equals maximum unpredictability. A fully compressed signal is pure surprise, stripped of everything predictable.

Who cares? How can this possibly apply to trading?

If ATR expansion and volume surge are correlated at 0.87, then once you’ve seen one of them, the other one is mostly predictable. Which means the second indicator is carrying almost no new information. You feel like you have two pieces of evidence, but you have one piece of evidence and an echo. The second indicator is the E in Morse, predictable, low-information, low value.

Look at what happens when you stack correlated indicators.

![](images/049c46e8-7c86-4f19-9b88-38c71cdf1dff_1440x700.png)

The first indicator delivers a full bit of information; it told you something you did not know. The second one, correlated at 0.87 with the first, adds only 0.18 bits of genuinely new information. The third adds 0.11. The fourth adds 0.06. You added four indicators. You got roughly 1.35 bits of information total. We’re looking for independence, not negative correlation. Two indicators are genuinely useful together when knowing one tells you nothing about the other. These are the pairings I’m interested in digging into.

For example: magnitude and direction. Knowing magnitude tells you nothing about direction, which is why they compress to two base numbers instead of one. The size of a move and the direction of a move often encode distinct information. Those dimensions are worth retaining. Many lower-level features are not.

#### The Computronium Frame, Restated

In the previous post, I used “computronium” as a metaphor for maximal computational efficiency: every unit of structure doing useful work, nothing wasted on redundancy.

That metaphor remains useful here.

The original Strategy 108 attempted efficiency through gating: four conditions, with three required to agree, supplemented by limit entries, tight stops, and time-based exits. The aim was to constrain the cost of being wrong while stepping in behind local corrections.

Forward observation exposed a weakness. The system could be efficient at the level of an individual decision while still being inefficient across nearby decisions. After a loss, a highly similar setup could emerge a few bars later and trigger another entry under nearly identical local conditions.

In other words, the original design compressed state in space more effectively than it compressed behavior in time.

The redesign addressed that.

#### What TurboQuant Actually Does

Now that you have the concept, the algorithm is easy.

The technical details, briefly. TurboQuant is a two-stage compression algorithm. Stage one is called PolarQuant. Stage two is called QJL (Quantized Johnson-Lindenstrauss).

- **PolarQuant** (Stage 1) says: most data stored in Cartesian coordinates is redundant, because the information is not in the individual coordinates. It is in two things; magnitude (how far from center) and direction (which way). Convert to polar coordinates and most of the redundancy disappears for free.
- **QJL** (Stage 2) says: once you have the polar representation, you do not need many bits to encode the decision. The compression in stage one was good enough that the decision in stage two only needs to be binary.

[Ilya Sutskever](https://www.youtube.com/watch?v=Yf1o0TQzry8) has been making a related point about large language models for years— that predicting the next token well is the same operation as compressing the past well. Compression says: of these hundred measurements, seventy are redundant; throw them away and keep the thirty that carry actual information. Error correction says: of these thirty signals, ten were generated in environments where your model does not work; throw those away too. The ones that survive are the ones worth acting on.

A strategy that compresses well; that takes redundant market measurements and reduces them to the minimum representation that preserves what matters, is not a strategy that predicts well. It is a strategy that *error-corrects* well. It is making fewer decisions on *distilled* information.

#### The Strategy, Compressed

So I rebuilt Strategy 108 around this architecture. The four gates collapsed into two scalar coordinates.

- **Magnitude** — a single number that represents how much energy is in the market right now. It combines what the original strategy tracked separately: range compression (the coiled spring), ATR expansion (the spring releasing), and volume surge (real capital arriving). When all three are elevated, magnitude is high. When any one is missing, magnitude collapses toward zero.
- **Direction** — a single signed number from -1 to +1 that tells you which way the error correction is flowing. It combines rate of change (primary momentum signal), OBV trend (institutional flow), and bar structure (immediate price action context) with weighted contributions.

That is stage one. Two coordinates instead of four gates. Same edge, structurally less overfitting risk, because the noise is removed at the representation level rather than filtered through gate voting.

Stage two is the QJL bit. If magnitude is above a threshold AND direction is clear AND momentum is positive (energy still building), the signal is +1 (long) or -1 (short) depending on which side the direction vector points. Otherwise, no trade.

#### Where This Fits In The Series

The first post argued that a trading strategy is best understood as an error detector that steps in behind the market’s self-correction. This post argues that the error detector itself can be compressed.

Both ideas come from the same underlying frame. If markets are computational systems running an error-correction routine, then a strategy that interacts with that system should obey the same constraints any computational system obeys. Minimum energy. Maximum signal. No wasted motion. Computronium standard.

What TurboQuant added for me is the realization that compression and error are the same operation viewed from different angles. To compress is to discard the redundant. To correct is to discard the erroneous. Both are about knowing what to throw away and what to keep. The redesign of Strategy 112 is not just an exercise in simplification. It is an attempt to improve the quality of the state representation before the trade/no-trade decision is ever reached.

#### What’s Next

The next post in this series is the order flow divergence one. Looking for moments where bid/ask aggression diverges from price action. The goal is to assemble a small library of independent error detectors that can run concurrently. Each one is a different way of asking the same question: *where is the market visibly wrong right now?*

#### The Strategy Is Yours

The download for Strategy 112 is below.

Run it on NQ, **90-second bars**. The defaults match the configuration that produced the numbers above. The two parameters most worth experimenting with are `CooldownBarsAfterLoss` (default 10, try 5 to 20) and `RegimePeriod` (default 500, try 200 to 800). Leave everything else at defaults until you have at least 100 forward trades. I know you will not do this. I am writing it down anyway so that when you optimize the profit target on 30 trades and it stops working, you can come back and read this sentence again.

Questions, replies, suggestions — direct or on the Substack chat.

---

*Automated Trading Strategies* *automatedtradingstrategies.substack.com*

---

### 112 Download

I know some of you had a hard time recreating backtest results from Strategy 108, so I’ve saved all parameter settings from the best variation as the default. Strategy 112 (108v2) defaults match the screenshot below exactly.

When you set it up, use a 90-second NQ chart.

📥 **[DOWNLOAD STRATEGY 112 (108v2)](../../../downloads/gdrive/strategy112-licn__1MwJNaRlw5dwgQ9TvAG78G6HOSJXRoBJg/Strategy112_LICN.zip "source: https://drive.google.com/file/d/1MwJNaRlw5dwgQ9TvAG78G6HOSJXRoBJg/view?usp=sharing")**

![](images/c7cbb31f-3c23-458f-9273-e9dd929d97f7_352x1112.png)

### Installation Instructions

1. Click on the link above to download the file.
2. Download the Strategy to your desktop, keep it in the compressed .zip file.
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your desktop

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).
