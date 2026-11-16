---
title: 'Automated Trading Portfolio Filters Ranked: From $319K to $696K (2025 Forward Test) '
subtitle: Here’s what I learned from a year of forward testing, and how I'm going to apply it in Q1
date: '2025-12-15'
updated: '2025-12-16'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-portfolio-filters
slug: automated-trading-portfolio-filters
post_id: 180953652
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2254
comments: 0
reactions: 4
description: Here’s what I learned from a year of forward testing, and how I'm going to apply it in Q1
cover_image: images/28e8f941-9028-4716-915b-6046c6e58e61_1010x886.png
---

# Automated Trading Portfolio Filters Ranked: From $319K to $696K (2025 Forward Test) 

*Here’s what I learned from a year of forward testing, and how I'm going to apply it in Q1*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-portfolio-filters) · 2025-12-15 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

***Last week I shared [updates](../../the-mudder-report/2025-12-07-the-mudder-report-and-eoy-project/index.md) with you on the:***

- **VPS experiment**
- **LLM-created strategy performance**
- **New model for strategy alerts that will start in January.**
- **Forward Test Completion: 75% complete; resuming in spring.**

I’m currently building the Q1 2026 Forward Test, preparing for a Live Test starting in January, and developing an army of Automated Portfolio Managers (APMs) that require performance logic. All three benefit from a rigorous analysis of this year’s Forward Test results. For those who are new to automated trading, a forward test uses live data on simulated accounts. A backtest uses historical data on a simulated trading engine, so there’s a lot that can go wrong.

This is an analysis of 2025’s YTD Forward Test data. Preliminary analysis identified a portfolio of Core Strategies that performed fairly well over the year, but we can do better.

#### Structural vs Rotational Filters

Individual automated trading strategies fail—that’s inevitable. Portfolios diversify that risk, but they can’t protect you from regime shifts that hit everything at once. That’s where portfolio filters come in. They’re not about picking better strategies; they’re about knowing when to step back from all of them.

Strategy selection asks *which one*? Portfolio filtering asks *should I be trading at all*?

Over the last quarter we’ve examined numerous portfolio filters: time of day, day of week, session-based, momentum, HMM states, and contrarian logic. Today, I’m sharing how these filters performed over the entire year and how I’ll be changing the Forward Test portfolio in Q1 of 2026 based on what I’ve learned.

First, let me give you the headlines, then we’ll dig into the details.

**Filters fall into two categories: structural and rotational.** Structural filters are tied to institutional money flows and remain persistent across different market regimes. Rotational filters (like day-of-week) flip with algorithmic discovery and crowding.

**The Q4 drawdown was a regime shift, not a calendar effect.** Using Hidden Markov Model analysis, I discovered that 76% of Q4 days were in a DANGER state versus only 14% pre-Q4. The market regime changed. The calendar didn’t.

**Overnight entries dominate.** Trades entered between 12-3am CST produced $417/trade—the highest of any session.

**One filter stands above all others.** Here’s a comparison of the baseline Forward Test performance which is currently up $319K YTD (gray), compared to the use of Calendar based filters (blue), HMM-based filters (pink), and Momentum based filters (green). Momentum beats.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/5c1500df-5d85-4f7d-9332-e91de143bfeb_864x781.png)

A simple momentum rule produced $696K. It actually beats the full HMM model, and you can implement it in ten lines of code. I’ll show you the exact logic in a moment.

As the chart below shows, the best performing filter by net profit is Momentum, however, the best performing filter based on efficiency is a hybrid filter based on both Calendar AND Momentum features.

![](images/fc8b4685-201e-479a-9567-4476a0a565fa_826x768.png)

> A Note on Methodology:
>
> All session and calendar analysis in this post is based on trade *entry* time, not exit time. This matters because entry time is when you make the decision to trade. For newer traders: if you’re building calendar filters, make sure you’re filtering on when you would actually take the trade, not when it happens to close.

#### The Core Group

Let me take a few steps back to show where we are. The Forward Test Core Group has been running all year, with strategies rotating in and out based on performance. Here are a few strategies from the current lineup:

![](images/9f5e7f98-1d2e-4cc3-8f11-d3ab3b07e56b_906x432.png)

This is the Core Group’s YTD Equity Curve.

![](images/6e25990f-6138-4bf2-aae5-f513428af5cd_1781x1012.png)

Last week the Forward Test made +$39K on 117 trades. Strategy42 (ES) had a standout performance, catching Thursday’s CPI crash perfectly with +$24K on just 3 trades. Strategy3 (NQ) added another $14K.

**The Full Year: $318,938** across 2,815 trades.

At its peak on October 15th, we hit **$434,816**. Then Q4 happened.

