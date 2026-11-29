# Strategy 3: the author's open-source classes

Written 2026-11-29 14:10 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-3.md`](../../strategies/strategy-3.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 3 C | NQ | Core | live | 68 | 363 | 37.5 | 1.33 | $92,135 | $1,355 | -$23,525 |
| Strategy 3 D | NQ | Core | armed | 113 | 183 | 44.8 | 1.42 | $90,770 | $803 | -$49,140 |
| Strategy 3 A | NQ | Core | live | 114 | 387 | 37.2 | 1.06 | $22,710 | $199 | -$50,540 |
| Strategy 3 B | ZN | Core | live | 114 | 320 | 28.8 | 0.56 | -$10,844 | -$95 | -$11,281 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 5, 6, 28, 197). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:64-76`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:84-88`, `strategies/strategy-3.md:39-42`, `strategies/strategy-3.md:89-96`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs:26-55`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs:57-87`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:1-4`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:28-38`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:55-61`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs:64-82`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:113-115`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:10-10`, `content/ats-research/2025-06-01-using-information-theory-to-determine/index.md:113-119`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:4-5`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:26-38`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:165-171`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-13`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:251-257`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:276-288`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:497-501`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:18-25`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 32-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **State:** search finished; the final comparison runs are queued.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-73`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-38`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:60-60`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:111-111`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-3.md:49-49`, `strategies/strategy-3.md:67-67`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:1-8`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:11-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:26-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:34-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:59-83`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:85-116`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs:118-144`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:42-42`, `forwardtest/strategy/strategy-3-d.md:20-22`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 88-minute bars; `EnableTimeFilter=true`, `StartTime=61500`, `EndTime=103000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** requires US Central platform time. prints an instrument warning on ES, MES and MNQ and continues trading.
- **State:** installed; the trade-list comparison with the author's class is queued.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-67`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-38`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:60-60`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `strategies/strategy-3.md:49-49`, `strategies/strategy-3.md:66-66`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:41-41`, `forwardtest/strategy/strategy-3-c.md:20-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:1-8`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:13-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:26-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:59-73`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:75-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:93-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_C_Enhanced.cs:118-142`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 32-minute bars; `EnableTimeFilter=true`, `StartTime=10000`, `EndTime=54500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** The source prints a warning on instruments other than NQ and continues trading. The session gate uses the platform clock in US Central time.
- **State:** identical to the author's class at the reference set-up; the search is running.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-71`, `strategies/strategy-3.md:27-32`, `strategies/strategy-3.md:49-49`, `strategies/strategy-3.md:64-64`, `forwardtest/book.csv:28-28`, `strategies/strategy-3.md:93-96`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:42-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-6`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:1-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:26-72`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:75-116`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs:118-144`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 59-minute bars; `EnableTimeFilter=true`, `StartTime=14500`, `EndTime=44500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** Use a US Central platform clock for the published trading window. Applying the strategy to a primary instrument other than NQ prints a warning and continues.
- **State:** installed; the trade-list comparison with the author's class is queued.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-76`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:44-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-97`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `strategies/strategy-3.md:49-50`, `strategies/strategy-3.md:64-66`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:22-22`, `forwardtest/members.md:1385-1385`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:13-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:26-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:59-83`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:85-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_B_Enhanced.cs:118-142`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ZN 59-minute bars; `EnableTimeFilter=true`, `StartTime=54500`, `EndTime=94500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`.
- **To know before running it:** documented on ZN. The source prints an instrument warning on NQ, ES and their micros and continues processing bars.
- **State:** installed; the trade-list comparison with the author's class is queued.
