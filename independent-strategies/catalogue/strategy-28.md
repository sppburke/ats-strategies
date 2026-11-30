# Strategy 28: the author's open-source classes

Written 2026-11-30 05:07 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-28.md`](../../strategies/strategy-28.md).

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
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-28.md:18-31`, `strategies/strategy-28.md:33-39`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-28/index.md:45-75`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-2`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:52-55`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:33-37`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:35-36`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:32-32`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-160`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-3`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:56-56`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:26-35`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:38-68`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:70-80`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:83-116`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:118-139`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Indicators/@VWMA.cs:28-53`.

**Files.** [`Strategy28.cs`](../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (19 backtest, 10 forward test), in 13 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NKD | 40 minute | 2022-09-08 to 2023-09-08 | $8,577 | 2.03 | -$2,375 | 55 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RTY | 52 minute | 2022-07-01 to 2023-07-01 | $19,530 | 1.84 | -$7,575 | 107 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 41 minute | 2022-04-01 to 2023-04-01 | $76,080 | 1.53 | -$22,980 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:35`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 36 |
| backtest | ES | 41 minute | 2022-04-01 to 2023-04-01 | $49,475 | 1.55 | -$15,712 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:34`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 35 |
| backtest | FDAX | 42 minute | 2022-04-01 to 2023-04-01 | $46,250 | 1.61 | -$15,800 | 106 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:33`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 34 |
| backtest | RTY | 41 minute | 2022-04-01 to 2023-04-01 | $29,765 | 1.59 | -$7,085 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:36`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 37 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 60 | 2019-01-01 to 2026-11-13 | 857 | $79,895 | 0.29 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 45-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryFastPeriod=36`, `EntrySlowPeriod=72`, `ExitFastPeriod=36`, `ExitSlowPeriod=72`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Compare trade lists on NQ 12-26 with the same trading hours and Standard fills. The reference fixes its secondary series to NQ 12-26.
- **Comparison with the author's class:** 1,126 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** no tested change beat the author's reference set-up (score 0.39; best candidate `s2` 0.35); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`Strategy28Optimized.cs`](../optimized-originals/Strategy28Optimized.cs), labeled `Strategy28Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (1126 trades), ES (1234 trades).

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 1,117 | $154 | 0.95 | 1.38 | 1.32 | $58,755 |
| Reference set-up (delivered) | MNQ | 1,036 | −$3 | −0.19 | −0.18 | 0.95 | $15,761 |
| Reference set-up (delivered) | ES | 1,228 | −$17 | −0.22 | −0.39 | 0.94 | $79,847 |
| Reference set-up (delivered) | MES | 706 | $5 | 0.61 | 0.68 | 1.18 | $4,057 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **With the costs doubled** (net result a day at one contract): NQ $154 → $138; MNQ −$3 → −$5; ES −$17 → −$34; MES $5 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 160%; MNQ no profit; ES no profit; MES 254%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$3,230, 2020 −$10,175, 2021 $58,825, 2022 $71,295, 2023 −$26,235, 2024 $77,585, 2025 $89,055, 2026 $57,115; ES 2019 $6,974, 2020 $14,634, 2021 −$21,212, 2022 −$3,070, 2023 −$6,225, 2024 −$3,957, 2025 $2,233, 2026 −$24,049.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 43: −0.16, 44: −0.28, **45: 1.20**, 46: 0.66, 47: −0.15 (mean 0.25; the five side by side 0.50, mean correlation of their daily results 0.06); ES 43: 0.20, 44: −0.55, **45: −0.19**, 46: −0.71, 47: 0.18 (mean −0.22; the five side by side −0.44, mean correlation of their daily results 0.06). The mean says more about what to expect than the delivered length alone. Five charts with one contract each, side by side, send smaller orders at different moments than one chart with five.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $2,060,467, $562 a day); two thirds up to 22 ($11,338,861, $2,268 a day); most net result a day at 65 contracts ($33,547,279, $3,652 a day); participation limit: not met even by one contract (52.4% of the entries and 60.4% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (34.6% of the entries and 52.8% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (19.3% of the entries and 4.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $83,252, $15 a day); two thirds up to 12 ($332,928, $43 a day); most net result a day at 32 contracts ($887,727, $65 a day); participation limit: not met even by one contract (33.9% of the entries and 14.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: exits on time up to 5 contracts; 90% of the one-contract Sharpe ratio up to 3 ($363 a day, Sharpe 0.77), two thirds up to 5 ($551 a day, Sharpe 0.71); ES: no size with a positive result.

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s2`) scores 0.35 against 0.39 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.75 and 0.51): on NQ 0.69 over the whole history and 1.08 for 2024-26 (reference set-up: 0.82 and 1.58), on ES −0.11 and 1.35 (−0.19 and −0.19), on MNQ 0.22 and 0.20 (−0.25 and −0.14), on MES −0.35 and −0.24 (0.63 and 0.87).

