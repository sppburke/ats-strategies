---
title: The Presidential Election Cycle Strategy Is Up $1.7M
subtitle: Plus an analysis of which risk management systems work best for trending vs ranging markets.
date: '2024-07-04'
updated: '2024-07-06'
url: https://automatedtradingstrategies.substack.com/p/the-presidential-election-cycle-strategy
slug: the-presidential-election-cycle-strategy
post_id: 146206308
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- election
wordcount: 1688
comments: 0
reactions: 2
description: Plus an analysis of which risk management systems work best for trending vs ranging markets.
cover_image: images/bff89967-1fe8-48e3-939d-3b0410a4432d_1024x1024.webp
downloads:
- file: downloads/gsheet/strategy73v3-trades__1-omK3Hl3TYEyH5GW274RI-F-qnWy54y2/Strategy73v3_Trades.xlsx
  source: https://docs.google.com/spreadsheets/d/1-omK3Hl3TYEyH5GW274RI-F-qnWy54y2/edit?usp=sharing&ouid=105369257125926029220&rtpof=true&sd=true
- file: downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/Strategy73.zip
  source: https://drive.google.com/file/d/1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/view?usp=sharing
- file: downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/Strategy 73 v 3.zip
  source: https://drive.google.com/file/d/1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/view?usp=sharing926029220&rtpof=true&sd=true
---

# The Presidential Election Cycle Strategy Is Up $1.7M

*Plus an analysis of which risk management systems work best for trending vs ranging markets.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-presidential-election-cycle-strategy) · 2024-07-04 · ATS Research · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use risk capital to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future (good or bad)—that’s what makes the hunt for the holy grail so difficult. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions.

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

#### Strategy 73: Election Day Strategy Update

![](images/bff89967-1fe8-48e3-939d-3b0410a4432d_1024x1024.webp)

This is a quick update on [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md), the Presidential Election Year Strategy originally published in October of 2023. It is based on research by Yale Hirsch, publisher of the popular *Stock Trader’s Almanac (f.* 1967).

In addition to the “Santa Claus Rally” in December and the “Best Six Months” hypothesis, which suggests that stocks tend to under-perform in the summer months, Hirsch also found that campaign spending tends to increase in the first term to secure a second term. I imagine it’s even worse when that first term President has dementia. No doubt, there ***will be*** a lot of spending over the next five months. You can read more about the actual patterns found in the election cycle in the [original post](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md), but in general, here’s an overview of election spending from 1990 to 2022:

![](images/7ed57e7d-1932-4024-80b1-9a4aacf60e64_1495x888.png)

