---
title: 'Automated Trading Strategy #61'
subtitle: Strategy 61 is our most structured yet. It made 222 trades with a profit factor of 3.49 and a net profit of $189K. What’s remarkable about this portfolio is that over 70% of the trades are profitable.
date: '2023-02-02'
updated: '2023-05-31'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-61
slug: automated-trading-strategy-61
post_id: 100137884
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '61'
wordcount: 3026
comments: 0
reactions: 0
description: Strategy 61 is our most structured yet. It made 222 trades with a profit factor of 3.49 and a net profit of $189K. What’s remarkable about this portfolio is that over 70% of the trades are profitable.
cover_image: images/6221ef00-27a6-4ca1-8bcb-6bd922a2edfc_1556x518.png
downloads:
- file: downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/Copy of Strategy 61a.zip
  source: https://drive.google.com/file/d/1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/view?usp=drive_link
- file: downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/Copy of Strategy 61b.zip
  source: https://drive.google.com/file/d/1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/view?usp=drive_link
- file: downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/Copy of Strategy 61d.zip
  source: https://drive.google.com/file/d/1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/view?usp=drive_link
---

# Automated Trading Strategy #61

*Strategy 61 is our most structured yet. It made 222 trades with a profit factor of 3.49 and a net profit of $189K. What’s remarkable about this portfolio is that over 70% of the trades are profitable.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-61) · 2023-02-02 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

### Strategy 61

> “As above, so below.”
>
> -Hermes Trismegistus, The Emerald Tablet of Hermes

