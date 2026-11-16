---
title: Automated Portfolio Managers (APMs)
subtitle: I Need Your Help With Testing
date: '2025-11-16'
updated: '2025-11-16'
url: https://automatedtradingstrategies.substack.com/p/automated-portfolio-managers-apms
slug: automated-portfolio-managers-apms
post_id: 178276893
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Automated Trading Strategies
wordcount: 2204
comments: 0
reactions: 4
description: Testing begins...
cover_image: images/99644cb8-f81c-4020-8751-1705a20e56f8_1024x1024.png
---

# Automated Portfolio Managers (APMs)

*I Need Your Help With Testing*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-portfolio-managers-apms) · 2025-11-16 · Newsletter · paid subscribers

---

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on histolatrical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

***Housekeeping:*** First, I know we’ve had a lot of new people to join ATS over the last month or so. Welcome!! Please reach out to me if you have any questions. It may take a few days for me to get back to you, but I promise you I will.

Second, **I’m looking for five people to help debug the Automated Portfolio Manager (APM) prototype**. You must be:

- a subscriber.
- able to run the ATS Portfolio Manager (ATS PM) on NT8.
- able to run the PM for one week in a forward test (preference will go to those with a VPS).

If you’re not working with NT8, don’t fret. I’ll have a separate session to help you once I get NT8 worked out.

What do YOU get for helping me debug?

Unlike all ATS strategies, the code for each PM will only be shared with those that help with debugging. That is, all subscribers will be able to use the PMs, but the code for each will be hidden. Only those that help with debugging will be able to see the full code. I will also comp you with **one month free** of the newsletter.

Shoot me an email if you’re interested.

Okay, let’s get into it…

---

Eight weeks into Q4, the portfolio is basically flat to positive, but when I applied Hidden Markov Model (HMM) state-based selection to trade data, it dramatically outperformed the baseline. It also outperformed traditional day-of-week and time-of-day filtering. So as many of you know, I’m transitioning the Forward Test to this HMM-based approach. The final product: **an automated portfolio manager that can be used with all published ATS strategies.**

- The first step in the process is developing a logic. How do you actually apply HMM to automated trading? You can read more about that in a series that starts [here](../../ats-research/2025-08-06-from-codebreaking-to-market-mastery/index.md).
- The next step is developing a process to achieve that logic. What architecture is required to effectively and efficiently run an Automated Portfolio Manager (APM)? Minor changes in architecture can have a huge impact on process and therefore performance.
- The third step is testing that process in various conditions. That’s where you come in. I’m currently testing five APMs. Each APM is designed with it’s own strategy selection logic and risk management system.

#### Building a Machine Learning Brain That Never Forgets

I spent the last three months building something I’ve never seen in retail trading: a Hidden Markov Model engine that lives inside an automated NinjaTrader Portfolio Manager, recognizing market states in real-time and adapting its profit factor calculations on the fly across 10+ child strategies.

The concept was the easy part. Finding the right HMM logic—the thresholds, the profit factor matrix, the feature set—was the puzzle I expected to solve. *I’ve been sharing bits and pieces of that puzzle with you over the last two months.* What I didn’t expect was the nightmare that came after: teaching the APM to remember what it learned yesterday, last week, last month, without breaking, without forgetting, without phantom data corrupting everything. The entire process almost broke me. It was the trading equivalent of a complete rectal examination.

So data persistence became the bane of my existence, but solving it meant solving the real problem: **how do you build an intelligent system that actually gets smarter over time, in production, without human intervention?**

**The answer is: You don’t wait.**

<!-- paywall-break: everything below was behind the subscriber paywall -->

Most trading systems learn in batch—end of day, end of week, whenever the developer decides to rerun the optimization. But real markets don’t work in batches. Every closed position is a data point. Every market regime shift is a signal. Wait until EOD to save your learning data, and you risk losing everything to a crash or a manual intervention.

The solution required three breakthroughs:

- **First: Immediate persistence.** The moment a position closes —whether by strategy logic, stop loss, or my 4pm manual exit—the system captures the feature state, the outcome, the regime context, and writes it to disk. **No delays.**
- **Second: Dual execution tracking.** NinjaTrader’s order events are fragile. A position can close without triggering OnExecutionUpdate if you exit manually. I built a redundant system using both execution handlers and OnPositionUpdate to catch every scenario where learning data could slip through the cracks.
- **Third: State-aware learning.** The HMM doesn’t just log raw profit/loss. It captures *which market regime* produced that outcome, building a profit factor matrix that knows “this strategy works in State 2, but fails in State 4.” That matrix is what lets the APM make intelligent filtering decisions in real-time.

The result? An APM that genuinely learns/updates on every trade, adapts to state changes, and never forgets what it’s learned.

Here’s how I built it.

**Meet APM #1: Ultimate Bootstrap**

