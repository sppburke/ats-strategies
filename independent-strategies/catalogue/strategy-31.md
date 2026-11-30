# Strategy 31: the author's open-source classes

Written 2026-11-30 15:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-31.md`](../../strategies/strategy-31.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 31 | NQ | Core | live | 50 | 639 | 36.5 | 0.87 | -$31,140 | -$623 | -$38,760 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 231). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy31`

*Version:* the author's release.

Strategy 31 adds a volume-contraction filter to Strategy 8's crossover between linear regression and a volume-weighted moving average. Volume gates entries in both directions, while each opposite cross can close the held side regardless of volume.

- **Entry rule:** At each primary bar close, CrossAbove(LinReg1, VWMA1, 1) calls EnterLong when VOL1[0] < VOL1[1] * Volume8. CrossBelow(LinReg1, VWMA1, 1) calls EnterShort under the same volume condition. Both indicators use Close, with LinRegres=14 for the regression and VMARes=14 for the VWMA. Volume8=1 requires the just-closed bar's volume to be strictly lower than the previous bar's volume. Both entries are managed market orders.
- **Exits:** After the entry checks, a one-bar CrossAbove calls ExitShort and a one-bar CrossBelow calls ExitLong. Both market exits use the default order quantity and run independently of volume. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The code supplies no profit target or protective stop.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The method returns when BarsInProgress differs from zero or CurrentBars[0] < 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. All three strategy parameters are integers with a lower bound of one. The signal has no weekday or intraday entry window.
- **Size:** Each entry and each signal exit passes Convert.ToInt32(DefaultQuantity). The class inherits that quantity from the platform and does not resize a position after gains or losses.
- **Documented set-up:** The September 2021 NQ release specifies LinRegres=14, VMARes=14, a one-bar cross lookback, volume contraction and a 5 p.m. Eastern market close (4 p.m. Central). The source description and March 2021–March 2022 results sheet specify 30-minute bars. A September 2022 update documents ZB 30. That month's Strategy 54 master list includes Strategy 31 with bars of ES 45, RTY 76, ZC 78, HG 92, FDAX 54, SI 99, CT 85, 6E 114, 6B 99, NQ 114, GC 114, ZS 90, ZN 106, ZB 107, CL 116, YM 111, ZW 108, GE 78, N1U 14 and KC 86 minutes, all with LinRegres=14, VMARes=14 and Volume8=1. The December 2021–December 2022 equity sheet lists NQ 43, ES 45, EMD 51 and YM 45 minutes. The April 2022–April 2023 sheet lists NQ 60, ES 32, EMD 51 and FDAX 42 minutes. Both sheets give LinRegres=14, VMARes=14 and Volume8=1. The Q2 2025 incubator lists NQ 78 and GC 86 minutes with the same settings. The November 2026 forward book lists NQ and leaves the bar size and entry window unspecified.
- **Needs:** The strategy uses NinjaTrader LinReg, VWMA and VOL on the primary series. The bundled LinReg source calls SUM. Configure adds no series. OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1 specify one-minute historical fill resolution.
- **Limits:** The release describes the volume test as both lower than the previous bar's volume and 100% less. The code uses a strict less-than comparison with Volume8=1. The published results sheet describes a secondary one-tick series in its heading. The downloadable strategy has an empty Configure block and sets High fill resolution to one minute. The author's stated 5 p.m. Eastern close depends on the trading-hours template because the strategy uses NinjaTrader's native session-close handling.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-31.md:7-14`, `strategies/strategy-31.md:21-32`, `strategies/strategy-31.md:39-45`, `content/strategy-descriptions/2021-09-07-automated-trading-strategy-31-subscribers/index.md:43-71`, `downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Strategies/Strategy31.cs:25-32`, `downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Strategies/Strategy31.cs:34-72`, `downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Strategies/Strategy31.cs:75-109`, `downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Strategies/Strategy31.cs:111-129`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:35-35`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:64-68`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:45-48`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:49-49`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:37-38`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:231-231`, `strategies/strategy-31.md:32-37`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:21-24`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:105-105`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:71-71`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:152-152`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:164-164`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:167-167`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:180-180`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:192-192`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:199-199`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:203-204`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:206-206`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:210-210`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:213-213`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:226-227`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:231-231`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:234-234`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:240-240`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:257-257`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:271-271`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:296-296`, `downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Indicators/@LinReg.cs:65-67`.

