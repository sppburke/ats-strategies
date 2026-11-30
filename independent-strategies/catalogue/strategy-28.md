# Strategy 28: the author's open-source classes

Written 2026-11-29 22:10 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-28.md`](../../strategies/strategy-28.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 28 | NQ | Observe | live | 4 | 2 | 50 | 1.23 | $655 | $164 | -$2,870 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 98). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy28`

*Version:* the author's release.

At a primary bar close, Strategy 28 submits entries on a crossover of two volume-weighted moving averages of 15-minute closes. A crossover of the same periods on primary closes can exit the position, and session-close handling is enabled.

- **Entry rule:** Calculate=Calculate.OnBarClose. Only a primary bar update reaches the entry logic. CrossBelow of the 36-bar VWMA against the 72-bar VWMA on Closes[1], with a one-bar lookback, submits a short market entry. The next independent test submits a long market entry when the fast VWMA crosses above the slow VWMA on the same series and lookback. Each entry passes an empty signal name. The class checks neither position direction nor whether the strategy is flat before calling the two entry methods.
- **Exits:** After both entry tests, a one-bar CrossBelow of the 36-bar VWMA against the 72-bar VWMA on primary Close submits ExitLong at market. A separate one-bar CrossAbove submits ExitShort at market. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session exit. The strategy submits no price stop or profit target.
- **Filters and limits:** The method returns if BarsInProgress differs from zero or if either CurrentBars[0] or CurrentBars[1] is below one. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The entry logic has no hour or weekday condition.
- **Size:** Both entry calls and both explicit exit calls pass Convert.ToInt32(DefaultQuantity). The class has no independent quantity input or position-size adjustment.
- **Documented set-up:** The August 2021 release used NQ 60-minute primary bars, 15-minute NQ entries and a 5 p.m. Eastern session close (4 p.m. Central). The NQ sheet ending March 1, 2022 described 60 minutes for both legs. The backtest ending December 1, 2022 listed NQ 45 minutes and ES 43 minutes. The April 1, 2023 workbook listed NQ and ES at 41 minutes and specified the same 5 p.m. Eastern session close. The December 2022 and April 2023 sheets list 45/180/40, matching the source defaults VMA1period=45, VMA2period=180 and SL=40. The August 2, 2023 report specified RTY 52 minutes with two contracts. The September 2023 sheet lists NKD 40 minutes and 45/180/40. The November 2026 NQ deployment listing gives no primary bar size or trading window.
- **Needs:** Four built-in VWMA instances use primary Close and the Last prices of the added NQ 06-23 15-minute series. The two primary VWMA plots are added to the chart. The strategy evaluates the four crossover rules only on primary bar closes. NinjaTrader handles the session exit separately. The archived class uses no tick series or custom indicator.
- **Limits:** The three published properties are assigned and declared, but the order logic never reads them. Both VWMA pairs use hard-coded periods of 36 and 72, and SL does not place a stop. The April 2023 sheet describes an additional one-tick series in its table header. The archived class adds only the 15-minute series and declares OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-28.md:18-31`, `strategies/strategy-28.md:33-39`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-28/index.md:45-75`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-2`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:52-55`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:33-37`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:35-36`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:32-32`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-160`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-3`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:56-56`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:26-35`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:38-68`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:70-80`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:83-116`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:118-139`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Indicators/@VWMA.cs:28-53`.