Buddhist, Jain and Hindu religions describe the universe as a series of cycles. The Mayans and Greeks had elaborate calendars based on the procession of the equinoxes. I’m currently reading the text *[The Secret Doctrine of the Rosicrucians](https://www.sacred-texts.com/sro/sdr/sdr14.htm)*, by Magus Incognito, [1918]. It teaches that “…that there are Seven Cosmic Principles present and operating throughout the Cosmos, and extending even to its smallest activities.” The concept of cycles and degrees is a common theme in the ancient world. This isn’t hard to believe when you consider the universe is billions of years old, the Earth is four and a half billion years old, and life on Earth is over 3.5 billion years old. All of those years had months, weeks, days and hours leading up to the second that just passed.

Everything happens in cycles of time. Thousands of cycles going through the same cycle. The market is the same way. It moves in fractals. What you observe at higher time frames (1-day chart) will also play out at lower time frames (1-minute chart). You can think of these movements as cycles or processes. Sometimes, depending on the volume, the cycles can become distorted, but they are always present. Automated trading allows us to identify recurring processes and then act on those processes in a calculated and granular way.

Strategy 61 is the most structured automated strategy we’ve ever published to date. It uses the hourly cycles of a day, 23 market hours in total, to identify specific recurring processes. We use the recurring trades found in these time periods to find ways to increase our percentage of profitable trades, a critical factor of success in automated trading strategies due to the propensity for skipped/missed trades when making the transition from historical to live trading.

> “…one of the really tough things is figuring out what questions to ask. Once you figure out the question, then the answer is relatively easy.”
>
> -Elon Musk

I love this quote because it’s an eloquent way of putting the power of cyclical behavior to practical use. Over 400 years ago William Shakespeare used the words, “What’s past is prologue” in the play, *The Tempest*. In the play, the characters suggest that everything that has happened before has set the stage for what will happen in the future. With this in mind, what question can we ask about tomorrow with the knowledge of today? Within the physics of the market’s cyclical behavior, what questions can we ask to get us closer to the holy grail?

Today’s question is: **How do we use the 23, 1-hour time periods in a trading session to predict the performance of a strategy?**

*Note: the goal is to use the strategy as a kind of substrate to define the behavior of the market on it**.** We’re trying to predict the performance of a strategy in a particular market, not price performance. It’s a subtle difference, but it makes our task easier.*

The methodology I’m going to describe to you today may seem like cherry picking (overfitting) at first, and in truth, we won’t know the answer to whether or not it is until we forward-test this strategy for at least 3 months. What we do know is that the “percentage of profitable trades” or “win rate” continues to be the primary success factor for various portfolio strategies we’ve forward-tested over the last five months and that this methodology is a way to directly improve these metrics.

### Pockets of Time

Timing is a critical dimension in trading. We aren’t talking about optimizing hyper-parameters within a particular indicator set, we’re talking about something much stronger in the world of market physics—we’re talking about that which gives the market any value (mass) at all. Time is the god particle of market physics.

In the parlance of financial heavyweights Myron Gordon and John Lintner, the only thing that gives your ‘bird in hand’ any value is the fact that it *could be* worth ‘two in the bush’ tomorrow. Without *tomorrow*, there is no value. This concept is the foundation for every present and future value equation used to price assets, and underlies much of financial decision making.

Strategy 61 takes advantage of the 23 hour daily trading cycle to find reliable pockets or points of entry for each strategy. In this way, Strategy 61 is a process that can be used to transform any strategy. These are the results when we used this process on three of our best strategies from 12/1/2021 to 12/1/2022:

![](images/c32b2d3e-a901-4c29-a3b3-13c0a7bcf4ed_1664x294.png)

We’ve got 222 trades with a profit factor of 3.49 and a net profit of $189K in one year. What’s truly remarkable about this portfolio is the **high win rate**. Over 70% of the trades are profitable. Readers of the [Mudder Report](../../the-mudder-report/README.md) know how important this metric is.

To date, we’ve only used this process on a handful of strategies so we’re looking forward to seeing how high we can boost the win rate as we add additional strategies to the list. **The hope is to find pockets with 100% win rates**. Naturally, some strategies are better at finding these pockets than others and we’re starting to develop a sense for what those strategies are as well.

Now let’s get back to the original question…

#### How do we use the 23, 1-hour time periods in a daily session to predict the performance of a strategy?

It makes sense that certain time periods or ‘pockets of time’ may be more profitable than others for any given strategy and I’ll show you exactly how to find these pockets in a moment. The obvious next question if you’ve been on the hunt with us is: **how do we know these pockets of time will be reliable in the future?**

The best way to do this is by analyzing the 1) win rate, the 2) number of trades in the pocket of time and the 3) total net profit made. You can also use 4) the performance of the strategy across instruments in similar markets, i.e., equity futures, to gauge the ‘strength’ of the pocket. In other words, if the pattern or ‘pocket of time’ holds across instruments in the same asset class, it helps to confirm the reliability of the cycle.

Now that we know which metrics can help to increase the reliability of the ‘pocket of time’ in the future, we need to make sure we’re looking at the right data: garbage in, garbage out. This might send you down a rabbit hole, but the question that really matters is:  **do we find these pockets of time using entry or exit metrics?**

I’ve scoured the Internet for help with this question. Intuitively the answer feels like “**entry”**, but like the chicken and egg debate, there are good arguments to be made on either side.

One of our subscribers best summed up the debate by saying, “Entry is best to start with, but exit is where the biggest improvement is usually available.” Another subscriber noted that entry time appears to be more relevant than exit time because the market *moves* at certain times of day. I would argue that this observation becomes even more relevant the longer the trade stays in the market, and *even **more*** relevant when the bulk of the trades in your strategy exit at the close of the daily session — the last hour of the 23 hour market. *Thank you Ben and Kevin for your input. I truly appreciate the feedback.*

For those that prefer mathematics and probabilities, entries give you your edge. Your exit gives you the ability to maximize entry or capitalize on the edge you’ve found, but your mathematical expectancy is primarily driven by entry. It is entry that determines the maximum favorable excursion (MFE) and the maximum adverse excursion (MAE). A good entry increases the probability that your MAE will be lower and your MFE higher.