**Files.** [`Strategy31.cs`](../../downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Strategies/Strategy31.cs), [`@LinReg.cs`](../../downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Indicators/@LinReg.cs), [`@SUM.cs`](../../downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Indicators/@SUM.cs), [`@VOL.cs`](../../downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Indicators/@VOL.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-31-nt8__1akgVV76iUk7qadbcuC3hmIKfPhfpXkWT/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

46 rows of the author's own result sheets and posts name this class (24 optimization, 14 backtest, 8 forward test), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 42 minute | 2022-04-01 to 2023-04-01 | $94,225 | 2.02 | -$15,825 | 190 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:47`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 48 |
| backtest | NQ | 60 minute | 2022-04-01 to 2023-04-01 | $93,735 | 1.46 | -$17,755 | 254 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:48`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 49 |
| backtest | ES | 32 minute | 2022-04-01 to 2023-04-01 | $92,025 | 1.52 | -$14,275 | 478 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:46`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 47 |
| backtest | EMD | 51 minute | 2022-04-01 to 2023-04-01 | $68,510 | 1.37 | -$16,700 | 313 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:45`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 46 |
| backtest | NQ | 43 minute | 2021-12-01 to 2022-12-01 | $135,360 | 1.51 | -$21,475 | 334 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:64` |
| backtest | EMD | 51 minute | 2021-12-01 to 2022-12-01 | $88,320 | 1.44 | -$23,480 | 312 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:65` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 33).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 4,058 | $156,455 | 0.39 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; `LinRegres=14`, `VMARes=14`, `Volume8=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryCrossLookback=1`, `ExitCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** The ranked results sheet reports a secondary one-tick series. The downloaded class uses the primary series and High fill with one-minute data.
- **Comparison with the author's class:** 2,027 identical trades on NQ, 60-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.38 against 0.09 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.53 against 0.23). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy31Optimized.cs`](../optimized-originals/Strategy31Optimized.cs), labeled `Strategy31Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (4252 trades), ES (4295 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ExitCrossLookback` 1 → 2, `VMARes` 14 → 10, `VolumeLookback` 1 → 2, bar period (minutes) 60 → 30.
- **Changed from the reference set-up, ES and MES:** `ExitCrossLookback` 1 → 2, `VMARes` 14 → 10, `VolumeLookback` 1 → 2, bar period (minutes) 60 → 30.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,027 | $125 | 0.79 | 0.75 | 1.20 | $66,780 |
| Optimized (delivered) | NQ | 4,216 | $195 | 1.03 | 1.18 | 1.23 | $45,255 |
| Reference set-up | MNQ | 1,941 | $10 | 0.57 | 0.92 | 1.14 | $8,573 |
| Optimized (delivered) | MNQ | 4,083 | $15 | 0.78 | 0.65 | 1.17 | $10,300 |
| Reference set-up | ES | 1,994 | $1 | 0.01 | 0.07 | 1.00 | $59,273 |
| Optimized (delivered) | ES | 4,251 | $7 | 0.07 | 0.16 | 1.01 | $44,918 |
| Reference set-up | MES | 1,268 | −$4 | −0.40 | −0.46 | 0.91 | $7,364 |
| Optimized (delivered) | MES | 2,674 | −$4 | −0.33 | −0.59 | 0.94 | $9,421 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $125 → $195 (Sharpe 0.79 → 1.03, since 2024 0.75 → 1.18); MNQ $10 → $15 (Sharpe 0.57 → 0.78, since 2024 0.92 → 0.65); ES $1 → $7 (Sharpe 0.01 → 0.07, since 2024 0.07 → 0.16); MES −$4 → −$4 (Sharpe −0.40 → −0.33, since 2024 −0.46 → −0.59).
- **With the costs doubled** (net result a day at one contract): NQ $195 → $136; MNQ $15 → $7; ES $7 → −$50; MES −$4 → −$13.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 321%; MNQ 422%; ES 4811%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$35,925, 2020 $108,960, 2021 $43,320, 2022 $63,545, 2023 −$1,385, 2024 $68,765, 2025 $99,075, 2026 $50,950; ES 2019 −$32,402, 2020 $5,825, 2021 −$4,207, 2022 $42,675, 2023 −$12,497, 2024 $34,437, 2025 −$26,709, 2026 $6,705.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $603,844, $195 a day); two thirds up to 4 ($2,420,606, $557 a day); most net result a day at 9 contracts ($5,459,513, $751 a day); participation limit: not met even by one contract (52.3% of the entries and 50.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $61,667, $15 a day); two thirds up to 4 ($247,188, $42 a day); most net result a day at 8 contracts ($495,295, $53 a day); participation limit: not met even by one contract (35.4% of the entries and 38.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $322,962, $7 a day); two thirds up to 1 ($322,962, $7 a day); most net result a day at 1 contract ($322,962, $7 a day); participation limit: not met even by one contract (18.8% of the entries and 8.5% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (30.0% of the entries and 18.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 8.9% late there); 90% of the one-contract Sharpe ratio up to 6 ($1,035 a day, Sharpe 0.96), two thirds up to 6 ($1,035 a day, Sharpe 0.96); ES: at least nine tenths of the executed exits on time up to 30 contracts (the largest size of the tested ladder that still does; 9.0% late there); 90% of the one-contract Sharpe ratio up to none, two thirds up to none.

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.38 against 0.09 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.53 and 0.23): on NQ 0.89 over the whole history and 1.36 for 2024-26 (reference set-up: 0.67 and 0.73), on ES −0.20 and 0.08 (−0.18 and −0.30), on MNQ 0.81 and 0.91 (0.36 and 0.73), on MES −0.32 and −0.53 (−0.58 and −0.73). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$4,677 on MES, against $397,305 on NQ, $29,585 on MNQ and $13,828 on ES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.29 on NQ and −0.80 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 1.02 and 0.33 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.63. In 63% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `BarMinutes` 30 (the smallest value tested).
- Candidate `s1` scored 0.22. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.38. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.24. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: −0.11 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.02, the reference set-up 0.68); NQ, chosen from both instruments' earlier years: 0.29 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.02, the reference set-up 0.68); ES, chosen from the instrument's own earlier years: −0.74 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.33, the reference set-up 0.03); ES, chosen from both instruments' earlier years: −0.80 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.33, the reference set-up 0.03). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.09) | $125 (0.79 / 0.75; $66,780; 0.70) | $10 (0.57 / 0.92; $8,573; 0.54) | $1 (0.01 / 0.07; $59,273; −0.24) | −$4 (−0.40 / −0.46; $7,364; −0.65) |
| `s1` (0.22) | $155 (0.87 / 1.16; $43,515; 0.96) | $7 (0.42 / 0.60; $6,378; 0.44) | $14 (0.14 / 0.09; $48,283; 0.03) | −$4 (−0.39 / −0.52; $9,378; −0.53) |
| `s1b` (0.38), delivered | $195 (1.03 / 1.18; $45,255; 1.12) | $15 (0.78 / 0.65; $10,300; 0.86) | $7 (0.07 / 0.16; $44,918; −0.06) | −$4 (−0.33 / −0.59; $9,421; −0.43) |
| `s2` (0.24) | $59 (0.32 / 0.40; $85,085; 0.42) | $6 (0.31 / 0.51; $7,785; 0.42) | **$37 (0.35 / 0.83; $51,489; 0.47)** | −$6 (−0.50 / 0.00; $8,961; −0.37) |

- Candidate `s1`, what differs from the delivered settings: `ExitCrossLookback` 2 → 1, `LinRegres` 14 → 12, `VMARes` 10 → 8 (on every market).
- Candidate `s2`, what differs from the delivered settings: `ExitCrossLookback` 2 → 1, `LinRegres` 14 → 12, `VMARes` 10 → 8, bar period (minutes) 30 → 45 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: EntryCrossLookback=1, ExitCrossLookback=1, LinRegres=12, VMARes=8, VolumeLookback=2, BarMinutes=30 (NQ); EntryCrossLookback=1, ExitCrossLookback=1, LinRegres=12, VMARes=8, VolumeLookback=2, BarMinutes=30 (ES).
Bars: [30, 45, 60, 75, 90] -> [14, 22, 30, 45] (lower edge, beyond it).

- EntryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ExitCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- LinRegres: NQ [11, 12, 13], ES [11, 12, 13] (refined: half-gaps)
- VMARes: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- VolumeLookback: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)

Sets per market per bar period: 27; per market: 108.

</details>
