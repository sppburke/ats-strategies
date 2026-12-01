# Strategy 60: the author's open-source classes

Written 2026-11-30 22:31 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-60.md`](../../strategies/strategy-60.md).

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
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-60.md:19-42`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:1-5`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:88-94`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:104-112`, `data/ocr/7ffd5c8b7ad180bb1170395a0726df11c0119baed3d27f41154080c8e0a4c31c.txt:3-7`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:130-169`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:189-197`, `content/the-mudder-report/2023-02-06-the-mudder-report-30-12923-020323/index.md:59-65`, `forwardtest/README.md:9-13`, `forwardtest/book.csv:1-257`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs:26-69`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs:72-105`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/SmoothedRsiInverseFisherTransform.cs:52-54`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/SmoothedRsiInverseFisherTransform.cs:70-111`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@DoubleStochastics.cs:47-55`, `content/the-mudder-report/2023-01-17-the-mudder-report-30-1823-11323-week/index.md:62-80`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:88-94`, `KEY-FREE-DEPLOYMENT.md:21-35`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:90-90`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:1-5`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:60-60`, `downloads/gsheet/ats-subscribers-mudder-report-week-11__1n8lNQbBoe0FbLD-ixO29LIOsOihCvYG1-IVjX80wXjg/sheets/01-sheet1.csv:1-5`.

**Files.** [`Strategy60.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@EMA.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@MIN.cs), [`@RSI.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@RSI.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@SMA.cs), [`@WMA.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/@WMA.cs), [`SmoothedRsiInverseFisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Indicators/SmoothedRsiInverseFisherTransform.cs). Calls the author's indicator `SmoothedRsiInverseFisherTransform`.

**The author's published back-tests and sheets.**

