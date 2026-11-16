---
title: 'Automated Trading Strategy #73: The 2024 Election Year Strategy'
subtitle: Strategy 73 made $1M over a 15-month backtest period, had a 99.15% win rate and a profit factor of 99 in the 2019-2020 election cycle. Can the same strategy yield similar results today?
date: '2023-10-02'
updated: '2024-07-04'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-73-the
slug: automated-trading-strategy-73-the
post_id: 137542189
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- trading futures
- trading strategies
- ninjatrader
- election
- automated trading
strategies:
- '73'
wordcount: 1781
comments: 0
reactions: 1
description: Strategy 73 made $1M, had a 99.15% win rate and a profit factor of 99 in the 2019-2020 election cycle. Can the same strategy yield similar results today?
cover_image: images/photo-1656831776977-999b852c6974-7679a94dab.jpg
downloads:
- file: downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/ATS_Stocks_73_Martingale.xlsx
  source: https://docs.google.com/spreadsheets/d/1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/edit?usp=sharing
- file: downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx
  source: https://docs.google.com/spreadsheets/d/1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/edit?usp=sharing
- file: downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/Strategy73.zip
  source: https://drive.google.com/file/d/1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/view?usp=sharing
- file: downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/Strategy 73 v 3.zip
  source: https://drive.google.com/file/d/1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/view?usp=sharing926029220&rtpof=true&sd=true
---

# Automated Trading Strategy #73: The 2024 Election Year Strategy

*Strategy 73 made $1M over a 15-month backtest period, had a 99.15% win rate and a profit factor of 99 in the 2019-2020 election cycle. Can the same strategy yield similar results today?*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-73-the) · 2023-10-02 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data, so these results are purely hypothetical. There are no guarantees that this performance will continue in the future. Trading futures is **extremely risky**. If you trade futures live, be prepared to **lose your entire account**. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, my goal is to find the holy grail of automated trade strategy. We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart and links to all strategies.

---

Strategy 73 is a blend of fundamental and technical analysis. Instead of indicators, Strategy 73 is based on event studies from the NDX (NASDAQ-100 Index). In the same way that ancient people were able to use lunar and solar calendars to forecast seasonal events/cycles, we can use cyclical (weekly, monthly, annual) cash flow trends to our advantage. So instead of looking for the trend, we’re looking for the event or cycle that caused the trend. In particular, we’re looking for **overlapping events/cycles that cause a reliable trend for the time period:** ***October 2, 2023 through December 31, 2024.***

What trend event should we use?

There is no more reliable event than the US election cycle to boost the four levers of spending (consumer spending, government spending, business investment spending, and net exports). It is a four year cycle that tracks power; from post-, to mid-, to pre- until the big year of spending emerges in the actual election year. 2024 is one of those years.

Stock market researcher Yale Hirsch, publisher of the popular *Stock Trader’s Almanac (f.* 1967), introduced a similar theory. In addition to the “Santa Claus Rally” in December (self-explanatory) and the “Best Six Months” hypothesis, which suggested that stocks tend to under-perform in the summer months, Hirsch also proposed that government tends to do more spending in years three and four of the first term as a way to secure a second term. And, what about all the spending by those trying to *become* president. What about all the down ballot initiatives? One of the most powerful positions in the world is at stake—naturally there’s going to be a lot of spending (both above and below board) to grab and/or keep it.

So Strategy 73 is our election year strategy. It is based on multiple cycles and trends found throughout the election cycle. Had we run Strategy 73 in the last election cycle (October 1, 2019 to December 31, 2020) the backtest shows the following performance:

![](images/1538c831-28e2-4e4b-9bb9-b6d48c41b37a_2976x609.png)

These results are based on a **daily** chart and run on a basket of equity futures, so you’ll need to pay overnight margin. As you can see, there is no drawdown, however, the intraday drawdown (MAE) is as much as $81,763. That said, the strategy has a 99.15% win rate and net profit of ~$1 million over the given time period.

