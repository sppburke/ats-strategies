---
title: 'Automated Trading Strategy #74: Hunting The Immortal Goose'
subtitle: The Goal Is To Never Reach 100 Strategies
date: '2023-10-17'
updated: '2023-10-17'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-74-hunting
slug: automated-trading-strategy-74-hunting
post_id: 137951149
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- simulation
- golden goose
- automated trading
strategies:
- '74'
wordcount: 1762
comments: 0
reactions: 2
description: The Goal Is To Never Reach 100 Strategies
cover_image: images/fa6ca631-8b3e-4c07-9f78-6fe133724335_3000x2133.jpg
downloads:
- file: downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/Strategy74.zip
  source: https://drive.google.com/file/d/1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/view?usp=sharing
---

# Automated Trading Strategy #74: Hunting The Immortal Goose

*The Goal Is To Never Reach 100 Strategies*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-74-hunting) · 2023-10-17 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

### The Immortal Goose With The Golden Eggs

> > “There's no such thing as the goose that lays the golden egg forever.”
> >
> > -Jim Simons

This quote by Jim Simons plagues me. Just thinking about it feels like an act of betrayal to the cause, but we have to ask: Is Jim Simons right? Is the notion of an immortal goose that lays gold eggs ridiculous? One day I think the answer is yes, and the next day no.

It’s important to note that Simons ***is not denying the existence*** of the goose, he’s just saying it’s mortal, which is fair. We are constantly reminded of the mortality of the goose, but does that mean immortality can never be found?

As I’ve said before, I will be ending the strategy development portion of this experiment at 100 strategies, but my true goal is **to never reach 100 strategies**. If I do, in a strange way, it will be a kind of technical knockout. An admission that there is no magical unicorn; that there is no immortal goose.

The good news is that second prize can still make you millions. So those without a personal stake in the matter might find this quest amusing, but to those of us on the hunt it’s the difference between a technical knockout and the undisputed bragging rights of a champion. Can the market be conquered or not?

![](images/fa6ca631-8b3e-4c07-9f78-6fe133724335_3000x2133.jpg)

*Heavyweight champion Muhammad Ali stands over fallen challenger Sonny Liston. The bout lasted only one minute into the first round.*

I intend to give it my best shot. Today, I pledge to use the next 12 months to find the holy grail, the true holy grail. I’ll be happy to turn my attention towards the development of some million dollar stars if I don’t find this elusive creature by then, but in the interim let’s shoot for the billion dollar moon.

> “*There are a million ways to make money in the markets. The irony is that they are all very difficult to find.*”
>
> -Jack Schwager

I’ve been asked to create many different types of strategies. Each one is its own little holy grail for the person making the request. Personally, I’m looking for a simple scalping strategy that works religiously at least once a week.

The holy grail can be defined in any way you like, but one thing we all agree on is that it is highly profitable. Some may even say it is ***always*** profitable.

For almost three years now I’ve defined the holy grail of trade strategy to be the following (based on annual performance):

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily loss is -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

*Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.*

I’d like to update the holy grail definition to the following:

- 90%+ win rate
- Ratio of Average MFE (Max Favorable Excursion) to Average MAE (Max Adverse Excursion) greater than or equal to 2

That’s it. It is deceptively simple and highly inclusive of all attributes without being elusive. It also takes the limitations of the simulation in mind.

![Matrix movie still](images/photo-1526374965328-7f61d4dc18c5-96105ca115.jpg)

