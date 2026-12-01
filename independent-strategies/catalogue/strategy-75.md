# Strategy 75: the author's open-source classes

Written 2026-11-30 23:54 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-75.md`](../../strategies/strategy-75.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 75 | NQ | Core | live | 49 | 12,455 | 70.1 | 0.86 | -$149,335 | -$3,048 | -$153,030 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 257). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `AutoStrategy77`

*Version:* the author's release.

This long-only strategy buys when price volatility crosses below a fixed threshold on one of three entry weekdays. A standard-error comparison on designated exit weekdays or the platform’s session-close rule can close the position.

- **Entry rule:** On a primary bar update, CrossBelow(StdDev(14), 76.000000000062, 1) must report a downward crossing within one bar. The current bar’s calendar date must fall on Sunday, Monday or Friday. The strategy then calls EnterLong() for a market entry. The source inherits the platform’s default bar-close calculation.
- **Exits:** After the entry check, a separate condition compares StdError(13)[0], the current regression midline, with StdError(13).Values[1][1], the upper band one bar ago. The upper band is the fitted line plus the standard error. ApproxCompare must return exactly zero and the current bar must be Sunday, Tuesday or Saturday for the strategy to call ExitLong(), a market exit. IsExitOnSessionCloseStrategy=true also enables the native session-close exit. The class sets no price stop or profit target.
- **Filters and limits:** The class skips both order checks while CurrentBars[0] < BarsRequiredToTrade. The first eligible bar has an index equal to BarsRequiredToTrade. Both weekday tests use the primary bar timestamp, and the class specifies no intraday window or daily P&L limit. The class sets IncludeTradeHistoryInBacktest=false.
- **Size:** EnterLong() omits quantity, so NinjaTrader supplies the order size. ExitLong() requests the entire long position. The class supplies no sizing parameter.
- **Documented set-up:** The Q1 2024 backtest sheet covers December 22, 2022 through December 22, 2023 and lists NQ 39-, 36- and 37-minute runs for AI 9. The final Q4 sheet, published December 31, 2024, lists the original class on NQ 36- and 31-minute bars for September 19 through December 19, 2024. The source fixes its signal values in code. The sheets give no class settings or intraday window for these rows.
- **Needs:** Built-in StdDev(14) supplies the entry signal and built-in StdError(13) supplies the exit values. Both are also added to the chart. StdDev(15) is added only to the chart. The class uses the primary series without an added instrument, added tick series or custom indicator.
- **Limits:** The Q4 sheet lists the original long-only class and the separate long-and-short version of AI Strategy 9 on their own rows. The January 2025 recommendation for NQ 36-minute bars names the long-and-short version. The source does not say why approximate equality between the current regression midline and the previous upper band is the exit.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-75.md:23-32`, `strategies/strategy-75.md:47-48`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-135`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy77.cs:28-56`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy77.cs:58-74`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@StdError.cs:104-108`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@StdError.cs:140-143`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@StdError.cs:155-171`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-4`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:66-68`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-2`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:5-6`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:10-11`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:319-319`, `strategies/strategy-75.md:58-64`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:124-126`, `content/ats-research/2025-01-20-q4-automated-strategy-performance/index.md:273-285`.

**Files.** [`AutoStrategy77.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy77.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

