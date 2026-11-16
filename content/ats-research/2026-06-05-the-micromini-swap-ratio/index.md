---
title: The Micro/Mini Swap Ratio
subtitle: 'A dual-purpose, participant based ratio '
date: '2026-06-05'
updated: '2026-06-05'
url: https://automatedtradingstrategies.substack.com/p/the-micromini-swap-ratio
slug: the-micromini-swap-ratio
post_id: 195895093
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APMs
- Swap Ratio
- Micros
wordcount: 2577
comments: 0
reactions: 4
description: A dual-purpose, participant based ratio
cover_image: images/ba503742-7bd1-4cfa-a6b9-b8bcc35b822b_1360x990.png
downloads:
- file: downloads/gdrive/tickratio__1rjgCb69NDoDtXkiEX0_XqannitKi-UXo/TickRatio.zip
  source: https://drive.google.com/file/d/1rjgCb69NDoDtXkiEX0_XqannitKi-UXo/view?usp=sharing
---

# The Micro/Mini Swap Ratio

*A dual-purpose, participant based ratio*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-micromini-swap-ratio) · 2026-06-05 · ATS Research · paid subscribers

***Important:** ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.*

If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

This is the trade performance of Strategy 89 last week.

![](images/71ac80d6-094f-43ce-a577-38cb8ac75e84_3795x1303.png)

**As you can see, it made about $3K on copper (HG). It is also one of the child strategies in the [Wave 3 APM experiment](../2026-05-16-wave-3-takes-the-seat-twelve-strategies/index.md). Which raises a question I receive often: can I trade micro HG instead? Or swap MNQ for an NQ strategy that runs too hot?**

The answer to the swap question doesn’t just apply to Wave 3 or even swapping contracts; it can also give clues about the direction and nature of price. For example, take a look at this chart. The top line is price. The bottom is the dual-purpose ratio I’m about to share with you:

![](images/ba503742-7bd1-4cfa-a6b9-b8bcc35b822b_1360x990.png)

Two moments in particular stand out. At the **low**, the ratio drops to 2 and price rallies. This particular set-up needs a second confirmation (direction and/or volume), but at the **high** the signal is powerful. It is so powerful that it generally **stands on its own** as a fade signal, whatever the direction. As you can see, at the **high** in the chart, the ratio spikes to 6.5 and price rolls over.

I don’t know why NT8 doesn’t provide this ratio in its native indicator offering, but I use it often in manual trading for context. Today I’m going to share this indicator with you.

Let’s get into it…

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### MNQ Vs NQ

MNQ and NQ are both futures on the Nasdaq-100, with MNQ being the micro version at one-tenth the size of NQ. Arbitrage keeps their prices essentially identical, so if you only looked at the price chart, the two would be *nearly* indistinguishable.

That said, because a one-tick move on NQ is worth $5 and on MNQ only $0.50, institutions trade NQ **almost exclusively** while retail gravitates toward MNQ. The size tends to sit with NQ; retail sits at MNQ. The **tick** ratio is one way to see which side of the tape you are standing on.

The price is the same. The participants are not.

Same price, different crowds, different contract-flow characteristics. So whether you can swap one for the other comes down to bar type.

Here is the rule.

![](images/421bd3d2-04c2-4fad-85b7-c2afa8f9fb69_1284x504.png)

If the bar closes on **price or time**, the two instruments are interchangeable. Time *passes* the same way on both. Price *moves* the same way on both. So a 5-minute bar on NQ closes at the same wall-clock moment as a 5-minute bar on MNQ, and a 4-point range bar on NQ travels the same number of points as a 4-point range bar on MNQ. The bars line up, the indicators see the same shape, and a strategy built on one will produce nearly identical signals on the other.

If the bar closes on **contract activity**, however, the two are not interchangeable. The micro contract **attracts more activity** than the full-size contract. Retail traders fire more orders, in smaller sizes, more often. So tick and volume bars on the micro close faster than the same threshold on the full size, even though the price during those bars is identical.

The good news is that this activity is measurable.

#### The Swap/Tick Ratio

The relationship between tick frequencies on a micro and a full-size contract is what I call the **tick ratio**. I have been measuring it on NQ and MNQ in real time using a custom indicator, and the data shows the ratio living mostly between about 3 and 5.

What does this mean?

Roughly three to five MNQ ticks print for every one NQ tick. The exact value moves around. It is higher when retail is active and aggressive (late morning into lunch, news events, FOMO rallies), where I have measured spikes above 6 in extreme moments. It is lower when institutions dominate the tape (overnight quiet periods, opening minutes of the cash session, end-of-quarter rebalancing).

