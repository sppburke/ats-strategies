# Strategy 9: the author's open-source classes

Written 2026-11-30 05:07 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-9.md`](../../strategies/strategy-9.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 9 | NQ | Core | armed | 114 | 102 | 47.1 | 1.37 | $56,720 | $498 | -$38,510 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 12). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy9`

*Version:* the author's release.

Strategy9 submits market entries when the Fisher Transform of closing prices crosses its integer midpoint. An opposite signal reverses the position, and native session-close handling can flatten it.

- **Entry rule:** Calculate=Calculate.OnBarClose. On the primary bar close, CrossAbove(FisherTransform(Close, 10), Middle, 1) calls EnterLong at market. The next, independent check uses CrossBelow(FisherTransform(Close, 10), Middle, 1) to call EnterShort at market. Each checks for a crossing over the last bar, so merely touching the threshold or continuing on the same side does not trigger an entry.
- **Exits:** The managed entry in the opposite direction reverses the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session exit. The class issues no separate price stop, profit target or timed intraday exit.
- **Filters and limits:** The code returns when BarsInProgress != 0 or CurrentBars[0] < 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Middle=0 is the only strategy input and accepts integers from -10 through int.MaxValue. Both directions are active, with no entry clock or P&L limit.
- **Size:** Both market entries use Convert.ToInt32(DefaultQuantity) and an empty signal name. The class reads NinjaTrader’s configured order quantity, with no explicit contract count assigned in the source.
- **Documented set-up:** The original post specifies crosses of zero and refers readers to the latest performance chart for the data series. The March 2021–March 2022 sheet uses NQ 36-range bars in both directions and gives an autoclose of 17:00 Eastern (16:00 Central). September 2022 contract rows list periods 78 on NQ and 81 on ES with Middle=0. In November 2022 the author also listed MGC on 118-minute bars. The April 2022–April 2023 sheet lists FDAX 55-minute and NKD 45-minute bars. The Q2 2025 Incubator names Strategy9 on NQ 03-25, 73-minute bars with Middle=0 and gives no intraday window. In July 2026 the same-number deployment used NQ 73-minute bars from 07:30 to 11:15 Central.
- **Needs:** NinjaTrader’s FisherTransform uses the current closing price, rolling MAX and MIN over 10 bars, and the prior smoothed values. The strategy adds no secondary data series or tick-data input. The 2022 and 2023 backtest sheets report a secondary one-tick series for historical fills. The author describes using this series through the Analyzer’s High order fill resolution.
- **Limits:** The 2026 deployment table identifies the strategy by number. Its intraday window cannot be set in this original class.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-9/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-9/index.md:45-55`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-9/index.md:61-65`, `strategies/strategy-9.md:28-35`, `strategies/strategy-9.md:70-79`, `downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Strategies/Strategy9.cs:26-56`, `downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Strategies/Strategy9.cs:58-87`, `downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Strategies/Strategy9.cs:89-98`, `downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Indicators/@FisherTransform.cs:29-56`, `downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Indicators/@FisherTransform.cs:59-89`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:18-18`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:75-75`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:79-79`, `content/the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md:35-35`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:20-21`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-1`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:8-8`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:45-45`, `content/the-mudder-report/2025-09-19-the-mudder-report-q3-ended-up-154k/index.md:160-166`, `content/the-mudder-report/2025-10-19-mudder-report-and-ats-alerts-update-118/index.md:183-187`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`.

**Files.** [`Strategy9.cs`](../../downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Strategies/Strategy9.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-9-nt8__17WnUzbxA9zvCvPslYj3qiq7kXDcFESh4/src/Indicators/@MIN.cs).

**The author's published back-tests and sheets.**

