# Strategy 84: the author's open-source classes

Written 2026-12-01 03:06 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-84.md`](../../strategies/strategy-84.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy84filter`

*Version:* the author's release.

Strategy 84 buys when the MACD line crosses above its signal average and the intraday time test permits entry. A downward crossover closes the long position regardless of the time test.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy tests the primary bar’s closing-price series. CrossAbove(MACD1.Default, MACD1.Avg, 1) must detect an upward crossover on that bar and TimeFilter must equal TimePeriod1. EnterLong submits a market order for DefaultQuantity with an empty entry name. The MACD line is the 12-bar EMA minus the 26-bar EMA, and its signal line is a 9-bar EMA of that difference.
- **Exits:** CrossBelow(MACD1.Default, MACD1.Avg, 1) on the primary bar close calls ExitLong to submit a market exit for DefaultQuantity with empty signal and from-entry names. This crossover exit is evaluated on every eligible bar close, including outside the entry windows. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The strategy has no window-end exit, stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20. The code ignores other series, clears TimeFilter on each primary close and returns while CurrentBars[0] < 1. TimeFilter becomes true inside the union of the enabled periods, using Times[0][0].TimeOfDay. The starts of periods 1, 2 and 4 are inclusive. The start of period 3 is strict and all ends are exclusive. Each period tests its start and end on the same clock day. TimePeriod1=false, TimePeriod2=false, TimePeriod3=false and TimePeriod4=false by default. The source parses all eight DateTime defaults using invariant culture. TimePeriod1Start and TimePeriod1End parse "07:00" and "08:30", TimePeriod2Start and TimePeriod2End parse "09:00" and "10:45", Timeperiod3Start and TimePeriod3End parse "12:30" and "13:00", and TimePeriod4Start and TimePeriod4end parse "13:30" and "14:00".
- **Size:** EnterLong and ExitLong both pass Convert.ToInt32(DefaultQuantity). EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The source leaves DefaultQuantity to NinjaTrader and has no short-entry or position-sizing calculation.
- **Documented set-up:** In June 2024 the author described choosing four times of day and optimizing their enable switches, with ES at 37 minutes and NQ at 79 minutes in the release table. The ES row enables periods 1 and 4, and the displayed NQ row enables periods 1 and 3. The Q4 2024 ES deployment used 37-minute bars. It enabled period 1 from 17:00 to 22:30 and period 4 from 12:30 to 15:45. It disabled periods 2 and 3, whose stored windows were 03:10 to 06:59 and 08:45 to 10:35. MES used the same bars and switches. The sheet also shows M2K on 37 minutes, QO on 59, MNQ on 86 and RTY on 87. The sheet omits the clock zone. The author separately identifies the virtual forward-test server as Central.
- **Needs:** The download includes NinjaTrader’s MACD indicator. The strategy constructs MACD(Close, 12, 26, 9) on the chart series. It adds no instrument or secondary series and processes bar closes without a tick-data callback.
- **Limits:** The release describes true and false as ordinary switches for each window. The entry condition actually compares TimeFilter with TimePeriod1. When period 1 is enabled, entries require membership in an enabled period. When period 1 is disabled, entries require being outside all enabled periods. With the four default switches off, every bar passes the time test.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-84.md:7-14`, `strategies/strategy-84.md:23-33`, `content/newsletter/2024-06-29-automated-trading-strategy-84-dormancy/index.md:104-114`, `data/ocr/d9faa493e7c40b8b0376249171bd977c0212d8fb4fc10f9635afca9f168759ac.txt:1-9`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:60-65`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:138`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/comments.md:33`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs:25-54`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs:57-79`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs:81-110`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs:112-125`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs:127-195`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Indicators/@MACD.cs:1-4`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Indicators/@MACD.cs:27-37`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Indicators/@MACD.cs:51-68`, `downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Indicators/@MACD.cs:77-101`.

