# Strategy 70: the author's open-source classes

Written 2026-11-30 23:55 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-70.md`](../../strategies/strategy-70.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Auto Strategy 47 | NQ | Core | armed | 112 | 76 | 53.9 | 1.12 | $22,910 | $205 | -$73,405 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 27). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `AutoStrategy`

*Version:* the author's release.

AutoStrategy buys when the average of a 14-period RSI crosses above 34. A percentage-based parabolic stop manages the long position.

- **Entry rule:** On a primary bar update under the inherited calculation schedule, CrossAbove(RSI(14, 3).Values[1], 34, 1) tests for an upward crossing in the current one-bar lookback. Values[1] is the averaged RSI plot. The crossing must finish strictly above 34. Touching 34 or staying above it across consecutive bars does not trigger a fresh crossing. When the test passes, EnterLong() submits a managed market buy. The class has no short order or explicit flat-position check.
- **Exits:** State.Configure calls SetParabolicStop(CalculationMode.Percent, 0.02). The managed parabolic stop starts at a distance of 2% of entry price. The source supplies no explicit profit target, reverse entry, timed exit, or override of the platform's session-close handling.
- **Filters and limits:** The strategy returns while CurrentBars[0] < BarsRequiredToTrade. It checks the signal starting at equality. The source imposes no intraday or weekday restriction. It assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() passes no quantity. The platform supplies the default strategy quantity. The source defines no sizing formula or quantity parameter.
- **Documented set-up:** The July 2023 release tested July 1, 2022 through July 1, 2023. For September 2023 contracts the table gives ES and MES at 38 minutes, NQ at 53 and MNQ at 60. It also gives HG and MHG at 21 minutes, M2K at 26, MYM at 31, YM at 34 and RTY at 38. The Q1 2024 backtest sheet lists Strategy 70 (AI 1) on NQ at 58 minutes. The Q3 2024 forward-test sheet and October 14 Q4 portfolio show AutoStrategy on NQ 09-24 at 58 minutes. The completed Q4 sheet for September 19 to December 19, 2024 repeats the 58-minute period. Those rows supply no class-specific session window or parameter override.
- **Needs:** The strategy uses NinjaTrader RSI on its primary input and adds RSI(14, 3) and RSI(14, 1) to the chart. Only RSI(14, 3).Values[1] feeds the entry. It adds no secondary data series and requests no tick data.
- **Limits:** The second RSI's smoothing length of 1 affects only its plotted display. The class leaves calculation timing, session close and order fills to NinjaTrader. The deployment rows do not specify overrides for those controls.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:1-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:246-258`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:294-296`, `strategies/strategy-70.md:18-29`, `strategies/strategy-70.md:39-48`, `data/manifests/images.json:13788-13795`, `data/ocr/29c139bb90a3a04aa85b645e8592febcb86801133f15c5b4fa1e484628312063.txt:1-11`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:53`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:159`, `content/ats-research/2024-10-14-mudder-report-2024-q4-forward-test/index.md:1-3`, `content/ats-research/2024-10-14-mudder-report-2024-q4-forward-test/index.md:53-57`, `data/manifests/images.json:11208-11216`, `data/ocr/0a92f0f16cb62aaa7604c19d367325433b567567964af35c60b07cc87daf6144.txt:1-6`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-2`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:7`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:4-5`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:50-54`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:69-69`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:88-88`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs:28-54`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs:57-68`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs:53-57`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs:63-66`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs:117-135`.

**Files.** [`AutoStrategy.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs), [`@RSI.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs).

**The author's published back-tests and sheets.**

