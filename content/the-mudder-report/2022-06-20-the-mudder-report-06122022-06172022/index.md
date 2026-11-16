---
title: 'The Mudder Report: 06/12/2022 - 06/17/2022 '
subtitle: New Experiments On Deck and Lessons Learned From Strategy 10
date: '2022-06-20'
updated: '2023-02-11'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-06122022-06172022
slug: the-mudder-report-06122022-06172022
post_id: 56249924
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1343
comments: 0
reactions: 0
description: New Experiments on Deck and Lessons Learned From Strategy 10
cover_image: images/54144fdd-33e7-4de8-acb6-6fdf7a8cb241_300x225.jpg
---

# The Mudder Report: 06/12/2022 - 06/17/2022 

*New Experiments On Deck and Lessons Learned From Strategy 10*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-06122022-06172022) · 2022-06-20 · The Mudder Report · paid subscribers

![](images/8e7127b0-717f-4d4d-a021-948671d80b60_300x225.jpg)

*Artist Edgar Degas, Year1882-1884, Oil on panel, Location The Walters Art Museum, Baltimore*

This is the 20th post in what used to be a weekly series called the Mudder Report. The report is/was dedicated to tracking our automated strategies at the weekly level. In particular, we were working off of a theory that the holy grail of automated trading strategies is a moving target rather a single strategy. So, instead of looking for one particular strategy, we were looking for a strategy *selection process*.

You can read the first post in this series [here](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md). You can also click [here](../README.md) for links to all weekly reports.

> **[Is The Holy Grail of Automated Trading Strategy A Moving Target?](../2021-11-02-is-the-holy-grail-of-automated-trading/index.md)** — Automated Trading Strategies, 2021-11-02
>
> We are a small group of traders and we spend a lot of time thinking about the best way to proceed, but we don’t always agree. For example, I tend to believe that the holy grail of trade strategy is a moving target with chameleon like qualities. What does this mean from a practical …

We took a break from the weekly tracking process because of Strategy 10, but now that we’ve worked through all the issues that came along with Strategy 10, I’m ready to get back to analyzing strategy performance at the weekly level. First, let’s review how we got here and what we’ve learned.

### We Learned A Lot From Strategy 10

As a quick refresher, Strategy 10 was our golden boy from a weekly perspective. It was profitable for 16 weeks in a row before we decided to test it ourselves. That’s when we were once again impaled by our own beautiful creation. It was a betrayal of the highest order. What we thought to be gold was an illusion. Still, we were convinced that the strategy was telling us something — there HAD to be something useful there. It was our hope that we had found quartz and that Strategy 10 would lead us to the gold.

The issue with Strategy 10 was that our results were always so different from the backtest. If this was true about our golden boy, all of our work, however diligent, would be in vain.

We tried flipping the strategy — it didn’t work. We tried different contracts — it did not work. We tried different time periods — it did not work. We tried adding limit orders — it worked, but not enough to make the strategy viable. And then, we finally gave up.

We lost one of our best traders with Strategy 10. For lack of a better way of describing what happened, he became tired of our hunt. I can’t blame him. This is hard work and we wish everyone the best of luck on this largely mental journey. That said, our experience with Strategy 10 — all of the dirt it brought to the surface — made me even more determined to turn our failed golden boy into a success story. The only way to do that was to learn from it. In particular, we needed to learn the answer to the following question: **Are there certain strategy specific attributes that make a backtest more or less risky in terms of backtest accuracy?**

The answer is yes. I wrote extensively about what those attributes were in previous posts so I won’t get into it here, but the primary takeaway was that the more time you have in between each trade, the more accurate backtest results tend to be. This makes bar calculations that aren’t based on time, e.g. Range and Renko, more prone to inaccuracy. It was at this point that we made the switch away from Range to Minute. We also developed a scoring system to help gauge backtest risk. The score is based on both qualitative and quantitative factors, and is located at the end of each strategy on the performance report. In general, the lower the score, the better.

What does ‘better’ mean? It means that strategies with a low backtest score are less prone to backtest inaccuracies. In other words, we are honoring Strategy 10 with the creation of a new metric that always reminds us of the pitfalls of using backtests as a way to find the holy grail. From this perspective, Strategy 10 was one of the best gifts we’ve ever received.

### Collective2

Another result of Strategy 10 was an updated testing process. In addition to the backtest, we also wanted to trade the strategy on a simulated live account using a virtual server located in Chicago (near the exchange). Then, we wanted to start trading our best strategies on Collective2. Collective2 is a copy trading website that we wanted to use to validate strategy performance in real-time.

At first, Collective2 worked well. However, at 12 strategies, the application completely failed. Every day a new issue would present itself. Issues ranged from:

1. strategies becoming ‘unlinked’ to the account,
2. lack of consistent market data,
3. the inability to reset a strategy (which impacts testing),
4. the inability to auto-renew our subscription, which created the need to reset *all* strategies (at $30 a piece this can be costly),
5. inaccurate and/or severely delayed stats, and more.

At first, we simply tracked issues and reset strategies when needed, however, tracking these issues as a way to reconcile the impact became an impossibility. Every time we developed a plan for handling one issue, another would present itself. Trading is hard enough without having to account for these issues. As a result, we have decided to discontinue use of Collective2.

If you know of a similar service, please let me know. I would like to make strategy performance available in real-time to all, but can’t figure out a way to make that happen. I welcome all suggestions.

### New Experiments

Now that we’ve completed the painful saga of insuring backtest accuracy, we’ve decided to start some new experiments that align with what we’ve learned. I wanted subscribers to be the first to hear about them.

**Experiment 1:** As discussed in the May update, we’ve noticed that the higher the time period, the higher the profit factor for most strategies. This is because higher time periods (60 min vs 1 min) tend to provide more reliable trade signals. The issue is that it also tends to result in a much lower trade count and a lower net income. One way to get around this is to use the same strategy on multiple contracts. The goal is to feed several contracts on a high time period into the same simulated account thereby increasing trade count while maintaining a high profit factor. So this is a strategy that uses multiple contracts on the same strategy over longer time periods.

**Experiment 2:** One thing we‘ve learned (and I’ve personally resisted) is the importance of stop loss and take profit orders. In particular, stop loss orders that are less than 10 ticks. But, I’ve come to find that stop loss orders tend to have the same impact as longer time periods, it increases profit factor, but to the detriment of net income. One way to get around that is to feed several tight stop loss/high time period contracts into the same simulated account thereby increasing net income. So this is a strategy that uses a tight stop loss on multiple contracts over longer periods of time.

Both experiments are aimed at increasing profit factor and net income.

There are several sub-experiments as well which involve optimizing on data series, stop loss and take profit. I am also in the process of developing an experiment around the idea of using MAE, MFE and ETD statistics to optimize stop loss and take profit orders.

We’ll also be going back to see if any of our old experiments can be adapted to our new testing process. For example, we’ll be running Strategy 40 (1.16 backtest) this week since last week was a positive week for Strategy 40 and historically Strategy 40 tends to have three positive weeks in a row. So, we’re going to trade Strategy 40 for the next two weeks.

It is our hope to have all strategies running on the virtual server by the end of August at which point we’ll start the full Mudder Report back up again. Meanwhile, I look forward to sharing experiment results with you on a weekly basis.

And don’t forget, Monday is a US holiday (Juneteenth) so CME Group markets close at 12:00 PM CT.

If you have any questions, please reach out by responding to this post or emailing at automatedtradingstrategies@substack.com.
