# Strategy 12: the author's open-source classes

Written 2026-12-01 09:50 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-12.md`](../../strategies/strategy-12.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 12 | NQ | Core | live | 50 | 1,531 | 36.6 | 0.86 | -$78,200 | -$1,564 | -$83,725 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 252). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy12`

*Version:* the author's release.

The strategy follows changes in a Fisher transform applied to a variable moving average of closing prices. Rising values select long entries, falling values select short entries, and equal values trigger both entry calls.

- **Entry rule:** With Calculate=Calculate.OnBarClose, compute FisherTransform(VMA(Close, 9, 9), 10) on the primary series. When the previous bar's Fisher value is greater than or equal to the current value, call EnterShort with a market order. A separate test then calls EnterLong with a market order when the previous value is less than or equal to the current value. Equality therefore issues the short call first and the long call second. Both use an empty entry signal name.
- **Exits:** An accepted opposing entry reverses the position through NinjaTrader's managed orders. The class enables the platform's session-close exit with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It submits no stop, profit target or separate signal exit.
- **Filters and limits:** The code returns when BarsInProgress != 0 or CurrentBars[0] < 1. The native settings include BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. There is no explicit time, weekday or position filter in the entry conditions.
- **Size:** Both entry calls pass Convert.ToInt32(DefaultQuantity). Quantity comes from the platform. The strategy source assigns no numeric DefaultQuantity.
- **Documented set-up:** The May 2021 release specifies NQ, VMA period 9, VMA volatility period 9 and Fisher period 10. The March 2021–March 2022 results list NQ 36-range bars with both directions. The September 2022 Strategy 54 master list includes NQ 59-minute and ES 70-minute charts. The December 2021–December 2022 equity futures sheet lists MNQ 45-minute bars with no parameter override. That sheet and the range-bar sheet specify a 5 p.m. Eastern autoclose (4 p.m. Central) and a one-tick secondary series for the published backtests. The December 2022 post specifies CME US Index Futures ETH trading hours. The April 2022–April 2023 sheet lists FDAX 45-minute bars. The Q2 2025 Incubator sheet and the May 17–June 7, 2026 Wave 3 guide both list NQ 32-minute bars.
- **Needs:** The strategy calls NinjaTrader's VMA and FisherTransform. VMA uses CMO for volatility. CMO uses SUM on upward and downward changes, and FisherTransform uses MAX and MIN over the VMA. The class uses a single primary series and performs no intrabar tick processing.
- **Limits:** The release text describes strict comparisons and assigns long to a falling Fisher value and short to a rising value. The C# source assigns the opposite directions and includes equality on both branches. The source establishes the order of the two calls on a tie and leaves fills to NinjaTrader. The published backtest sheets describe a secondary series that the distributed class does not add.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs:25-56`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs:58-90`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Indicators/@VMA.cs:46-78`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Indicators/@CMO.cs:54-83`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Indicators/@FisherTransform.cs:40-55`, `content/strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md:2-5`, `content/strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md:45-69`, `content/strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md:77-81`, `strategies/strategy-12.md:20-36`, `strategies/strategy-12.md:38-44`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:31-31`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:22-22`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:23-23`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:48-48`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-11`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:248-248`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:25-36`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:138-139`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:83-85`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:2-5`.

**Files.** [`Strategy12.cs`](../../downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs).

**The author's published back-tests and sheets.**

