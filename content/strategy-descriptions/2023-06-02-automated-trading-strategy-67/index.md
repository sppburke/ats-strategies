---
title: 'Automated Trading Strategy #67'
subtitle: This is our first strategy based on correlated markets.
date: '2023-06-02'
updated: '2023-06-02'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-67
slug: automated-trading-strategy-67
post_id: 125045910
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- trading strategies
- ninjatrader
- automated trading
strategies:
- '67'
wordcount: 1985
comments: 2
reactions: 1
description: This is our first strategy based on correlated markets.
cover_image: images/bcf7ba1a-0a10-4757-abcc-81ea29a4ff38_925x642.png
downloads:
- file: downloads/gdrive/strategy67__1kqWoCjwwaOkr_M41zGlpJc1I_WVgM8UX/Strategy67.zip
  source: https://drive.google.com/file/d/1kqWoCjwwaOkr_M41zGlpJc1I_WVgM8UX/view?usp=sharing
---

# Automated Trading Strategy #67

*This is our first strategy based on correlated markets.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-67) · 2023-06-02 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy.

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

---

I make a point of following all things banking. This week, the FDIC released its [quarterly performance report.](https://www.fdic.gov/news/press-releases/2023/pr23043.html) The chart below was taken from that publication. It shows that banks made $79.8 billion in the first quarter of 2023 (suddenly that theoretical [trillion dollar coin](https://www.investopedia.com/terms/t/trillion-dollar-coin.asp) doesn’t seem so ridiculous).

![](images/1652d72b-7897-4371-9942-6c1e5509e13d_480x340.png)

If you remove non-cash items, like the accounting treatment for failed institutions, the main reason for these record profits is “record-high trading revenue at large banks”.

![](images/b3b77af1-236c-47a5-bc97-6e86db366f48_482x181.png)

*[FDIC quarterly performance report](https://www.fdic.gov/news/press-releases/2023/pr23043.html)*

Trading floors do well in volatile markets. What exactly are these banks doing to make this trading revenue? Most of it comes from fixed income, but banks also make trading revenue by engaging in algorithmic trading, high-frequency trading (subset of algorithmic trading), statistical arbitrage (exploiting price discrepancies), the use of ML and AI (ideal for pattern recognition beyond candlesticks), quantitative trading, pairs trading (identifying two correlated securities and taking positions based on their relative price movements), and options trading. At the heart of each is the employment of models to identify market-based relationships.

In general, there are five market based strategies that are used to identify these relationships: mean reversion, momentum, arbitrage, correlation trading and trend following. I’m not interested in arbitrage strategies, and we’ve already invested a lot of time exploring trend and momentum based strategies. These indicators work fine until they don’t and so one must focus on defining the conditions in which they do.

Thanks to ChatGPT, I’ve been able to review about 15 different examples of the various models used by ML/AI financial forecasting models that are currently in use today. There is a common denominator among them: the use of correlations and measures of co/divergence to determine relationships. This appears to be one of the most efficient ways for AI to both learn the relationship between two markets and develop a forecast based on the nature of that relationship without the need for large computational resources.

So, Strategy 67 is based on the use of correlations to find 100% win rate trades. I’m sure what we’ve created is crude compared to what you might find in large banks, but it’s a start.

I admit to steering away from correlations. I actually attempted to create a strategy using correlations last year, but could never get the indicator to work properly. I think we’ve worked through the issues. Thank you Kurt and Chris for your help.

Let’s get started.

### Strategy 67 Description, Command Structure & Download (C#)

With Strategy 67, we’re using correlations to find high win rate trades. NT8’s correlation indicator is not intuitive, but it works.

The goal is to use this strategy as a building block for future strategies that use correlations.

This particular strategy is based on the correlation of a market with the ES futures contract. I’ll discuss some ideas for future iterations below.

First, let’s have a look at what we mean by correlation.

This chart shows the relationship between four equity futures markets: NQ, ES, RTY and MES. As you can see, they tend to move in tandem. That is, it looks like the prices are “sticky”. This “stickiness” can be measured by using correlation.

![](images/bcf7ba1a-0a10-4757-abcc-81ea29a4ff38_925x642.png)

These relationships are so stable that traders like to use them for making trading decisions. In particular, what to do when there’s a divergence.

Since ES and NQ are so highly correlated (in general), when they aren’t, we can set a trap and that trap *should have* a high win rate, especially in the extreme. In other words, the greater the negative correlation, the higher the win rate and the lower the trade count.

For Strategy 67, we’re going to use NT8’s correlation indicator. The graph below shows the correlation between ES and NQ on a 15 minute data series. Output is between -1 and 1, but is generally close to 1, which means the two markets are highly correlated.

![](images/9879f000-11b1-4421-ae16-7ffdd2c49c54_2457x565.png)

The goal is to take advantage of those rare occasions when this relationship breaks down. The more it diverges, the stronger the opportunity.

Here’s an example of a strong opportunity:

![](images/780ddc1e-69cc-43ba-9542-7f885e9b9be7_652x261.png)

That dip represents an anomaly that we’re going to use to our advantage. It’s when the correlation between ES and NQ drops from positive to negative. This is what we’re interested in.

<!-- paywall-break: everything below was behind the subscriber paywall -->

The following is one example of a 100% win rate strategy around the pair ES/NQ. It only made $12K when backtested from 5/22/2022 to 5/22/2023, but it’s one of many possible opportunities in this space. Altogether, we’re looking at 127 trades. The nature of this indicator requires the use of a different strategy variation for every time series, which is tedious but fruitful.

![](images/a6a56a7f-ba95-492b-80d8-c8ef6e58b5ed_930x175.png)

The Coretop parameter tells you how low the correlation has to go (threshold minimum) before it triggers an order. As you can see from the chart below, which is an annual optimization on Strategy67, the lower the ‘Coretop’ threshold, the lower the trade count, and in general, the higher the win rate.

![](images/7b5c068e-a1c2-406c-8456-144f8ec5838d_2472x600.png)

Again, this is just one way to think about using correlation within an automated strategy. You can also look at reversing the correlation to NQ/ES as a way to add ES contracts as well. In other words, a buy order might generate a long on NQ and a sell on ES. You can also look at alternative time series. Let’s take a moment to discuss this option a bit further.

One thing I’m learning from forward tests on Strategy 63 is that high win rate strategies can cancel each other out if traded at varying time series, especially when the differential is large like 5 minutes and 30 minutes. Take profit is reached quickly in these strategies, so this is a rare occurrence, but when it does occur, it serves as an artificial stop loss. Since high win rate strategies are aimed at profitable trades, this scenario represents a defect that needs to be addressed. One way to address it is to use time series’ that are close together so there’s a greater probability that all commands are in the same direction. In other words, instead of using 1 min, 5 min, 30 min and 60 minute, you would use 12 minute, 14 minute, 15 minute, 16 minute and 17 minute like we’re doing with Strategy 67. You can also avoid this issue by trading multiple accounts and/or using multiple instruments.

Before I provide a description of the strategy, screenshots of the strategy builder in NT8, and a download, I want to take a moment to explain the strategy and the indicators used.

This strategy uses NT8’s correlation indicator, which is obtuse, but it works. This is an example of how it looks with the strategy:

![](images/e3f3cb53-67fe-4f28-8bab-7edc711c865d_1820x1725.png)

It is important to include the instrument you are correlating ***with*** as a separate data series in the input section of the strategy builder. **This is why there’s a different strategy for each time series and why you can’t optimize across time series.** I’ll provide the full gallery of tabs below. Hopefully we’ll figure out some better/more creative ways of using the correlation indicator in the future so this constraint is not an issue.

When the default market has a correlation less than Coretop, the strategy makes a short or long order. If the MACD of the default data series is less than the correlated data series, a short is entered and vice versa. The trade is exited when 1) correlation returns to one, 2) take profit is hit, or 3) stop loss is hit. We’re using a take profit of 20, but I found similar win rate results and slightly higher net income when using a take profit of 30.

