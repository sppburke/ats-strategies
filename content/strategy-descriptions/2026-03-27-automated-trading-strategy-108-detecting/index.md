---
title: 'Automated Trading Strategy 108: Detecting Pricing Errors Instead of Predicting Direction'
subtitle: A thought experiment that accidentally became Strategy 108.
date: '2026-03-27'
updated: '2026-03-28'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-108-detecting
slug: automated-trading-strategy-108-detecting
post_id: 189502976
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '108'
wordcount: 2177
comments: 0
reactions: 15
description: What If the Market Is Just a Very Slow Computer? A thought experiment that accidentally became Strategy 108.
cover_image: images/c6ca2562-3618-409b-ae3c-eb28d5234d93_480x270.gif
downloads:
- file: downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/ATS_Strategy108zip.zip
  source: https://drive.google.com/file/d/1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/view?usp=sharing
---

# Automated Trading Strategy 108: Detecting Pricing Errors Instead of Predicting Direction

*A thought experiment that accidentally became Strategy 108.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-108-detecting) · 2026-03-27 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

![](images/85b08a05-d19e-4575-bb72-6169f450ceb0_3819x2014.png)

> “Error-correcting codes are what make browsers work, so why were they in the equations that I was studying about quarks, and leptons, and supersymmetry?"
>
> —[James Gates](https://www.space.com/32543-universe-a-simulation-asimov-debate.html), a physicist at the University of Maryland who discovered strange, error-correcting codes deep in the equations of supersymmetry

First things first, I am just a trader with no background in physics or computer science, so take everything I am about to say with a grain of salt, but I got completely lost in a question one rainy afternoon. The question was this:

- Was artificial intelligence inevitable?
- If so, what was the spark; what was that moment of inevitability?

Was it the moment the transistor was invented? In reality, it could have been any singular moment that produced a physical system that had the ability to **produce a binary output**.

A few years ago, a thought experiment like this would have stayed just that. I would have written it down, maybe shared it in a post as pure philosophy/conjecture, and moved on. I did not have the tools to take it further.

That has changed. The gap between concept and execution has collapsed. With frontier AI assistance, I can code it into a working NinjaTrader 8 strategy the same day the idea forms. That capability costs roughly $500 a month and it’s worth every penny.

Every major leap in AI is actually an evolutionary node, a point where the system we know as reality crosses some threshold and becomes some-’thing’ qualitatively different. The transistor allowed binary logic. Binary logic allowed programmable computation. Programmable computation allowed pattern recognition, which allowed learning, adaptation, and finally self-modification. Each node is not just an upgrade; it is an evolving system of completely different organisms.

![](images/a3113a89-0f0c-46d9-bd35-405b7cd37dd2_1270x652.png)

What struck me about this framework is that it can exist in any substrate. Silicon chips are the obvious home for modern AI, but the same logical architecture could run on anything that can hold a state: optical switches, molecular chains, order flow.

If computation is substrate-independent then the math genuinely does not care what it runs on. And, any system that processes information must eventually correct its own errors, or it stops functioning. So error correction is not a feature of the systems we see around us, it is the point, or at least a node along the evolutionary process.

What I’m saying is that the global financial market is a massive, decentralized computer with hundreds of millions of participants, and its job is to calculate the correct price of every asset in real time. The price we see is never right. It overshoots on fear, undershoots on complacency. These are ‘errors’, and just as any substrate that computes must correct errors to survive, mispriced assets must return toward fair value. The correction is inevitable. The question is whether you can detect the error and get in before the correction happens. So the race switches from prediction logic to novel error-correction mechanisms. That is what Strategy 108 is all about.

Here is the initial backtest from January 1 through March 4, 2026 on 1 NQ contract:

![](images/7e01e260-c294-48eb-ac6d-6162178552d6_2115x529.png)

*Fitness Metric is Max Strength (Performance). This metric finds the ‘steadiest’ strategy represented by the highest linear regression slope of the equity curve. It favors strategies with as many profitable trades as possible while keeping draw-downs as small as possible.*

The best parameter set returned $4,430 net profit on 18 trades with a profit factor of 3.04. For every dollar the strategy lost, it returned three. Win rate was 61% and max drawdown was $930, giving a drawdown-to-profit ratio of roughly 1 to 4.8.

And to be clear, while I think you will get a kick out of the parameter set used in this strategy, I did not optimize anything here except for the data series so this is a piece of coal right now, and it is still profitable—at least based on the backtest.

---

![](images/14f93550-47e8-418b-a0df-69a77c57795b_1160x788.png)

I have now been running this strategy in a forward test for two weeks (live data, simulated account). The forward test performed better than expected: profit factor of 4.08 on 21 trades, and a net profit of $6,450. The 4-gate architecture worked especially well during certain hours of the day like 3am to 6am, and the 10am EST window.

#### A Computronium-aligned Strategy

A trading strategy, in this framing, is not a prediction machine. It is looking for moments when the market’s calculation has gone visibly wrong, stepping in behind that error, and collecting the spread between the wrong price and the right one.

What this reframing changes is what a good strategy actually needs to be. It does not need to be clever about predicting direction. It needs to be efficient at distinguishing genuine errors from noise, and fast enough to execute the correction and at a cost lower than the value of what it is correcting. That is the computronium standard. Minimum energy, with maximum signal and no wasted motion.

Computronium, from how I understand it, is a hypothetical material that represents the theoretical maximum efficiency of computation. It is the end state of what computing becomes when you push efficiency as far as the laws of physics will allow for any system. If you study markets, you can probably intuit where I’m going with this because it forces us to ask: what does perfect efficiency look like, and how far am I from it right now?

In trading, I started using computronium as a benchmark for what an ideal market based system might actually be. This is not a strategy that wins every trade. A computronium-aligned strategy is one that expends the minimum amount of risk energy to capture the maximum amount of available signal. Every execution is justified by the expected value, which includes the ordinary cost of being wrong *sometimes*.

#### What Strategy 108 Actually Does

So what does Strategy 108 actually do? You might be thinking mean reversion, which is a good guess, but it’s not that at all.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 108 is all about compression detection. It runs four independent statistical gates, and it will only enter a trade when three or more of those gates agree that a real pricing error is present. It is not a prediction engine. It does not try to forecast where price is going. It is trying to identify moments where price has already gone somewhere it should not be.

- The first gate is error detection. It does not look for the error itself. It looks for the conditions that precede one. The strategy computes a compression ratio: the current bar’s range divided by the average range over a long lookback window. When that ratio drops below 0.3, the market is coiled. The error has not happened yet, but the energy for one is building. This is the setup, not the signal.
- The second gate is the thermodynamic filter. The strategy computes the rolling standard deviation of returns and ranks it as a percentile against its own recent history. It will only operate when that percentile is below the 50th, meaning the current volatility regime is in the calmer half of what it has recently experienced. The logic here is the direct expression of the computronium idea: do not expend energy in environments where efficient operation is not possible. If volatility is elevated, the expected cost of slippage and adverse fills rises faster than the expected value of the signal. This could probably use some tuning.
- The third gate is momentum context. This gate is asymmetric by design. For longs, it uses Rate of Change over 20 bars. Price must be rising at a minimum threshold for the gate to open. The logic is that a compressed range inside an uptrend is absorption, a likely reload before continuation. For shorts, it uses RSI over 14 bars. RSI must be below 40, confirming that the short side has genuine weakness behind it, not just a momentary dip in a strong market. The asymmetry is intentional because **long and short setups do not form the same way and should not be measured the same way**.
- The fourth gate is flow confirmation. The strategy tracks On-Balance Volume (OBV) and compares it to its own 100-period simple moving average. When OBV is above that average, cumulative volume has been flowing directionally in a way that confirms institutional participation. This is not about a single spike in volume. It is about a sustained pattern of volume arriving on closes that move in the direction of the trade. That cumulative flow is the signature that larger players have already identified the mispricing and are positioning accordingly. Strategy 108 steps in behind that flow.

Three of the four gates must agree before the strategy commits capital.

#### The Execution Layer

The gates determine whether to trade. The execution layer determines how. Strategy 108 uses three mechanisms designed to shrink the cost of being wrong.

First, it uses limit orders. When a signal fires, the strategy does not chase. It places a limit order 12 ticks below the current close for longs (or 12 ticks above for shorts), demanding a better entry price. If the market does not come to it within 8 bars, the order is cancelled. No fill, no trade, no cost.

Second, it uses tight stops. The stop loss is set at 40 ticks, which on NQ is a $200 loss per contract. This is the maximum the strategy is willing to pay for a single error.

Third, it uses a time-based breakeven check. If a position is still losing after 20 minutes, the strategy exits at market. The logic is simple: if the correction has not begun within that window, the thesis is probably wrong, and holding longer only increases exposure to a thesis that is failing.

#### The Dip Scalp

Strategy 108 also includes an independent fifth entry mechanism that operates outside the four-gate system: a mean-reversion dip scalp. When price closes within 5 points of the session low, the strategy places a limit buy order 8 ticks below the close, targeting a quick 8-tick profit with a 40-tick stop and a 5-minute maximum hold. This is a separate, fast-cycling subsystem designed to capture the natural bounce that tends to occur near session lows. It runs alongside the primary gates but does not require gate confirmation.

#### Final Thoughts

The idea that the market is an error correcting system is not new. Friedrich Hayek (1945) is the origin point behind this line of thinking. He viewed the market economy as an information processing system characterized by spontaneous order and won the Nobel Prize in Economics in 1974 partly for this vision. In 2005, a paper in *Theoretical Computer Science* investigated the computational process on the path toward equilibrium, where information distributed among traders is revealed step by step over time and incorporated into the market price. That is literally the market as a computer running a convergence algorithm. Oscar Lange portrayed the market as a social machine akin to training an algorithm that adjusts its parameters by trial and error.

What is the trading implication?

If price ***is*** a lossy compression of reality that generates errors, and if those errors must be corrected for the system to survive, **then a trading strategy should not be a prediction machine. It should be an error detection machine that steps in behind the correction.** The goal now is to find multiple error-correction mechanisms that can be used concurrently. **Next Step:** Error correction identified via divergences in order flow and price.

#### The Code Is Yours

The full NinjaTrader 8 source code for Strategy 108 is below. It’s unlicensed for the moment. Feel free to use, modify, and build on. If you code (or vibe code like myself), take it and see what you find on your own instruments. I welcome your suggestions.

*Strategy 108 full source code below.*

Questions? Reply to this post or reach out directly. **Automated Trading Strategies** [automatedtradingstrategies.substack.com](../../README.md)

---

### Download

**Automated Trading Strategy 108** is available to paid subscribers.

📥 **[DOWNLOAD STRATEGY 108](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/ATS_Strategy108zip.zip "source: https://drive.google.com/file/d/1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/view?usp=sharing")**

### Installation Instructions

1. Click on the link above to download the file.
2. Download the Strategy to your desktop, keep it in the compressed .zip file.
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your desktop

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).