21 rows of the author's own result sheets and posts name this class (20 forward test, 1 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 58 minute | 2022-12-22 to 2023-12-22 | $34,075 | 2.00 | -$8,600 | 61 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 53 |
| forward test | NQ |  |  | $8,495 |  |  | 21 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test |  | 58 minute | 2024-09-19 to 2024-12-19 | -$9,505 | 0.12 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 7 |
| forward test |  |  | 2024-09-19 to 2024-12-19 | -$9,505 |  |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Qty & Bar Graph", row 53 |
| forward test |  | 58 minute | 2024-09-19 to 2024-12-19 | -$9,505 | 0.12 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 7 |
| forward test |  |  | 2024-09-19 to 2024-12-19 | -$9,505 |  |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Qty & Bar Graph", row 53 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 10).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 553 | $94,890 | 0.42 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 58-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.02`, `RsiPeriod=14`, `RsiSmooth=3`, `RsiCrossLevel=34`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 524 identical trades on NQ, 58-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.94 against 0.58 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.99 against 0.59). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategyOptimized.cs`](../optimized-originals/AutoStrategyOptimized.cs), labeled `AutoStrategyOptimized`; its defaults are the settings for NQ and MNQ on 52-minute bars. ES and MES: 52-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (815 trades), ES (831 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ParabolicStopFraction` 0.02 → 0.04, `RsiPeriod` 14 → 8, `RsiSmooth` 3 → 4, bar period (minutes) 58 → 52.
- **Changed from the reference set-up, ES and MES:** `ParabolicStopFraction` 0.02 → 0.04, `RsiPeriod` 14 → 8, `RsiSmooth` 3 → 4, bar period (minutes) 58 → 52.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 522 | $16 | 0.14 | 0.44 | 1.05 | $71,783 |
| Optimized (delivered) | NQ | 807 | $107 | 0.69 | 0.91 | 1.24 | $62,916 |
| Reference set-up | MNQ | 499 | $2 | 0.20 | 0.48 | 1.07 | $6,632 |
| Optimized (delivered) | MNQ | 773 | $10 | 0.64 | 0.85 | 1.22 | $6,188 |
| Reference set-up | ES | 474 | $42 | 0.63 | 1.31 | 1.31 | $31,819 |
| Optimized (delivered) | ES | 824 | $66 | 0.74 | 1.19 | 1.27 | $34,540 |
| Reference set-up | MES | 315 | $6 | 0.74 | 1.22 | 1.38 | $2,228 |
| Optimized (delivered) | MES | 527 | $7 | 0.72 | 1.15 | 1.26 | $3,590 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $16 → $107 (Sharpe 0.14 → 0.69, since 2024 0.44 → 0.91); MNQ $2 → $10 (Sharpe 0.20 → 0.64, since 2024 0.48 → 0.85); ES $42 → $66 (Sharpe 0.63 → 0.74, since 2024 1.31 → 1.19); MES $6 → $7 (Sharpe 0.74 → 0.72, since 2024 1.22 → 1.15).
- **With the costs doubled** (net result a day at one contract): NQ $107 → $94; MNQ $10 → $8; ES $66 → $54; MES $7 → $5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 182%; MNQ 198%; ES 172%; MES 188%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $21,608, 2020 $21,911, 2021 $27,670, 2022 $1,436, 2023 $7,868, 2024 $23,667, 2025 $90,967, 2026 $22,963; ES 2019 $6,596, 2020 $14,316, 2021 $6,041, 2022 −$1,059, 2023 $7,657, 2024 $23,855, 2025 $28,729, 2026 $47,897.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 48: 0.59, 50: 0.52, **52: 0.93**, 54: 0.72, 56: 0.76 (mean 0.70; the five side by side 0.75, mean correlation of their daily results 0.85; 8% of their entries and 84% of their exits fall on the same time and side as one on another of the five charts); ES 48: 0.93, 50: 0.82, **52: 1.05**, 54: 1.19, 56: 1.11 (mean 1.02; the five side by side 1.09, mean correlation of their daily results 0.82; 9% of their entries and 86% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,961,918, $388 a day); two thirds up to 20 ($9,806,227, $1,430 a day); most net result a day at 58 contracts ($28,437,042, $2,273 a day); participation limit: not met even by one contract (59.5% of the entries and 61.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $201,981, $37 a day); two thirds up to 22 ($1,111,431, $149 a day); most net result a day at 66 contracts ($3,337,853, $243 a day); participation limit: not met even by one contract (43.5% of the entries and 54.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $2,255,140, $475 a day); two thirds up to 51 ($14,378,487, $2,241 a day); the net result a day still grows at 150 contracts, the largest size searched ($42,312,910, $3,855 a day); participation limit: not met even by one contract (28.2% of the entries and 0.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $161,686, $33 a day); two thirds up to 30 ($969,933, $148 a day); most net result a day at 96 contracts ($3,104,208, $252 a day); participation limit: not met even by one contract (40.4% of the entries and 10.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 8.4% late there); 90% of the one-contract Sharpe ratio up to 2 ($191 a day, Sharpe 0.63), two thirds up to 5 ($420 a day, Sharpe 0.56); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 6.1% late there); 90% of the one-contract Sharpe ratio up to 25 ($1,509 a day, Sharpe 0.70), two thirds up to 50 ($2,400 a day, Sharpe 0.59).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.94 against 0.58 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.99 and 0.59): on NQ 0.86 over the whole history and 0.99 for 2024-26 (reference set-up: 0.16 and 0.26), on ES 0.82 and 1.28 (0.66 and 1.29), on MNQ 0.71 and 0.92 (0.23 and 0.27), on MES 0.67 and 1.24 (0.63 and 1.16). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.08 on NQ and −0.40 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.68 and 0.78 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.72. In 72% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `ParabolicStopFraction` 0.04 (the largest value tested); `RsiPeriod` 8 (the smallest value tested); `RsiSmooth` 4 (the largest value tested).
- Candidate `s1` scored 0.81. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.94. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.93. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.26 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.68, the reference set-up 0.24); NQ, chosen from both instruments' earlier years: −0.08 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.68, the reference set-up 0.24); ES, chosen from the instrument's own earlier years: −0.38 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.78, the reference set-up 0.61); ES, chosen from both instruments' earlier years: −0.40 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.78, the reference set-up 0.61). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.58) | $16 (0.14 / 0.44; $71,783; 0.21) | $2 (0.20 / 0.48; $6,632; 0.25) | $42 (0.63 / 1.31; $31,819; 0.97) | $6 (0.74 / 1.22; $2,228; 0.89) |
| `s1` (0.81) | $87 (0.57 / 0.57; $62,714; 0.81) | $9 (0.57 / 0.64; $6,292; 0.83) | $53 (0.63 / 1.05; $35,789; 0.87) | $5 (0.53 / 1.00; $3,643; 0.73) |
| `s1b` (0.94), delivered | $107 (0.69 / 0.91; $62,916; 0.93) | $10 (0.64 / 0.85; $6,188; 0.82) | $66 (0.74 / 1.19; $34,540; 1.05) | $7 (0.72 / 1.15; $3,590; 0.95) |
| `s2` (0.93) | $111 (0.66 / 1.04; $74,652; 0.90) | **$12 (0.68 / 1.01; $8,066; 0.88)** | **$74 (0.81 / 1.34; $48,881; 1.08)** | $7 (0.64 / 1.28; $4,980; 0.88) |

- Candidate `s1`, what differs from the delivered settings: `ParabolicStopFraction` 0.04 → 0.0325, `RsiSmooth` 4 → 3, bar period (minutes) 52 → 64 (on every market).
- Candidate `s2`, what differs from the delivered settings: `ParabolicStopFraction` 0.04 → 0.0325, `RsiPeriod` 8 → 6, `RsiSmooth` 4 → 3, bar period (minutes) 52 → 67 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5670 sets per market.

First-grid choice: CrossLookbackBars=1.0, ParabolicStopFraction=0.0325, RsiCrossLevel=34.0, RsiPeriod=8.0, RsiSmooth=3.0, BarMinutes=64.0 (NQ); CrossLookbackBars=1.0, ParabolicStopFraction=0.0325, RsiCrossLevel=34.0, RsiPeriod=8.0, RsiSmooth=3.0, BarMinutes=64.0 (ES).
Bars: [46, 52, 58, 64, 70] -> [58, 61, 64, 67, 70] (refined: half-gaps (neighbours and midpoints)).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ParabolicStopFraction: NQ [0.03125, 0.0325, 0.03375], ES [0.03125, 0.0325, 0.03375] (refined: half-gaps)
- RsiCrossLevel: NQ [27, 34, 41], ES [27, 34, 41] (refined: half-gaps)
- RsiPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- RsiSmooth: NQ [2, 3, 4], ES [2, 3, 4] (refined: half-gaps)

Sets per market per bar period: 81; per market: 405.

</details>

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 9, 10, 11; corrected or answered since: 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 5,670/405 settings, first-grid walk-forward scored −0.08/−0.40 and overfitting was 72%. The delivered candidate’s neighbors ranged from 0.21 to 0.98. NQ made money in all eight years and ES in seven. The best 5% supplied 182%/172% and double costs leave $94/$54. The cost model correctly classifies parabolic stops. Actual intrabar stop paths remain unverified.


### `AutoStrategy63`

*Version:* the author's release.

Trades only the short side when a bar closes at the high so far in the trading day. The strategy requests an exit when the close reaches or exceeds the first daily pivot resistance level, R1.