35 rows of the author's own result sheets and posts name this class (29 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 39 minute | 2022-12-22 to 2023-12-22 | $31,640 | 17.57 | -$1,670 | 20 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 66; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 66 |
| backtest | NQ | 37 minute | 2022-12-22 to 2023-12-22 | $24,555 | 13.66 | -$1,935 | 17 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 68 |
| backtest | NQ | 36 minute | 2022-12-22 to 2023-12-22 | $22,760 | 13.86 | -$1,390 | 19 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 67 |
| forward test | NQ |  |  | $1,080 |  |  | 3 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ | 31 minute | 2024-09-19 to 2024-12-19 | $245 | 1.65 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 11 |
| forward test | NQ | 31 minute | 2024-09-19 to 2024-12-19 | $245 | 1.65 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 11 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 15).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 151 | $127,670 | 0.64 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 31-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StdDevPeriod=14`, `StdDevThreshold=76.000000000062`, `EntryCrossLookback=1`, `StdErrorPeriod=13`, `ExitComparisonBarsAgo=1`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). The 2026 NQ deployment bears the Strategy 75 number only. Its archived listing does not identify AutoStrategy77.
- **Comparison with the author's class:** 275 identical trades on NQ, 31-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 1.37 against 0.69 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 1.38 against 0.67). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy77Optimized.cs`](../optimized-originals/AutoStrategy77Optimized.cs), labeled `AutoStrategy77Optimized`; its defaults are the settings for NQ and MNQ on 18-minute bars. ES and MES: 18-minute bars, and set `StdDevThreshold=13.2`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `StdDevThreshold` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (356 trades), ES (402 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EntryCrossLookback` 1 → 3, `ExitComparisonBarsAgo` 1 → 3, `StdDevThreshold` 76.000000000062 → 66.000000000062, bar period (minutes) 31 → 18.
- **Changed from the reference set-up, ES and MES:** `EntryCrossLookback` 1 → 3, `ExitComparisonBarsAgo` 1 → 3, `StdDevThreshold` 76.000000000062 → 13.2, bar period (minutes) 31 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 273 | $89 | 0.80 | 1.15 | 1.54 | $37,380 |
| Optimized (delivered) | NQ | 355 | $128 | 1.09 | 1.65 | 1.63 | $37,285 |
| Reference set-up | MNQ | 271 | $9 | 0.85 | 1.13 | 1.57 | $3,762 |
| Optimized (delivered) | MNQ | 352 | $12 | 1.02 | 1.58 | 1.55 | $3,758 |
| Reference set-up | ES | 2 | $4 | 0.35 | 0.57 | 52.52 | $175 |
| Optimized (delivered) | ES | 400 | $79 | 1.26 | 1.83 | 1.68 | $21,814 |
| Reference set-up | MES | 2 | $1 | 0.44 | 0.57 | 51.99 | $18 |
| Optimized (delivered) | MES | 312 | $10 | 1.39 | 1.79 | 1.69 | $2,213 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $89 → $128 (Sharpe 0.80 → 1.09, since 2024 1.15 → 1.65); MNQ $9 → $12 (Sharpe 0.85 → 1.02, since 2024 1.13 → 1.58); ES $4 → $79 (Sharpe 0.35 → 1.26, since 2024 0.57 → 1.83); MES $1 → $10 (Sharpe 0.44 → 1.39, since 2024 0.57 → 1.79).
- **With the costs doubled** (net result a day at one contract): NQ $128 → $122; MNQ $12 → $11; ES $79 → $74; MES $10 → $9.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 80%; MNQ 86%; ES 73%; MES 78%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $975, 2020 $45,010, 2021 $6,835, 2022 $19,070, 2023 −$2,145, 2024 $2,380, 2025 $70,200, 2026 $117,455; ES 2019 $6,366, 2020 $12,979, 2021 $10,340, 2022 $15,179, 2023 $12,058, 2024 $5,117, 2025 $47,314, 2026 $52,028.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 16: 1.07, 17: 0.93, **18: 1.31**, 19: 0.92, 20: 0.89 (mean 1.02; the five side by side 1.07, mean correlation of their daily results 0.89; 3% of their entries and 98% of their exits fall on the same time and side as one on another of the five charts); ES 16: 1.25, 17: 1.18, **18: 1.45**, 19: 1.14, 20: 1.26 (mean 1.26; the five side by side 1.32, mean correlation of their daily results 0.88; 2% of their entries and 98% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 12 contracts (capital about $4,429,146, $1,375 a day); two thirds up to 84 ($30,809,232, $7,082 a day); the net result a day still grows at 150 contracts, the largest size searched ($54,868,772, $10,192 a day); participation limit: not met even by one contract (50.1% of the entries and 60.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 15 contracts (capital about $563,418, $164 a day); two thirds up to 118 ($4,415,462, $948 a day); the net result a day still grows at 150 contracts, the largest size searched ($5,609,581, $1,120 a day); participation limit: not met even by one contract (23.0% of the entries and 46.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 27 contracts (capital about $5,386,389, $1,922 a day); two thirds up to 150 or more (the largest size searched) ($29,781,071, $8,637 a day); the net result a day still grows at 150 contracts, the largest size searched ($29,781,071, $8,637 a day); participation limit: not met even by one contract (26.8% of the entries and 1.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 16 contracts (capital about $360,107, $143 a day); two thirds up to 124 ($2,777,352, $814 a day); the net result a day still grows at 150 contracts, the largest size searched ($3,357,652, $930 a day); participation limit: not met even by one contract (36.9% of the entries and 10.3% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 9.1% late there); 90% of the one-contract Sharpe ratio up to 8 ($968 a day, Sharpe 1.11), two thirds up to 8 ($968 a day, Sharpe 1.11); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 3.5% late there); 90% of the one-contract Sharpe ratio up to 30 ($2,056 a day, Sharpe 1.17), two thirds up to 50 ($2,482 a day, Sharpe 1.00).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 1.37 against 0.69 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.38 and 0.67): on NQ 1.03 over the whole history and 1.59 for 2024-26 (reference set-up: 0.77 and 1.01), on ES 1.21 and 1.69 (0.34 and 0.57), on MNQ 0.95 and 1.52 (0.81 and 1.00), on MES 1.32 and 1.63 (0.44 and 0.57). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.82 on NQ and 0.82 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.03 and 1.31 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `EntryCrossLookback` 3 (the largest value tested).
- Candidate `s1` (delivered) scored 1.37. It is the study's choice over the whole grid.
- Candidate `s1b` scored 1.28. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 1.37. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.89 (the study's final choice, `s1`, on the same days 1.03, the reference set-up 0.82); NQ, chosen from both instruments' earlier years: 0.82 (the study's final choice, `s1`, on the same days 1.03, the reference set-up 0.82); ES, chosen from the instrument's own earlier years: 0.79 (the study's final choice, `s1`, on the same days 1.31, the reference set-up 1.33); ES, chosen from both instruments' earlier years: 0.82 (the study's final choice, `s1`, on the same days 1.31, the reference set-up 1.33). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2, the same as it to two decimals in 1 and above it in 1.** On ES the set of the grid that stands for the reference has the values the grid scales for ES: `StdDevThreshold` 15.2 (the reference run on ES uses 76), so the ES figures named reference in this paragraph are not those of the reference run on ES.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.69) | $89 (0.80 / 1.15; $37,380; 0.89) | $9 (0.85 / 1.13; $3,762; 0.90) | $4 (0.35 / 0.57; $175; 0.46) | $1 (0.44 / 0.57; $18; 0.50) |
| `s1` (1.37), delivered | $128 (1.09 / 1.65; $37,285; 1.31) | $12 (1.02 / 1.58; $3,758; 1.23) | $79 (1.26 / 1.83; $21,814; 1.45) | $10 (1.39 / 1.79; $2,213; 1.47) |
| `s1b` (1.28) | $122 (1.06 / 1.59; $37,750; 1.27) | $12 (0.98 / 1.52; $3,898; 1.19) | $71 (1.16 / 1.72; $21,434; 1.34) | $9 (1.26 / 1.66; $2,176; 1.33) |
| `s2` (1.37) | $128 (1.09 / 1.65; $37,285; 1.31) | $12 (1.02 / 1.58; $3,758; 1.23) | $79 (1.26 / 1.83; $21,814; 1.45) | $10 (1.39 / 1.79; $2,213; 1.47) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `EntryCrossLookback` 3 → 2, `ExitComparisonBarsAgo` 3 → 2 (on every market).
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `StdDevThreshold` 66.000000000062 → 66.0000000001; ES and MES: nothing differs.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 3780 sets per market.

First-grid choice: EntryCrossLookback=3.0, ExitComparisonBarsAgo=3.0, StdDevPeriod=14.0, StdDevThreshold=66.000000000062, StdErrorPeriod=13.0, BarMinutes=18.0 (NQ); EntryCrossLookback=3.0, ExitComparisonBarsAgo=3.0, StdDevPeriod=14.0, StdDevThreshold=13.2, StdErrorPeriod=13.0, BarMinutes=18.0 (ES).
Bars: [5, 18, 31, 44, 57] -> [5, 12, 18, 24, 31] (refined: half-gaps (neighbours and midpoints)).

- EntryCrossLookback: NQ [3, 4, 5], ES [3, 4, 5] (upper edge, beyond it)
- ExitComparisonBarsAgo: NQ [2, 3, 4], ES [2, 3, 4] (refined: half-gaps)
- StdDevPeriod: NQ [11, 14, 17], ES [11, 14, 17] (refined: half-gaps)
- StdDevThreshold: NQ [61.0000000001, 66.0000000001, 71.0000000001], ES [12.2, 13.2, 14.2] (refined: half-gaps)
- StdErrorPeriod: NQ [10, 13, 16], ES [10, 13, 16] (refined: half-gaps)

Sets per market per bar period: 243; per market: 1215.

</details>


### `AIStrategy9LongandShort`

*Version:* the author's release.

The strategy buys when price dispersion crosses below a fixed level on specified weekdays and sells short when it crosses above that level on other weekdays. A separate weekday rule can close each side when the current and preceding bars have approximately equal fitted values from StdError.

- **Entry rule:** On a primary bar update after the warm-up, CrossBelow(StdDev(14), 76.000000000062, 1) calls EnterLong() and then ExitShort() on Sunday, Monday or Friday. CrossAbove of the same series and level with a one-bar lookback calls EnterShort() and then ExitLong() on Tuesday, Wednesday or Thursday. These are market orders. The code uses the platform's default bar-close calculation and reads the weekday from the current primary bar timestamp.
- **Exits:** After both entry branches, ExitLong() is called on Sunday, Tuesday or Saturday when the current StdError(13) value compares approximately equal to the preceding bar's value. ExitShort() uses the same comparison on Monday, Wednesday or Friday. These market exits read the indicator's default Middle plot, the fitted regression value. Each opposite entry also requests an exit. IsExitOnSessionCloseStrategy=true enables the native session-close exit. There is no stop or profit target.
- **Filters and limits:** Evaluation starts when CurrentBars[0] is at least BarsRequiredToTrade. The four weekday rules use Times[0][0].DayOfWeek on the platform clock. A weekday can qualify for both an entry and a later exit evaluation in the same update. There is no separate intraday window or profit-and-loss limit.
- **Size:** EnterLong() and EnterShort() use the strategy's default order quantity. The source specifies no quantity, scale-in schedule or position-based adjustment.
- **Documented set-up:** The Q4 2024 report names NQ 31-minute and 36-minute bars for the long-and-short variant. The final Q4 sheet leaves the parameter fields blank. The January 20, 2025 post identifies the 36-minute version in its proposed pairing for the week of January 19. The source fixes the indicator periods, threshold and weekdays. The deployment descriptions give no separate session window or contract quantity for this variant.
- **Needs:** The primary series supplies the data for NinjaTrader StdDev(14), StdDev(15) and StdError(13). StdDev(15) is plotted only. The strategy adds no secondary series or tick-data requirement.
- **Limits:** The date filters use each bar's calendar weekday, which can differ from its futures session's trading date. ApproxCompare returns the equality result with floating-point tolerance. The rule can exit on an approximately unchanged regression value even when the upper and lower standard-error bands move.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:66-68`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:297-305`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:319-319`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:2-5`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:214-218`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:236-236`, `content/ats-research/2024-11-03-mudder-report-update-2024-q4-forward/index.md:132-132`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-6`, `content/ats-research/2025-01-20-q4-automated-strategy-performance/index.md:273-285`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy9LongandShort.cs:22-50`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy9LongandShort.cs:53-86`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@StdError.cs:60-63`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@StdError.cs:94-108`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@StdError.cs:141-143`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@StdError.cs:147-160`, `downloads/README.md:27-27`.

**Files.** [`AIStrategy9LongandShort.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy9LongandShort.cs).

**The author's published back-tests and sheets.**

24 rows of the author's own result sheets and posts name this class (24 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 36 minute | 2024-09-19 to 2024-12-19 | $13,500 | 1.69 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 6 |
| forward test | NQ | 36 minute | 2024-09-19 to 2024-12-19 | $13,500 | 1.69 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 6 |
| forward test | NQ | 36 minute | 2024-09-19 to 2024-12-19 | $13,500 | 1.69 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 6 |
| forward test | NQ | 31 minute | 2024-09-19 to 2024-12-19 | $10,060 | 1.58 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 5 |
| forward test | NQ | 31 minute | 2024-09-19 to 2024-12-19 | $10,060 | 1.58 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 5 |
| forward test | NQ | 31 minute | 2024-09-19 to 2024-12-19 | $10,060 | 1.58 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 5 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 390 | $96,235 | 0.29 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 36-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryStdDevPeriod=14`, `EntryStdDevLevel=76.000000000062`, `EntryCrossLookback=1`, `ExitStdErrorPeriod=13`, `ExitComparisonBarsAgo=1`.
- **Comparison with the author's class:** 785 identical trades on NQ, 36-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.92 against 0.50 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.95 against 0.49). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AIStrategy9LongandShortOptimized.cs`](../optimized-originals/AIStrategy9LongandShortOptimized.cs), labeled `AIStrategy9LongandShortOptimized`; its defaults are the settings for NQ and MNQ on 5-minute bars. ES and MES: 5-minute bars, and set `EntryStdDevLevel=11`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `EntryStdDevLevel` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (987 trades), ES (1061 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EntryStdDevLevel` 76.000000000062 → 55, `EntryStdDevPeriod` 14 → 25, `ExitComparisonBarsAgo` 1 → 2, bar period (minutes) 36 → 5.
- **Changed from the reference set-up, ES and MES:** `EntryStdDevLevel` 76.000000000062 → 11, `EntryStdDevPeriod` 14 → 25, `ExitComparisonBarsAgo` 1 → 2, bar period (minutes) 36 → 5.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 783 | $100 | 0.60 | 0.19 | 1.21 | $104,040 |
| Optimized (delivered) | NQ | 986 | $192 | 0.92 | 1.38 | 1.30 | $55,980 |
| Reference set-up | MNQ | 782 | $11 | 0.63 | 0.17 | 1.22 | $10,478 |
| Optimized (delivered) | MNQ | 981 | $20 | 0.94 | 1.36 | 1.30 | $5,652 |
| Reference set-up | ES | 10 | $7 | 0.32 | 0.48 | 2.41 | $9,151 |
| Optimized (delivered) | ES | 1,057 | $99 | 0.86 | 0.99 | 1.27 | $38,269 |
| Reference set-up | MES | 9 | $1 | 0.36 | 0.48 | 2.25 | $920 |
| Optimized (delivered) | MES | 818 | $11 | 0.80 | 0.92 | 1.22 | $3,495 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $100 → $192 (Sharpe 0.60 → 0.92, since 2024 0.19 → 1.38); MNQ $11 → $20 (Sharpe 0.63 → 0.94, since 2024 0.17 → 1.36); ES $7 → $99 (Sharpe 0.32 → 0.86, since 2024 0.48 → 0.99); MES $1 → $11 (Sharpe 0.36 → 0.80, since 2024 0.48 → 0.92).
- **With the costs doubled** (net result a day at one contract): NQ $192 → $178; MNQ $20 → $18; ES $99 → $85; MES $11 → $8.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 149%; MNQ 149%; ES 159%; MES 184%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,500, 2020 $140, 2021 $8,535, 2022 $54,250, 2023 $16,735, 2024 −$5,135, 2025 $101,405, 2026 $209,110; ES 2019 $1,646, 2020 $50,902, 2021 $4,264, 2022 $13,186, 2023 $23,908, 2024 $2, 2025 $45,637, 2026 $62,725.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 3: 0.56, 4: 0.93, **5: 1.01**, 6: 0.64, 7: 0.86 (mean 0.80; the five side by side 0.85, mean correlation of their daily results 0.85; 10% of their entries and 93% of their exits fall on the same time and side as one on another of the five charts); ES 3: 0.33, 4: 0.64, **5: 0.90**, 6: 0.16, 7: 0.43 (mean 0.49; the five side by side 0.52, mean correlation of their daily results 0.86; 10% of their entries and 91% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $2,644,540, $705 a day); two thirds up to 26 ($17,174,266, $3,327 a day); most net result a day at 79 contracts ($52,161,572, $5,436 a day); participation limit: not met even by one contract (27.6% of the entries and 56.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $406,315, $109 a day); two thirds up to 39 ($2,638,545, $523 a day); most net result a day at 125 contracts ($8,452,086, $890 a day); participation limit: not met even by one contract (11.5% of the entries and 45.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $2,570,583, $633 a day); two thirds up to 49 ($17,983,214, $3,262 a day); the net result a day still grows at 150 contracts, the largest size searched ($55,039,178, $5,682 a day); participation limit: up to 1 contract (8.0% of the entries and 0.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $167,441, $38 a day); two thirds up to 23 ($962,859, $162 a day); most net result a day at 68 contracts ($2,847,792, $261 a day); participation limit: not met even by one contract (12.0% of the entries and 9.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 8.9% late there); 90% of the one-contract Sharpe ratio up to 8 ($1,372 a day, Sharpe 0.85), two thirds up to 8 ($1,372 a day, Sharpe 0.85); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 4.0% late there); 90% of the one-contract Sharpe ratio up to 8 ($715 a day, Sharpe 0.78), two thirds up to 50 ($3,080 a day, Sharpe 0.59).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.92 against 0.50 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.95 and 0.49): on NQ 0.84 over the whole history and 1.17 for 2024-26 (reference set-up: 0.80 and 0.15), on ES 0.91 and 0.90 (0.39 and 0.62), on MNQ 0.87 and 1.14 (0.84 and 0.11), on MES 0.77 and 0.75 (0.46 and 0.61). **It runs on 5-minute bars, where the reference set-up runs on 36-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 7.2 times less clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock, and its trade list differs from the reference set-up's; the "Changed from the reference set-up" lines above list the bar period with the other settings. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.34 on NQ and 0.53 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.99 and 0.82 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1` scores 0.78 on the final comparison (delivered: 0.92). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets nothing on NQ (strict size zero) and $99 a day on ES with 1 contract; the delivered settings net nothing on NQ (strict size zero) and $99 a day on ES with 1 contract. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Candidate `s1` (the capacity alternative) scored 0.78. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.77. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.92. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.49 (the study's final choice, `s2`, on the same days 0.99); NQ, chosen from both instruments' earlier years: 0.34 (the study's final choice, `s2`, on the same days 0.99); ES, chosen from the instrument's own earlier years: 0.47 (the study's final choice, `s2`, on the same days 0.82); ES, chosen from both instruments' earlier years: 0.53 (the study's final choice, `s2`, on the same days 0.82). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.50) | $100 (0.60 / 0.19; $104,040; 0.47) | $11 (0.63 / 0.17; $10,478; 0.48) | $7 (0.32 / 0.48; $9,151; 0.51) | $1 (0.36 / 0.48; $920; 0.54) |
| `s1` (0.78) | $167 (0.83 / 1.15; $49,455; 0.91) | $17 (0.83 / 1.10; $5,117; 0.87) | $99 (0.87 / 0.79; $32,829; 0.79) | $9 (0.69 / 0.67; $3,763; 0.55) |
| `s1b` (0.77) | $169 (0.84 / 1.13; $49,455; 0.90) | $18 (0.85 / 1.15; $5,030; 0.91) | $95 (0.83 / 0.77; $32,331; 0.75) | $9 (0.68 / 0.62; $3,763; 0.53) |
| `s2` (0.92), delivered | $192 (0.92 / 1.38; $55,980; 1.01) | $20 (0.94 / 1.36; $5,652; 1.00) | $99 (0.86 / 0.99; $38,269; 0.90) | $11 (0.80 / 0.92; $3,495; 0.76) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EntryStdDevLevel` 55 → 55.000000000062, `EntryStdDevPeriod` 25 → 20, `ExitComparisonBarsAgo` 2 → 3, `ExitStdErrorPeriod` 13 → 16; ES and MES: `EntryStdDevPeriod` 25 → 20, `ExitComparisonBarsAgo` 2 → 3, `ExitStdErrorPeriod` 13 → 16.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1440 sets per market.

First-grid choice: EntryCrossLookback=1.0, EntryStdDevLevel=55.000000000062, EntryStdDevPeriod=20.0, ExitComparisonBarsAgo=2.0, ExitStdErrorPeriod=13.0, BarMinutes=5.0 (NQ); EntryCrossLookback=1.0, EntryStdDevLevel=11.0, EntryStdDevPeriod=20.0, ExitComparisonBarsAgo=2.0, ExitStdErrorPeriod=13.0, BarMinutes=5.0 (ES).
Bars: [5, 36, 67] -> [3, 4, 5, 36] (lower edge, beyond it).

- EntryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- EntryStdDevLevel: NQ [27.5, 41.25, 55.0000000001], ES [5.5, 8.25, 11.0] (lower edge, beyond it)
- EntryStdDevPeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- ExitComparisonBarsAgo: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- ExitStdErrorPeriod: NQ [11, 13, 15], ES [11, 13, 15] (refined: half-gaps)

Sets per market per bar period: 81; per market: 324.

</details>

**Capacity alternative** (candidate `s1`, score 0.78; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `EntryStdDevLevel` 55 → 55.000000000062, `EntryStdDevPeriod` 25 → 20.
- **To get it from the delivered settings, ES and MES (after the ES settings of the class file's header are entered):** `EntryStdDevPeriod` 25 → 20.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 986 | $192 | 0.92 | 1.38 | 1.30 | $55,980 |
| Capacity alternative | NQ | 914 | $167 | 0.83 | 1.15 | 1.28 | $49,455 |
| Delivered | MNQ | 981 | $20 | 0.94 | 1.36 | 1.30 | $5,652 |
| Capacity alternative | MNQ | 912 | $17 | 0.83 | 1.10 | 1.27 | $5,117 |
| Delivered | ES | 1,057 | $99 | 0.86 | 0.99 | 1.27 | $38,269 |
| Capacity alternative | ES | 970 | $99 | 0.87 | 0.79 | 1.28 | $32,829 |
| Delivered | MES | 818 | $11 | 0.80 | 0.92 | 1.22 | $3,495 |
| Capacity alternative | MES | 747 | $9 | 0.69 | 0.67 | 1.20 | $3,763 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $2,555,728, $608 a day); two thirds up to 22 ($14,047,689, $2,461 a day); most net result a day at 66 contracts ($42,133,886, $3,993 a day); participation limit: not met even by one contract (27.0% of the entries and 56.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $326,829, $78 a day); two thirds up to 31 ($2,025,060, $354 a day); most net result a day at 98 contracts ($6,400,411, $596 a day); participation limit: not met even by one contract (11.8% of the entries and 44.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $2,901,290, $720 a day); two thirds up to 54 ($19,569,888, $3,589 a day); the net result a day still grows at 150 contracts, the largest size searched ($54,346,154, $6,150 a day); participation limit: up to 1 contract (9.0% of the entries and 0.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $165,003, $32 a day); two thirds up to 19 ($783,658, $115 a day); most net result a day at 57 contracts ($2,351,109, $186 a day); participation limit: not met even by one contract (11.9% of the entries and 9.6% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `EntryStdDevLevel` 55 (the smallest value tested); `EntryStdDevPeriod` 20 (the largest value tested); `BarMinutes` 5 (the smallest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.53 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.53); NQ, chosen from both instruments' earlier years: 0.36 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.53); ES, chosen from the instrument's own earlier years: −0.74 (the study's final choice, `s1`, on the same days 0.75, the reference set-up 0.79); ES, chosen from both instruments' earlier years: 0.16 (the study's final choice, `s1`, on the same days 0.75, the reference set-up 0.79). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and the same as it to two decimals in 1.** On ES the set of the grid that stands for the reference has the values the grid scales for ES: `EntryStdDevLevel` 15.2 (the reference run on ES uses 76), so the ES figures named reference in this paragraph are not those of the reference run on ES.

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 6, 7, 9, 10, 11; corrected or answered since: 11. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,440/324 settings, the second winner scored 0.957, its neighborhood 0.735, and nine neighbors ranged from 0.122 to 0.946. Lower-half frequency fell from 178/252 to 74/252. Annual second-grid selection scored 0.34/0.53. Doubled costs leave **$178/$85 per day**, the highest doubled-cost daily net on each mini in this batch. The best 5% supplied 149%/159%, and 2025–26 contributed $310,515 of $390,540 on NQ. Only ES passes one-contract participation.


### `AutoStrategy83`

*Version:* the author's release.

AutoStrategy83 buys when Momentum crosses above a negative price-change threshold. A parabolic stop protects the long position.

- **Entry rule:** At the default bar close, the strategy checks CrossAbove(Momentum(14), -140, 1) on the primary series. Momentum is zero on the first bar. After that it subtracts the input 14 bars ago, or the first bar’s input when fewer than 14 bars are available, from the current input. A one-bar cross to strictly above −140 triggers EnterLong(), a managed market order. A value that simply stays above −140 supplies no new crossing.
- **Exits:** In State.Configure the strategy calls SetParabolicStop(CalculationMode.Percent, 0.0375). A filled long entry receives a managed parabolic stop-market order with an initial distance of 3.75% of entry price. The source leaves the subsequent parabolic adjustment and session-close handling to NinjaTrader. It defines no profit target, signal exit or short entry.
- **Filters and limits:** The strategy returns while CurrentBars[0] < BarsRequiredToTrade, so equality passes the warm-up check. It adds no clock, weekday or flat-position requirement. The source sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() uses the strategy order quantity and the class assigns no quantity or entry limit. The author specified one contract per order for the Q3 2024 portfolio and allowed additional signals to build the open position to five contracts.
- **Documented set-up:** The Q1 2024 sheet lists NQ minute bars at 16, 95 and 92. The Q2 backtest lists NQ at 2, 7 and 5 minutes and MNQ at 2, 5 and 87 minutes. The author also showed AutoStrategy83 on five-minute MNQ in the portfolio revised March 20. The Q3 2024 forward-test sheet explicitly lists NQ 09-24 with 16- and 95-minute bars. The rows specify no session window or strategy-parameter override. The common Q3 properties template sets a one-bar warm-up, allows five entries per direction and enables the session-close exit with a lead of 1,800 seconds. It shows Standard historical fills. The July 29 report highlights the 95-minute variant, and the September 9 portfolio review reports both Q3 variants. The published class fixes the momentum period at 14, the threshold at −140, the crossing lookback at one bar and the parabolic stop fraction at 0.0375.
- **Needs:** The strategy calls NinjaTrader Momentum on the primary input, adds the same Momentum(14) to the chart and uses the native CrossAbove and SetParabolicStop methods. It adds no secondary series and requests no tick data or custom indicator.
- **Limits:** The Q3 sheet lists two periods without designating a preferred one. The later numbered forward-test record gives no class name or bar period.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy83.cs:24-53`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy83.cs:56-67`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@Momentum.cs:30-51`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@Momentum.cs:102-109`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-5`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `strategies/strategy-75.md:19-32`, `strategies/strategy-75.md:47-55`, `strategies/strategy-75.md:58-64`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:75-77`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:80-85`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:55-59`, `data/manifests/images.json:14641-14649`, `data/ocr/518f77bcff6970ef89f99b232e17d901d4f0d07fed1d05426813cdc615f52acd.txt:1-4`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:139-140`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:59-67`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:97-110`, `content/the-mudder-report/2024-07-29-the-mudder-report-28-mudder-strategies/index.md:109-117`, `data/manifests/images.json:17512-17519`, `data/ocr/8a8d6688b8d7159b40df37b9504f27f434b6b4ff20d0b376fd8a4743220904b6.txt:6`, `content/the-mudder-report/2024-09-09-mudder-report-ats-q4-forward-test/index.md:91-99`, `data/manifests/images.json:13055-13062`, `data/ocr/9a4a149125f9c371a4ad092a75675ab25733281311954816ea17eb5e16de114c.txt:94`, `data/ocr/9a4a149125f9c371a4ad092a75675ab25733281311954816ea17eb5e16de114c.txt:136`.

