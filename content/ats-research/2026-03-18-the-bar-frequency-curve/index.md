---
title: 'The Bar Frequency Curve: An Indicator That Determines The Best Bar Frequency For Your Strategy'
subtitle: Bar frequency determines what the market looks like to a strategy.
date: '2026-03-18'
updated: '2026-04-14'
url: https://automatedtradingstrategies.substack.com/p/the-bar-frequency-curve
slug: the-bar-frequency-curve
post_id: 191362645
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2806
comments: 0
reactions: 5
description: New Indicator Determines The Best Bar Frequency For Your Strategy
cover_image: images/33df671b-ce5e-4611-956e-e119e2155654_320x180.gif
downloads:
- file: downloads/gdrive/barfrequencycurve-licn__1V59np3lXxgCFmZpdVqIgw3D8L-330pwE/BarFrequencyCurve_LICN.zip
  source: https://drive.google.com/file/d/1V59np3lXxgCFmZpdVqIgw3D8L-330pwE/view?usp=sharing
---

# The Bar Frequency Curve: An Indicator That Determines The Best Bar Frequency For Your Strategy

*Bar frequency determines what the market looks like to a strategy.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-bar-frequency-curve) · 2026-03-18 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

If you study markets for long enough, you will begin to see structures. Trends, ranges, pennants, head and shoulders, double tops, double bottoms, wedges, channels, consolidations, breakouts, pullbacks, V-reversals, rounded bottoms, cup and handle. Every one of these appears on a 1-minute chart, a 15-minute chart, a daily chart, and a weekly chart. The pattern does not care about the time scale. And the structures nest inside each other like a fractal. What we see depends entirely on the resolution we choose to look at. The bar frequency is that resolution.

There is always structure within structure. Chop inside trends inside ranges inside larger trends. The question we’re answering with this indicator is: **at what scale does the current structure live, and does my strategy match the structure at the scale I am trading?**

Imagine two traders are talking after hours:

“What data series are you running that on?”

“1000 tick.”

“Why 1000?”

“Backtest said so.”

A bond trader overhears this and walks over.

“What maturity are you buying?”

“10 year.”

“Why 10 year?”

The bond trader would never say “backtest said so.” He would point at the yield curve.

The yield curve tells him the term structure of interest rates across every maturity. It tells him where the compensation is, where the risk is, and where the regime shifts are. The shape of the curve is the answer to “why this maturity?”

A steep curve means one thing. An inverted curve means something else. A flat curve means something else again. Bond traders do not pick a maturity and hope it works. They read the curve and allocate accordingly.

The futures trader has no equivalent. She has a backtest, and the backtest is built on a foundation that is riddled with errors. The tick data has gaps, bad prints, and vendor-specific quirks that vary by provider and by year. The backtest engine introduces its own distortions: fill assumptions that do not match live execution, bar-building logic that handles edge cases differently than real-time, and optimization routines that reward overfitting.

The most consequential parameter of the entire setup: bar frequency, **which determines what the market looks like to the strategy**.

> “The question is not what you look at, but what you see.”
>
> — Henry David Thoreau

Bond traders have the yield curve as a native map of structure across maturities. Futures traders have no universally adopted equivalent for structure across bar frequencies, which is part of what makes this indicator interesting.

That is the gap. The Bar Frequency Curve Indicator I’m going to share with you today fills that gap.

This adds a new dimension to strategy selection (my current obsession). Instead of locking a strategy to one bar frequency and hoping the structure cooperates, we can scan across frequencies in real time and deploy at the one where the frequency supports the logic. The strategy goes where the signal is.

I think this will meaningfully increase the number of trades that have structural support behind them, and decrease the ones that do not, which should theoretically increase win rate.

## The Connection

I have always suspected there was a connection between bar frequency and price behavior. Not a vague connection. A fundamental one. The kind where if I could measure it, I could use it to put a strategy in resonance with the market rather than waiting for a static market to match a certain condition set.

We treat bar frequency as a fixed decision, and that can work at higher bar frequencies and/or highly robust strategies, but what if the market’s behavior is defined by the frequency?

That would change the game. Instead of building a strategy and then hoping the market cooperates, we could look at the market’s structure across frequencies and select the one where our strategy has structural support. We would not be figuring out how to survive in the dimension we are stuck in. We would not be waiting until conditions happen to align with the dimension we chose from a flawed backtest. We would be selecting the best dimension to operate in, right now, based on what the market is actually doing at each scale.

Think of it like tuning a radio. A radio does not wait for the station to come to its frequency. It scans across the dial until it finds resonance, a clear signal. A strategy should do the same. Scan across bar frequencies. Find where the structure is clear. Operate there.