- **Entry rule:** On each OnBarUpdate after the primary series passes its warm-up check, compare the current trading-day high with Close[0]. If ApproxCompare returns zero, call EnterShort() to submit a market order. The current bar contributes to the high, and the test allows a tie with an earlier high.
- **Exits:** After the entry test, independently compare current daily R1 with Close[0]. If ApproxCompare returns zero or less, call ExitShort() for a market exit. The intraday-data pivot uses the preceding trading day to compute R1 as twice the average of its high, low and close minus its low. The class defines no explicit stop, target or timed exit.
- **Filters and limits:** The strategy returns while CurrentBars[0] is below BarsRequiredToTrade and starts checking on equality. There is no explicit position, time-of-day or weekday filter. IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterShort() supplies no explicit quantity, so the platform supplies the order size. ExitShort() also omits a quantity. The source does not set a size or change it after a trade.
- **Documented set-up:** The July 28, 2023 release tested a custom market list from July 1, 2022 to July 1, 2023. The AI 5 table includes 57-minute NQ, 39-minute ES, 40-minute MNQ and 58-minute MES bars. The September 26 Q3 sheet lists 13-minute NQ and MNQ bars for September 8, 2022 through September 8, 2023. It gives no clock window or parameter overrides for either row. The May 28, 2024 forward-test update also lists NQ and ES for AI 5. Its sheet gives instruments and first entry dates without specifying bar periods.
- **Needs:** The strategy charts the NinjaTrader indicators CurrentDayOHL and Pivots and reads plot 1 of each. CurrentDayOHL uses the trading day of the intraday series. Pivots uses PivotRange.Daily and HLCCalculationMode.CalcFromIntradayData, so it uses the primary intraday bars. The class adds no series, tick-data feed or custom indicator.
- **Limits:** The entry and exit are separate checks and can both issue requests on the same bar. The class leaves Calculate and session-close handling at the inherited strategy settings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:20-29`, `strategies/strategy-70.md:46-46`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-254`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:272-274`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284-284`, `data/ocr/e1ecf6d4f5e10a407823bd31c2b6dc70a5308cc83e912c07d19d02760ea53ccf.txt:1-9`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-4`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:20-24`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:111-112`, `content/the-mudder-report/2023-11-28-the-mudder-report-40-forward-test-1ec/index.md:71-73`, `content/the-mudder-report/2023-11-28-the-mudder-report-40-forward-test-1ec/index.md:94-96`, `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/sheets/01-copy-of-copy-of-pivot-table-1.csv:187-193`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:2-4`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:79-79`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:369-374`, `forwardtest/README.md:9-11`, `forwardtest/book.csv:1-257`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs:29-53`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs:56-70`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@CurrentDayOHL.cs:83-107`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@CurrentDayOHL.cs:119-124`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:90-96`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:180-205`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:216-225`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:369-374`.

**Files.** [`AutoStrategy63.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs).

**The author's published back-tests and sheets.**

18 rows of the author's own result sheets and posts name this class (14 forward test, 4 backtest), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 13 minute | 2022-09-08 to 2023-09-08 | $38,120 | 3.56 | -$3,640 | 33 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MNQ | 13 minute | 2022-09-08 to 2023-09-08 | $3,275 | 3.76 | -$589 | 25 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | RTY |  |  | $3,660 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 192 |
| forward test | MNQ |  |  | $2,534 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 190 |
| forward test |  |  |  | $2,430 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 26 |
| forward test | ES |  |  | $950 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 187 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 16).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 81 | $41,455 | 0.43 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 13-minute bars; no settings.
- **Comparison with the author's class:** 312 identical trades on NQ, 13-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** no tested change beat the author's reference set-up (score -0.05; best candidate `s1` -0.05); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`AutoStrategy63Optimized.cs`](../optimized-originals/AutoStrategy63Optimized.cs), labeled `AutoStrategy63Optimized`; its defaults are the settings for NQ and MNQ on 13-minute bars. ES and MES: 13-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (312 trades), ES (996 trades).

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 307 | $10 | 0.15 | 0.12 | 1.08 | $42,130 |
| Reference set-up (delivered) | MNQ | 204 | $2 | 0.44 | −0.69 | 1.32 | $3,016 |
| Reference set-up (delivered) | ES | 984 | −$3 | −0.05 | 0.02 | 0.99 | $47,356 |
| Reference set-up (delivered) | MES | 494 | $1 | 0.16 | −0.42 | 1.05 | $4,416 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **With the costs doubled** (net result a day at one contract): NQ $10 → $6; MNQ $2 → $2; ES −$3 → −$16; MES $1 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 606%; MNQ 182%; ES no profit; MES 927%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,010, 2020 −$28,095, 2021 −$5,010, 2022 $42,245, 2023 $5,955, 2024 $5,485, 2025 −$10,255, 2026 $12,015; ES 2019 $4,079, 2020 −$21,148, 2021 −$13,781, 2022 $36,318, 2023 −$12,946, 2024 −$20,330, 2025 $9,637, 2026 $11,718.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $218,835, $10 a day); two thirds up to 3 ($656,642, $23 a day); most net result a day at 6 contracts ($1,313,633, $30 a day); participation limit: not met even by one contract (81.4% of the entries and 56.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $46,569, $6 a day); two thirds up to 15 ($232,660, $22 a day); most net result a day at 43 contracts ($667,065, $35 a day); participation limit: not met even by one contract (64.2% of the entries and 52.9% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (41.2% of the entries and 5.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $19,538, $1 a day); two thirds up to 2 ($39,082, $2 a day); most net result a day at 4 contracts ($78,181, $2 a day); participation limit: not met even by one contract (57.5% of the entries and 15.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 8.3% late there); 90% of the one-contract Sharpe ratio up to 1 ($3 a day, Sharpe 0.04), two thirds up to 1 ($3 a day, Sharpe 0.04); ES: no size with a positive result.

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s1`) scores −0.05 against −0.05 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.05 and 0.05): on NQ 0.09 over the whole history and 0.23 for 2024-26 (reference set-up: 0.09 and 0.23), on ES −0.07 and −0.05 (−0.07 and −0.05), on MNQ 0.44 and −0.37 (0.44 and −0.37), on MES −0.02 and −0.61 (−0.02 and −0.61).

How the choice was made and tested:

- Candidate `s1` scored −0.05. It is the study's choice over the whole grid.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.18 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.39, the reference set-up 0.39); NQ, chosen from both instruments' earlier years: 0.23 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.39, the reference set-up 0.39); ES, chosen from the instrument's own earlier years: −0.64 (the grid's own choice, candidate `s1`, not `reference`, on the same days −0.05, the reference set-up −0.05); ES, chosen from both instruments' earlier years: 0.08 (the grid's own choice, candidate `s1`, not `reference`, on the same days −0.05, the reference set-up −0.05). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 12 sets per market.

First-grid choice: BarMinutes=13 (NQ); BarMinutes=13 (ES).
Bars: [5, 8, 13, 18, 23, 28, 33, 39, 45, 52, 57, 65] -> [8, 10, 11, 13, 15, 16, 18] (refined: half-gaps (neighbours and midpoints)).


Sets per market per bar period: 1; per market: 7.

</details>

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 9, 11; corrected or answered since: 11. The reviewer on the weight of the evidence (figures as they were on that day): Twelve bar periods and five eligible settings are thin evidence for 13 minutes. Lower-half frequency was 111/252 and annual joint selection scored 0.23/0.08. NQ made $42,245 in 2022 against about $21,300 overall. Its best 5% supplied 606%. Doubled costs leave +$6/−$16 per day. Previous-day pivots and the high so far are observable at the close. Inherited session-close handling accounted for 127/312 NQ and 370/996 ES exits.