The portfolio gave back $116K from that peak. This sent me hunting for answers.

What could have protected that capital? What patterns held up, and which ones failed?

#### The Day-of-Week Pattern

I’ll start with what *didn’t* work.

In Q3, I found strong day-of-week patterns. Monday and Tuesday were crushing it. Wednesday was solid. Friday was slightly negative.

Then Q4 arrived, and everything reversed. The pattern completely inverted.

This is the danger of rotational patterns. They’re not wrong—they’re real patterns that exist for a reason, but they rotate with edge discovery.

![](images/28e8f941-9028-4716-915b-6046c6e58e61_1010x886.png)

Day-of-week patterns are *algorithmic artifacts*—they emerge from how other traders and bots behave. When traders discover that Monday is bullish, they pile in. That buying pressure gets arbitraged away. Then contrarian algos exploit the crowding and the edge rotates. Here’s a chart of what happened to the Core Strategies coming into Q4 and how the pattern flipped.

![](images/0754fbd2-1314-4a82-b1b7-c3b8d4cc7b79_1781x886.png)

Structural patterns, however, are tied to *market mechanics that **can’t be arbitraged*****.**

Examples include the following:

- **Entry Session (Overnight)**: Works because of time zones. You can’t arbitrage away the fact that Tokyo trades before New York.
- **Week of Month (Week 2)**: Works because of fund rebalancing schedules, options expiration (3rd Friday), and payroll cycles. These are regulatory and operational. Funds ***have*** to rebalance, options ***have*** to expire.
- **Regime/Momentum**: Works because losses breed losses. Margin calls force selling. Fear spreads. This is behavioral physics, not a discoverable pattern.

Day-of-week is *when traders choose to act*—that’s gameable. Session and week-of-month are *when markets structurally function*—that’s fixed. The lesson isn’t that day-of-week is useless. The lesson, as we’ve learned throughout the year, is that you can’t hardcode it. You have to monitor it, watch for crowding, and be ready for the rotation.

#### Entry Session: The Overnight Edge

Now let’s look at a filter that actually worked.

When I analyzed performance by entry session, a clear winner emerged: overnight entries (12am-3am CST) produced +$176,274 on 423 trades. That’s $417/trade—more than double the portfolio average.

Here’s the full breakdown:

![](images/1619b027-0f4e-4001-9453-c7ac82bff264_906x378.png)

The overnight session works because it captures global momentum before US markets add noise. European institutional flows, Asian session movements—all of that gets incorporated into overnight prices. By the time US traders wake up, the trend is often established. So this is one of the cleanest filters in the pack. Here’s a view that better illustrates this point:

![](images/4e72748d-4c35-498d-b415-e2717ad61ba5_838x784.png)

Now here’s the critical question: do these patterns hold across the year?

I checked Pre-Q4 versus Q4 performance:

- **Overnight**: +$96K (Pre-Q4) → +$81K (Q4) ✓ Stable
- **Close RTH**: +$10K (Pre-Q4) → +$6K (Q4) ✓ Stable
- **Globex Evening**: -$56K (Pre-Q4) → -$31K (Q4) ✓ Stable (still bad)
- **Morning RTH**: +$168K (Pre-Q4) → -$10K (Q4) ✗ Flipped
- **Pre-Market**: +$88K (Pre-Q4) → -$48K (Q4) ✗ Flipped

Overnight, Close, and Afternoon stayed consistent. Morning RTH and Pre-Market flipped from positive to negative in Q4. This suggests the overnight edge is structural—it’s tied to how global markets work, not to a temporary pattern that will rotate away. Globex Evening is also structural, just in the negative direction. It’s consistently bad.

#### Week of Month: Institutional Flows

Week of month is a another filter that worked. Week 2 dominates at $377/trade. That’s more than 3x the portfolio average. Here’s a full breakdown by P&L:

![](images/b60d2df2-c356-4431-8798-be7eef9126b7_906x325.png)

This is institutional mid-month activity. Options expiration falls in week 3 (third Friday). Fund rebalancing often happens mid-month. Payroll effects hit around the 15th. All of this creates directional moves that trend-following strategies can capture.

Weeks 4 and 5 are the opposite. Month-end rebalancing creates choppy, mean-reverting conditions. Core Strategies got whipsawed.

The good news: this pattern held in both Pre-Q4 and Q4. Week 2 stayed positive. Week 5 stayed negative. That’s the hallmark of a structural effect.

#### Hidden Markov Model: Detecting Regime Shifts

Here’s where it gets interesting.

Calendar filters help, but they don’t explain why Q4 was so brutal. The structural patterns held —Overnight was still positive, Week 2 was still good. So why did the portfolio give back $116K?

