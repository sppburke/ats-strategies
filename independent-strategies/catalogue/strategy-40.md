# Strategy 40: the author's open-source classes

Written 2026-11-30 23:55 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-40.md`](../../strategies/strategy-40.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 40 | NQ | Core | live | 50 | 235 | 52.8 | 1.13 | $22,115 | $442 | -$32,780 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 30). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy40`

*Version:* the author's release.

Strategy 40 buys a downward MACD crossover when the signal line is above its upper threshold and sells short an upward crossover when the signal line is below its lower threshold. A cross of the MACD line through a separate level exits each side.

- **Entry rule:** At each primary bar close, calculate MACD(Close, 12, 26, 9). If the current signal line MACD1.Avg[0] is strictly below MACDMinimum and the MACD line crosses above that signal line within one bar, submit a short market order. If MACD1.Avg[0] is strictly above MACDMaximum and the MACD line crosses below the signal line within one bar, submit a long market order. The defaults are MACDMaximum=12 and MACDMinimum=-18.
- **Exits:** On the primary bar close, submit ExitShort when the MACD line crosses below ShortMACDexit and ExitLong when it crosses above LongMACDexit. Both checks use a one-bar lookback and submit market orders. The defaults are LongMACDexit=2, ShortMACDexit=-2 and IsExitOnSessionCloseStrategy=false. The four independent checks run in the order short entry, short exit, long entry and long exit. The source defines no price stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1 and BarsRequiredToTrade=20. The update returns when BarsInProgress != 0 or CurrentBars[0] < 1. There are no weekday, clock or P&L filters.
- **Size:** Every entry and exit passes Convert.ToInt32(DefaultQuantity). The platform supplies the quantity. The class has no separate quantity input or sizing formula.
- **Documented set-up:** The January 2022 source specifies NQ 36-range bars with MACDMaximum=12, MACDMinimum=-18, LongMACDexit=2 and ShortMACDexit=-2, High order-fill resolution and session-close exit disabled. The master sheet ending December 1, 2022 gives ES 10-minute bars with those thresholds and a 17:00 Eastern (16:00 Central) autoclose. The August 2, 2023 update lists ES 13-minute bars and SI 1-minute bars. The Q3 2023 sheet lists ES and MES 14-minute bars with the original four thresholds. The Q1 2024 sheet covers December 22, 2022 through December 22, 2023 and lists three NQ 84-minute variants. In the same parameter order they are 42/-44/39/1, 42/-44/40/-2 and 42/-43/20/1. Those rows specify no clock window.
- **Needs:** The source uses NinjaTrader's MACD on the primary Close and adds no data series. It requests OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 for historical fills.
- **Limits:** The original MACD crossover directions are intentional. The August 2024 retrospective describes the original rule and a later strategy that reverses it. The archived NQ forward-test listing does not identify the source class or parameter values used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs:26-72`, `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs:76-108`, `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs:112-135`, `content/strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md:103-129`, `strategies/strategy-40.md:24-41`, `strategies/strategy-40.md:43-49`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:72-73`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:34-36`, `content/newsletter/2024-08-08-is-this-the-one/index.md:93-119`, `content/newsletter/2024-08-08-is-this-the-one/index.md:127-169`, `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Indicators/@MACD.cs:77-100`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:73-73`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:165-168`.

**Files.** [`Strategy40.cs`](../../downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

37 rows of the author's own result sheets and posts name this class (22 forward test, 15 backtest), in 15 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 84 minute | 2022-12-22 to 2023-12-22 | $69,225 | 5.65 | -$11,230 | 13 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 34; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 34 |
| backtest | ES | 14 minute | 2022-09-08 to 2023-09-08 | $22,012 | 9.89 | -$2,162 | 23 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MES | 14 minute | 2022-09-08 to 2023-09-08 | $2,174 | 9.59 | -$215 | 23 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 13 minute | 2022-07-01 to 2023-07-01 | $30,013 | 8.00 | -$2,625 | 29 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | SI | 1 minute | 2022-07-01 to 2023-07-01 | $19,775 | 7.76 | -$1,625 | 23 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 10 minute | 2021-12-01 to 2022-12-01 | $27,912 | 1.81 | -$13,700 | 56 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:73` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 22).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 84 | 2019-01-01 to 2026-11-13 | 91 | $9,900 | 0.04 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 10-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Needs tick data: reproducing the source's High/1-tick fill setting requires Last ticks. The entries and exits evaluate primary minute-bar closes. The ranked ES recipe uses the CME US Index Futures ETH session close at 16:00 Central. Apply IsExitOnSessionCloseStrategy=true in the Analyzer.
- **Comparison with the author's class:** 3,178 identical trades on NQ, 10-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` True in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.27 against 0.14 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 1.28 against 0.12). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy40Optimized.cs`](../optimized-originals/Strategy40Optimized.cs), labeled `Strategy40Optimized`; its defaults are the settings for NQ and MNQ on 2-minute bars. ES and MES: 2-minute bars, and set `MACDMaximum=8`, `MACDMinimum=-18`, `LongMACDexit=10`, `ShortMACDexit=2`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MACDMaximum`, `MACDMinimum`, `LongMACDexit`, `ShortMACDexit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (394 trades), ES (566 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MACDMinimum` -18 → -90, `ShortMACDexit` -2 → 12, `LongMACDexit` 2 → 50, `MACDMaximum` 12 → 42, `MacdSignalPeriod` 9 → 11, bar period (minutes) 10 → 2.
- **Changed from the reference set-up, ES and MES:** `ShortMACDexit` -2 → 2, `LongMACDexit` 2 → 10, `MACDMaximum` 12 → 8, `MacdSignalPeriod` 9 → 11, bar period (minutes) 10 → 2.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 3,165 | −$47 | −0.22 | −0.61 | 0.95 | $172,805 |
| Optimized (delivered) | NQ | 219 | $92 | 0.95 | 1.36 | 1.91 | $36,505 |
| Reference set-up | MNQ | 3,131 | −$6 | −0.26 | −0.68 | 0.95 | $19,168 |
| Optimized (delivered) | MNQ | 217 | $10 | 0.95 | 1.31 | 1.91 | $3,725 |
| Reference set-up | ES | 242 | $19 | 0.29 | 0.88 | 1.23 | $49,348 |
| Optimized (delivered) | ES | 308 | $50 | 0.77 | 1.63 | 1.60 | $31,423 |
| Reference set-up | MES | 190 | $5 | 0.62 | 0.85 | 1.53 | $2,144 |
| Optimized (delivered) | MES | 240 | $6 | 0.86 | 1.55 | 1.58 | $3,227 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$47 → $92 (Sharpe −0.22 → 0.95, since 2024 −0.61 → 1.36); MNQ −$6 → $10 (Sharpe −0.26 → 0.95, since 2024 −0.68 → 1.31); ES $19 → $50 (Sharpe 0.29 → 0.77, since 2024 0.88 → 1.63); MES $5 → $6 (Sharpe 0.62 → 0.86, since 2024 0.85 → 1.55).
- **With the costs doubled** (net result a day at one contract): NQ $92 → $89; MNQ $10 → $9; ES $50 → $46; MES $6 → $5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 60%; MNQ 63%; ES 90%; MES 87%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $235, 2020 −$1,715, 2021 $1,560, 2022 $36,050, 2023 $4,060, 2024 $20,530, 2025 $43,545, 2026 $83,255; ES 2019 $387, 2020 $11,206, 2021 $3,851, 2022 −$14,597, 2023 $4,833, 2024 $9,439, 2025 $51,456, 2026 $35,331.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 1: 1.13, **2: 1.29**, 3: 1.19, 4: 1.05 (mean 1.16; the five side by side 1.35, mean correlation of their daily results 0.63; 0% of their entries and 66% of their exits fall on the same time and side as one on another of the five charts); ES 1: 0.50, **2: 1.26**, 3: 0.82, 4: 0.63 (mean 0.80; the five side by side 0.96, mean correlation of their daily results 0.62; 0% of their entries and 62% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $2,425,601, $659 a day); two thirds up to 52 ($15,315,873, $3,064 a day); most net result a day at 148 contracts ($42,609,359, $4,797 a day); participation limit: not met even by one contract (25.6% of the entries and 36.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $444,041, $120 a day); two thirds up to 97 ($2,983,170, $594 a day); the net result a day still grows at 150 contracts, the largest size searched ($4,566,396, $777 a day); participation limit: not met even by one contract (5.1% of the entries and 21.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $1,833,693, $403 a day); two thirds up to 61 ($12,062,966, $1,951 a day); the net result a day still grows at 150 contracts, the largest size searched ($29,038,511, $3,029 a day); participation limit: up to 1 contract (5.2% of the entries and 1.3% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $155,146, $38 a day); two thirds up to 40 ($851,402, $155 a day); most net result a day at 106 contracts ($2,173,589, $233 a day); participation limit: up to 1 contract (6.2% of the entries and 7.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the largest size of the tested ladder that still does; 6.4% late there); 90% of the one-contract Sharpe ratio up to 10 ($810 a day, Sharpe 0.87), two thirds up to 10 ($810 a day, Sharpe 0.87); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 3.6% late there); 90% of the one-contract Sharpe ratio up to 40 ($1,570 a day, Sharpe 0.65), two thirds up to 50 ($1,921 a day, Sharpe 0.64).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.27 against 0.14 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.28 and 0.12): on NQ 1.04 over the whole history and 1.54 for 2024-26 (reference set-up: −0.18 and −0.48), on ES 0.83 and 1.70 (0.25 and 0.89), on MNQ 1.05 and 1.50 (−0.18 and −0.58), on MES 0.89 and 1.61 (0.53 and 0.85). **It runs on 2-minute bars, where the reference set-up runs on 10-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 5 times less clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock, and its trade list differs from the reference set-up's; the "Changed from the reference set-up" lines above list the bar period with the other settings. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$1,377 together and 2024 to 2026 net $9,201. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.85 on NQ and 0.33 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.26 and 0.99 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `LongMACDexit` 50 (the largest value tested).
- Candidate `s1` scored 0.83. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.88. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.27. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 1.06 (the study's final choice, `s2`, on the same days 1.26, the reference set-up −0.22); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.85 (the study's final choice, `s2`, on the same days 1.26, the reference set-up −0.22); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.34 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.37); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.37). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.14) | −$47 (−0.22 / −0.61; $172,805; −0.33) | −$6 (−0.26 / −0.68; $19,168; −0.38) | $19 (0.29 / 0.88; $49,348; 0.57) | $5 (0.62 / 0.85; $2,144; 0.69) |
| `s1` (0.83) | $85 (0.85 / 1.38; $35,875; 1.05) | $9 (0.87 / 1.36; $3,607; 1.05) | $27 (0.45 / 1.10; $43,613; 0.64) | $4 (0.57 / 0.99; $3,224; 0.59) |
| `s1b` (0.88) | $86 (0.82 / 1.51; $31,640; 1.01) | $10 (0.87 / 1.52; $2,932; 1.05) | $25 (0.40 / 1.02; $39,714; 0.71) | $5 (0.67 / 0.90; $2,129; 0.73) |
| `s2` (1.27), delivered | $92 (0.95 / 1.36; $36,505; 1.29) | $10 (0.95 / 1.31; $3,725; 1.28) | $50 (0.77 / 1.63; $31,423; 1.26) | $6 (0.86 / 1.55; $3,227; 1.25) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `LongMACDexit` 50 → 30, `MacdSignalPeriod` 11 → 9, bar period (minutes) 2 → 6; ES and MES: `LongMACDexit` 10 → 6, `MacdSignalPeriod` 11 → 9, bar period (minutes) 2 → 6.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ShortMACDexit` 12 → 1, `LongMACDexit` 50 → 30, `MacdSignalPeriod` 11 → 6, bar period (minutes) 2 → 6; ES and MES: `ShortMACDexit` 2 → 0, `LongMACDexit` 10 → 6, `MacdSignalPeriod` 11 → 6, bar period (minutes) 2 → 6.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1536 sets per market.

First-grid choice: LongMACDexit=30, MACDMaximum=42, MACDMinimum=-90, MacdFastPeriod=12, MacdSignalPeriod=9, MacdSlowPeriod=26, ShortMACDexit=12, BarMinutes=6 (NQ); LongMACDexit=6, MACDMaximum=8, MACDMinimum=-18, MacdFastPeriod=12, MacdSignalPeriod=9, MacdSlowPeriod=26, ShortMACDexit=2, BarMinutes=6 (ES).
Bars: [6, 10, 14] -> [2, 4, 6, 10] (lower edge, beyond it).

- LongMACDexit: NQ [30, 40, 50], ES [6, 8, 10] (upper edge, beyond it)
- MACDMaximum: NQ [22, 32, 42], ES [4, 6, 8] (lower edge, beyond it)
- MACDMinimum: NQ [-90], ES [-18] (kept: the two markets' lists came out of different length)
- MacdFastPeriod: NQ [12, 15, 18], ES [12, 15, 18] (upper edge, beyond it)
- MacdSignalPeriod: NQ [9, 11, 13], ES [9, 11, 13] (upper edge, beyond it)
- MacdSlowPeriod: NQ [14, 20, 26], ES [14, 20, 26] (lower edge, beyond it)
- ShortMACDexit: NQ [12], ES [2] (refined: half-gaps (dropped: grid cap))

Sets per market per bar period: 243; per market: 972.

Extension (2026-11-30 14:55 Central, after the study of the runs above and before any run of the extension): the choice sits on the shortest bar period of both grids (2 minutes), so the bar periods [1] are added with the same sets; the study and the choice are made again on the whole second grid (5 bar periods, 1215 sets per market).

</details>

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 5, 7, 8, 9, 10, 13; corrected or answered since: 1, 5, 7, 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,536/972 settings, first-grid walk-forward scored 0.59/−0.16. The delivered candidate’s nine immediate neighbors ranged from 0.12 to 0.94. NQ made $173,185 of its $175,535 in 2025–26. Double costs leave $81/$18. The ES evidence depends particularly on resolving the session exit.


### `Strategy40rev`

*Version:* reversed version.

Strategy 40_rev buys an upward MACD crossover from a low signal-line reading and sells short on a downward crossover from a high reading. Separate MACD levels determine when to close each side.

- **Entry rule:** At each primary bar close, MACD(Close, 12, 26, 9) supplies its main line and its signal line (Avg). A current Avg[0] strictly below MACDMinimum=-18 and a CrossAbove of the main line over Avg in the last bar trigger a market buy. A current Avg[0] strictly above MACDMaximum=12 and a CrossBelow of the main line under Avg in the last bar trigger a market short entry. Neither entry checks the current position.
- **Exits:** A one-bar CrossBelow of the main MACD line through ShortMACDexit=-2 submits ExitLong at market. A one-bar CrossAbove through LongMACDexit=2 submits ExitShort at market. The four conditions run independently in long-entry, long-exit, short-entry, short-exit order. IsExitOnSessionCloseStrategy=false allows positions to carry across sessions. There is no price stop, target or time exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The update returns when BarsInProgress is nonzero or CurrentBars[0] is less than 1. Both directions are active. The code has no clock, weekday or profit-and-loss filter.
- **Size:** Each entry and explicit exit requests Convert.ToInt32(DefaultQuantity). The strategy source leaves the platform’s default quantity in control.
- **Documented set-up:** The August 8, 2024 release describes an 84-minute chart with entry thresholds -43 and 42, a long exit below 20 and a short exit above 1. The Q4 2024 workbook republished on March 20, 2025 lists 46-minute NQ and ES data series with values of 42, -43, 20 and 1 for MACDMaximum, MACDMinimum, LongMACDexit and ShortMACDexit, respectively. With those settings, a downward cross of 1 exits longs and an upward cross of 20 exits shorts. The workbook supplies no intraday trading window.
- **Needs:** NinjaTrader MACD uses the primary close and plots its main line, signal line and histogram. The strategy adds no data series. OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 request one-tick historical fill data.
- **Limits:** The August release’s opening reverse-rule example uses 12 for the long entry gate, -18 for the short entry gate, 2 for the long exit and -2 for the short exit. The source defaults use -18, 12, -2 and 2 for those roles. The release’s subsequent 84-minute example specifies a long exit below 20 and a short exit above 1. The Q4 workbook assigns 20 to LongMACDexit, which closes shorts, and 1 to ShortMACDexit, which closes longs. Its NQ variation label and quantity-chart label imply 84-minute bars, while the NQ row’s data-series field says 46 minutes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs:25-61`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs:63-110`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs:112-139`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs:31-58`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs:63-69`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs:77-117`, `content/newsletter/2024-08-08-is-this-the-one/index.md:1-5`, `content/newsletter/2024-08-08-is-this-the-one/index.md:49-63`, `content/newsletter/2024-08-08-is-this-the-one/index.md:129-147`, `content/newsletter/2024-08-08-is-this-the-one/index.md:149-169`, `content/newsletter/2024-08-08-is-this-the-one/index.md:207-211`, `strategies/strategy-40.md:35-49`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:2-4`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:36-36`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/01-q4-forward-test-csv.csv:1-2`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/01-q4-forward-test-csv.csv:27-29`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/02-q4-qty-bar-graph.csv:50-50`.

