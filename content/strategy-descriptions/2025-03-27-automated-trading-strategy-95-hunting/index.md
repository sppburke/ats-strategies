---
title: 'Automated Trading Strategy #95: Hunting For Market Regimes With Cluster Analysis'
subtitle: The Modern Trader's Safari Guide
date: '2025-03-27'
updated: '2025-04-12'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-95-hunting
slug: automated-trading-strategy-95-hunting
post_id: 159982432
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- futures trading
- Automated Trading Strategies
- Live Test
- Forward test
strategies:
- '95'
wordcount: 2285
comments: 0
reactions: 5
description: The Modern Trader's Safari Guide
cover_image: images/65524a39-7224-48b4-81b5-e11ccd61da13_1766x1324.png
downloads:
- file: downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/Strategy95.zip
  source: https://drive.google.com/file/d/1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/view?usp=sharing
---

# Automated Trading Strategy #95: Hunting For Market Regimes With Cluster Analysis

*The Modern Trader's Safari Guide*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-95-hunting) · 2025-03-27 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

We’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

---

I love the hunt, but it’s easy to get dismayed. The hardest part is creating conditions that work for all markets. One quarter a strategy will perform well and the next quarter, not so much. What this tells us is that market regimes exist, and they exist in **many** time frames: daily, weekly, monthly, weekly, quarterly, etc.

What exactly is a *market regime*?

A market regime is a distinct period or state in financial markets characterized by specific patterns of behavior, volatility, correlations between assets, and overall market dynamics. Market regimes come with their own unique rules and optimal strategies. These regimes can be identified by statistical properties and typically ***persist*** for meaningful periods before transitioning to different states.

Some common examples of market regimes include:

1. Bull markets (upward trending with low volatility)
2. Bear markets (downward trending)
3. Range-bound markets (sideways movement within boundaries)
4. High-volatility regimes (large price swings in either direction)
5. Low-volatility regimes (small, steady price movements)

It has become clear to me that unless we’re looking for trades that exist in very rare and extreme conditions, identifying the current market regime and adapting strategies accordingly is **critical for consistent performance**. Being able to identify the market regime is like being able to identify an oasis where patterns emerge, signals clarify, and profits flow.

What if I told you that instead of wandering aimlessly with our divining rods of technical indicators, we could be using ML techniques to map out these watering holes with scientific precision?

Welcome to Strategy 95, where we're trying to turn dowsing into a data science. In particular, I’m using a cluster analysis to develop a profile for those strategies that perform well in the best performing clusters. Here’s a screenshot of how Strategy 95 has performed so far this year. This is an optimization from 1 to 90 minutes.

![](images/1357c2a3-014d-40ac-8adc-42115d747a23_3054x490.png)

And this is just the beginning. Strategy 96 builds on this concept by using market regime *persistence* as a logical argument for increased position size, but I’m getting ahead of myself. First, let’s discuss the analysis and development of Strategy 95.

## Machine Learning: Cluster Analysis

Machine learning (ML) is a powerful branch of artificial intelligence (AI) that enables computers to identify patterns and make decisions based on data—without being explicitly programmed for every task. For traders, ML opens up a world of possibilities, from predicting price movements to dynamically adapting strategies.

Unlike traditional programming where you specify the exact rules, ML algorithms ***learn the rules*** directly from historical data. This is why I’ve been ramping up forward tests this year. By the end of the year I’ll have over 300 strategy variations running and I hope to use that historical data to ***learn even more about the market’s “rules”***.

There are two main types of ML:

- **Supervised Learning**: The algorithm is trained using labeled data (where the "right answer" is known). For example, predicting futures prices based on historical trends.
- **Unsupervised Learning**: The algorithm is given data without labels and must find hidden structures or patterns. This is where clustering comes into play.

With the advent of ML, we can now uncover subtle patterns in market data that were previously hidden. Today, I'm going to focus on one such unsupervised technique: clustering.

![](images/65524a39-7224-48b4-81b5-e11ccd61da13_1766x1324.png)

Clustering is a type of unsupervised ML that groups similar data points together based solely on their inherent characteristics. Think of it as modern-day dowsing: instead of using a divining rod to locate water, we use clustering to locate "water holes"—market regimes where the strategy is most profitable.