Right now, NQ might be mean-reverting at 100 ticks and trending at 750 ticks. Both are market structures. Both are real. They coexist because the market is fractal in nature. It is not in one regime. **It is in multiple regimes simultaneously, one at each scale. The Bar Frequency Curve shows you which one lives where.**

<!-- paywall-break: everything below was behind the subscriber paywall -->

## The Key

> **“All charts look alike.”**
>
> **— Benoit Mandelbrot, on the self-similarity of cotton prices, 1963**

Every market has a structural fault line. On one side, price bounces back. On the other side, it runs. But here is the part that took me a long time to understand: every strategy also has a key. And that key takes the shape of bar frequency.

A mean reversion strategy is a key cut for bouncing markets. A momentum strategy is a key cut for trending markets. But the market does not bounce or trend uniformly across all scales. It might bounce at 100 tick and trend at 750 tick. The regime depends on the resolution.

So the question is not just “is this market trending or mean-reverting?” The question is “at which bar frequency is it trending, and at which bar frequency is it mean-reverting?” The Bar Frequency Curve answers that question.

![](images/eb4c1de9-e966-4204-9c0b-d7f7bcd494b8_1714x849.png)

Some strategies are robust. They work across a wide range of conditions. Those are skeleton keys. They do not need the pins to line up perfectly because they are designed to tolerate mismatch. But most of the strategies I work with are not a skeleton key. Most strategies do better under specific market conditions or regimes. They need the right bar frequency to unlock their edge. Running them on the wrong frequency is like jamming a house key into a padlock.

In nature, frequency is not a cosmetic choice. It is the lens through which structure becomes visible. The same is true for markets.

Some bar frequencies are used far more often than others. 1000 ticks is popular. So are round numbers like 500, 2000, and standard minute bars like 5, 15, 30. What does that mean? It means those frequencies have **more participants**, more liquidity, and more order flow concentrated at those resolutions. That concentration can create its own patterns. I believe it also means that edges at those frequencies get arbitraged away faster because more eyes are on the same picture; the same structures. The less common frequencies, the ones between the round numbers, might preserve structural patterns longer precisely because fewer eyes are on them.

This is only speculation, not a finding (yet), but I’m testing it out. That said, there are studies that support the connection between bar frequency and market behavior.

## What the Studies Say

The idea that market behavior changes across time scales is not new. What is new is putting a live indicator on a chart that shows the transition in real time. Here is where the components of the indicator come from:

- **The Bid-Ask Bounce (Roll, 1984).** Richard Roll showed that the spread between bid and ask prices mechanically creates negative serial correlation in observed returns at short horizons. When a trade prints at the ask and the next prints at the bid, the result is a negative return that has nothing to do with information. It is pure plumbing. This is why the left side of the Bar Frequency Curve (small tick bars) tends to be negative. At high resolution, we are measuring the bounce.
- **Momentum (Jegadeesh and Titman, 1993).** They documented that stocks which performed well over the past 3 to 12 months continued to outperform, and vice versa. This has been replicated across equities, futures, currencies, and commodities. At longer horizons, returns show positive autocorrelation. This is why the right side of the curve tends to be positive. At lower resolution, we are measuring the trend.
- **Variance Ratio Tests (Lo and MacKinlay, 1988).** They compared the variance of returns at different sampling frequencies. If returns are a random walk, variance scales linearly with the holding period. When it scales faster than linear, there is positive autocorrelation (momentum). Slower than linear means negative autocorrelation (mean reversion). The Bar Frequency Curve computes autocorrelation directly instead of inferring it from variance ratios, but the concept is the same: regime depends on sampling frequency.
- **The Signature Plot.** In market microstructure, the relationship between realized volatility and sampling frequency is called the signature plot. It is a standard diagnostic tool. The Bar Frequency Curve is analogous to a signature plot, but for autocorrelation rather than realized volatility. Same x-axis. Different y-axis. Same insight: the answer changes depending on where we look.
- **Trends and Reversion Across Time Scales (2025).** This is my favorite supporting study. In January 2025, a paper was published that studied the interplay of trends and reversion in financial markets on time scales from minutes to decades, using 14 years of tick data and 30 years of daily prices. They found that markets are in a trending regime on scales from a few hours to a few years, and in a reversion regime on shorter and longer scales. That is the same crossover the Bar Frequency Curve Indicator measures. The only difference is that they studied it as a static finding across decades of data. This tool measures it live.

With all that said, I think it’s time to get to the Indicator. I tried to find something like this on the web, but could not.

## The Indicator

The ATS Bar Frequency Curve is a single NinjaTrader 8 indicator. It renders on the chart and shows three things: a banner, a table, and the curve.

