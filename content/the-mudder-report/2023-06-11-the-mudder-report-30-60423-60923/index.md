---
title: 'The Mudder Report 3.0: 6/04/23 - 6/09/23 (Week 18)'
subtitle: The portfolio is up $138K YTD. Get ready for a big week ahead!
date: '2023-06-11'
updated: '2023-06-11'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-60423-60923
slug: the-mudder-report-30-60423-60923
post_id: 127147689
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1244
comments: 4
reactions: 2
description: The portfolio is up $138K YTD. Get ready for a big week ahead!
cover_image: images/b224d432-6cb3-476e-9259-7d8e71a33fc8_2545x600.png
---

# The Mudder Report 3.0: 6/04/23 - 6/09/23 (Week 18)

*The portfolio is up $138K YTD. Get ready for a big week ahead!*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-60423-60923) · 2023-06-11 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

The goal of the Mudder Report is to provide weekly tracking of some of our best backtested strategies **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**. This is where we are after the last 18 weeks:

![](images/6c45f332-5105-44aa-878c-51e1d1102fb2_307x403.png)

The first column is the Strategy, the second column is net profit YTD, and the third column is the approximate start date. Strategy 44 continues to lead the pack. Next week is a big data week so I’m expecting a good performance from strategies as well.

![](images/86190cc8-ab5b-4d4f-bd75-77afdc10e453_868x600.png)

*https://www.bloomberg.com/markets/economic-calendar*

### Apex Interim Forward-test

In addition to tracking the forward test above, we’re also tracking a few strategies on Apex. For the Q2 Apex live test, we started off running **Strategy 63** on 3 contracts for all instruments except NQ. The account blew up in week 1. Clearly 3 contracts requires additional bandwidth/risk, so for the next test we:

- scaled back to **1 contract on all instruments**.
- used every instrument but **CL**.
- got out of all trades approximately **15 to 30 minutes before a big economic** **release**.

At the end of the week we were up approximately $987:

![](images/d618ea92-e24a-4c32-8f30-c403c91aa4aa_711x73.png)

For the next two weeks we ran the same strategy, but EMD and YM were removed as well. These instruments did not perform well in forward tests.

This is where we were after 10 days of trading:

![](images/0a5cf2fa-cfb5-4cda-b028-ed3b1fab7dcd_719x77.png)

This is where we were after 13 days of trading:

![](images/7e708cf9-95ef-4f1e-80af-c8262e60a29f_1591x171.png)

This is where we were after 16 days of trading:

![](images/1d724b99-3af3-4cb6-ad60-10bf18f13a98_723x82.png)

And, this is where we are after 21 days.

![](images/7cfe051e-b878-4d92-b1ff-39a8e3337582_702x78.png)

So we’re back up, but what next? Do we continue on the same path or use the data to help refine the strategy? I’m going with the latter.

What do we know about [Strategy 63’s](../../strategy-descriptions/2023-03-03-automated-trading-strategy-63/index.md) performance? Here’s a quick overview of total performance since the strategy began:

![](images/582fc91c-5744-41e8-8172-267af7eb3dd5_2029x791.png)

It’s up $6K (the difference between Apex and NT8 is commission). In total the strategy made 114 trades and has a profit factor of 1.70. **Also note the difference between short and long trade performance—I’ll come back to this later.** Here’s a performance chart:

![](images/61f97993-baef-4a49-a304-f02abf355862_2541x474.png)

It also has a 78% win rate, which is great, but this is a high win rate (HWR) strategy. It’s supposed to have a win rate of 100%. What’s the problem? To answer that question, we need to develop a process/framework for identifying and fixing defects. Let’s start by looking at the time of day.

This is how net income breaks out by hour of day. Based on this, morning hours are best, preferably between the hours of 5 and 10 am.

![](images/4483fb14-85dc-4a91-84b6-20fa4094741b_2544x475.png)

This is how net income breaks out by day of week:

![](images/b224d432-6cb3-476e-9259-7d8e71a33fc8_2545x600.png)

Clearly, Monday and Tuesday appear to be the most profitable days in the immediate past.

What else?

Going back to longs vs. shorts, there’s a clear difference between the performance of long and short trades. This is most likely because there’s a kind of force, like gravity, on prices. So even though the market has been going up over the life of the strategy, short trades are clearly more profitable:

Here’s a breakdown of the 57 long trades:

![](images/cd6fdfb1-3808-4caf-9459-883095a04580_2527x800.png)

And, here’s a breakdown of the 57 short trades:

![](images/60e30397-509e-48cd-9deb-9fa77a21e695_2550x796.png)

So, if we’re going to make long trades, do it on Monday. Otherwise, it looks like odds are with short trades.

Here’s another compelling chart in support of this theory. The ‘maximum’ maximum adverse excursion (MAE) is much lower for short trades than long trades:

![](images/1e6d1465-1f94-48f5-9901-19067593f4e8_706x222.png)

Keep in mind, this is the average max MAE, not the average average MAE — the latter would be lower so we’re looking at an extreme. From a profit perspective, this is also telling us to focus on ES and NQ.

One more thing...

These are the time periods for all trades by half hour of day. I know it’s hard to see, but the biggest losing trades are concentrated around the time periods that make the most trades, which makes sense. In particular, the 9 to 10 am hour.

![](images/52a7bbe7-2ed8-4341-b361-53034541cd4c_2504x493.png)

And these are the biggest losers:

![](images/9e8dac11-e1c6-4e9b-a52b-a45cd9d3a663_700x580.png)

We can get a better understanding for the nature of each of these defects by looking at the exit name. Close position, Synchronize, Exit on session close, and External are all forced stops that resulted in a loss. The best way to reduce issues here is to pay close attention to strategy performance at all times. In other words, these are largely technical and/or due to an issue that is less related to the strategy itself and more related to the implementation of the strategy. This is especially the case for a strategy that is modeled to have a 100% win rate.

Most issues are created due to un-synced strategies. The main reason for this is due to conflicting commands. This is also confirmed by trades that hit a profit target only to make *negative* income. You can see an example of this from the trade underlined in blue above.

The best way to fix this issue is to reduce the number of strategy variations traded on one instrument. This will also decrease net income. To counter, we’ll increase the number of contracts traded during those time periods that have been shown to be the most profitable.

Putting it all together, we’re using the data to get more surgical. This week, we’re only going to trade:

- using short trades
- on Monday and Tuesday
- between the hours of 5 am and 10 am (EST)
- with ES and NQ, 3 contracts each

This is where we started Strategy 63:

![](images/e4e2a23c-3205-410f-8118-e3714dfddffd_1139x236.png)

Now, we’re only trading ES and NQ on Monday and Tuesday, in the morning hours. That leaves: 63e, 63f, 63a and 63c, which is a lot easier to implement.

This week, we’ll be trading this, but only short trades:

![](images/7cdf40c6-7fd1-4ea9-b66b-e771d8d5e506_947x229.png)

I look forward to seeing if these changes produce any meaningful results next week. The goal is to push the win rate from 78% to something above 90%. If we can, the process outlined above might be our new framework for lowering defects on HWR strategies.

### Housekeeping

[Rollover](https://ninjatrader.com/futures/blogs/understanding-roll-dates-in-futures-trading/) is here. We’ve lost so many weeks already this year that I’m going to continue to run strategies through the roll period. The best time to roll is when the volume rolls. In other words, if there’s more volume on the June contract, trade the June contract. If there’s more volume on the September contract, trade the September contract, so we’ll be making these changes throughout the week.

If you have any questions, please let me know. I’ll be online for the next hour or so.

Good luck and trade well this week!

---

💬 [4 comments](comments.md)