In Strategy 95, I use cluster analysis to segment trade data into groups that share similar traits (like profit efficiency, volatility, and risk/reward profiles). The idea is simple: if you can group trades into distinct clusters, you can then identify which clusters (or "water holes") represent favorable market conditions.

#### The Science and Art of Clustering

There are several clustering methods in ML, each with strengths and weaknesses for automated trading:

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### Hierarchical Clustering:

- **Strengths**:

  - Doesn't require choosing the number of clusters upfront.
  - Produces a dendrogram (tree-like diagram) that shows how clusters merge.
- **Weaknesses**:

  - Computationally intensive for large datasets.
  - The final number of clusters is subjective.

#### DBSCAN (Density-Based Spatial Clustering):

- **Strengths**:

  - Finds clusters of arbitrary shape and naturally identifies outliers.
  - Doesn't require specifying the number of clusters.
- **Weaknesses**:

  - Sensitive to the choice of parameters (density thresholds).
  - Can struggle with clusters of varying densities.

#### Gaussian Mixture Models (GMM):

- **Strengths**:

  - Provides probabilistic (soft) cluster assignments, which can be useful for modeling regime shifts.
  - Captures elliptical clusters better than KMeans.
- **Weaknesses**:

  - More computationally demanding and can be sensitive to initial conditions.
  - Results are less straightforward to interpret.

#### KMeans Clustering:

- **Strengths**:

  - Fast and efficient, making it ideal for large trading datasets.
  - Simple to understand—each cluster is defined by its **centroid**, which we can interpret as the "average" trade in that group.
- **Weaknesses**:

  - Requires pre-specifying K.
  - Sensitive to outliers and assumes clusters are roughly spherical.

I chose KMeans because of its efficiency, simplicity, and interpretability, but I might look at testing other models in the future.

#### What is "K" and Why Does It Matter?

In methods like KMeans clustering, you pre-specify the number of clusters (denoted by K).

- K is the number of distinct groups you want the data divided into—imagine it as the number of watering holes you're trying to locate.
- KMeans minimizes the distance between each trade (data point) and the center (centroid) of its cluster, thereby measuring how similar the trades are within each cluster.

I started with K=3 to get a broad segmentation of the market, then expanded to K=10 to capture finer nuances. Interestingly, even as I increased the number of clusters, three key groups consistently emerged as **high win rate regimes**. I will also say that that the clusters did not change with the data series.

Increasing K wasn't just about creating more groups—it was about understanding the subtleties of each regime. The 10-cluster solution revealed sub-regimes with distinct profiles. While the initial three clusters highlighted the most obvious watering holes, the ten-cluster model allowed for variations within those larger groups. This helped us see, for instance, that even among high win rate regimes, there were differences in terms of volatility (trade range) and profit efficiency.

With 10 clusters, I was able to integrate additional price action measures—such as the excursion ratio, trade range (measure of volatility), and profit per range (measure of efficiency)—into cluster profiling. These extra dimensions enriched my understanding of each cluster's ‘character’. For example, one cluster might show a low excursion ratio but high profit efficiency, while another might reveal a higher trade range with moderate profit per unit movement. These nuances allow for an almost surgical tailoring of the strategy.

## So What?

Moving from 3 to 10 clusters was an evolution—a journey from a broad-brush understanding to a finely detailed map of market regimes. It showed that there are layers of nuance that can be leveraged for even better trading decisions. Ultimately, the process confirmed that high win rate clusters—those prime watering holes—were robust across different levels of granularity. This deep insight is what underpins Strategy 95.

Strategy 95 uses the profile of three different clusters—these are the best performing clusters in the analysis:

#### Cluster 0 – "Steady Oasis":

- Steady Oasis represents a reliable, consistent watering hole. It has a moderate Excursion Ratio and trade range, delivering consistent profits with an 85% win rate. This is the dependable oasis you return to day after day.
- *Steady Oasis is that friend who always orders the same drink at the bar—predictable, but reliable enough that you'd trust them with your trading account password.*

#### Cluster 3 – "Mr. Precision":

- Mr. Precision is the epitome of efficiency. Operating with a very low Excursion Ratio and the highest profit per range, he turns minimal favorable movement into maximum profit, boasting a 93% win rate. When the market is in Mr. Precision's realm, every trade is executed with surgical accuracy.
- *Mr. Precision is that meticulous colleague who color-codes their spreadsheets and can spot a misplaced decimal from across the room. In trading terms, they're the one who somehow manages to buy the exact bottom and sell the exact top, leaving everyone else wondering if they have insider information.*

