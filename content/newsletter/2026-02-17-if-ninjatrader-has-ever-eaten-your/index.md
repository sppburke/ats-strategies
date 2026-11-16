---
title: If NinjaTrader Has Ever Eaten Your Strategies After a Crash, This Is for You
subtitle: I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash
date: '2026-02-17'
updated: '2026-02-17'
url: https://automatedtradingstrategies.substack.com/p/if-ninjatrader-has-ever-eaten-your
slug: if-ninjatrader-has-ever-eaten-your
post_id: 188145452
type: newsletter
section: Newsletter
audience: only_paid
entitlement: preview
source: internet-archive
deleted_upstream: true
archived_snapshot: https://web.archive.org/web/20260223023948/https://automatedtradingstrategies.substack.com/p/if-ninjatrader-has-ever-eaten-your
snapshot_date: '2026-02-23'
authors:
- Celan Bryant (CB)
wordcount: 791
comments: 0
reactions: 1
description: I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash
cover_image: images/82d1a8fd-2504-441c-907a-9963d3abfab9_3750x1990.png
---

# If NinjaTrader Has Ever Eaten Your Strategies After a Crash, This Is for You

*I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash*

> [Saved copy](https://web.archive.org/web/20260223023948/https://automatedtradingstrategies.substack.com/p/if-ninjatrader-has-ever-eaten-your) · 2026-02-17 · Newsletter · paid subscribers

> **Deleted from the site.** This post no longer exists on Substack (its address returns 404). The text below is the Internet Archive's saved copy of 2026-02-23: the post was for paid subscribers, so only the public preview (443 words of ~791) was saved.

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash. It runs silently in the background, and if disaster strikes, you can restore everything in about 60 seconds. If you plan on using APMs or participating in the [Automated Portfolio Manager (APM) Experiment](../../strategy-descriptions/2026-02-15-the-apm-race-46-automated-portfolio/index.md), you’re going to want this.

## The Scenario

NinjaTrader shuts down unexpectedly on me. No warning, no graceful exit; it’s just gone. When I reopen, my Strategies tab is empty. Every single strategy; instruments, data series, parameters, accounts, all of it, wiped clean.

If you’ve been trading with NT8 for any length of time, you know this feeling. That moment where you stare at an empty Strategies tab and your stomach drops because you know exactly how long it took to set all of that up.

This used to happen to me with such regularity that it became expected. It’s one reason I started renting multiple servers to run strategies on. My only lifeline was a screenshot I’d take of my Strategies tab at the end of the day. Then, with the help of Claude, I created a program to automate the screenshot process. This helped a great deal, but it still left me zooming into a screenshot, squinting at parameter values, and manually re-adding each strategy one by one.

You know the drill: Click “New Strategy.” Select the instrument. Set the data series. Type in the parameters. Repeat. For e-v-e-r-y s-i-n-g-l-e strategy. I’ve had nightmares that felt better.

So I built a backup system.