How the choice was made and tested:

- Candidate `s1` scored 0.30. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.26. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.35. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.30 (the grid's own choice, candidate `s2`, not `reference`, on the same days 0.82); NQ, chosen from both instruments' earlier years: 0.14 (the grid's own choice, candidate `s2`, not `reference`, on the same days 0.82); ES, chosen from the instrument's own earlier years: −0.22 (the grid's own choice, candidate `s2`, not `reference`, on the same days −0.38); ES, chosen from both instruments' earlier years: 0.04 (the grid's own choice, candidate `s2`, not `reference`, on the same days −0.38). The reference set-up is not a set of this grid, so it has no figure here.
- **The second grid holds two kinds of set that the form of the rule does not suggest** (found by an independent review): of its 972 sets a market 108 use equal fast and slow entry periods (62 and 62) and never trade, and 216 have the fast period longer than the slow one, which turns the crossover's direction around. Among the 648 sets in the usual order `s2` is still the choice, but the probability of backtest overfitting rises from 0.32 to 0.45 and the walk-forward score on NQ from its own earlier years falls from 0.30 to 0.10.
- **NQ and MNQ (and ES and MES) give different results because the rule reads volume.** The 15-minute series crosses volume-weighted averages, and each market uses its own volume: of 177,723 common 15-minute bars NQ and MNQ disagree on the crossover on 3,363. With the author's settings 40% of the NQ trades have a counterpart on MNQ (97% for a class that reads prices only), so the NQ and MNQ figures of this class are two samples of one idea, and the gap between them ($154 and −$3 a day) shows how wide its results scatter. The author's class fixes its second series to one NQ contract; in this copy the second series is the chart's own market.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.39), delivered | $154 (0.95 / 1.38; $58,755; 1.20) | −$3 (−0.19 / −0.18; $15,761; −0.20) | −$17 (−0.22 / −0.39; $79,847; −0.19) | $5 (0.61 / 0.68; $4,057; 0.75) |
| `s1` (0.30) | $78 (0.46 / 0.85; $61,810; 0.75) | **$1 (0.07 / 0.20; $14,240; 0.23)** | **$15 (0.17 / 1.05; $102,071; 0.58)** | −$4 (−0.46 / −0.20; $9,229; −0.38) |
| `s1b` (0.26) | $59 (0.45 / 0.49; $50,910; 0.46) | **$1 (0.11 / 0.49; $8,632; 0.37)** | **$53 (0.69 / 1.13; $32,964; 0.70)** | −$2 (−0.22 / −0.86; $6,343; −0.49) |
| `s2` (0.35) | $94 (0.57 / 1.01; $65,325; 0.88) | **$0.3 (0.02 / 0.09; $14,124; 0.21)** | **$9 (0.11 / 1.12; $116,720; 0.62)** | −$4 (−0.39 / −0.16; $8,824; −0.29) |

- Candidate `s1`, what differs from the delivered settings: `EntryFastPeriod` 36 → 50, `ExitFastPeriod` 36 → 31, `ExitSlowPeriod` 72 → 60, `ExitCrossLookback` 1 → 2, bar period (minutes) 45 → 30 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EntrySlowPeriod` 72 → 92, `ExitFastPeriod` 36 → 41, `ExitSlowPeriod` 72 → 48, `ExitCrossLookback` 1 → 2 (on every market).
- Candidate `s2`, what differs from the delivered settings: `EntryFastPeriod` 36 → 50, `ExitFastPeriod` 36 → 33, `ExitSlowPeriod` 72 → 60, `ExitCrossLookback` 1 → 2, bar period (minutes) 45 → 30 (on every market).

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