**Files.** [`AutoStrategy83.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy83.cs), [`@Momentum.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@Momentum.cs).

**The author's published back-tests and sheets.**

34 rows of the author's own result sheets and posts name this class (24 backtest, 10 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 5 minute | 2024-01-01 to 2024-03-22 | $7,470 | 3.92 | -$915 | 11 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 83; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 83, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 83 |
| backtest | NQ | 7 minute | 2024-01-01 to 2024-03-22 | $6,825 | 4.52 | -$1,230 | 15 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 82; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 82, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 82 |
| backtest | NQ | 2 minute | 2024-01-01 to 2024-03-22 | $3,035 | 4.70 | -$480 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 81; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 81, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 81 |
| backtest | MNQ | 87 minute | 2024-01-01 to 2024-03-22 | $1,536 | 3.69 | -$15,525 | 14 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 86; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 86, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 86 |
| backtest | MNQ | 5 minute | 2024-01-01 to 2024-03-22 | $786 | 4.07 | -$13,510 | 11 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 85; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 85, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 85 |
| backtest | MNQ | 2 minute | 2024-01-01 to 2024-03-22 | $294 | 4.59 | -$48 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 84; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 84, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 84 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 1,180 | $48,660 | 0.19 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 16-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0375`, `MomentumPeriod=14`, `MomentumThreshold=-140`, `CrossLookbackBars=1`.
- **To know before running it:** The Q3 portfolio template sets BarsRequiredToTrade to 1, EntriesPerDirection to 5 and ExitOnSessionCloseSeconds to 1800. Apply the Analyzer overrides to both classes. Each entry is one contract.
- **Comparison with the author's class:** 1,828 identical trades on NQ, 16-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 1, `EntriesPerDirection` 5 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.11 against -0.36 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 1.09 against -0.31). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy83Optimized.cs`](../optimized-originals/AutoStrategy83Optimized.cs), labeled `AutoStrategy83Optimized`; its defaults are the settings for NQ and MNQ on 41-minute bars. ES and MES: 41-minute bars, and set `MomentumThreshold=-64`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MomentumThreshold` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (424 trades), ES (496 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 1 → 2, `MomentumPeriod` 14 → 6, `MomentumThreshold` -140 → -320, `ParabolicStopFraction` 0.0375 → 0.0625, bar period (minutes) 16 → 41.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 1 → 2, `MomentumPeriod` 14 → 6, `MomentumThreshold` -140 → -64, `ParabolicStopFraction` 0.0375 → 0.0625, bar period (minutes) 16 → 41.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,827 | −$11 | −0.04 | −0.10 | 0.99 | $194,136 |
| Optimized (delivered) | NQ | 424 | $309 | 0.86 | 1.38 | 2.32 | $72,498 |
| Reference set-up | MNQ | 1,819 | −$2 | −0.05 | −0.15 | 0.98 | $18,994 |
| Optimized (delivered) | MNQ | 418 | $34 | 0.92 | 1.40 | 2.47 | $7,797 |
| Reference set-up | ES | 21 | −$7 | −0.29 | −1.01 | 0.59 | $28,911 |
| Optimized (delivered) | ES | 496 | $157 | 0.61 | 0.90 | 1.81 | $73,189 |
| Reference set-up | MES | 16 | −$2 | −0.79 | −0.95 | 0.23 | $2,915 |
| Optimized (delivered) | MES | 379 | $23 | 0.74 | 0.89 | 2.04 | $5,752 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 5 on NQ, 5 on MNQ, 5 on ES, 5 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ −$11 → $309 (Sharpe −0.04 → 0.86, since 2024 −0.10 → 1.38); MNQ −$2 → $34 (Sharpe −0.05 → 0.92, since 2024 −0.15 → 1.40); ES −$7 → $157 (Sharpe −0.29 → 0.61, since 2024 −1.01 → 0.90); MES −$2 → $23 (Sharpe −0.79 → 0.74, since 2024 −0.95 → 0.89).
- **With the costs doubled** (net result a day at one contract): NQ $309 → $303; MNQ $34 → $33; ES $157 → $150; MES $23 → $21.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 76%; MNQ 71%; ES 91%; MES 87%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 −$1,415, 2021 $1,349, 2022 $47,418, 2023 −$5,750, 2024 $18,326, 2025 $245,743, 2026 $323,287; ES 2019 $0, 2020 $9,590, 2021 $13,077, 2022 $37,647, 2023 $4,090, 2024 $31,943, 2025 $124,899, 2026 $98,151.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 39: 0.99, 40: 0.82, **41: 1.17**, 42: 0.88, 43: 0.79 (mean 0.93; the five side by side 0.97, mean correlation of their daily results 0.90; 2% of their entries and 74% of their exits fall on the same time and side as one on another of the five charts); ES 39: 1.08, 40: 0.98, **41: 1.02**, 42: 1.02, 43: 1.00 (mean 1.02; the five side by side 1.04, mean correlation of their daily results 0.93; 1% of their entries and 73% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 27 contracts (capital about $30,711,717, $7,475 a day); two thirds up to 150 or more (the largest size searched) ($168,881,568, $33,413 a day); the net result a day still grows at 150 contracts, the largest size searched ($168,881,568, $33,413 a day); participation limit: not met even by one contract (38.4% of the entries and 32.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 46 contracts (capital about $5,316,820, $1,392 a day); two thirds up to 150 or more (the largest size searched) ($17,240,976, $4,037 a day); the net result a day still grows at 150 contracts, the largest size searched ($17,240,976, $4,037 a day); participation limit: not met even by one contract (18.9% of the entries and 25.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 37 contracts (capital about $30,145,275, $5,221 a day); two thirds up to 150 or more (the largest size searched) ($121,857,656, $18,282 a day); the net result a day still grows at 150 contracts, the largest size searched ($121,857,656, $18,282 a day); participation limit: not met even by one contract (17.7% of the entries and 0.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 32 contracts (capital about $3,069,339, $647 a day); two thirds up to 150 or more (the largest size searched) ($14,294,891, $2,540 a day); the net result a day still grows at 150 contracts, the largest size searched ($14,294,891, $2,540 a day); participation limit: not met even by one contract (27.7% of the entries and 6.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 7.0% late there); 90% of the one-contract Sharpe ratio up to 5 ($1,606 a day, Sharpe 0.91), two thirds up to 5 ($1,606 a day, Sharpe 0.91); ES: at least nine tenths of the executed exits on time up to 30 contracts (the largest size of the tested ladder that still does; 9.3% late there); 90% of the one-contract Sharpe ratio up to 30 ($4,808 a day, Sharpe 0.66), two thirds up to 30 ($4,808 a day, Sharpe 0.66).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.11 against −0.36 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.09 and −0.31): on NQ 0.88 over the whole history and 1.46 for 2024-26 (reference set-up: 0.11 and 0.01), on ES 0.87 and 1.16 (−0.46 and −0.92), on MNQ 0.95 and 1.46 (0.08 and −0.08), on MES 0.93 and 1.14 (−0.73 and −0.87). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.14 on NQ and 0.42 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.10 and 0.99 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MomentumThreshold` -320 (the smallest value tested).
- Candidate `s1` scored 0.53. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.53. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.11. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.24 (the study's final choice, `s2`, on the same days 1.10, the reference set-up 0.08); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.14 (the study's final choice, `s2`, on the same days 1.10, the reference set-up 0.08); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.53 (the study's final choice, `s2`, on the same days 0.99, the reference set-up −0.71); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.42 (the study's final choice, `s2`, on the same days 0.99, the reference set-up −0.71). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.36) | −$11 (−0.04 / −0.10; $194,136; 0.06) | −$2 (−0.05 / −0.15; $18,994; 0.00) | −$7 (−0.29 / −1.01; $28,911; −0.69) | −$2 (−0.79 / −0.95; $2,915; −0.80) |
| `s1` (0.53) | $107 (0.25 / 0.55; $164,199; 0.26) | $10 (0.23 / 0.50; $18,073; 0.21) | $141 (0.50 / 0.94; $84,405; 0.77) | $21 (0.67 / 0.93; $8,232; 0.86) |
| `s1b` (0.53) | $124 (0.30 / 0.76; $209,612; 0.51) | $10 (0.24 / 0.61; $21,345; 0.41) | $85 (0.31 / 0.95; $132,034; 0.54) | $17 (0.58 / 0.87; $8,532; 0.68) |
| `s2` (1.11), delivered | $309 (0.86 / 1.38; $72,498; 1.17) | $34 (0.92 / 1.40; $7,797; 1.21) | $157 (0.61 / 0.90; $73,189; 1.02) | $23 (0.74 / 0.89; $5,752; 1.03) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MomentumPeriod` 6 → 8, `MomentumThreshold` -320 → -200, `ParabolicStopFraction` 0.0625 → 0.05625, bar period (minutes) 41 → 27; ES and MES: `MomentumPeriod` 6 → 8, `MomentumThreshold` -64 → -40, `ParabolicStopFraction` 0.0625 → 0.05625, bar period (minutes) 41 → 27.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MomentumPeriod` 6 → 14, `MomentumThreshold` -320 → -200, `ParabolicStopFraction` 0.0625 → 0.05, bar period (minutes) 41 → 27; ES and MES: `MomentumPeriod` 6 → 14, `MomentumThreshold` -64 → -40, `ParabolicStopFraction` 0.0625 → 0.05, bar period (minutes) 41 → 27.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 567 sets per market.

