# Strategy 84: the author's open-source classes

Written 2026-11-30 10:17 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-84.md`](../../strategies/strategy-84.md).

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 37-minute bars; `TimePeriod1=true`, `TimePeriod2=false`, `TimePeriod3=false`, `TimePeriod4=true`, `TimePeriod1Start=17:00`, `TimePeriod1End=22:30`, `TimePeriod2Start=03:10`, `TimePeriod2End=06:59`, `Timeperiod3Start=08:45`, `TimePeriod3End=10:35`, `TimePeriod4Start=12:30`, `TimePeriod4end=15:45`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastPeriod=12`, `SlowPeriod=26`, `SignalPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The Q4 sheet gives clock values without a zone. The study interprets them on the Chicago forward-test server clock.
- **Comparison with the author's class:** 933 identical trades on NQ, 37-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