The answer is regime.

I applied a 4-state Hidden Markov Model to the daily P&L data. Without getting too deep into the math, an HMM looks at your daily results and identifies hidden *states* that explain the patterns. Think of it like this: some days feel like everything works. Other days feel like nothing works. The HMM quantifies that feeling.

The model found four distinct regimes:

- **STRONG (15% of days)**: Average daily P&L of +$15,730. Win rate of 71%. These are the days when everything clicks. Total contribution: +$598K.
- **GOOD (50% of days)**: Average daily P&L of +$1,151. Win rate of 53%. Normal, slightly positive days. Total contribution: +$150K.
- **WEAK (8% of days)**: Average daily P&L of -$3,228. Win rate of 55%. Transitional—often between GOOD and DANGER. Total contribution: -$65K.
- **DANGER (28% of days)**: Average daily P&L of -$4,918. Win rate of 36%. These are the days when nothing works. High activity, poor results—classic overtrading into losses. Total contribution: -$364K.

In Pre-Q4 (200 trading days), only **14%** were DANGER days.

In Q4 (62 trading days), **76%** were DANGER days.

The market shifted into a persistent danger regime. It wasn’t that the calendar patterns failed—they were still working. It’s that the underlying market regime changed, and every session was affected.

#### Momentum Based Filters

I also looked at Momentum as a filter. To my surprise, the ‘Momentum Only’ rule outperforms the full HMM stack by ~$14K. Here’s the rule:

1. At the end of each day, note your portfolio’s total P&L
2. Average the last 5 days
3. If that average is below -$1,000, you’re in DANGER—stop trading or cut size dramatically
4. If it’s above +$6,000, you’re in STRONG—trade with confidence
5. Otherwise, trade normally.

It’s hard to believe that’s the entire regime detection system. One number. Three states.

#### Filter Performance: The Final Ranking

Let’s put all the filters side by side for a final comparison:

![](images/ab493565-2239-4bf7-8359-fe4b9f073d95_906x486.png)

**Momentum Only ($696K) beats the full HMM ($683K).**

How is that possible? The simple momentum rule catches 77% of the DANGER days that the full HMM identifies, but it avoids false positives where the HMM overcalls danger. The net result: slightly better total performance with dramatically simpler implementation.

The best $/trade comes from Calendar + HMM ($846), but the best total P&L comes from Momentum Only. It depends on your objective—maximum total return or maximum efficiency per trade.

Is it possible to think about these filters as cycles? If so, are they predictive? That’s a question I’ll be answering in an upcoming post.

#### Q1 2026: What I’m Watching

Based on 2025 data, here’s my playbook for Q1:

**Hardcoded Rules (Structural):**

- Avoid Globex Evening entries (5-11pm EST). No exceptions.
- Favor Week 2 (days 8-14) entries.
- Reduce or skip Week 4-5 (days 22-31).
- Monitor 5-day rolling P&L daily. If it drops below -$1K, reduce size dramatically or stop trading.

**Monitoring (Rotational):**

- Day-of-week patterns will likely flip again. Friday dominated Q4—expect that edge to get crowded and rotate.
- Watch for Monday recovery as capital flows shift.
- Don’t hardcode any day-of-week rules. Just watch.

**Best Confluence Windows:**

- Days 8-14 + Overnight entry + 5-day P&L > $6K = Maximum allocation
- Days 22-31 + Globex Evening + 5-day P&L < -$1K = No trades

#### Conclusions: Putting It All Together…

**Overnight entries are the sweet spot.** +$176K at $417/trade, consistent across all periods. The best time to enter is when most people are asleep.

**Globex Evening is structural poison.** -$87K across 1,057 trades, consistent across all periods. There’s no regime where it works. Just avoid it.

**Week 2 captures institutional flows.** +$269K at $377/trade. Mid-month rebalancing and options expiration create trends my strategies can ride.

**Day-of-week is a trap.** Patterns reversed completely between Pre-Q4 and Q4. The edge discovery cycle means today’s best pattern is tomorrow’s crowded trade. Don’t hardcode.

**A simple momentum rule beats complex models.** Tracking 5-day rolling P&L and avoiding trades when it drops below -$1K produced $696K—better than the full HMM. Simpler wins.

**Q4 was a regime shift, not a calendar failure.** 76% DANGER days versus 14% pre-Q4. The calendar patterns still worked—the market regime changed around them.

The path forward: combine structural calendar filters with HMM regime detection, while monitoring rotational patterns for signs of crowding. That’s the thesis I’m taking into 2026.

Look for upcoming posts on finding market alignment between structural and rotational filters, and a quick update on Incubator strategies and which ones I’ll be including in Q1.

Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**