20 rows of the author's own result sheets and posts name this class (14 backtest, 6 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | EMD | 31 minute | 2022-04-01 to 2023-04-01 | $99,140 | 1.49 | -$16,720 | 535 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:88`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 90 |
| backtest | FDAX | 55 minute | 2022-04-01 to 2023-04-01 | $76,625 | 1.52 | -$12,825 | 252 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:90`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 92 |
| backtest | NQ | 23 minute | 2022-04-01 to 2023-04-01 | $73,795 | 1.40 | -$22,430 | 309 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:92`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 94 |
| backtest | ES | 13 minute | 2022-04-01 to 2023-04-01 | $56,250 | 1.35 | -$20,225 | 641 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:89`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 91 |
| backtest | YM | 13 minute | 2022-04-01 to 2023-04-01 | $44,830 | 1.41 | -$7,175 | 666 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:94`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 96 |
| backtest | RTY | 17 minute | 2022-04-01 to 2023-04-01 | $30,630 | 1.40 | -$6,262 | 525 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:93`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 95 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 14).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 14 | 2019-01-01 to 2026-11-13 | 5,014 | $55,090 | 0.22 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): EMD 31-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RsiPeriod=4`, `EmaPeriod=4`, `DoubleStochasticsPeriod=10`, `LongEntryLevel=90`, `ShortEntryLevel=10`, `EntryCrossLookback=1`, `LongExitLevel=90`, `ShortExitLevel=10`, `ExitCrossLookback=1`.
- **To know before running it:** Documented on EMD. Adds another instrument: NQ 12-26. Uses the author's indicator SmoothedRsiInverseFisherTransform.
- **Comparison with the author's class:** 4,644 identical trades on NQ, 31-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.97 against -0.03 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.98 against 0.09). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy60Optimized.cs`](../optimized-originals/Strategy60Optimized.cs), labeled `Strategy60Optimized`; its defaults are the settings for NQ and MNQ on 31-minute bars. ES and MES: 31-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (3926 trades), ES (3461 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 22, `EmaPeriod` 4 → 2, `LongExitLevel` 90 → 80, `RsiPeriod` 4 → 6, `ShortExitLevel` 10 → 12.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 22, `EmaPeriod` 4 → 2, `LongExitLevel` 90 → 80, `RsiPeriod` 4 → 6, `ShortExitLevel` 10 → 12.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 4,598 | $9 | 0.06 | 0.59 | 1.01 | $110,790 |
| Optimized (delivered) | NQ | 3,885 | $215 | 1.14 | 1.71 | 1.26 | $86,775 |
| Reference set-up | MNQ | 4,417 | −$1 | −0.06 | 0.54 | 0.99 | $13,558 |
| Optimized (delivered) | MNQ | 3,723 | $22 | 1.13 | 1.62 | 1.25 | $9,010 |
| Reference set-up | ES | 4,178 | $15 | 0.17 | 0.13 | 1.04 | $59,243 |
| Optimized (delivered) | ES | 3,427 | $75 | 0.71 | 1.03 | 1.16 | $31,509 |
| Reference set-up | MES | 2,621 | −$2 | −0.18 | −0.32 | 0.96 | $7,147 |
| Optimized (delivered) | MES | 2,136 | $9 | 0.72 | 0.73 | 1.16 | $3,356 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $9 → $215 (Sharpe 0.06 → 1.14, since 2024 0.59 → 1.71); MNQ −$1 → $22 (Sharpe −0.06 → 1.13, since 2024 0.54 → 1.62); ES $15 → $75 (Sharpe 0.17 → 0.71, since 2024 0.13 → 1.03); MES −$2 → $9 (Sharpe −0.18 → 0.72, since 2024 −0.32 → 0.73).
- **With the costs doubled** (net result a day at one contract): NQ $215 → $162; MNQ $22 → $14; ES $75 → $29; MES $9 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 289%; MNQ 291%; ES 404%; MES 403%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$18,280, 2020 $42,385, 2021 $56,255, 2022 $35,580, 2023 $11,185, 2024 $29,850, 2025 $99,010, 2026 $182,095; ES 2019 −$24,557, 2020 $16,823, 2021 $9,617, 2022 $46,485, 2023 $8,437, 2024 $33,976, 2025 $23,597, 2026 $37,578.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 29: −0.02, 30: 0.55, **31: 1.22**, 32: 0.88, 33: 0.66 (mean 0.66; the five side by side 0.82, mean correlation of their daily results 0.54; 8% of their entries and 31% of their exits fall on the same time and side as one on another of the five charts); ES 29: 0.06, 30: 0.11, **31: 0.74**, 32: 0.45, 33: −0.04 (mean 0.26; the five side by side 0.31, mean correlation of their daily results 0.67; 10% of their entries and 33% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,199,413, $391 a day); two thirds up to 6 ($3,604,821, $880 a day); most net result a day at 14 contracts ($8,432,643, $1,197 a day); participation limit: not met even by one contract (52.4% of the entries and 54.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $122,743, $40 a day); two thirds up to 7 ($430,446, $107 a day); most net result a day at 19 contracts ($1,171,833, $160 a day); participation limit: not met even by one contract (38.2% of the entries and 41.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $666,066, $137 a day); two thirds up to 6 ($2,000,521, $316 a day); most net result a day at 16 contracts ($5,344,672, $466 a day); participation limit: not met even by one contract (24.3% of the entries and 10.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $37,825, $9 a day); two thirds up to 5 ($189,451, $29 a day); most net result a day at 11 contracts ($417,459, $38 a day); participation limit: not met even by one contract (40.0% of the entries and 26.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 9.2% late there); 90% of the one-contract Sharpe ratio up to 6 ($1,056 a day, Sharpe 0.97), two thirds up to 6 ($1,056 a day, Sharpe 0.97); ES: at least nine tenths of the executed exits on time up to 30 contracts (the largest size of the tested ladder that still does; 7.9% late there); 90% of the one-contract Sharpe ratio up to 6 ($396 a day, Sharpe 0.64), two thirds up to 15 ($786 a day, Sharpe 0.51).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.97 against −0.03 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.98 and 0.09): on NQ 0.90 over the whole history and 1.53 for 2024-26 (reference set-up: −0.25 and 0.50), on ES 0.50 and 0.98 (0.08 and 0.01), on MNQ 0.95 and 1.43 (−0.31 and 0.48), on MES 0.80 and 0.69 (−0.24 and −0.52). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.35 on NQ and 0.44 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.19 and 0.95 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DoubleStochasticsPeriod` 22 (the largest value tested).
- Candidate `s1` scored 0.60. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.60. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.97. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: −0.14 (the study's final choice, `s2`, on the same days 1.19); NQ, chosen from both instruments' earlier years: 0.35 (the study's final choice, `s2`, on the same days 1.19); ES, chosen from the instrument's own earlier years: 0.26 (the study's final choice, `s2`, on the same days 0.95); ES, chosen from both instruments' earlier years: 0.44 (the study's final choice, `s2`, on the same days 0.95). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.03) | $9 (0.06 / 0.59; $110,790; 0.13) | −$1 (−0.06 / 0.54; $13,558; 0.08) | $15 (0.17 / 0.13; $59,243; 0.05) | −$2 (−0.18 / −0.32; $7,147; −0.38) |
| `s1` (0.60) | $180 (1.01 / 1.69; $68,050; 1.14) | $17 (0.96 / 1.54; $7,228; 1.07) | $43 (0.44 / 0.46; $39,427; 0.25) | $1 (0.11 / 0.12; $4,895; −0.07) |
| `s1b` (0.60) | $154 (0.87 / 1.38; $80,050; 0.94) | $15 (0.82 / 1.35; $10,263; 0.91) | $49 (0.51 / 0.50; $29,258; 0.38) | $3 (0.25 / 0.22; $3,507; 0.15) |
| `s2` (0.97), delivered | $215 (1.14 / 1.71; $86,775; 1.22) | $22 (1.13 / 1.62; $9,010; 1.19) | $75 (0.71 / 1.03; $31,509; 0.74) | $9 (0.72 / 0.73; $3,356; 0.75) |

- Candidate `s1`, what differs from the delivered settings: `DoubleStochasticsPeriod` 22 → 14, `LongExitLevel` 80 → 85, `ShortExitLevel` 12 → 10 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `ExitCrossLookback` 1 → 2, `DoubleStochasticsPeriod` 22 → 14, `LongExitLevel` 80 → 90, `ShortExitLevel` 12 → 10 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1458 sets per market.

First-grid choice: DoubleStochasticsPeriod=14, EmaPeriod=2, ExitCrossLookback=1, LongExitLevel=85, RsiPeriod=6, ShortExitLevel=10, BarMinutes=31 (NQ); DoubleStochasticsPeriod=14, EmaPeriod=2, ExitCrossLookback=1, LongExitLevel=85, RsiPeriod=6, ShortExitLevel=10, BarMinutes=31 (ES).
Bars: [13, 22, 31] -> [22, 31, 39, 47] (upper edge, beyond it).

- DoubleStochasticsPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- EmaPeriod: NQ [1, 2], ES [1, 2] (lower edge, beyond it)
- ExitCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- LongExitLevel: NQ [75, 80, 85], ES [75, 80, 85] (lower edge, beyond it (a level between 0 and 100))
- RsiPeriod: NQ [6, 8, 10], ES [6, 8, 10] (upper edge, beyond it)
- ShortExitLevel: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)

Sets per market per bar period: 162; per market: 648.

</details>

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 7, 8, 9, 10; corrected or answered since: 3, 7, 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,458/648 settings, walk-forward scored 0.35/0.44. Neighboring bar scores averaged 0.66/0.26 against 1.22/0.74 delivered. Seven of eight years made money on each mini, but 2025–26 supplied $281,105 of $438,080 NQ net. The best 5% supplied 289%/404% of net. Double costs leave $162/$29.
