# Strategy AI-6: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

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
- **Result:** optimized settings delivered (candidate `s1b`): score 0.14 against -0.77 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.28 against -0.75). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AIStrategy6ShortandLongOptimized.cs`](../optimized-originals/AIStrategy6ShortandLongOptimized.cs), labeled `AIStrategy6ShortandLongOptimized`; its defaults are the settings for NQ and MNQ on 19-minute bars. ES and MES: 19-minute bars, and set `RangeThresholdPoints=29.6000000000052`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `RangeThresholdPoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2154 trades), ES (2605 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 1 → 2, `ParabolicStopFraction` 0.005 → 0.004, bar period (minutes) 12 → 19.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 1 → 2, `ParabolicStopFraction` 0.005 → 0.004, `RangeThresholdPoints` 148.000000000026 → 29.6000000000052, bar period (minutes) 12 → 19.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,545 | −$86 | −0.81 | −1.13 | 0.73 | $228,860 |
| Optimized (delivered) | NQ | 2,154 | $90 | 0.62 | 0.38 | 1.25 | $55,239 |
| Reference set-up | MNQ | 1,571 | −$9 | −0.81 | −1.11 | 0.74 | $24,194 |
| Optimized (delivered) | MNQ | 2,171 | $8 | 0.55 | 0.24 | 1.22 | $5,020 |
| Reference set-up | ES | 10 | −$4 | −0.42 | −0.70 | 0.20 | $8,279 |
| Optimized (delivered) | ES | 2,605 | $12 | 0.13 | 0.14 | 1.05 | $72,165 |
| Reference set-up | MES | 10 | −$1 | −0.54 | −0.70 | 0.20 | $842 |
| Optimized (delivered) | MES | 2,036 | −$2 | −0.24 | −0.25 | 0.93 | $6,963 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$86 → $90 (Sharpe −0.81 → 0.62, since 2024 −1.13 → 0.38); MNQ −$9 → $8 (Sharpe −0.81 → 0.55, since 2024 −1.11 → 0.24); ES −$4 → $12 (Sharpe −0.42 → 0.13, since 2024 −0.70 → 0.14); MES −$1 → −$2 (Sharpe −0.54 → −0.24, since 2024 −0.70 → −0.25). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $90 → $49; MNQ $8 → $3; ES $12 → −$28; MES −$2 → −$10.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 356%; MNQ 415%; ES 1678%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,200, 2020 $51,111, 2021 $18,971, 2022 $22,221, 2023 $23,540, 2024 −$19,042, 2025 $81,680, 2026 −$1,477; ES 2019 $2,174, 2020 $14,526, 2021 −$506, 2022 −$982, 2023 −$3,525, 2024 −$23,429, 2025 $53,536, 2026 −$17,542.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $461,619, $90 a day); two thirds up to 2 ($920,427, $133 a day); most net result a day at 3 contracts ($1,378,410, $147 a day); participation limit: not met even by one contract (20.0% of the entries and 22.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $47,799, $8 a day); two thirds up to 2 ($95,325, $13 a day); most net result a day at 4 contracts ($190,083, $16 a day); participation limit: not met even by one contract (11.7% of the entries and 13.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $280,681, $12 a day); two thirds up to 1 ($280,681, $12 a day); most net result a day at 1 contract ($280,681, $12 a day); participation limit: up to 1 contract (7.8% of the entries and 7.9% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (11.9% of the entries and 13.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.4% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($298 a day, Sharpe 0.56), two thirds up to 8 ($417 a day, Sharpe 0.41); ES: at least nine tenths of the executed exits on time up to 5 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 1.8% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($5 a day, Sharpe 0.06), two thirds up to 1 ($5 a day, Sharpe 0.06).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.14 against −0.77 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.28 and −0.75): on NQ 0.72 over the whole history and 0.26 for 2024-26 (reference set-up: −0.71 and −1.08), on ES 0.16 and −0.02 (−0.46 and −0.76), on MNQ 0.66 and 0.11 (−0.72 and −1.09), on MES −0.33 and −0.42 (−0.59 and −0.77). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$3,105 on MES, against $182,204 on NQ, $16,032 on MNQ and $24,251 on ES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.51 on NQ and −0.38 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.71 and −0.03 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `BarMinutes` 19 (the largest value tested).
- Candidate `s1` scored 0.13. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.14. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.13. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.30 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.71, the reference set-up −0.81); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.51 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.71, the reference set-up −0.81); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.60 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.03, the reference set-up −0.53); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.38 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.03, the reference set-up −0.53). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.77) | −$86 (−0.81 / −1.13; $228,860; −0.90) | −$9 (−0.81 / −1.11; $24,194; −0.91) | −$4 (−0.42 / −0.70; $8,279; −0.61) | −$1 (−0.54 / −0.70; $842; −0.68) |
| `s1` (0.13) | $81 (0.61 / 0.29; $71,335; 0.55) | $7 (0.53 / 0.19; $6,746; 0.46) | $2 (0.02 / −0.12; $43,196; −0.02) | −$4 (−0.44 / −0.41; $5,703; −0.45) |
| `s1b` (0.14), delivered | $90 (0.62 / 0.38; $55,239; 0.49) | $8 (0.55 / 0.24; $5,020; 0.39) | $12 (0.13 / 0.14; $72,165; 0.07) | −$2 (−0.24 / −0.25; $6,963; −0.37) |
| `s2` (0.13) | $80 (0.60 / 0.26; $73,066; 0.52) | $7 (0.54 / 0.20; $6,746; 0.47) | −$0.1 (−0.00 / −0.16; $45,038; −0.04) | −$4 (−0.42 / −0.37; $5,317; −0.41) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ParabolicStopFraction` 0.004 → 0.0035, `RangeThresholdPoints` 148.000000000026 → 160.000000000026; ES and MES: `ParabolicStopFraction` 0.004 → 0.0035, `RangeThresholdPoints` 29.6000000000052 → 32.0000000000052.
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ParabolicStopFraction` 0.004 → 0.0035, `RangeThresholdPoints` 148.000000000026 → 160; ES and MES: `ParabolicStopFraction` 0.004 → 0.0035, `RangeThresholdPoints` 29.6000000000052 → 32.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 594 sets per market.

First-grid choice: CrossLookbackBars=2.0, ParabolicStopFraction=0.0035, RangeThresholdPoints=160.000000000026, BarMinutes=19.0 (NQ); CrossLookbackBars=2.0, ParabolicStopFraction=0.0035, RangeThresholdPoints=32.0000000000052, BarMinutes=19.0 (ES).
Bars: [5, 12, 19] -> [12, 19, 24, 29] (upper edge, beyond it).

- CrossLookbackBars: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- ParabolicStopFraction: NQ [0.00325, 0.0035, 0.00375], ES [0.00325, 0.0035, 0.00375] (refined: half-gaps)
- RangeThresholdPoints: NQ [154.0, 160.0, 166.0], ES [30.8, 32.0, 33.2] (refined: half-gaps)

Sets per market per bar period: 27; per market: 108.

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 11, 12, 13, 14; corrected or answered since: 14. The reviewer on the weight of the evidence (figures as they were on that day): In 594 sets, the delivered runner-up scored 0.31 with a 0.11 neighborhood spanning −0.68 to 0.40 among its immediate neighbors. The first-grid overfitting rate was 7.5%, walk-forward 0.44/−0.52. ES gained $55,667 in 2025 against $30,874 over the full history. Its best 5% supplied 1,320% of net. Doubled costs leave $64/day NQ, −$21 ES and −$9 MES.
