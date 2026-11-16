---
title: 'Strategy 101v2: Using AI To Develop Prop Firm Strategies (Part 4b)'
subtitle: The most useful subscriber emails are the ones that make you reread your own code.
date: '2026-05-12'
updated: '2026-05-12'
url: https://automatedtradingstrategies.substack.com/p/strategy-101v2-using-ai-to-develop
slug: strategy-101v2-using-ai-to-develop
post_id: 197347819
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- 101v2
strategies:
- 101v2
wordcount: 1265
comments: 0
reactions: 10
description: The most useful subscriber emails are the ones that make you reread your own code.
cover_image: images/7f5a401c-5875-42fc-bb58-3ec1631e90de_1448x1086.png
downloads:
- file: downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/Strategy 101.zip
  source: https://drive.google.com/file/d/1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/view?usp=sharing
- file: downloads/gdrive/strategy101v2-lic__1EJuXBeW70zpEJagi0Ret_XWtmy4SdP3Y/Strategy101v2_LIC.zip
  source: https://drive.google.com/file/d/1EJuXBeW70zpEJagi0Ret_XWtmy4SdP3Y/view?usp=sharing
---

# Strategy 101v2: Using AI To Develop Prop Firm Strategies (Part 4b)

*The most useful subscriber emails are the ones that make you reread your own code.*

