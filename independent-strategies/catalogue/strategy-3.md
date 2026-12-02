# Strategy 3: the author's open-source classes

Written 2026-12-01 20:29 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-3.md`](../../strategies/strategy-3.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 3 C | NQ | Core | live | 68 | 363 | 37.5 | 1.33 | $92,135 | $1,355 | -$23,525 |
| Strategy 3 D | NQ | Core | armed | 113 | 183 | 44.8 | 1.42 | $90,770 | $803 | -$49,140 |
| Strategy 3 A | NQ | Core | live | 114 | 387 | 37.2 | 1.06 | $22,710 | $199 | -$50,540 |
| Strategy 3 B | ZN | Core | live | 114 | 320 | 28.8 | 0.56 | -$10,844 | -$95 | -$11,281 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 5, 6, 28, 197). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy3`

*Version:* the author's release.

Strategy 3 uses the slope of Polarized Fractal Efficiency (PFE) to choose a direction at each primary bar close. It reverses on an opposing signal and also uses NinjaTrader’s native session-close exit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy compares PFE(Close, 14, 10) on the just-closed primary bar with its previous value. If IsRising(PFE1) is true, it calls EnterLong. If false, including equality, it calls EnterShort. Both are managed market entries with an empty signal name.
- **Exits:** An accepted entry in the opposite direction reverses the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no custom clock exit, fixed stop loss, trailing stop or profit target.
- **Filters and limits:** BarsInProgress must equal zero and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20 also applies. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries to one per direction, even though the code calls the entry method on each eligible close. The strategy has no time-of-day filter.
- **Size:** Both entries request Convert.ToInt32(DefaultQuantity). The strategy leaves the quantity to the platform. The Wave 3 guide specifies one contract for each of its three Strategy 3 slots.
- **Documented set-up:** In July 2022 the author reported moving from 36-range bars to 120-minute NQ bars. The Q2 2025 forward-test sheet lists NQ on 59-minute bars. The April 6–24, 2026 Wave 2 reset assigned NQ, ES and GC to 33-minute bars. The May 17–June 7, 2026 Wave 3 guide specifies the plain strategy, one NQ contract on 32-minute bars, one ES contract on 33-minute bars and one GC contract on 3,333-tick bars, using the child’s default signal settings. The source fixes the PFE inputs at Close, period 14 and smoothing 10. The guide gives no daily entry window for these slots.
- **Needs:** The strategy uses the primary close series and NinjaTrader’s PFE indicator. PFE calls NinjaTrader’s EMA for smoothing. The strategy adds no data series and evaluates the signal at bar close. NQ and ES use minute bars in Wave 3. Its GC assignment needs tick data to construct the 3,333-tick bars.
- **Limits:** The Wave 3 guide calls for WaitUntilFlatSynchronizeAccount when enabling a live child. The archived class sets StartBehavior=StartBehavior.WaitUntilFlat. The later Wave 4 88-minute NQ setup belongs to Strategy3_D_Enhanced. In June 2025 the author cautioned that historical tests on the 59-minute chart make assumptions about fills, intrabar price paths and latency.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:64-76`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:84-88`, `strategies/strategy-3.md:39-42`, `strategies/strategy-3.md:89-96`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs:26-55`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs:57-87`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:1-4`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:28-38`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:55-61`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:64-82`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:113-115`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:10-10`, `content/ats-research/2025-06-01-using-information-theory-to-determine/index.md:113-119`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:4-5`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:26-38`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:165-171`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-13`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:251-257`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:276-288`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:497-501`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:18-25`.

**Files.** [`Strategy3.cs`](../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs), [`@PFE.cs`](../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@EMA.cs).

**The author's published back-tests and sheets.**

43 rows of the author's own result sheets and posts name this class (21 optimization, 19 forward test, 3 backtest), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | MNQ | 46 minute | 2021-12-01 to 2022-12-01 | $14,205 | 1.20 | -$5,708 | 1,282 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:14` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $390,885 | 1.11 | -$26,800 | 36,448 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:12` |
| optimization | NQ | 120 Minute | 2021-09-01 to 2022-09-02 | $175,110 | 1.30 | -$39,130 | 695 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 26 |
| optimization | FDAX | 86 Minute | 2021-09-01 to 2022-09-02 | $153,225 | 1.34 | -$26,125 | 590 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 37 |
| optimization | ES | 41 Minute | 2021-09-01 to 2022-09-02 | $130,638 | 1.27 | -$18,888 | 1,842 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 5 |
| optimization | CL | 87 Minute | 2021-09-01 to 2022-09-02 | $111,400 | 1.37 | -$14,330 | 703 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 23 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 28).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 88 | 2019-01-01 to 2026-11-13 | 7,365 | $595,620 | 1.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 32-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **Comparison with the author's class:** 18,240 identical trades on NQ, 32-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.44 against -0.70 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.55 against -0.42). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy3Optimized.cs`](../optimized-originals/Strategy3Optimized.cs), labeled `Strategy3Optimized`; its defaults are the settings for NQ and MNQ on 88-minute bars. ES and MES: 88-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (6734 trades), ES (6533 trades).
- **Changed from the reference set-up, NQ and MNQ:** `PfeSmooth` 10 → 14, bar period (minutes) 32 → 88.
- **Changed from the reference set-up, ES and MES:** `PfeSmooth` 10 → 14, bar period (minutes) 32 → 88.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 18,047 | −$99 | −0.35 | 0.27 | 0.94 | $405,802 |
| Optimized (delivered) | NQ | 6,669 | $179 | 0.65 | 0.70 | 1.13 | $170,237 |
| Reference set-up | MNQ | 17,249 | −$17 | −0.58 | 0.06 | 0.90 | $50,502 |
| Optimized (delivered) | MNQ | 6,319 | $17 | 0.61 | 0.67 | 1.12 | $17,611 |
| Reference set-up | ES | 16,611 | −$113 | −0.71 | 0.00 | 0.88 | $286,768 |
| Optimized (delivered) | ES | 6,471 | $38 | 0.26 | 0.65 | 1.05 | $63,485 |
| Reference set-up | MES | 10,575 | −$24 | −1.36 | −0.85 | 0.79 | $36,989 |
| Optimized (delivered) | MES | 4,098 | −$3 | −0.15 | 0.36 | 0.97 | $8,854 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$99 → $179 (Sharpe −0.35 → 0.65, since 2024 0.27 → 0.70); MNQ −$17 → $17 (Sharpe −0.58 → 0.61, since 2024 0.06 → 0.67); ES −$113 → $38 (Sharpe −0.71 → 0.26, since 2024 0.00 → 0.65); MES −$24 → −$3 (Sharpe −1.36 → −0.15, since 2024 −0.85 → 0.36).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $179 → $54; MNQ $17 → $2; ES $38 → −$59; MES −$3 → −$18.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 654%; MNQ 686%; ES 1605%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$6,172, 2020 $12,608, 2021 $73,676, 2022 $73,283, 2023 $22,217, 2024 $77,636, 2025 $97,528, 2026 $12,784; ES 2019 −$1,986, 2020 $26,423, 2021 $19,775, 2022 −$20,551, 2023 −$29,928, 2024 $17,897, 2025 $42,583, 2026 $22,737.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 82: 0.71, 85: 0.76, **88: 0.71**, 91: 0.58, 94: 1.15 (mean 0.78; the five side by side 0.92, mean correlation of their daily results 0.64; 0% of their entries and 29% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 82: 0.34, 85: 0.08, **88: 0.39**, 91: 0.07, 94: 0.63 (mean 0.30; the five side by side 0.35, mean correlation of their daily results 0.65; 0% of their entries and 30% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $875,329, $179 a day); two thirds up to 2 ($1,754,959, $267 a day); most net result a day at 3 contracts ($2,637,503, $297 a day); participation limit: not met even by one contract (72.5% of the entries and 63.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $89,179, $17 a day); two thirds up to 2 ($178,690, $27 a day); most net result a day at 4 contracts ($358,343, $33 a day); participation limit: not met even by one contract (62.9% of the entries and 57.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $470,187, $38 a day); two thirds up to 1 ($470,187, $38 a day); most net result a day at 2 contracts ($941,992, $44 a day); participation limit: not met even by one contract (51.9% of the entries and 27.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (62.5% of the entries and 38.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.4% late there; 78% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($524 a day, Sharpe 0.66), two thirds up to 6 ($1,000 a day, Sharpe 0.65); ES: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.8% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($64 a day, Sharpe 0.22), two thirds up to 5 ($114 a day, Sharpe 0.15).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.44 against −0.70 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.55 and −0.42): on NQ 0.58 over the whole history and 0.84 for 2024-26 (reference set-up: −0.71 and 0.16), on ES 0.13 and 0.66 (−1.00 and −0.15), on MNQ 0.53 and 0.80 (−1.01 and −0.10), on MES −0.32 and 0.31 (−1.67 and −1.12). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$3,221 on MES, against $363,562 on NQ, $33,492 on MNQ and $76,952 on ES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.80 on NQ and 0.00 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 1.10 and −0.31 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Where candidate `s1b`'s settings sit in the two grids: In the first grid `PfeSmooth` 14 was the largest value tested. The second grid tested 10, 14, 18 and 22 and its choice has 14 again. No setting of it is on the same edge of both grids.
- Candidate `s1` scored 0.38. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.44. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.81 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.10, the reference set-up −0.24); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.80 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.10, the reference set-up −0.24); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.60 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.31, the reference set-up −0.72); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.00 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.31, the reference set-up −0.72). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.51 (the study's final choice, `s1b`, on the same days 0.83, the reference set-up −0.24); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.41 (the study's final choice, `s1b`, on the same days 0.83, the reference set-up −0.24); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.66 (the study's final choice, `s1b`, on the same days 0.16, the reference set-up −0.72); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.56 (the study's final choice, `s1b`, on the same days 0.16, the reference set-up −0.72). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- **The search was widened twice, the second time after a look at later results** (independent review b22): 45 sets on 30 to 34 minutes, 99 on 20 to 50, 153 on 20 to 110, the last because an earlier test at 88 minutes had done well after publication. The yearly walk-forward (NQ/ES, chosen from both) of the three is 0.16/−0.82, 0.31/−0.35 and 0.80/0.00: only the widest passes the mark of the README's "strongest evidence" on NQ, and its range was chosen with later data in view. The note on the first grid further down is of 2026-11-29 and its cost convention; with today's costs the first choice's plateau score is 0.22 and the reference's −0.59 (rank 77 of 153).
- The author's Wave 3 names 33 minutes for ES; the study's reference uses NQ's 32 on both. The earlier back-test with 7,365 trades took the 88-minute interval without the entry window that the author's later Enhanced version has.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.70) | −$99 (−0.35 / 0.27; $405,802; −0.27) | −$17 (−0.58 / 0.06; $50,502; −0.56) | −$113 (−0.71 / 0.00; $286,768; −0.57) | −$24 (−1.36 / −0.85; $36,989; −1.40) |
| `s1` (0.38) | **$247 (0.92 / 1.29; $97,677; 1.09)** | **$23 (0.83 / 1.19; $10,848; 0.98)** | −$27 (−0.19 / 0.02; $129,146; −0.04) | −$10 (−0.64 / −0.43; $20,155; −0.53) |
| `s1b` (0.44), delivered | $179 (0.65 / 0.70; $170,237; 0.71) | $17 (0.61 / 0.67; $17,611; 0.66) | $38 (0.26 / 0.65; $63,485; 0.39) | −$3 (−0.15 / 0.36; $8,854; −0.01) |

