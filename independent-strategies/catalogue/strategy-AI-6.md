# Strategy AI-6: the author's open-source classes

Written 2026-11-30 22:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `AIStrategy6ShortandLong`

*Version:* the author's release.

The strategy buys when a bar’s high-low range crosses above a fixed point threshold and sells short when it crosses below the same level. It pairs each entry with an exit for the opposite side and applies a percentage parabolic stop.

- **Entry rule:** On each primary bar update after the warm-up check, Range reads High[0] minus Low[0]. CrossAbove compares that series with 148.000000000026 using a one-bar look-back. A cross to strictly above the threshold calls EnterLong() followed by ExitShort(). Otherwise CrossBelow tests for a cross to strictly below the same threshold over one bar and calls EnterShort() followed by ExitLong(). All four calls submit managed market orders when applicable. The class inherits the platform calculation mode.
- **Exits:** The class configures SetParabolicStop in CalculationMode.Percent at 0.005 (0.5%) for both sides. A range cross below the threshold requests a long exit after the short entry call. A cross above requests a short exit after the long entry call. The class specifies no profit target or timed exit and leaves session-close handling at the platform default.
- **Filters and limits:** The method returns while CurrentBars[0] < BarsRequiredToTrade, allowing evaluation at equality. The class supplies no session, weekday, position or P&L filter. Its explicit defaults include IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() and EnterShort() omit quantity and use the strategy's default order quantity. The source defines no sizing parameter or rule to increase quantity.
- **Documented set-up:** The completed Q4 2024 portfolio sheet lists this class twice on NQ, on 12-minute and 7-minute bars, during the September 19 to December 19 forward test. Both parameter cells are blank. The source sets the threshold, one-bar crossing window and 0.5% stop internally. The sources give no class-specific session window.
- **Needs:** The primary price series supplies NinjaTrader’s built-in Range indicator. A copy of the indicator is included in the download and the strategy adds it to the chart. There is no added data series or explicit tick-data dependency.
- **Limits:** The author numbers the AI-generated strategies separately from the regular ATS series. The strategy passes 148.000000000026 to NinjaTrader’s crossover methods. The source does not say how those methods handle equality or floating-point tolerance.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:2-5`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:214-218`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:234-236`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:279-295`, `strategies/strategy-70.md:47-47`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:319-319`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:121-121`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-4`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs:22-48`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs:50-67`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs:2-3`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs:28-33`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs:48-51`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:2-5`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:68-69`.

**Files.** [`AIStrategy6ShortandLong.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs), [`@Range.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs).

**The author's published back-tests and sheets.**

