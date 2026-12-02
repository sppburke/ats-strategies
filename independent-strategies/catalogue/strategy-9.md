# Strategy 9: the author's open-source classes

Written 2026-12-01 20:31 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-9.md`](../../strategies/strategy-9.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 9 | NQ | Core | armed | 114 | 102 | 47.1 | 1.37 | $56,720 | $498 | -$38,510 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 12). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 73-minute bars; `Middle=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FisherPeriod=10`, `LongCrossLookback=1`, `ShortCrossLookback=1`.
- **Comparison with the author's class:** 2,850 identical trades on NQ, 73-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.99 against 0.10 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.02 against 0.20). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy9Optimized.cs`](../optimized-originals/Strategy9Optimized.cs), labeled `Strategy9Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2906 trades), ES (2961 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FisherPeriod` 10 → 14, `LongCrossLookback` 1 → 2, `Middle` 0 → 2, `ShortCrossLookback` 1 → 3, bar period (minutes) 73 → 45.
- **Changed from the reference set-up, ES and MES:** `FisherPeriod` 10 → 14, `LongCrossLookback` 1 → 2, `Middle` 0 → 2, `ShortCrossLookback` 1 → 3, bar period (minutes) 73 → 45.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,823 | $107 | 0.48 | 0.64 | 1.10 | $145,135 |
| Optimized (delivered) | NQ | 2,873 | $92 | 0.49 | 1.50 | 1.12 | $126,531 |
| Reference set-up | MNQ | 2,706 | $8 | 0.35 | 0.49 | 1.07 | $16,374 |
| Optimized (delivered) | MNQ | 2,751 | $7 | 0.38 | 1.29 | 1.09 | $12,862 |
| Reference set-up | ES | 2,826 | −$16 | −0.13 | −0.13 | 0.97 | $59,681 |
| Optimized (delivered) | ES | 2,928 | $47 | 0.46 | 1.45 | 1.11 | $56,901 |
| Reference set-up | MES | 1,802 | −$4 | −0.28 | −0.20 | 0.95 | $6,602 |
| Optimized (delivered) | MES | 1,731 | $8 | 0.72 | 1.29 | 1.17 | $4,931 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $107 → $92 (Sharpe 0.48 → 0.49, since 2024 0.64 → 1.50); MNQ $8 → $7 (Sharpe 0.35 → 0.38, since 2024 0.49 → 1.29); ES −$16 → $47 (Sharpe −0.13 → 0.46, since 2024 −0.13 → 1.45); MES −$4 → $8 (Sharpe −0.28 → 0.72, since 2024 −0.20 → 1.29). **On NQ, MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $92 → $43; MNQ $7 → $1; ES $47 → $4; MES $8 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 573%; MNQ 743%; ES 626%; MES 386%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$23,061, 2020 −$89,618, 2021 $12,266, 2022 $73,965, 2023 −$47,001, 2024 $92,309, 2025 $128,668, 2026 $40,053; ES 2019 −$11,981, 2020 −$23,573, 2021 −$4,913, 2022 $37,573, 2023 −$26,418, 2024 $16,331, 2025 $53,850, 2026 $54,524.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 43: 0.61, 44: 0.43, **45: 1.01**, 46: 0.51, 47: 0.50 (mean 0.61; the five side by side 0.67, mean correlation of their daily results 0.79; 1% of their entries and 48% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 43: 0.63, 44: 0.47, **45: 1.04**, 46: 0.18, 47: 0.96 (mean 0.66; the five side by side 0.71, mean correlation of their daily results 0.81; 1% of their entries and 47% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $595,729, $92 a day); two thirds up to 2 ($1,193,346, $149 a day); most net result a day at 5 contracts ($2,993,121, $200 a day); participation limit: not met even by one contract (61.8% of the entries and 62.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $60,881, $7 a day); two thirds up to 2 ($121,948, $11 a day); most net result a day at 4 contracts ($244,437, $14 a day); participation limit: not met even by one contract (49.0% of the entries and 56.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $321,595, $47 a day); two thirds up to 4 ($1,289,247, $125 a day); most net result a day at 7 contracts ($2,259,565, $149 a day); participation limit: not met even by one contract (30.0% of the entries and 15.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $35,180, $8 a day); two thirds up to 5 ($176,479, $27 a day); most net result a day at 10 contracts ($353,879, $34 a day); participation limit: not met even by one contract (45.0% of the entries and 26.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.6% late there; 83% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($90 a day, Sharpe 0.49), two thirds up to 3 ($188 a day, Sharpe 0.36); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.9% late there; 75% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($78 a day, Sharpe 0.39), two thirds up to 50 ($1,185 a day, Sharpe 0.29).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.99 against 0.10 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.02 and 0.20): on NQ 0.28 over the whole history and 1.74 for 2024-26 (reference set-up: 0.45 and 0.67), on ES 0.48 and 1.60 (−0.13 and −0.21), on MNQ 0.15 and 1.49 (0.29 and 0.52), on MES 0.73 and 1.44 (−0.44 and −0.32). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$26,448 together and 2023 to 2026 net $214,029. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$4,271 together and 2023 to 2026 net $18,280. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.41 on NQ and 0.19 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.89 and 0.79 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `FisherPeriod` 14 (the largest value tested); `BarMinutes` 45 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.99. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.96. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.88. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.03 (the study's final choice, `s1`, on the same days 0.89, the reference set-up 0.57); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.41 (the study's final choice, `s1`, on the same days 0.89, the reference set-up 0.57); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.51 (the study's final choice, `s1`, on the same days 0.79, the reference set-up −0.12); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.19 (the study's final choice, `s1`, on the same days 0.79, the reference set-up −0.12). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.10) | $107 (0.48 / 0.64; $145,135; 0.56) | $8 (0.35 / 0.49; $16,374; 0.40) | −$16 (−0.13 / −0.13; $59,681; −0.17) | −$4 (−0.28 / −0.20; $6,602; −0.38) |
| `s1` (0.99), delivered | $92 (0.49 / 1.50; $126,531; 1.01) | $7 (0.38 / 1.29; $12,862; 0.82) | $47 (0.46 / 1.45; $56,901; 1.04) | $8 (0.72 / 1.29; $4,931; 1.08) |
| `s1b` (0.96) | $116 (0.67 / 1.12; $82,933; 0.97) | $11 (0.61 / 1.05; $8,204; 0.90) | $56 (0.60 / 1.39; $27,965; 1.03) | $6 (0.60 / 1.06; $2,889; 0.93) |
| `s2` (0.88) | $122 (0.68 / 1.20; $70,710; 1.02) | $11 (0.61 / 1.03; $5,951; 0.86) | $40 (0.40 / 1.24; $44,886; 0.87) | $5 (0.48 / 1.01; $5,461; 0.75) |

