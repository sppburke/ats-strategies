---
title: 'The Mudder Report: Backtest Audit Update 3/27/22 - 4/1/22 '
date: '2022-04-04'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-backtest-audit
slug: the-mudder-report-backtest-audit
post_id: 51444762
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1999
comments: 0
reactions: 0
description: There is no guarantee that our strategies will have the same performance in the future.
cover_image: images/afcc3f1b-a30f-4d26-ac41-63d098369e57_1002x763.png
---

# The Mudder Report: Backtest Audit Update 3/27/22 - 4/1/22 

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-backtest-audit) · 2022-04-04 · The Mudder Report · paid subscribers

*There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

This is the 19th post in a weekly series dedicated to tracking our automated strategies at the weekly level. You can read the first post [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports. The original post provides an overview of our approach and why we’re doing this. It also provides an explanation of the original reporting structure, but we’re introducing something new today.

### What’s New

A few weeks ago we introduced Test 9 to the Mudder Report. The goal of the test was to compare the difference between a strategy backtest and live trading.

We started the test on Strategy 10 because it had 18 straight weeks of profitable trades. Why is it then that the strategy posted negative results when traded live on a virtual simulated account? And, the same thing happened when we reversed the commands for the strategy.

I looked at several individual trades for Strategy 10 and in a nutshell, longs are entered into at a higher bid and exited at a lower ask in live trades. The same is true of short trades; that is, they are entered into at a lower ask and exited at a higher bid. The difference is usually one or two ticks, but these ticks add up to a measurable shortfall because the average net income on each trade is only $13.49. In another words, we have negative slippage.

So the bad news is that backtests, at least for strategies with an average trade net profit of less than $20, can be unreliable. To get even more particular, we’re talking about strategies that get into and out of a trade quickly. These strategies are also good candidates for limit orders rather than market orders. In other words, the limit order may be able to eliminate or reduce negative slippage.

As a quick reminder, slippage is simply the difference between the expected price of the trade and the price at which the trade is actually executed. It is a term that only comes into existence because of our ability to backtest a strategy. Outside of historical bar calculation, slippage is the primary reason for discrepancies in backtest results. High slippage equals high backtest risk. It is especially prevalent when:

- there are a high number of average daily trades per day
- the average time in the market is very low (less than 15 minutes)
- there’s a high degree of volatility
- you are trading more than 2 to 3 contracts per trade
- average trade net income is less than $20

It is important to note that slippage can be negative ***or*** positive. I’ll review an example of positive slippage in a moment.

We are currently in the process of testing Strategy 10 using limit orders. I am also looking at moving the command to enter the trade to the previous bar.

### What’s the best way to approach this going forward?

We always knew that backtests were prone to discrepancies, but they’re the best tool we have to point us in the right direction. We’ve done everything we can to improve historical bar calculation results, but we need a way to test for slippage.

Some traders like to throw an arbitrary 10 to 12 points for slippage on every strategy, but I think this is the wrong approach. What we can do is develop a way to measure backtest risk and therefore slippage. Going forward, we’re going to have three tests:

- The first test is the backtest.
- The second test is a simulated live run on a virtual server.
- The third test is a third-party service called Collective2.

Next week, we will be running the following strategies on the virtual server in a simulated live environment:

- Strategy 40
- Strategy 41
- Strategy 41aD
- Strategy 41aE
- Strategy 41aF
- Strategy 10 (with a limit order)
- Strategy 44 (range and minute)
- Strategy 43
- Strategy 33 (RTY, ES)
- Strategy 41aG
- Strategy 41a
- Strategy 45
- Strategy 39

Those strategies that perform consistently on the virtual server will move on to Collective2. I’ll be keeping notes on the performance of each strategy and have developed a framework for tracking this process/progress.

### Backtest Audit & Framework For Tracking Progress

I’ve been trying to get my head around the best way to approach this. There’s a lot of data, but ultimately we want to compare three things:

1. Backtest data
2. Virtual server
3. Collective2

The lower the discrepancy is between all three, the lower the backtest risk.

There’s a lot of data, so I’m going to do this with an audit. I’ll pick 3 to 5 trades on the same day and compare them. In the notes I’ll provide a quick overview of the difference. I’ve also included a column for ‘average time in the market’ and ‘number of trades per day’. The two will be merged together to provide a backtest risk score; the lower the better. That is, a strategy with a 1 for backtest risk is better than a strategy with 10 for backtest risk.

To be clear, and for future reference, I want to illustrate what the audit process looks like so you can do the same for yourself.

This is an example audit for Strategy 40.

The following is a chart of trades for a March 31 backtest:

![](images/cbef45a6-f116-4bd4-bb69-950ee42ee487_807x203.png)

The following is a chart of trades for simulated live trades on a virtual server for March 31:

![](images/ac79186b-5d87-48e2-a47c-e09c63f2504a_730x175.png)

You’ll notice that in the backtest, there are three trades on 3/31. The ‘time’ for each trade is basically the same. Remember, the backtest is on EST and the virtual server is on CST. So the backtest should be exactly one hour behind the virtual server. The only difference is 1/10 of a second on the second trade compared to the backtest.

What about the average price?

**Trade #1**

*Backtest Price - Virtual Server Price: 15,153.50 - 15,152.75 = .75*

This is telling us that the backtest for the first trade is .75 higher than the virtual server. This is a short, so you want a higher price like the backtest. In this case, the backtest was .75 pts higher. At $5 per .25 pt that equates to a $15 loss on this trade. Also note that the sell happened at 3:14am, which is 7 hours later when the trade was entered.

**Trade #2**

*Backtest Price - Virtual Server Price: 15,045.50 - 15,045.75 = -.25*

If we look at Trade #2, which is a buy, the backtest price is .25 lower than the virtual server. Since this is a buy, you want to purchase at the lowest price so there’s a $5 loss on this trade. Also note that the trade happened approximately 12 hours later.

**Trade #3**

*Backtest Price - Virtual Server Price: 14,908.00 - 14,908.50 = -.50*

If we look at Trade #3, which is a sell order, the backtest price is .50 lower than the virtual server. Since this is a sell, you want to sell at a higher price so there’s a $10 gain on this trade with the virtual server.

Net/net you have a $15 loss, a $5 loss and $10 gain = $10 loss.

So the difference between the backtest and the virtual server is a loss of $10. This also shows you how slippage can work in your favor.

Ultimately, this audit tells me that the virtual server resulted in a $10 loss.

These are great audit results. The next step is to use the same process to audit the backtest against Collective2 trades. I’ll be conducting audits on every strategy and updating you with the results in the Mudder Report.

The metrics have also changed. The new metrics are as follows:

- Backtest Trades - The number of trades made on the date of the audit in the backtest.
- Virtual Server Trades - The number of trades made on the date of the audit in the live simulated test on a virtual server in Chicago.
- Collective2 trades - The number of trades made on the date of the audit in the live simulated test on Collective2 trades.
- Backtest Vs Virtual Pricing - The difference in dollars between backtest and virtual pricing.
- Backtest Vs Collective2 Pricing - The difference in dollars between backtest and Collective2 pricing.
- Virtual Vs Collective2 - The difference in dollars between virtual and Collective2 pricing.
- Avg Time in the Market (min) - The average time a trade is held in the market.
- Avg Trades per day - The average number of trades made in one day.
- Backtest Score (1-10) - A score for the level of backtest risk; 1 is good, 10 is bad.
- Day of Audit - The date in which the audit is conducted.
- Audit Period - The year in which the backtest data is pulled.
- Notes - Any notes that are relevant to the test.

I am considering adding ‘average net income of a trade’ to the chart as well. Ultimately, ‘average net income of a trade’ may be more important than the ‘average time in the market’ because a trade could have an average net income of $1,000 and only be in the market for 10 minutes on average. In such a case, slippage of $20 is negligible, but for a trade that only makes $15 per trade, slippage can be quite disruptive. This is an example of what the new report will look like:

![](images/afcc3f1b-a30f-4d26-ac41-63d098369e57_1002x763.png)

Just a few points to remember about the audit:

- We are not allowed to run high frequency strategies on Collective2.
- All strategies will be run through the virtual server. However, only those strategies that pass the virtual server will move on to Collective2.
- There will be more than one audit per strategy since a virtual and Collective2 test is only run concurrently if the strategy passes the virtual test. So, there will always be a virtual test with Collective2, but not always a Collective2 test with a virtual test.
- Due to the nature of Strategy 46, an audit is not required because there is no backtest risk. It can be assumed that any strategy that makes two or less trades a day has a low backtest risk.

### Virtual Server / Collective2 Challenges & Lessons Learned

I’ll also be updating you on challenges faced when using a virtual server to run strategies on Collective2.

- it’s important to ‘sync’ all strategies at the end of the session.
- it’s important to develop a rollover strategy (we’ll talk more about this in futures posts).
- if a strategy is performing poorly, test the SimAccount that it’s connected to on another strategy. We are rerunning Strategy 10 because it was connected to a SimAccount that was not feeding Collective2 properly.
- it may be a better practice to end the session an hour prior to the end of session to prevent negative slippage and guard against overnight margin. This change can be created when the strategy is started — you do not need to change the strategy itself.

I will continue to update this list on a weekly basis.

### The Week Ahead

From a trading perspective, this should be a good week. It can’t be worse than the than the interference pattern/chop of last week.

- GBP - BOE Governor Bailey speaks (Monday - 5:05)
- AUD - RBA Interest Rate Decision (Tuesday - :30)
- US - FOMC Meeting Release (Wednesday - 14:00)
- ECB - Account of Monetary Policy (Thursday - 7:30)
- INR - Interest Rate Decision (Friday - :30)

  ---

  ---

This will be the new format of the Mudder Report until I’ve completed a full audit of all strategies and I will reference this initial report for all future audit updates.

If you have any questions or suggestions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.