#### Cluster 7 – "The Dynamic Optimist":

- The Dynamic Optimist balances controlled risk with energetic movement. With a low Excursion Ratio and a strong 90% win rate, this regime offers both reliability and the potential for higher gains. It's a lively, confident state where the market is optimistic yet disciplined.
- *The Dynamic Optimist is that trader who somehow stays cheerful through market crashes, calmly pointing out buying opportunities while everyone else is panic-selling. Their trading journal probably has motivational quotes next to each position.*

## Strategy 95: Putting It All Together

![](images/3902e313-a598-4d7d-a6f8-4eb4b87917a4_1766x656.png)

***Strategy 95 Workflow***

Strategy 95 is an adaptive MACD cross strategy that leverages these insights. It uses standard MACD logic (used in favorable regimes). I wanted to keep the underlying stategy simple to highlight the process. This is the primary command structure:

- On MACD cross up: Exit any short positions and enter long with full quantity
- On MACD cross down: Exit any long positions and enter short with full quantity. It operates on trend momentum using MACD cross signals—buy on a cross-up, sell on a cross-down—when conditions are favorable. When the market isn't providing the right ‘water’ (i.e., the MACD histogram is below the RegimeThreshold), the strategy can adapt.

  - In favorable regimes, the strategy uses standard MACD cross logic
  - In unfavorable regimes, it chooses one of three alternative approaches based on the UnfavorableAction parameter
- **Alternative Actions** (used in unfavorable regimes):

  - **Flip Logic (0)**: Reverse the signals—buy on cross down, sell on cross up
  - **Reduce Position Size (1)**: Use normal MACD logic but with smaller positions
  - **Sit Out (2)**: Stop trading until conditions improve

In general, the “sitting out” option is the most profitable. That could just be because I haven’t found the right mix of parameters.

Backtesting Strategy 95 has shown that when the market finds a "watering hole" (a high win rate cluster), the strategy captures solid profits.

![](images/575aab65-c9d6-4d03-96ef-31dd9a02372a_3080x710.png)

It's a dynamic, adaptive approach that turns raw market data into actionable insights. I’m looking forward to seeing if the strategy produces the same results in the forward test.

## In Summary

Strategy 95 is a blend of modern machine learning and practical trading wisdom. By using KMeans clustering—a robust unsupervised learning technique—I've identified distinct market regimes that act as watering holes, each with its own personality. I started with a simple three-cluster model and expanded to 10 clusters to capture finer nuances.

#### Further Research and Considerations

While Strategy 95 leverages KMeans clustering to identify high win rate market regimes (most profitable watering holes), there are many avenues for further research and refinement in the future.

- Exploring Alternative Clustering Techniques

  - **Hierarchical Clustering**
  - **DBSCAN (Density-Based Spatial Clustering)**
  - **Gaussian Mixture Models (GMM)**
- Exploring Alternative Unsupervised Methods: Clustering is a powerful unsupervised learning technique, but it isn’t the only method for regime detection. I’ll be looking at these models in the future:

  - **Hidden Markov Models (HMM)**
  - **Time Series Segmentation**
  - **Spectral Clustering and Other Advanced ML Techniques**
- Focusing on Low Win Rate Clusters:

  - While Strategy 95 is designed around high win rate regimes, there is value in studying the opposite end—low win rate regimes:

    - **Contrarian or Cautionary Signals:**

      - Low win rate clusters might indicate market regimes where the current strategy consistently under-performs. This can be a signal to employ contrarian strategies, reduce exposure, or deploy hedging techniques.
    - There may also be value in designing the strategy around other metrics like MAE, net profit or profit factor.

- Incorporating Persistence in Fund Allocation:

  - Persistence, or the likelihood that a given regime will continue, is a powerful concept that I’ll be exploring in Strategy 96 along with HMM for probabilistic fund allocation rather than binary decisions. This enables a smoother transition in position sizing as market conditions evolve.

As always, if you have any questions, please send me an email or leave a comment below.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Download Strategy 95 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the end user agreement.

### Click [here](../../../downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/Strategy95.zip "source: https://drive.google.com/file/d/1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/view?usp=sharing") to download Strategy 95 for NT8

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