- Candidate `s1b`, what differs from the delivered settings: `FisherPeriod` 14 → 10, `ShortCrossLookback` 3 → 2, bar period (minutes) 45 → 59 (on every market).
- Candidate `s2`, what differs from the delivered settings: `FisherPeriod` 14 → 18 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 4050 sets per market.

First-grid choice: FisherPeriod=14, LongCrossLookback=2, Middle=2, ShortCrossLookback=3, BarMinutes=45 (NQ); FisherPeriod=14, LongCrossLookback=2, Middle=2, ShortCrossLookback=3, BarMinutes=45 (ES).
Bars: [45, 55, 59, 73, 87, 101] -> [23, 34, 45, 55] (lower edge, beyond it).

- FisherPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- LongCrossLookback: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- Middle: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- ShortCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (refined: half-gaps)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 7, 9, 10, 11; corrected or answered since: 11. The reviewer on the weight of the evidence (figures as they were on that day): The grids tried 4,050/324 settings. Eight neighbors of delivered s1 ranged from 0.324 to 1.080, with a neighborhood mean of 0.793. Lower-half counts were 105/252 and 19/252. First-grid annual joint selection scored 0.25/0.35. The last three NQ years earned $267,790 against $202,380 overall. Best-5% shares were 532%/592%. Doubled costs leave $57/$10 per day. The author also reported removing a same-number deployment when its trades differed from the incubator’s.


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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 73-minute bars; `Middle=0`, `EnableTimeFilter=true`, `StartTime=73000`, `EndTime=111500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FisherPeriod=10`, `CrossLookback=1`.
- **To know before running it:** The window uses the NinjaTrader platform clock in US Central. The source prints an advisory on instruments other than NQ, including ES and the micros.
- **Comparison with the author's class:** 578 identical trades on NQ, 73-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 1.05 against -0.30 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.08 against -0.26). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy9_EnhancedOptimized.cs`](../optimized-originals/Strategy9_EnhancedOptimized.cs), labeled `Strategy9_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 87-minute bars. ES and MES: 87-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1175 trades), ES (1173 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookback` 1 → 2, `EndTime` 111500 → 151500, `FisherPeriod` 10 → 14, `StartTime` 73000 → 53000, bar period (minutes) 73 → 87.
- **Changed from the reference set-up, ES and MES:** `CrossLookback` 1 → 2, `EndTime` 111500 → 151500, `FisherPeriod` 10 → 14, `StartTime` 73000 → 53000, bar period (minutes) 73 → 87.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 573 | −$22 | −0.34 | −0.22 | 0.89 | $60,046 |
| Optimized (delivered) | NQ | 1,164 | $163 | 1.24 | 1.34 | 1.44 | $29,026 |
| Reference set-up | MNQ | 563 | −$3 | −0.45 | −0.42 | 0.85 | $7,409 |
| Optimized (delivered) | MNQ | 1,124 | $17 | 1.23 | 1.40 | 1.43 | $3,505 |
| Reference set-up | ES | 548 | −$18 | −0.50 | −0.48 | 0.83 | $50,148 |
| Optimized (delivered) | ES | 1,159 | $48 | 0.63 | 0.70 | 1.20 | $30,437 |
| Reference set-up | MES | 340 | −$1 | −0.37 | −0.43 | 0.88 | $2,939 |
| Optimized (delivered) | MES | 724 | $4 | 0.49 | 0.51 | 1.15 | $2,531 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$22 → $163 (Sharpe −0.34 → 1.24, since 2024 −0.22 → 1.34); MNQ −$3 → $17 (Sharpe −0.45 → 1.23, since 2024 −0.42 → 1.40); ES −$18 → $48 (Sharpe −0.50 → 0.63, since 2024 −0.48 → 0.70); MES −$1 → $4 (Sharpe −0.37 → 0.49, since 2024 −0.43 → 0.51).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $163 → $148; MNQ $17 → $14; ES $48 → $33; MES $4 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 133%; MNQ 134%; ES 231%; MES 295%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $16,585, 2020 $57,754, 2021 $50,912, 2022 $54,267, 2023 −$17,996, 2024 $38,348, 2025 $71,599, 2026 $60,776; ES 2019 $3,678, 2020 $22,636, 2021 $7,222, 2022 $17,340, 2023 −$3,324, 2024 $16,034, 2025 $23,837, 2026 $9,763.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 81: 1.09, 84: 1.21, **87: 1.41**, 90: 0.82, 93: 1.16 (mean 1.14; the five side by side 1.30, mean correlation of their daily results 0.71; 6% of their entries and 38% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 81: 0.71, 84: 0.01, **87: 0.76**, 90: −0.03, 93: 0.25 (mean 0.34; the five side by side 0.41, mean correlation of their daily results 0.66; 6% of their entries and 37% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,670,671, $594 a day); two thirds up to 21 ($8,799,791, $2,318 a day); most net result a day at 65 contracts ($27,392,801, $3,838 a day); participation limit: not met even by one contract (13.4% of the entries and 62.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $171,003, $61 a day); two thirds up to 25 ($1,071,679, $279 a day); most net result a day at 79 contracts ($3,402,217, $468 a day); participation limit: not met even by one contract (10.5% of the entries and 57.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $717,596, $132 a day); two thirds up to 16 ($3,837,931, $515 a day); most net result a day at 46 contracts ($11,076,584, $819 a day); participation limit: up to 2 contracts (1.4% of the entries and 1.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $55,798, $8 a day); two thirds up to 7 ($195,690, $20 a day); most net result a day at 16 contracts ($448,380, $27 a day); participation limit: up to 1 contract (3.6% of the entries and 8.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.6% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($946 a day, Sharpe 1.22), two thirds up to 6 ($946 a day, Sharpe 1.22); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.5% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($263 a day, Sharpe 0.58), two thirds up to 30 ($1,024 a day, Sharpe 0.46).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 1.05 against −0.30 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.08 and −0.26): on NQ 1.30 over the whole history and 1.53 for 2024-26 (reference set-up: −0.30 and −0.09), on ES 0.61 and 0.90 (−0.23 and −0.41), on MNQ 1.30 and 1.56 (−0.41 and −0.28), on MES 0.52 and 0.69 (−0.35 and −0.34). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.80 on NQ and −0.02 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 1.13 and 0.59 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `FisherPeriod` 14 (the largest value tested).
- Candidate `s1` scored 0.99. It is the study's choice over the whole grid. It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 6% of its NQ trades and 5% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 11 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1b` (delivered) scored 1.05. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored 1.05. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s1c` scored 0.29. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives" in [how the optimization was done](../optimized/README.md#how-the-optimization-was-done)).
- Candidate `s2` scored 1.01. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It carries trades overnight where the reference set-up does not: 15% of its NQ trades and 14% of its ES trades are held more than ten hours (reference set-up: none and none), 242 of those 374 trades into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.52 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.13, the reference set-up −0.21); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.80 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.13, the reference set-up −0.21); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.05 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.59, the reference set-up −0.23); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.02 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.59, the reference set-up −0.23). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.30) | −$22 (−0.34 / −0.22; $60,046; −0.19) | −$3 (−0.45 / −0.42; $7,409; −0.34) | −$18 (−0.50 / −0.48; $50,148; −0.32) | −$1 (−0.37 / −0.43; $2,939; −0.34) |
| `s1` (0.99) | $157 (1.20 / 1.30; $29,026; 1.38) | $16 (1.19 / 1.36; $3,431; 1.40) | $41 (0.54 / 0.58; $30,385; 0.67) | $3 (0.38 / 0.40; $2,552; 0.52) |
| `s1b` (1.05), delivered | $163 (1.24 / 1.34; $29,026; 1.41) | $17 (1.23 / 1.40; $3,505; 1.43) | $48 (0.63 / 0.70; $30,437; 0.76) | $4 (0.49 / 0.51; $2,531; 0.60) |
| `s1c` (0.29) | $8 (0.29 / 0.75; $20,685; 0.37) | $1 (0.25 / 0.67; $2,150; 0.37) | $3 (0.23 / 0.35; $5,983; 0.13) | $1 (0.43 / 0.37; $615; 0.28) |
| `s1h` (1.05) | $163 (1.24 / 1.34; $29,026; 1.41) | $17 (1.23 / 1.40; $3,505; 1.43) | $48 (0.63 / 0.70; $30,437; 0.76) | $4 (0.49 / 0.51; $2,531; 0.60) |
| `s2` (1.01) | $138 (1.00 / 1.15; $34,577; 1.12) | $14 (0.97 / 1.12; $4,074; 1.17) | **$59 (0.73 / 0.86; $32,081; 0.96)** | **$6 (0.61 / 0.59; $2,490; 0.80)** |

