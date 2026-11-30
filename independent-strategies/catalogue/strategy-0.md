# Strategy 0: the author's open-source classes

Written 2026-11-30 17:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-0.md`](../../strategies/strategy-0.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 0 B | NQ | Core | live | 113 | 750 | 74.3 | 0.97 | -$1,870 | -$17 | -$6,690 |
| Strategy 0 A | GC | Core | live | 111 | 322 | 72 | 0.86 | -$7,560 | -$68 | -$9,090 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 155, 187). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy0_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

This strategy trades a reversal in the MACD histogram while the MACD average is inside a price band. It can enter either direction during its overnight gold trading window and brackets each entry with a tick target and stop.

- **Entry rule:** At a primary bar close, MACD(Close, 12, 26, 9).Avg[0] must be at least MACDbottom=-1 and at most MACDtop=1. With the latch clear, the strategy submits a short market entry when Diff[0] is at least MACDDifftop=1, Diff[1] is strictly greater than Diff[0] and Direction permits shorts. After checking cumulative profit, it submits a long market entry when the latch is still clear, Diff[0] is at most MACDDiffbottom=-1, Diff[1] is strictly less than Diff[0] and Direction permits longs. Both entries use the current closed bar and the immediately preceding bar.
- **Exits:** SetProfitTarget places a limit target at TP=20 ticks and SetStopLoss a stop-market order at SL=60 ticks. A permitted opposite market entry can reverse an open position. With FlattenAtWindowEnd=true, an outside-window bar close submits a market exit if a position is still open. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session-close exit.
- **Filters and limits:** EnableTimeFilter=true admits bar timestamps from StartTime=20000 inclusive until EndTime=61500 exclusive on the Central clock. If the start exceeds the end the interval wraps across midnight. Outside the window the method returns before checking the latch or entries. Direction=TradeDir.Both permits both sides, EntriesPerDirection=1 and BarsRequiredToTrade=20. The strategy checks cumulative realized strategy profit after the short test and before the long test. At or above MaxPnl=50000000 or at or below MaxlossPnl=-50000000, it blocks subsequent entries for the lifetime of the instance. The latch itself submits no exit.
- **Size:** EnterShort and EnterLong both pass Quantity=1. The quantity property accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 table lists the GC experiment on 1,000-tick bars from 02:00 through the 06:15 cutoff US Central, long and short. The A source specifies Quantity=1, the MACD settings and tick exits above, and High fill resolution with one-minute bars. Source comments date the move to the wide cumulative limits to July 13 and the widened allowed range for MaxlossPnl to July 16. For the original Strategy 0, the June 2022 release tested 36-range and one-minute bars, and the master sheet documents NQ 52-minute bars. The other July deployment, B, used NQ 1,000-tick bars from 23:30 to 06:15 Central.
- **Needs:** The built-in MACD uses the primary close series and the strategy adds no data series. The documented GC tick chart requires trade-tick history. The source calculates on bar close.
- **Limits:** The name Dailylimitreached can be misleading because the source never resets it at a new session. A short can be submitted on the bar that first trips the latch because the short check runs first. The window exit depends on an outside-window bar close. A primary instrument other than GC produces a warning and trading continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:2-11`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:191-201`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:255-265`, `strategies/strategy-0.md:21-36`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:55-55`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:62-62`, `strategies/strategy-0.md:71-78`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99-99`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:15-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:31-56`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:57-75`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:77-98`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:100-117`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:119-147`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:151-181`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:183-206`.

