# Strategy 39: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-39.md`](../../strategies/strategy-39.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 39 | ES | Incubator | armed | 113 | 16 | 31.2 | 0.58 | -$7,362 | -$65 | -$9,688 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 185). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy39_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 39 trades opposing MACD and signal-line crosses when the signal line is at an extreme. The enhanced edition adds direction and order-size controls and trades throughout the chart session.

- **Entry rule:** On each primary bar close, the strategy checks the signal-line value MACD1.Avg[0]. If it is strictly below MACDMinimum and the MACD line crosses above its signal line with a one-bar lookback, EnterShort(Quantity, "") submits a market order when Direction permits shorts. If the signal line is strictly above MACDMaximum and the MACD line crosses below it with a one-bar lookback, EnterLong(Quantity, "") submits a market order when Direction permits longs. The conditions do not require a flat position.
- **Exits:** ExitShort submits a market exit when the MACD line crosses below ShortMACDexit within one bar. ExitLong submits a market exit when the line crosses above LongMACDexit within one bar. Both use Quantity and empty order and entry-signal names. Each close evaluates short entry, short exit, long entry, then long exit as four separate conditions. Direction gates only entries. IsExitOnSessionCloseStrategy=false allows positions to remain open across sessions. The class submits no protective stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. OnBarUpdate returns when BarsInProgress differs from zero or CurrentBars[0] is below one. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no intraday time gate or weekday filter. A primary instrument other than ES triggers an informational message during data loading and proceeds to the same trading logic.
- **Size:** Quantity=1 is the default, and its minimum is one contract. Each entry uses Quantity and each explicit exit uses Convert.ToInt32(Quantity). Direction=TradeDir.Both allows both entries. The other selections are TradeDir.Long and TradeDir.Short.
- **Documented set-up:** The December 2021 release described 36-range bars with the signal-line extremes at +12 and −18 and both MACD exits at zero. The performance sheet for the year ending March 1, 2022 identifies the original market as NQ. The August 2023 portfolio listed the base strategy on ES 10-minute bars with two contracts. The Q2 2025 incubator sheet listed RTY 60-minute and ES 20-minute bars, both with the same four MACD levels. In July 2026 the Q3/Q4 table specified ES 20-minute bars, both directions and all-session trading in US Central for the enhanced class. The v4 defaults are MACDMaximum=12, MACDMinimum=-18, LongMACDexit=0, ShortMACDexit=0, Quantity=1 and Direction=TradeDir.Both. The MACD calculation uses close prices and lengths 12, 26 and 9.
- **Needs:** The strategy uses the native NinjaTrader MACD on the primary close and displays it on the chart. It adds no data series. For historical fills, OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 request single-tick data.
- **Limits:** The July 10 release post is absent from the archive. The July 11 post records the release and the July 16 post documents v4. The deployment table gives the market, bars, side and window. The Live Strategy Book also lists this ES deployment as all-session Central. The July 16 release note gives the one-contract default. The enhanced class's four MACD levels come from the packaged source.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:2-5`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:65-79`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:83-105`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:37-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:111-115`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:117-122`, `strategies/strategy-39.md:28-33`, `strategies/strategy-39.md:46-48`, `strategies/strategy-39.md:71-77`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:64-64`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:11-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:29-64`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:66-85`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:87-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:117-144`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:51-51`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-166`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:35-36`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174-174`.

**Files.** [`Strategy39_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 20 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 20 | 2019-01-01 to 2026-11-13 | 284 | $37,455 | 0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 20-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=0`, `ShortMACDexit=0`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `ShortEntryCrossLookback=1`, `ShortExitCrossLookback=1`, `LongEntryCrossLookback=1`, `LongExitCrossLookback=1`.
- **To know before running it:** Needs tick data: the source requests High historical order fill resolution at one tick. Signals run on primary bar closes. On NQ, MNQ and MES the source prints an intended-instrument warning at data loading. Trading continues.
- **Comparison with the author's class:** 1,892 identical trades on NQ, 20-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy39`

*Version:* the author's release.

Strategy 39 buys downward MACD crosses in the upper extreme and sells upward crosses in the lower extreme. The MACD line crossing a separate exit level closes each side, and positions can carry across sessions.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy reads the current signal average of MACD(Close, 12, 26, 9). If MACD1.Avg[0] < MACDMinimum and the MACD line crosses above its average within one bar, it submits a short market entry. If MACD1.Avg[0] > MACDMaximum and the line crosses below its average within one bar, it submits a long market entry. The defaults are MACDMinimum=-18 and MACDMaximum=12.
- **Exits:** A one-bar cross below ShortMACDexit=0 by the MACD line submits a short market exit. A one-bar cross above LongMACDexit=0 submits a long market exit. The four independent tests run in the order short entry, short exit, long entry, long exit. Orders use empty signal names. The source sets IsExitOnSessionCloseStrategy=false and defines no stop-loss or profit-target orders.
- **Filters and limits:** The code returns on secondary-series updates or when CurrentBars[0] < 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Entries have no clock, weekday or flat-position filter.
- **Size:** Both market entries and both market exits pass Convert.ToInt32(DefaultQuantity). The platform's default order quantity supplies the size for each side.
- **Documented set-up:** The December 2021 release and its source specify NQ 36-range bars with MACDMaximum=12, MACDMinimum=-18, LongMACDexit=0, ShortMACDexit=0 and IsExitOnSessionCloseStrategy=false. The author suggested entry levels of 6 and -9 for an 18-range chart. The August 2023 portfolio listed ES 10-minute bars and two contracts. The Q2 2025 incubator lists the four source thresholds on ES 20-minute and RTY 60-minute bars. The July 2026 roster lists Strategy 39 on ES 20-minute bars, both directions, all-session.
- **Needs:** The source uses the built-in NinjaTrader MACD on primary Close and adds it to the chart. It adds no data series or custom indicators. Its historical fill settings are OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1, so reproducing those fills requires tick history.
- **Limits:** The July 2026 roster names the deployment by number. Its row omits the implementing class and MACD levels. The Q2 2025 incubator identifies the original class and its settings directly.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-39.md:19-33`, `strategies/strategy-39.md:47`, `strategies/strategy-39.md:71-77`, `downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs:26-73`, `downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs:76-110`, `downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs:112-139`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:2-5`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:67-103`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:166`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:35-36`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:64`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:25-36`.

**Files.** [`Strategy39.cs`](../../downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs).

**The author's published back-tests and sheets.**

5 rows of the author's own result sheets and posts name this class (3 backtest, 2 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 10 minute | 2022-07-01 to 2023-07-01 | $20,587 | 4.01 | -$2,925 | 25 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $68,405 | 1.37 | -$17,000 | 561 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:51` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 560 | -$5,845 | -0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 20-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=0`, `ShortMACDexit=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `ShortEntryCrossLookback=1`, `ShortExitCrossLookback=1`, `LongEntryCrossLookback=1`, `LongExitCrossLookback=1`.
- **To know before running it:** Needs tick data: the author configured High one-tick fills. The study uses High one-minute fills because tick history starts in late November 2025, and the signal evaluates at bar close.
- **Comparison with the author's class:** 1,892 identical trades on NQ, 20-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
