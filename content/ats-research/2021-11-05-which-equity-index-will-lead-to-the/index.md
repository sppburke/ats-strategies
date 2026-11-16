---
title: 'Which Equity Index Will Lead To The Holy Grail Of Automated Trade Strategy: NQ Vs. RTY'
subtitle: '...or perhaps it''s the ES'
date: '2021-11-05'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/which-equity-index-will-lead-to-the
slug: which-equity-index-will-lead-to-the
post_id: 43561830
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1325
comments: 0
reactions: 0
description: '...or perhaps it''s the ES'
cover_image: images/295b1535-dd39-4de6-82d8-15a0e232ccad_348x408.jpg
---

# Which Equity Index Will Lead To The Holy Grail Of Automated Trade Strategy: NQ Vs. RTY

*...or perhaps it's the ES*

> [Original post](https://automatedtradingstrategies.substack.com/p/which-equity-index-will-lead-to-the) · 2021-11-05 · ATS Research · paid subscribers

![](images/28e71c4f-e0ff-4c35-9e93-3a69eae0a829_352x599.jpg)

*In the mystery story "[A Study in Scarlet](https://en.wikipedia.org/wiki/A_Study_in_Scarlet)", detective [Sherlock Holmes](https://en.wikipedia.org/wiki/Sherlock_Holmes) examines a clue which is later revealed to be intentionally misleading.*

The hunt for the holy grail of automated trade strategy is an evolutionary process. We try to develop every clue. If it leads to something, we’ll share it with you. If it doesn’t, we’ll note it in the update, but we won’t publish anything that isn’t news.

The following research split the line. It came about after the discovery of [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33/index.md). Strategy 33 is one of our most robust strategies to date. *Click [here](../2021-10-10-how-can-you-tell-if-a-trading-strategy/index.md) to read more about what makes a strategy robust.*

Strategy 33 performed well across multiple data series (range, minute, tick) so we decided to see how well it performed across multiple contracts as well. As you can see from the chart below, it performed well across the board. All contracts backtested were profitable for the year, but some performed better than others. The following backtest is based on data from August 2020 to August 2021.

![](images/47bb2a01-4bf0-4198-bc7a-0877939b38e7_2181x343.jpg)

*click on image to enlarge*

One surprise that came out of this research was the performance of the Russell 2000 Index Futures (RTY) contract. It posted a profit factor of 2.59, which is higher than anything we’ve seen from the NASDAQ 100 Index Futures (NQ) contract. The S&P 500 Index Futures Contract (ES) also performed well for Strategy 33, with a net profitability of $109K for the year and a profit factor of 2.20.

This isn’t especially surprising as RTY and ES tend to compete with NQ for the title of highest volatility among equity indices. Here’s a chart comparing their performance over the last year against the CBOE Volatility Index (VIX), a measure of the stock market's expectation of volatility based on S&P 500 index options.

![](images/6da964cd-4f47-4c38-abc0-3c38b9e0999f_1115x655.png)

*https://www.barchart.com/stocks/quotes/$VIX/interactive-chart*

NQ is blue, RTY is orange, ES is purple and the VIX is grey. One thing you will notice is that all three indices tend to decline with a spike in volatility. In other words, there appears to be a negative correlation between the VIX and equity indices. This is because the trend is up; it is also a spread we’re looking to exploit (more on this in a future post).

The question is, is Strategy 33 just an anomaly or is RTY (and possibly ES) a better market to hunt for the holy grail of trade strategy in? If so, why? Is it because RTY and ES have a similar market structure with NQ, or is it because these are the most volatile indices on the market?

The chart below provides an overview of the most volatile equity indices.

![](images/db3e78d2-d68d-4322-82a2-fe56f713f882_371x345.png)

*https://take-profit.org/en/volatility/indices/*

As a quick review, the definition of volatility is as follows:

**“A measure of dispersion around the mean of a security.”**

The chart above measures volatility in terms of point spread. The further the price of an asset is away from its mean, the more volatile it is. From a trading perspective, the higher the deviation of price to the mean, the higher the potential investment. So when traders are looking at the market profile, we’re looking for markets with the highest deviation from the mean. This is why diversion strategies tend to be so successful. It’s also why we started our hunt with NQ, but it’s also why we’ve expanded our hunt to include other volatile assets like [crypto](../2021-09-01-do-our-automated-trading-strategies/index.md). Ultimately, we would like to determine if our strategies are skewed toward high volatility markets or markets with a similar market structure to NQ because we have reason to believe that 2022 is going to be a highly volatile year and knowing this could help with strategy selection/creation — we’ll be talking a bit about why we think that is in our next post. So far our research is inconclusive, but we’re making progress.

### RTY Backtest: The Results

The next step is to conduct a backtest on RTY to see if the performance for all Strategies is comparable to Strategy 33 or if Strategy 33 is simply an anomaly.

The chart below is the backtest from November of 2020 to November of 2021. It is based on trading 1 RTY contract.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/23afb129-7b69-4252-9802-c52cca560052_1489x773.png)

The results vary, but on the whole we can say that profitability is lower on the RTY contract, while drawdown stayed the same. In other words, you have less reward for an equivalent level of risk when trading RTY -- clearly we aren’t interested in that scenario, but there were a few noteworthy developments: Strategies [4](../../newsletter/2021-01-14-automated-trading-strategy-4/index.md), [17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md), [18](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md), [20](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md), [33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md), [34](../../strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md) and [35](../../strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md) in particular. All of these strategies have less than 200 trades for the year, so we remain highly skeptical of backtest results, but the profit factor is so high that we feel compelled to study them further, especially Strategies 17 and 33. We’ve never seen annual profit factors this high with NQ.

**The strategy with the highest profit per trade for RTY is:** [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md). With only 57 trades for the entire year, it was profitable 65% of the time. It also had the highest net profit at $78K, a profit factor of 3.29 and a cumulative drawdown low that never went below $7,645. This means the account value never dropped below $7,645. The max drawdown is only $7,830 and it made $1,378 on average per trade. *As a quick side note, since this is often a point of confusion, the cumulative drawdown low is the most the account value has ever dropped. The max drawdown is the most the account value has ever dropped **from its high**. If the cumulative drawdown never dropped below $7,645 and the max drawdown is -$7,830, it means the account value was at least $15,475 ($7,645 + $7,830) before the max drawdown occurred. Please reach out if you have any questions about this because it’s an important distinction.*

**The strategy with the highest profit factor and return on max drawdown for RTY is:** [Strategy 17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md). With only 31 trades, it was profitable 61% of the time. It also has a net profit of only ~$18K, a profit per trade of $579, and a profit factor of 4.99. This is quite remarkable. It means that the ratio of gross profit to loss is nearly 5x. In other words, the strategy made 5 times more money than it lost during the period. Perhaps the most interesting attribute of Strategy 17 is that it has the lowest max drawdown percentage at -1.24% — in dollar terms that’s -$1,450 — which gave it the highest return on max drawdown at 1,237%. It also has a cumulative max drawdown low of $1,615. Put together, this means that the account value never dropped below $1,615, and the most it dropped from its high was only -$1,450. **When used with RTY, Strategy 17 meets 5 out of 7 of our criteria for the holy grail of trade strategy.**

- **Profit factor greater than 3 ***
- **Annual drawdown less than 3% ***
- **Annual return on max drawdown greater than 500% ***
- **Maximum daily net loss of -$1,000 ***
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually ***
- More than 253 trades annually

Again, the primary issue with these two strategies is the low trade count so the backtest performance is **highly unreliable,** but we’ll be adding the performance of these two strategies (using RTY instead of NQ) to our performance chart so we can track them over time.

### **What’s next?**

Next, we’re going to backtest ES and several high volatility commodities including gold and oil. From a volatility perspective, index futures are standing still compared to commodities so it will be interesting to see what the results are. We’ll also be updating our crypto backtest. We’re also going to share our thoughts on inflation and volatility in 2022 and the impact both could have on strategy selection/creation.

As a heads up, this month’s strategies are based on spreads, divergence theory and candlesticks in an attempt to simulate the identification of triggers based on market structure. We will also be looking at the impact that placing an average directional index (ADX) minimum on price and trade volume will have for strategies with over 1,000 trades annually.
