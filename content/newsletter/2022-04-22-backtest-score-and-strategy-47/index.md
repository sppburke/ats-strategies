---
title: Backtest Score & Strategy 47
date: '2022-04-22'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/backtest-score-and-strategy-47
slug: backtest-score-and-strategy-47
post_id: 52695637
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '47'
wordcount: 533
comments: 0
reactions: 0
description: As discussed in the Mudder Report from last week, we’ve added a backtest score to each strategy.
cover_image: images/9bf9fe58-177d-4a7d-9177-bef2885f349c_1685x700.png
---

# Backtest Score & Strategy 47

> [Original post](https://automatedtradingstrategies.substack.com/p/backtest-score-and-strategy-47) · 2022-04-22 · Newsletter · paid subscribers

As discussed in the Mudder Report from last week, we’ve added a backtest score to each strategy. The backtest score is a function of many things. In particular, a strategy with a low backtest score:

- makes less than 5 trades per day and those trades are spaced apart
- has a high ‘average time in the market’; the higher the better
- makes more than $100 per trade
- has a small discrepancy between backtest results run on standard vs high order fill resolution
- only uses one data series

The backtest score is the **last column** on the performance chart below.

![](images/9bf9fe58-177d-4a7d-9177-bef2885f349c_1685x700.png)

![](images/8117c830-c541-4231-b431-d6fb2dee50d7_1690x554.png)

Currently, scores range from 0 to 26.47 — the lower the better.

So, if a strategy has a backtest score of 0, it means that we believe the backtest and actuals will be the same; that is, there is little risk that the backtest will be inaccurate. Likewise, if the strategy has a backtest score of 10, it means there’s a high likelihood that the backtest results will be inaccurate.

A high backtest score does not always mean that running the strategy live will be less profitable — some strategies are skewed toward positive slippage — it only means that there’s a high likelihood that the strategy’s actual results will differ from backtested results. This is not the same as profit factor decay, which we track by updating strategy performance every two months, but it refers to limitations in backtest data and data latency.

So ideally we’re looking for a strategy that:

- meets the attributes of the holy grail of automated trade strategy
- has low alpha decay
- has high backtest accuracy — low backtest score

It’s worth mentioning that while these attributes are ideal, we don’t want to let them limit our search. In some cases a high backtest score can be fixed. For example, we’ve found that placing a limit order on a strategy with a high backtest score can help to close the gap. It could also be that a higher data series (increased from 36 range to 72 range) is required in order to space trades out. In other words, strategies with a high backtest score (over ~5) are riskier, but not always less profitable, which brings me to Strategy 47.

**Strategy 47** is very unique. It differs from all other strategies we’ve published, but it also has a high backtest score. The strategy was tested last week, and today I was told that the strategy disabled itself on Monday and was not restarted. This is partly my fault as I should have informed them that this would be an issue. That is, this is the only strategy we’re running that needs to be enabled every day due to its logic. In particular, we’re telling the strategy to turn itself off after a certain cumulative net income is reached and this cannot be done without manually restarting the strategy every day. This also makes the strategy impossible to backtest over a period of time longer than one day, so testing is very important.

At any rate, we need to test the strategy for another week. All subscribers have receive another comped week to compensate. My apologies for the delay, but I think it’s for the best.