First-grid choice: CrossLookbackBars=2.0, MomentumPeriod=8.0, MomentumThreshold=-200.0, ParabolicStopFraction=0.05625, BarMinutes=27.0 (NQ); CrossLookbackBars=2.0, MomentumPeriod=8.0, MomentumThreshold=-40.0, ParabolicStopFraction=0.05625, BarMinutes=27.0 (ES).
Bars: [5, 16, 27] -> [16, 27, 34, 41] (upper edge, beyond it).

- CrossLookbackBars: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- MomentumPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MomentumThreshold: NQ [-320, -260, -200], ES [-64, -52, -40] (lower edge, beyond it)
- ParabolicStopFraction: NQ [0.05625, 0.0625, 0.06875], ES [0.05625, 0.0625, 0.06875] (upper edge, beyond it (a level between 0 and 1))

Sets per market per bar period: 81; per market: 324.

Extension (2026-11-30 18:06 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (41 minutes), so the bar periods [47, 55, 66, 82] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 648 sets per market).

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 8, 9, 10, 12, 13; corrected or answered since: 1. The reviewer on the weight of the evidence (figures as they were on that day): The 567/648 sets produced a 1.15 winner and 1.06 neighborhood. NQ earned about 90% of its net in 2025–26. The best 5% supplied 76%. Doubled costs leave $303/$150 per mini day. Five-bar results hold up on both minis, while first-grid walk-forward was only 0.10/−0.09. The results price one lot per entry and carry five.


