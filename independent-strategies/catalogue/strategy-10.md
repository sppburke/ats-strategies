# Strategy 10: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-10.md`](../../strategies/strategy-10.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 10 | NQ | Core | live | 50 | 1,518 | 34.8 | 0.79 | -$67,160 | -$1,343 | -$72,550 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 249). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy10`

*Version:* the author's release.

Strategy10 looks for a turn in the Fisher Transform of closing prices, buying above an adjustable level and selling short below it. Longs exit when the indicator falls, and shorts exit when it is flat or rising.

- **Entry rule:** Calculate=Calculate.OnBarClose. The class constructs FisherTransform(Close, 10). A long market entry requires the value two bars ago to exceed the previous value, the previous value to be at or below the current value, and the current value to exceed Variable. A short market entry requires the value two bars ago to be below the previous value, the previous value to be at or above the current value, and the current value to be below Variable. The source evaluates these conditions independently on the primary bar close.
- **Exits:** A falling Fisher Transform submits ExitLong. When IsFalling is false, including an unchanged reading, the strategy submits ExitShort. Both are market exits. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close flattening. The class sets no price stop or profit target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 2. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Variable=0 is the shared integer threshold. The class uses no clock, weekday or P&L filter.
- **Size:** Each entry and exit passes Convert.ToInt32(DefaultQuantity). The class does not assign a value to DefaultQuantity or resize trades after a gain or loss.
- **Documented set-up:** The May 2021 post names NQ, a Fisher period of 10 and a zero threshold. In December 2021 the author described an ES test on 18-range bars with one contract. The March 2021 to March 2022 results sheet lists NQ 36-range and GC 9-range bars, both directions, with a 17:00 Eastern autoclose (16:00 Central) and one-tick secondary data for High-resolution historical fills. The September 2022 master list gives ES 95-minute and NQ 104-minute setups with Variable=0. The author later described switching from range bars to minutes. The Q2 2025 Incubator lists enabled 52- and 88-minute rows with NQ in the instrument column and Variable=0. The November 2026 forward-test book names NQ and gives no chart period or clock window.
- **Needs:** The strategy uses the built-in FisherTransform and IsFalling on the primary bars. The download includes the platform sources for FisherTransform and the MAX and MIN indicators it uses. The released strategy has no AddDataSeries call and requests no separate tick feed.
- **Limits:** The release post describes a strict move away from the previous reading and a rising-only short exit. The source accepts a flat final leg on entry and exits shorts on a flat reading. The order of the four checks is long entry, long exit, short entry, short exit, so a single close can trigger both an entry condition and an exit test. The 88-minute Incubator row has conflicting market labels. Its instrument column says NQ and the separate display-name field indicates 6B.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md:1-5`, `content/strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md:45-73`, `strategies/strategy-10.md:20-41`, `downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs:26-65`, `downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs:67-111`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:19-20`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:107-107`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:113-113`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:72-72`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-4`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:51-51`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:249-249`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:2-5`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:22-24`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:59-61`, `content/ats-research/2021-12-22-do-our-strategies-work-on-the-e-mini/index.md:84-93`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@FisherTransform.cs:40-55`, `content/newsletter/2026-11-05-the-first-100-days-of-the-ats-forward/index.md:4-4`, `content/newsletter/2026-11-05-the-first-100-days-of-the-ats-forward/index.md:48-48`.

**Files.** [`Strategy10.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@MIN.cs).

**The author's published back-tests and sheets.**

26 rows of the author's own result sheets and posts name this class (21 optimization, 3 backtest, 2 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $229,865 | 1.18 | -$7,980 | 17,082 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:20` |
| backtest | GC | 9 range | 2021-03-01 to 2022-03-01 | $93,620 | 1.23 | -$4,970 | 10,129 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:19` |
| optimization | FDAX | 70 Minute | 2021-09-01 to 2022-09-02 | $110,275 | 2.24 | -$10,600 | 179 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 151 |
| optimization | NQ | 104 Minute | 2021-09-01 to 2022-09-02 | $52,085 | 1.32 | -$23,365 | 244 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 113 |
| optimization | ES | 95 Minute | 2021-09-01 to 2022-09-02 | $45,575 | 1.51 | -$10,338 | 251 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 107 |
| optimization | HG | 113 Minute | 2021-09-01 to 2022-09-02 | $33,788 | 1.59 | -$6,363 | 222 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 128 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 23).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 14,713 | -$84,330 | -5.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 52-minute bars; `Variable=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FisherPeriod=10`, `PreTurnBarsAgo=2`, `TurnBarsAgo=1`.
- **To know before running it:** The author used High one-tick fills in the historical range-bar backtest. The study uses High one-minute fills.
- **Comparison with the author's class:** 3,769 identical trades on NQ, 52-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