Here’s a gallery of the strategy description in the NT8 Strategy Builder. If you need help translating, please let me know. The actual strategy starts on the fourth tab. The first three tabs provide the settings, the data series and the inputs that are used within the strategy.

#### Strategy 67 - NT8 Strategy Builder Tabs

![Strategy 67 tabs in NT8 Strategy Builder](images/b9df51d2-686b-4180-b643-477fcdcbf999_1460x1005.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/ba0979f3-b6f1-4384-99bd-78124eaa9184_1854x1516.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/5605cf6f-21ba-4b77-8992-f3be2ab62595_1847x1788.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/5161e276-3f98-484d-a4fb-cfb5ad754871_1829x1764.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/84d70bc6-47d5-4ac7-9e40-df1d5d88dfeb_1820x1725.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/7d065750-b883-41de-bb64-67a043cc158a_1833x1784.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/a73f84c8-8aa7-456e-9cde-efde7b59d83e_1856x1793.png)

![Strategy 67 tabs in NT8 Strategy Builder](images/a6aafd7f-7d67-454f-8a9c-37e5afbf8e4b_1795x1757.png)

*Strategy 67, NT8 Strategy Builder*

These are the actual settings for the Strategy Analyzer, which are included below. **You may want to change from an optimization to a backtest.**