**Files.** [`Strategy84filter.cs`](../../downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Strategies/Strategy84filter.cs), [`@MACD.cs`](../../downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

72 rows of the author's own result sheets and posts name this class (72 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | RTY | 87 minute | 2024-09-19 to 2024-12-19 | $8,560 | 1.31 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 60 |
| forward test | RTY | 87 minute | 2024-09-19 to 2024-12-19 | $8,560 | 1.31 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 60 |
| forward test | RTY | 87 minute | 2024-09-19 to 2024-12-19 | $8,560 | 1.31 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 60 |
| forward test | QO | 59 minute | 2024-09-19 to 2024-12-19 | $6,125 | 1.21 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 61 |
| forward test | QO | 59 minute | 2024-09-19 to 2024-12-19 | $6,125 | 1.21 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 61 |
| forward test | QO | 59 minute | 2024-09-19 to 2024-12-19 | $6,125 | 1.21 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 61 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 18).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 37 | 2019-01-01 to 2026-11-13 | 2,824 | $87,030 | 0.41 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 37-minute bars; `TimePeriod1=true`, `TimePeriod2=false`, `TimePeriod3=false`, `TimePeriod4=true`, `TimePeriod1Start=17:00`, `TimePeriod1End=22:30`, `TimePeriod2Start=03:10`, `TimePeriod2End=06:59`, `Timeperiod3Start=08:45`, `TimePeriod3End=10:35`, `TimePeriod4Start=12:30`, `TimePeriod4end=15:45`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastPeriod=12`, `SlowPeriod=26`, `SignalPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The Q4 sheet gives clock values without a zone. The study interprets them on the Chicago forward-test server clock.
- **Comparison with the author's class:** 933 identical trades on NQ, 37-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.89 against 0.53 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.96 against 0.61). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy84filterOptimized.cs`](../optimized-originals/Strategy84filterOptimized.cs), labeled `Strategy84filterOptimized`; its defaults are the settings for NQ and MNQ on 37-minute bars. ES and MES: 37-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (910 trades), ES (881 trades).
- **Changed from the reference set-up, NQ and MNQ:** `TimePeriod1End` 22:30 → 11/30/2026 22:30:00, `TimePeriod1Start` 17:00 → 11/30/2026 17:00:00, `TimePeriod2End` 06:59 → 11/30/2026 06:59:00, `TimePeriod2Start` 03:10 → 11/30/2026 03:10:00, `TimePeriod3End` 10:35 → 11/30/2026 10:35:00, `TimePeriod4` true → false, `TimePeriod4Start` 12:30 → 11/30/2026 12:30:00, `TimePeriod4end` 15:45 → 11/30/2026 15:45:00, `Timeperiod3Start` 08:45 → 11/30/2026 08:45:00, `EntryCrossLookback` 1 → 4, `ExitCrossLookback` 1 → 2, `SignalPeriod` 9 → 6, `SlowPeriod` 26 → 34.
- **Changed from the reference set-up, ES and MES:** `TimePeriod1End` 22:30 → 11/30/2026 22:30:00, `TimePeriod1Start` 17:00 → 11/30/2026 17:00:00, `TimePeriod2End` 06:59 → 11/30/2026 06:59:00, `TimePeriod2Start` 03:10 → 11/30/2026 03:10:00, `TimePeriod3End` 10:35 → 11/30/2026 10:35:00, `TimePeriod4` true → false, `TimePeriod4Start` 12:30 → 11/30/2026 12:30:00, `TimePeriod4end` 15:45 → 11/30/2026 15:45:00, `Timeperiod3Start` 08:45 → 11/30/2026 08:45:00, `EntryCrossLookback` 1 → 4, `ExitCrossLookback` 1 → 2, `SignalPeriod` 9 → 6, `SlowPeriod` 26 → 34.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 924 | $41 | 0.42 | 0.67 | 1.15 | $53,775 |
| Optimized (delivered) | NQ | 901 | $87 | 0.87 | 1.36 | 1.33 | $30,465 |
| Reference set-up | MNQ | 892 | $4 | 0.35 | 0.64 | 1.12 | $5,527 |
| Optimized (delivered) | MNQ | 860 | $8 | 0.75 | 1.17 | 1.27 | $3,092 |
| Reference set-up | ES | 964 | $11 | 0.22 | 0.82 | 1.07 | $33,042 |
| Optimized (delivered) | ES | 871 | $19 | 0.37 | 1.45 | 1.13 | $46,424 |
| Reference set-up | MES | 609 | $0.3 | 0.05 | 0.55 | 1.02 | $3,150 |
| Optimized (delivered) | MES | 541 | $3 | 0.50 | 1.23 | 1.17 | $2,805 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $41 → $87 (Sharpe 0.42 → 0.87, since 2024 0.67 → 1.36); MNQ $4 → $8 (Sharpe 0.35 → 0.75, since 2024 0.64 → 1.17); ES $11 → $19 (Sharpe 0.22 → 0.37, since 2024 0.82 → 1.45); MES $0.3 → $3 (Sharpe 0.05 → 0.50, since 2024 0.55 → 1.23).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $87 → $72; MNQ $8 → $6; ES $19 → $7; MES $3 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 190%; MNQ 216%; ES 429%; MES 337%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $3,555, 2020 $6,110, 2021 $19,365, 2022 $1,745, 2023 $15,460, 2024 $50,055, 2025 $49,230, 2026 $31,725; ES 2019 −$1,378, 2020 −$595, 2021 −$12,597, 2022 −$16,638, 2023 $1,271, 2024 $25,285, 2025 $21,208, 2026 $23,108.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 35: 1.01, 36: 1.11, **37: 1.16**, 38: 0.93, 39: 1.06 (mean 1.05; the five side by side 1.14, mean correlation of their daily results 0.82; 0% of their entries and 14% of their exits fall on the same time and side as one on another of the five charts); ES 35: 0.64, 36: 0.56, **37: 0.76**, 38: 0.25, 39: 0.31 (mean 0.51; the five side by side 0.54, mean correlation of their daily results 0.81; 0% of their entries and 11% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $633,197, $163 a day); two thirds up to 9 ($2,853,444, $536 a day); most net result a day at 24 contracts ($7,626,949, $802 a day); participation limit: not met even by one contract (98.8% of the entries and 71.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $65,015, $14 a day); two thirds up to 11 ($357,977, $58 a day); most net result a day at 31 contracts ($1,010,641, $89 a day); participation limit: not met even by one contract (77.2% of the entries and 48.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $168,228, $19 a day); two thirds up to 5 ($841,639, $66 a day); most net result a day at 10 contracts ($1,684,179, $85 a day); participation limit: not met even by one contract (69.7% of the entries and 26.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $37,997, $5 a day); two thirds up to 6 ($114,023, $12 a day); most net result a day at 14 contracts ($266,187, $17 a day); participation limit: not met even by one contract (79.7% of the entries and 41.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 9.7% late there; 76% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 4 ($306 a day, Sharpe 0.82), two thirds up to 4 ($306 a day, Sharpe 0.82); ES: at least nine tenths of the executed exits on time up to 15 contracts (the largest size of the tested ladder that still does; 6.2% late there; 94% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 4 ($74 a day, Sharpe 0.35), two thirds up to 10 ($136 a day, Sharpe 0.26).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.89 against 0.53 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.96 and 0.61): on NQ 0.91 over the whole history and 1.41 for 2024-26 (reference set-up: 0.60 and 0.63), on ES 0.18 and 1.33 (0.33 and 0.88), on MNQ 0.73 and 1.15 (0.44 and 0.61), on MES 0.37 and 1.08 (0.13 and 0.59). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$31,208 together and 2023 to 2026 net $70,872. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,171 together and 2024 to 2026 net $5,956. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.55 on NQ and 0.37 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.03 and 0.29 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EntryCrossLookback` 4 (the largest value tested).
- Candidate `s1` scored 0.85. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.87. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.89. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.71 (the study's final choice, `s2`, on the same days 1.03, the reference set-up 0.58); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.55 (the study's final choice, `s2`, on the same days 1.03, the reference set-up 0.58); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.22 (the study's final choice, `s2`, on the same days 0.29, the reference set-up 0.44); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.37 (the study's final choice, `s2`, on the same days 0.29, the reference set-up 0.44). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.53) | $41 (0.42 / 0.67; $53,775; 0.62) | $4 (0.35 / 0.64; $5,527; 0.52) | $11 (0.22 / 0.82; $33,042; 0.60) | $0.3 (0.05 / 0.55; $3,150; 0.36) |
| `s1` (0.85) | $51 (0.58 / 1.12; $58,385; 0.91) | $4 (0.50 / 1.03; $6,013; 0.76) | **$22 (0.48 / 1.52; $44,033; 0.92)** | $3 (0.47 / 1.29; $3,048; 0.83) |
| `s1b` (0.87) | $97 (0.67 / 1.22; $71,780; 0.97) | $9 (0.64 / 1.17; $7,419; 0.92) | $38 (0.47 / 0.96; $37,572; 0.77) | $5 (0.56 / 1.00; $3,523; 0.81) |
| `s2` (0.89), delivered | $87 (0.87 / 1.36; $30,465; 1.16) | $8 (0.75 / 1.17; $3,092; 0.94) | $19 (0.37 / 1.45; $46,424; 0.76) | $3 (0.50 / 1.23; $2,805; 0.72) |

- Candidate `s1`, what differs from the delivered settings: `EntryCrossLookback` 4 → 2 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `TimePeriod2` false → true, `TimePeriod3` false → true, `EntryCrossLookback` 4 → 2, `ExitCrossLookback` 2 → 1, `FastPeriod` 12 → 16, `SignalPeriod` 6 → 12, bar period (minutes) 37 → 47 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5184 sets per market.

First-grid choice: EntryCrossLookback=2, ExitCrossLookback=2, FastPeriod=12, SignalPeriod=6, SlowPeriod=34, TimePeriod1=True, TimePeriod2=False, TimePeriod3=False, TimePeriod4=False, BarMinutes=37 (NQ); EntryCrossLookback=2, ExitCrossLookback=2, FastPeriod=12, SignalPeriod=6, SlowPeriod=34, TimePeriod1=True, TimePeriod2=False, TimePeriod3=False, TimePeriod4=False, BarMinutes=37 (ES).
Bars: [27, 37, 47] -> [27, 32, 37, 42, 47] (refined: half-gaps (neighbours and midpoints)).

- EntryCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- ExitCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- FastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- SignalPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- SlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 1215.

</details>

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 9, 10, 11, 12; corrected or answered since: 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 5,184/1,215 settings, second-grid walk-forward scored 0.55/0.37 and its winning neighbors ranged from 0.52 to 1.01. NQ was profitable in all eight years, ES in four. The best 5% supplied 190%/429%. Double costs leave $72/$7. The evidence is stronger on NQ.
