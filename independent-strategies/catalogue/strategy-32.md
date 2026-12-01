# Strategy 32: the author's open-source classes

Written 2026-11-30 22:30 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-32.md`](../../strategies/strategy-32.md).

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
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-32.md:7-14`, `strategies/strategy-32.md:21-37`, `strategies/strategy-32.md:39-45`, `content/strategy-descriptions/2021-09-14-automated-trading-strategy-32-subscribers/index.md:43-75`, `downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs:28-71`, `downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs:75-110`, `downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs:115-132`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:36-36`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-5`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:68-71`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:49-53`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:50-54`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:321-321`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:79-93`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:19-24`, `content/newsletter/2023-05-13-automated-trading-strategies-q1-2023/index.md:107-107`, `forwardtest/book.csv:201-201`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:61-62`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:24-32`.

**Files.** [`Strategy32.cs`](../../downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

204 rows of the author's own result sheets and posts name this class (126 forward test, 69 backtest, 9 optimization), in 27 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 27; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 27, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 25; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 25, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 25 |
| backtest | SI | 71 minute | 2024-01-01 to 2024-03-22 | $11,000 | 9.15 | -$700 | 15 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 35; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 35, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 35 |
| backtest | ES | 74 minute | 2024-01-01 to 2024-03-22 | $6,187 | 10.90 | -$412 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 32; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 32, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 32 |
| backtest | NQ | 38 minute | 2024-01-01 to 2024-03-22 | $5,814 | 5,815.00 | -$1 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 26; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 26, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 26 |
| backtest | ES | 72 minute | 2024-01-01 to 2024-03-22 | $5,687 | 7.69 | -$662 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 33; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 33, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 33 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 115).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 38 | 2019-01-01 to 2026-11-13 | 1,495 | $43,565 | 0.15 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): YM 59-minute bars; `LinRegres=14`, `VMARes=14`, `Volume8=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryStartHour=0`, `EntryStartMinute=1`, `EntryStartSecond=0`, `EntryEndHour=10`, `EntryEndMinute=0`, `EntryEndSecond=0`, `CrossLookbackBars=1`, `VolumeLookbackBars=1`.
- **To know before running it:** The author's recipe is for YM; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests).
- **Comparison with the author's class:** 524 identical trades on NQ, 59-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** no tested change beat the author's reference set-up (score 0.60; best candidate `s1b` 0.58); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`Strategy32Optimized.cs`](../optimized-originals/Strategy32Optimized.cs), labeled `Strategy32Optimized`; its defaults are the settings for NQ and MNQ on 59-minute bars. ES and MES: 59-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (525 trades), ES (525 trades).

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 523 | $79 | 0.82 | 1.39 | 1.35 | $42,120 |
| Reference set-up (delivered) | MNQ | 541 | $8 | 0.65 | 0.95 | 1.29 | $3,553 |
| Reference set-up (delivered) | ES | 520 | $10 | 0.19 | 0.34 | 1.08 | $24,548 |
| Reference set-up (delivered) | MES | 352 | $3 | 0.43 | 0.20 | 1.18 | $1,958 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **With the costs doubled** (net result a day at one contract): NQ $79 → $71; MNQ $8 → $7; ES $10 → $3; MES $3 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 139%; MNQ 186%; ES 471%; MES 215%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$11,795, 2020 $15,840, 2021 $7,930, 2022 $19,840, 2023 $9,105, 2024 $15,500, 2025 $14,180, 2026 $89,705; ES 2019 −$468, 2020 $1,967, 2021 $958, 2022 $7,916, 2023 −$5,676, 2024 $6,138, 2025 $10,887, 2026 −$592.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 55: 0.35, 57: 0.32, **59: 0.92**, 61: 0.89, 63: 0.62 (mean 0.62; the five side by side 0.86, mean correlation of their daily results 0.40; 0% of their entries and 22% of their exits fall on the same time and side as one on another of the five charts); ES 55: −0.04, 57: 0.44, **59: 0.43**, 61: 0.26, 63: 0.57 (mean 0.33; the five side by side 0.46, mean correlation of their daily results 0.38; 0% of their entries and 22% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,222,387, $288 a day); two thirds up to 24 ($7,320,013, $1,257 a day); most net result a day at 71 contracts ($21,630,377, $2,024 a day); participation limit: not met even by one contract (93.7% of the entries and 42.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $191,974, $36 a day); two thirds up to 30 ($1,149,438, $158 a day); most net result a day at 92 contracts ($3,517,536, $259 a day); participation limit: not met even by one contract (59.3% of the entries and 35.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $341,062, $19 a day); two thirds up to 6 ($1,023,183, $42 a day); most net result a day at 13 contracts ($2,216,985, $57 a day); participation limit: not met even by one contract (22.5% of the entries and 4.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $38,706, $5 a day); two thirds up to 10 ($193,511, $18 a day); most net result a day at 27 contracts ($522,556, $27 a day); participation limit: not met even by one contract (67.6% of the entries and 15.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 9.2% late there); 90% of the one-contract Sharpe ratio up to 8 ($639 a day, Sharpe 0.86), two thirds up to 8 ($639 a day, Sharpe 0.86); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 6.6% late there); 90% of the one-contract Sharpe ratio up to 10 ($95 a day, Sharpe 0.18), two thirds up to 50 ($318 a day, Sharpe 0.12).

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s1b`) scores 0.58 against 0.60 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.72 and 0.67): on NQ 0.87 over the whole history and 1.14 for 2024-26 (reference set-up: 0.54 and 1.30), on ES 0.44 and 0.45 (0.25 and 0.60), on MNQ 0.67 and 1.02 (0.38 and 0.73), on MES 0.09 and −0.04 (0.55 and 0.44).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `EntryEndHour` 14 (the largest value tested); `EntryStartHour` 6 (the largest value tested); `BarMinutes` 35 (the smallest value tested).
- Candidate `s1` scored 0.44. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored 0.58. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.03 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.55, the reference set-up 0.93); NQ, chosen from both instruments' earlier years: 0.09 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.55, the reference set-up 0.93); ES, chosen from the instrument's own earlier years: −0.30 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.76, the reference set-up 0.42); ES, chosen from both instruments' earlier years: −0.24 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.76, the reference set-up 0.42). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.60), delivered | $79 (0.82 / 1.39; $42,120; 0.92) | $8 (0.65 / 0.95; $3,553; 0.56) | $10 (0.19 / 0.34; $24,548; 0.43) | $3 (0.43 / 0.20; $1,958; 0.49) |
| `s1` (0.44) | $48 (0.76 / 1.08; $27,905; 0.92) | $2 (0.28 / 0.33; $3,324; 0.27) | **$12 (0.37 / 0.57; $10,237; 0.58)** | −$1 (−0.26 / −0.09; $2,607; −0.02) |
| `s1b` (0.58) | $68 (0.84 / 0.72; $33,270; 1.00) | $5 (0.53 / 0.47; $4,866; 0.84) | **$21 (0.48 / 0.39; $28,028; 0.44)** | −$0.01 (−0.00 / −0.23; $3,038; 0.02) |

- Candidate `s1`, what differs from the delivered settings: `LinRegres` 14 → 4, bar period (minutes) 59 → 95 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `LinRegres` 14 → 34, `VMARes` 14 → 43, `EntryStartHour` 0 → 6, `EntryEndHour` 10 → 14, `CrossLookbackBars` 1 → 2, bar period (minutes) 59 → 35 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; the other settings keep the chosen value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 7680 sets per market.

First-grid choice: CrossLookbackBars=1, EntryEndHour=10, EntryStartHour=0, LinRegres=4, VMARes=14, Volume8=1, VolumeLookbackBars=1, BarMinutes=95 (NQ); CrossLookbackBars=1, EntryEndHour=10, EntryStartHour=0, LinRegres=4, VMARes=14, Volume8=1, VolumeLookbackBars=1, BarMinutes=95 (ES).
Bars: [35, 47, 59, 71, 83, 95] -> [83, 95, 119, 143] (upper edge, beyond it).

- CrossLookbackBars: NQ [1], ES [1] (lower edge, beyond it)
- EntryEndHour: NQ [9, 10, 11], ES [9, 10, 11] (refined: half-gaps)
- EntryStartHour: NQ [0], ES [0] (lower edge, beyond it)
- LinRegres: NQ [2, 3, 4], ES [2, 3, 4] (lower edge, beyond it)
- VMARes: NQ [6, 10, 14], ES [6, 10, 14] (lower edge, beyond it)
- Volume8: NQ [1], ES [1] (lower edge, beyond it)
- VolumeLookbackBars: NQ [1], ES [1] (lower edge, beyond it)

Sets per market per bar period: 27; per market: 108.

</details>