The results above are what I like to refer to as *The Martingale*: (unlimited stop loss/limited take profit). It’s a nice, high probability payoff, but you have to have deep pockets. The results below are what I like to refer to as The Natural, which is a limited stop loss and a limited take profit:

![](images/5dab77f1-9a74-4637-a77c-16c433a7622f_2967x594.png)

Net profit is lower at $826K, and profit factor is much lower at 2.61 on 240 trades, but the Avg MAE is much lower as well, which equates to lower risk.

Here’s the backtest for stocks in the NASDAQ-100 Index using two risk management settings on 100 shares of each stock:

- The Martingale (unlimited stop loss/$1K take profit): click [here](../../../downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/ATS_Stocks_73_Martingale.xlsx "source: https://docs.google.com/spreadsheets/d/1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/edit?usp=sharing") for results

  - Net income: $916K
  - Profit Factor: 8.26
  - Trades: 1091
  - Avg. % Profitable: 94%
- The Natural ($5K stop loss/$5K take profit): click [here](../../../downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The%20Natural.xlsx "source: https://docs.google.com/spreadsheets/d/1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/edit?usp=sharing") for results

  - Net income: $1M
  - Profit Factor: 3.10
  - Trades: 424
  - Avg. % Profitable: 75%

Clearly, this is a profitable strategy to use on equities, even if you can’t afford the Martingale.

Strategy 73 applies this same strategy to the time period October 2, 2023 to December 31, 2024 (the end of the 2024 election cycle). If historical trends serve us well, we should see a similar performance for the coming election cycle.

### Strategy 73 Description, Command Structure & Download (C#)

Strategy 73 has a very simple command structure because it is based on daily, weekly, monthly, and annual cycles in the economy rather than statistical indicators. Specifically, we’re looking to take advantage of overlapping cycles to improve probabilities.

Before getting into the details of when to place trades, this is an overview of the results from the event/cycle study:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- In an election cycle, July and August have the highest return.
- In an election cycle, Tuesday has the highest return.
- In an election cycle, October has the lowest return.
- In an election cycle, Friday has the lowest return.
- In a post election cycle, October has the highest return.
- In a post election cycle, Friday has the highest return (by far).
- In a post election cycle, September has the lowest return.
- **In a midterm election cycle, August has the highest return.**
- **In a midterm election cycle, March has the lowest return.**
- **In a midterm election cycle, Thursday and Friday have the lowest return.**
- In a pre-election cycle, October has the highest return (by far).
- In a pre-election cycle, Thursday has the highest return.
- **In even years, Tuesday has the highest return.**
- **In even years, August has the highest return.**
- In the even years, the worst performing month is October.
- In even years, the NDX is almost always down in the month of October.
- In the even years, the worst performing day of week is Thursday and Friday.
- In odd years, Friday has the highest return.
- In odd years, October has the highest return (by far).
- In odd years, the worst performing month is August and September.
- In odd years, the worst performing day is Monday.

If we condense this down into some actionable commands, we get the following:

- October 1, 2023 is an odd year in a pre-election cycle. In odd years, Fridays in October have the highest return historically. October is also the highest return in pre-election cycles, however, Thursdays have the highest return.

  - **Action: Go long for the entire month of October 2023 with 3 contracts on Thursday, and 5 contracts on Friday.**  **In November and December, only trade on Thursdays and Fridays.**
- January 2024 is the beginning of the election year *and* an even year, so in addition to 2024 being the highest returning year in the election cycle, we can also take advantage of certain monthly and day of week trends as well.
- In an election cycle, July and August have the highest return, Tuesday has the highest return, October has the lowest return, and Friday has the lowest return.

  - **Action: Starting January 1, 2024, go long every day with 1 contract and 2 contracts on Tuesday. Starting in July, and continuing through the month of August, trade every day with 3 contracts, and 5 contracts on Tuesday. In November, go long with 2 contracts every day, and 3 contracts on Tuesday until the end of the year.**