### `AutoStrategy67`

*Version:* the author's release.

AutoStrategy67 buys when a bar's high-minus-low range crosses above a fixed threshold. A native percentage-based parabolic stop manages the long position.

- **Entry rule:** On each OnBarUpdate, the class returns while CurrentBars[0] is below BarsRequiredToTrade. Once eligible, it calls EnterLong() for a market buy when CrossAbove(Range(), 148.000000000026, 1) detects an upward cross within one bar. Range() uses High[0] minus Low[0] on the primary series. The threshold is strictly above 148 points, so a range of exactly 148 points is still below it. The class inherits the platform's calculation timing.
- **Exits:** In State.Configure the class calls SetParabolicStop(CalculationMode.Percent, 0.005), establishing a 0.5% initial parabolic stop distance. NinjaTrader manages subsequent stop adjustments. The source defines no profit target, explicit market exit, time exit or short entry. Session-close handling is inherited.
- **Filters and limits:** The BarsRequiredToTrade check permits evaluation at equality. The class provides no adjustable signal settings, session window, day-of-week filter or flat-position check. It sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and leaves entry handling to the platform.
- **Size:** EnterLong() uses NinjaTrader's default order quantity. The source supplies no explicit contract count or position-sizing formula.
- **Documented set-up:** The July 2023 release tested July 1, 2022 through July 1, 2023. It shows NQ and MNQ on 24-minute bars, MYM on 17-minute bars, RTY on 16-minute bars and YM on 12-minute bars. The September 2023 sheet again lists 24-minute NQ and MNQ. In November 2023 the author described the parabolic stop as 0.5% and rounded the range threshold to 148. The Q1 2024 sheet lists 7-, 12- and 21-minute NQ for its December 22, 2022 to December 22, 2023 backtest. The Q2 sheet lists 1-, 2- and 3-minute NQ and MNQ for January 1 to March 22, 2024. The Q3 2024 forward-test table lists 7-, 12- and 21-minute NQ. The Q4 forward test ran from September 19 to December 19, 2024 and retained the original strategy on 7- and 12-minute NQ. Those rows label the strategy AIStrategy67 and leave the parameter column blank. The source specifies no intraday window.
- **Needs:** The built-in NinjaTrader Range indicator supplies the entry series and is also added to the chart in State.DataLoaded. Its source is included in the release. The strategy uses only the primary series and requests no intrabar tick series.
- **Limits:** The original class does not specify a numeric BarsRequiredToTrade, a Calculate mode, a session template or a session-close setting. It sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true and SupportsOptimizationGraph=false. The author's general backtest guidance specifies High tick-based fills. The Q4 forward-test rows give no historical fill-resolution setting. The extra digits in the coded threshold matter when inspecting crossings near 148 points.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:16-29`, `strategies/strategy-70.md:38-48`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-256`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:276-284`, `data/ocr/c3a4e123556de79188e92d0f4eb38c78d66c5eeeea8ea216f8458dd7a34ac69b.txt:1-5`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:113-114`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:59-61`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:42-47`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:151-153`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-9`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:46-50`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:68-69`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs:29-54`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs:56-67`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:27-34`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:47-51`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:85-98`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73`.

**Files.** [`AutoStrategy67.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs), [`@Range.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs).

**The author's published back-tests and sheets.**

