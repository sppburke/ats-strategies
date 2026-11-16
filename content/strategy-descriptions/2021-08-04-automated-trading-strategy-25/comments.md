---
title: 'Comments on: Automated Trading Strategy #25 '
post: index.md
post_title: 'Automated Trading Strategy #25 '
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-25/comments
slug: automated-trading-strategy-25
date: '2021-08-04'
section: Strategy Descriptions
kind: comments
strategies:
- '25'
comment_count: 3
---

# Comments — Automated Trading Strategy #25 

**Jovana** · 2022-09-15

Hi, I have a question. I see only the enter long and enter short description for this strategy. But when do you take profit or setting a stop loss? I notice strategy #26 does have also the exit signals. So what do you suggest to have a tp?

> **Celan Bryant (CB)** *(author)* · 2022-09-16 · ♥ 1
>
> Hi Jovana,
>
> Welcome to the hunt!
>
> Every strategy is different. Some have a stop loss/take profit and others don't.
>
> We started out using 36 range for most strategies so this wasn't as much of an issue as it is now that we're using a minute-based time series.
>
> Once you download, you can always add a stop loss or take profit of your own using script or the strategy builder. Let me know if you need help with that.
>
> What do I suggest as the best tp for Strategy 26? That's hard to say. I think I would add a stop loss and then run an optimization for a stop loss between 20 to 200 ticks. You can also use the average maximum adverse excursion (MAE) after running the backtest for the last year as a standard measure of deviation. Hope that helps.
>
> Celan

---

**Jovana** · 2022-09-17

Thanks for your reply! I go through the details of the strategies and will try to digest the information.

I will recreate the strategies using pine-script so I can load them into TradingView.

Many thx for sharing!!