### `AutoStrategy78`

*Version:* the author's release.

AutoStrategy78 buys when the current Chaikin Oscillator is above a fixed threshold. It protects the position with a percentage-based parabolic stop.

- **Entry rule:** After the primary series reaches BarsRequiredToTrade, each OnBarUpdate reads ChaikinOscillator(3, 10)[0]. If ApproxCompare(8660) returns a positive result, EnterLong() submits a managed long market entry. Equality leaves the entry condition false. A qualifying level can call EnterLong() on successive updates without a fresh crossing or a flat-position check. The class inherits the platform calculation mode.
- **Exits:** In State.Configure, SetParabolicStop(CalculationMode.Percent, 0.0175) configures a parabolic trailing stop with an initial distance of 1.75% of entry price. A reading at or below the threshold submits no exit. The class sets no profit target, short entry, timed exit or session-close override.
- **Filters and limits:** The sole guard returns while CurrentBars[0] < BarsRequiredToTrade. There is no clock, weekday, position or P&L filter. The class sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix, IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true and SupportsOptimizationGraph=false.
- **Size:** EnterLong() passes no quantity, so the platform supplies the strategy quantity. The author specifies one contract per strategy for the Q3 2024 forward test.
- **Documented set-up:** The Q1 2024 sheet tests NQ on 55-, 45- and 47-minute bars for December 22, 2022 through December 22, 2023. The Q2 sheet tests NQ on 87-, 65- and 57-minute bars and MNQ on 8-, 55- and 65-minute bars for January 1 through March 22, 2024. The Q3 portfolio, scheduled to start July 7, 2024, lists NQ 09-24 on 55- and 45-minute bars and MNQ 09-24 on 55- and 10-minute bars. The deployment table gives no separate time window or parameter override. The source fixes the two Chaikin periods at 3 and 10, the threshold at 8660 and the parabolic stop fraction at 0.0175.
- **Needs:** The NinjaTrader ChaikinOscillator is plotted and used for the signal. It accumulates volume weighted by the close’s location within the high-low range, then subtracts the slow EMA of that series from the fast EMA. The class uses the primary series and calls for no added instrument or tick series.
- **Limits:** The source does not specify a chart interval, instrument, custom trading hours, fill timing or calculation frequency. The 2026 Strategy 75 deployment alone cannot establish settings for AutoStrategy78.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-5`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:130-136`, `strategies/strategy-75.md:30-36`, `strategies/strategy-75.md:47-49`, `strategies/strategy-75.md:58-64`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy78.cs:28-53`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy78.cs:56-67`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@ChaikinOscillator.cs:53-59`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@ChaikinOscillator.cs:70-79`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:69-71`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:68-73`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:144-147`.

**Files.** [`AutoStrategy78.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy78.cs), [`@ChaikinOscillator.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@ChaikinOscillator.cs), [`@EMA.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@EMA.cs).

**The author's published back-tests and sheets.**

