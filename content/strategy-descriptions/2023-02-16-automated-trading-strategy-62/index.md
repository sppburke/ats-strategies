---
title: 'Automated Trading Strategy #62'
subtitle: Strategy 62 made $73K last year. It's the first to test a theory introduced a year ago. This portfolio of equity futures made 99 trades, has a 67% win rate and a profit factor of 7.66.
date: '2023-02-16'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-62
slug: automated-trading-strategy-62
post_id: 102849055
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '62'
wordcount: 1511
comments: 4
reactions: 0
description: Strategy 62 made $73K last year. It's the first to test a theory introduced a year ago. This portfolio of equity futures made 99 trades, has a 67% win rate and a profit factor of 7.66.
cover_image: images/9L3KU5eiEBo.jpg
downloads:
- file: downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/Copy of Strategy 62.zip
  source: https://drive.google.com/file/d/1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/Copy of Strategy 62a.zip
  source: https://drive.google.com/file/d/1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/view?usp=share_link
---

# Automated Trading Strategy #62

*Strategy 62 made $73K last year. It's the first to test a theory introduced a year ago. This portfolio of equity futures made 99 trades, has a 67% win rate and a profit factor of 7.66.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-62) · 2023-02-16 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

Our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

### Strategy 62

> A mudder horse is defined by [Merriam-Webster](https://www.merriam-webster.com/dictionary/mudder) as:
>
> 1 : **a race horse that runs well on a wet or muddy track**.

I’m a big fan of the show Seinfeld. One of my favorite episodes is when Kramer wins a bet made on a horse race. As the story goes in the following clip, not only was the horse a mudder, but “His mother was a mudder; his father was a mudder.”

[▶ YouTube video (9L3KU5eiEBo)](https://www.youtube.com/watch?v=9L3KU5eiEBo)

In the end, Kramer wins the bet because it rained. The race track was “muddy” and the horse he bet on was known to perform well in rainy *conditions*. If we translate this strategy to trading, the holy grail may be **the ability to define a market condition and then run the strategy that does well in those conditions**.

I made this case about a year ago in the post:

> **[Is The Holy Grail of Automated Trading Strategy A Moving Target?](../../the-mudder-report/2021-11-02-is-the-holy-grail-of-automated-trading/index.md)** — Automated Trading Strategies, 2021-11-02
>
> We are a small group of traders and we spend a lot of time thinking about the best way to proceed, but we don’t always agree. For example, I tend to believe that the holy grail of trade strategy is a moving target with chameleon like qualities. What does this mean from a practical …

At the time, we were at a crossroads. In the end, we decided to study both of the following theories concurrently:

- The holy grail of trade strategy is a static program
- The holy grail of trade strategy is a moving target

Naturally, over the last year I’ve become obsessed with ways to define the various “conditions” of the market. To date, the best metric for defining the condition of the market is with *price change* and the best way to test for market conditions within the limitations of the simulation is with time, *minutes* in particular.

This is a fairly obvious attribute of the market that anyone can witness by watching the market for a week. You’ll notice certain hours of the day where the price changes more than others. What makes trading hard is that the market can be trending or choppy within these highly volatile periods. This revelation can send any decent trader down a rabbit hole of algorithms to measure chop or trend strength. I’ve been down that hole many times only to reemerge with a very simple indicator:

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### **standard deviation.**

Everyone knows that standard deviation measures volatility; that is, the higher the standard deviation, the higher the price change. This is the most common use of standard deviation, and we’re going to use it in this way too, but it also tells you something else that is often overlooked — the best times to expect a surge in market activity. If used in the right way, standard deviation can do both and that’s what Strategy 62 does.

Here’s an example of what the strategy looks like in chart form:

![](images/220f870c-ec00-4411-b50d-7c24f7bcb388_1553x457.png)

These are the results from the backtest, which is based on trading five equity futures using one contract (EMD, ES, NQ, RTY, YM).

![](images/4d3b64f0-650d-494e-a420-56cf675ad215_1519x162.png)

When we optimized the strategy based on the best time of day and day of week for the NQ contract, we got the following results:

![](images/5a9ddc7c-edac-42f1-813b-d4f9dadf75c3_1518x155.png)

We go from 649 to only 99 trades, but performance is better across the board.

Of course we’ll have to forward-test the strategy to see if it holds. Portfolios with a low number of trades tend to be more prone to backtest inaccuracy, but I believe the degree of inaccuracy is dependent on the optimization methodology. We’re not optimizing an indicator’s hyper-parameters, we’re optimizing the time period, which has a stronger correlation to market *condition* than the hyper-parameters of any one indicator.

With that said, let’s get into how to recreate Strategy 62 for yourself.

### Strategy 62 Description, Command Structure & Download (C#)

Strategy 62 is split between the original strategy (Strategy 62) and the strategy optimized based on the best hour of day and day of week (Strategy 62a).

In a nutshell, it uses standard deviation to tell it when to trade and MACD (with a lookback period of 3 bars) to tell it which way to trade.

This is the first tab of Strategy 62 in the NT8 Strategy Builder. It enters a short if:

- the standard deviation 3 bars ago is less than the standard deviation 2 bars ago.
- the standard deviation 2 bars ago is greater than the standard deviation 1 bars ago.
- MACD (MACD) crosses above MACD (AVG): look back period of 3

The second tab of Strategy 62 enters a long if:

- the standard deviation 3 bars ago is less than the standard deviation 2 bars ago.
- the standard deviation 2 bars ago is greater than the standard deviation 1 bars ago.
- MACD (MACD) crosses below MACD (AVG): look back period of 3

The we use a separate tab to exit both commands

- the standard deviation 3 bars ago is less than the standard deviation 2 bars ago.
- the standard deviation 2 bars ago is greater than the standard deviation 1 bars ago.

Here’s a gallery of each tab for Strategy 62:

![](images/0217d2d2-b681-4156-9fc8-867429f71b8b_827x677.png)

![](images/662798ea-094c-4e18-ba09-55799490b877_825x674.png)

![](images/76336bd3-fbe0-4114-bc64-5a3fa467d876_824x672.png)

*Strategy 62 - NT8 Strategy Builder*

For Strategy 62a, we constrained the strategy based on the best time of day to trade. You can determine this by looking at the analysis tab under the Strategy Analyzer. IMPORTANT: be sure you’re looking at net income based on entry, not exit.

There are two distinct time periods of high/low performance.

- 12am (EST) to 6:30 am (EST) - strategy performed well during this time period
- 8am (EST) to 4pm (EST) - strategy did not perform well during this time period so we reversed the commands

Instead of simply constraining the strategy by time of day, we flipped the commands as well. So instead of making no trades during a particular time period, we flipped the command from long to short and from short to long when traded in less favorable time periods (conditions). **We also found that the strategy performs best on Thursday.**

Here’s a gallery of the tabs and commands that go along with each tab.

![](images/7f2cb309-ed13-402b-a441-dc250652f728_827x678.png)

![](images/e716825b-9aae-452b-bd22-a095cc4d614b_830x676.png)

![](images/bb757a49-0444-4afa-abba-cf86e25b43ac_831x676.png)

![](images/584842cd-8306-4177-b861-67ceeecb1d05_828x680.png)

![](images/e9ab01fa-e84a-422c-96ce-59d40fea3676_826x675.png)

*Strategy 62a Tabs in NT8 Strategy Builder*

You’ll notice that there are no time constraints on “exit”.

All three strategy variations are available by download below.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 62. It is based on a concept that was originally introduced a year ago with the first Mudder Report. Not only does it support the notion that the holy grail of automated trade strategies is a moving target, but it takes advantage of an observation made around that same time: profit factor for most strategies tends to go towards 1. In other words, gross loss tends to be the same as gross profit. In the search to carve out gross loss, we’ve set many conditions, but this is the first strategy that uses time of day as the basis for ‘flipping’ the strategy as a way to carve into gross loss and generate increased alpha on any strategy. Future tests might include flipping the strategy based on day of week *and* time of day. In other words, instead of flipping the strategy based solely on time of day, we might want to flip the strategy based on the worst performing time of day *and* day of week.

The hunt continues…

Strategy 63 will be published on March 1. We’ve got several strategies in the pipeline including:

- our first hedge strategy
- a spread strategy based on the divergence between mini and micro contracts

We’ll also continue to develop and test this strategy. Look for information regarding forward tests in the Mudder Report.

Finally, look for a special post on how some strategies perform with a new asset class: stocks.

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 62 and 62a for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/Copy%20of%20Strategy%2062.zip "source: https://drive.google.com/file/d/1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/view?usp=share_link") for Strategy 62 (G-Drive)**

## **Click [Here](../../../downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/Copy%20of%20Strategy%2062a.zip "source: https://drive.google.com/file/d/1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/view?usp=share_link") for Strategy 62a (G-Drive)**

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

---

💬 [4 comments](comments.md)