73 rows of the author's own result sheets and posts name this class (45 forward test, 28 backtest), in 16 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 2 minute | 2024-01-01 to 2024-03-22 | $5,165 | 3.21 | -$4,710 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 44; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 44, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 44 |
| backtest | NQ | 3 minute | 2024-01-01 to 2024-03-22 | $3,310 | 3.18 | -$3,350 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 45; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 45, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 45 |
| backtest | NQ | 1 minute | 2024-01-01 to 2024-03-22 | $2,945 | 3.26 | -$1,305 | 2 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 43; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 43, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 43 |
| backtest | MNQ | 2 minute | 2024-01-01 to 2024-03-22 | $516 | 3.21 | -$153 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 47; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 47, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 47 |
| backtest | MNQ | 3 minute | 2024-01-01 to 2024-03-22 | $328 | 3.17 | -$120 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 48; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 48, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 48 |
| backtest | MNQ | 1 minute | 2024-01-01 to 2024-03-22 | $294 | 3.28 | -$129 | 2 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 46; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 46, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 46 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 38).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 1,271 | $22,365 | 0.07 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 12-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.005`, `RangeThresholdPoints=148.000000000026`, `CrossLookbackBars=1`.
- **To know before running it:** The author's general backtest method uses High tick-based fills. The Q4 forward-test rows give no fill-resolution setting. This historical study uses High resolution with one-minute fills.
- **Comparison with the author's class:** 649 identical trades on NQ, 12-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.39 against 0.34 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.37 against 0.38). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy67Optimized.cs`](../optimized-originals/AutoStrategy67Optimized.cs), labeled `AutoStrategy67Optimized`; its defaults are the settings for NQ and MNQ on 7-minute bars. ES and MES: 7-minute bars, and set `RangeThresholdPoints=21.6`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `RangeThresholdPoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1181 trades), ES (1401 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 1 → 2, `ParabolicStopFraction` 0.005 → 0.0065, `RangeThresholdPoints` 148.000000000026 → 108.000000000026, bar period (minutes) 12 → 7.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 1 → 2, `ParabolicStopFraction` 0.005 → 0.0065, `RangeThresholdPoints` 148.000000000026 → 21.6, bar period (minutes) 12 → 7.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 656 | $55 | 0.55 | 0.67 | 1.24 | $30,338 |
| Optimized (delivered) | NQ | 1,181 | $48 | 0.35 | 0.55 | 1.13 | $47,901 |
| Reference set-up | MNQ | 671 | $5 | 0.44 | 0.43 | 1.18 | $4,006 |
| Optimized (delivered) | MNQ | 1,190 | $5 | 0.35 | 0.49 | 1.13 | $4,757 |
| Reference set-up | ES | 5 | $3 | 0.17 | 0.28 | 1.98 | $4,180 |
| Optimized (delivered) | ES | 1,400 | $27 | 0.35 | 0.17 | 1.13 | $47,692 |
| Reference set-up | MES | 5 | $0.5 | 0.21 | 0.27 | 1.96 | $425 |
| Optimized (delivered) | MES | 1,073 | $3 | 0.38 | 0.26 | 1.11 | $4,446 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $55 → $48 (Sharpe 0.55 → 0.35, since 2024 0.67 → 0.55); MNQ $5 → $5 (Sharpe 0.44 → 0.35, since 2024 0.43 → 0.49); ES $3 → $27 (Sharpe 0.17 → 0.35, since 2024 0.28 → 0.17); MES $0.5 → $3 (Sharpe 0.21 → 0.38, since 2024 0.27 → 0.26). **On NQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract): NQ $48 → $25; MNQ $5 → $2; ES $27 → $5; MES $3 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 473%; MNQ 474%; ES 502%; MES 506%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$193, 2020 −$19,791, 2021 $13,414, 2022 $10,275, 2023 $7,209, 2024 $25,958, 2025 $5,135, 2026 $55,099; ES 2019 −$1,289, 2020 $11,400, 2021 $14,487, 2022 $7,060, 2023 $11,622, 2024 $4,131, 2025 −$9,995, 2026 $17,836.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $437,277, $48 a day); two thirds up to 2 ($873,942, $67 a day); most net result a day at 3 contracts ($1,310,602, $69 a day); participation limit: not met even by one contract (15.7% of the entries and 19.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $44,778, $5 a day); two thirds up to 2 ($89,595, $8 a day); most net result a day at 4 contracts ($179,397, $9 a day); participation limit: not met even by one contract (6.6% of the entries and 10.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $242,883, $27 a day); two thirds up to 2 ($486,424, $43 a day); most net result a day at 4 contracts ($975,143, $56 a day); participation limit: up to 1 contract (2.8% of the entries and 4.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $27,128, $3 a day); two thirds up to 2 ($54,319, $5 a day); most net result a day at 3 contracts ($81,566, $6 a day); participation limit: up to 1 contract (4.8% of the entries and 7.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 2 contracts (the largest size of the tested ladder that still does; 5.8% late there); 90% of the one-contract Sharpe ratio up to 2 ($92 a day, Sharpe 0.35), two thirds up to 2 ($92 a day, Sharpe 0.35); ES: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 4.6% late there); 90% of the one-contract Sharpe ratio up to 3 ($79 a day, Sharpe 0.36), two thirds up to 5 ($118 a day, Sharpe 0.33).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.39 against 0.34 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.37 and 0.38): on NQ 0.36 over the whole history and 0.52 for 2024-26 (reference set-up: 0.59 and 0.61), on ES 0.41 and 0.20 (0.12 and 0.19), on MNQ 0.37 and 0.47 (0.51 and 0.39), on MES 0.44 and 0.31 (0.15 and 0.19). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.36 on NQ and −0.01 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.72 and 0.54 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.79. In 79% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `BarMinutes` 7 (the smallest value tested).
- Candidate `s1` scored 0.29. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.39. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.07 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.72, the reference set-up 0.80); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.36 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.72, the reference set-up 0.80); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.37 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.54, the reference set-up 0.14); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.01 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.54, the reference set-up 0.14). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.34) | **$55 (0.55 / 0.67; $30,338; 0.60)** | $5 (0.44 / 0.43; $4,006; 0.45) | $3 (0.17 / 0.28; $4,180; 0.16) | $0.5 (0.21 / 0.27; $425; 0.17) |
| `s1` (0.29) | $34 (0.26 / 0.60; $53,329; 0.47) | $2 (0.13 / 0.35; $5,165; 0.32) | $16 (0.22 / 0.01; $47,963; 0.16) | $1 (0.16 / 0.07; $4,954; 0.22) |
| `s1b` (0.39), delivered | $48 (0.35 / 0.55; $47,901; 0.44) | $5 (0.35 / 0.49; $4,757; 0.42) | $27 (0.35 / 0.17; $47,692; 0.31) | $3 (0.38 / 0.26; $4,446; 0.37) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `CrossLookbackBars` 2 → 1, `ParabolicStopFraction` 0.0065 → 0.00575 (on every market).
- **On NQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 11, 14; corrected or answered since: 14. The reviewer on the weight of the evidence (figures as they were on that day): 567 settings, neighbourhood 0.33, four-market winning margin 0.042. The minis alone narrowly favour the reference. The best 5% supplied 473%/502%, and 2026 supplied $55,099 of NQ’s $97,105. Doubled costs leave $25/$5 and a loss on MES. Five ES reference trades give the comparison little precision.


### `AutoStrategy72`

*Version:* the author's release.

AutoStrategy72 buys when a previous bar's Fisher Transform is below a fixed negative threshold. A percentage profit target and stop loss bracket each long entry.

- **Entry rule:** On each eligible primary bar update, the strategy tests FisherTransform(9)[1].ApproxCompare(-4.16) < 0 and calls EnterLong() at market whenever the comparison is strictly negative. An equal or approximately equal reading does not qualify. The source leaves Calculate at its platform default of OnBarClose.
- **Exits:** State.Configure sets SetProfitTarget(CalculationMode.Percent, 0.01) and SetStopLoss(CalculationMode.Percent, 0.0075). On a long entry execution, NinjaTrader submits a sell-limit target 1% above the entry price and a sell stop-market order 0.75% below it. Session-close handling uses the platform default. The source specifies no signal-based exit.
- **Filters and limits:** The method returns while CurrentBars[0] < BarsRequiredToTrade. There is no explicit position check, clock window, weekday filter or daily profit/loss limit. IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() uses the platform's strategy order quantity. The source supplies no size argument or sizing rule.
- **Documented set-up:** The July 2023 release tested July 1, 2022 through July 1, 2023 on a custom instrument list, including NQ and MNQ at 7 minutes, ES at 54 and MES at 39. The Q3 2023 table tested NQ 11-minute and EMD 13-minute bars from September 8, 2022 through September 8, 2023. The Q1 2024 sheet again lists NQ 11-minute bars for December 22, 2022 through December 22, 2023, with no parameter overrides or intraday session window specified. The forward-test sheet through May 24, 2024 gives instruments and contracts without bar intervals or session hours. The author says bar frequency and parameters can change each quarter and directs readers to the quarterly reports.
- **Needs:** Uses NinjaTrader's FisherTransform and floating-point ApproxCompare. The class adds two chart plots, with periods 9 and 10, and uses only the 9-period reading for orders. It adds no secondary data series or tick-data input.
- **Limits:** The strict comparison applies to the return value of ApproxCompare. Its tolerance comes from NinjaTrader. A qualifying reading can recur on consecutive bars, and managed entry handling determines whether another order is accepted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:20-29`, `strategies/strategy-70.md:42-48`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:1-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-256`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:280-284`, `data/manifests/images.json:17921-17929`, `data/ocr/72c0d98b799e9d86ed2d881662678d1c25228e27d5fc3faecb84c832413b4ed2.txt:1-11`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:115-116`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:62`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:69-79`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:102-112`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs:17-25`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs:29-55`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs:58-69`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:75-81`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:381-390`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-66`.