![](images/6ee53834-1ab6-4dac-8d38-eb5708d53545_1360x660.png)

That ratio is also the conversion factor. A 1000-tick NQ strategy translates roughly to a 3000-4000 tick MNQ chart. A 500-tick MNQ strategy translates roughly to a 125-165 tick NQ chart. These are starting points for testing, not final answers. The ratio is not a constant, and where its center sits depends on the time of day and the activity of the session.

I want to be clear here because this is where folks tend to get confused due to trading terminology.

A ratio of 4 does not mean MNQ has four times the dollar volume of NQ, and it does not mean four times the contracts. It means four times the number of trade prints. Retail traders fire many small orders, so they generate a lot of prints per unit of actual volume. Four clicks of conviction for every one institutional decision, roughly. NQ traders move similar or greater size in fewer, larger orders. So the tick ratio is a measure of how chopped-up the order flow is, not how much money is moving. If you try to reason from this number to liquidity or notional flow, you will get the wrong answer. It tells you about participation, not size.

The same logic applies to every micro/full-size pair. The ratio number is what changes.

The S&P 500 is the more institutional index. Pension funds, ETFs, asset managers, and hedge funds use ES heavily for both directional exposure and hedging. The Nasdaq-100 carries more retail attention because of the megacap tech weighting, the meme-stock culture, and the fact that retail traders gravitate toward what they read about in the news. So the institutional dominance of ES, combined with the relative retail tilt toward the micro, should produce a different ratio than NQ/MNQ. Whether it sits higher or lower than the NQ/MNQ range depends on how the two effects balance out, and the only way to know is to measure it.

Same for gold (GC/MGC), crude (CL/MCL), the Russell (RTY/M2K), and the Dow (YM/MYM). Each pair has its own characteristic ratio shaped by who actually trades that contract.

I have not yet run my indicator long enough on those other pairs to publish measured numbers. So instead of estimating, I am giving you the indicator to measure them yourself. These are the auto-deteced pairs within the indicator:

![](images/8fc62fb9-5bdf-4145-a0fd-bec89606b539_1360x860.png)

If you apply the indicator to a symbol not in this list, it will log a warning and plot nothing. To use a custom or unsupported pair, type the full-size contract symbol explicitly into the “Full-size instrument” parameter (e.g. “GC 06-26”) and the indicator will use that instead of auto-detecting.

The default bands are calibrated for NQ/MNQ from real-time measurement on my end. Note that I am still refining these as I collect more data, and your own readings may center differently depending on when you trade:

![](images/2ae73c32-bb70-43a4-b9d8-976bbb6506a0_1270x352.png)

Band Meaning Above 5.5 Retail frenzy — micro flow far outpacing full-size, often precedes reversals 3 to 5 Normal two-sided tape — both crowds active in proportion, baseline often near 4 Below 2.5 Institutional stealth — full-size flow dominating, often precedes directional moves

For other pairs, the meaningful bands will live at different values because the institutional/retail mix is different across asset classes. The bands are configurable in the parameters dialog. Watch the line for a week or two on your pair, observe what “normal” looks like, then adjust the band parameters to match.

#### A Note For The APM Crowd

I know some of you are running automated portfolio managers and have heard me say my main concern with them is volatility, the big equity swings. So a fair question is whether you can just substitute micros for the mini contracts in something like a Wave 3 setup to size down and tame those swings.

The answer is the same rule as everything else here: it depends on the bar type. If the APM’s strategies trade on minute bars or any time or price based bar, yes, swap freely. The price path is identical, so the behavior carries over and you are simply trading a smaller contract. If the strategies trade on tick or volume bars, no, not as-is. Subbing a micro in at the same tick count reshapes every bar, which changes the signals and the fills. To do it right you have to trade the correct number of ticks, scaled by the ratio, and the indicator below is exactly how you find that number for your pair.

#### What Comes Next

This post was about one lens. There are two more, and the interesting part is how they fit together.

The tick ratio measures participation. A second lens, the volume ratio, measures size, by counting contracts instead of prints. A third, which classifies each trade as a buy or a sell, measures direction.

If some this sounds familiar, it’s because I’ve talked about it in the [error-correcting or compression series](../../strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md).

None of the three lenses (participation, volume and direction) can be rebuilt from the other two, which is what makes them worth running together. And the gaps between them carry their own signal: the spread between the tick ratio and the volume ratio is just average trade size, **compressed** into the relationship between two readings rather than measured directly. You get a fourth number without building a fourth tool.

