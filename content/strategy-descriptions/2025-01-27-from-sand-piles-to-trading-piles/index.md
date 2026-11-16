---
title: 'From Sand Piles to Trading Piles: Applying Complex Systems Theory to Automated Trading (Automated Trading Strategy #91)'
subtitle: What can wild fires teach us about market behavior?
date: '2025-01-27'
updated: '2025-02-02'
url: https://automatedtradingstrategies.substack.com/p/from-sand-piles-to-trading-piles
slug: from-sand-piles-to-trading-piles
post_id: 154083847
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '91'
wordcount: 1940
comments: 0
reactions: 1
description: What can wild fires teach us about market behavior?
cover_image: images/f9dbe74c-5426-4ea1-b770-8a166f11b4f7_3811x2161.png
downloads:
- file: downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/Strategy91.zip
  source: https://drive.google.com/file/d/1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/view?usp=sharing
- file: downloads/gdrive/strategy-90-txt__1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/Strategy 90_txt.txt
  source: https://drive.google.com/file/d/1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/view?usp=sharing
---

# From Sand Piles to Trading Piles: Applying Complex Systems Theory to Automated Trading (Automated Trading Strategy #91)

*What can wild fires teach us about market behavior?*

> [Original post](https://automatedtradingstrategies.substack.com/p/from-sand-piles-to-trading-piles) · 2025-01-27 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. This is for educational purposes only. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

If you have any questions, please contact Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

If you’ve spent any time watching price charts you’ve probably seen how a single piece of news can send the market into a frenzy—or how prices can inch along steadily one moment and collapse the next. As traders, we sense that even among all the chaos, there’s an underlying order to these unexpected moves. One methodology being used to model these moves involves Complex Systems Theory or CST.

CST is the academic way of saying “markets can be complicated” and Self-Organized Criticality (SOC) is the name given to the physics concept that suggests these complex systems—like sandpiles—often wind up teetering at a tipping point. In this post, I’ll talk about how we might be able to use CST and SOC in strategy development. I’ll also introduce Strategy 91—my attempt at encoding SOC concepts into a trading strategy that produced the following results over a 5 month period:

![](images/69792ff9-d5da-487e-a77b-e348466c0a90_2887x485.png)

*9/1/2024 - 1/26/2025*

Net income is low, but this is based on 1 contract.

I will show you the filters I used to narrow in on these variations and how I use these filters to make surgical decisions about which strategies to trade during prime hours and how much to allocate. As you can see, it is the nature of this system to make small losses on the hunt for big trends.

First, let’s talk a bit more about CST and why it is being used to help understand market structure.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### **Complex Systems Theory (CST) in a Nutshell**

CST looks at how lots of independent parts (often called *agents*) can give rise to behavior that’s more than a simple sum of these parts. In markets, those agents are traders, funds, algos, and more. Each has its own goals and risk tolerances, and the overall market emerges from their interactions. Hallmarks of complex systems include:

- **Emergence**: The collective behavior isn’t just each trader times 100—it’s more than that.
- **Non-linearity**: Tiny changes can trigger huge effects (sound familiar?).
- **Feedback loops**: Gains or losses can accelerate because everyone piles in or rushes out at once.
- **Self-organization**: No central authority dictates where price goes, yet structure emerges.
- **Adaptation**: Everyone adjusts to market conditions, changing the conditions in turn.

If you’ve ever seen a quiet market suddenly explode after the break of a key level, or a “flash crash” that comes out of nowhere, you’ve seen these characteristics in action. For a general overview, see [Frontiers in Complex Systems](https://www.frontiersin.org/journals/complex-systems/articles/10.3389/fcpxs.2023.1080801/full) and [Lesson 3: Theory of (complex) systems](https://unigis-salzburg.github.io/Opt_Spatial-Simulation/theory-of-complex-systems.html).

Where does SOC fit in? Self-organized criticality suggests that certain complex systems tend to “self-organize” into a critical state where events follow a power-law distribution: you have lots of small movements, but also a real possibility of a [massive move](https://faculty.sites.iastate.edu/tesfatsi/archive/econ308/tesfatsion/SandpileCA.Winslow97.htm) (or “avalanche”). The classic metaphor is adding grains of sand to a sandpile—one moment everything is stable, then a single extra grain creates a cascading collapse.

- **Floods**: Rivers build up water until one extra bit of rainfall triggers a major flood.
- **Forest fires**: Fuel accumulates until a spark ignites the entire forest.
- **Power-grid failures**: One failure cascades across interconnected lines.

All of these can serve as mental models for how markets might react when they reach a critical threshold.

In the market, each new trade or piece of data is like dropping another “grain of sand.” For a while, everything is stable—no avalanche. Then, at some point, “grain number X” (maybe a random tweet or a small news item) triggers a meltdown or melt-up.

Financial markets exhibit all the telltale signs of complexity and potential SOC:

- **Many participants**: Retail traders, quants, hedge funds, market makers.
- **Non-linearity**: A small rate-hike rumor can cause a global market quake.
- **Emergent trends**: Long bull runs, sudden crashes—these form from thousands of interacting decisions.

SOC also suggests that markets, like sandpiles, can accumulate “pressure” until one small trade sets off a cascade. Strategy 91 is on the hunt for that one small trade.

Before moving on to the actual mechanics behind Strategy 91, here’s a podcast that might be easier for some of you to digest about how SOC is being used to better understand market behavior:

**🎧 Audio:** [Self-Organized Criticality in Trading Strategies.wav (12:51)](media/self-organized-criticality-in-trading-strategies.mp3)

Now, let’s get into Strategy 91.

## **A SOC-Inspired Strategy: Strategy 91**

Let’s start by looking at a few different snapshots of the backtest.

First, I want to point out a few important things:

- The settings for this optimization are on the right side. I used the genetic model with 30 generations and a generation size of 30, to run the optimization on a data series from 1 to 90 minutes.
- The time period is only from 9/1/2024 to now. There appears to be an issue with data prior to this time period.
- There are scenarios with higher profit factors, but I wanted to use the one with the highest number of trades so we have the largest sample. It still has a relatively high profit factor (1.72) given the high trade count.
- I want to look at two metrics from this sample: 1) profit by hour of day and 2) profit by day of week.

Here’s net profit by half hour of day:

![](images/f9dbe74c-5426-4ea1-b770-8a166f11b4f7_3811x2161.png)

And, here’s net profit by day of week:

![](images/b6a68631-5e91-43a8-9e8e-b18a1cce2204_3817x2169.png)

There are clear patterns in the data and we can use some risk management features in this strategy to narrow in on that sweet spot. I’ve found this to be particularly useful when allocating position size. The variation with the highest profit factor (time of day, day of week) gets the highest allocation.

What happened when I optimized on day of week and time of day? Here’s a screenshot:

![](images/9136171c-6692-4089-965d-67df8623a402_3808x2166.png)

Based on this, I might:

- run the 12.94 profit factor variation on 5 contracts from 20 to 21 hours on Wednesday, and 19 to 20 hours on Tuesday. \
- run the 8.63 profit factor on 4 contracts from 21 to 22 hours on Wednesday and Friday.
- run the 7.18 profit factor variation from 10 to 11 on Tuesday on 3 contracts and so on.

Being able to ***pre-allocate*** funds based on time of day can greatly assist with managing risk **exposure**. Instead of running the strategy all day, you run it during its most profitable hours.

This is also a great way to trade the same instrument using multiple strategies throughout the day/week. I have started a database of “time slots” for NQ based on profit factor and trade count. This is something I’m trying to build into an AI agentic portfolio manager as well.

### **How It All Comes Together**

1. **Fractal Dimension (FD) as an SOC “Detector”:** One measure of price complexity is fractal dimension (FD). When FD hovers near certain thresholds, it can indicate whether a market is nearing a more chaotic or a more straightforward, trending phase. *This is discussed further in [Self-Organized Criticality and Stock Market Dynamics: an Empirical Study](https://arxiv.org/abs/cond-mat/0405257).*

   1. First, the strategy has predefined segment sizes: 2, 4, 8, 16, and 32 periods.
   2. For each of these segment sizes, the strategy takes the look-back period (let's say 25 bars) and divides it into segments of each size. So if we're using a segment size of 4, it would create 6 segments of 4 bars each (with some remainder).
   3. For each segment, it finds two things:

      - The highest high price in that segment
      - The lowest low price in that segment
   4. It calculates the range for each segment by subtracting the low from the high. Then it averages all the ranges for segments of that size.
   5. After doing this for all segment sizes (2, 4, 8, 16, 32), the strategy has pairs of numbers: segment size and its corresponding average range. The strategy then takes the logarithm of both numbers (segment sizes and average ranges), plots these log values against each other, calculates the slope of the line that best fits these points and subtracts this slope from 2.0 to get the final FD value.
2. **ADX and Volatility Filters:** Sometimes FD or volatility signals are noisy in illiquid sessions. The day-of-week and hour-of-day filters let you skip certain trading windows. ADX ensures the market has enough directional strength before you jump in.

   - ADX filter ensures the market has some trend strength (e.g., ADX > 20).
   - ATR-to-price ratio checks if volatility is high (an indication of a possible SOC event).
3. **Entry Logic**

   - When price is above a 20-bar SMA and FD < threshold, go long (trend continuation).
   - Conversely, if price is below the SMA and FD < threshold, go short.
4. **Flip on Critical State**

   - If you’re long and FD crosses its thresholds **and** volatility is high, exit the long and flip short (attempting to catch the “avalanche”).
   - Same idea in reverse if you’re short.
5. **Stop Loss:** A basic stop loss is there, but you can experiment with advanced money management (e.g., partial profit-taking or trailing stops).

   - A fixed stop in ticks (like 20 ticks) for a baseline risk measure.

### **Next Steps**

Like dropping grains of sand on a sandpile, markets can sit quietly at the edge of stability—until suddenly, they don’t. Studying **Complex Systems Theory** and **Self-Organized Criticality** can help us think about those “tipping point” dynamics. The strategy below is one attempt to systematically respond to potential avalanche conditions by measuring fractal dimension, volatility, and trend strength.

Of course, no strategy is infallible. Sometimes your avalanche signal will turn into a dud. But incorporating SOC thinking can help you remember that markets aren’t always linear or predictable—they’re prone to sudden, cascading events.

I am also looking at alternative ways to think about FD since the baseline in the calculation is connected to a constant that does not fit the profile of the best performing variations in the backtest. For example, I think we should be able to use a measure of coherence across ranges as a measure of chop. So instead of FD, we’re measuring chop. The lower the coherence, the higher the chop. For a deeper look at **SOC in financial markets**, see [Self-Organized Criticality and Stock Market Dynamics: an Empirical Study](https://www.researchgate.net/publication/257217057_Self-Organized_Criticality_and_Stock_Market_Dynamics_an_Empirical_Study).

Happy trading—and keep an eye on that sandpile!

Please let me know if you have any questions/comments/suggestions.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Download Strategy 91 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the end user agreement.

### Click [here](../../../downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/Strategy91.zip "source: https://drive.google.com/file/d/1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/view?usp=sharing") to download Strategy 91 for NT8

or

### Click [here](../../../downloads/gdrive/strategy-90-txt__1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/Strategy%2090_txt.txt "source: https://drive.google.com/file/d/1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/view?usp=sharing") for the txt file.

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