**Files.** [`AutoStrategy72.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (23 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 11 minute | 2022-12-22 to 2023-12-22 | $24,555 | 2.51 | -$6,990 | 32 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 62; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 62 |
| backtest | NQ | 11 minute | 2022-09-08 to 2023-09-08 | $21,800 | 2.37 | -$3,600 | 30 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | EMD | 13 minute | 2022-09-08 to 2023-09-08 | $18,730 | 3.86 | -$2,790 | 22 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | NQ |  |  | $5,325 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 179 |
| forward test | MES |  |  | $2,188 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 177 |
| forward test | YM |  |  | $1,180 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 181 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 61 | $8,685 | 0.14 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 11-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.01`, `StopLossFraction=0.0075`, `FisherPeriod=9`, `FisherThreshold=-4.16`, `FisherBarsAgo=1`.
- **To know before running it:** Author's general fill guidance specifies High tick-based fills. The study uses High one-minute fills.
- **Comparison with the author's class:** 238 identical trades on NQ, 11-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.22 against 0.05 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.32 against 0.03). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy72Optimized.cs`](../optimized-originals/AutoStrategy72Optimized.cs), labeled `AutoStrategy72Optimized`; its defaults are the settings for NQ and MNQ on 11-minute bars. ES and MES: 11-minute bars, the same settings.
- **Changed from the reference set-up, NQ and MNQ:** `FisherBarsAgo` 1 → 2, `FisherThreshold` -4.16 → -3.36, `ProfitTargetFraction` 0.01 → 0.014.
- **Changed from the reference set-up, ES and MES:** `FisherBarsAgo` 1 → 2, `FisherThreshold` -4.16 → -3.36, `ProfitTargetFraction` 0.01 → 0.014.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 239 | $23 | 0.38 | 0.40 | 1.20 | $22,616 |
| Optimized (delivered) | NQ | 796 | $35 | 0.31 | 1.10 | 1.09 | $132,040 |
| Reference set-up | MNQ | 223 | $2 | 0.33 | 0.56 | 1.18 | $1,892 |
| Optimized (delivered) | MNQ | 750 | $1 | 0.10 | 0.81 | 1.03 | $13,981 |
| Reference set-up | ES | 245 | −$16 | −0.43 | −0.07 | 0.81 | $48,862 |
| Optimized (delivered) | ES | 816 | $4 | 0.06 | 0.72 | 1.02 | $68,440 |
| Reference set-up | MES | 171 | −$2 | −0.48 | −0.03 | 0.81 | $3,823 |
| Optimized (delivered) | MES | 541 | −$0.1 | −0.01 | 0.60 | 1.00 | $6,178 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $23 → $35 (Sharpe 0.38 → 0.31, since 2024 0.40 → 1.10); MNQ $2 → $1 (Sharpe 0.33 → 0.10, since 2024 0.56 → 0.81); ES −$16 → $4 (Sharpe −0.43 → 0.06, since 2024 −0.07 → 0.72); MES −$2 → −$0.1 (Sharpe −0.48 → −0.01, since 2024 −0.03 → 0.60). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract): NQ $35 → $23; MNQ $1 → −$1; ES $4 → −$8; MES −$0.1 → −$2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 397%; MNQ 1196%; ES 2111%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $9,465, 2020 $18,888, 2021 $10,296, 2022 −$75,323, 2023 −$16,406, 2024 −$23,568, 2025 $45,158, 2026 $103,493; ES 2019 $2,685, 2020 $6,923, 2021 $9, 2022 −$33,727, 2023 −$11,983, 2024 −$8,236, 2025 $35,231, 2026 $17,000.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $365,564, $35 a day); two thirds up to 4 ($1,465,244, $95 a day); most net result a day at 7 contracts ($2,567,590, $115 a day); participation limit: not met even by one contract (57.7% of the entries and 48.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $37,232, $1 a day); two thirds up to 1 ($37,232, $1 a day); most net result a day at 2 contracts ($74,498, $1 a day); participation limit: not met even by one contract (38.8% of the entries and 41.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $216,944, $4 a day); two thirds up to 1 ($216,944, $4 a day); most net result a day at 2 contracts ($434,132, $5 a day); participation limit: not met even by one contract (25.9% of the entries and 1.9% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (38.3% of the entries and 11.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 7.6% late there); 90% of the one-contract Sharpe ratio up to 3 ($135 a day, Sharpe 0.40), two thirds up to 3 ($135 a day, Sharpe 0.40); ES: at least nine tenths of the executed exits on time up to 40 contracts (the largest size of the tested ladder that still does; 9.9% late there); 90% of the one-contract Sharpe ratio up to 1 ($2 a day, Sharpe 0.04), two thirds up to 2 ($4 a day, Sharpe 0.03).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.22 against 0.05 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.32 and 0.03): on NQ 0.19 over the whole history and 0.76 for 2024-26 (reference set-up: 0.41 and 0.41), on ES −0.17 and 0.49 (−0.56 and −0.13), on MNQ −0.07 and 0.49 (0.34 and 0.62), on MES −0.26 and 0.34 (−0.60 and −0.11). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$74 on MES, against $72,003 on NQ, $2,270 on MNQ and $7,904 on ES. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$36,673 together and 2023 to 2026 net $108,676. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$5,551 together and 2023 to 2026 net $7,821. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$24,109 together and 2023 to 2026 net $32,012. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.67 on NQ and −0.63 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.05 and −0.30 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.65. In 65% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `FisherThreshold` -3.36 (the largest value tested); `ProfitTargetFraction` 0.014 (the largest value tested).
- Candidate `s1` (delivered) scored 0.22. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.06. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.60 (the study's final choice, `s1`, on the same days −0.05, the reference set-up 0.48); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.67 (the study's final choice, `s1`, on the same days −0.05, the reference set-up 0.48); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.66 (the study's final choice, `s1`, on the same days −0.30, the reference set-up −0.54); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.63 (the study's final choice, `s1`, on the same days −0.30, the reference set-up −0.54). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.05) | $23 (0.38 / 0.40; $22,616; 0.41) | $2 (0.33 / 0.56; $1,892; 0.48) | −$16 (−0.43 / −0.07; $48,862; −0.35) | −$2 (−0.48 / −0.03; $3,823; −0.36) |
| `s1` (0.22), delivered | $35 (0.31 / 1.10; $132,040; 0.47) | $1 (0.10 / 0.81; $13,981; 0.21) | $4 (0.06 / 0.72; $68,440; 0.16) | −$0.1 (−0.01 / 0.60; $6,178; 0.04) |
| `s1b` (0.06) | $21 (0.17 / 0.72; $128,765; 0.29) | $1 (0.11 / 0.52; $14,879; 0.14) | −$6 (−0.08 / 0.77; $105,251; 0.04) | −$2 (−0.26 / 0.54; $9,767; −0.22) |

- Candidate `s1b`, what differs from the delivered settings: `FisherBarsAgo` 2 → 1, `FisherPeriod` 9 → 12 (on every market).


### `AutoStrategy33`

*Version:* the author's release.

The strategy counts the percentage of bars in its ten-bar window that closed above their own opens. An upward crossing triggers a long entry, a low current reading triggers a short entry, and a percentage-based parabolic stop protects positions.