- Candidate `s1`, what differs from the delivered settings: `CrossLookback` 2 → 1, `FlattenAtWindowEnd` true → false, `StartTime` 53000 → 33000 (on every market).
- Candidate `s1c`, what differs from the delivered settings: `EndTime` 151500 → 71500, `FisherPeriod` 14 → 10, bar period (minutes) 87 → 101 (on every market).
- Candidate `s1h`, what differs from the delivered settings:  (on every market).
- Candidate `s2`, what differs from the delivered settings: `CrossLookback` 2 → 1, `EndTime` 151500 → 191500, `FlattenAtWindowEnd` true → false, `StartTime` 53000 → 33000 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5940 sets per market.

First-grid choice: CrossLookback=1, EndTime=151500, FisherPeriod=14, FlattenAtWindowEnd=False, StartTime=33000, BarMinutes=87 (NQ); CrossLookback=1, EndTime=151500, FisherPeriod=14, FlattenAtWindowEnd=False, StartTime=33000, BarMinutes=87 (ES).
Bars: [45, 59, 73, 87, 101] -> [73, 80, 87, 94, 101] (refined: half-gaps (neighbours and midpoints)).

- CrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- EndTime: NQ [111500, 151500, 191500], ES [111500, 151500, 191500] (clock time, the list's step)
- FisherPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- StartTime: NQ [13000, 33000, 53000], ES [13000, 33000, 53000] (clock time, the list's step)

Sets per market per bar period: 27; per market: 135.

</details>

**Second grid inside the holding family.** The note written before its runs:

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first and the second grid's 5940 sets per market.

First grid's best set that keeps the holding rule: CrossLookback=2, EndTime=151500, FisherPeriod=14, StartTime=53000, BarMinutes=87 (NQ); CrossLookback=2, EndTime=151500, FisherPeriod=14, StartTime=53000, BarMinutes=87 (ES).
Bars: [45, 59, 73, 87, 101] -> [73, 80, 87, 94, 101] (refined: half-gaps (neighbours and midpoints)).

- CrossLookback: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- EndTime: NQ [111500, 151500, 191500], ES [111500, 151500, 191500] (clock time, the list's step)
- FisherPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- StartTime: NQ [33000, 53000, 73000], ES [33000, 53000, 73000] (clock time, the list's step)

Sets per market per bar period: 81; per market: 405.

</details>

- **Independent review** ([b08](../optimized-originals/reviews/b08.md), 2026-12-01 01:36; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 13; corrected or answered since: 9, 13. The reviewer on the weight of the evidence (figures as they were on that day): The 5,940 settings yielded 5,040 outcomes per mini. Delivered s1b’s neighborhood scored 0.81 and coincided with restricted s1h. Walk-forward was 0.81/−0.01. Only 2023 lost on either mini. The best 5% supplied 132%/229% and doubled costs leave +$149/+$33. NQ fails one-contract participation.