28 rows of the author's own result sheets and posts name this class (21 optimization, 5 backtest, 2 forward test), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 45 minute | 2022-04-01 to 2023-04-01 | $174,675 | 1.39 | -$41,775 | 587 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:23`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 24 |
| backtest | MNQ | 45 minute | 2021-12-01 to 2022-12-01 | $11,516 | 1.21 | -$3,176 | 646 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:31` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $123,425 | 1.05 | $27,305 | 16,787 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:22` |
| optimization | NQ | 59 Minute | 2021-09-01 to 2022-09-02 | $129,995 | 1.22 | -$47,085 | 696 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 25 |
| optimization | FDAX | 77 Minute | 2021-09-01 to 2022-09-02 | $120,250 | 1.30 | -$33,500 | 406 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 55 |
| optimization | ES | 70 Minute | 2021-09-01 to 2022-09-02 | $98,050 | 1.32 | -$15,512 | 591 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 36 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 14,692 | -$160,095 | -4.78 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 45-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VmaPeriod=9`, `VmaVolatilityPeriod=9`, `FisherPeriod=10`, `FisherLookbackBars=1`.
- **To know before running it:** Documented on MNQ. The published backtest specifies one-tick secondary data. The distributed strategy uses only the primary series.
- **Comparison with the author's class:** 6,304 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.09 against -0.26 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.20 against -0.17). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy12Optimized.cs`](../optimized-originals/Strategy12Optimized.cs), labeled `Strategy12Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (5817 trades), ES (5985 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FisherPeriod` 10 → 18, `VmaPeriod` 9 → 5.
- **Changed from the reference set-up, ES and MES:** `FisherPeriod` 10 → 18, `VmaPeriod` 9 → 5.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 6,245 | $18 | 0.07 | 0.05 | 1.01 | $100,799 |
| Optimized (delivered) | NQ | 5,757 | $126 | 0.46 | 0.83 | 1.09 | $101,231 |
| Reference set-up | MNQ | 5,952 | $0.2 | 0.01 | −0.00 | 1.00 | $9,897 |
| Optimized (delivered) | MNQ | 5,494 | $12 | 0.43 | 0.75 | 1.08 | $10,673 |
| Reference set-up | ES | 6,381 | −$61 | −0.41 | −0.69 | 0.93 | $152,531 |
| Optimized (delivered) | ES | 5,923 | −$61 | −0.39 | −0.38 | 0.93 | $167,122 |
| Reference set-up | MES | 3,964 | −$12 | −0.74 | −0.95 | 0.88 | $17,415 |
| Optimized (delivered) | MES | 3,728 | −$12 | −0.74 | −0.61 | 0.88 | $17,567 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $18 → $126 (Sharpe 0.07 → 0.46, since 2024 0.05 → 0.83); MNQ $0.2 → $12 (Sharpe 0.01 → 0.43, since 2024 −0.00 → 0.75); ES −$61 → −$61 (Sharpe −0.41 → −0.39, since 2024 −0.69 → −0.38); MES −$12 → −$12 (Sharpe −0.74 → −0.74, since 2024 −0.95 → −0.61). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $126 → $19; MNQ $12 → −$1; ES −$61 → −$150; MES −$12 → −$26.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 877%; MNQ 935%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$21,421, 2020 −$54,354, 2021 $74,070, 2022 $49,291, 2023 −$1,146, 2024 $56,461, 2025 $135,745, 2026 $18,102; ES 2019 −$10,238, 2020 −$30,918, 2021 $16,853, 2022 −$9,385, 2023 −$42,696, 2024 −$14,054, 2025 −$3,317, 2026 −$30,286.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $872,548, $126 a day); two thirds up to 1 ($872,548, $126 a day); most net result a day at 2 contracts ($1,749,785, $168 a day); participation limit: not met even by one contract (73.9% of the entries and 64.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $88,926, $12 a day); two thirds up to 2 ($178,226, $17 a day); most net result a day at 3 contracts ($267,776, $18 a day); participation limit: not met even by one contract (61.7% of the entries and 55.4% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (47.4% of the entries and 21.8% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (60.7% of the entries and 36.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.1% late there; 72% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($305 a day, Sharpe 0.39), two thirds up to 6 ($419 a day, Sharpe 0.28); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.09 against −0.26 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.20 and −0.17): on NQ 0.44 over the whole history and 0.92 for 2024-26 (reference set-up: 0.03 and 0.18), on ES −0.29 and −0.29 (−0.33 and −0.57), on MNQ 0.45 and 0.84 (0.07 and 0.13), on MES −0.76 and −0.57 (−0.69 and −0.87). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$124,040 on ES and −$15,681 on MES, against $256,748 on NQ and $23,337 on MNQ. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.04 on NQ and −0.04 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.84 and −0.23 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.62. In 62% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored −0.01. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.04. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.09. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.24 (the study's final choice, `s2`, on the same days 0.84, the reference set-up 0.31); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.04 (the study's final choice, `s2`, on the same days 0.84, the reference set-up 0.31); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice, `s2`, on the same days −0.23, the reference set-up −0.22); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.04 (the study's final choice, `s2`, on the same days −0.23, the reference set-up −0.22). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.26) | $18 (0.07 / 0.05; $100,799; 0.11) | $0.2 (0.01 / −0.00; $9,897; 0.10) | −$61 (−0.41 / −0.69; $152,531; −0.45) | −$12 (−0.74 / −0.95; $17,415; −0.78) |
| `s1` (-0.01) | $12 (0.04 / 0.30; $165,353; 0.29) | $1 (0.04 / 0.22; $16,515; 0.25) | −$66 (−0.44 / −0.11; $152,651; −0.15) | **−$11 (−0.67 / −0.42; $16,195; −0.45)** |
| `s1b` (0.04) | $49 (0.18 / 0.34; $140,479; 0.42) | $5 (0.16 / 0.29; $14,274; 0.39) | −$64 (−0.42 / −0.16; $163,531; −0.13) | **−$12 (−0.70 / −0.47; $17,047; −0.50)** |
| `s2` (0.09), delivered | $126 (0.46 / 0.83; $101,231; 0.68) | $12 (0.43 / 0.75; $10,673; 0.64) | −$61 (−0.39 / −0.38; $167,122; −0.29) | −$12 (−0.74 / −0.61; $17,567; −0.66) |

- Candidate `s1`, what differs from the delivered settings: `FisherPeriod` 18 → 14, `VmaVolatilityPeriod` 9 → 10 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `FisherPeriod` 18 → 12 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1600 sets per market.

First-grid choice: FisherLookbackBars=1, FisherPeriod=14, VmaPeriod=5, VmaVolatilityPeriod=10, BarMinutes=45 (NQ); FisherLookbackBars=1, FisherPeriod=14, VmaPeriod=5, VmaVolatilityPeriod=10, BarMinutes=45 (ES).
Bars: [32, 45, 58, 71] -> [32, 38, 39, 45, 51, 52, 58] (refined: half-gaps (neighbours and midpoints)).

- FisherLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- FisherPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- VmaPeriod: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- VmaVolatilityPeriod: NQ [9, 10, 11], ES [9, 10, 11] (refined: half-gaps)

Sets per market per bar period: 27; per market: 189.

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 12. The reviewer on the weight of the evidence (figures as they were on that day): The 1,600/189 grids ended at a 0.27 winner and 0.19 neighborhood. Second-grid overfitting was 62.5% and walk-forward 0.09/−0.01. NQ earned $143,590 of its $300,625 net in 2025, with 749% of net from its best 5%. ES lost in seven of eight years. Doubled costs leave $62/day NQ and −$134 ES.
