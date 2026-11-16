---
title: 'The Mudder Report: 06/19/2022 - 06/24/2022'
subtitle: Quick update...
date: '2022-06-28'
updated: '2023-02-11'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-06192022-06242022
slug: the-mudder-report-06192022-06242022
post_id: 61342080
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 792
comments: 0
reactions: 0
description: Quick update...
cover_image: images/32ed90b7-eb15-44c5-bf18-15d1b1228717_1280x1044.jpg
---

# The Mudder Report: 06/19/2022 - 06/24/2022

*Quick update...*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-06192022-06242022) · 2022-06-28 · The Mudder Report · paid subscribers

![](images/32ed90b7-eb15-44c5-bf18-15d1b1228717_1280x1044.jpg)

*Edgar Germain Hilaire Degas, Created: between 1873 and 1875*

[Last week](../2022-06-20-the-mudder-report-06122022-06172022/index.md) we started two new experiments and I just wanted to give you a quick update:

- **Experiment 1:** As discussed in the May update, we’ve noticed that the higher the time period (60 min vs 1 min), the higher the profit factor for most of our strategies. So our experiment is a portfolio of strategies that uses multiple high profit factor contracts on the same strategy over longer time periods.
- **Experiment 2:** Experiment 2 is looking at the importance of stop loss and take profit orders. So this is an experiment on a strategy that uses a tight stop loss/take profit (20 ticks or lower) on multiple contracts over longer time periods.

Both experiments are aimed at increasing profit factor and net income, while lowering risk.

### What happened?

Experiment 1 did not perform well last week. With 21 trades made on multiple contracts, and a data series of 45 min, the strategy had a net loss of -$68. We’ll see how it performs this week. Perhaps we need to engage a new strategy using the same theory. Perhaps we need to use the highest profit factor for each strategy per contract. We’ll continue to track this week.

With regard to Experiment 2, theoretically, the best stop loss is a stop loss of 1 tick. You’ll have a low percentage of trades that are profitable, but with a take profit of 100 all you would need is two profitable trades out of 100 to be profitable — that’s 1% profitability for breakeven. You might lose $5 a day, but you also give yourself the ability to make $500 (NQ), which based on backtest results, has the potential to be high, especially for strategies with high [Max Favorable Excursion](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md) (MFE) stats. In other words, you can place this structure on any strategy with an average dollar MFE over $750 ($250 buffer).

If you’re able to do this successfully; that is, if you get good backtest results, you’ve found a unicorn. But, it will likely impale you. That is, when you trade it live, it will produce very different results, if it trades at all. Again, theoretically the structure makes sense, but in actuality it is very hard to trade since the stop loss is so close to the market price, resulting in high slippage and/or cancelled trades. That said, we’re finding some success with the stop loss/take profit pair 500/20 on a 10 minute and higher data series. This is especially the case for strategies with *low* Max **Adverse** Excursion (MAE) stats. We are also finding some success with the use of simulated stops. Simulated stops are limit orders placed on the local computer. They don’t trigger until the price is hit. So instead of placing a 1 tick stop loss when the order is placed, it creates a local limit order that only triggers when the price is hit. You can read more about simulated stop orders [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?simulated_stop_orders.htm). We’ll definitely be using this more in our strategies.

We also ran [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) last week since the week before last was a positive week for Strategy 40, and historically Strategy 40 tends to have three positive weeks in a row. Last week, Strategy 40 made $4,605 on 22 trades. 63.64% of those trades were profitable. It also had a profit factor of 2.15. Strategy 40 generally has 3 weeks of profitable trades so we’re expecting another profitable week this week. Also, keep in mind that this performance data is based on live simulated trading, not a backtest. So even though results are based on a 36 range data series, the performance results are more reliable.

### Upcoming Dates

There are some important dates coming up in July.

**July 1** - ATS Publishing Strategy 50

**July 4th –** Holiday reminder, July 4 is Independence Day. Trading times for many products will change.

**July 8th -** Release of US Bureau of Labor Statistics employment report for June 2022.

**July 10** - ATS July 2022 Performance Update

**July 15** - ATS Publishing Strategy 51

We’re also looking into creating strategies around BIT or Nano Bitcoin futures. This new *futures contract* just started trading yesterday so the market isn’t there yet, but I believe it will develop very quickly. Not only is the contract being offered with **commission-free** trading at 1/100th the size of one Bitcoin, but BIT is being traded on a *regulated* market that’s as easy to **short** as it is to buy. BIT is traded on the Coinbase Derivatives Exchange, a CFTC regulated Designated Contract Markets (DCM) futures exchange. This is its first listed crypto derivatives product. To learn more about the benefits of BIT, click [here](https://ninjatrader.com/blog/3-reasons-traders-are-excited-for-nano-bitcoin-futures/).

If you have any questions, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.