What’s the best way to sum this all up? In a nutshell, your probability for making a profitable trade increases by having a keener focus on both entry and exit stats. **But (and this is a huge but),** short term or day traders often have a forced exit at the end of the trading session. This means **entry will always have more impact on overall performance**. Also, like any option with an implied end of day expiration, the closer you move to expiration, the less value theta or time decay has. Since entry always comes before exit, this means **entry will always have more impact on overall performance**. From this perspective, it makes sense to use backtest data **to determine the best time to enter a strategy**. Day of week is also important.

For the past two years, we’ve been using backtest data **to determine the best day of week and time of day to enter a trade**, however, we’ve based this decision on trade exit time. So as much as we can pat ourselves on the back for knowing how to determine the most optimal time for entry, **we were asking the wrong questions about how to find the best time to start the strategy.**

Given what we know today, the only income metrics that make sense for answering this question are based on time of entry, not exit.

Once you answer this question, other questions come to mind. In particular: **can we pinpoint the ‘pocket of time’ throughout the day when we have the highest win rate based on trade entry?**

To answer this question, let’s look at a few charts.

<!-- paywall-break: everything below was behind the subscriber paywall -->

This is the typical cash flow of a strategy throughout the day when looking at performance based on trade exit.

![](images/7e30de1c-6637-47d6-ab80-a444e9d9a9d0_1549x522.png)

As you can see, most of the trades end at the end of the session. This is especially the case for longer dated or higher frequency time periods. We tend to prefer longer dated (30 to 60 minute) time periods because they have more “gravity” in market physics; that is, longer time frames tend to give more reliable signals. So, if you want to increase your win rate at the point of entry, use longer time periods. This is why we’re using a 60 minute chart to determine the best hours throughout the day to make the trade. The next step is see which time of day makes the most winning trades.

![](images/8c131cf5-140d-42c7-ad45-d8ea276725df_1556x518.png)

Here’s a chart with the same information above, but it shows the breakdown of net income based on trade entry rather than exit.

![](images/368b5de9-93e5-4bd7-a78d-abc527f36819_1563x563.png)

The best times for trade entry are circled in red. You can use the win rate associated with each hour (these stats are available within NT8) to determine the best hour among profitable hours. As you can see, 1pm is the best hour because it has the highest win rate, even though 5pm has the highest net profit. In terms of reliability, we’ve learned that win rate is more important than total net profit when it comes to forward-testing.

![](images/4622a983-e6b5-47e3-b352-9c8ef19e7a32_1563x563.png)

You can also narrow this down to day of week.

![](images/0eae06fa-cc8b-43a1-9273-4d036402bd03_1558x522.png)

Clearly, Thursday is the most profitable day of week for this strategy by net profit.

Now, I’m going to tell you a little secret that you can’t do with NT8. It allows you to hone in on the best day of week based on the best hour of day.

If you use Portfolio Architect by Trading Indicators, you can download all trades for a given strategy into a file that can be analyzed based on a number of filters. If you’re savvy with Excel, you can even do this with a pivot table, but I like Portfolio Architect’s dashboard.

These are the filter options.

![](images/f3afdb47-40a7-4b50-ac71-5bbd35005b83_753x319.png)

The best way to use this filter for our purposes is to 1) use NT8 to **find the hour with the highest win rate** (Portfolio Architect does not provide this information); 2) use the filter to select the trades from that hour, and 3) then see where the bulk of those trades land by day of week.

Here’s an example of what the strategy looked like when we first downloaded the file into Portfolio Architect.

![](images/978513ed-e651-4ec4-9f3b-60f15aa16620_1141x928.png)

The we used the win rate from the NT8 strategy analyzer to find the best hour to trade. As a word of caution, you may need to try more than one hour of day around this hour. For example, if the win rate is telling you to look at the 1pm EST hour, you want to filter based on 12pm, 1pm and 2pm to see which one is best. The best one is the one with the highest % of profitable trades. You also want at least 5 trades. The higher the trade count, the better.

Now you can filter for the day with the most profitable day of week, which is Thursday.

