# Strategy unnumbered: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Stddev`

*Version:* the author's release.

Stddev trades both directions on bar-close signals from R-squared and MACD. Each trade has a tick stop and target and can also exit on a MACD crossover or at session close.

- **Entry rule:** On the primary bar close, read the current values of RSquared(Close, 12) and MACD(Close, 12, 26, 9). If R-squared is strictly above 0.75, enter long at market when the MACD line is strictly above both its signal average and 10, or short at market when the line is strictly below both its signal average and −10. Entries use the current relationship between the lines without a crossover requirement.
- **Exits:** Submit a market exit from long when the MACD line crosses above its signal average over a one-bar lookback and the current MACD line is strictly below −10. Exit short at market when the line crosses below its average over one bar and the current MACD line is strictly above 10. Both sides use a limit profit target of Tp=40 ticks and a non-simulated stop-market order of Sl=40 ticks. Opposite entries can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20 and EntriesPerDirection=1. The update returns when BarsInProgress differs from zero or CurrentBars[0] is less than one. The source tests long entry, long exit, short entry and short exit in that order using separate if statements. It has no flat-position check, custom entry window, weekday selection or daily limit.
- **Size:** Each entry and each explicit MACD exit passes Convert.ToInt32(DefaultQuantity). The class supplies no separate size parameter. StopTargetHandling=StopTargetHandling.PerEntryExecution attaches protection per entry execution.
- **Documented set-up:** The source defaults are Diff=5, Sl=40 and Tp=40. It does not specify a market, primary bar type, period or trading window. The 53-minute NQ chart in the December 23, 2024 Strategy 90 post is assigned to Strategy 90, which the download lists separately from Stddev.
- **Needs:** The class uses the built-in RSquared and MACD indicators on Close and plots both. It adds no secondary series and requires no tick series.
- **Limits:** Diff=5 is declared and assigned but never participates in a calculation or order. Despite its class name, the strategy calculates R-squared and MACD and never calls the standard-deviation indicator.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:25-60`, `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:61-85`, `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:87-117`, `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:119-140`, `strategies/strategy-75.md:24-32`, `strategies/strategy-75.md:47-56`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-4`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `strategies/strategy-90.md:44-46`, `content/strategy-descriptions/2024-12-23-automated-trading-strategy-90-a-systematic/index.md:72-72`, `strategies/strategy-105.md:24-29`, `strategies/strategy-105.md:35-43`, `content/newsletter/2025-11-24-automated-trading-strategy-105-the/index.md:2-4`, `content/newsletter/2025-11-24-automated-trading-strategy-105-the/index.md:232-232`, `forwardtest/README.md:6-11`, `forwardtest/README.md:54-57`, `forwardtest/book.csv:1-257`, `downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/src/Strategies/Stddev.cs:26-32`.

**Files.** [`Stddev.cs`](../../downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/src/Strategies/Stddev.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 53 | 2019-01-01 to 2026-11-13 | 7,458 | -$46,945 | -0.96 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `Diff=5`, `Sl=40`, `Tp=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=12`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `RSquaredThreshold=0.75`, `MacdThreshold=10`, `ExitCrossLookback=1`.
- **To know before running it:** No class-specific chart or strategy number published: NQ 30-minute study fallback.
- **Comparison with the author's class:** 10,970 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `ShowcaseFeed`

*Version:* the author's release.

ShowcaseFeed writes each selected simulation account’s unrealized dollar P&L and first open position to showcase_feed.csv. The dashboard builder combines these snapshots with closed-trade history to show realized and floating P&L.

- **Entry rule:** The class submits no entry orders. OnBarUpdate calls WriteFeed only in State.Realtime when at least 55 seconds have elapsed since the previous write attempt.
- **Exits:** There are no exit orders, stops or targets. IsExitOnSessionCloseStrategy=false.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The helper checks the local clock at each real-time bar close, skips elapsed times below 55 seconds and records the time before attempting the write. Regardless of which account hosts the helper, it scans Account.All and includes each account whose name starts with SimAccount or SimPM. The code has no trading window.
- **Size:** The helper has no order quantity. It reports the quantity and master instrument of the first position whose Quantity != 0, prefixing long quantities with a plus sign and other open quantities with a minus sign.
- **Documented set-up:** The July 25, 2026 instructions say to enable ShowcaseFeed on a one-minute NQ chart on a simulation or demo account. The July 23 source comment permits any chart and asks for one instance. The dashboard refreshes every five minutes and can show closed trades alone if the feed is omitted.
- **Needs:** The helper reads NinjaTrader Account.All, AccountItem.UnrealizedProfitLoss in Currency.UsDollar, and each account’s Positions collection. It has no indicator or secondary series and requests no tick data. It writes showcase_feed.csv under Core.Globals.UserDataDir, where the downstream showcase_build.py uses it for dashboard reporting.
- **Limits:** The dollar figure covers the whole account while the position text describes only the first nonzero position. If a P&L or position read throws, its field keeps its initial value of zero or flat. The write creates a temporary file, deletes the previous CSV if present and moves the temporary file into its place. File-operation exceptions are logged.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:2-4`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:25-28`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:105-107`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:119-130`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:1-26`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:28-51`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:53-76`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:78-84`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/showcase_build.py:216-236`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/showcase_build.py:645-658`.

**Files.** [`ShowcaseFeed.cs`](../../downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

No optimized version: the class writes a file for the author's showcase website and sends no orders (its own Description says so).
