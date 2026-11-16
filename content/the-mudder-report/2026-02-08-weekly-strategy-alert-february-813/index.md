---
title: 'Weekly Strategy Alerts: February 8–13, 2026'
subtitle: CPI almost never lands on a Friday—this week it does.
date: '2026-02-08'
updated: '2026-02-08'
url: https://automatedtradingstrategies.substack.com/p/weekly-strategy-alert-february-813
slug: weekly-strategy-alert-february-813
post_id: 187282782
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1405
comments: 0
reactions: 5
description: CPI almost never lands on a Friday—this week it does.
cover_image: images/3ea1e899-f7ab-4733-a47f-ffc2e9da7120_1781x881.png
---

# Weekly Strategy Alerts: February 8–13, 2026

*CPI almost never lands on a Friday—this week it does.*

> [Original post](https://automatedtradingstrategies.substack.com/p/weekly-strategy-alert-february-813) · 2026-02-08 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

As you all know, I’ve been testing a weekly model for alerts. The current model selects strong candidates based on historical performance and current events/anomalies.

An anomaly, in the way I use it here, is a statistically recurring deviation from what random market behavior would predict. These aren’t one-off surprises—they’re **patterns that keep showing up in the forward test data when they theoretically shouldn’t if markets were perfectly efficient.**

I track several categories:

- **Time-of-day anomalies** are intraday patterns baked into market microstructure. The 11 AM Reversal is the flagship example—a measurable performance cliff that occurs when the European session overlap ends and US-only flow takes over. These tend to be the most persistent because they’re driven by structural mechanics rather than sentiment.
- **Calendar anomalies** are patterns tied to specific days-of-week or days-of-month. Week-2 Strength and Mid-Month Strength fall here. These likely reflect institutional rebalancing flows, options expiration cycles, and systematic fund activity that clusters around predictable dates.
- **Event-driven anomalies** are behavioral signatures the market leaves around scheduled economic releases—NFP, CPI, FOMC. I’m not predicting the number. I’m trading the *shape* of the market’s reaction: positioning ahead, whipsaw during, directional resolution after.

Every anomaly is derived ***empirically*** from my own Incubator and Forward Test data. They’re filtered through strategies I actually run.

One important caveat: not all anomalies are created equal. Some patterns are structural and rock-solid. Others are regime-dependent and shift year to year or even week to week. The alerts below are listed in order of persistence.

## This Week’s Active Anomalies

These are the alerts for February 8–13, 2026.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### High Confidence

**Intraday 11 AM (EST) Reversal—** The strongest and most persistent anomaly. In Q1 2026, the 11 AM reversal has fired on 20 out of 22 trading days—a **91% recurrence rate**, up from the 81% we tracked in 2025. The numbers are stark: the 9–10 AM window averages $408/trade, then drops 37% to $257/trade by 11 AM–noon. Peak-to-trough from 9 AM to noon is a 46% decline in per-trade performance. This is structural, driven by the end of European overlap and the natural exhaustion of morning momentum. It’s real, and it’s getting ***more*** reliable.

![](images/3ea1e899-f7ab-4733-a47f-ffc2e9da7120_1781x881.png)

**Overnight Session Edge (12–4 AM)—** The overnight window continues to outperform at $322/trade, well above the midday trough. Low-noise, institutional-flow-driven environment. Strategies that operate here benefit from thinner order books and cleaner directional moves.

**Close Session Edge (3–4 PM)—** The 3–4 PM close window averages $344/trade—a 31% premium over the midday session ($262/trade). End-of-day positioning, MOC flows, and portfolio rebalancing create tradeable structure.

### Moderate Confidence

**Week-2 Strength (Feb 8–13)—** This was one of our strongest anomalies in 2025, where days 8–14 generated +$269K in the Forward Test. In Q1 2026, it’s more muted—Week 2 averages $279/trade versus $319 for other weeks. The edge may be regime-dependent rather than structural. I’m keeping it in the model, but at reduced conviction. Think of it as a mild tailwind rather than a strong catalyst.

**NFP Day Volatility (Wed, Feb 11)—** Nonfarm Payrolls delayed from Feb 6 due to the government shutdown. Interestingly, Wednesday mornings have actually been strong in Q1 2026 ($458/trade for the 8–11 AM window), but that’s *without* a major data release injecting noise. A delayed NFP is a different animal—the 8:30–11 AM window will be whipsaw territory. I’ll be treating the morning as a volatility event and the afternoon as the real session.

**CPI Day Reversals (Fri, Feb 13)—** January CPI release, displaced from its original Feb 11 date due to the government shutdown. This matters because **CPI almost never lands on a Friday**—BLS typically schedules it Tuesday through Thursday. Most traders operate on the heuristic that "CPI is never on a Friday," which means positioning and risk management playbooks aren't built for this.

### Strong Strategy Candidates

**S3 (NQ, long-biased):** Strongest performer in both FT1 and FT2 at $375/trade. Nturally operates outside the worst 11 AM hours. Use all week at full size. Lean into overnight (12–3 AM) and close (3–4 PM) sessions where the high-confidence anomalies stack.

**S6 (NQ):** $1,028/trade on a Range crossover with parabolic stop. Running at $2,781/trade in the Incubator this quarter (48 trades, 100% WR). Use Mon–Thu at full size. Reduce or disable Friday—CPI morning volatility could trigger parabolic stops prematurely. The parabolic stop mechanism accelerates into noise, and CPI mornings are pure noise.

**S12 (NQ):** $298/trade. Good momentum capture. Use all week, but lighter on Wed/Fri mornings around data releases. This strategy should benefit from any residual Week-2 trending conditions, even at reduced confidence.

### Tactical Add-Ons

**S77 74m/70m (NQ):** FOSC + MACD on longer timeframes. Only 4 trades so far, but all winners. Low-frequency, high-conviction setups—leave on all week and let them find entries naturally. The percent-based stops (1% SL / 3% TP) scale with volatility, making them naturally resilient to data-day moves.

**S54 (NQ):** OBV + dual MACD with 3:1 R:R. Use as an 11 AM mean-reversion tool across the week. The volume-price confluence signal should be especially informative around NFP and CPI releases when volume spikes are genuine rather than algorithmic noise.

### Always-On: The Scalpers

**S89 GC and S89 HG:** Tick-based scalpers on Gold and Copper. These run independently of equity events. Keep them on all week—metals often benefit from the volatility spillover around NFP/CPI without the directional whipsaw that hits NQ.

### Strategies to Reduce This Week

**S6 on Friday (Feb 13):** CPI morning volatility + end-of-week positioning creates unfavorable conditions for a range-crossover system. Parabolic stops accelerate into noise.

**All NQ strategies Wed 8:30–11 AM (Feb 11):** NFP window. The morning session is already where the 11 AM reversal begins its decline—a delayed payrolls report amplifies that structural weakness. Resume normal entries after 11 AM once the reversal pattern reasserts.

### Best Confluence Windows

**Mon–Tue overnight (12–3 AM):** Overnight edge (high confidence) + Pre-NFP drift positioning = solid setup. The overnight session’s clean flow environment should amplify any pre-employment directional bias.

**Thu–Fri afternoon (3–4 PM):** Close session edge (high confidence) + Post-NFP trend resolution. Once the market has digested employment data, the close session’s structural flows should provide clean directional entries.

**Wed afternoon (after 11 AM):** The 11 AM reversal (91% recurrence) means the post-reversal window is the real trading session on NFP day. Let the dust settle, then ride the structural bounce.

### Worst Window

**Wed Feb 11, 8:30–11 AM:** NFP release collides with the 11 AM reversal’s approach. This is not a *be careful* window. This is a *flatten NQ exposure* window.

### Final Words…

This anomaly model is a work in progress. I track what the data tells me, update confidence when the data shifts, and avoid falling in love with patterns that stop working. The 11 AM reversal has earned its place. The calendar anomalies are on probation.

There’s a lot in the pipeline. Look for an APM and Live Test update later on this week. I’m also working on a post to help manual traders. Stay focused. The sharks are out.

---

If you have any questions feel free to reach out directly: \
Contact [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
