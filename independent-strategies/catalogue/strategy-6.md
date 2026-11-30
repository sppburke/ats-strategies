# Strategy 6: the author's open-source classes

Written 2026-11-30 11:56 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-6.md`](../../strategies/strategy-6.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 6 B | NQ | Core | live | 114 | 442 | 13.6 | 0.94 | -$11,035 | -$97 | -$38,485 |
| Strategy 6 A | NQ | Core | armed | 114 | 315 | 9.8 | 0.75 | -$42,905 | -$376 | -$48,820 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 198, 239). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy6_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

The strategy checks where Polarized Fractal Efficiency (PFE) falls within its recent range and uses a second stochastic on price to confirm direction. A Central-time window controls entry, and a currency stop protects the position.

- **Entry rule:** On a primary bar close inside the window, the first condition reads DoubleStochasticsinput(PFE(Close, 14, 10), 10)[0]. A value >= DStop with IsRising(DoubleStochastics(Close, 10).K) == true and Direction != TradeDir.Short submits EnterLong(Quantity, ""). Independently, a value <= Dsbottom with the same IsRising test == false and Direction != TradeDir.Long submits EnterShort(Quantity, ""). These are market entries. Price K must rise from the previous bar for a long. Equal or lower K qualifies for a short.
- **Exits:** SetStopLoss(CalculationMode.Currency, StopLossAmount) installs a currency stop with StopLossAmount=500. With FlattenAtWindowEnd=true, an outside-window primary bar close submits ExitLong() or ExitShort() for the held side and returns. An allowed opposite market entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class defines no profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns if BarsInProgress != 0 or CurrentBars[0] < 1. With EnableTimeFilter=true, ToTime(Time[0]) must be >= StartTime and < EndTime for same-day windows. If StartTime > EndTime, either bound suffices. Equal endpoints admit no bars. Disabling the filter admits all bar times. The defaults are StartTime=170000, EndTime=191500, Direction=TradeDir.Both, DStop=90 and Dsbottom=10. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Size:** Quantity=1 supplies the contract count for each long and short market entry. The setting accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 Satellite row and the B class header specify NQ, 33-minute bars and 17:00–19:15 US Central. The author specifies a US Central platform clock. The 59-minute NQ deployment at 14:30–16:00 is the other Strategy 6 row. The B source uses the 90 and 10 thresholds, 14-period PFE with smoothing 10, two stochastic periods of 10 and a 500-unit currency stop.
- **Needs:** The sole primary series supplies Close to NinjaTrader PFE and DoubleStochastics. The package's DoubleStochasticsinput accepts PFE as its input and exposes its K plot as Values[0]. The strategy adds no secondary series and performs its signal calculation at bar close.
- **Limits:** The published Period=14 strategy property is unused. The PFE call fixes its period at 14 and smoothing at 10. Both stochastic calls fix their period at 10. The original January 2021 prose describes strict thresholds and falling K on the short side. The Enhanced source includes equality at both thresholds and uses a false IsRising result for shorts. Applying the class to a different instrument prints a warning and still permits entries.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:61-77`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:44-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-23`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:105-105`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:15-15`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:44-44`, `forwardtest/README.md:256-256`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:10-30`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:32-79`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:83-126`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:129-169`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:45-68`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:72-108`.

