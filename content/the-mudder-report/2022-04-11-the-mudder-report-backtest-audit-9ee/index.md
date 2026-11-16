---
title: 'The Mudder Report: Backtest Audit Update 4/3/22 - 4/8/22'
date: '2022-04-11'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-backtest-audit-9ee
slug: the-mudder-report-backtest-audit-9ee
post_id: 51617398
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1681
comments: 0
reactions: 0
description: There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend
cover_image: images/f696862f-070e-488d-9138-f51bbeeb677b_1245x266.png
---

# The Mudder Report: Backtest Audit Update 4/3/22 - 4/8/22

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-backtest-audit-9ee) · 2022-04-11 · The Mudder Report · paid subscribers

*There is no guarantee that our strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

This is the 20th post in a weekly series called the Mudder Report. The report is dedicated to tracking our automated strategies at the weekly level. We’re taking a break from the original goal of the report to conduct a backtest audit. To read more about the process and framework for evaluation, click [here](../2022-04-04-the-mudder-report-backtest-audit/index.md).

### Slippage

In the last Mudder Report I discussed the concept of slippage. If you think of a backtest as a kind of forecast, slippage tells you how close your ‘actuals’ were to the forecast. It is especially prevalent when:

- there are a high number of average daily trades per day
- the average time in the market is very low (less than 15 minutes)
- there’s a high degree of volatility
- you are trading more than 2 to 3 contracts per trade
- average trade net income is less than $20.

Some traders think all slippage is bad, but in the same way that a forecast variance can be good **or** bad, so can slippage. Favorable slippage is when the actual trade performed better than the forecast, likewise, unfavorable slippage is when the actual trade performed worse.

Some of you have told me that I should account for slippage in our strategies by adding 2-4 ticks to every backtest, but we believe this is the wrong approach because every strategy is different. Adding 2-4 ticks of slippage to each strategy may give you a degree of error to operate within, but it doesn’t really tell you anything about how the strategy will perform live.

Our goal over the next two months is to conduct an audit on each strategy. Each strategy has its own ‘variance-to-actual’ or slippage. At the end of this audit each strategy will have its own backtest risk score and that score will be a function of slippage. The lower the score, the better.

The best score is 1, which means actual trades are always the same or better than the backtest. By contrast, a strategy with a score of 10 means the backtest is misleading and actual results displayed high negative slippage. For example, a strategy with a 1.50 profit factor in the backtest and a .86 in actual live trading would have a score of 10.

Our hope is that adding another dimension to the testing process will allow us to narrow our focus on those strategies with the highest potential. In the same way that provenance can tell you if you’re looking at a true work of art or a forgery, these audits can tell us if the intrinsic value of our strategies is real or fake.

Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for a link to all strategies.

### What’s the best way to approach this going forward?

The audit is based on the degree of positive or negative slippage for each strategy. We are currently in the process of running our automated trade strategies on three different platforms:

1. the NT8 backtest engine
2. a simulated live brokerage account run on a virtual server located in Chicago
3. Collective2, a third party website for copy-trading

The more favorable the price discrepancy is between all three, the lower the backtest risk and therefore score. Likewise, the more favorable the Collective2 and simulated live results are over the backtest, the lower the backtest risk and therefore score. In other words, a score of 1 is indicative of a strategy with minimal or favorable backtest risk. A score of 10 is indicative of a strategy with highly unfavorable backtest risk.

I provided an overview of our audit process in [the last Mudder Report](../2022-04-04-the-mudder-report-backtest-audit/index.md) so I won’t review that process here, but hope to share the results of the full audit in the May update that goes out to everyone. Meanwhile, these are the results for the first eight backtest audits:

<!-- paywall-break: everything below was behind the subscriber paywall -->

### Backtest Audit Update: 4/3/22 - 4/8/22

![](images/80a9575f-b79e-4b73-b20e-a9471f3f8388_1244x276.png)

*For a definition of chart terms/metrics scroll to the bottom*

Last week we conducted an audit on: Strategy 33 (ES), Strategy 33 (RTY), Strategy 40, Strategy 41aG and Strategy 44. Strategy 46 requires no audit as trades are driven by time period rather than price.