![](images/572f42ac-c1cb-4114-a31d-d97a56bba2bf_1139x461.png)

That gets us to the following performance with 81.82% of profitable trades on 11 trades made throughout the year:

![](images/9f404638-d41b-4fcd-ab00-820d42562775_1144x930.png)

The pocket of time is 2pm on Thursdays. What you’ll find is that all equity futures run across this time period have the same high percentage of profitable trades, which boosts income and the ability to scale. Five contracts on five equity instruments scales up from $15K to $375K annually.

Let’s get into the strategy description.

### Strategy 61 Description, Command Structure & Download (C#)

These are the results from Strategy 61. It uses Strategy 1, 9 and 12 to create 61a, 61b and 61d, respectively. Equity instruments includes NQ, MNQ, ES, MES, RTY, M2K, YM, MYM and EMD.

![](images/1415356a-31de-4a05-bd67-f4bd79dfbdea_2044x294.png)

Once you isolate the best time periods to trade, you’ll need to add these parameters to the strategy by placing limitations on the time in which you can enter trades, but not exit. For example, this is the command structure in Nt8’s strategy builder:

![](images/e5697d29-ce08-49f1-9e07-81ff19b97670_827x675.png)

The first line is Strategy 1. The next three lines are the “pocket of time” constraints. Note, the pocket of time constraints in the example are not the same, but the example is set up in the same way. Here’s a gallery for all four tabs in 61a.

![](images/04c872cb-5aaf-4e22-bf3f-d4531f515db7_822x680.png)

![](images/4f2bdf38-de4e-42ef-8030-b207a2826af8_824x673.png)

![](images/6126e087-4071-44ef-b6a1-3f93630f0bef_820x675.png)

![](images/f2041439-2df1-4400-8854-8689b3399d5f_827x675.png)

*Strategy 61a, NT8 Strategy Builder*

You’ll notice that there are no time constraints on “exit”.

61b is based on Strategy 9, and 61d is based on Strategy 12. All three strategy variations are available by download below.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Technical trading is about finding the predictable in the unpredictable. As the saying goes, fundamental analysis tells you what to buy and technical analysis tells you when to buy it. We also know that timing is very important to the way in which a market moves. There are certain times of day when it has more volume and/or volatility than others. There are certain events that happen on the same day every week or month. It is impossible to predict the market, but we can observe the way in which a particular automated strategy responds to that market during certain times of day. If there’s a pattern, we can use this pattern to our advantage.

Imagine your **reason for living was** *to kick a ball into a goal*. Your coach is telling you that your chances of making the goal are 50% higher when you stand in one place than any other place on the field. Would you disregard that information? At the very least, it’s worth a few tests.

Strategy 61 is that test. Instead of looking at the strategy backtest to see how much the strategy made over the year, we’re looking at which time periods within that year were the most profitable.

Future tests include looking at what impact the strategy has on the 1 minute data series? It *is* true that trading a 1 minute chart is trading noise, but there may be certain times of day when this noise is more predictable than others and likewise certain strategies that are more profitable during these times, especially when traded in reverse.

The hunt continues…

Strategy 62 will be published on February 15. We’ve got several strategies in the pipeline including:

- a strategy based on the velocity of price
- our first hedge strategy
- a scalping strategy based on divergence
- a spread strategy based on the divergence between mini and micro contracts

We’ll also continue to develop this strategy.

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 61 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/Copy%20of%20Strategy%2061a.zip "source: https://drive.google.com/file/d/1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/view?usp=drive_link") for Strategy 61a (G-Drive)**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/Copy%20of%20Strategy%2061b.zip "source: https://drive.google.com/file/d/1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/view?usp=drive_link") for Strategy 61b (G-Drive)**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/Copy%20of%20Strategy%2061d.zip "source: https://drive.google.com/file/d/1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/view?usp=drive_link") for Strategy 61d (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

---

**We have no affiliation with any vendor mentioned in this post.**