**Files.** [`Strategy40rev.cs`](../../downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs), [`@MACD.cs`](../../downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

45 rows of the author's own result sheets and posts name this class (45 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | MNQ | 84 minute | 2024-09-19 to 2024-12-19 | $934 | 1.64 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 28 |
| forward test | MNQ | 84 minute | 2024-09-19 to 2024-12-19 | $934 | 1.64 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 28 |
| forward test | MNQ | 84 minute | 2024-09-19 to 2024-12-19 | $934 | 1.64 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 28 |
| forward test | RTY | 12 minute | 2024-09-19 to 2024-12-19 | $0 | 0.00 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 26 |
| forward test | ES | 46 minute | 2024-09-19 to 2024-12-19 | $0 | 0.00 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 29 |
| forward test | 6E | 46 minute | 2024-09-19 to 2024-12-19 | $0 | 0.00 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 30 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 84 | 2019-01-01 to 2026-11-13 | 91 | -$11,720 | -0.04 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 46-minute bars; `MACDMaximum=42`, `MACDMinimum=-43`, `LongMACDexit=20`, `ShortMACDexit=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Needs tick data: reproducing the source's High/1-tick fill setting requires Last ticks. The entries and exits evaluate primary minute-bar closes.
- **Comparison with the author's class:** 576 identical trades on NQ, 46-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.85 against 0.32 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.83 against 0.32). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy40revOptimized.cs`](../optimized-originals/Strategy40revOptimized.cs), labeled `Strategy40revOptimized`; its defaults are the settings for NQ and MNQ on 78-minute bars. ES and MES: 78-minute bars, and set `MACDMaximum=11`, `MACDMinimum=-6`, `LongMACDexit=6`, `ShortMACDexit=1`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MACDMaximum`, `MACDMinimum`, `LongMACDexit`, `ShortMACDexit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (525 trades), ES (600 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LongMACDexit` 20 → 30, `MACDMaximum` 42 → 60, `MACDMinimum` -43 → -29, `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 6, `MacdSlowPeriod` 26 → 18, `ShortMACDexit` 1 → 6, bar period (minutes) 46 → 78.
- **Changed from the reference set-up, ES and MES:** `LongMACDexit` 20 → 6, `MACDMaximum` 42 → 11, `MACDMinimum` -43 → -6, `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 6, `MacdSlowPeriod` 26 → 18, bar period (minutes) 46 → 78.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 575 | $25 | 0.11 | −0.02 | 1.03 | $117,715 |
| Optimized (delivered) | NQ | 525 | $174 | 0.71 | 0.75 | 1.18 | $81,780 |
| Reference set-up | MNQ | 566 | $2 | 0.08 | −0.05 | 1.02 | $11,836 |
| Optimized (delivered) | MNQ | 520 | $18 | 0.70 | 0.73 | 1.17 | $8,616 |
| Reference set-up | ES | 11 | $21 | 0.40 | 0.76 | 1.87 | $11,713 |
| Optimized (delivered) | ES | 597 | $94 | 0.72 | 0.79 | 1.18 | $36,426 |
| Reference set-up | MES | 9 | $3 | 0.46 | 0.76 | 1.95 | $681 |
| Optimized (delivered) | MES | 433 | $11 | 0.77 | 0.82 | 1.17 | $3,114 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $25 → $174 (Sharpe 0.11 → 0.71, since 2024 −0.02 → 0.75); MNQ $2 → $18 (Sharpe 0.08 → 0.70, since 2024 −0.05 → 0.73); ES $21 → $94 (Sharpe 0.40 → 0.72, since 2024 0.76 → 0.79); MES $3 → $11 (Sharpe 0.46 → 0.77, since 2024 0.76 → 0.82).
- **With the costs doubled** (net result a day at one contract): NQ $174 → $166; MNQ $18 → $16; ES $94 → $86; MES $11 → $10.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 119%; MNQ 119%; ES 124%; MES 126%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $15,630, 2020 $33,320, 2021 $59,192, 2022 −$1,622, 2023 $63,215, 2024 $26,962, 2025 $106,165, 2026 $50,802; ES 2019 $3,212, 2020 $17,088, 2021 $28,026, 2022 $12,192, 2023 $39,344, 2024 $10,772, 2025 $20,543, 2026 $60,006.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $6,965,367, $1,409 a day); two thirds up to 59 ($45,702,635, $6,866 a day); the net result a day still grows at 150 contracts, the largest size searched ($116,331,347, $11,570 a day); participation limit: not met even by one contract (68.0% of the entries and 47.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $1,109,531, $222 a day); two thirds up to 105 ($8,329,453, $1,234 a day); the net result a day still grows at 150 contracts, the largest size searched ($11,903,453, $1,574 a day); participation limit: not met even by one contract (43.5% of the entries and 29.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 13 contracts (capital about $5,352,429, $1,101 a day); two thirds up to 95 ($39,144,986, $5,970 a day); the net result a day still grows at 150 contracts, the largest size searched ($61,834,732, $8,093 a day); participation limit: not met even by one contract (37.7% of the entries and 28.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $418,175, $92 a day); two thirds up to 66 ($3,068,580, $497 a day); the net result a day still grows at 150 contracts, the largest size searched ($6,979,280, $805 a day); participation limit: not met even by one contract (51.5% of the entries and 37.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 8.6% late there); 90% of the one-contract Sharpe ratio up to 4 ($632 a day, Sharpe 0.70), two thirds up to 4 ($632 a day, Sharpe 0.70); ES: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 1.4% late there); 90% of the one-contract Sharpe ratio up to 8 ($746 a day, Sharpe 0.73), two thirds up to 8 ($746 a day, Sharpe 0.73).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.85 against 0.32 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.83 and 0.32): on NQ 0.87 over the whole history and 0.80 for 2024-26 (reference set-up: 0.15 and −0.11), on ES 0.77 and 0.89 (0.38 and 0.86), on MNQ 0.83 and 0.79 (0.12 and −0.13), on MES 0.91 and 0.92 (0.45 and 0.85). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.29 on NQ and 0.47 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.01 and 1.02 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `LongMACDexit` 30 (the largest value tested); `MACDMaximum` 60 (the largest value tested); `MacdFastPeriod` 8 (the smallest value tested); `MacdSignalPeriod` 6 (the smallest value tested); `MacdSlowPeriod` 18 (the smallest value tested); `ShortMACDexit` 6 (the largest value tested); `BarMinutes` 78 (the largest value tested).
- Candidate `s1` (delivered) scored 0.85. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.74. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.53 (the study's final choice, `s1`, on the same days 1.01, the reference set-up 0.06); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.29 (the study's final choice, `s1`, on the same days 1.01, the reference set-up 0.06); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the study's final choice, `s1`, on the same days 1.02, the reference set-up 0.41); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.47 (the study's final choice, `s1`, on the same days 1.02, the reference set-up 0.41). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.32) | $25 (0.11 / −0.02; $117,715; 0.02) | $2 (0.08 / −0.05; $11,836; −0.01) | $21 (0.40 / 0.76; $11,713; 0.62) | $3 (0.46 / 0.76; $681; 0.65) |
| `s1` (0.85), delivered | $174 (0.71 / 0.75; $81,780; 0.83) | $18 (0.70 / 0.73; $8,616; 0.81) | $94 (0.72 / 0.79; $36,426; 0.83) | $11 (0.77 / 0.82; $3,114; 0.91) |
| `s1b` (0.74) | $167 (0.66 / 0.52; $89,915; 0.61) | $17 (0.65 / 0.51; $9,198; 0.58) | $74 (0.55 / 0.76; $50,624; 0.79) | $11 (0.73 / 0.79; $4,481; 1.00) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `LongMACDexit` 30 → 20, `MacdFastPeriod` 8 → 12, `MacdSignalPeriod` 6 → 12, `MacdSlowPeriod` 18 → 34, bar period (minutes) 78 → 62; ES and MES: `LongMACDexit` 6 → 4, `MacdFastPeriod` 8 → 12, `MacdSignalPeriod` 6 → 12, `MacdSlowPeriod` 18 → 34, bar period (minutes) 78 → 62.