- **Entry rule:** After the primary series reaches BarsRequiredToTrade, each OnBarUpdate first checks CrossAbove(PsychologicalLine(10), 21.600000000076, 1). A cross above that level in the last bar submits an EnterLong() market order. A separate check then submits an EnterShort() market order whenever the current PsychologicalLine(10)[0] compares strictly below 17.100000000081 under ApproxCompare. A short signal can persist across successive updates. The class inherits its calculation timing.
- **Exits:** In State.Configure, SetParabolicStop(CalculationMode.Percent, 0.0175) sets the initial stop distance to 1.75% of entry price and uses NinjaTrader’s managed parabolic stop. An accepted opposite entry can reverse the position. The source defines no profit target or explicit time exit and leaves session-close handling to NinjaTrader.
- **Filters and limits:** CurrentBars[0] must be greater than or equal to BarsRequiredToTrade. The source sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix. It has no explicit time window, weekday filter, position check or daily P&L limit.
- **Size:** EnterLong() and EnterShort() omit the quantity and use the platform order quantity. The source defines no sizing formula or scale-in schedule.
- **Documented set-up:** The release tested July 1, 2022 through July 1, 2023 on a custom instrument list. Its minute bars were ES 48, HG 10, M2K 35, MES 53, MHG 6, MNQ 52, MYM 53, NQ 52, RTY 59 and YM 53. For September 8, 2022 through September 8, 2023 the Q3 report lists NQ 41 and NKD 56 minutes. For December 22, 2022 through December 22, 2023 the Q1 2024 sheet lists NQ 66 minutes and leaves the parameter column blank. The source has no user-defined settings or intraday window. The May 2024 update and the June 21, 2024 forward-test table give no NQ bar period for AI2.
- **Needs:** PsychologicalLine(10) supplies the signal. The strategy adds both PsychologicalLine(10) and Range() to the chart. Range() plots the high minus the low and has no role in orders. Both are NinjaTrader indicators with source included in the release. The strategy uses only its primary series and requests no tick series.
- **Limits:** The source leaves Calculate, BarsRequiredToTrade, session-close behavior and entry handling at platform defaults. It sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true and SupportsOptimizationGraph=false. The author recommends High tick-based fills and describes one-tick backtests. The Q1 portfolio row gives no fill resolution.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:16-29`, `strategies/strategy-70.md:38-43`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-262`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284`, `data/ocr/0532d46f884580eb6ead1ccb66924aef5f154b542f340ce5f85a807c7e338fd7.txt:1-11`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:107-108`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:54`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:2-5`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:106`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs:29-54`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs:57-71`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@PsychologicalLine.cs:50-64`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:27-34`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:48-51`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:332-338`, `content/the-mudder-report/2024-06-23-mudder-report-q2-2024-ats-forward/index.md:51-55`, `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.txt:75-75`, `content/the-mudder-report/2023-09-10-the-mudder-report-30-weeks-1-30/index.md:38-46`.

**Files.** [`AutoStrategy33.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs), [`@PsychologicalLine.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@PsychologicalLine.cs), [`@Range.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs).

**The author's published back-tests and sheets.**

22 rows of the author's own result sheets and posts name this class (16 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 66 minute | 2022-12-22 to 2023-12-22 | $45,390 | 2.18 | -$7,725 | 72 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 54; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 54 |
| backtest | NQ | 41 minute | 2022-09-08 to 2023-09-08 | $52,575 | 1.98 | -$9,330 | 89 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NKD | 56 minute | 2022-09-08 to 2023-09-08 | $5,425 | 3.03 | -$1,375 | 25 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | NQ |  |  | $5,630 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 42 |
| forward test | NQ |  |  | $2,515 |  |  | 3 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | MNQ |  |  | -$4,978 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 39 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 13).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 697 | $20,900 | 0.09 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 66-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0175`, `PsychologicalLinePeriod=10`, `LongCrossLevel=21.600000000076`, `CrossLookbackBars=1`, `ShortLevel=17.100000000081`.
- **To know before running it:** The author recommends High tick-based fills and describes one-tick backtests. The Q1 sheet does not specify the AI2 fill interval. The study uses High resolution with one-minute fills.
- **Comparison with the author's class:** 611 identical trades on NQ, 66-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.

### `AutoStrategy47`

*Version:* the author's release.

This long-only strategy buys when the current on-balance volume (OBV) is at or below either of two fixed levels. It configures a percentage profit target and a percentage trailing stop.

- **Entry rule:** On each OnBarUpdate call, once CurrentBars[0] is at least BarsRequiredToTrade, the class reads OBV()[0]. If ApproxCompare(81000) or ApproxCompare(606200) returns zero or less, it calls EnterLong() to submit a managed market entry. It tests the level on every eligible update, with no crossing or flat-position test. Calculate and execution timing are inherited from NinjaTrader.
- **Exits:** During State.Configure, SetProfitTarget(CalculationMode.Percent, 0.0475) configures a 4.75% profit-target limit order and SetTrailStop(CalculationMode.Percent, 0.03) configures a 3% trailing stop-market order for the managed entry. The class supplies no other exit call and leaves session-close handling at the platform setting.
- **Filters and limits:** BarsRequiredToTrade gates the primary series. The source adds no time, weekday, position, daily profit or loss filter. The class assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() uses the platform order quantity. The source supplies no quantity argument or position-sizing formula. In the Q3 2024 forward test, each accepted signal added one contract and up to five long entries could be open at once.
- **Documented set-up:** The July 2023 release describes minute bars on a custom list of instruments for July 1, 2022 through July 1, 2023. The release table gives NQ 18, ES 21, MNQ 48 and MES 58 minutes. The Q1 2024 sheet lists NQ at 79, 77 and 90 minutes. The Q2 sheet gives NQ and MNQ at 47, 61 and 64 minutes. The Q3 2024 forward table lists NQ 09-24 at 79 and 90 minutes, and MNQ 09-24 at 72, 10 and 87 minutes. The forward table leaves the parameters blank, and the class defines no configurable signal, exit or session window.
- **Needs:** The strategy charts and reads the built-in NinjaTrader OBV on the primary series. It adds no data series or tick-data request. The release bundles a copy of the native OBV indicator.
- **Limits:** At the source thresholds, the 606200 comparison includes every OBV level admitted by the 81000 comparison. OBV starts at zero on its first bar, then accumulates signed volume, so the amount of preceding history can affect the signal.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:246-254`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:264-266`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284-286`, `strategies/strategy-70.md:24-29`, `strategies/strategy-70.md:42-45`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy47.cs:28-55`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy47.cs:57-69`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@OBV.cs:59-75`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:55-57`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:36-41`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:154-158`, `data/manifests/images.json:17190-17197`, `data/ocr/1ac093e6a98f7b2a8b36eaf4202fa91e8793ff9a14d15782f0b7d93676432924.txt:2-9`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-65`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:2-5`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:218-220`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:186-196`, `forwardtest/README.md:5-11`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:27-27`, `forwardtest/book.csv:240-240`.

**Files.** [`AutoStrategy47.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy47.cs).