*[Total Cost of Election (1990-2022)](https://www.opensecrets.org/elections-overview/cost-of-election)*

It’s worth noting that during the [2020](https://usafacts.org/articles/tracking-2024-election-contributions-and-spending/) election cycle, campaigns raised over ~**$9.0 billion** between January 2019 and April 2020.

Fast-forward to the current election cycle. Between January 2023 and April 2024, US political campaigns collected ~**$8.6 billion**, so we’re on pace with 2020 even though spending in 2020 was considerably higher than it was in years past. And, as you will see in a moment, Strategy 73 has already surpassed its own *full year* performance for 2020, so the party’s just getting started.

### **The Martingale vs. The Natural: Which Risk Management System Is Best For Strategy 73?**

Strategy 73 is one of a few strategies I’ve published that is run on a daily chart. Consequently, it is also one of the riskiest. Needless to the say, the risk management system chosen for this strategy must be tailored to its unique cash flows.

Since Strategy 73 was created to take advantage of trending market cycles, **we’re in need of a risk management system that takes advantage of trending markets.** By doing so, we can take a strategy like Strategy 73, that would have made $88K on a buy and hold strategy, and make $1.7M over the same time period.

<!-- paywall-break: everything below was behind the subscriber paywall -->

I like to refer to all risk management strategies that have a tight take profit and an unlimited stop loss as “The Martingale”. This is a high win rate (HWR) risk management strategy with a high probability payoff, but like all Martingale strategies, you have to have deep pockets to make it work, especially on multiple contracts. It also tends to work better on highly volatile contracts.

An alternative to the Martingale is ‘The Natural’, which is the opposite of the Martingale. Instead of an unlimited stop loss and a limited take profit, it has a limited stop loss and an unlimited take profit.

To be clear, Strategy 73 is the actual election day strategy. It’s telling you when to buy throughout the year and is based on historical patterns found in the presidential election cycle. The *Martingale* and The *Natural* are two names I’ve given to risk management conditions that can be placed on the strategy to maximize profit and reduce risk. They both have advantages and disadvantages, particularly with regard to changing market regimes and I want to make a point about those advantages by looking at the impact that each has on Strategy 73. Here’s a graph of hypothetical returns:

![](images/f59ec31f-73e4-4adc-865d-11defa19bdbe_2260x1197.png)

The Martingale (Red) shows a more volatile performance with higher peaks, but deep drawdowns. It is characterized by many small wins and few very large losses. Needless to say, it performs better in ranging markets and can suffer significant losses when a trend emerges.

The Natural (Green) shows a more consistent trend upward. This is especially the case in trending markets. It has smaller drawdowns, and may under-perform The Martingale in ranging markets, but over time it will likely perform better.

Boiled down: The Martingale strategy can lead to frequent small profits and all its psychological benefits (high win rate, high profit factor), but carries with it the burden of large losses, while The Natural strategy offers *controlled* risk *and* the potential for large gains, but requires the ability to psychologically *handle* frequent small losses and identify strong trends. **The holy grail of automated trading strategy would no doubt use a combination of both**: **Martingale for ranging markets and The Natural for trending.**

With this in mind, and knowing that Strategy 73 is about capturing trends in the election year cycle, I’m expecting the Natural to be the best performing risk management strategy for Strategy 73. Let’s see what happened.

The following is the performance of Strategy 73 over the period October 2023 to June 2024:

***Data Series: Daily Series - NQ ONLY***

The Martingale (unlimited stop loss/1000 tick take profit):

- Net income: $120K
- Profit Factor: 28.15
- Trades: 14
- Avg. % Profitable: 92%
- Drawdown: $5K
- Avg MAE: $15K
- Avg time in market: 12
- Longest Flat Period: 74 days

The Martingale (unlimited stop loss/$1K take profit(200 tick)):

- Net income: $102K
- Profit Factor: 99
- Trades: 47
- Avg. % Profitable: 100%
- Drawdown: $0
- Avg MAE: $6K
- Avg time in market: 2.39
- Longest Flat Period: 74 days

The Natural (1000 tick stop loss/unlimited take profit):

- Net income: $487K
- Profit Factor: 20.49
- Trades: 4
- Avg. % Profitable: 25%
- Drawdown: $25K
- Avg MAE: $7K
- Avg time in market: 68 days
- Longest Flat Period: 1440 min

The Natural ($1K (200 tick) stop loss/unlimited take profit):

- Net income: $485K
- Profit Factor: 18.97
- Trades: 14
- Avg. % Profitable: 7%
- Drawdown: $27K
- Avg MAE: $2K
- Avg time in market: 18 days
- Longest Flat Period: 3 days

Not surprisingly, Strategy 73, a strategy that is predicated on capturing **trends**, is going to do better with a risk management strategy that favors **trending** markets like **The Natural.**

### Strategy 73v3: Adding Exit Commands

If you take a close look at Strategy 73, you’ll notice that it has no exit commands. That is, the exit commands *are* the risk management system.

What if we add exit commands to each long command? That’s what I’ve done for Strategy 73v3. I’ve assigned signal names to all long commands, i.e., Long1, Long2, Long3, etc, and associated the exit command with that signal. This has the effect of creating more trade opportunities by exiting all trades after the last day of the designated long period. So instead of holding the trade into the next Buy cycle, it exits the trade altogether. It’s a cleaner version of the strategy that significantly improved performance stats. The Natural risk management system went from making a net profit of $485K to $1.7 million.

Here’s a look at the full stats for comparison:

The Natural ($1K (200 tick) stop loss/unlimited take profit):

- Net income: $1.7 million
- Profit Factor: 14.44
- Trades: 123
- Avg. % Profitable: 41%
- Drawdown: $46K
- Avg MAE: $2K
- Avg time in market: 36 days
- Longest Flat Period: 8 days

Surprisingly, even though the drawdown increased to $46K, the MAE stayed the same. The percentage of profitable trades also increased significantly along with the number of trade opportunities.

I’ve included the *new* version of Strategy 73 at the bottom of this post as well as the original Post for Strategy 73. Here’s a screenshot of the Settings to be used with Strategy 73v3 to achieve the results above:

![](images/efcef510-1c28-4a04-80de-a662e56ac9e2_869x2095.png)

Note, I’ve designed this strategy to increase position size on overlapping cycles, but you must set the ‘Entries per direction’ field to **5 or higher** for the strategy to use this position sizing element. Click [here](../../../downloads/gsheet/strategy73v3-trades__1-omK3Hl3TYEyH5GW274RI-F-qnWy54y2/Strategy73v3_Trades.xlsx "source: https://docs.google.com/spreadsheets/d/1-omK3Hl3TYEyH5GW274RI-F-qnWy54y2/edit?usp=sharing&ouid=105369257125926029220&rtpof=true&sd=true") for a file with all trades to better illustrate the impact of position sizing on the strategy’s performance.

Future research might include variations on the time series and a filter by hour of day instead of day of week. It would also include adding additional instruments/markets.

### Final Thoughts

I don’t know who will win the Presidential race in November, but it does seem that the market tends to go up in election years due to massive spending. In addition to showing some possible ways to take advantage of election spending cycles, the hope with this update is to illustrate the advantages and disadvantages of using different risk management systems on the same strategy. I am currently assisting someone with an *adaptive* Martingale-Natural Risk Management filter to be used with all strategies.

Please let me know if you have any questions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com

---

### **Download Strategy 73 for NinjaTrader 8 (C#):**

### **Click [Here](../../../downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/Strategy73.zip "source: https://drive.google.com/file/d/1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/view?usp=sharing") for the Backtest (2019 to 2020 and) and Forward Test (2023 to 2024)**

Note: there are two different strategies here based on dates. Be sure to use the right strategy when running. Use Strategy 73_2019to2020 for the backtest and Strategy 73_2023to2024 for the forward test.

### Click [Here](../../../downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/Strategy%2073%20v%203.zip "source: https://drive.google.com/file/d/1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/view?usp=sharing926029220&rtpof=true&sd=true") For Strategy 73v3

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).
