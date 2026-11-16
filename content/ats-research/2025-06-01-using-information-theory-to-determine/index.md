---
title: Using Information Theory To Determine Bar Type & Frequency (Part 1)
subtitle: My favorite bar type is based on information, not time.
date: '2025-06-01'
updated: '2025-10-29'
url: https://automatedtradingstrategies.substack.com/p/using-information-theory-to-determine
slug: using-information-theory-to-determine
post_id: 164827714
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- funded-trader evaluation
- Live Test
- prop firms
- Top Step Trader
wordcount: 2560
comments: 2
reactions: 4
description: My favorite bar type is based on information, not time.
cover_image: images/fa271ada-23d8-441f-acb2-3a43a1fcd93e_1536x1024.png
---

# Using Information Theory To Determine Bar Type & Frequency (Part 1)

*My favorite bar type is based on information, not time.*

> [Original post](https://automatedtradingstrategies.substack.com/p/using-information-theory-to-determine) · 2025-06-01 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

####

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

> **“Information is the resolution of uncertainty.”**
>
> -Paraphrased from Claude Shannon’s seminal 1948 work “[A Mathematical Theory of Communication](https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf)”.

It’s 9:29am. Your plan is set: fade the overnight range if liquidity stays thin.

One minute later, at 9:30 and a heartbeat, **boom**—1,200 contracts hit the bid, price free-falls 25 points, social media lights up with a surprise CPI beat, and you need a new plan.

What happened?

In the span of a **single breath**, the market goes from monastery silence to Kid Rock concert. Every tick suddenly matters; every second you hesitate feels like a mile of slippage.

Fifteen minutes later the frenzy subsides. Volume trickles back to its pre-open rhythms. You lean back, glance at the clock—9:45—and realize something obvious:

**The market’s heartbeat isn’t measured in minutes; it’s measured in information.**

This observation is exactly what **information theory** formalizes. It’s the science of surprise versus noise—of figuring out how much *new* insight each trade, headline, or order-book entry really carries, and how to process it in a meaningful way. For price charts, the most meaningful way boils down to bar type and the frequency of bar formation.

What I’m going to share with you today is a way to keep the surprise, dump the noise, and match how markets actually move with the use of a specific bar type. ***Scroll down for downloads (C#).***

#### Using Information Theory To Maximize Surprise & Reduce Noise

Think of every data point—trade, tweet, note, earnings headline—as information. \
Information theory asks two simple questions:

1. **How surprising is that data point?**\
   *If you already expected it, it carries little information. If it shocks you, it carries a lot.*
2. **How efficiently can we move that surprise from A to B without it getting garbled?**\
   *The more noise (latency, bad quotes, rumors) in the line, the harder this is.*

From those two questions flow the big ideas for trading:

- **Surprise is valuable.** A coin that almost always lands heads tells you almost nothing when it lands heads, but a lot when it lands tails. Big moves that break the “expected” range matter more than the everyday wiggles.
- **You can’t compress past the surprise.** If market data are already predictable, further “edge squeezing” is impossible. Over-optimized strategies often fail because they’re trying to extract edge that isn’t there.
- **Every channel has a speed limit.** Push data faster than the line can handle and errors explode. There’s a point where adding faster time-frames just injects noise and slippage.

Why does any of this matter?

- **Cleaner statistics.** Equal-info bars tame volatility clustering, so back-tests stop “hallucinating” edge.
- **Faster signal latency.** Indicators flip sooner during regime shifts because bars form rapidly when surprise is high.
- **Noise avoidance.** In lunch-hour churn the bar clock slows, automatically throttling over-trading.

So from an information theory perspective, we’re looking for a way to interpret the market based on bar type and the frequency of bar formation. The former tells you how to calculate each information packet, the latter tells you how fast or slow those packets are formed.

### Time Vs Information

Market information doesn't flow at a constant rate based on clock time. Sometimes it rushes in like a flood (high volatility periods), and sometimes it's a mere trickle (low liquidity periods). Traditional time-based charts completely ignore this reality.

Most traders default to time-based charts—1-minute, 5-minute, hourly—without questioning if these arbitrary divisions match how markets actually move. This is also the most common measure used for historical data—OLHC per minute—so it makes sense from a simulation perspective as well.

When I first started out, I actually used 36-range bars. I found this particular bar frequency to produce better results than any other in the backtest and set about creating numerous strategies without forward testing them. This newsletter documents the entire discovery process. Two years in, after being impaled by one too many backtested unicorns, I settled on minutes because the backtest produces more reliable results in minutes, not because it provides trading strategies with the best information.

But, I've always felt there was a more optimal bar frequency out there—one that isn’t hindered by the limitations of the simulation and the historical information we feed it. One that truly captures the market's natural rhythm. A bar type that matches how the market naturally processes information.

<!-- paywall-break: everything below was behind the subscriber paywall -->

For example, when volatility increases, more **meaningful information** is entering the market rapidly. By creating more frequent bars during these periods, we can:

- **React faster** to these important price movements
- **Capture more detail** during critical market phases
- **Reduce lag** between information arrival and our trading decisions

I know this might seem counterintuitive, but think of it like this: When a hurricane is approaching, you want weather updates every 15 minutes, not every 3 hours. Conversely, when nothing important is happening, checking news headlines every 5 minutes is wasteful—checking every hour is sufficient.

By creating fewer bars during these periods, we:

- **Filter out meaningless oscillations** caused by thin markets
- **Avoid over-trading** during periods when the market lacks conviction
- **Wait for more significant information** before making trading decisions

I’ll show you the bar type I use to do this in a moment. First, I want to talk a bit about the frequency of bar formation because this is the next step after bar type selection.

### What Is A Frequency Optimization

Every quarter I publish a new portfolio of my best strategies based on performance from past forward tests. I also add new strategies to the Incubator, a portfolio of new strategies I’m testing out. Those strategies are added based on backtests and those backtests are based on a bar frequency optimization from 1 to 90 minutes. For example, I use 59 minutes for [Strategy 3](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md) and I found this frequency by optimizing it based on bar frequency.

Now I know some of you are asking the question: I thought backtests produced inaccurate results for Strategy 3?

They do. Choosing the *sampling frequency* 59 minute bars is a **structural decision**—it filters noise at a very broad scale, so it generalizes well out-of-sample. However, when you actually run Strategy 3 at that bar frequency, the simulation makes **micro-level assumptions** (fills, intrabar path, latency) that historical data and the simulator cannot reproduce. The bigger the gap between simulated micro-structure and the live tape, the more “false signals” you see in production.

What does this mean? Is 59 minutes some sort of magical number?

No. The 59-minute setting is the **information-rate sweet-spot**—it genuinely cleans up noise. The back-test disappoints only because lower-level execution realities are glossed over. When the optimizer sifts through 1 to 90 minute bars and lands on **59 minutes**, it’s signalling that—*for the data and logic I tested*—price information sampled every 59 minutes maximizes the utility of “**surprise**” while minimizing noise. In other words, 59-minute bars are the point where each candle:

1. **Lines up with the market’s natural decision horizon**

   1. Large players often re-balance on *about* an hourly cadence (order-slicing algos, scheduled VWAP slices, macro releases), so roughly one hour captures that flow.
   2. But an *exact* 60-minute boundary is crowded—everyone’s indicators reset there. Shifting the window by one minute means your candles **open and close off-phase** from the herd, giving you a cleaner read on supply–demand before the hour-top liquidity spike hits.
2. **Reduces “aliasing” of intraday cycles**

   1. A US equity regular session is 390 minutes. 59 doesn’t divide evenly, so the cut-points *walk* through the day (09:30–10:29, 10:29–11:28 …). That rolling boundary prevents a single noisy event (e.g., the 10:00 data dump) from *always* landing in the same bar, smoothing volatility clustering.
3. **Hits the Shannon sweet-spot**

   1. In information-theory terms you’re sampling at a rate where **mutual information** between successive bars is low—each bar gives you almost one new “packet” of insight—yet **signal-to-noise** is still high because the bar is wide enough to average out random ticks.

So the 59-minute setting isn’t magic; it’s the optimizer discovering the **frequency at which Strategy 3 “hears” the market most clearly** in that particular year’s conditions. It also tells us that:

- the logic wants a decision cycle of roughly one hour.
- the logic benefits from being *slightly* out of phase with the standard 60-minute crowd.
- micro-noise and macro-blurring both degrade edge.

The good news is that traders now have several “information-clock” bar families to choose from. **Dollar-volume bars** are the simplest: every candle closes once a fixed notional—say $25 million—changes hands, so quiet sessions slow to a crawl while busy ones accelerate.

This isn't just theory. The concept of dollar-volume bars and adaptive trading frequencies has solid backing in academic research. A [2025 survey](https://www.mdpi.com/2227-7390/13/3/347) of high-frequency methods flags them as a go-to cure for ‘non-stationarity’ and ‘low signal-to-noise’ in tick data. Easley, López de Prado & O’Hara (2012) show that [volume-clock bars](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2034858&utm_source=chatgpt.com)—sampling on cumulative contracts—produce more stationary returns than time or tick bars. Dollar-volume bars apply the same logic to notional value rather than contract count. The text book *Advances in Financial Machine Learning*, dedicates an entire chapter to the importance of data structures in financial analysis and uses dollar bars extensively throughout the text to develop features for predicting financial time series data.

#### What Are Dollar Volume Bar Types: Calculation and Illustration

- **Definition**: The total monetary value of trades (price × volume)
- **Advantage**: Captures economic significance of trading activity
- **Example**: 100 shares at $500 = $50,000 dollar-volume, which has 100 × the economic impact of 100 shares at $5

This is different from volume and ticks in the following ways:

**Volume**

- **Definition**: The number of contracts or shares traded
- **Limitation**: 100 shares of a $5 stock and 100 shares of a $500 stock count as the same volume, despite vastly different economic significance

**Ticks**

- **Definition**: Individual price changes or transactions
- **Limitation**: A 1-cent move and a 50-cent move both count as one tick, despite different significance

**Dollar-volume is superior** because it measures the actual economic commitment being made by market participants. It tells us how much capital is actually flowing through the market, which is a much better proxy for information flow than mere time passing on a clock.

In trader-speak, and perhaps counterintuitive if you’re a trader:

- **High-surprise moments** (like that CPI, FOMC) deserve rapid-fire attention and more bars.
- **Low-surprise lulls** (the five-point drift that followed) beg for slower sampling—or no trades at all.

Here’s an illustration to show how bar frequency changes with bar type using dollar bars compared to time bars. It shows the difference between time, dollar-volume and adaptive dollar volume bars in **average, high, and low-volatility markets**, respectively.

---

**Time-based bars:** Time-based bars create the same number of bars regardless of market conditions

![](images/23cb4021-a9a8-457d-be86-050d89b479ea_1672x153.png)

*Average Volatility*

![](images/c23b6f36-dab6-468c-98c7-ef95f0752941_1670x194.png)

*High Volatility*

![](images/8e47465a-931c-4cba-97e3-c448bd08a663_1684x191.png)

*Low Volatility*

**Dollar-volume bars:** By contrast, dollar-volume bars naturally adapt to market activity, creating more bars during important periods

![](images/8d627ea2-7666-4459-b2b4-e8208efe86e7_1706x311.png)

*Average Volatility*

![](images/163201ca-c636-4d9e-bdbd-dfb246a8f8d8_1727x402.png)

*High Volatility*

![](images/de0e6f6f-a0b8-4064-aa38-fab36b9b44ef_1711x195.png)

*Low Volatility*

**Adaptive Dollar-volume bars:** Adaptive dollar-volume bars optimize this process further by explicitly adjusting dollar thresholds based on market state. It is also used as a way to identify changes in market regimes throughout the day.

![](images/88bad252-252d-489d-bee1-4d83cfee6396_1708x341.png)

*Average Volatility*

![](images/0ae77414-1e0d-4108-9d06-d7c1a8fc660e_1700x536.png)

*High Volatility*

![](images/e699600b-bf62-42a0-bab1-55aece029170_1691x224.png)

*Low Volatility*

Key takeaways:

- Time-based bars create the same number of bars regardless of market conditions
- Dollar-volume bars naturally adapt to market activity, creating more bars during important periods
- Adaptive dollar-volume bars optimize this process further by explicitly adjusting thresholds based on market state

The result is more consistent information content per bar, leading to more reliable signals.

#### Next Steps

> *“Information is physical.”*
>
> **Rolf Landauer**, *Physics Today*, May 1991

In Part 2, I’ll share my framework for applying this to strategy development. We’ll also compare how Strategy 3 performs using dollar volume vs adaptive dollar volume bars under several different dollar threshold levels, ie $25M, $900M, $10B and $100B.

I’ve included both the dollar-value bar type as well as the adaptive dollar-value bar type below. I’ve also included a conversion guide for translating minutes to dollars.

**A quick rule-of-thumb: Dollar-volume threshold = (average dollar volume per minute) × Minutes**

So converting “59-minute bars” into a **dollar-volume threshold for Strategy 3 looks like this:**

- **Dollar-volume threshold =** (average dollar volume per minute) × minutes
- **Dollar-volume threshold = ~**$166 to $368 million × 59 minutes
- **Dollar-volume threshold =** $9.8 billion to $22 billion per bar

*See below for links to download both bar types. These instructions are a little different so please let me know if you run into any trouble.*

As always, your questions and insights are welcome.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### You’re getting TWO custom bar types as cs files (not zip files):

1. **Dollar Volume Bars** - Forms bars based on dollar volume ($)
2. **Adaptive Dollar Volume Bars** - Adjusts bar formation based on volatility and liquidity

### Step 1: Close NinjaTrader 8

### Step 2: Download the Files

Download these two files here:

- `DollarVolumeBarsType.cs:` https://drive.google.com/file/d/1OGWGceJJ9eNhYX0nQ5vMTafxhpidTcGB/view?usp=sharing
- `AdaptiveDollarVolumeBarsType.cs:` https://drive.google.com/file/d/1hkxMdk8vv8ngI6qxe5FSMI16SYHTGwTj/view?usp=sharing

Save them in the NT8 Bar Types file. **The file generally exists on the C drive:** `Documents\NinjaTrader 8\bin\Custom\BarsTypes`

### Step 3: Start NinjaTrader 8 & Verify Installation

Make sure the bar types are available by opening a new chart and running the bar type.

1. Open a new chart (File > New > Chart)
2. Select any instrument (ES, NQ, etc.)
3. Click OK - a default chart will open
4. Right-click on the chart > Select “Data Series...”
5. Click on the “Type” dropdown

**You should now see:**

- Dollar Volume
- Adaptive Dollar Volume

If you’re having any issues, be sure to Compile all strategies. You can do this by pressing F5 or by opening Ninjatrader Editor from clicking on New to open the Editor. After the editor pulls up, click on the compile button at the top of the page.

![](images/9f45eba6-9da7-4322-85ae-91cf5a098b60_1064x86.png)

**Recommended Starting Values:**

For **NQ (Nasdaq futures):**

- Dollar Volume Value: **$25,000,000** to **$50,000,000**

For **ES (S&P futures):**

- Dollar Volume Value: **$10,000,000** to **$25,000,000**

For **Stocks:**

- Start with **$5,000,000** and adjust based on the stock’s liquidity

### Adaptive Dollar Volume Bars

This version automatically adjusts the bar formation based on market conditions.

**Recommended Starting Values:**

- Base Dollar Volume: **$10,000,000** (for NQ/ES)
- ATR Period: **14** (default)
- Volatility Sensitivity: **1.0** (default)
- Liquidity Sensitivity: **1.0** (default)
- Min Threshold Factor: **0.5** (bars form faster during volatility)
- Max Threshold Factor: **2.0** (bars form slower during quiet periods)

---

💬 [2 comments](comments.md)
