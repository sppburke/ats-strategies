---
title: 'Automated Trading Strategy #77: Back To The Future'
subtitle: 'Part III '
date: '2023-12-18'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-77-back
slug: automated-trading-strategy-77-back
post_id: 139838065
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: preview
source: internet-archive
deleted_upstream: true
archived_snapshot: https://web.archive.org/web/20250126194542/https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-77-back
snapshot_date: '2025-01-26'
authors:
- Celan Bryant (CB)
tags:
- '76'
- human behavior
strategies:
- '77'
wordcount: 1468
comments: 0
reactions: 3
description: Part III
cover_image: images/photo-1596835383815-144ba32d06ca-36c2289237.jpg
---

# Automated Trading Strategy #77: Back To The Future

*Part III*

> [Saved copy](https://web.archive.org/web/20250126194542/https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-77-back) · 2023-12-18 · Strategy Descriptions · paid subscribers

> **Deleted from the site.** This post no longer exists on Substack (its address returns 404). The text below is the Internet Archive's saved copy of 2025-01-26: the post was for paid subscribers, so only the public preview (653 words of ~1468) was saved.

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

> ---

In Strategy 76 [Part I](../2023-12-11-automated-trading-strategy-76-part/index.md), we looked at the type of trading behavior the quant fund Renaissance Technologies looks for to find opportunities in the market.

In Strategy 76 [Part II](../2023-12-13-automated-trading-strategy-76-irrational/index.md), we looked at what causes irrational behavior, why it happens and how to spot it in yourself to improve your trading (both manual and automated).

In many ways Strategy 77 is part III. We’re going to build on Strategy 76 by adding a forecasting model. Then we’re going to take it one step further by applying mean reversion to the forecasting model, with the idea being that the model is better or worse depending on how well it forecasts the current price.

Let’s get started…

![black and silver police car](images/photo-1596835383815-144ba32d06ca-36c2289237.jpg)

*Photo by [Delorean Rental](https://unsplash.com/@deloreanrental) on [Unsplash](https://unsplash.com)*

Forecasting is the new black. Yesterday, it was zero latency, but what comes before zero in the measure of time? The future. Enter predictive analytics. Of course the conundrum is that the further you go into the future, the less accurate the prediction.

So, if I could create my very own [AI generated](../2023-07-28-automated-trading-strategy-70/index.md) pattern recognition tool, it might be a path to the holy grail, but what forecast algo do you use to train on?

We’ve gone down a rabbit hole trying to understand the answer to this question. Much of the work done on this is not my own so I’m not going to share it, but what has become obvious is that many of the algos aren’t any better than linear regression. While I continue to be on the look out for indicators that measure non-linear relationships, I’m finding that most time series forecasting models (from neural networks like LSTM to ARIMA) have measures of accuracy that are the same as, or worse than, a simple linear regression. So that’s what we’re going to do with Strategy 77—we’re going to add a linear regression forecasting model to Strategy 76.

What kind of results does this produce?

These were the performance results for Strategy 76:

![](images/ee6b5adc-b5d7-49f2-a975-9745f3f7195f_3046x598.png)

These are the performance results for Strategy 77:

![](images/4926d9a5-9c96-4d3d-92da-2a5666c639c5_3033x596.png)

*Period or minutes is the first number in the parameters column.*

What’s the difference between 76 and 77? **I applied a forecasting model to price**.

We get a higher number of profitable trades, and a much higher profit factor, 12.83 compared to 5.20, but a **much lower trade count**, and a lower net income, which probably means we need to loosen threshold parameters a bit.

Let’s pull back and **focus in on just NQ**. If we look at just NQ for 76, we get the following.

![](images/bd469485-f747-4e0b-9623-beabf66698f6_3033x558.png)

*Period or minutes is the first number in the parameters column.*

Here’s the same time series optimization on 77:

![](images/78346b51-77c0-4377-9ac6-700869a09eed_3026x567.png)

We get higher profit factor and percent profitability, without the drop off in trade count. What happens if we make a few other minor changes (which I’ll discuss below)?

![](images/e449b135-eac3-4ad0-a30f-fef61872d4b5_3024x576.png)

Even better results and a comparable trade count. The total net profit is low, but we’re looking to follow the lead of Renaissance Technologies—**high percentage trades that we can count on during highly predictable periods of high emotion**. To read more about Ren Tech’s strategy, click [here.](../2023-12-11-automated-trading-strategy-76-part/index.md)

So let’s follow the bread crumbs and build a portfolio of 10 low trade count, high percentage trades—it might not be the holy grail, but it’ll get us so close that we won’t care.

### Strategy 77 Description, Command Structure & Download (C#)
