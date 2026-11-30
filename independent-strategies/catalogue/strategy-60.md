# Strategy 60: the author's open-source classes

Written 2026-11-29 21:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-60.md`](../../strategies/strategy-60.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy60`

*Version:* the author's release.

Strategy 60 trades primary-chart momentum confirmed by a 30-minute NQ oscillator. It closes positions when primary Double Stochastics crosses back from an extreme or the native session-close exit applies.

- **Entry rule:** At each eligible primary bar close, use SmoothedRsiInverseFisherTransform(Closes[1], 4, 4)[0] for the most recent NQ reading and SmoothedRsiInverseFisherTransform(Close, 4, 4) for the primary crossing. A strict NQ reading above 90 and a primary CrossAbove of 90 with a one-bar lookback submit an EnterLong market order. A strict NQ reading below 10 and a primary CrossBelow of 10 with a one-bar lookback submit an EnterShort market order. Both orders target the primary instrument.
- **Exits:** After checking both entries, the class independently tests both exits on the same primary close. A one-bar CrossBelow of 90 by DoubleStochastics(Close, 10) submits an ExitLong market order. A one-bar CrossAbove of 10 submits an ExitShort market order. An accepted opposite entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session exit. The source specifies no price stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. The update returns when BarsInProgress differs from 0, CurrentBars[0] is below 1 or CurrentBars[1] is below 0. The NQ series supplies the entry filter. The source specifies no intraday clock window, date filter or P&L limit.
- **Size:** All four order methods pass Convert.ToInt32(DefaultQuantity) and use empty signal names. The January release tested one contract per instrument and separately illustrated five. The February Apex report describes starting with three contracts.
- **Documented set-up:** The January 15, 2023 release tested one contract from January 1, 2022 to January 1, 2023. The primary minute periods were EMD 14, ES 13, NQ 60, RTY 18 and YM 17. Both inverse-Fisher instances use RSI_Period=4 and EMA_Period=4. Double Stochastics uses Period=10. The strategy hard-codes the 90/10 entry and exit levels and exposes no user parameters. The January 17 report describes a seven-day optimization and one-day test for January 8–13, 2023, with 14–52 minute selections by profit factor and one minute by maximum adverse excursion. The April 1, 2022 to April 1, 2023 results sheet lists EMD 31 minutes, ES 13, FDAX 55, NKD 16, NQ 23, RTY 17 and YM 13. Its companion spreadsheet gives the autoclose as 17:00 Eastern (16:00 Central). The April 2–7 forward-test sheet reports activity on all seven markets. The April 9 report describes a portfolio selection process based on time of day and weekday. The report and sheet give no specific selection hours for Strategy 60.
- **Needs:** The strategy download includes SmoothedRsiInverseFisherTransform, which uses weighted moving averages, RSI and EMA to produce a 0–100 oscillator. DoubleStochastics is a native NinjaTrader indicator. The archived strategy adds NQ 06-23 30-minute Last bars for confirmation on every primary market. The NQ series supplies data and all order methods execute in the primary-series branch.
- **Limits:** The named NQ contract needs historical bars even when running the strategy on EMD or another primary market. The April sheet heading mentions a one-tick secondary series across the study. The released strategy adds only a 30-minute NQ series. Its native close exit follows the instrument session, and the code has no separate 16:00 Central order or weekday selection.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-60.md:19-42`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:1-5`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:88-94`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:104-112`, `data/ocr/7ffd5c8b7ad180bb1170395a0726df11c0119baed3d27f41154080c8e0a4c31c.txt:3-7`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:130-169`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:189-197`, `content/the-mudder-report/2023-02-06-the-mudder-report-30-12923-020323/index.md:59-65`, `forwardtest/README.md:9-13`, `forwardtest/book.csv:1-257`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs:26-69`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs:72-105`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/SmoothedRsiInverseFisherTransform.cs:52-54`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/SmoothedRsiInverseFisherTransform.cs:70-111`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@DoubleStochastics.cs:47-55`, `content/the-mudder-report/2023-01-17-the-mudder-report-30-1823-11323-week/index.md:62-80`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:88-94`, `KEY-FREE-DEPLOYMENT.md:21-35`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:90-90`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:1-5`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:60-60`, `downloads/gsheet/ats-subscribers-mudder-report-week-11__1n8lNQbBoe0FbLD-ixO29LIOsOihCvYG1-IVjX80wXjg/sheets/01-sheet1.csv:1-5`.

**Files.** [`Strategy60.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@EMA.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@MIN.cs), [`@RSI.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@RSI.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@SMA.cs), [`@WMA.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@WMA.cs), [`SmoothedRsiInverseFisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/SmoothedRsiInverseFisherTransform.cs). Calls the author's indicator `SmoothedRsiInverseFisherTransform`.

**The author's published back-tests and sheets.**

20 rows of the author's own result sheets and posts name this class (14 backtest, 6 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | EMD | 31 minute | 2022-04-01 to 2023-04-01 | $99,140 | 1.49 | -$16,720 | 535 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:88` |
| backtest | EMD | 31 minute | 2022-04-01 to 2023-04-01 | $99,140 | 1.49 | -$16,720 | 535 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 90 |
| backtest | FDAX | 55 minute | 2022-04-01 to 2023-04-01 | $76,625 | 1.52 | -$12,825 | 252 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:90` |
| backtest | FDAX | 55 minute | 2022-04-01 to 2023-04-01 | $76,625 | 1.52 | -$12,825 | 252 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 92 |
| backtest | NQ | 23 minute | 2022-04-01 to 2023-04-01 | $73,795 | 1.40 | -$22,430 | 309 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:92` |
| backtest | NQ | 23 minute | 2022-04-01 to 2023-04-01 | $73,795 | 1.40 | -$22,430 | 309 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 94 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 14).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 14 | 2019-01-01 to 2026-11-13 | 5,014 | $55,090 | 0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): EMD 31-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RsiPeriod=4`, `EmaPeriod=4`, `DoubleStochasticsPeriod=10`, `LongEntryLevel=90`, `ShortEntryLevel=10`, `EntryCrossLookback=1`, `LongExitLevel=90`, `ShortExitLevel=10`, `ExitCrossLookback=1`.
- **To know before running it:** documented on EMD. adds another instrument: NQ 12-26. uses the author's indicator SmoothedRsiInverseFisherTransform.
- **Comparison with the author's class:** 4,644 identical trades on NQ, 31-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