### Strategy 73 NT8 Strategy Builder

In the strategy development process, it’s important to verify the information to make sure it aligns with what you’re asking for. While this strategy is simple in its application, it initially failed several verification tests. As a result, what you see referenced in the code may not match the command.

There are several things we had to do to fix alignment issues:

1. **Ensure the day of weeks match up.** What we found is that when trying to get Thursday and Friday, we had to use Wednesday and Thursday. For Tuesday, we had to use Monday in the Strategy Builder. In other words, we had to program the prior day in order to get the actual day we wanted in the trade data.
2. **Use the best trading hours template**. There are many different types of trading hour templates that you can use. Use the one that works best for your strategy. Strategy 73 uses **US Equities ETH**.
3. **Use the right backtest period.** The backtest above is based on 2019/2020 data. So, in order to recreate the **backtest** results you’ll need to use Daily Data based on the time period: **October 1, 2019 - December 31, 2020**. The actual strategy that we’ll be running in the forward test covers the time period: **October 1, 2023 - December 31, 2024.** The strategy builder tabs below are for the backtested period. The tabs for the forward test strategy are the same, but the dates are adjusted from 2019 to 2023 and from 2020 to 2024.
4. **Use the right frequency.** The data series used for all backtests is the **daily chart**. You can also use a minute based chart to enforce daily end of day close.

The best way to show how to recreate this strategy is with the actual tabs from the Strategy Builder. Each tab creates the actions listed above.

**NT8 Strategy Builder Tabs 1 - 9:**

![](images/ef50eee1-c299-4e23-a50e-6d3e76547597_1838x1230.png)

![](images/495ae236-1425-49c8-b46c-d678b5fc3342_1858x1212.png)

![](images/053a8a8a-6134-484f-a327-6746f743d8a3_1856x1226.png)

![](images/2596b233-b96c-4572-b1c9-47cce7a9ca78_1845x1212.png)

![](images/3c9309b3-6bfc-4b75-a2bc-5952347c7ea6_1840x1248.png)

![](images/236090f3-bfec-46eb-a737-7e795b75e8c7_1856x1226.png)

![](images/dcae7b4e-223b-479f-8e98-4d529868aff9_1833x1224.png)

![](images/41a3ac5e-cd2d-4cf2-85fc-15cc3462f16a_1827x1219.png)

![](images/446f8ce4-5f3e-4144-ab12-2912220a9368_1849x1233.png)

*Strategy 73*

**NT8 Strategy Builder Tabs 10-13:**

![](images/86d72ef6-1b19-4e27-8e08-e680447f2f45_1863x1219.png)

![](images/ee42bf63-a4de-41bb-85d7-784c9134464e_1831x1239.png)

![](images/a8e56578-d9bc-4408-bce2-1db762f97c9a_1865x1221.png)

![](images/ee53c87d-5783-4803-b3e1-58539da76f59_1865x1235.png)

*Strategy 73 Tabs 10-13*

---

I’ve already added Strategy 73 to the forward test. It certainly bodes well that August and September are **the worst performing months** according to the event analysis and, according to [Barrons](https://www.barrons.com/articles/things-to-know-today-3333c885), the last two months were the worst performing two-month period since the same period last year. If the event studies are pointing us in the right direction, the market should be on the rebound for October.

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

## **Download Strategy 73 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/Strategy73.zip "source: https://drive.google.com/file/d/1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/view?usp=sharing") for Backtest (2019 to 2020 and) and Forward test (2023 to 2024).**

Note: there are two different strategies. Be sure to use the right strategy when running. Use Strategy 73_2019to2020 for the backtest and Strategy 73_2023to2024 for the forward test.

### Click [Here](../../../downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/Strategy%2073%20v%203.zip "source: https://drive.google.com/file/d/1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/view?usp=sharing926029220&rtpof=true&sd=true") For Strategy 73v3 (for an explanation of this updated strategy, click [here](../../ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md).)

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---