**The author's published back-tests and sheets.**

41 rows of the author's own result sheets and posts name this class (24 backtest, 17 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 47 minute | 2024-01-01 to 2024-03-22 | $22,215 | 3.86 | -$5,495 | 16 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 37; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 37, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 37 |
| backtest | NQ | 64 minute | 2024-01-01 to 2024-03-22 | $17,400 | 3.19 | -$5,435 | 16 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 39; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 39, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 39 |
| backtest | NQ | 61 minute | 2024-01-01 to 2024-03-22 | $14,375 | 3.34 | -$5,470 | 10 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 38; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 38, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 38 |
| backtest | MNQ | 47 minute | 2024-01-01 to 2024-03-22 | $2,504 | 5.14 | -$552 | 15 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 40; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 40, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 40 |
| backtest | MNQ | 64 minute | 2024-01-01 to 2024-03-22 | $2,225 | 3.41 | -$545 | 18 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 41; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 41, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 41 |
| backtest | MNQ | 61 minute | 2024-01-01 to 2024-03-22 | $1,673 | 3.36 | -$549 | 12 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 42; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 42, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 42 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 5 | $4,850 | 0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 79-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.0475`, `TrailStopFraction=0.03`, `FirstObvThreshold=81000`, `SecondObvThreshold=606200`.
- **To know before running it:** The author generally recommended High tick-based historical fills. The class-specific fill interval is unpublished. The study uses High one-minute fills. Q3 2024 allowed five concurrent long entries of one contract each.
- **Comparison with the author's class:** 45 identical trades on NQ, 79-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `EntriesPerDirection` 5 in the Analyzer).
- **State:** search finished; the final comparison runs are queued.

### `AutoStrategy55`

*Version:* the author's release.

AutoStrategy55 buys a low DoubleStochastics reading during a 90-minute window near the start of selected sessions. It evaluates a separate comparison of two OrderFlowMarketDepthMap outputs as its long exit.

- **Entry rule:** On each eligible OnBarUpdate, the class calls EnterLong() for a market entry if DoubleStochastics(9)[0].ApproxCompare(24.000000000076) is at or below zero. The primary bar's timestamp must be strictly later than ActualSessionBegin plus 30 minutes and at or before ActualSessionBegin plus 120 minutes. The timestamp's calendar weekday must be Monday, Tuesday or Wednesday. The reading can qualify on successive bars without crossing the threshold. The class inherits the platform's Calculate mode.
- **Exits:** After evaluating entry, the class independently calls ExitLong() for a market exit if the first map's Values[1][0] is strictly greater under ApproxCompare than the second map's default output at [0]. This check runs outside the entry window and on other weekdays too. The source has no explicit stop, profit target or end-of-window liquidation and inherits the platform's session-close behavior.
- **Filters and limits:** The strategy waits until CurrentBars[0] is at least BarsRequiredToTrade. On initialization of the session iterator or the first bar of a session it obtains the session for Times[0][0] and recalculates the window. It checks the calendar weekday of that bar. The source explicitly sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() and ExitLong() omit quantity. The entry uses the strategy's default quantity. The source does not assign a numeric default quantity. The source provides no sizing input, scaling rule or partial exit.
- **Documented set-up:** For July 1, 2022 through July 1, 2023, the release table lists minute bars for the September 2023 contracts. The periods were ES 31, HG 44, M2K 32, MES 51, MNQ 40, MYM 30, NQ 43, RTY 32 and YM 29. The MHG period is unclear in the archived text of the release table. The Q3 portfolio table covering September 8, 2022 through September 8, 2023 lists HG and MHG at 54 minutes. The Q1 2024 subscriber table covering December 22, 2022 through December 22, 2023 gives NQ at 55 minutes with an empty parameters cell. The class declares no user inputs. The entry window and weekdays are set in code.
- **Needs:** Uses NinjaTrader DoubleStochastics, OrderFlowMarketDepthMap and SessionIterator on the primary series. It registers two stochastics with periods 9 and 10. Both depth maps use BaseVolumeRange.Percent, 80, 20, OpacityDistribution.Normal and trailing true and false options. The remaining integer is 100 on the first map and 99 on the second. The source adds no data series or explicit trade-tick series. It relies on the platform to supply the depth-map outputs.
- **Limits:** The plotted period-10 stochastic is never read by the orders. The strategy directly indexes the first depth map's second output and gives no fallback if that output is unavailable. The source does not say how the platform supplies historical depth for that comparison or identify the plots by name.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-254`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:268-270`, `data/manifests/images.json:11198-11206`, `data/ocr/6794f3a5abbb5868e2389282e292b3dbc7a15594993813d0c86a0ac47f2db1ec.txt:1-11`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284-296`, `strategies/strategy-70.md:16-25`, `strategies/strategy-70.md:42-48`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs:28-48`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs:49-59`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs:61-88`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-3`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:109-110`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-4`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:58`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:75-81`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:362-368`, `forwardtest/README.md:9-14`, `forwardtest/book.csv:1-257`.

**Files.** [`AutoStrategy55.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs).

**The author's published back-tests and sheets.**

23 rows of the author's own result sheets and posts name this class (17 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 55 minute | 2022-12-22 to 2023-12-22 | $33,795 | 1.65 | -$10,115 | 52 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 58; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 58 |
| backtest | HG | 54 minute | 2022-09-08 to 2023-09-08 | $20,237 | 1.86 | -$7,173 | 62 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MHG | 54 minute | 2022-09-08 to 2023-09-08 | $2,431 | 2.41 | -$673 | 55 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | NQ |  |  | $3,225 |  |  | 1 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | HG |  |  | -$1,100 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 59 |
| forward test | MHG |  |  | -$1,442 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 61 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 15).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 55-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryDelayMinutes=30`, `EntryWindowMinutes=90`, `MapUpperVolumePercent=80`, `MapLowerVolumePercent=20`, `FirstDepthMapSetting=100`, `SecondDepthMapSetting=99`, `StochasticPeriod=9`, `StochasticEntryThreshold=24.000000000076`.
- **To know before running it:** Reference run aborted on bar 21: out-of-range index in previous NQ 55, NQ 52 and copper 54 backtests. The precise expression is unconfirmed. Requires NinjaTrader OrderFlowMarketDepthMap: confirm the referenced depth-map outputs and historical market-depth availability. Trade ticks alone do not reconstruct the order book. Author recommends High tick-based fills. The study uses High one-minute fills. The queue serializes StochasticEntryThreshold=24.000000000076 as 24.0000000001 in the parity job and rounds the grid values too. Exact threshold reproduction requires full-precision queue formatting.
- **Comparison with the author's class:** 458 identical trades on NQ, 55-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