24 rows of the author's own result sheets and posts name this class (24 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 12 minute | 2024-09-19 to 2024-12-19 | $3,915 | 1.51 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 3 |
| forward test | NQ | 12 minute | 2024-09-19 to 2024-12-19 | $3,915 | 1.51 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 3 |
| forward test | NQ | 12 minute | 2024-09-19 to 2024-12-19 | $3,915 | 1.51 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 3 |
| forward test | NQ | 7 minute | 2024-09-19 to 2024-12-19 | -$3,475 | 0.59 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 4 |
| forward test | NQ | 7 minute | 2024-09-19 to 2024-12-19 | -$3,475 | 0.59 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 4 |
| forward test | NQ | 7 minute | 2024-09-19 to 2024-12-19 | -$3,475 | 0.59 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 4 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 879 | $12,850 | 0.07 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 12-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.005`, `RangeThresholdPoints=148.000000000026`, `CrossLookbackBars=1`.
- **To know before running it:** The queue formatter writes the Optimized parity threshold as 148.0. Use the exact text 148.000000000026 in Optimized parity and unscaled final reference runs. For every stage 1 grid chunk, retain its exact first RangeThresholdPoints value from stage1. Use that value for both endpoints of a singleton, or use the original step of 12 on NQ or 2.4 on ES when varied. The full-grid minima are 88.000000000026 and 17.6000000000052 respectively. Preserve the selected grid threshold in finalist runs, including the micros. Rounding can affect comparisons when the bar range equals the rounded threshold.
- **Comparison with the author's class:** 1,544 identical trades on NQ, 12-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.20 against -0.73 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.33 against -0.71). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AIStrategy6ShortandLongOptimized.cs`](../optimized-originals/AIStrategy6ShortandLongOptimized.cs), labeled `AIStrategy6ShortandLongOptimized`; its defaults are the settings for NQ and MNQ on 19-minute bars. ES and MES: 19-minute bars, and set `RangeThresholdPoints=29.6000000000052`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `RangeThresholdPoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2154 trades), ES (2605 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 1 → 2, `ParabolicStopFraction` 0.005 → 0.004, bar period (minutes) 12 → 19.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 1 → 2, `ParabolicStopFraction` 0.005 → 0.004, `RangeThresholdPoints` 148.000000000026 → 29.6000000000052, bar period (minutes) 12 → 19.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,545 | −$78 | −0.73 | −1.00 | 0.76 | $215,327 |
| Optimized (delivered) | NQ | 2,154 | $97 | 0.66 | 0.46 | 1.27 | $52,917 |
| Reference set-up | MNQ | 1,571 | −$8 | −0.76 | −1.04 | 0.75 | $23,238 |
| Optimized (delivered) | MNQ | 2,171 | $9 | 0.58 | 0.29 | 1.23 | $4,893 |
| Reference set-up | ES | 10 | −$4 | −0.42 | −0.70 | 0.21 | $8,253 |
| Optimized (delivered) | ES | 2,605 | $15 | 0.17 | 0.19 | 1.07 | $69,510 |
| Reference set-up | MES | 10 | −$1 | −0.54 | −0.70 | 0.21 | $839 |
| Optimized (delivered) | MES | 2,036 | −$2 | −0.19 | −0.19 | 0.94 | $6,771 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$78 → $97 (Sharpe −0.73 → 0.66, since 2024 −1.00 → 0.46); MNQ −$8 → $9 (Sharpe −0.76 → 0.58, since 2024 −1.04 → 0.29); ES −$4 → $15 (Sharpe −0.42 → 0.17, since 2024 −0.70 → 0.19); MES −$1 → −$2 (Sharpe −0.54 → −0.19, since 2024 −0.70 → −0.19). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size.
- **With the costs doubled** (net result a day at one contract): NQ $97 → $64; MNQ $9 → $4; ES $15 → −$21; MES −$2 → −$9.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 329%; MNQ 389%; ES 1320%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,212, 2020 $52,144, 2021 $19,282, 2022 $23,453, 2023 $23,830, 2024 −$18,234, 2025 $86,807, 2026 $4,838; ES 2019 $2,213, 2020 $15,886, 2021 −$311, 2022 $7, 2023 −$3,360, 2024 −$23,121, 2025 $55,667, 2026 −$16,107.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $463,006, $97 a day); two thirds up to 2 ($923,936, $154 a day); most net result a day at 4 contracts ($1,844,526, $196 a day); participation limit: not met even by one contract (17.9% of the entries and 20.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $47,913, $9 a day); two thirds up to 3 ($143,256, $18 a day); most net result a day at 5 contracts ($238,410, $21 a day); participation limit: up to 1 contract (7.4% of the entries and 9.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $281,354, $15 a day); two thirds up to 1 ($281,354, $15 a day); most net result a day at 1 contract ($281,354, $15 a day); participation limit: up to 1 contract (3.9% of the entries and 4.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (6.8% of the entries and 7.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 8.4% late there); 90% of the one-contract Sharpe ratio up to 4 ($298 a day, Sharpe 0.56), two thirds up to 8 ($417 a day, Sharpe 0.41); ES: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 1.8% late there); 90% of the one-contract Sharpe ratio up to 1 ($5 a day, Sharpe 0.06), two thirds up to 1 ($5 a day, Sharpe 0.06).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.20 against −0.73 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.33 and −0.71): on NQ 0.76 over the whole history and 0.34 for 2024-26 (reference set-up: −0.65 and −0.97), on ES 0.20 and 0.03 (−0.46 and −0.76), on MNQ 0.70 and 0.16 (−0.67 and −1.02), on MES −0.27 and −0.36 (−0.58 and −0.76). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$2,441 on MES, against $197,332 on NQ, $17,103 on MNQ and $30,874 on ES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.44 on NQ and −0.52 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.74 and −0.01 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `BarMinutes` 19 (the largest value tested).
- Candidate `s1` scored 0.18. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.20. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.32 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.74, the reference set-up −0.73); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.44 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.74, the reference set-up −0.73); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.58 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.01, the reference set-up −0.53); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.52 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.01, the reference set-up −0.53). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.73) | −$78 (−0.73 / −1.00; $215,327; −0.81) | −$8 (−0.76 / −1.04; $23,238; −0.85) | −$4 (−0.42 / −0.70; $8,253; −0.61) | −$1 (−0.54 / −0.70; $839; −0.67) |
| `s1` (0.18) | $87 (0.65 / 0.35; $69,715; 0.60) | $8 (0.56 / 0.23; $6,649; 0.50) | $4 (0.06 / −0.08; $41,922; 0.02) | −$4 (−0.39 / −0.36; $5,245; −0.40) |
| `s1b` (0.20), delivered | $97 (0.66 / 0.46; $52,917; 0.55) | $9 (0.58 / 0.29; $4,893; 0.43) | $15 (0.17 / 0.19; $69,510; 0.11) | −$2 (−0.19 / −0.19; $6,771; −0.31) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ParabolicStopFraction` 0.004 → 0.0035, `RangeThresholdPoints` 148.000000000026 → 160.000000000026; ES and MES: `ParabolicStopFraction` 0.004 → 0.0035, `RangeThresholdPoints` 29.6000000000052 → 32.0000000000052.

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 11, 12, 13, 14; corrected or answered since: 14. The reviewer on the weight of the evidence (figures as they were on that day): In 594 sets, the delivered runner-up scored 0.31 with a 0.11 neighborhood spanning −0.68 to 0.40 among its immediate neighbors. The first-grid overfitting rate was 7.5%, walk-forward 0.44/−0.52. ES gained $55,667 in 2025 against $30,874 over the full history. Its best 5% supplied 1,320% of net. Doubled costs leave $64/day NQ, −$21 ES and −$9 MES.
