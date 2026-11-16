---
title: 'Automated Trading Strategy #66'
subtitle: This strategy has a backtested win rate of 100% and made $304K for the year on 226 trades.
date: '2023-05-04'
updated: '2023-05-05'
url: https://automatedtradingstrategies.substack.com/p/strategy-66
slug: strategy-66
post_id: 94531955
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- trading strategies
- ninjatrader
- automated trading
strategies:
- '66'
wordcount: 1701
comments: 0
reactions: 3
description: This strategy has a backtested win rate of 100% and made $304K for the year on 226 trades.
cover_image: images/63940312-e18a-4105-8f63-d4add3d9030a_1851x1266.png
downloads:
- file: downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx
  source: https://docs.google.com/spreadsheets/d/15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/edit?usp=sharing
- file: downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/Strategy 66.zip
  source: https://drive.google.com/file/d/1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/view?usp=share_link
- file: downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/Strategy 66a.zip
  source: https://drive.google.com/file/d/1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/view?usp=share_link
- file: downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/Strategy 66b.zip
  source: https://drive.google.com/file/d/1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/view?usp=share_link
---

# Automated Trading Strategy #66

*This strategy has a backtested win rate of 100% and made $304K for the year on 226 trades.*

> [Original post](https://automatedtradingstrategies.substack.com/p/strategy-66) · 2023-05-04 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy.

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

---

We are not all equal. To be clear, we should go out of our way to treat each other as equal, but in the end, we are not.

I learned this as a young athlete. My game was tennis. I’d taken a few group classes and I was better at it than the flute (5th chair), so my mother secured a private coach. I excelled and was promoted to the varsity team where I played first doubles and second singles. My head was huge.

One day we played a team from a school of giants—they put you in the mind of Hitler Youth. They were aggressive, mean (we were taught to be overly polite), they yelled at each other (we were taught to keep comments to ourselves), they were cunning, and in the end they beat us. They swept us all. It was galling, but it also helped to understand a truth in life — we are not equal. Some of us have more athleticism; likewise some of us have better brains. And, in the same way that you can train the body, you can train the mind.

One thing that’s helped me is the spiritual theory of knowledge referred to as Samsara. It refers to a cycle of doing the same thing, over and over and over again. It is the mental walk of the unaware. These are the traders that *always* buy high, sell low, and then complain about how the [market’s rigged](../../newsletter/2022-09-08-is-the-market-rigged-for-retail-traders/index.md). The market always tests its price with these traders.

The same wheel the mind is on for every day life is the same wheel your mind is on when you trade. I made the same mistakes for years until I invested the time required to review my trades from an objective perspective.

Remember, the market is an artificial intelligence — it’s incredibly smart, some would say all knowing. While *you’re* looking for a way to hack the market via some AI learning tool, the market’s been learning *human* behavior for decades. Its only job is to find the right price — that’s what it feeds on; that’s what it needs to live and create another bar.

Like a bird of paradise doing a mating dance that has been perfected over thousands of iterations, the market is performing for you.

[▶ YouTube video (rX40mBb8bkU)](https://www.youtube.com/watch?v=rX40mBb8bkU&t=71s)

The flash of yellow you see from the bird in the video above [3:28] is like a trigger — it is meant to excite; likewise, price runs on pretty charts are meant to mesmerize and hypnotize you into a position just long enough to be…well, courted. It only takes a few seconds. The point is, unless you like being stuck (some people find it soothing), you need to recognize when you’re being hypnotized to be a good trader.

A practical way to break the cycle of Samsara in life and trading is to keep a journal that allows you to reflect on your day. It’s an exercise that gives with it the ability to zoom out from your local self, identify your triggers and respond from a state of awareness when it happens again. Examples of market triggers include:

- a push above or below a high or low for the day,
- an increase in the acceleration/velocity of price,
- a push above/below a trend line or level.

Like a bolt of lightning, these are visual triggers meant to invoke a rat brain response. So, today we’re hunting for an indicator that serves as a contrarian marker for **visual triggers**.

**Key Takeaway:** Your goal is to figure out a way to do the opposite of what may *feel* right to your monkey brain. It might be your natural inclination to get in at the top of a price movement or bar — recognize that as a weakness; then take steps to do something different before it happens again. Automating your strategy can also help, which is what we’ll be doing with Strategy 66.

### Strategy 66 Description, Command Structure & Download (C#)

With Strategy 66, we’re testing another methodology to boost the win rate. These are the backtest results for Strategy 66, 66a, and 66b over the time period: April 1, 2022 to April 1, 2023 for 7 futures contracts:

![](images/b6f77268-5ac1-4616-848b-29ea1db832e4_2051x262.png)

The strategy has a win rate of 100%. It also made $304K for the year, $107K of which came from one NQ contract.

You’ll notice the inclusion of HG (copper), MHG (micro copper) and SI (silver). These instruments tested well in the forward test so we’ll be using them more in the future. By using slight variations in the same strategy, along with seven different instruments from micros, metals and equity futures, we’re also able to diversify the portfolio in a way that should improve forward results.

Now let’s get into how you can create this strategy for yourself.

Before I provide a description of the strategy, screenshots of the strategy builder in NT8, and a download, I want to take a moment to explain the strategy and the indicators we used.

<!-- paywall-break: everything below was behind the subscriber paywall -->

For the last three strategies we’ve used time period as a way to artificially boost profit factor and win rate. With Strategy 66, I wanted to continue the quest for a higher win rate, but with the use of extremes. Like time period, indicator extremes should resist the influence of alpha decay and over-fitting.

For Strategy 66 we’re using R squared as a contrarian marker for **visual triggers**. I know most traders use R squared as a linear regression method to help determine the strength of trends. I like to use it as a way to note when there’s an unsupported or artificial, **short-term** price run. Order flow and price/indicator divergence are the best ways to find *long-term*, unsupported or artificial price runs.

We’re also using a double stochastic based on the MACD data series to tell which way the price will go after the run up/down.

From a chart perspective, the strategy triggers a buy order when R squared is above .97 and the double stochastic of the MACD crosses above 3. The strategy triggers a sell order when R squared is above .97 and the double stochastic (MACD data series) crosses below 97. Here’s an example of what a rare trade for this strategy looks like:

![](images/7555ac6d-649d-43d1-b83b-da208d42f703_1396x1383.png)

This is an example of a buy order based on an R squared greater than .97 and a double stochastic (MACD) that crossed above 3. The first segment is price, the second segment is MACD, the third segment is double stochastic (MACD data series), and the fourth segment is R squared.

Here’s a gallery of the strategy description in the NT8 Strategy Builder. If you need help translating, please let me know. The actual strategy starts on the fourth tab. The first three tabs provide the settings, the data series and the inputs that are used within the strategy.

#### Strategy 66 - NT8 Strategy Builder Tabs

![Strategy 66 tabs in NT8 Strategy Builder](images/63940312-e18a-4105-8f63-d4add3d9030a_1851x1266.png)

![Strategy 66 tabs in NT8 Strategy Builder](images/648234f1-24f1-4f30-8835-aa885b45b38e_1836x1234.png)

![Strategy 66 tabs in NT8 Strategy Builder](images/ac03750f-ed58-4083-be88-7b13c8fa669c_1840x1340.png)

![Strategy 66 tabs in NT8 Strategy Builder](images/ca41025d-7766-4040-ae46-174891ea6846_1862x1242.png)

![Strategy 66 tabs in NT8 Strategy Builder](images/c204b4e2-2cb2-44d7-95f0-d8a40678ea3d_1844x1256.png)

*Strategy 66, NT8 Strategy Builder*

#### Strategy 66a - NT8 Strategy Builder Tabs

For Strategy 66a, instead of using a volume based data series we’re going to use the default data series.

![Strategy 66a, NT8 Strategy Builder Tabs](images/d82342b9-8b66-4ca3-b4df-1fd68fda138b_1851x1266.png)

![Strategy 66a, NT8 Strategy Builder Tabs](images/33be6a49-cc8a-4fad-bb3c-1449873b477d_1860x1256.png)

![Strategy 66a, NT8 Strategy Builder Tabs](images/a41d3335-444f-4674-b646-c242f0b6cbe4_1840x1340.png)

![Strategy 66a, NT8 Strategy Builder Tabs](images/263b1d2a-d2dc-41cd-9fe1-ef7c797ed807_1857x1264.png)

![Strategy 66a, NT8 Strategy Builder Tabs](images/fcc0bce0-6662-4f23-8bad-10b635df5eca_1844x1256.png)

*Strategy 66a, NT8 Strategy Builder*

#### Strategy 66b - NT8 Strategy Builder Tabs

For Strategy 66b, we added an “Exit Short” and “Exit Long” command to both sides of the command.

![Strategy 66b, NT8 Strategy Builder](images/6f0b15ea-a7f0-4a5a-9760-b498acd11a8a_1851x1266.png)

![Strategy 66b, NT8 Strategy Builder](images/59098ded-bc9c-49d1-8fa8-95fda652246a_1860x1256.png)

![Strategy 66b, NT8 Strategy Builder](images/fa629b02-3c6e-4888-9508-d006a6299cec_1840x1340.png)

![Strategy 66b, NT8 Strategy Builder](images/7699d4d6-c861-4d86-9d5c-b8dfacd71818_1857x1264.png)

![Strategy 66b, NT8 Strategy Builder](images/eb967469-5f2e-4b36-ae28-c8370080a2ca_1844x1256.png)

![Strategy 66b, NT8 Strategy Builder](images/d645c0ec-f534-4db8-aa48-984c321fa178_1857x1257.png)

![Strategy 66b, NT8 Strategy Builder](images/e3bbd0b0-d476-4adb-bb0c-42c73ead5821_1859x1263.png)

*Strategy 66b, NT8 Strategy Builder*

Note that for all three strategies, the period used for both DS and R squared is 9.

These are the actual settings for the Strategy Analyzer, which are included below. **You may want to change from an optimization to a backtest.**

![](images/b576351f-10e4-45a3-91f8-816cbd1fa976_710x2162.png)

![](images/8ee39812-8cb3-4c79-9633-eedab213ab8a_741x2165.png)

*NT8 Settings for Strategy 66*

And, [these](../../../downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy%2066%20Parameters_revised.xlsx "source: https://docs.google.com/spreadsheets/d/15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/edit?usp=sharing") are the parameters you’ll want to use for the portfolio. The first number in the parameters column is the value you’ll want to run the strategy on in minutes.

[Strategy 66, 66a and 66b Parameters](../../../downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy%2066%20Parameters_revised.xlsx "source: https://docs.google.com/spreadsheets/d/15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/edit?usp=sharing")

Like strategies that focus on certain time periods, running this strategy can be tedious. Over the next 3 months, we’ll be working on ways to add certain features to make the process easier, i.e., the ability to select time period, day of week and indicator parameters to all strategies.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

I like Strategy 66. It takes a high performing strategy and boosts its win rate—not with a loose stop loss and a tight take profit or by focusing on the time periods with the highest win rate; but for the first time, we’ve boosted the win rate by focusing on indicator extremes.

Of course the primary concern is that focusing on indicator parameters will lead to over-fitting, which lowers backtest accuracy, however, it’s important to note that we’re not optimizing the parameter, we’re optimizing the time series based on indicator parameter extremes. Only time will tell if this selection methodology holds up in the forward test.

The hunt continues…

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 66 for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/Strategy%2066.zip "source: https://drive.google.com/file/d/1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/view?usp=share_link") for Strategy 66 (G-Drive)**

## **Click [Here](../../../downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/Strategy%2066a.zip "source: https://drive.google.com/file/d/1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/view?usp=share_link") for Strategy 66a (G-Drive)**

## **Click [Here](../../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/Strategy%2066b.zip "source: https://drive.google.com/file/d/1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/view?usp=share_link") for Strategy 66b (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.