**Files.** [`Strategy0_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 1000 tick | 2026-07-19 to 2026-07-24 | -$400 | 0.33 | $600 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Tick 1000 | 2026-08-13 to 2026-11-13 | 30 | -$790 | -0.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 30-minute bars (documented on Tick bars); `MACDtop=1`, `MACDbottom=-1`, `MaxPnl=50000000`, `MaxlossPnl=-50000000`, `SL=60`, `TP=20`, `MACDDifftop=1`, `MACDDiffbottom=-1`, `EnableTimeFilter=true`, `StartTime=20000`, `EndTime=61500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastPeriod=12`, `SlowPeriod=26`, `SignalPeriod=9`, `DiffLookbackBars=1`.
- **To know before running it:** The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Documented on Tick bars. Needs tick data: the documented GC 1,000-tick chart requires trade ticks. The minute-bar study uses one-minute fill data. For Strategy Analyzer settings discovery, keep the reference text copy with this batch. One semicolon in the MaxlossPnl attribute-line comment is a comma there, allowing the settings reader to see all 14 properties. The compiled reference class is Strategy0_A_Enhanced.
- **Comparison with the author's class:** 258 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy0_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

Fades a turning MACD histogram while the MACD signal line is inside a narrow band. The NQ deployment uses an overnight Central-time window and brackets entries with a tick target and stop.

- **Entry rule:** Calculate=Calculate.OnBarClose. MACD(Close, 12, 26, 9) supplies Avg and Diff. Both entries require MACDbottom <= Avg[0] <= MACDtop and a clear P&L latch. The short test runs first. If Diff[0] >= MACDDifftop and Diff[1] > Diff[0], and Direction allows shorts, EnterShort(Quantity, "") submits a market order. After the latch check, if Diff[0] <= MACDDiffbottom and Diff[1] < Diff[0], and Direction allows longs, EnterLong(Quantity, "") submits a market order. Each slope comparison uses the current and previous bars' histogram values. The strategy can submit an entry while holding a position.
- **Exits:** SetProfitTarget and SetStopLoss attach a limit target at TP=20 ticks and a stop-market order at SL=60 ticks, with the simulated-stop argument false. The managed opposite entry can reverse a position. With FlattenAtWindowEnd=true, an outside-window bar close submits ExitLong or ExitShort at market if still holding. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close handling. The P&L latch itself sends no exit.
- **Filters and limits:** MACDbottom=-1, MACDtop=1, MACDDifftop=1 and MACDDiffbottom=-1. The strategy processes only BarsInProgress 0, checks CurrentBars[0] >= 1 and sets BarsRequiredToTrade=20. EnableTimeFilter=true, StartTime=233000 and EndTime=61500 use the platform clock. A bar at the start qualifies and one at the end does not. Overnight windows wrap across midnight. Only inside the window, after checking the short but before checking the long, cumulative realized strategy profit >= MaxPnl=50000000 or <= MaxlossPnl=-50000000 sets Dailylimitreached. The source never clears the latch within the instance.
- **Size:** Quantity=1 and Direction=TradeDir.Both. Both entries pass Quantity, with EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Position size has no P&L adjustment.
- **Documented set-up:** The July 2026 Q3/Q4 table lists experiment 42 on NQ 1,000-tick bars from 23:30 to 06:15 US Central. The B source has the same hours and series in its header and defaults to High resolution with one-minute fills, Slippage=0. The forward-test roster identifies Strategy 0 B on NQ and gives July 27 as its start. The June 2022 base strategy article includes 36-range and one-minute examples, and the equity futures master table includes a 52-minute NQ row for Strategy 0.
- **Needs:** Uses NinjaTrader's MACD on primary Close and the built-in strategy P&L series. The source calls no custom indicator or AddDataSeries. Building the documented 1,000-tick primary bars requires tick data.
- **Limits:** Despite the variable name Dailylimitreached, there is no daily reset. At a newly breached limit the short check can already have submitted an order before the long check is blocked. The instrument-name check prints a warning on other markets and leaves trading enabled. Bar timestamps determine when the window-end flatten can be submitted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:2-5`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:25-31`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:170-179`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:255-265`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `strategies/strategy-0.md:30-37`, `forwardtest/members.md:1381-1381`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:62-62`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99-99`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:15-23`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:29-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:58-88`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:91-117`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:119-147`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:150-181`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:183-206`.

**Files.** [`Strategy0_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1000 tick | 2026-07-19 to 2026-07-24 | -$200 | 0.33 | $300 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 38 | -$920 | -1.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 52-minute bars (documented on Tick bars); `MACDtop=1`, `MACDbottom=-1`, `MaxPnl=50000000`, `MaxlossPnl=-50000000`, `SL=60`, `TP=20`, `MACDDifftop=1`, `MACDDiffbottom=-1`, `EnableTimeFilter=true`, `StartTime=233000`, `EndTime=61500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DiffLookbackBars=1`.
- **To know before running it:** Documented on Tick bars. Needs tick data: the documented 1,000-tick chart requires tick history. The minute study uses primary minute bars and one-minute fills. The earlier 52-minute base-strategy test used one-tick fills. The B source specifies High resolution with one-minute fills, which the minute-bar study also uses. The non-NQ instrument warning only prints a message. The shared property reader omits MaxlossPnl at installed source line 163. The entry uses a token-identical batch-local mirror for queue metadata. The comparison runs the installed Strategy0_B_Enhanced class.
- **Comparison with the author's class:** 125 identical trades on NQ, 52-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy0`

*Version:* the author's release.

With the MACD signal line inside its band, Strategy 0 sells short when the histogram falls from the previous bar while at or above its upper threshold and goes long when it rises while at or below its lower threshold. A cumulative realized P&L threshold blocks further entries, and each entry has a tick-based stop and target.

- **Entry rule:** At each primary bar close, both sides require MACDbottom ≤ MACD1.Avg[0] ≤ MACDtop and an open P&L gate. The strategy first submits an EnterShort market order if MACD1.Diff[0] ≥ MACDDifftop and MACD1.Diff[1] > MACD1.Diff[0]. After checking the P&L limits, it submits an EnterLong market order if MACD1.Diff[0] ≤ MACDDiffbottom and MACD1.Diff[1] < MACD1.Diff[0]. An accepted opposite-side order can reverse the position.
- **Exits:** At data load, the strategy configures SetProfitTarget and SetStopLoss for all entry signals. An entry execution triggers a limit target at TP=20 ticks and a non-simulated stop-market order at SL=60 ticks by default. StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable platform session-close exits. Reaching a P&L limit blocks entries without submitting a liquidation order.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The source processes BarsInProgress 0 once CurrentBars[0] ≥ 1. Defaults are MACDtop=1, MACDbottom=-1, MACDDifftop=1 and MACDDiffbottom=-1. Dailylimitreached=false initially. It becomes true when cumulative realized strategy P&L is at or above MaxPnl=50 or at or below MaxlossPnl=-1000. There is no session reset or intraday clock filter.
- **Size:** Both managed market entry calls use Convert.ToInt32(DefaultQuantity). The post describes trading one contract. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Documented set-up:** The June 2022 release describes restarting the strategy at the start of each session. Tests 1–5 use 36-range bars with MACDtop 1, MACDbottom −1 and a −$1,000 loss limit. Test 1 uses a $50 profit cap, 250-tick stop, 20-tick target and histogram thresholds +1/−1. Tests 2 and 3 change the stop to 60 and 100 ticks. Test 4 restores the 250-tick stop and changes the histogram thresholds to +2/−2. Test 5 retains both changes and raises the profit cap to $200. Test 6 uses one-minute bars, a $1,000 profit cap, −$1,000 loss limit, 60-tick stop, 30-tick target and +2/−2 histogram thresholds. NQ is inferred from the post’s table heading and tick-dollar example. The July 2026 forward-test table lists 1,000-tick bars for both deployments, 02:00–06:15 Central on GC and 23:30–06:15 Central on NQ.
- **Needs:** One built-in MACD(Close, 12, 26, 9) supplies the smoothed signal line Avg and histogram Diff. Diff equals the MACD line less its signal line. The download includes the platform MACD source. The strategy adds no secondary data series. Its High historical order-fill resolution uses one-minute data.
- **Limits:** The release calls the P&L gate daily and describes manual restarts. In a continuous run it remains latched after a threshold is reached. On the triggering bar a qualifying short can be submitted before the latch changes, while the long check occurs after it. A later master-sheet row labels NQ 52-minute bars as Strategy 0 but repeats the nine inputs and the full result row for Strategy 45c. Those inputs cannot be mapped reliably to the eight settings in this release.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs:25-81`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs:85-120`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs:122-169`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Indicators/@MACD.cs:45-58`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Indicators/@MACD.cs:77-101`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:2-5`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:22-31`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:39-43`, `data/ocr/0923721e4d643cf1fadb954daef23dab32663d687e549b929d9c9e3a24b68706.txt:1-1`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:77-89`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:147-151`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:167-179`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:191-201`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:207-217`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:223-233`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:239-249`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:255-265`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:86-86`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99-99`, `strategies/strategy-0.md:19-37`, `strategies/strategy-0.md:71-78`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:55-55`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:62-62`.

**Files.** [`Strategy0.cs`](../../downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 52 minute | 2021-12-01 to 2022-12-01 | $47,105 | 5.38 | -$2,730 | 28 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 1 | $90 | 1.93 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `MACDtop=1`, `MACDbottom=-1`, `MaxPnl=1000`, `MaxlossPnl=-1000`, `SL=60`, `TP=30`, `MACDDifftop=2`, `MACDDiffbottom=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DiffLookbackBars=1`.
- **To know before running it:** The cumulative P&L entry latch persists across sessions. A continuous test can stop entering early. The published tests restarted each session. The later NQ 52-minute row exactly repeats Strategy 45c and cannot supply parameters for this class. The later master sheet specifies one-tick historical pricing. The June Test 6 release gives the primary period only. The study uses High one-minute fills, and the data source's tick history starts in late November 2025.
- **Comparison with the author's class:** 16 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