- [Strategy 33](../../strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md) - The first audit for Strategy 33 is between Collective2 and the backtest. On Colletive2, Strategy 33 is being fed by both RTY (36 range) and ES (1000 tick) data. In total, it made $1,968 last week on 22 trades. Based on the two audits conducted, Strategy 33 has increased backtest risk when traded on the ES. In fact, we found positive slippage on all RTY trades and negative slippage on all ES trades. Perhaps ES was more volatile than RTY on these trades. Perhaps a 1,000 tick data series is inherently more volatile than a 36 range data series. **Next steps:** We might try adding a limit order on each side of the trade (2 ticks on entry, 4 ticks on exit) to reduce the negative slippage. We can also try changing the ES data series to 36 range. For now, we’re going to give Strategy 33 (ES) a backtest score of 3 and Strategy 33 (RTY) a backtest score of 2.
- [Strategy 40](../../strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md) - This is the second audit on Strategy 40. The first audit (Backtest vs Virtual Server) resulted in a backtest score of 2. The second audit (Backtest vs Collective2) confirmed the first audit and resulted in a backtest score of 2. Sometimes the slippage was positive and sometimes it was negative. Out of 16 round trades, the Backtest only made $46 more than Collective2. The chart below shows the difference between the forecast (Backtest) and actual trading on Collective2.

![](images/a770b15f-b2d4-4b38-8137-a4339a979fc3_154x286.png)

- [Strategy 41aG](../../strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md) - We conducted two audits on Strategy 41aG. The first audit (Backtest vs Virtual Server) resulted in a backtest score of 4. The second audit (Backtest vs Collective2) was actually worse than the first audit and resulted in a backtest score of 6. Out of 16 round trades, the Backtest made $486 more than Collective2 last week. This is not good. The chart below shows the difference between the forecast (Backtest) and actual trading on Collective2. Next steps: The difference between the first and second audit is so drastic that we will be conducting several additional audits on this strategy.

![](images/539ba426-9742-4360-9058-e5e8cf355e23_149x289.png)

- [Strategy 44](../../strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md) - Strategy 44 had results that were drastically different from the backtest. Based on our first audit, we are giving this Strategy a score of 10. The difference is so large that the issue might be related to the set up rather than the strategy itself. We are going to reset this strategy and start again.

We’re hoping to conduct another 10-15 audits this week. The goal is to have at least one audit conducted on all strategies by the May update. Not all strategies will have a Collective2 audit, but we *will* test all strategies on the virtual server.

### Virtual Server / Collective2 Challenges & Lessons Learned

This is a running list of challenges/solutions/best practices and lessons learned:

- it’s important to ‘sync’ all strategies at the end of the session, but prior to session close.
- it’s important to develop a rollover strategy (we’ll talk more about this in future posts).
- if a strategy is performing poorly, test the SimAccount that it’s connected to on another strategy. We are re-running Strategy 10 because it was connected to a SimAccount that was not feeding Collective2 properly.
- it may be a best practice to end the session an hour prior to the end of the session to prevent negative slippage and guard against overnight margin. This change can be created when the strategy is started — you do not need to change the strategy itself.
- take an hour on Sunday to enable/check all strategies.
- ensure C2’s Platform Transit is on.

I will continue to update this list on a weekly basis.

### The Week Ahead

From a trading perspective, last week was great. We have a good number of economic announcements to keep the ball rolling this week.

- GBP - YoY and MoM GDP (Monday - 2:00)
- GBP - Average Earnings Index + Bonus (Tuesday - 2:00)
- EUR - German ZEW Economic Sentiment (Tuesday - 5:00)
- USD - Core CPI (Tuesday - 8:30)
- **NZD - RBNZ Interest Rate Decision (Tuesday - 21:00)**
- GBP - CPI (Wednesday - 2:00)
- CAD - BOC Monetary Policy Report (Wednesday - 10:00)
- **CAD - Interest Rate Decision (Wednesday - 10:00)**
- **ECB - Interest Rate Decision (Thursday - 7:45)**
- Many countries have banking holidays on Friday

Our next strategy will be posted on April 15. If you have any questions or suggestions, please reach out to us by responding to this post or emailing us at automatedtradingstrategies@substack.com.

Trade well.

---

#### **Backtest Audit Chart: Definition of Terms**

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