That sets up the real question for the follow-up. If the retail crowd is systematically on the wrong side at extremes, then the institutional crowd is, in effect, correcting that error, and the gap between the two is where the edge would live *if there is one*. Whether there is one, and which version of that error-correction signal actually pays, is not something I am going to assert now, but it is something I’m looking into.

#### Final Thoughts

If you want a single short answer to keep in your back pocket, it is this: minute, range, or Renko bars travel between a micro and its full-size contract. Tick and volume bars do not, but the tick ratio gives you the conversion if you want to scale the threshold and test the swap. For NQ/MNQ I have measured that ratio. For other pairs, install the indicator and measure it yourself.

![](images/89239e4b-f384-4785-97d9-7b021b740905_1360x642.png)

If you find an interesting ratio on a pair I have not covered, please let me know. I would like to see it.

If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

## The Tick Ratio Indicator

[Click here to download the Tick Ratio Indicator](../../../downloads/gdrive/tickratio__1rjgCb69NDoDtXkiEX0_XqannitKi-UXo/TickRatio.zip "source: https://drive.google.com/file/d/1rjgCb69NDoDtXkiEX0_XqannitKi-UXo/view?usp=sharing")

### Installation Instructions

1. Click on the link above to download the file.
2. Download the Indicator to your downloads, keep it in the compressed .zip file.
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your downloads file.

Alternatively, you can:

1. Save the download file `TickRatioRegime.cs` file to `Documents\NinjaTrader 8\bin\Custom\Indicators\`.
2. Open the NinjaScript Editor in NinjaTrader (Tools menu → Edit NinjaScript → Indicator), then press F5 to compile. You should see “1 indicator compiled” with no errors.
3. The indicator is now available in the Indicators dialog under the name “TickRatioRegime.”

### Apply

1. Open a tick chart of the **micro** contract you want to study (e.g. MNQ 1000-tick, MES 1000-tick, MGC 500-tick).
2. Right-click the chart → Indicators → find TickRatioRegime → Add.
3. Leave “Full-size instrument” blank. The indicator auto-detects the matching pair from your chart symbol — MNQ pairs with NQ, MES with ES, MGC with GC, and so on. The contract month carries over automatically.
4. Click OK. The indicator appears in its own panel below the price chart.

The indicator needs about 2 bars of warmup before the first reading appears. After that you should see a line oscillating between roughly 1 and 6, with horizontal reference bands.

### How To Use The Indicator

First, calibrate before you interpret. Watch the line for a few sessions without acting on it. The goal is to learn where your own **normal** sits, because it shifts with the time of day you trade. My readings center near 4 in late-morning RTH; yours may differ if you trade the open, the overnight, or a different pair entirely. Once you know your baseline, the bands mean something.

Second, read the direction of travel, not just the level. A single bar poking above 5 is noise. The line climbing steadily from 3.5 toward 5 over several bars is a regime shift, retail piling in. The level tells you where you are. The slope tells you where the tape is heading. The slope is usually the more useful of the two.

Third, line the reading up against price. The ratio on its own is not a buy or sell signal, it is context. A frenzy reading (above 5.5) while price is making a sharp move tells you **the move is being driven by the retail crowd**, which historically is the crowd more likely to be wrong at extremes. A frenzy reading tells you the crowd is stretched, not that the turn comes on this bar, and stretched tapes have a way of getting more stretched before they snap. A stealth reading (below 2.5) while price grinds in one direction tells you the institutional crowd is doing the work quietly, which historically tends to continue. That is a setup to respect the trend rather than fight it.

Fourth, treat it as a filter, not a trigger. The most reliable use is to avoid trades that fight the dominant crowd at the wrong moment, rather than to generate entries on its own. If your strategy wants to go long, but the ratio is screaming retail frenzy into a vertical move, think ‘pause and regroup’.

#### *A Few Tips*

- The indicator will refuse to compute if applied to a non-tick chart (minute, range, etc.) and will log a warning. This is intentional — the math only works on tick bars.
- Tick Replay is not required. The indicator computes correctly on historical bars without it.
- If the line spikes above 6 or below 1, that is real microstructure (thin overnight liquidity, news events, holiday sessions). It is not a bug. The CME maintenance window between 5:00 and 6:00 PM ET is particularly noisy, because for one hour a day even the machines stop trading and the ratio briefly loses its mind.