28 rows of the author's own result sheets and posts name this class (21 optimization, 6 backtest, 1 forward test), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 55 minute | 2022-04-01 to 2023-04-01 | $91,450 | 1.46 | -$13,600 | 295 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:20`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 21 |
| backtest | NKD | 45 minute | 2022-04-01 to 2023-04-01 | $10,325 | 1.32 | -$6,000 | 168 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:21`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 22 |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $150,805 | 1.06 | -$32,355 | 15,982 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:18` |
| optimization | NQ | 78 Minute | 2021-09-01 to 2022-09-02 | $110,955 | 1.35 | -$22,970 | 320 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 79 |
| optimization | FDAX | 64 Minute | 2021-09-01 to 2022-09-02 | $72,975 | 1.46 | -$19,400 | 235 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 117 |
| optimization | CL | 119 Minute | 2021-09-01 to 2022-09-02 | $53,780 | 1.51 | -$15,840 | 197 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 141 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 26).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 14,011 | -$185,505 | -5.34 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 73-minute bars; `Middle=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FisherPeriod=10`, `LongCrossLookback=1`, `ShortCrossLookback=1`.
- **Comparison with the author's class:** 2,850 identical trades on NQ, 73-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy9_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

At its defaults, the strategy trades crossings of a 10-bar Fisher Transform through zero during the configured window. With both directions enabled, a crossing against an open position reverses it, and an outside-window bar close can flatten it.

- **Entry rule:** On a primary bar close inside the window, CrossAbove(FisherTransform(Close, 10), Middle, 1) and Direction != TradeDir.Short submit EnterLong(Quantity, ""). The separate check CrossBelow(FisherTransform(Close, 10), Middle, 1) and Direction != TradeDir.Long submits EnterShort(Quantity, ""). Middle=0. Each native cross looks back one bar, so remaining above or below the level alone supplies no new signal. Both entries are market orders. The code evaluates the long condition first.
- **Exits:** A permitted opposite market entry reverses. On each outside-window bar close, FlattenAtWindowEnd=true and a non-flat position cause ExitLong() for a long or ExitShort() for a short, followed by a return. Turning off window flattening skips that exit request. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the separate native session exit. The class sets no price stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. OnBarUpdate returns for BarsInProgress != 0 or CurrentBars[0] < 1. EnableTimeFilter=true reads ToTime(Time[0]). When StartTime <= EndTime, a bar is eligible when now >= StartTime and now < EndTime. For an overnight window it requires now >= StartTime or now < EndTime. Equal endpoints admit no bar. Turning off the time filter admits every bar time. Direction=TradeDir.Both permits both sides. TradeDir.Long suppresses shorts and TradeDir.Short suppresses longs.
- **Size:** Quantity=1 is passed to both market entries. Its integer range starts at one.
- **Documented set-up:** The Q3/Q4 2026 deployment uses NQ 73-minute bars, StartTime=73000 and EndTime=111500 on the US Central platform clock. The source sets Middle=0, EnableTimeFilter=true, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The source also sets OrderFillResolution=OrderFillResolution.Standard and Slippage=0.
- **Needs:** The class uses the native FisherTransform with Close and a period of 10. Its only input series is the primary series. The source adds no secondary series or tick-data dependency.
- **Limits:** The platform clock determines window membership. With the time filter and window flattening enabled, the first 73-minute bar close outside the window triggers a flatten request if a position is still open. That close can fall after 11:15. Applying the class to a market other than NQ prints a warning and execution continues. The source specifies when to submit market orders and delegates fills to NinjaTrader.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-9.md:25-25`, `strategies/strategy-9.md:35-35`, `strategies/strategy-9.md:71-71`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:105-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:45-45`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs:13-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs:22-54`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs:56-79`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs:81-108`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs:110-139`.

**Files.** [`Strategy9_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 73 minute | 2026-07-19 to 2026-07-24 | -$2,900 | 0.00 | $2,900 | 1 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 73 | 2019-01-01 to 2026-11-13 | 578 | -$40,530 | -0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 73-minute bars; `Middle=0`, `EnableTimeFilter=true`, `StartTime=73000`, `EndTime=111500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FisherPeriod=10`, `CrossLookback=1`.
- **To know before running it:** The window uses the NinjaTrader platform clock in US Central. The source prints an advisory on instruments other than NQ, including ES and the micros.
- **State:** installed; the trade-list comparison with the author's class is queued.
