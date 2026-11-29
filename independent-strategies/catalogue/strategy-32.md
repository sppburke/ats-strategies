# Strategy 32: the author's open-source classes

Written 2026-11-29 16:10 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-32.md`](../../strategies/strategy-32.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 32 | NQ | Core | live | 49 | 347 | 34.3 | 0.92 | -$11,770 | -$240 | -$20,535 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 201). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy32`

*Version:* the author's release.

Strategy 32 trades crosses of a closing-price linear regression and a volume-weighted moving average. A morning entry window and a bar-volume test qualify entries, while opposite crosses can close positions at any hour.

- **Entry rule:** At the primary bar close, CrossAbove(LinReg1, VWMA1, 1) submits a long market entry and CrossBelow(LinReg1, VWMA1, 1) submits a short market entry. Each requires the bar timestamp to be strictly after 01:01:00 and strictly before 11:00:00 on the original Eastern clock, and the volume of the bar that just closed to be strictly less than the preceding bar’s volume multiplied by Volume8. LinReg and VWMA both use Close, with LinRegres=14 and VMARes=14 respectively. Volume8=1 requires an actual drop in volume.
- **Exits:** On a primary bar close with a one-bar cross above, the strategy submits a market exit for the short side. A one-bar cross below submits a market exit for the long side. Both exit checks follow the entry checks and run independently of the entry window and volume filter. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no fixed stop, target or automatic exit at 11:00.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. The update returns for any non-primary series or if the primary bar index is below 1. All three strategy inputs are integers with a minimum of 1.
- **Size:** Each entry and crossover exit passes Convert.ToInt32(DefaultQuantity). The class defines no separate size input or scaling rule.
- **Documented set-up:** The September 2021 NQ release specified 14-period LinReg and VWMA, falling volume, 01:00–11:00 Eastern entry hours and no exit on close. The March 2021–March 2022 table identifies 30-minute NQ bars and no exit on close. The December 2021–December 2022 equity table used 17:00 Eastern session autoclose and listed EMD 46, NQ 35, ES 43 and YM 59 minutes at 14/14/1. The April 2022–April 2023 result sheet listed YM and ES at 59, NQ at 35, EMD at 58 and FDAX at 42 minutes, all at 14/14/1, with the companion sheet again specifying 17:00 Eastern autoclose. A separate NQ September 2022 contract row used 90 minutes and 14/14/1. The September 2022–September 2023 chart used NQ 47 and MNQ 55 minutes at 14/14/1. The January–March 2024 tests included ES 60 minutes at 60/65/90, 74 at 74/70/55 and 72 at 72/45/80, plus MNQ 44 at 74/48/4, 54 at 8/74/72 and 43 at 68/74/65. Later Q3 and Q4 2024 NQ variants include 38 minutes at 83/55/44, 79 at 32/42/43 and 86 at 44/43/2, in LinRegres/VMARes/Volume8 order. Q3 also lists 72 at 9/54/44, 88 at 30/37/5 and 86 at 44/43/24. Q3 also records MES 65 minutes at 14/14/1, and Q4 records MNQ 38 minutes at 83/55/44. The November 2026 deployment entry gives NQ without a bar period, window or parameter tuple.
- **Needs:** The strategy calls NinjaTrader’s built-in LinReg, VWMA and VOL on the primary series. It adds no data series or custom indicator and requests no tick updates. The class defaults to OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1. The April 2022–April 2023 sheet describes a one-tick secondary series for the author’s backtest.
- **Limits:** The release rounds the entry start to 01:00 Eastern, while the code uses a strict bound at 01:01. The class description says “volume8 less than 1.” The minimum accepted input is 1. At the default Volume8=1 the entry requires volume below the preceding bar’s volume. The release calls for disabling the session-close exit, while the class enables it by default. The 2026 deployment is identified by strategy number. The source does not say which settings that deployment used.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-32.md:7-14`, `strategies/strategy-32.md:21-37`, `strategies/strategy-32.md:39-45`, `content/strategy-descriptions/2021-09-14-automated-trading-strategy-32-subscribers/index.md:43-75`, `downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs:28-71`, `downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs:75-110`, `downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs:115-132`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:36-36`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-5`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:68-71`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:49-53`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:50-54`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:321-321`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:79-93`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:19-24`, `content/newsletter/2023-05-13-automated-trading-strategies-q1-2023/index.md:107-107`, `forwardtest/book.csv:201-201`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:61-62`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:24-32`.

**Files.** [`Strategy32.cs`](../../downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

204 rows of the author's own result sheets and posts name this class (126 forward test, 69 backtest, 9 optimization), in 27 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 25 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 25 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 25 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 115).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 38 | 2019-01-01 to 2026-11-13 | 1,495 | $43,565 | 0.15 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): YM 59-minute bars; `LinRegres=14`, `VMARes=14`, `Volume8=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryStartHour=0`, `EntryStartMinute=1`, `EntryStartSecond=0`, `EntryEndHour=10`, `EntryEndMinute=0`, `EntryEndSecond=0`, `CrossLookbackBars=1`, `VolumeLookbackBars=1`.
- **To know before running it:** documented on YM. reference is the Central-time copy.
- **State:** identical to the author's class at the reference set-up; the search is running.