**Files.** [`Strategy28.cs`](../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (19 backtest, 10 forward test), in 13 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-09-08 to 2023-09-08 | $8,577 | 2.03 | -$2,375 | 55 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf` |
| backtest | NKD | 40 minute | 2022-09-08 to 2023-09-08 | $8,577 | 2.03 | -$2,375 | 55 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RTY | 52 minute | 2022-07-01 to 2023-07-01 | $19,530 | 1.84 | -$7,575 | 107 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 41 minute | 2022-04-01 to 2023-04-01 | $76,080 | 1.53 | -$22,980 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:35` |
| backtest | NQ | 41 minute | 2022-04-01 to 2023-04-01 | $76,080 | 1.53 | -$22,980 | 170 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 36 |
| backtest | ES | 41 minute | 2022-04-01 to 2023-04-01 | $49,475 | 1.55 | -$15,712 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:34` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 60 | 2019-01-01 to 2026-11-13 | 857 | $79,895 | 0.29 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 45-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryFastPeriod=36`, `EntrySlowPeriod=72`, `ExitFastPeriod=36`, `ExitSlowPeriod=72`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** added series follows the primary instrument. Compare trade lists on NQ 12-26 with the same trading hours and Standard fills. The reference fixes its secondary series to NQ 12-26.
- **Comparison with the author's class:** 1,126 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** candidate `s2` for NQ and MNQ, the author's reference settings for ES and MES: score 0.41 against 0.39 for the reference set-up (a range-normalized Sharpe ratio of daily results after modeled costs, averaged over the whole history and 2024 to 2026 and over the four markets). The joint choice over NQ and ES is candidate `s2` (0.75 against 0.51); an index gets another candidate when that scores at least 0.10 more there on the mean of the mini and the micro, and the author's settings when the joint choice does not beat them there: ES and MES: 0.28 against 0.16 for the joint choice. The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy28Optimized.cs`](../optimized-originals/Strategy28Optimized.cs), labeled `Strategy28Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 45-minute bars, and set `EntryFastPeriod=36`, `ExitFastPeriod=36`, `ExitSlowPeriod=72`, `ExitCrossLookback=1`.
- **Changed from the reference set-up, NQ and MNQ:** `EntryFastPeriod` 36 → 50, `ExitCrossLookback` 1 → 2, `ExitFastPeriod` 36 → 33, `ExitSlowPeriod` 72 → 60, bar period (minutes) 45 → 30.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,117 | $154 | 0.95 | 1.38 | 1.32 | $58,755 |
| Optimized | NQ | 1,619 | $94 | 0.57 | 1.01 | 1.15 | $65,325 |
| Reference set-up | MNQ | 1,036 | −$3 | −0.19 | −0.18 | 0.95 | $15,761 |
| Optimized | MNQ | 1,482 | $0.3 | 0.02 | 0.09 | 1.00 | $14,124 |
| Reference set-up | ES | 1,228 | −$17 | −0.22 | −0.39 | 0.94 | $79,847 |
| Reference set-up | MES | 706 | $5 | 0.61 | 0.68 | 1.18 | $4,057 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $154 → $94 (Sharpe 0.95 → 0.57, since 2024 1.38 → 1.01); MNQ −$3 → $0.3 (Sharpe −0.19 → 0.02, since 2024 −0.18 → 0.09). **On NQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ.
- **With the costs doubled** (net result a day at one contract): NQ $94 → $70; MNQ $0.3 → −$3; ES −$17 → −$34; MES $5 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 328%; MNQ 11309%; ES no profit; MES 254%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $19,930, 2020 −$30,670, 2021 $23,165, 2022 −$10,380, 2023 $29,610, 2024 $53,940, 2025 $21,855, 2026 $84,535; ES 2019 $6,974, 2020 $14,634, 2021 −$21,212, 2022 −$3,070, 2023 −$6,225, 2024 −$3,957, 2025 $2,233, 2026 −$24,049.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,053,852, $171 a day); two thirds up to 6 ($3,162,689, $381 a day); most net result a day at 13 contracts ($6,856,271, $504 a day); participation limit: not met even by one contract (50.8% of the entries and 57.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $53,098, $0.3 a day); two thirds up to 1 ($53,098, $0.3 a day); most net result a day at 1 contract ($53,098, $0.3 a day); participation limit: not met even by one contract (31.2% of the entries and 48.9% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (19.3% of the entries and 4.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $83,252, $15 a day); two thirds up to 12 ($332,928, $43 a day); most net result a day at 32 contracts ($887,727, $65 a day); participation limit: not met even by one contract (33.9% of the entries and 14.0% of those exits exceed it at one contract).

The paragraph and the notes below are about the joint choice over NQ and ES; what is delivered on each index is in the first line of this section and marked in the table of every candidate.

**Joint choice: optimized settings (candidate `s2`).** On the final comparison it scores 0.75 against 0.51 for the reference set-up: on NQ 0.69 over the whole history and 1.08 for 2024-26 (reference set-up: 0.82 and 1.58), on ES −0.11 and 1.35 (−0.19 and −0.19). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$4,539 on MES, against $191,985 on NQ, $491 on MNQ and $19,238 on ES. **On MNQ the gain comes from the later years:** 2019 to 2022 net −$2,971 together and 2023 to 2026 net $3,462. **On ES the gain comes from the later years:** 2019 to 2022 net −$35,595 together and 2023 to 2026 net $54,833. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.14 on NQ and 0.04 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.82 and −0.38 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.67. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.58. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (joint choice) scored 0.75. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.30 (the study's final choice, `s2`, on the same days 0.82); NQ, chosen from both instruments' earlier years: 0.14 (the study's final choice, `s2`, on the same days 0.82); ES, chosen from the instrument's own earlier years: −0.22 (the study's final choice, `s2`, on the same days −0.38); ES, chosen from both instruments' earlier years: 0.04 (the study's final choice, `s2`, on the same days −0.38). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). ► marks what is delivered on that market: the joint choice (the candidate with the highest score over NQ and ES together) or, on an index where another candidate (the author's settings included) scores at least 0.10 more on the mean of the mini and the micro, that one (the author's settings also where the joint choice does not beat them). A figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up | **$154 (0.95 / 1.38; $58,755; 1.20)** | −$3 (−0.19 / −0.18; $15,761; −0.20) | ► −$17 (−0.22 / −0.39; $79,847; −0.19) | ► $5 (0.61 / 0.68; $4,057; 0.75) |
| `s1` | $78 (0.46 / 0.85; $61,810; 0.75) | **$1 (0.07 / 0.20; $14,240; 0.23)** | **$15 (0.17 / 1.05; $102,071; 0.58)** | −$4 (−0.46 / −0.20; $9,229; −0.38) |
| `s1b` | $59 (0.45 / 0.49; $50,910; 0.46) | **$1 (0.11 / 0.49; $8,632; 0.37)** | **$53 (0.69 / 1.13; $32,964; 0.70)** | −$2 (−0.22 / −0.86; $6,343; −0.49) |
| `s2` (joint choice) | ► $94 (0.57 / 1.01; $65,325; 0.88) | ► $0.3 (0.02 / 0.09; $14,124; 0.21) | **$9 (0.11 / 1.12; $116,720; 0.62)** | −$4 (−0.39 / −0.16; $8,824; −0.29) |

- Candidate `s1` from the delivered defaults: NQ and MNQ: `ExitFastPeriod` 33 → 31; ES and MES: `EntryFastPeriod` 36 → 50, `ExitFastPeriod` 36 → 31, `ExitSlowPeriod` 72 → 60, `ExitCrossLookback` 1 → 2, bar period (minutes) 45 → 30.
- Candidate `s1b` from the delivered defaults: NQ and MNQ: `EntryFastPeriod` 50 → 36, `EntrySlowPeriod` 72 → 92, `ExitFastPeriod` 33 → 41, `ExitSlowPeriod` 60 → 48, bar period (minutes) 30 → 45; ES and MES: `EntrySlowPeriod` 72 → 92, `ExitFastPeriod` 36 → 41, `ExitSlowPeriod` 72 → 48, `ExitCrossLookback` 1 → 2.
- Candidate `s2` from the delivered defaults: NQ and MNQ: nothing differs; ES and MES: `EntryFastPeriod` 36 → 50, `ExitFastPeriod` 36 → 33, `ExitSlowPeriod` 72 → 60, `ExitCrossLookback` 1 → 2, bar period (minutes) 45 → 30.
- **On NQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 7776 sets per market.

First-grid choice: EntryCrossLookback=1, EntryFastPeriod=50, EntrySlowPeriod=72, ExitCrossLookback=2, ExitFastPeriod=31, ExitSlowPeriod=60, BarMinutes=30 (NQ); EntryCrossLookback=1, EntryFastPeriod=50, EntrySlowPeriod=72, ExitCrossLookback=2, ExitFastPeriod=31, ExitSlowPeriod=60, BarMinutes=30 (ES).
Bars: [30, 45, 60, 75] -> [14, 22, 30, 45] (lower edge, beyond it).

- EntryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- EntryFastPeriod: NQ [50, 62, 74], ES [50, 62, 74] (upper edge, beyond it)
- EntrySlowPeriod: NQ [62, 72, 82], ES [62, 72, 82] (refined: half-gaps)
- ExitCrossLookback: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- ExitFastPeriod: NQ [29, 31, 33], ES [29, 31, 33] (refined: half-gaps)
- ExitSlowPeriod: NQ [54, 60, 66], ES [54, 60, 66] (refined: half-gaps)

Sets per market per bar period: 243; per market: 972.

</details>