- Candidate `s1`, what differs from the delivered settings: `PfePeriod` 14 → 20, bar period (minutes) 88 → 60 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written 2026-11-29 15:00 Central, before any run of this grid.

**What the first grid showed (153 sets per market, NQ and ES, 2019-01-02 to 2026-11-13, bar-close evaluation, modeled costs)**

- Choice of the first grid: PfePeriod 20, PfeSmooth 14, 60-minute bars (set #99, plateau score 0.31); the reference
  set-up (14/10/32 minutes) scores -0.41 (rank 72 of 153). PBO 0.05.
- The mean plateau score rises toward the grid's edges: PfePeriod 8 -0.69, 14 -0.46, 20 -0.40; PfeSmooth 6 -0.69,
  10 -0.50, 14 -0.37; bar minutes from 50: -0.33, 60 -0.03, 70 0.05, 80 0.04, 88 0.00, 96 -0.02, 110 -0.17.
- The class has no session window, stop or target to vary: PfePeriod, PfeSmooth and the bar period are its settings.

**The second grid**

Purpose: find where longer PFE periods and smoothing and longer bars stop helping. The form of the entry rule is
not touched.

- Bar periods (10): 50, 60, 70, 80, 88, 96, 110, 120, 140, 160.
- PfePeriod 14, 20, 26, 32; PfeSmooth 10, 14, 18, 22 (16 combinations per bar period, 160 sets per market).

The reference set-up is not a set of this grid (32-minute bars); it stays in the comparison through its final runs.
Earlier trials counted against this grid's choice: the first grid's 153 sets per market.

**How the result will be used**

The grid's choice (`s2`) goes to final runs with one-minute fills on NQ, ES, MNQ and MES and is compared with the
reference set-up and the first grid's candidates by the same score. If no candidate is better than the reference
set-up on the score, the author's settings stand.

</details>

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 3, 4, 5, 7; corrected or answered since: 1, 3, 4, 5, 7. The reviewer on the weight of the evidence (figures as they were on that day): The 153/160-set grids gave the second winner a neighborhood mean of 0.394. Its grid's joint annual selection scored 0.41/−0.56. Seven/five years were profitable, but concentration reached 654/1,605%. Doubled costs left $54/−$59 and MES lost $18/day. Reversals make the assumed fill and joined-order costs consequential.


### `Strategy3_D_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment D.

Strategy 3 D follows the direction of Polarized Fractal Efficiency (PFE) on closing prices during a morning window. It can reverse on a change of signal and flatten when a bar closes outside the window.

- **Entry rule:** Calculate=Calculate.OnBarClose. On an eligible primary bar close inside the window, IsRising(PFE1) compares the current PFE(Close, 14, 10) with its preceding bar value. A strictly higher value submits a long market entry when Direction permits longs. A lower or equal value submits a short market entry when Direction permits shorts. Each qualifying bar calls EnterLong or EnterShort with Quantity and an empty signal name. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries cap same-side entries.
- **Exits:** A permitted opposite entry reverses the position. With FlattenAtWindowEnd=true, each eligible outside-window bar close checks the position and submits a market exit if still long or short, calling ExitLong() or ExitShort() respectively. If flattening is disabled, the window gate returns with the position held. If the opposite direction is disabled, its signal leaves the position held. Native session-close handling is separately enabled by IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class sets no protective stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20. The update returns when BarsInProgress != 0 or CurrentBars[0] < 1. EnableTimeFilter=true checks ToTime(Time[0]) against StartTime=61500 inclusive and EndTime=103000 exclusive. A start later than the end wraps across midnight, and equal start and end times produce an empty window. Disabling the filter treats every bar as in-session. Direction=TradeDir.Both allows either side, with Long and Short available as restrictions.
- **Size:** Quantity=1 requests one contract per entry. The same integer property sizes longs and shorts and has a minimum of one.
- **Documented set-up:** The July 2026 Q3/Q4 table lists row 31 as Strategy 3, Satellite, long and short, NQ 88-minute bars, 06:15–10:30 US Central. The D source identifies that same series and window and requires the platform clock to use US Central. Its defaults are EnableTimeFilter=true, StartTime=61500, EndTime=103000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The later Strategy 3 D page labels the deployment Core and dates its simulated forward test from July 27, 2026.
- **Needs:** NinjaTrader PFE uses Close from the primary series with period 14 and smoothing 10. The class adds no secondary data series, uses no separate custom indicator file and has no tick-by-tick calculation.
- **Limits:** The operator supplies the primary instrument and bar period. Loading on a market other than NQ prints a warning and processing continues. Window exits are checked at bar close, so an exit order can follow the printed end time when there is no bar close at that time. The source specifies when the market order is submitted and leaves its fill to the platform.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-73`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-38`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:60-60`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:111-111`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-3.md:49-49`, `strategies/strategy-3.md:67-67`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:1-8`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:11-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:26-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:34-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:59-83`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:85-116`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:118-144`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:42-42`, `forwardtest/strategy/strategy-3-d.md:20-22`.

**Files.** [`Strategy3_D_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 88 minute | 2026-07-19 to 2026-07-24 | -$4,405 | 0.67 | $7,800 | 7 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 88 | 2019-01-01 to 2026-11-13 | 2,545 | $107,325 | 0.33 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 88-minute bars; `EnableTimeFilter=true`, `StartTime=61500`, `EndTime=103000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** Requires US Central platform time. Prints an instrument warning on ES, MES and MNQ and continues trading.
- **Comparison with the author's class:** 2,545 identical trades on NQ, 88-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1h`): score 0.89 against 0.15 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.92 against 0.23). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy3_D_EnhancedOptimized.cs`](../optimized-originals/Strategy3_D_EnhancedOptimized.cs), labeled `Strategy3_D_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 54-minute bars. ES and MES: 54-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (4702 trades), ES (4739 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 103000 → 143000, `PfePeriod` 14 → 20, `PfeSmooth` 10 → 14, bar period (minutes) 88 → 54.
- **Changed from the reference set-up, ES and MES:** `EndTime` 103000 → 143000, `PfePeriod` 14 → 20, `PfeSmooth` 10 → 14, bar period (minutes) 88 → 54.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,519 | $39 | 0.25 | 0.59 | 1.05 | $86,043 |
| Optimized (delivered) | NQ | 4,651 | $214 | 0.90 | 1.02 | 1.18 | $71,160 |
| Reference set-up | MNQ | 2,408 | $2 | 0.15 | 0.48 | 1.03 | $9,069 |
| Optimized (delivered) | MNQ | 4,434 | $20 | 0.84 | 0.93 | 1.17 | $7,595 |
| Reference set-up | ES | 2,482 | −$1 | −0.01 | 0.23 | 1.00 | $62,698 |
| Optimized (delivered) | ES | 4,687 | $61 | 0.48 | 1.22 | 1.09 | $77,269 |
| Reference set-up | MES | 1,540 | −$1 | −0.11 | −0.03 | 0.98 | $6,948 |
| Optimized (delivered) | MES | 2,916 | $9 | 0.62 | 1.00 | 1.12 | $4,379 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $39 → $214 (Sharpe 0.25 → 0.90, since 2024 0.59 → 1.02); MNQ $2 → $20 (Sharpe 0.15 → 0.84, since 2024 0.48 → 0.93); ES −$1 → $61 (Sharpe −0.01 → 0.48, since 2024 0.23 → 1.22); MES −$1 → $9 (Sharpe −0.11 → 0.62, since 2024 −0.03 → 1.00).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $214 → $151; MNQ $20 → $12; ES $61 → $1; MES $9 → −$0.5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 380%; MNQ 403%; ES 698%; MES 540%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,072, 2020 $41,294, 2021 $46,041, 2022 $77,033, 2023 $36,702, 2024 $36,753, 2025 $132,506, 2026 $64,062; ES 2019 −$5,775, 2020 −$13,613, 2021 −$5,503, 2022 $25,393, 2023 −$15,583, 2024 −$6,844, 2025 $110,438, 2026 $35,342.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 50: 0.52, 52: 1.15, **54: 1.04**, 56: 0.47, 58: 0.85 (mean 0.81; the five side by side 0.93, mean correlation of their daily results 0.66; 0% of their entries and 17% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 50: 0.26, 52: 0.10, **54: 0.80**, 56: 0.22, 58: 0.16 (mean 0.31; the five side by side 0.36, mean correlation of their daily results 0.64; 0% of their entries and 16% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $750,922, $214 a day); two thirds up to 4 ($3,019,338, $607 a day); most net result a day at 9 contracts ($6,829,818, $807 a day); participation limit: not met even by one contract (36.9% of the entries and 15.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $76,426, $20 a day); two thirds up to 5 ($384,103, $69 a day); most net result a day at 11 contracts ($848,921, $91 a day); participation limit: not met even by one contract (22.9% of the entries and 16.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $399,509, $61 a day); two thirds up to 3 ($1,201,150, $135 a day); most net result a day at 6 contracts ($2,407,517, $177 a day); participation limit: up to 1 contract (2.8% of the entries and 2.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $45,681, $9 a day); two thirds up to 3 ($137,402, $20 a day); most net result a day at 6 contracts ($275,518, $26 a day); participation limit: up to 1 contract (9.7% of the entries and 5.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.1% late there; 50% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($746 a day, Sharpe 0.79), two thirds up to 12 ($1,656 a day, Sharpe 0.59); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 1.4% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($237 a day, Sharpe 0.47), two thirds up to 12 ($511 a day, Sharpe 0.34).

**Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.89 against 0.15 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.92 and 0.23): on NQ 0.97 over the whole history and 1.12 for 2024-26 (reference set-up: 0.16 and 0.36), on ES 0.41 and 1.19 (0.02 and 0.39), on MNQ 0.92 and 1.02 (0.03 and 0.25), on MES 0.51 and 0.94 (−0.12 and 0.09). In the walk-forward check of its study (the holding family of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.28 on NQ and −0.22 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.06 and 0.58 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1c` is the choice among the grid's sets with at least 95% of their entries and of their market and stop exits between 08:00 and 15:59 Central (that family is picked with the whole history's fill hours). It scores 0.82 on the final comparison (delivered: 0.89). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets nothing on NQ (strict size zero) and $81 a day on ES with 2 contracts; the delivered settings net nothing on NQ (strict size zero) and $61 a day on ES with 1 contract. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Of candidate `s1h`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PfePeriod` 20 (the largest value tested); `PfeSmooth` 14 (the largest value tested); `BarMinutes` 54 (the smallest value tested).
- Candidate `s1` scored 0.85. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.78. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` (delivered) scored 0.89. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s1c` (the capacity alternative) scored 0.82. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives" in [how the optimization was done](../optimized/README.md#how-the-optimization-was-done)).
- Candidate `s2` scored 0.74. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.21 (the study's final choice, `s1h`, on the same days 1.06, the reference set-up 0.35); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.28 (the study's final choice, `s1h`, on the same days 1.06, the reference set-up 0.35); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.22 (the study's final choice, `s1h`, on the same days 0.58, the reference set-up 0.31); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.22 (the study's final choice, `s1h`, on the same days 0.58, the reference set-up 0.31). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.15) | $39 (0.25 / 0.59; $86,043; 0.26) | $2 (0.15 / 0.48; $9,069; 0.14) | −$1 (−0.01 / 0.23; $62,698; 0.21) | −$1 (−0.11 / −0.03; $6,948; −0.01) |
| `s1` (0.85) | $220 (0.86 / 1.04; $95,943; 1.10) | $21 (0.82 / 0.96; $10,043; 1.05) | $59 (0.44 / 1.01; $55,973; 0.73) | $6 (0.36 / 0.78; $5,194; 0.53) |
| `s1b` (0.78) | $192 (0.75 / 0.82; $132,592; 0.94) | $19 (0.73 / 0.75; $13,396; 0.90) | $46 (0.34 / 1.00; $59,156; 0.72) | $6 (0.39 / 0.86; $4,243; 0.57) |
| `s1c` (0.82) | $189 (0.80 / 0.86; $107,624; 0.94) | $18 (0.75 / 0.79; $10,931; 0.89) | $48 (0.39 / 1.20; $82,790; 0.76) | $8 (0.58 / 0.99; $5,112; 0.69) |
| `s1h` (0.89), delivered | $214 (0.90 / 1.02; $71,160; 1.04) | $20 (0.84 / 0.93; $7,595; 0.97) | $61 (0.48 / 1.22; $77,269; 0.80) | $9 (0.62 / 1.00; $4,379; 0.73) |
| `s2` (0.74) | $206 (0.87 / 1.52; $90,708; 1.12) | $20 (0.81 / 1.46; $10,131; 1.04) | $8 (0.06 / 1.07; $114,264; 0.51) | $0.5 (0.03 / 0.71; $9,655; 0.29) |

- Candidate `s1`, what differs from the delivered settings: `FlattenAtWindowEnd` true → false (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EndTime` 143000 → 153000, `FlattenAtWindowEnd` true → false, `StartTime` 61500 → 71500 (on every market).
- Candidate `s2`, what differs from the delivered settings: `EndTime` 143000 → 133000, `FlattenAtWindowEnd` true → false, `PfePeriod` 20 → 30, `PfeSmooth` 14 → 18, bar period (minutes) 54 → 40 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: EndTime=143000, FlattenAtWindowEnd=False, PfePeriod=20, PfeSmooth=14, StartTime=61500, BarMinutes=54 (NQ); EndTime=143000, FlattenAtWindowEnd=False, PfePeriod=20, PfeSmooth=14, StartTime=61500, BarMinutes=54 (ES).
Bars: [54, 71, 88, 105, 122] -> [26, 40, 54, 71] (lower edge, beyond it).

- EndTime: NQ [133000, 143000, 153000], ES [133000, 143000, 153000] (clock time, the list's step)
- PfePeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- PfeSmooth: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- StartTime: NQ [51500, 61500, 71500], ES [51500, 61500, 71500] (clock time, the list's step)

Sets per market per bar period: 81; per market: 324.

</details>

**Capacity alternative** (candidate `s1c`, score 0.82; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `StartTime` 61500 → 71500.
- **To get it from the delivered settings, ES and MES:** `StartTime` 61500 → 71500.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 4,651 | $214 | 0.90 | 1.02 | 1.18 | $71,160 |
| Capacity alternative | NQ | 4,323 | $189 | 0.80 | 0.86 | 1.16 | $107,624 |
| Delivered | MNQ | 4,434 | $20 | 0.84 | 0.93 | 1.17 | $7,595 |
| Capacity alternative | MNQ | 4,121 | $18 | 0.75 | 0.79 | 1.15 | $10,931 |
| Delivered | ES | 4,687 | $61 | 0.48 | 1.22 | 1.09 | $77,269 |
| Capacity alternative | ES | 4,370 | $48 | 0.39 | 1.20 | 1.08 | $82,790 |
| Delivered | MES | 2,916 | $9 | 0.62 | 1.00 | 1.12 | $4,379 |
| Capacity alternative | MES | 2,706 | $8 | 0.58 | 0.99 | 1.11 | $5,112 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $750,864, $189 a day); two thirds up to 4 ($3,017,745, $540 a day); most net result a day at 9 contracts ($6,822,922, $733 a day); participation limit: not met even by one contract (27.6% of the entries and 9.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $76,371, $18 a day); two thirds up to 5 ($383,658, $62 a day); most net result a day at 11 contracts ($847,597, $83 a day); participation limit: not met even by one contract (18.5% of the entries and 12.8% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $395,213, $48 a day); two thirds up to 3 ($1,187,928, $104 a day); most net result a day at 6 contracts ($2,380,400, $129 a day); participation limit: up to 2 contracts (1.9% of the entries and 1.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $45,046, $8 a day); two thirds up to 4 ($180,750, $22 a day); most net result a day at 7 contracts ($316,963, $26 a day); participation limit: up to 1 contract (4.2% of the entries and 2.4% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `EndTime` 143000 (the largest value tested); `PfePeriod` 20 (the largest value tested); `PfeSmooth` 14 (the largest value tested); `StartTime` 71500 (the largest value tested); `BarMinutes` 54 (the smallest value tested).
- Walk-forward inside the cash-hours sets of the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.64 (the study's final choice, `s1c`, on the same days 0.94, the reference set-up 0.35); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.63 (the study's final choice, `s1c`, on the same days 0.94, the reference set-up 0.35); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.47 (the study's final choice, `s1c`, on the same days 0.50, the reference set-up 0.31); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.12 (the study's final choice, `s1c`, on the same days 0.50, the reference set-up 0.31). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 10, 11. The reviewer on the weight of the evidence (figures as they were on that day): The 5,760 first-grid settings produced 3,105 distinct joint outcomes. Grid two tested 324. The 1,620-set holding family scored 0.93 at its winner and 0.68 in its neighborhood. Walk-forward was 0.32/−0.20. NQ earned money in all eight years, ES lost in five. The best 5% supplied 361%/657% of mini net. Doubled costs leave $173/$9 per day.


### `Strategy3_C_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment C.

Strategy 3 C follows the change in Polarized Fractal Efficiency (PFE) on closing prices during a configurable Central-time window. Rising PFE selects a long position, while flat or falling PFE selects a short position.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy checks the primary series after the current bar index reaches 1. Inside the window, IsRising(PFE1) compares the current value of PFE(Close, 14, 10) with the preceding value. A strictly higher value calls EnterLong with Quantity and an empty signal name unless Direction is Short. An equal or lower value calls EnterShort with the same arguments unless Direction is Long. These are market entries. The source evaluates the two conditions independently on each eligible close.
- **Exits:** A permitted opposite entry reverses the position. With FlattenAtWindowEnd=true, each outside-window bar close calls ExitLong or ExitShort for an open position. If that setting is false, the outside-window branch returns without a market exit. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform's separate session-close exit. There is no price stop or profit target.
- **Filters and limits:** EnableTimeFilter=true reads the current primary bar timestamp. StartTime=10000 is inclusive and EndTime=54500 is exclusive. A start later than the end admits times on either side of midnight. Equal start and end times admit no bars while the filter is enabled. Disabling the filter admits all times. Direction=TradeDir.Both permits both sides. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries are the native defaults set by the class.
- **Size:** Both entry methods use Quantity=1 by default. The quantity property accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 table lists row 30 as Satellite Strategy 3, without a letter, on NQ 32-minute bars from 01:00 to 05:45 US Central. The Strategy3_C_Enhanced header identifies the row by giving the same instrument, series and window. Its defaults also specify PFE(Close, 14, 10), EnableTimeFilter=true, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The archived Strategy 3 C deployment page lists NQ and the Core stage and dates its tracked history from September 10, 2026.
- **Needs:** The strategy uses NinjaTrader's PFE indicator on the primary Close series and the IsRising method. It adds no secondary series and has no tick-data dependency in its signal logic.
- **Limits:** The time gate uses the bar timestamp, so the first outside-window bar close can occur after EndTime. A one-sided direction setting suppresses the opposite entry and can leave a position open through an opposing signal. Applying the strategy to an instrument other than NQ prints a warning and leaves the trading logic active.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-67`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-38`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:60-60`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `strategies/strategy-3.md:49-49`, `strategies/strategy-3.md:66-66`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:41-41`, `forwardtest/strategy/strategy-3-c.md:20-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:1-8`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:13-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:26-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:59-73`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:75-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:93-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:118-142`.

**Files.** [`Strategy3_C_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 32 minute | 2026-07-19 to 2026-07-24 | -$3,170 | 0.59 | $5,435 | 11 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 32 | 2019-01-01 to 2026-11-13 | 5,244 | $11,130 | 0.06 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 32-minute bars; `EnableTimeFilter=true`, `StartTime=10000`, `EndTime=54500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** The source prints a warning on instruments other than NQ and continues trading. The session gate uses the platform clock in US Central time.
- **Comparison with the author's class:** 5,244 identical trades on NQ, 32-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.12 against -1.33 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.17 against -1.06). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy3_C_EnhancedOptimized.cs`](../optimized-originals/Strategy3_C_EnhancedOptimized.cs), labeled `Strategy3_C_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 40-minute bars. ES and MES: 40-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (4099 trades), ES (4124 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 54500 → 134500, `PfeSmooth` 10 → 18, `StartTime` 10000 → 90000, bar period (minutes) 32 → 40.
- **Changed from the reference set-up, ES and MES:** `EndTime` 54500 → 134500, `PfeSmooth` 10 → 18, `StartTime` 10000 → 90000, bar period (minutes) 32 → 40.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 5,171 | −$73 | −0.81 | −0.54 | 0.86 | $152,013 |
| Optimized (delivered) | NQ | 4,050 | $137 | 0.73 | 1.25 | 1.14 | $61,141 |
| Reference set-up | MNQ | 4,950 | −$10 | −1.04 | −0.76 | 0.82 | $19,235 |
| Optimized (delivered) | MNQ | 3,880 | $12 | 0.60 | 1.22 | 1.12 | $6,569 |
| Reference set-up | ES | 4,952 | −$71 | −1.31 | −1.10 | 0.78 | $144,961 |
| Optimized (delivered) | ES | 4,077 | $48 | 0.47 | 1.13 | 1.09 | $63,228 |
| Reference set-up | MES | 3,128 | −$11 | −1.89 | −1.85 | 0.71 | $14,640 |
| Optimized (delivered) | MES | 2,559 | $6 | 0.51 | 0.83 | 1.10 | $3,746 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$73 → $137 (Sharpe −0.81 → 0.73, since 2024 −0.54 → 1.25); MNQ −$10 → $12 (Sharpe −1.04 → 0.60, since 2024 −0.76 → 1.22); ES −$71 → $48 (Sharpe −1.31 → 0.47, since 2024 −1.10 → 1.13); MES −$11 → $6 (Sharpe −1.89 → 0.51, since 2024 −1.85 → 0.83).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $137 → $98; MNQ $12 → $5; ES $48 → $3; MES $6 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 417%; MNQ 500%; ES 658%; MES 589%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$6,905, 2020 −$41,394, 2021 $71,137, 2022 $8,589, 2023 $20,496, 2024 $96,075, 2025 $78,385, 2026 $52,953; ES 2019 −$14,940, 2020 −$32,491, 2021 $22,173, 2022 −$3,302, 2023 $24,156, 2024 $14,149, 2025 $69,145, 2026 $19,200.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 38: 0.68, 39: 0.68, **40: 1.30**, 41: 1.34, 42: 1.17 (mean 1.03; the five side by side 1.17, mean correlation of their daily results 0.71; 1% of their entries and 3% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 38: 0.77, 39: 0.77, **40: 1.05**, 41: 0.93, 42: 0.60 (mean 0.82; the five side by side 0.94, mean correlation of their daily results 0.70; 1% of their entries and 3% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $595,301, $137 a day); two thirds up to 3 ($1,795,896, $294 a day); most net result a day at 6 contracts ($3,611,815, $357 a day); participation limit: up to 1 contract (2.4% of the entries and 3.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $61,177, $12 a day); two thirds up to 3 ($184,337, $25 a day); most net result a day at 5 contracts ($308,168, $29 a day); participation limit: not met even by one contract (6.1% of the entries and 10.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $326,879, $48 a day); two thirds up to 3 ($983,918, $104 a day); most net result a day at 6 contracts ($1,974,373, $128 a day); participation limit: up to 6 contracts (0.8% of the entries and 1.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $37,232, $6 a day); two thirds up to 2 ($74,641, $10 a day); most net result a day at 4 contracts ($149,788, $13 a day); participation limit: up to 3 contracts (0.9% of the entries and 1.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 75 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.1% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($251 a day, Sharpe 0.68), two thirds up to 6 ($530 a day, Sharpe 0.48); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 1.7% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($79 a day, Sharpe 0.39), two thirds up to 8 ($230 a day, Sharpe 0.29).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.12 against −1.33 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.17 and −1.06): on NQ 0.91 over the whole history and 1.69 for 2024-26 (reference set-up: −1.10 and −0.58), on ES 0.64 and 1.46 (−1.48 and −1.07), on MNQ 0.74 and 1.65 (−1.37 and −0.89), on MES 0.73 and 1.12 (−2.14 and −1.98). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$28,560 together and 2023 to 2026 net $126,651. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.49 on NQ and 0.39 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.29 and 1.05 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1b` scores 1.00 on the final comparison (delivered: 1.12). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets $125 a day on NQ with 1 contract and $207 a day on ES with 5 contracts; the delivered settings net $137 a day on NQ with 1 contract and $128 a day on ES with 6 contracts. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Candidate `s1` scored 0.94. It is the study's choice over the whole grid.
- Candidate `s1b` (the capacity alternative) scored 1.00. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.12. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.50 (the study's final choice, `s2`, on the same days 1.29, the reference set-up −0.92); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.49 (the study's final choice, `s2`, on the same days 1.29, the reference set-up −0.92); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.31 (the study's final choice, `s2`, on the same days 1.05, the reference set-up −1.57); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.39 (the study's final choice, `s2`, on the same days 1.05, the reference set-up −1.57). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.33) | −$73 (−0.81 / −0.54; $152,013; −0.84) | −$10 (−1.04 / −0.76; $19,235; −1.13) | −$71 (−1.31 / −1.10; $144,961; −1.28) | −$11 (−1.89 / −1.85; $14,640; −2.06) |
| `s1` (0.94) | $95 (0.51 / 0.89; $67,184; 1.03) | $6 (0.32 / 0.79; $8,555; 0.87) | $39 (0.38 / 1.03; $72,131; 0.97) | $6 (0.51 / 0.70; $4,181; 0.89) |
| `s1b` (1.00) | $125 (0.73 / 1.43; $52,865; 1.09) | $10 (0.59 / 1.23; $6,092; 0.92) | **$65 (0.70 / 1.61; $43,916; 1.05)** | **$8 (0.78 / 1.35; $5,445; 0.92)** |
| `s2` (1.12), delivered | $137 (0.73 / 1.25; $61,141; 1.30) | $12 (0.60 / 1.22; $6,569; 1.20) | $48 (0.47 / 1.13; $63,228; 1.05) | $6 (0.51 / 0.83; $3,746; 0.93) |

- Candidate `s1`, what differs from the delivered settings: `PfeSmooth` 18 → 14 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5940 sets per market.

First-grid choice: EndTime=134500, FlattenAtWindowEnd=True, PfePeriod=14, PfeSmooth=14, StartTime=90000, BarMinutes=40 (NQ); EndTime=134500, FlattenAtWindowEnd=True, PfePeriod=14, PfeSmooth=14, StartTime=90000, BarMinutes=40 (ES).
Bars: [28, 32, 36, 40, 44] -> [36, 38, 40, 42, 44] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [94500, 134500, 174500], ES [94500, 134500, 174500] (clock time, the list's step)
- PfePeriod: NQ [11, 14, 17], ES [11, 14, 17] (refined: half-gaps)
- PfeSmooth: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- StartTime: NQ [70000, 90000, 110000], ES [70000, 90000, 110000] (clock time, the list's step)

Sets per market per bar period: 81; per market: 405.

</details>

**Capacity alternative** (candidate `s1b`, score 1.00; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `PfePeriod` 14 → 20, `PfeSmooth` 18 → 10, bar period (minutes) 40 → 32.
- **To get it from the delivered settings, ES and MES:** `PfePeriod` 14 → 20, `PfeSmooth` 18 → 10, bar period (minutes) 40 → 32.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 4,050 | $137 | 0.73 | 1.25 | 1.14 | $61,141 |
| Capacity alternative | NQ | 4,710 | $125 | 0.73 | 1.43 | 1.14 | $52,865 |
| Delivered | MNQ | 3,880 | $12 | 0.60 | 1.22 | 1.12 | $6,569 |
| Capacity alternative | MNQ | 4,511 | $10 | 0.59 | 1.23 | 1.11 | $6,092 |
| Delivered | ES | 4,077 | $48 | 0.47 | 1.13 | 1.09 | $63,228 |
| Capacity alternative | ES | 4,541 | $65 | 0.70 | 1.61 | 1.14 | $43,916 |
| Delivered | MES | 2,559 | $6 | 0.51 | 0.83 | 1.10 | $3,746 |
| Capacity alternative | MES | 2,852 | $8 | 0.78 | 1.35 | 1.15 | $5,445 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $541,301, $125 a day); two thirds up to 2 ($1,086,517, $199 a day); most net result a day at 4 contracts ($2,184,327, $257 a day); participation limit: up to 1 contract (3.2% of the entries and 4.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $55,346, $10 a day); two thirds up to 2 ($111,017, $16 a day); most net result a day at 4 contracts ($222,974, $20 a day); participation limit: not met even by one contract (7.8% of the entries and 12.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $297,033, $65 a day); two thirds up to 4 ($1,193,231, $184 a day); most net result a day at 9 contracts ($2,696,517, $240 a day); participation limit: up to 5 contracts (0.7% of the entries and 1.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $33,796, $8 a day); two thirds up to 3 ($101,760, $19 a day); most net result a day at 7 contracts ($238,546, $25 a day); participation limit: up to 3 contracts (0.8% of the entries and 1.6% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `PfePeriod` 20 (the largest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.04, the reference set-up −0.92); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.42 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.04, the reference set-up −0.92); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.08 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.97, the reference set-up −1.57); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.38 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.97, the reference set-up −1.57). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 12, 14; corrected or answered since: 6, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 5,940 settings the neighborhood scores 0.69 and annual selection +0.20/−0.46. Five years were profitable on each mini. Doubled costs still leave $100/$22, but concentration is 440%/469%. The $93,473 ES gain in 2025 accounts for two-thirds of its total.


### `Strategy3_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 3 A follows the slope of Polarized Fractal Efficiency on primary bar closes during the early-morning NQ window. An allowed opposite signal reverses the position, and the default settings flatten an open position outside the window and enable the native session-close exit.

- **Entry rule:** Calculate=Calculate.OnBarClose. On each eligible close, IsRising(PFE1) tests whether the current PFE(Close, 14, 10) is strictly higher than on the previous bar. When true, the strategy calls EnterLong(Quantity, "") unless Direction is Short. When false, it calls EnterShort(Quantity, "") unless Direction is Long. Each is a market entry. The code evaluates the signal on every in-window close, including consecutive closes with the same direction. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-side entries.
- **Exits:** A permitted opposite entry reverses the position. On an outside-window bar close, FlattenAtWindowEnd=true sends an ExitLong() market order for a held long or an ExitShort() market order for a held short. If flattening is disabled, the strategy skips that exit. The update returns in both cases. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the separate platform session-close exit. The class sets no stop or target.
- **Filters and limits:** EnableTimeFilter=true, StartTime=14500 and EndTime=44500 gate Time[0] in platform Central time. The start is inclusive and the end exclusive. When the start is later than the end, either side of midnight is admitted. Disabling the filter admits every time. Direction=TradeDir.Both permits both sides. BarsRequiredToTrade=20, and OnBarUpdate also returns for BarsInProgress != 0 or CurrentBars[0] < 1.
- **Size:** Quantity=1 supplies the contract count for every entry. Its minimum is one, and the class applies no profit- or balance-based size adjustment.
- **Documented set-up:** The July 2026 Q3/Q4 table lists the Core NQ deployment on 59-minute bars with both directions and a 01:45–04:45 US Central window. The source specifies a Central platform clock and sets EnableTimeFilter=true, StartTime=14500, EndTime=44500, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The July 16 package update confirms that the window is preset and the quantity defaults to one contract.
- **Needs:** NinjaTrader’s PFE indicator uses the primary Close series. This single-series, bar-close strategy adds no instrument or tick series and calls no custom indicator.
- **Limits:** Applying the class to an instrument other than NQ prints a warning and still evaluates entries. The strategy does not enforce the documented 59-minute period. The window uses the primary bar timestamp, so an order to flatten is submitted on an outside-window close that can occur after the stated end time.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-71`, `strategies/strategy-3.md:27-32`, `strategies/strategy-3.md:49-49`, `strategies/strategy-3.md:64-64`, `forwardtest/book.csv:28-28`, `strategies/strategy-3.md:93-96`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:42-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-6`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:1-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:26-72`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:75-116`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:118-144`.

**Files.** [`Strategy3_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 59 minute | 2026-07-19 to 2026-07-24 | -$1,275 | 0.76 | $3,120 | 7 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 59 | 2019-01-01 to 2026-11-13 | 2,884 | -$15,240 | -0.10 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 59-minute bars; `EnableTimeFilter=true`, `StartTime=14500`, `EndTime=44500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** Use a US Central platform clock for the published trading window. Applying the strategy to a primary instrument other than NQ prints a warning and continues.
- **Comparison with the author's class:** 2,884 identical trades on NQ, 59-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1h`): score 0.79 against -0.73 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.83 against -0.53). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy3_A_EnhancedOptimized.cs`](../optimized-originals/Strategy3_A_EnhancedOptimized.cs), labeled `Strategy3_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 59-minute bars. ES and MES: 59-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2580 trades), ES (2555 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 44500 → 124500, `PfeSmooth` 10 → 14, `StartTime` 14500 → 94500.
- **Changed from the reference set-up, ES and MES:** `EndTime` 44500 → 124500, `PfeSmooth` 10 → 14, `StartTime` 14500 → 94500.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,854 | −$48 | −0.63 | −0.28 | 0.89 | $126,871 |
| Optimized (delivered) | NQ | 2,554 | $68 | 0.56 | 1.39 | 1.12 | $57,789 |
| Reference set-up | MNQ | 2,740 | −$6 | −0.78 | −0.44 | 0.86 | $14,046 |
| Optimized (delivered) | MNQ | 2,438 | $6 | 0.44 | 1.27 | 1.09 | $7,856 |
| Reference set-up | ES | 2,868 | −$41 | −0.94 | −0.02 | 0.84 | $96,960 |
| Optimized (delivered) | ES | 2,526 | $38 | 0.54 | 1.15 | 1.11 | $41,232 |
| Reference set-up | MES | 1,791 | −$6 | −1.37 | −0.59 | 0.77 | $9,170 |
| Optimized (delivered) | MES | 1,584 | $5 | 0.60 | 0.96 | 1.13 | $3,002 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$48 → $68 (Sharpe −0.63 → 0.56, since 2024 −0.28 → 1.39); MNQ −$6 → $6 (Sharpe −0.78 → 0.44, since 2024 −0.44 → 1.27); ES −$41 → $38 (Sharpe −0.94 → 0.54, since 2024 −0.02 → 1.15); MES −$6 → $5 (Sharpe −1.37 → 0.60, since 2024 −0.59 → 0.96).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $68 → $47; MNQ $6 → $2; ES $38 → $11; MES $5 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 401%; MNQ 504%; ES 403%; MES 357%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$8,684, 2020 $13,749, 2021 −$14,981, 2022 $13,266, 2023 −$27,511, 2024 $28,391, 2025 $103,098, 2026 $31,722; ES 2019 −$12,825, 2020 $19,836, 2021 −$12,416, 2022 $7,948, 2023 −$1,488, 2024 $2,810, 2025 $66,417, 2026 $6,707.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 55: 0.61, 57: 0.55, **59: 0.98**, 61: 0.74, 63: 0.64 (mean 0.71; the five side by side 0.82, mean correlation of their daily results 0.64; 0% of their entries and 30% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 55: 0.17, 57: 0.20, **59: 0.68**, 61: 0.43, 63: 0.17 (mean 0.33; the five side by side 0.40, mean correlation of their daily results 0.60; 0% of their entries and 29% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $384,899, $68 a day); two thirds up to 3 ($1,157,127, $145 a day); most net result a day at 5 contracts ($1,931,410, $173 a day); participation limit: up to 1 contract (3.3% of the entries and 3.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $39,391, $6 a day); two thirds up to 3 ($118,374, $11 a day); most net result a day at 5 contracts ($197,526, $13 a day); participation limit: not met even by one contract (6.9% of the entries and 11.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $441,592, $68 a day); two thirds up to 5 ($1,105,247, $134 a day); most net result a day at 12 contracts ($2,657,252, $192 a day); participation limit: up to 5 contracts (1.0% of the entries and 1.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $25,561, $5 a day); two thirds up to 4 ($102,442, $14 a day); most net result a day at 9 contracts ($230,953, $19 a day); participation limit: up to 3 contracts (1.1% of the entries and 1.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.0% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($242 a day, Sharpe 0.50), two thirds up to 8 ($356 a day, Sharpe 0.37); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 2.0% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($69 a day, Sharpe 0.50), two thirds up to 8 ($198 a day, Sharpe 0.36).

**Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.79 against −0.73 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.83 and −0.53): on NQ 0.37 over the whole history and 1.58 for 2024-26 (reference set-up: −0.68 and −0.32), on ES 0.27 and 1.10 (−1.10 and −0.02), on MNQ 0.23 and 1.39 (−0.84 and −0.49), on MES 0.50 and 0.89 (−1.69 and −0.72). **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$1,275 together and 2023 to 2026 net $12,012. In the walk-forward check of its study (the holding family of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.12 on NQ and −0.05 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.57 and 0.45 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1h`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PfeSmooth` 14 (the largest value tested).
- Candidate `s1` scored 0.72. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored 0.51. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 33% of its NQ trades and 33% of its ES trades are held more than ten hours (reference set-up: none and none), 3,885 of those 4,428 trades into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1h` (delivered) scored 0.79. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.11 (the study's final choice, `s1h`, on the same days 0.57, the reference set-up −0.79); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.12 (the study's final choice, `s1h`, on the same days 0.57, the reference set-up −0.79); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.06 (the study's final choice, `s1h`, on the same days 0.45, the reference set-up −1.34); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.05 (the study's final choice, `s1h`, on the same days 0.45, the reference set-up −1.34). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.73) | −$48 (−0.63 / −0.28; $126,871; −0.50) | −$6 (−0.78 / −0.44; $14,046; −0.67) | −$41 (−0.94 / −0.02; $96,960; −0.56) | −$6 (−1.37 / −0.59; $9,170; −1.21) |
| `s1` (0.72) | $174 (1.08 / 1.26; $36,679; 1.20) | $17 (1.03 / 1.20; $3,729; 1.13) | $31 (0.33 / 0.72; $58,819; 0.32) | $3 (0.27 / 0.57; $6,047; 0.23) |
| `s1b` (0.51) | **$275 (1.02 / 1.78; $62,632; 1.10)** | **$29 (1.07 / 1.70; $6,749; 1.11)** | −$9 (−0.06 / 0.48; $134,522; 0.09) | −$9 (−0.52 / 0.28; $17,516; −0.26) |
| `s1h` (0.79), delivered | $68 (0.56 / 1.39; $57,789; 0.98) | $6 (0.44 / 1.27; $7,856; 0.81) | $38 (0.54 / 1.15; $41,232; 0.68) | $5 (0.60 / 0.96; $3,002; 0.69) |

- Candidate `s1`, what differs from the delivered settings: `FlattenAtWindowEnd` true → false, `PfePeriod` 14 → 20, `PfeSmooth` 14 → 10 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EndTime` 124500 → 204500, `FlattenAtWindowEnd` true → false, `PfePeriod` 14 → 20, `StartTime` 94500 → 54500 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 3240 sets per market.

First-grid choice: EndTime=124500, FlattenAtWindowEnd=False, PfePeriod=20, PfeSmooth=10, StartTime=94500, BarMinutes=59 (NQ); EndTime=124500, FlattenAtWindowEnd=False, PfePeriod=20, PfeSmooth=10, StartTime=94500, BarMinutes=59 (ES).
Bars: [35, 47, 59, 71, 83] -> [47, 53, 59, 65, 71] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [84500, 124500, 164500], ES [84500, 124500, 164500] (clock time, the list's step)
- PfePeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- PfeSmooth: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- StartTime: NQ [54500, 94500, 134500], ES [54500, 94500, 134500] (clock time, the list's step)

Sets per market per bar period: 81; per market: 405.

</details>

- **Independent review** ([b07](../optimized-originals/reviews/b07.md), 2026-12-01 01:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 5, 6, 9; corrected or answered since: 4, 5, 9. The reviewer on the weight of the evidence (figures as they were on that day): The unrestricted grid had 3,240 sets and the holding family 540. The delivered neighborhood averaged 0.649, with 30/252 overfit splits in that family and walk-forward 0.09/0.00. The window moves from the NQ deployment’s 01:45–04:45 to 09:45–12:45 Central. In 2025 alone it earned $103,840/$66,683, against full totals of $143,635/$78,384. The top 5% supplied 389%/396%. Doubled costs leave $51/$13 per day.


### `Strategy3_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

Strategy 3 B uses the slope of Polarized Fractal Efficiency on closes to choose a long or short position during an early-morning Central window. A permitted opposite entry reverses the position, and the window and session close can each trigger an exit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the bar handler requires the primary series and CurrentBars[0] >= 1. The separate platform order threshold is BarsRequiredToTrade=20. Inside the window it tests IsRising(PFE1) on PFE(Close,14,10). If the current PFE is rising against its previous bar and Direction differs from TradeDir.Short, it calls EnterLong(Quantity, ""). A second test calls EnterShort(Quantity, "") when IsRising is false and Direction differs from TradeDir.Long, so an unchanged or falling value is eligible. Both are managed market entry calls. They can reverse an opposite position.
- **Exits:** Outside the window, FlattenAtWindowEnd=true calls ExitLong() on a long position or ExitShort() on a short position, then the bar handler returns. An open position can therefore receive a market exit on the first processed outside-window bar close. With flattening disabled, the handler simply returns outside the window. A permitted opposite signal reverses inside the window. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class submits no stop or profit target.
- **Filters and limits:** EnableTimeFilter=true compares ToTime(Time[0]) against StartTime=54500 inclusive and EndTime=94500 exclusive. When StartTime > EndTime, a timestamp qualifies at or above StartTime or strictly below EndTime. Equal boundaries admit no bars. Disabling the time filter treats every bar as inside the window. Direction=TradeDir.Both allows both signals. In a one-direction mode, a blocked opposite signal does not submit an exit. EntriesPerDirection=1 with EntryHandling=EntryHandling.AllEntries limits repeated same-side entries.
- **Size:** Quantity=1 supplies the contract count to each entry call. The quantity property accepts integers of at least one.
- **Documented set-up:** The 2026 Q3/Q4 roster lists ZN on 59-minute bars, both directions, 05:45–09:45 US Central. The archived members page identifies Strategy 3 B on ZN as running since July 26. The source uses these clock times directly, sets Quantity=1 and FlattenAtWindowEnd=true, and calls PFE with a 14-bar period and smoothing length 10. The source sets OrderFillResolution=OrderFillResolution.Standard.
- **Needs:** Uses NinjaTrader PFE on primary Close data and the built-in IsRising test. It adds no data series, requests no tick history and requires no separate author indicator file.
- **Limits:** The instrument and bar period are selected in the chart or Analyzer. Applying it to a market other than ZN prints a warning at State.DataLoaded and processing continues. Window checks occur on bar closes, so the first outside-window exit request may come after 09:45.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-76`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:44-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-97`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `strategies/strategy-3.md:49-50`, `strategies/strategy-3.md:64-66`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:22-22`, `forwardtest/members.md:1385-1385`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:13-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:26-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:59-83`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:85-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:118-142`.

**Files.** [`Strategy3_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ZN | 59 minute | 2026-07-19 to 2026-07-24 | $469 | 2.43 | $281 | 8 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ZN | Minute 59 | 2019-01-01 to 2026-11-13 | 3,299 | -$69,011 | -1.71 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ZN 59-minute bars; `EnableTimeFilter=true`, `StartTime=54500`, `EndTime=94500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** Documented on ZN. The source prints an instrument warning on NQ, ES and their micros and continues processing bars.
- **Comparison with the author's class:** 3,872 identical trades on NQ, 59-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.31 against 0.08 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.38 against 0.15). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy3_B_EnhancedOptimized.cs`](../optimized-originals/Strategy3_B_EnhancedOptimized.cs), labeled `Strategy3_B_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 74-minute bars. ES and MES: 74-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (3013 trades), ES (3098 trades).
- **First search:** 6 of its 10 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 1,440 of the 1,440 parameter sets of the 4 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `EndTime` 94500 → 134500, `PfePeriod` 14 → 17, `PfeSmooth` 10 → 14, `StartTime` 54500 → 84500, bar period (minutes) 59 → 74.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `EndTime` 94500 → 134500, `PfePeriod` 14 → 17, `PfeSmooth` 10 → 14, `StartTime` 54500 → 84500, bar period (minutes) 59 → 74.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 3,826 | $35 | 0.20 | 0.77 | 1.04 | $114,731 |
| Optimized (delivered) | NQ | 2,980 | $281 | 1.42 | 1.61 | 1.31 | $55,602 |
| Reference set-up | MNQ | 3,638 | $2 | 0.12 | 0.68 | 1.02 | $13,596 |
| Optimized (delivered) | MNQ | 2,858 | $28 | 1.38 | 1.54 | 1.29 | $5,628 |
| Reference set-up | ES | 3,691 | −$47 | −0.47 | 0.26 | 0.92 | $158,311 |
| Optimized (delivered) | ES | 3,061 | $128 | 1.15 | 1.85 | 1.24 | $45,282 |
| Reference set-up | MES | 2,320 | −$4 | −0.38 | 0.04 | 0.94 | $9,968 |
| Optimized (delivered) | MES | 1,909 | $11 | 0.91 | 1.52 | 1.18 | $4,548 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $35 → $281 (Sharpe 0.20 → 1.42, since 2024 0.77 → 1.61); MNQ $2 → $28 (Sharpe 0.12 → 1.38, since 2024 0.68 → 1.54); ES −$47 → $128 (Sharpe −0.47 → 1.15, since 2024 0.26 → 1.85); MES −$4 → $11 (Sharpe −0.38 → 0.91, since 2024 0.04 → 1.52).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $281 → $245; MNQ $28 → $23; ES $128 → $91; MES $11 → $5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 186%; MNQ 189%; ES 232%; MES 287%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $9,637, 2020 $132,614, 2021 $37,686, 2022 $60,970, 2023 $27,364, 2024 $85,129, 2025 $130,865, 2026 $86,911; ES 2019 $3,317, 2020 $62,263, 2021 $16,628, 2022 $15,586, 2023 −$15,163, 2024 $37,626, 2025 $103,287, 2026 $37,103.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 70: 1.11, 72: 1.03, **74: 1.43**, 76: 1.18, 78: 0.89 (mean 1.13; the five side by side 1.36, mean correlation of their daily results 0.63; 0% of their entries and 68% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 70: 0.44, 72: 1.00, **74: 1.33**, 76: 0.88, 78: −0.11 (mean 0.71; the five side by side 0.87, mean correlation of their daily results 0.61; 0% of their entries and 66% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,889,921, $767 a day); two thirds up to 13 ($8,220,658, $2,495 a day); most net result a day at 38 contracts ($24,163,193, $3,979 a day); participation limit: not met even by one contract (2.5% of the entries and 49.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $193,028, $77 a day); two thirds up to 15 ($968,359, $285 a day); most net result a day at 44 contracts ($2,853,732, $458 a day); participation limit: not met even by one contract (5.2% of the entries and 48.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,420,292, $467 a day); two thirds up to 22 ($7,838,148, $1,896 a day); most net result a day at 67 contracts ($23,981,699, $3,115 a day); participation limit: up to 2 contracts (0.7% of the entries and 1.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $79,784, $21 a day); two thirds up to 9 ($359,983, $70 a day); most net result a day at 24 contracts ($963,113, $107 a day); participation limit: up to 1 contract (0.9% of the entries and 8.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.4% late there; 100% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($1,498 a day, Sharpe 1.28), two thirds up to 6 ($1,498 a day, Sharpe 1.28); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.2% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($891 a day, Sharpe 1.02), two thirds up to 40 ($3,327 a day, Sharpe 0.76).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.31 against 0.08 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.38 and 0.15): on NQ 1.33 over the whole history and 1.54 for 2024-26 (reference set-up: 0.04 and 0.71), on ES 0.92 and 1.75 (−0.33 and 0.18), on MNQ 1.31 and 1.47 (−0.02 and 0.60), on MES 0.73 and 1.41 (−0.45 and −0.10). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.83 on NQ and 0.26 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.19 and 0.94 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 134500 (the largest value tested); `StartTime` 84500 (the largest value tested).
- Candidate `s1` scored 0.63. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.82. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored 0.59. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s1c` scored 0.29. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives" in [how the optimization was done](../optimized/README.md#how-the-optimization-was-done)).
- Candidate `s1a` scored 0.60. It was the first study's choice before that study was made again on 2026-12-01 (orders that go out together priced as one order; the second candidate measured from the chosen set itself); its runs had been made, so it stays in the comparison.
- Candidate `s2` (delivered) scored 1.31. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.83 (the study's final choice, `s2`, on the same days 1.19, the reference set-up 0.30); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.83 (the study's final choice, `s2`, on the same days 1.19, the reference set-up 0.30); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.22 (the study's final choice, `s2`, on the same days 0.94, the reference set-up −0.20); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.26 (the study's final choice, `s2`, on the same days 0.94, the reference set-up −0.20). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.08) | $35 (0.20 / 0.77; $114,731; 0.38) | $2 (0.12 / 0.68; $13,596; 0.29) | −$47 (−0.47 / 0.26; $158,311; −0.08) | −$4 (−0.38 / 0.04; $9,968; −0.28) |
| `s1` (0.63) | $200 (0.80 / 1.26; $74,575; 0.94) | $19 (0.75 / 1.19; $8,375; 0.86) | $37 (0.27 / 0.91; $91,605; 0.46) | $5 (0.34 / 0.71; $7,646; 0.28) |
| `s1a` (0.60) | $170 (0.68 / 1.27; $77,764; 0.80) | $16 (0.63 / 1.19; $9,439; 0.74) | $37 (0.28 / 1.07; $112,830; 0.54) | $7 (0.44 / 0.76; $6,661; 0.32) |
| `s1b` (0.82) | $233 (0.96 / 1.61; $142,844; 1.07) | $24 (0.97 / 1.60; $14,493; 1.10) | $83 (0.64 / 0.93; $60,556; 0.62) | $6 (0.42 / 0.74; $6,123; 0.47) |
| `s1c` (0.29) | $71 (0.39 / 0.50; $91,649; 0.36) | $7 (0.37 / 0.44; $9,406; 0.31) | $18 (0.19 / 0.60; $63,821; 0.40) | −$0.5 (−0.05 / 0.41; $7,829; 0.09) |
| `s1h` (0.59) | $125 (0.61 / 1.54; $90,964; 0.87) | $12 (0.55 / 1.44; $11,041; 0.81) | $12 (0.11 / 1.05; $109,287; 0.43) | $3 (0.26 / 0.76; $6,785; 0.27) |
| `s2` (1.31), delivered | $281 (1.42 / 1.61; $55,602; 1.43) | $28 (1.38 / 1.54; $5,628; 1.39) | $128 (1.15 / 1.85; $45,282; 1.33) | $11 (0.91 / 1.52; $4,548; 1.07) |

- Candidate `s1`, what differs from the delivered settings: `EndTime` 134500 → 114500, `PfePeriod` 17 → 14, `StartTime` 84500 → 64500, bar period (minutes) 74 → 59 (on every market).
- Candidate `s1a`, what differs from the delivered settings: `EndTime` 134500 → 114500, `PfePeriod` 17 → 14, `PfeSmooth` 14 → 10, `StartTime` 84500 → 64500, bar period (minutes) 74 → 59 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EndTime` 134500 → 94500, `PfePeriod` 17 → 14, `PfeSmooth` 14 → 10, `StartTime` 84500 → 54500, bar period (minutes) 74 → 88 (on every market).
- Candidate `s1c`, what differs from the delivered settings: `FlattenAtWindowEnd` false → true, `EndTime` 134500 → 114500, `PfePeriod` 17 → 14, `StartTime` 84500 → 64500, bar period (minutes) 74 → 88 (on every market).
- Candidate `s1h`, what differs from the delivered settings: `FlattenAtWindowEnd` false → true, `EndTime` 134500 → 114500, `PfePeriod` 17 → 14, `PfeSmooth` 14 → 10, `StartTime` 84500 → 64500, bar period (minutes) 74 → 59 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1800 sets per market.

First-grid choice: EndTime=114500, FlattenAtWindowEnd=False, PfePeriod=14, PfeSmooth=14, StartTime=64500, BarMinutes=59 (NQ); EndTime=114500, FlattenAtWindowEnd=False, PfePeriod=14, PfeSmooth=14, StartTime=64500, BarMinutes=59 (ES).
Bars: [32, 33, 41, 59, 88] -> [41, 50, 59, 68, 74, 88] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [114500, 124500, 134500], ES [114500, 124500, 134500] (upper edge, beyond it, by the list's step)
- PfePeriod: NQ [11, 14, 17], ES [11, 14, 17] (refined: half-gaps)
- PfeSmooth: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- StartTime: NQ [64500, 74500, 84500], ES [64500, 74500, 84500] (upper edge, beyond it, by the list's step)

Sets per market per bar period: 81; per market: 486.

</details>

- **Independent review** ([b12](../optimized-originals/reviews/b12.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 9; corrected or answered since: 5, 9.