- **The Banner.** This is the headline. It tells us the dominant regime in bold text with a color-coded background.
- **The Table.** This shows the raw data for each tick bar size: the bar frequency, the autocorrelation score, and the structure label (Momentum, Mean Reversion, Weak / Flat, or CROSSOVER). Rows are color-coded to match.
- **The Curve.** This is the main feature. It plots autocorrelation on the y-axis against tick bar size on the x-axis. The area above the zero line is shaded green (momentum zone). The area below is shaded red (mean reversion zone). The gold zero line represents the random walk, no predictable structure in either direction.

The indicator loads eight tick bar data series simultaneously, each at a different tick bar size that you define. Just like bond traders learn to read the yield curve before they commit capital, we can learn to read these shapes before we commit ours.

Bar Frequency Curves are not patterns on a chart. They are the underlying statistical properties of price behavior at a given scale. The Bar Frequency Curve measures one of them, autocorrelation, across scales simultaneously.

These are the six shapes:

![](images/b39c8760-6cf9-4554-9810-6ac71cbdf532_1088x1317.png)

Note: These six shapes are my own practical taxonomy for interpreting the curve.

- **Normal** (rising left to right) = the textbook crossover. Mean reversion below, momentum above. Run each strategy on the side of the curve where it has structural support.
- **Inverted** (all below zero) = bouncing everywhere. The yield curve equivalent of inversion, where the normal relationship is disrupted. Mean reversion has the tailwind at every frequency. This is a great place to enable Strategy 106.
- **Steep** (all above zero) = running everywhere. Trend day. Momentum at every scale. The structural equivalent of a steep yield curve where duration is being rewarded aggressively. **This is the shape I am most interested in isolating in the future.**
- **Flat** (hugging zero) = no resonance. Just like a flat yield curve says there is no compensation for duration risk, a flat Bar Frequency Curve says there is no compensation for committing to either logic type. Stand aside or reduce size.
- **Humped** (positive in the middle) = this one has no perfect yield curve parallel but is the most interesting for strategy selection. Momentum only exists in a specific frequency band. The hump tells us exactly which bar sizes to trade on and which to avoid.
- **Oscillating** (crosses zero multiple times) = market in transition. No yield curve equivalent because bonds do not oscillate like this. This is unique to price structure and it is the “proceed with caution” signal.

## Next Steps

I want to be transparent about the status of this tool. It is a work in progress, and I want to share where I hope to take it.

Right now, the Bar Frequency Curve is a gauge. I load it on NQ, look at the shape, and it informs how I think about the market’s current structure. When I see an inverted curve, I know that my mean reversion strategies have the structural wind at their backs. When I see a normal curve with a clean crossover, I know where the boundary is. When I see an oscillating curve, I know to be careful. And when I see that rare steep curve, all positive, I know the market is telling me something important.

It has been very helpful in that capacity. Not as a trading signal but as a lens. It changes how I interpret what the market is doing and which strategies I expect to perform well.

The next step is integration into the strategy layer as an adaptive feature. This is where the radio analogy becomes literal.

What I want to build is a regime classifier based on these six shapes. Each regime maps to a specific set of strategy allocation rules. Each regime has a playbook.

Imagine a strategy that reads the Bar Frequency Curve in real time. When the regime is Steep, the strategy knows the structure supports momentum at every scale and trades with full conviction. When the regime flips to Inverted, the strategy knows the structure has shifted and either reduces size, pauses, or switches to mean reversion logic. When the regime is Flat, the strategy stands down or goes hunting for better grounds. The strategy does not wait for the market to come to it. It reads the shape of the curve and adapts.

Or imagine the Portfolio Manager layer reading the regime. When the curve is Inverted, the PM shifts capital allocation toward mean reversion strategies. When it goes Steep, the PM shifts the other way. When it is Humped, the PM concentrates capital at the specific frequencies where the hump lives. The curve becomes the steering wheel for the entire portfolio, not just a single strategy.

None of that is built yet. For now, it is a manual tool. I look at the curve, I classify the shape in my head, and I make the judgment. But the path from manual gauge to automated regime classifier to adaptive strategy layer is clear, and I wanted to share the framework now because even in its manual form, the six regimes have changed how I think about bar frequency selection and strategy allocation.

Enjoy and please let me know if you have any questions/comments/suggestions. Reply to this post or reach out directly.

**Celan | [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)**

---

### Download

**Bar Frequency Indicator** is available to paid subscribers.

📥 **[DOWNLOAD INDICATOR HERE](../../../downloads/gdrive/barfrequencycurve-licn__1V59np3lXxgCFmZpdVqIgw3D8L-330pwE/BarFrequencyCurve_LICN.zip "source: https://drive.google.com/file/d/1V59np3lXxgCFmZpdVqIgw3D8L-330pwE/view?usp=sharing")**

### Installation Instructions

1. Click on the link above to download the file.
2. Download the Strategy to your desktop, keep it in the compressed .zip file.
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your desktop

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

**Celan | [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)**