> [Original post](https://automatedtradingstrategies.substack.com/p/strategy-101v2-using-ai-to-develop) · 2026-05-12 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

![](images/7f5a401c-5875-42fc-bb58-3ec1631e90de_1448x1086.png)

A subscriber wrote in last week asking which instrument and timeframe to use for [Strategy 101: Using AI To Develop Prop Firm Strategies: Part 4](../../ats-research/2025-06-08-using-ai-to-develop-prop-firm-strategies-86f/index.md) on his prop account. He was drawn to 101 (presumably) because of the low MAE profile, which matters more on a prop account than almost anywhere else. The question was about settings. The answer turned into a patch for the old Strategy 101 that produced Strategy 101v2.

Here’s a backtest for the period January 4, 2026 through May 12, 2026 for **Strategy 101 (the original)**.

![](images/eb97987b-5516-45df-8e57-8d7e839147af_3114x480.png)

*Optimized on 1 to 90 minute data series, NQ; all other parameters are default.*

Not bad. The best variation here is on the 31 minute bar frequency; it has a net profit of $81K on 110 trades with a profit factor of 1.79.

Here’s a backtest over the same period for **Strategy 101v2 (updated)**.

![](images/88604407-e90c-4798-96a7-d168b609e0df_3140x474.png)

*Optimized on 1 to 90 minute data series, NQ, all other parameters are default.*

The best variation is a 90 minute bar frequency with a net profit of only $6K on 26 trades, but profit factor has jumped to 5.09, the percent profitable is 73% and the max drawdown is ridiculously low at $620, which means you can increase position size to grow net profit.

That said, I view backtests as guidance, not a P&L forecast, so I’m looking forward to seeing what the forward test shows.

#### What Was The Problem?

Inside Strategy 101 there was a single line that looked harmless, but it made all the difference in the world.

<!-- paywall-break: everything below was behind the subscriber paywall -->

```
private double pointValue = 20.0; // $20 per point for NQ
```

That field was used in one place, the trade P&L tally that lives inside the strategy itself. Every time a trade closed, the strategy computed its own running P&L using that hardcoded number. The number is correct for NQ, but wrong for everything else.

#### Why It Matters

NT8 tracks real P&L in the account regardless of what the strategy thinks. The fills are correct. The entries, the exits, the stops, the targets, the breakeven move, the trailing logic; all of it runs off TickSize and adapts to whichever contract you load.

The problem is what gets done with the strategy’s internal P&L number. Three things, all of them risk controls.

- **The daily loss limit.** Default $600. The strategy compares its internal running P&L to that threshold and halts when breached.
- **The consistency target.** The check that prevents one outsized winning day from skewing your account’s profile beyond the firm’s tolerance.
- **The consecutive losses counter.** Whether each trade counts as a loser is decided by the internal calculation.

If the internal P&L is computed at $20 per point on an instrument that is not $20 per point, all three of those controls drift. Sometimes too tight, sometimes too loose.

![](images/3030f3c5-4430-4600-b39b-4f067068c006_1316x600.png)

The worst case is gold. Run 101 on GC with the default loss limit and the strategy does not halt you until you are down $3,000 of real money. That is the opposite of risk management. The micro contracts have the inverse problem. The strategy halts you on a paper cut.

#### The Fix

One change, in two places. Pull the point value live from the instrument instead of hardcoding it.

```
tradePnL = (price - entryPrice) * quantity * Instrument.MasterInstrument.PointValue;
```

That is what NT8 already knows about whatever contract is loaded on the chart. NQ returns 20. MNQ returns 2. GC returns 100. The field that used to hold the constant is gone and the math now follows the contract.

#### A Few Other Things

I also made a handful of other changes in Strategy 101v2 to bring it up to date:

- **Added Trade Direction.** A Trade Direction parameter is now available under Entry Settings. Options are Both, LongsOnly, and ShortsOnly. Default is Both, so existing configurations behave the same. Useful if you have a directional bias for a given session or want to test the long and short books independently.
- **Short trade P&L was recorded with the sign inverted.** The internal P&L calculation used the order name to decide whether the trade was long or short. The auto-generated exit orders from SetStopLoss and SetProfitTarget do not contain “Long” or “Short” in their names, so every short trade fell through to the long-side math. Winning shorts were booked as losses, losing shorts as wins.
- **The “Risk Per Trade Points” parameter was being applied as ticks.** The stop and target math multiplied the parameter by TickSize, which is the price increment per tick, not a points-to-price conversion. On NQ, a setting of 10 was producing a 2.5-point stop. The fix uses the parameter as actual points
- **The trailing stop could move backward.** The trail check compared the new stop to the entry price, not to the current stop. On a pullback after a profitable run, the trail could loosen rather than tighten. The fix compares against the tracked stop and only updates when the move is in the favorable direction.
- **Risk halts did not work in backtest.** The trailing drawdown and consistency target checks both depended on the live account balance, which is not populated during historical processing. The strategy still placed trades and tracked daily P&L correctly, but the prop-firm-specific guardrails sat silent. The fix tracks strategy P&L internally and uses the running peak for the trailing drawdown calculation. Works the same in backtest and live.
- **Trailing drawdown is now a parameter.** Was hardcoded at $2000. Now ranges from $500 to $10,000 to match account size.

#### What To Do

Run a short backtest on your preferred instrument for bar period before forward testing. I’m going to start running 101v2 on a 1 min, 90 min and 1000 tick chart next week.

If you already have the original Strategy101 imported in your workspace, this one will coexist with it. They will not conflict, but they will both appear in your strategy list. If you want to retire the old one, remove it from the Tools → NinjaScript Editor.

Any chart templates or strategy analyzer setups that reference the old Strategy101 will not automatically pick up 101v2. You will need to re-add it where you want it.

One note on coverage. Strategy 101v2 is not built for HG. The point math does not translate cleanly to copper given its tick size and contract structure. Run it on NQ, ES, MNQ, MES, or GC.

---

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/Strategy%20101.zip "source: https://drive.google.com/file/d/1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/view?usp=sharing") to download Strategy 101 (original)

### Click [here](../../../downloads/gdrive/strategy101v2-lic__1EJuXBeW70zpEJagi0Ret_XWtmy4SdP3Y/Strategy101v2_LIC.zip "source: https://drive.google.com/file/d/1EJuXBeW70zpEJagi0Ret_XWtmy4SdP3Y/view?usp=sharing") to download Strategy 101v2 (with all updates)

****NOTE: You will need a license to run 101v2. If** y**ou haven’t received a license** y**et, just send me an email.**

For NT8, download strategies to your desktop or downloads folder; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