Of the five Automated Portfolio Managers I’ve created so far, Ultimate Bootstrap (UB) earned the spotlight first. Not because it’s the most theoretically elegant or because it has the coolest name (wait until I introduce you to PM #5: Tobacco Plant), but because in backtesting, it *crushed*.

While the other strategies showed promise, UB delivered the kind of equity curve that makes you check your code three times to make sure you didn’t *accidentally* introduce look-ahead bias. Smooth, consistent, profitable across multiple market states.

The learning data never resets. The profit factor matrix only gets smarter.

Let me show you how it works under the hood.

#### The Architecture: Smart Copy Traders

When you’re running 10, 20, 50+ strategies in NinjaTrader, the traditional approach to portfolio management becomes a nightmare. The obvious solution —editing each strategy to call a portfolio manager—means you’re constantly updating code, risking production bugs, and spending hours on maintenance instead of trading. I needed something fundamentally different: a way to monitor all strategies without ever touching the code.

The breakthrough came from a simple insight: every trade shows up as an execution on your NinjaTrader account. Instead of trying to intercept each strategy individually, I built the Portfolio Manager to subscribe to account-level execution events. Now when Strategy3 trades, the PM sees it automatically. When you add Strategy77c next week, the PM sees that too—without a single line of code changed in any base strategy.

This architecture means I can test new filtering methods by simply enabling a different PM and compare multiple approaches simultaneously on different accounts. My base strategies never know the PM exists.

The second critical challenge was preventing disaster scenarios. What happens when the PM sees its own trades and tries to copy them infinitely? What happens when the data feed drops at 3am and everything restarts? What happens when I disable the PM to adjust settings and all the learned data disappears?

I solved this through a daily process of trial and error that resulted in three layers of protection.

- First, every execution is parsed to identify who generated it—Strategy3, Strategy6, etc, or the PM itself—and the PM immediately filters out its own trades before any other logic runs, making infinite loops impossible.
- Second, every trade and every decision is written to CSV files instantly, so when the PM restarts (whether from a crash, a feed drop, or you adjusting settings), it reads those logs and rebuilds its entire state automatically. You wake up the next morning, and the PM has recovered from an overnight connection issue without missing a beat.
- Third, I track mirrored positions in a dictionary structure that maintains perfect synchronization: when Strategy3 enters, adds to position, partially exits, and fully exits, the PM mirrors every step exactly.

The architecture’s real power comes from its modularity. Want to test whether combo-based filtering (Ultimate Bootstrap) beats binary classification (Tobacco Plant) or statistical intervals (Expected Value Prediction)? Enable each PM on a different account and compare live results—**your base strategies run unchanged regardless of which PM you choose**. What I’ve really created are smart copy traders.

This approach saves hundreds of hours. This isn’t just a portfolio manager; it’s a production-grade architecture that lets you run dozens of strategies with confidence, knowing that adding strategies requires zero code changes, testing new filtering methods is as simple as enabling a different PM, and your system will recover gracefully from any interruption. That’s the technical foundation.

#### What Nearly Broke Me: Persistence

Building the HMM logic was the fun part—mathematical, elegant, solvable. Making it *remember* was psychological warfare.

**Problem:** Positions would close. NinjaTrader would confirm. But the learning data? Gone. Vanished. The CSV showed the entry, but no exit, no P&L, no regime classification. Turns out OnExecutionUpdate doesn’t fire when you manually close positions. You need OnPositionUpdate as a backup. You need *both*. Trust nothing.

**The 4pm Manual Close Paradox:** My child strategies run 24 hours, but I manually close all positions at 4pm ET daily for risk management. Every manual close was a lost learning opportunity —trades the system executed, but never learned from. The fix required treating manual closes as legitimate trade outcomes and ensuring the persistence mechanism triggered regardless of how a position closed. Every time a position closes —stop hit, target reached, 4pm manual exit, doesn’t matter —the system captures:

- Which child strategy placed the trade
- What regime we were in at entry
- What the outcome was (profit/loss)
- The complete feature state vector

This data writes immediately to a CSV file. Not at end-of-day. *Immediately*, in OnExecutionUpdate and OnPositionUpdate (because you need both to catch manual exits).

That CSV becomes the learning dataset. The next time the strategy loads, it reads every historical trade, recalculates the profit factor matrix for each strategy-regime pair, and updates the filter thresholds.

The child strategies keep trading. The HMM keeps classifying. The profit factors keep improving. Simple in concept. Hell to debug in practice, which is why I need your help.

**What This Means in Live Trading**

Ultimate Bootstrap runs as a single NinjaTrader strategy with three distinct layers:

- **Layer 1: The Observers (ATS Child Strategies)** These are the workers. Each child strategy runs independently —some trade NQ, some ES, some GC. They generate entry signals, place orders, and manage positions. But they don’t decide whether their signal is *worth* taking. That decision happens upstream.
- **Layer 2: The Brain (HMM Engine)** Every bar, the HMM engine calculates the current market state using a feature vector: ATR-normalized price momentum, volume profile, trend alignment across timeframes, whatever features you’ve determined matter for regime classification. It runs these through the Hidden Markov Model to output a single classification: “We’re in State 0, 1, 2, or 3.”
- **Layer 3: The Gatekeeper (Profit Factor Filter)** Before any child strategy’s order reaches the market, it passes through the profit factor matrix. If that cell shows a profit factor above the threshold (mine is 1.2), the copied order goes live. Below threshold? The order is filtered, and the child strategy never knows. My hope is to increase the profit factor threshold as I add more strategies to the forward test.

When the market opens Monday morning, Ultimate Bootstrap doesn’t start from zero. It knows which strategies performed well in different states. It knows this because it remembers Friday. And last week. And last month. The HMM classifies the current state. The profit factor matrix filters the signals. Only the highest-probability trades make it through.

The system is always learning. The strategy is always adapting.

And it never forgets.

#### Where This Goes Next

Ultimate Bootstrap is live. The learning data accumulates daily. The profit factor matrix evolves. But it’s just the beginning.

The Tobacco Plant (HMM with state-specific confidence thresholds) and Expected Value Prediction (probability intervals instead of hard regime classification) APMs are waiting in the wings along with the Time Filter and Contrarian Master APMs. All five APMs will be running this week. Each approaches the same core problem—”Which trades should I take *right now*?”—from different mathematical angles.

And I’ll let you in on a secret. The goal isn’t to find the “best” Portfolio Manager. It’s to run all five and let them compete for allocation dollars, but I’m getting way ahead of myself.

I hope to introduce APM #1: Ultimate Bootstrap (in its final form) to all subscribers by the end of December after testing.