*Photo by [Markus Spiske](https://unsplash.com/@markusspiske) on [Unsplash](https://unsplash.com)*

Now that we’ve reached a certain level of performance we need to turn our attention to the needs of the simulation. Based on my research, unless you have the ability to create your own simulator, you have to learn how to think like the one you’ve got to get the best output. We have to meet the simulator where *it* is. I had thought this effort would begin and end with changing the data series from range to minutes, but there’s much more. There’s the simulation and then there’s what really happened. At the end of the day, however, price is price. It isn’t that the historical data is wrong (though we’re about to study the effect of using filtered vs unfiltered data), but the simulation ***can*** process it in the wrong way/sequence.

So you can use the simulation to define the hunt for you. Rather than creating code for the Matrix, we can study the output of the simulation to define the pattern. Admittedly, it’s a bit of a rabbit hole, but instead of looking for the woman in the red dress, we’re looking for the trend reversal and then seeing what color dress the woman had on at that time. In this way, it’s a different hunt altogether. We’re not really hunting at all, we’re singing opera to cows to get the best milk. I’ll give you an example of what I mean by this with Strategy 74.

### Strategy 74 Description, Command Structure & Download (C#)

Strategy 74 builds on the idea of finding **strong** signals. A strong signal is defined as one that has a high rate of profitability across instruments. Strategy 74 has a portfolio profit factor of ~9.24 on equity futures and is profitable ~78% of the time. It uses no stop loss or take profit, but has an average unweighted drawdown of only $610 for the year.

Strategy 74 is based on a breakout strategy from Mark Minervini, winner of the U.S. Investing Championship for three years in a row. His process is as follows:

<!-- paywall-break: everything below was behind the subscriber paywall -->

1. Define a trend
2. Get in on a clean entry signal
3. Look for an exit that allows you to participate in the trend

In other words, we want to focus on big wins and small losses. Here’s a screenshot of Strategy 74’s performance across a basket of equity futures:

![](images/dd924c12-1986-492e-9226-eaed09ed7de4_3019x569.png)

The trade count is small (120), but the avg MAE to MFE ratio is well over 2. Each instrument is based on trading one contract, but based on the MAE we could trade 5 contracts without greatly increasing exposure.

##### Why the low trade count?

This strategy uses a longer time series to define a possible trend reversal and a shorter time series to confirm. I believe this combination creates strong signals, but they are also rare.

In particular, it uses the Doji candlestick pattern at the 9999 tick frequency to define a possible reversal, and a 1111 tick frequency to look for a confirmation. This is the command structure:

**Enter Long:**

- Doji Candlestick Pattern (9999 tick) AND
- Bullish Engulfing Candlestick Pattern (1111 tick)

**Enter Long:**

- Doji Candlestick Pattern (9999 tick) AND
- Three White Soldiers Candlestick Pattern (1111 tick)

**Enter Short**

- Doji Candlestick Pattern (9999 tick) AND
- Bearish Engulfing Candlestick Pattern (1111 tick)

**Enter Short**

- Doji Candlestick Pattern (9999 tick) AND
- Three Black Crows Candlestick Pattern (1111 tick)

  - There are no other inputs.
  - No stop loss or take profit.
  - Trendstregnth is 4 on all patterns.

Due to the strength of this strategy, I think it will likely perform well across instruments. If that’s something you want to do, you’ll need to change the embedded data series from NQ to whatever instrument you plan on using.

Here’s a gallery of screenshots from the NT8 strategy builder:

![](images/a66e5507-6a5d-4f21-b759-08daaa1523df_1849x1224.png)

![](images/0ddf6f5d-8635-4b2a-8252-15c1a9657883_1842x1230.png)

![](images/97bdcc2a-f49a-4a7c-acc2-a4b682be9ee3_1543x1239.png)

![](images/5bb3f135-5420-4abb-b9b3-c9a2ef971484_1838x1233.png)

![](images/92c80be9-7585-413a-9c23-8f0be2236a5f_1854x1233.png)

![](images/ed307e06-7e37-42ae-b307-016323190112_1840x1251.png)

*Strategy 75 NT8 Strategy Builder Tabs*

##### Aligning With The Simulation

It is very important to note that these commands are based on the visual signals provided by the NT8 simulation. In other words, **I did not use the definition of a candlestick pattern to identify the pattern**. I did not *even* use NT8s (programmers) definition to identify the pattern, which I’ve found to be wrong at times. Instead, I followed the advice of NT8’s Emily and used the simulation itself to identify and define the pattern. I then used that visual definition to look for trade opportunities. This is a very different approach that I believe will lead to greater backtest accuracy. As a non-coder, I can’t trust that the simulation understands what I’m asking for, but I can align *its* classification to my hunt. Again, we’re singing opera to cows.

So this is the first strategy that was created by looking at the simulation output first. Instead of automating a trade set up, I’m using the simulation to tell me where the set up is. The hope is that by doing this, the backtest will be more aligned with the simulation, which should greatly improve backtest accuracy.

I will continue to look for opportunities as shown to us by the simulation, but we also need to do a deep dive into the data going into the simulation. Perhaps the issue isn’t the simulation, but the information going into the simulation.

##### Data: Garbage In, Garbage Out

One thing that all successful quant funds seem to have is a team dedicated to cleaning data. I think it’s time to do a deep dive into the accuracy of the historical data that we use (Ninjatrader historical data pulled from NT8s servers) and its impact on the forward test.

This is where I could use your help.

The current plan is to look at three different data providers:

1. Ninjatrader historical data,
2. Kinetick and
3. Tick Data, LLC.

Ninjatrader’s historical data is non-continuous (from contract to contract) unless you have MergeBackData checked. Kinetick offers unfiltered continuous data, and Tick Data, LLC provides filtered data with the use of validation algorithms.

We’ll run backtests on our top five strategies and then compare the backtest to a forward test over a 3 to 6 month period. I would hope the differences are small, however, if one data provider performs better than the other, it could lead to a new data provider at the very least and possibly a more extensive review of data providers, especially those providing validation services.

Please let me know if you have any suggestions about the best way to conduct this test. What are your thoughts on the data providers suggested? Is there anything in particular that I should be looking for?

The hunt continues…

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

### Download Strategy 74 for NinjaTrader 8 (C#):

### Click [Here](../../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/Strategy74.zip "source: https://drive.google.com/file/d/1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/view?usp=sharing") (G-Drive)

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