40 rows of the author's own result sheets and posts name this class (24 backtest, 16 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 65 minute | 2024-01-01 to 2024-03-22 | $32,315 | 1.97 | -$6,780 | 43 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 70; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 70, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 70 |
| backtest | NQ | 87 minute | 2024-01-01 to 2024-03-22 | $31,695 | 2.12 | -$5,650 | 37 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 69; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 69, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 69 |
| backtest | NQ | 57 minute | 2024-01-01 to 2024-03-22 | $26,065 | 1.84 | -$9,760 | 49 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 71; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 71, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 71 |
| backtest | MNQ | 65 minute | 2024-01-01 to 2024-03-22 | $3,584 | 2.08 | -$471 | 45 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 74; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 74, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 74 |
| backtest | MNQ | 55 minute | 2024-01-01 to 2024-03-22 | $3,581 | 2.16 | -$597 | 54 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 73; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 73, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 73 |
| backtest | MNQ | 8 minute | 2024-01-01 to 2024-03-22 | $3,549 | 2.30 | -$639 | 69 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 72; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 72, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 72 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 833 | $31,245 | 0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 55-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0175`, `ChaikinFastPeriod=3`, `ChaikinSlowPeriod=10`, `ChaikinEntryThreshold=8660`.
- **Comparison with the author's class:** 2,028 identical trades on NQ, 55-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.57 against 0.31 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.77 against 0.36). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy78Optimized.cs`](../optimized-originals/AutoStrategy78Optimized.cs), labeled `AutoStrategy78Optimized`; its defaults are the settings for NQ and MNQ on 55-minute bars. ES and MES: 55-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1638 trades), ES (2171 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ChaikinEntryThreshold` 8660 → 15150, `ChaikinFastPeriod` 3 → 4, `ParabolicStopFraction` 0.0175 → 0.0125.
- **Changed from the reference set-up, ES and MES:** `ChaikinEntryThreshold` 8660 → 15150, `ChaikinFastPeriod` 3 → 4, `ParabolicStopFraction` 0.0175 → 0.0125.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,044 | $102 | 0.53 | 0.24 | 1.11 | $97,465 |
| Optimized (delivered) | NQ | 1,616 | $117 | 0.77 | 0.71 | 1.20 | $54,243 |
| Reference set-up | MNQ | 2,161 | $7 | 0.30 | 0.13 | 1.06 | $11,085 |
| Optimized (delivered) | MNQ | 1,906 | $7 | 0.38 | 0.12 | 1.08 | $9,735 |
| Reference set-up | ES | 2,273 | $0.5 | 0.00 | −0.24 | 1.00 | $67,254 |
| Optimized (delivered) | ES | 2,144 | $74 | 0.70 | 0.21 | 1.15 | $43,243 |
| Reference set-up | MES | 1,356 | $1 | 0.06 | −0.10 | 1.01 | $5,072 |
| Optimized (delivered) | MES | 1,264 | $5 | 0.44 | 0.15 | 1.09 | $5,109 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $102 → $117 (Sharpe 0.53 → 0.77, since 2024 0.24 → 0.71); MNQ $7 → $7 (Sharpe 0.30 → 0.38, since 2024 0.13 → 0.12); ES $0.5 → $74 (Sharpe 0.00 → 0.70, since 2024 −0.24 → 0.21); MES $1 → $5 (Sharpe 0.06 → 0.44, since 2024 −0.10 → 0.15).
- **With the costs doubled** (net result a day at one contract): NQ $117 → $91; MNQ $7 → $3; ES $74 → $42; MES $5 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 234%; MNQ 540%; ES 287%; MES 440%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $20,633, 2020 $34,722, 2021 $2,965, 2022 −$1,337, 2023 $75,436, 2024 $57,870, 2025 $2,756, 2026 $44,628; ES 2019 $25,149, 2020 $26,355, 2021 $12,622, 2022 $29,195, 2023 $37,391, 2024 $15,319, 2025 $4,275, 2026 −$518.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 51: 0.66, 53: 0.72, **55: 0.97**, 57: 0.64, 59: 0.78 (mean 0.76; the five side by side 0.87, mean correlation of their daily results 0.70; 5% of their entries and 75% of their exits fall on the same time and side as one on another of the five charts); ES 51: 0.24, 53: 0.13, **55: 0.57**, 57: 0.10, 59: 0.68 (mean 0.34; the five side by side 0.38, mean correlation of their daily results 0.77; 6% of their entries and 77% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $965,844, $217 a day); two thirds up to 8 ($3,874,671, $650 a day); most net result a day at 22 contracts ($10,699,413, $992 a day); participation limit: not met even by one contract (44.5% of the entries and 52.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $59,276, $7 a day); two thirds up to 4 ($237,465, $20 a day); most net result a day at 8 contracts ($475,548, $25 a day); participation limit: not met even by one contract (38.6% of the entries and 38.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $998,182, $200 a day); two thirds up to 12 ($4,004,150, $598 a day); most net result a day at 33 contracts ($11,054,769, $917 a day); participation limit: not met even by one contract (42.1% of the entries and 1.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $36,551, $5 a day); two thirds up to 5 ($183,168, $17 a day); most net result a day at 10 contracts ($366,982, $22 a day); participation limit: not met even by one contract (42.2% of the entries and 8.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 7.8% late there); 90% of the one-contract Sharpe ratio up to 2 ($207 a day, Sharpe 0.70), two thirds up to 4 ($343 a day, Sharpe 0.60); ES: at least nine tenths of the executed exits on time up to 40 contracts (the largest size of the tested ladder that still does; 9.6% late there); 90% of the one-contract Sharpe ratio up to 5 ($337 a day, Sharpe 0.64), two thirds up to 15 ($759 a day, Sharpe 0.50).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.57 against 0.31 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.77 and 0.36): on NQ 1.05 over the whole history and 0.89 for 2024-26 (reference set-up: 0.90 and 0.53), on ES 0.90 and 0.23 (0.25 and −0.25), on MNQ 0.57 and 0.34 (0.60 and 0.38), on MES 0.47 and 0.14 (0.14 and −0.07). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.84 on NQ and 0.17 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.99 and 0.78 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.56. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.51. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.57. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.79 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.75); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.84 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.75); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.40 (the study's final choice, `s2`, on the same days 0.78, the reference set-up 0.05); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.17 (the study's final choice, `s2`, on the same days 0.78, the reference set-up 0.05). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.31) | $102 (0.53 / 0.24; $97,465; 0.72) | $7 (0.30 / 0.13; $11,085; 0.49) | $0.5 (0.00 / −0.24; $67,254; 0.00) | $1 (0.06 / −0.10; $5,072; 0.04) |
| `s1` (0.56) | $139 (0.86 / 0.69; $55,586; 1.07) | **$9 (0.46 / 0.16; $10,823; 0.55)** | $58 (0.53 / 0.06; $48,312; 0.40) | $5 (0.38 / 0.02; $4,588; 0.24) |
| `s1b` (0.51) | $63 (0.50 / 0.86; $53,878; 0.88) | $7 (0.40 / 0.23; $7,866; 0.55) | $53 (0.54 / 0.11; $53,478; 0.42) | $5 (0.45 / 0.12; $4,640; 0.19) |
| `s2` (0.57), delivered | $117 (0.77 / 0.71; $54,243; 0.97) | $7 (0.38 / 0.12; $9,735; 0.45) | $74 (0.70 / 0.21; $43,243; 0.57) | $5 (0.44 / 0.15; $5,109; 0.31) |

- Candidate `s1`, what differs from the delivered settings: `ChaikinEntryThreshold` 15150 → 12120 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `ChaikinEntryThreshold` 15150 → 8660, `ChaikinSlowPeriod` 10 → 6, `ParabolicStopFraction` 0.0125 → 0.01 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 567 sets per market.

First-grid choice: ChaikinEntryThreshold=12120.0, ChaikinFastPeriod=4.0, ChaikinSlowPeriod=10.0, ParabolicStopFraction=0.0125, BarMinutes=55.0 (NQ); ChaikinEntryThreshold=12120.0, ChaikinFastPeriod=4.0, ChaikinSlowPeriod=10.0, ParabolicStopFraction=0.0125, BarMinutes=55.0 (ES).
Bars: [5, 30, 55] -> [30, 55, 69, 83] (upper edge, beyond it).

- ChaikinEntryThreshold: NQ [12120, 15150, 18180], ES [12120, 15150, 18180] (upper edge, beyond it)
- ChaikinFastPeriod: NQ [4, 5, 6], ES [4, 5, 6] (upper edge, beyond it)
- ChaikinSlowPeriod: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- ParabolicStopFraction: NQ [0.01125, 0.0125, 0.01375], ES [0.01125, 0.0125, 0.01375] (refined: half-gaps)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 10, 12. The reviewer on the weight of the evidence (figures as they were on that day): In 567/324 sets, s2 scored 0.95 with a 0.81 neighborhood. First-grid walk-forward was 1.00/0.33. Each mini lost in one year. NQ’s best 5% supplied 234% of net. Doubled costs leave $91/$42 per mini day and $0.56 MES. Its Chaikin threshold is in volume units. On shared Nasdaq dates only 936 entries matched in time and side out of 1,571 NQ and 1,909 MNQ.


### `AutoStrategy81`

*Version:* the author's release.

AutoStrategy81 buys when the Chaikin Oscillator crosses below a negative threshold. A percentage-based parabolic stop manages the long position.

- **Entry rule:** At the default bar close, the strategy calls CrossBelow(ChaikinOscillator(3, 10), -5380, 1). A downward cross to strictly below -5380 within the one-bar lookback submits EnterLong() as a market order. Remaining below that level by itself produces no new cross.
- **Exits:** SetParabolicStop(CalculationMode.Percent, 0.0125) configures a parabolic stop with an initial distance of 1.25% of the entry price. The class has no explicit profit target, short entry or signal-based exit. The Q3 template also enables the native session-close exit 1,800 seconds before the close.
- **Filters and limits:** A primary bar with CurrentBars[0] below BarsRequiredToTrade is skipped. There is no separate weekday, session-window, position or P&L check in OnBarUpdate. The strategy sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix, IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true and SupportsOptimizationGraph=false.
- **Size:** EnterLong() omits an explicit quantity. The Q3 portfolio used one contract per entry and allowed up to five entries in the same direction when fresh signals occurred.
- **Documented set-up:** The Q1 2024 sheet tested NQ on 36-, 42- and 74-minute bars. The Q2 sheet lists NQ at 34, 8 and 25 minutes and MNQ at 90, 46 and 85 minutes. The Q3 sheet lists NQ 09-24 at 67, 85 and 88 minutes and gives no class-specific parameter values or clock window. On June 30 the author scheduled an official July 7 start. His July 15 report counted the July 4 holiday week as week one and listed the 67-minute NQ deployment under the AI Strategy 26 name. The shared template, illustrated for Strategy83c, uses instrument trading hours, bar-close calculation, a one-bar minimum, All entries handling and Standard historical fills.
- **Needs:** The class uses the built-in ChaikinOscillator and charts both ChaikinOscillator(3, 10) and ChaikinMoneyFlow(20). Only the oscillator feeds an order condition. It uses the primary bar series and its volume, with no added instrument or tick series.
- **Limits:** The three Q3 rows describe parallel deployments. The sheet does not identify a preferred interval or document individual departures from the portfolio template. The strategy leaves Calculate and its native session-close settings at their inherited values.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-5`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:201-215`, `strategies/strategy-75.md:30-32`, `strategies/strategy-75.md:47-55`, `strategies/strategy-75.md:58-64`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy81.cs:28-66`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@ChaikinOscillator.cs:54-59`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@ChaikinOscillator.cs:70-79`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:72-74`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:74-79`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:141-143`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:97-110`, `forwardtest/book.csv:257-257`, `data/ocr/952d3b307b8cd3fcc2a6bdc30065972fc369e94706a61b545c0d2b03c4f04f1e.txt:28-28`.

**Files.** [`AutoStrategy81.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy81.cs).

**The author's published back-tests and sheets.**

38 rows of the author's own result sheets and posts name this class (24 backtest, 14 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 34 minute | 2024-01-01 to 2024-03-22 | $32,465 | 3.10 | -$4,260 | 34 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 75; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 75, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 75 |
| backtest | NQ | 25 minute | 2024-01-01 to 2024-03-22 | $18,025 | 2.29 | -$3,190 | 25 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 77; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 77, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 77 |
| backtest | MNQ | 46 minute | 2024-01-01 to 2024-03-22 | $4,113 | 2.33 | -$620 | 47 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 79; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 79, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 79 |
| backtest | NQ | 8 minute | 2024-01-01 to 2024-03-22 | $3,200 | 2.69 | -$975 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 76; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 76, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 76 |
| backtest | MNQ | 85 minute | 2024-01-01 to 2024-03-22 | $1,583 | 1.89 | -$720 | 27 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 80; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 80, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 80 |
| backtest | MNQ | 90 minute | 2024-01-01 to 2024-03-22 | $1,547 | 2.80 | -$197 | 22 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 78; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 78, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 78 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 1,932 | -$18,120 | -0.07 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 67-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0125`, `ChaikinFastPeriod=3`, `ChaikinSlowPeriod=10`, `ChaikinThreshold=-5380`, `CrossLookbackBars=1`.
- **To know before running it:** Apply the Q3 portfolio native overrides to both classes. Each signal can enter one contract, with up to five entries in the same direction. The Q3 template used Standard fills. The single-series study uses High fill resolution with one-minute fills.
- **Comparison with the author's class:** 1,479 identical trades on NQ, 67-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 1, `EntriesPerDirection` 5, `ExitOnSessionCloseSeconds` 1800 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.20 against -0.14 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.45 against -0.10). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy81Optimized.cs`](../optimized-originals/AutoStrategy81Optimized.cs), labeled `AutoStrategy81Optimized`; its defaults are the settings for NQ and MNQ on 42-minute bars. ES and MES: 42-minute bars, the same settings.
- **Changed from the reference set-up, NQ and MNQ:** `ChaikinThreshold` -5380 → -3228, `CrossLookbackBars` 1 → 2, bar period (minutes) 67 → 42.
- **Changed from the reference set-up, ES and MES:** `ChaikinThreshold` -5380 → -3228, `CrossLookbackBars` 1 → 2, bar period (minutes) 67 → 42.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,465 | $45 | 0.24 | −0.01 | 1.06 | $97,683 |
| Optimized (delivered) | NQ | 4,144 | $248 | 0.60 | 0.65 | 1.14 | $170,964 |
| Reference set-up | MNQ | 1,548 | $0.02 | 0.00 | −0.12 | 1.00 | $11,818 |
| Optimized (delivered) | MNQ | 4,732 | −$3 | −0.06 | −0.13 | 0.99 | $32,455 |
| Reference set-up | ES | 1,718 | −$3 | −0.02 | −0.07 | 0.99 | $84,277 |
| Optimized (delivered) | ES | 4,963 | $108 | 0.41 | 0.83 | 1.09 | $146,546 |
| Reference set-up | MES | 1,027 | $2 | 0.14 | 0.06 | 1.04 | $5,826 |
| Optimized (delivered) | MES | 3,170 | $3 | 0.11 | 0.34 | 1.02 | $11,478 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 5 on NQ, 5 on MNQ, 5 on ES, 5 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ $45 → $248 (Sharpe 0.24 → 0.60, since 2024 −0.01 → 0.65); MNQ $0.02 → −$3 (Sharpe 0.00 → −0.06, since 2024 −0.12 → −0.13); ES −$3 → $108 (Sharpe −0.02 → 0.41, since 2024 −0.07 → 0.83); MES $2 → $3 (Sharpe 0.14 → 0.11, since 2024 0.06 → 0.34). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MNQ, MES.
- **With the costs doubled** (net result a day at one contract): NQ $248 → $185; MNQ −$3 → −$13; ES $108 → $38; MES $3 → −$8.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 328%; MNQ no profit; ES 479%; MES 1812%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $18,856, 2020 $100,016, 2021 $24,601, 2022 −$54,235, 2023 $173,998, 2024 $46,989, 2025 $246,139, 2026 −$51,815; ES 2019 $35,541, 2020 $30,513, 2021 $771, 2022 −$111,165, 2023 $71,119, 2024 $17,948, 2025 $146,839, 2026 $28,914.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $2,646,242, $455 a day); two thirds up to 7 ($9,269,664, $1,171 a day); most net result a day at 16 contracts ($21,210,052, $1,616 a day); participation limit: not met even by one contract (22.7% of the entries and 52.6% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (17.5% of the entries and 41.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,688,172, $201 a day); two thirds up to 8 ($6,757,281, $582 a day); most net result a day at 19 contracts ($16,061,072, $815 a day); participation limit: up to 1 contract (6.7% of the entries and 0.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $93,865, $3 a day); two thirds up to 1 ($93,865, $3 a day); most net result a day at 2 contracts ($187,744, $4 a day); participation limit: not met even by one contract (14.8% of the entries and 9.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 2 contracts (the largest size of the tested ladder that still does; 5.7% late there); 90% of the one-contract Sharpe ratio up to 2 ($458 a day, Sharpe 0.55), two thirds up to 2 ($458 a day, Sharpe 0.55); ES: at least nine tenths of the executed exits on time up to 15 contracts (the largest size of the tested ladder that still does; 5.1% late there); 90% of the one-contract Sharpe ratio up to 5 ($489 a day, Sharpe 0.37), two thirds up to 15 ($1,205 a day, Sharpe 0.31).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.20 against −0.14 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.45 and −0.10): on NQ 0.52 over the whole history and 0.49 for 2024-26 (reference set-up: 0.36 and −0.14), on ES 0.25 and 0.55 (−0.16 and −0.46), on MNQ 0.10 and −0.05 (0.03 and −0.23), on MES −0.20 and −0.04 (−0.16 and −0.34). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$5,267 on MNQ, against $504,548 on NQ, $220,479 on ES and $4,030 on MES. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$44,341 together and 2023 to 2026 net $264,820. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$3,605 together and 2024 to 2026 net $7,635. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.10 on NQ and −0.10 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.43 and 0.16 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ChaikinThreshold` -3228 (the largest value tested).
- Candidate `s1` (delivered) scored 0.20. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.12. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.13 (the study's final choice, `s1`, on the same days 0.43, the reference set-up 0.11); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.10 (the study's final choice, `s1`, on the same days 0.43, the reference set-up 0.11); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.39 (the study's final choice, `s1`, on the same days 0.16, the reference set-up −0.41); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.10 (the study's final choice, `s1`, on the same days 0.16, the reference set-up −0.41). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.14) | $45 (0.24 / −0.01; $97,683; 0.11) | **$0.02 (0.00 / −0.12; $11,818; −0.10)** | −$3 (−0.02 / −0.07; $84,277; −0.31) | $2 (0.14 / 0.06; $5,826; −0.25) |
| `s1` (0.20), delivered | $248 (0.60 / 0.65; $170,964; 0.50) | −$3 (−0.06 / −0.13; $32,455; 0.02) | $108 (0.41 / 0.83; $146,546; 0.40) | $3 (0.11 / 0.34; $11,478; −0.12) |
| `s1b` (0.12) | $133 (0.30 / 0.52; $201,341; 0.44) | −$2 (−0.05 / −0.28; $26,504; −0.01) | $72 (0.26 / 0.65; $180,940; 0.27) | −$5 (−0.14 / 0.12; $16,495; −0.22) |

- Candidate `s1b`, what differs from the delivered settings: `ChaikinFastPeriod` 3 → 2, `ParabolicStopFraction` 0.0125 → 0.01 (on every market).
- **On MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.


### `AutoStrategy76`

*Version:* the author's release.

The strategy buys an upward cross of the Aroon Oscillator above −100. It places a profit target and a stop loss at equal percentage distances from the entry.

- **Entry rule:** The class inherits the platform's calculation mode. At the default bar-close update, CrossAbove(AroonOscillator(14), -100, 1) tests whether the oscillator crossed above -100 on the just-completed primary bar. A qualifying cross calls EnterLong() to submit a managed long market order.
- **Exits:** During State.Configure, SetProfitTarget and SetStopLoss both use CalculationMode.Percent with 0.0075. For a long entry these set a profit-taking limit 0.75% above entry and a protective stop-market order 0.75% below entry. The class has no signal exit or short entry and leaves session-close handling to the platform.
- **Filters and limits:** CurrentBars[0] must be at least BarsRequiredToTrade before a signal is evaluated. The class sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and leaves Calculate and BarsRequiredToTrade at the inherited settings. It defines no clock, weekday or P&L filter.
- **Size:** EnterLong() uses the platform's default order quantity. The source sets no quantity, and the class-specific setup rows give no contract count.
- **Documented set-up:** The Q1 2024 backtest sheet lists NQ bars of 60, 66 and 63 minutes for December 22, 2022 through December 22, 2023. The Q2 sheet lists NQ 37, 68 and 62 minutes and MNQ 68, 70 and 62 minutes for January 1 through March 22, 2024. The Q3 2024 forward-test sheet lists NQ 09-24 at 60, 66 and 63 minutes. Those class-specific rows give no intraday window or parameter override. In his general backtest instructions the author specifies High tick-based fills for single-series strategies and describes a one-tick backtest separately from simulated live trading. The Q1 and Q2 rows give no individual fill setting.
- **Needs:** The class calls NinjaTrader's built-in AroonOscillator(14) for both the chart and the signal and uses CrossAbove. It adds no data series and requests no tick data.
- **Limits:** The 2026 deployment is identified only by strategy number. Several generated classes share that number, so its results cannot be attributed to AutoStrategy76 from the listing alone.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy76.cs:28-65`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `strategies/strategy-75.md:23-32`, `strategies/strategy-75.md:47-55`, `strategies/strategy-75.md:58-64`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:63-65`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:62-67`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:148-150`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:62-64`, `content/the-mudder-report/2023-09-10-the-mudder-report-30-weeks-1-30/index.md:38-46`.

**Files.** [`AutoStrategy76.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy76.cs).

**The author's published back-tests and sheets.**

32 rows of the author's own result sheets and posts name this class (24 backtest, 8 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 68 minute | 2024-01-01 to 2024-03-22 | $11,555 | 1.86 | -$2,765 | 20 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 64; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 64, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 64 |
| backtest | NQ | 37 minute | 2024-01-01 to 2024-03-22 | $9,265 | 1.87 | -$5,570 | 17 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 63; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 63, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 63 |
| backtest | NQ | 62 minute | 2024-01-01 to 2024-03-22 | $9,240 | 1.51 | -$9,930 | 21 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 65; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 65, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 65 |
| backtest | MNQ | 68 minute | 2024-01-01 to 2024-03-22 | $1,153 | 1.85 | -$276 | 20 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 66; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 66, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 66 |
| backtest | MNQ | 62 minute | 2024-01-01 to 2024-03-22 | $920 | 1.50 | -$992 | 21 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 68; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 68, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 68 |
| backtest | MNQ | 70 minute | 2024-01-01 to 2024-03-22 | $838 | 1.54 | -$656 | 21 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 67; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 67, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 67 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 24).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 3,655 | $5,045 | 0.01 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TargetFraction=0.0075`, `StopFraction=0.0075`, `AroonPeriod=14`, `CrossAboveLevel=-100`, `CrossLookbackBars=1`.
- **To know before running it:** The author's single-series backtest method uses High tick-based fills (one-tick backtest). The study uses High one-minute fills. The Q3 deployment was a simulated forward test.
- **Comparison with the author's class:** 652 identical trades on NQ, 60-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.

### `AutoStrategy88`

*Version:* the author's release.

AutoStrategy88 requests long entries when the current Williams %R is approximately at a single level or when the current VolumeUpDown value exceeds a threshold. It manages exits with a percentage profit target and a percentage trailing stop.

- **Entry rule:** At each OnBarUpdate after the primary-series warm-up, the class compares WilliamsR(15)[0] with -47.999999999948 using ApproxCompare. A comparison result of zero, or a strictly positive result from VolumeUpDown()[0].ApproxCompare(24600), triggers the managed EnterLong() market order. The source inherits the platform calculation mode and sends no short order.
- **Exits:** In State.Configure the class calls SetProfitTarget(CalculationMode.Percent, 0.04) for a 4% profit-target limit order and SetTrailStop(CalculationMode.Percent, 0.02) for a 2% trailing stop-market order. The source inherits session-close handling and contains no explicit timed or indicator exit.
- **Filters and limits:** The strategy returns while CurrentBars[0] < BarsRequiredToTrade and can enter starting at equality. It has no clock, weekday or position-state test. Its native defaults include IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() uses the platform order quantity. The Q3 2024 portfolio used one contract per entry. The July 15 update says a strategy could take successive signals up to a total of five contracts.
- **Documented set-up:** The Q1 2024 subscriber backtest sheet lists NQ on 4-, 9- and 1-minute bars. The Q2 sheet lists NQ on 4, 8 and 46 minutes and MNQ on 70, 15 and 10 minutes. The Q3 2024 forward-test sheet names AutoStrategy88 on 1- and 9-minute NQ September 2024 bars and leaves the parameter cells empty. The source does not say which session window to use.
- **Needs:** The class uses NinjaTrader WilliamsR, VolumeUpDown and the ApproxCompare floating-point extension on its primary series. It adds WilliamsR(15), WilliamsR(14) and VolumeUpDown() to the chart. It adds no data series or custom indicator and requests no tick series.
- **Limits:** The default output of VolumeUpDown is the value tested. The 14-period Williams %R is displayed only. A bar that passes the same condition again can request another entry because the source has no crossing test and no requirement to be flat. Native entry limits determine which requests are accepted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-5`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `strategies/strategy-75.md:30-32`, `strategies/strategy-75.md:52-54`, `strategies/strategy-75.md:58-64`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy88.cs:17-26`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy88.cs:29-56`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy88.cs:59-71`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:78-80`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:86-91`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:137-138`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:59-67`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:139-139`.

**Files.** [`AutoStrategy88.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy88.cs).

**The author's published back-tests and sheets.**

34 rows of the author's own result sheets and posts name this class (24 backtest, 10 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 46 minute | 2024-01-01 to 2024-03-22 | $29,480 | 2.03 | -$7,040 | 46 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 89; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 89, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 89 |
| backtest | NQ | 4 minute | 2024-01-01 to 2024-03-22 | $11,085 | 99.00 | -$1 | 2 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 87; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 87, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 87 |
| backtest | NQ | 8 minute | 2024-01-01 to 2024-03-22 | $9,820 | 2.16 | -$4,485 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 88; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 88, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 88 |
| backtest | MNQ | 70 minute | 2024-01-01 to 2024-03-22 | $3,282 | 1.91 | -$711 | 49 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 90; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 90, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 90 |
| backtest | MNQ | 15 minute | 2024-01-01 to 2024-03-22 | $2,734 | 1.88 | -$860 | 48 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 91; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 91, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 91 |
| backtest | MNQ | 10 minute | 2024-01-01 to 2024-03-22 | $2,663 | 1.86 | -$686 | 48 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 92; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 92, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 92 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 267 | -$58,765 | -0.39 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 9-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.04`, `TrailStopFraction=0.02`, `WilliamsRPeriod=15`, `WilliamsRLevel=-47.999999999948`, `VolumeThreshold=24600`.
- **To know before running it:** Q3 2024 portfolio used one contract per entry and permitted five successive entries in the same direction. Historical fills use High resolution on one-minute data in this study. The author’s general backtest convention used one-tick fills. The supplied batch run builder rounds WilliamsRLevel to -47.9999999999 in both backtest and optimizer inputs. Exact comparison with the source requires -47.999999999948.
- **Comparison with the author's class:** 1,297 identical trades on NQ, 9-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `EntriesPerDirection` 5 in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `AutoStrategy90`

*Version:* the author's release.

This long-only strategy reads the close’s position within the 14-bar high-low range and the preceding bar’s up volume. Either signal can enter long, and the strategy configures a percentage profit target and a percentage trailing stop.

- **Entry rule:** On a primary bar update, after the native warm-up, call EnterLong() at market if WilliamsR(14)[0].ApproxCompare(-47.999999999948) == 0 or VolumeUpDown()[1].ApproxCompare(24600) > 0. Equality uses the platform comparison tolerance. The second branch reads the prior bar’s first indicator plot, which contains volume if that bar closed at or above its open and is reset on down bars. The Q3 template evaluates the signal at bar close. The resulting market order can fill on the next available price.
- **Exits:** In State.Configure, SetProfitTarget(CalculationMode.Percent, 0.0375) sets a 3.75% profit-target limit and SetTrailStop(CalculationMode.Percent, 0.0175) sets a 1.75% trailing stop-market order. Managed exits follow entry execution. There is no separate signal exit. Session-close handling is inherited, and the Q3 common template enables it with a lead of 1,800 seconds.
- **Filters and limits:** CurrentBars[0] < BarsRequiredToTrade skips the update, so the threshold bar itself qualifies. The class sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false. It defines no clock filter or position check.
- **Size:** EnterLong() supplies no explicit quantity. Under the Q3 strategy-quantity template each accepted entry trades one contract. The template allows up to five same-direction entries.
- **Documented set-up:** The Q1 2024 sheet lists 2-, 44- and 46-minute NQ charts. Q2 lists NQ at 4, 11 and 10 minutes and MNQ at 10, 60 and 66 minutes. The Q3 2024 sheet lists NQ 09-24 at 2, 44 and 46 minutes and MNQ 09-24 at 14 and 11 minutes. The August 26 report singles out the 44- and 46-minute charts. The portfolio uses one contract per entry. The June 30 common template requires one bar before trading, allows up to five same-direction entries, and enables the session-close exit with a lead of 1,800 seconds. The template uses instrument trading hours with Break at EOD enabled. The class rows specify no clock window or parameter overrides. The template shows Standard historical fills.
- **Needs:** Built-in WilliamsR and VolumeUpDown use the primary bars. Both are also added to the chart. The strategy adds no instrument, secondary series or tick-data dependency.
- **Limits:** The Q3 Analyzer properties come from the portfolio-wide example. The class sheet gives no individual native overrides. The source does not set Calculate or specify a custom session.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy90.cs:29-55`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy90.cs:58-69`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@VolumeUpDown.cs:43-45`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@VolumeUpDown.cs:57-84`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@WilliamsR.cs:51-63`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-5`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:118-130`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:138-138`, `strategies/strategy-75.md:19-21`, `strategies/strategy-75.md:53-55`, `strategies/strategy-75.md:58-64`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:132-136`, `content/the-mudder-report/2024-08-26-the-mudder-report-q3-forward-test-cc2/index.md:67`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:92-97`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:81-83`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-65`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:219-219`, `forwardtest/book.csv:257-257`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:108-109`.

**Files.** [`AutoStrategy90.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy90.cs).

**The author's published back-tests and sheets.**

41 rows of the author's own result sheets and posts name this class (24 backtest, 17 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 11 minute | 2024-01-01 to 2024-03-22 | $29,795 | 2.56 | -$4,730 | 34 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 94; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 94, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 94 |
| backtest | NQ | 10 minute | 2024-01-01 to 2024-03-22 | $26,525 | 2.41 | -$4,780 | 35 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 95; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 95, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 95 |
| backtest | NQ | 4 minute | 2024-01-01 to 2024-03-22 | $13,155 | 99.00 | -$1 | 3 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 93; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 93, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 93 |
| backtest | MNQ | 60 minute | 2024-01-01 to 2024-03-22 | $3,694 | 2.04 | -$667 | 49 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 97; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 97, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 97 |
| backtest | MNQ | 66 minute | 2024-01-01 to 2024-03-22 | $3,679 | 2.07 | -$646 | 48 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 98; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 98, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 98 |
| backtest | MNQ | 10 minute | 2024-01-01 to 2024-03-22 | $3,500 | 2.29 | -$670 | 48 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 96; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 96, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 96 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 261 | -$69,190 | -0.47 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 44-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.0375`, `TrailingStopFraction=0.0175`, `WilliamsPeriod=14`, `WilliamsLevel=-47.999999999948`, `UpVolumeThreshold=24600`, `VolumeBarsAgo=1`.
- **To know before running it:** Apply the shared Q3 template to the comparison and study runs. A one-contract entry can repeat up to five times in the same direction. The Q3 template uses Standard fills. The study uses High resolution with one-minute fills. The production queue preserves WilliamsLevel=-47.999999999948 in the parity parameters and at the fixed grid value. The batch validator’s copy of mkqueue emits -47.9999999999 in both places.
- **Comparison with the author's class:** 7,462 identical trades on NQ, 44-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 1, `EntriesPerDirection` 5, `ExitOnSessionCloseSeconds` 1800 in the Analyzer).
- **State:** search finished; the final comparison runs are queued.

### `AutoStrategy92`

*Version:* the author's release.

This long-only strategy reads the close’s position within the 14-bar high-low range and the preceding bar’s up volume. Either signal can enter long, and the strategy configures a percentage profit target and a percentage trailing stop.

- **Entry rule:** On a primary bar update, after the native warm-up, call EnterLong() at market if WilliamsR(14)[0].ApproxCompare(-47.999999999948) == 0 or VolumeUpDown()[1].ApproxCompare(24600) > 0. Equality uses the platform comparison tolerance. The second branch reads the prior bar’s first indicator plot, which contains volume if that bar closed at or above its open and is reset on down bars. The Q3 template evaluates the signal at bar close. The resulting market order can fill on the next available price.
- **Exits:** In State.Configure, SetProfitTarget(CalculationMode.Percent, 0.0375) sets a 3.75% profit-target limit and SetTrailStop(CalculationMode.Percent, 0.0175) sets a 1.75% trailing stop-market order. Managed exits follow entry execution. There is no separate signal exit. Session-close handling is inherited, and the Q3 common template enables it with a lead of 1,800 seconds.
- **Filters and limits:** CurrentBars[0] < BarsRequiredToTrade skips the update, so the threshold bar itself qualifies. The class sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false. It defines no clock filter or position check.
- **Size:** EnterLong() supplies no explicit quantity. Under the Q3 strategy-quantity template each accepted entry trades one contract. The template permits up to five entries in the same direction.
- **Documented set-up:** The Q3 2024 forward-test sheet lists AutoStrategy92 on NQ 09-24 at 14, 20 and 4 minutes and at 100 and 900 ticks. The class column identifies AutoStrategy92 even though the display labels use a different strategy number. The parameter cells for those five rows are blank. The portfolio uses one contract per entry and permits up to five same-direction entries. The June 30 common template evaluates at bar close, requires one bar before trading, and enables the session-close exit with a lead of 1,800 seconds. The class rows specify no clock window or parameter overrides. The template uses instrument trading hours with Break at EOD enabled and Standard historical fills.
- **Needs:** Built-in WilliamsR and VolumeUpDown use the primary bars. Both are also added to the chart. The 14-minute setup needs only primary minute bars. The two tick-chart deployments need tick data to build their primary bars.
- **Limits:** The Q3 Analyzer properties come from the portfolio-wide example. The class sheet gives no individual native overrides. The source does not set Calculate or specify a custom session.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy92.cs:29-55`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy92.cs:58-69`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@VolumeUpDown.cs:43-45`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@VolumeUpDown.cs:57-84`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Indicators/@WilliamsR.cs:51-63`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-5`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:109-109`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:118-130`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:139-139`, `strategies/strategy-75.md:19-21`, `strategies/strategy-75.md:53-55`, `strategies/strategy-75.md:58-64`, `forwardtest/book.csv:257-257`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:127-131`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-65`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`.

**Files.** [`AutoStrategy92.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy92.cs).

**The author's published back-tests and sheets.**

13 rows of the author's own result sheets and posts name this class (13 forward test), in 5 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ |  |  | $9,540 |  |  | 585 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2023-01-01 to 2024-05-24 | $6,695 |  |  | 212 | `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 326 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (2 of 3).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 261 | -$69,190 | -0.47 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 14-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.0375`, `TrailingStopFraction=0.0175`, `WilliamsPeriod=14`, `WilliamsLevel=-47.999999999948`, `UpVolumeThreshold=24600`, `VolumeBarsAgo=1`.
- **To know before running it:** Apply the shared Q3 template to the comparison and study runs. A one-contract entry can repeat up to five times in the same direction. The Q3 template uses Standard fills. The study uses High resolution with one-minute fills. The production queue preserves WilliamsLevel=-47.999999999948 in the parity parameters and at the fixed grid value. The batch validator’s copy of mkqueue emits -47.9999999999 in both places. The published 100-tick and 900-tick variants need tick data to build their primary bars. The study uses minute bars.
- **Comparison with the author's class:** 3,639 identical trades on NQ, 14-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 1, `EntriesPerDirection` 5, `ExitOnSessionCloseSeconds` 1800 in the Analyzer).
- **State:** search finished; the final comparison runs are queued.