![](images/96f238f8-f2fd-48a1-8e13-d0c3736c8665_1291x1811.png)

*NT8 Settings for Strategy 67*

And, these are the parameters you’ll want to use for the portfolio.

![](images/ee212008-6440-4304-a03a-3839b86aa7d0_930x175.png)

Note: To run this strategy you’ll need to run the strategy with the same time series. The time series on the embedded data series must match the default time series. For example, if you want to run Strategy 67 on a 12 minute NQ chart, you need to run the Strategy67min12 version of Strategy 67 on a 12 minute NQ chart.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

I like Strategy 67. I think it’s a great start. Of course, the biggest challenge is the low trade count, but I think that can be expected from high win rate strategies that exploit extreme or anomalous behavior.

Next Steps:

There are many directions to go with this. Strategy 67 is meant to serve as a jumping off point.

- You can use NQ, RTY or YM as a correlation base.
- You can try other pockets of time or (since opportunities are rare) all pockets of time (1 - 60 min). Perhaps trades will be so rare that this isn’t an issue.
- You can look at varying the correlation minimum.
- You can normalize the data by starting a few hours after the market starts—like 8:00 pm (EST). The period from 6pm to 8pm (EST) is known for creating false signals based on anomalous market data.
- You can increase the take profit to 30.
- You can look at better ways to exit the trade.
- Perhaps there are better correlations in other asset classes?
- You can find another way to confirm the direction of the command (long/short). We haven’t even touched on using the direction of the correlation measure as a measure of divergence/convergence.
- It might also make sense to attach a risk management system based on the correlation threshold. For example, the lower the threshold, the more contracts are used.
- You also have the ability to look at correlations between volume based indicators.
- It might also be fun/easier if we decoupled the long and short commands.
- I’d also like to create a correlation matrix within the strategy to use as the basis for pair selection - an idea given to us by ChatGPT and Bob (thank you).

The hunt continues…fun times ahead.

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 67 for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/strategy67__1kqWoCjwwaOkr_M41zGlpJc1I_WVgM8UX/Strategy67.zip "source: https://drive.google.com/file/d/1kqWoCjwwaOkr_M41zGlpJc1I_WVgM8UX/view?usp=sharing") for Strategy 67 (G-Drive)**

All strategies (Strategy67min12 through Strategy67min17) are included in the download.

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

---

💬 [2 comments](comments.md)