**Files.** [`Strategy6_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 33 minute | 2026-07-19 to 2026-07-24 | -$1,030 | 0.00 | $1,030 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 33 | 2019-01-01 to 2026-11-13 | 1,195 | $35,510 | 0.49 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 33-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`, `StopLossAmount=500`, `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=191500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput.
- **Comparison with the author's class:** 1,195 identical trades on NQ, 33-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy6_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 6 A trades afternoon momentum by combining the level of a double stochastic of PFE with the direction of a second double stochastic on price. It uses a currency stop and can close a position when its trading window ends.

- **Entry rule:** At data load the strategy creates PFE(Close, 14, 10), DoubleStochasticsinput(PFE1, 10) and DoubleStochastics(Close, 10). On each eligible primary bar close, submit EnterLong(Quantity, "") when the current first stochastic is at or above DStop=90, the second stochastic’s K has risen from its previous bar, and Direction permits longs. Submit EnterShort(Quantity, "") when the first is at or below Dsbottom=10, K is flat or falling, and Direction permits shorts. Both orders are market entries. The code checks levels on every eligible close and permits an opposite entry while holding.
- **Exits:** During configuration the strategy calls SetStopLoss with StopLossAmount=500 in account currency for the protective stop-market order on entry execution. FlattenAtWindowEnd=true submits a market exit through ExitLong() or ExitShort() at an outside-window bar close if a position remains. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the platform session exit. An opposite entry can reverse the position. The source sets no profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. EnableTimeFilter=true admits bar timestamps from StartTime=143000 inclusive through EndTime=160000 exclusive, using the US Central platform clock. A window crossing midnight accepts either side of midnight. If start equals end the enabled window admits no bar. Disabling the filter admits every timestamp and bypasses the window exit. Direction=TradeDir.Both permits both sides. BarsRequiredToTrade=20 and a guard for CurrentBars[0] below 1 apply. A different primary instrument produces a warning and remains eligible to trade.
- **Size:** Quantity=1 supplies the contract count to both entry calls. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries cap entries on each side. The strategy has no size progression.
- **Documented set-up:** For the 2026 Q3/Q4 deployment, use NQ 59-minute bars with the 14:30–16:00 Central window and both directions. The A file sets DStop=90, Dsbottom=10, Period=14, StopLossAmount=500, EnableTimeFilter=true, StartTime=143000, EndTime=160000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The January 2021 post gave PFE period 14, smoothing 10 and stochastic period 10 and referred readers to the latest performance chart for bars.
- **Needs:** PFE and DoubleStochastics run on the primary series. The package supplies DoubleStochasticsinput.cs to apply a stochastic to the PFE series. Its K value is the first plot. The strategy adds no other data series and uses no tick-specific logic.
- **Limits:** The strategy declares Period=14, but the signal calls PFE with a literal 14. Changing Period in this class has no effect. The January 2021 post describes strict thresholds and a falling stochastic for shorts. The enhanced source includes equality at both thresholds and treats an unchanged price K as eligible for a short. A window boundary between two bar closes is only evaluated when the next bar closes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:61-77`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-6.md:44-46`, `strategies/strategy-6.md:74-75`, `forwardtest/book.csv:239-239`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:5-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:15-15`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:10-26`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:28-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:71-92`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:94-129`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:131-171`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:60-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:72-107`.

**Files.** [`Strategy6_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 59 minute | 2026-07-19 to 2026-07-24 | -$1,005 | 0.00 | $1,005 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 59 | 2019-01-01 to 2026-11-13 | 1,073 | $1,765 | 0.03 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 59-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`, `StopLossAmount=500`, `EnableTimeFilter=true`, `StartTime=143000`, `EndTime=160000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochasticPeriod=10`, `PriceStochasticPeriod=10`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. ES, MNQ and MES print the intended-instrument warning at data load and continue trading.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy6`

*Version:* the author's release.

Strategy6 takes long and short market entries when double stochastics on Polarized Fractal Efficiency reaches an extreme and a second oscillator on price confirms the direction. An opposing entry can reverse the position, and the platform can flatten it at the session close.

- **Entry rule:** When data loads, construct PFE(Close, 14, 10), DoubleStochasticsinput(PFE, 10) and DoubleStochastics(Close, 10). At each eligible primary bar close, submit EnterLong when the current K of the PFE-based oscillator is at least DStop=90 and the current price K is rising from the previous bar. In a separate check, submit EnterShort when the PFE-based K is at most Dsbottom=10 and the price K is flat or falling. Both calls submit market orders. A qualifying level suffices without a fresh threshold crossing.
- **Exits:** An opposite managed entry reverses the position. The platform handles the session-close exit with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. No separate exit order, profit target, protective stop or trailing stop appears in the source.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The callback returns for any nonprimary series or when CurrentBars[0] is below 1. The native defaults include BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no date, weekday, intraday entry window or P&L filter.
- **Size:** Both entries use Convert.ToInt32(DefaultQuantity) and an empty signal name. The strategy itself assigns no fixed quantity and contains no position-sizing formula.
- **Documented set-up:** The release specifies a PFE period of 14 and smoothing of 10, with Double Stochastics period 10 and plot K. A March 2021–March 2022 sheet lists NQ 36-range bars in both directions. The November 2022 Mudder Report lists Strategy 6 on NQ 31-minute and NG 51-minute bars. For December 1, 2021 through December 1, 2022 the master sheet lists MNQ 30-minute, NQ 31-minute and ES 29-minute bars, each with DStop=90, Dsbottom=10 and Period=14. The master sheet reports a 17:00 Eastern auto-close (16:00 Central) and a one-tick secondary series for fills. The author’s single-series testing instructions specify High tick-based fills. The linking post specifies CME US Index Futures ETH. The December 2022 Strategy 59 post describes a 35-minute NQ chart for its Strategy 6 component, and the April 2022–April 2023 sheet lists NKD 36-minute bars. The Q2 2025 incubator used NQ 33-minute bars with the same three settings, and the May–June 2026 Wave 3 guide kept 33 minutes and class defaults. In July 2026 the Wave 4 A deployment specified NQ 59-minute bars from 14:30 to 16:00 Central and B specified NQ 33-minute bars from 17:00 to 19:15 Central.
- **Needs:** The strategy instantiates NinjaTrader PFE and DoubleStochastics and the supplied DoubleStochasticsinput indicator. The supplied indicator computes its K plot from the PFE input using rolling minima and maxima and two three-period EMAs. The strategy has a single primary series and calculates at bar close. Its signal requires no tick series.
- **Limits:** Period=14 appears in the settings panel. The three indicator constructors use literal arguments, so changing Period has no effect on the signal. The release text describes strict thresholds and falling K for shorts. The source includes threshold equality on both sides and allows a flat price K on shorts. The A and B trading windows belong to separate Enhanced classes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:61-77`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:85-89`, `strategies/strategy-6.md:22-26`, `strategies/strategy-6.md:31-39`, `strategies/strategy-6.md:74-75`, `strategies/strategy-6.md:82-89`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs:28-60`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs:61-95`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs:97-115`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Indicators/DoubleStochasticsinput.cs:48-68`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Indicators/DoubleStochasticsinput.cs:72-102`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-2`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:22-24`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:15-15`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:18-18`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:117-123`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-2`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-11`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:260-260`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:284-288`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:15-15`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:44-44`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:19-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:18-19`, `content/the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md:28-31`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy6.cs`](../../downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (18 optimization, 7 backtest, 4 forward test), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NKD | 36 minute | 2022-04-01 to 2023-04-01 | $16,700 | 1.32 | -$8,225 | 255 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:18`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 19 |
| backtest | NQ | 31 minute | 2021-12-01 to 2022-12-01 | $252,865 | 1.45 | -$24,660 | 654 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:23` |
| backtest | ES | 29 minute | 2021-12-01 to 2022-12-01 | $120,838 | 1.33 | -$18,700 | 710 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:24` |
| backtest | MNQ | 30 minute | 2021-12-01 to 2022-12-01 | $21,769 | 1.48 | -$2,546 | 520 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:22` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $109,190 | 1.05 | -$40,435 | 10,295 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:15` |
| optimization | NQ | 31 Minute | 2021-09-01 to 2022-09-02 | $253,505 | 1.47 | -$24,660 | 669 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 28 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 24).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 9,039 | -$167,075 | -4.97 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 30-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`.
- **To know before running it:** Documented on MNQ. Uses the author's indicator DoubleStochasticsinput. Needs tick data: reproducing the author’s one-tick fills requires tick history. The study uses High one-minute fills, and the single-series signal evaluates at bar close.
- **State:** installed; the trade-list comparison with the author's class is queued.
