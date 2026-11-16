---
title: 'AI and Agentic Trading: Machine Learning Applications For Trading (Part 5)'
subtitle: ' An Offline & Lightweight Approach'
date: '2025-04-27'
updated: '2025-04-30'
url: https://automatedtradingstrategies.substack.com/p/ai-and-agentic-trading-machine-learning
slug: ai-and-agentic-trading-machine-learning
post_id: 162145999
type: podcast
section: Podcast
audience: only_paid
entitlement: full
tags:
- podcast
wordcount: 1827
comments: 0
reactions: 3
description: Listen now (17 mins) | An Offline & Lightweight Approach
cover_image: images/a9188880-5b2a-43e4-8211-991d3ffeb87f_1635x1236.png
---

# AI and Agentic Trading: Machine Learning Applications For Trading (Part 5)

*An Offline & Lightweight Approach*

> [Original post](https://automatedtradingstrategies.substack.com/p/ai-and-agentic-trading-machine-learning) · 2025-04-27 · Podcast · paid subscribers

**🎧 Audio:** [Offline & Lightweight ML for Trading Workflows.wav (17:03)](media/offline-lightweight-ml-for-trading-workflows.mp3) · [transcript](media/c3ff880c-8261-427c-8429-a097d8aeb51c.transcript.md)

##### **Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. This is for educational purposes only. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

> ***“We're all mad here. I'm mad. You're mad.***
>
> ***You must be, or you wouldn't have come here.”***
>
> -- Cheshire Cat, Alice's Adventures in Wonderland

![](images/5efc45f3-39a9-4974-a69d-60c4872b18e1_2188x1656.jpg)

*Opening pages of *Alice's Adventures in Wonderland*, [Macmillan Publishers](https://en.wikipedia.org/wiki/Macmillan_Publishers), London*

I am currently reading *Alice's Adventures in Wonderland* by Lewis Carroll. Aside from the revelation that Carroll was likely on mushrooms when he wrote it, the book has me reflecting on how trading has shifted from a "dark and scary forest" to its own very special kind of **Wonderland**. The AI trading landscape isn't necessarily safer, but operates on different logic. Just as Alice abandons conventional physics, biology, and social rules to navigate her strange new world, traders must embrace the emergent behaviors of AI-driven markets.

![](images/5f7ff234-0b35-49e9-b282-b1906ff17152_732x732.png)

*Lewis Carroll was the pen name of Charles Lutwidge Dodgson, a Victorian-era **polymath** who wrote *Alice's Adventures in Wonderland* (1865) and *Through the Looking-Glass* (1871). Carroll was an Oxford lecturer in mathematics and logic, and a fellow of Christ Church.*

Lewis Carroll—mathematician Charles Dodgson by day—wrote *Alice's Adventures in Wonderland* during a mathematical revolution triggered by non-Euclidean geometry. We stand at a similar crossroads. Modern traders navigate an AI-shaped trading landscape, moving from rigid technical analysis toward a fluid land governed by machine learning's hidden logic.

In Wonderland, traditional logic dissolves. Characters speak in paradoxes and behave erratically, yet maintain an internal consistency within their context. Similarly, machine learning presents traders with seemingly "nonsensical" outputs—unsupervised learning clusters, unnamed patterns, hidden regime transitions, probabilistic causal relationships—that appear absurd through traditional analysis. My hope with this series is to demystify the absurd.

If you've been following this series, you already know how AI and ML are fundamentally reshaping trading in 2025. Within major financial institutions, these technologies are deployed **across the trading lifecycle**, driven by the potential for significant efficiency gains. Systems like JPMorgan's LOXM have improved trade execution efficiency by ~15% through optimized order placement. Banks utilize ML techniques for market regime identification, mapping complex intermarket relationships and dynamic correlations. Research confirms ML techniques statistically outperform traditional models. This advantage stems from ML's ability to identify and integrate **complex patterns across multiple data sets**.

The good news is that AI is also a democratizing force. The same tools that are available to banks are available to you. My goal for this series is to bridge the knowledge gap for retail traders. I want us to understand the practical applications of AI tools in trading, and the implications of AI usage on financial markets.

We've explored agentic workflows ([Part 1](../2025-01-24-ai-and-agentic-frameworks-in-algorithmic/index.md)), dissected the interplay between ML and LLMs ([Part 2](../2025-01-29-ai-and-agentic-workflows-in-algorithmic/index.md)), examined how these technologies are reshaping trading strategies ([Part 3](../2025-02-04-ai-and-agentic-workflows-in-algorithmic-ddf/index.md)), and even found a few trading platforms to deploy these newfound superpowers ([Part 4](../2025-03-13-ai-and-agentic-trading-which-trading/index.md)). Now it’s time to develop our understanding of ML capabilities and learn how to apply those abilities to our hunt.

> As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

### Traders In Wonderland

So, what's our next step? It begins with developing the same familiarity we have with traditional technical indicators, but now with AI and ML applications. Instead of MACD and RSI, we have the HDBSCAN noise flag or Granger causality tables.

The challenge is that while traditional analysis can be executed with straightforward software and manual chart reading, ML systems require specialized expertise, significant computing resources, and ongoing maintenance—at least that’s the perception. So in addition to sharing some of my favorite ML tools and techniques, I want to share the process I use—an approach that debunks the perception. Best of all, it makes sophisticated, institutional-grade analysis accessible without the need for extensive resources.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### The Offline & Lightweight Approach

> Definition of Offline: You train / refit the model outside the live platform—e.g., once a day/week in Python or on a server—then just ship the resulting numbers (coefficients, cluster IDs, thresholds) into NT8 or your execution engine.

In [Strategy 95](../../strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md) we looked at unsupervised clustering, a type of ML technique used to identify market regimes. This podcast is a primer for Strategy 96 (coming out on May 4), which builds on 95 and uses a few other offline ML concepts to determine causal and temporal relationships. It does so by using lightweight, but powerful, ML concepts that don’t bog down your system or create instability.

**So what are we really talking about here?**

Running complex ML models directly on a trading platform can introduce significant latency due to real-time computations. It also necessitates the installation and management of potentially heavy ML libraries within the platform, which can strain resources and increase the risk of instability.

The "offline & lightweight" approach centers on separating the computationally intensive tasks of training and refitting machine learning models from the real-time execution of trading strategies. Complex model building is done "offline". Once trained, only the essential, lightweight outputs of these models are deployed. This is not only an easier process, but it ensures minimal latency and can be accomplished on your home computer.

Several categories of ML tools lend themselves well to this approach. These include:

- **Market X-Ray (Clustering & Anomaly Filters)**

  - What it does: Spots when markets are in chop, trend, or just plain weird
  - How to use it: This is your ‘don't trade in fog’ filter—it keeps you out when patterns are murky.
  - Example: HDBSCAN labels each bar as either "tradeable pattern" or "stay away noise"
- **Market Shift Detector (Change-Point Systems)**

  - What it does: Flags when the market game changes rules
  - How to use it: Tightens stops after volatility breakouts
  - Example: Ruptures finds exact timestamps when volatility explodes
- **Pattern Police (Anomaly Scorers)**

  - What it does: Rates how weird or unusual price action is
  - How to use it: Risk management—reduces size during strange market behavior.
  - Example: Isolation Forest gives each bar an "oddball score"
- **Market Relationship Mapper (Causal Tools)**

  - What it does: Shows which markets lead others and by how much (we’ll be using this in Strategy 96)
  - How traders use it: Watching lead markets for early signals
  - Example: PCMCI shows Yen weakness 3 minutes before ES tanked
- **Indicator Simplifier (Feature Reducers)**

  - What it does: Compresses 20 indicators into 2-3 that actually matter
  - How traders use it: Cleans up your charts, focuses on what's important
  - Example: PCA boils down your entire indicator panel to just two lines. I’m looking forward to testing this in the future.
- **Rule Builder (Tree Extractors)**

  - What it does: Turns complex algos into simple "if-then" trading rules
  - How traders use it: Converts black-box systems into plain English rules
  - Example: Taking a massive ML model and extracting "If RSI < 20 AND VIX > 30, then BUY"
- **Alpha Miner (Pattern Extraction)**

  - What it does: Digs through mountains of data to find reliable edge
  - How I use it: Reveals subtle patterns that repeat across different markets
  - Example: Finds that market regularly bounces after 3 consecutive down days with narrowing ranges. "My alpha miner spotted a pattern in small caps that's hit 70% of the time since 2019".
- **Regime Clock (Market Phase Detection)**

  - What it does: Tells you exactly what market environment you're in
  - How traders use it: Switches between trend-following and mean-reversion strategies
  - Example: Labels current conditions as "high-vol chop," "low-vol trend," etc.
- **Correlation Tracker (Dynamic Beta Analysis)**

  - What it does: Shows when correlations between assets break down or strengthen
  - How I use it: Spots pairs trades about to converge or diverge
  - Example: Alerts when Gold and Silver correlation suddenly weakens
- **Volatility Forecaster (GARCH Models)**

  - What it does: Predicts how wild price swings will be tomorrow
  - How I use it: Position sizing and strategy selection
  - Example: Gives percent chance of a 2% move based on recent volatility patterns
- **Order Flow Decoder (Microstructure Analysis)**

  - What it does: Spots institutional footprints in the tape
  - How to use it: Finds hidden support/resistance levels based on large player activity
  - Example: Identifies price levels where large limit orders are lurking.
- **Intermarket Web (Network Analysis)**

  - What it does: Maps complex relationships between dozens of market instruments
  - How I use it: Identifies which markets are currently leading the pack. I’ll be using this in Strategy 96 to measure persistence in market states.
  - Example: Creates visual map showing bonds as the current market driver

Once I determine the data required for a particular strategy, my workflow involves four main steps:

![](images/51ef2b7c-03bd-4fae-9636-4dcbfaaefe39_1784x244.png)

1. **Nightly Python Script:** A script run outside the trading platform (e.g., daily) loads the latest market data, performs the chosen ML model's training or refitting, and saves the relevant output (like a table of timestamps and scores) to a file. You can run this inside of an LLM or Colab as well. I have this set up as a project on Claude.
2. **Generate a C# Snippet:** A process (potentially automated) converts the saved output into a format easily usable by the trading platform, such as a C# Dictionary for lookup tables or a block of if statements for rule-based systems.
3. **Paste/Compile Inside NT8 Strategy:** The generated code snippet is copied and pasted into the NinjaTrader 8 strategy code and then compiled.
4. **Use the Score in Real-Time:** The live trading strategy can then access the pre-computed scores, cluster IDs, or apply the embedded rules to inform trading decisions, such as adjusting position size based on an anomaly score or avoiding trades during noisy market conditions identified by a clustering algorithm.

Here’s an overview of where the process fits into an agentic framework with the offline functions feeding into the online trading agent:

![](images/a9188880-5b2a-43e4-8211-991d3ffeb87f_1635x1236.png)

The focus shifts from running complex algorithms in real-time to effectively utilizing the insights derived from offline ML analysis through lightweight implementations.

Now, please take a moment to listen to Episode 5 of this podcast series. It provides an overview of everything you’ve read here along with some additional examples.

Stay tuned for these upcoming dates/posts (tentative):

- May 4 - Strategy 96
- May 11 - Evaluation strategies
- May 18 - Geo-Spatial Pivot Indicator

#### Upcoming Q2 2025 Content

- Updates on Q2 2025 Forward Test
- Updates on Q2 Incubator
- Frequency optimization insights
- More tariff talk

If there’s something I’m missing or something you think I should be looking into, please let me know.

Trading is a journey, not a destination: “Once more unto the breach, dear traders, once more!”

If you have any questions, feel free to reach out directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).
