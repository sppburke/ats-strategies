---
title: 'Comments on: Q2 2025 Forward Test Results (Week 7)'
post: index.md
post_title: Q2 2025 Forward Test Results (Week 7)
url: https://automatedtradingstrategies.substack.com/p/q2-2025-forward-test-results/comments
slug: q2-2025-forward-test-results
date: '2025-05-14'
section: The Mudder Report
kind: comments
comment_count: 3
---

# Comments — Q2 2025 Forward Test Results (Week 7)

**Cora** · 2025-06-12 · ♥ 1

I wanted to drop a quick comment on your statement "NOTE: In NT8, the backtest only calculates on bar close. From my understanding, the only way to test Calculate on Tick scenarios is market replay and live."

You can actually run a backtest with 1 tick resolution if you select Historical fill processing>High>1 tick at the bottom of the strategy inputs. However, the strategy has to be coded this way in the beginning, and it has to be a single data series strategy.  You can also load the strategy on your chart, select calculate on each tick, activate the strategy, then right click on the chart and choose strategy performance>historical and it will give you the "on each tick" results for the number of days you have loaded on your chart.

> **Celan Bryant (CB)** *(author)* · 2025-06-12
>
> Thanks for that info Cora!
>
> You say: "You can also load the strategy on your chart, select calculate on each tick, activate the strategy, then right click on the chart and choose strategy performance>historical and it will give you the "on each tick" results for the number of days you have loaded on your chart."
>
> Are you saying that the performance results match actuals?
>
> > **Cora** · 2025-06-12 · ♥ 1
> >
> > Yes, the on-chart method is by far the most accurate way to backtest.  Analyzer has its limitations, even with 1 tick historical fill processing.
> >
> > What I do these days is load up the chart with backtest enabled, screenshot the performance summary, then run replay to verify.  They're close enought for optimization purposes.
