# Strategy 89: the author's open-source classes

Written 2026-12-01 03:09 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-89.md`](../../strategies/strategy-89.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 89 | GC | Core | live | 114 | 3,732 | 61.5 | 0.97 | -$30,770 | -$270 | -$80,280 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 230). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy89`

*Version:* the author's release.

Strategy89 fades primary bars that lie wholly above or below a 21-period EMA calculated on an added 100-tick series. It submits entries at limit prices offset from the current bid or ask and enables the platform session-close exit.

- **Entry rule:** With Calculate=Calculate.OnEachTick, the entry block runs only when BarsInProgress equals 0. When Close[0] and Low[0] are both strictly above emaTrend[0], it calls EnterShortLimit at GetCurrentBid() minus two ticks with signal ShortEntry. Otherwise, when Close[0] and High[0] are both strictly below emaTrend[0], it calls EnterLongLimit at GetCurrentAsk() plus two ticks with signal LongEntry. Equality at the EMA does not qualify. The block can submit an opposite entry while holding a position.
- **Exits:** After the warm-up check, every series update calculates the stop distance as current primary ATR(14) times atrMultiplier=1.0 and the target distance as twice that amount. While long, it calls ExitShortLimit at the average entry price plus the target distance and ExitShortStopMarket at the average price minus the stop distance, both linked to ShortEntry. While short, it calls ExitLongLimit at the average price minus the target distance and ExitLongStopMarket at the average price plus the stop distance, both linked to LongEntry. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Updates return while the zero-based primary bar index is below 20 or the added 100-tick bar index is below emaPeriod=21. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both directions are enabled with no clock, weekday or flat-position check.
- **Size:** Each entry and exit passes the literal 0 as its quantity argument. The published December NQ trade list records Qty=1 for every row. There is no quantity setting or size adjustment in the class.
- **Documented set-up:** The December 2024 release specifies NQ futures on 1,000-tick primary bars, EMA(21), ATR(14), two-tick entry offsets, a one-ATR stop, a two-ATR target and a session-close exit. It describes the EMA as a five-minute trend filter. The source binds the EMA to the 100-tick series. The release gives no clock window. The May–June 2026 Wave 3 guide lists Strategy 89 on GC and HG, one contract each on 1,000-tick bars. The guide names the strategy number and specifies a startup behavior for its child strategies that the original source never assigns. The July 2026 GC deployment used 1,000-tick bars from 17:00 to 21:45 US Central. Strategy89_Enhanced adds that window to the original logic.
- **Needs:** The class adds a same-instrument tick series with tickChartInterval=100 at index 1, then a five-minute series at index 2. It uses the built-in EMA on BarsArray[1] and ATR on BarsArray[0]. The five-minute series generates updates, and the code does not read its prices for either indicator. Reproducing the tick series requires tick history. The entry prices use GetCurrentBid() and GetCurrentAsk().
- **Limits:** Each explicit exit method and its entry signal name refer to the side opposite the held position. The stated ATR stop and target therefore should not be assumed to protect the held side. Native session-close handling and opposite-side entries remain in the source. The December trade list labels exits only as Close position or LongEntry.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-89.md:18-35`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:102-120`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:124-150`, `downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs:14-46`, `downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs:50-86`, `downloads/gdrive/strategy89-1000tick__1C-URDGKtl2vYnsxBR0FihFfnpaw01Xh1/Strategy89_1000tick.csv:1-85`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-13`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:236-242`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:43-43`, `strategies/strategy-89.md:74-80`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:227-227`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:17-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:41-42`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:53-58`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:592-593`.

**Files.** [`Strategy89.cs`](../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs), [`@ATR.cs`](../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Indicators/@ATR.cs), [`@EMA.cs`](../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Indicators/@EMA.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1000 Tick | 2024-12-05 to 2024-12-06 | $10,095 |  |  | 84 | `downloads/gdrive/strategy89-1000tick__1C-URDGKtl2vYnsxBR0FihFfnpaw01Xh1/Strategy89_1000tick.csv` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 515 | -$19,905 | -0.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `TargetToStopRatio=2`, `EntryOffsetTicks=2`, `MinPrimaryBarIndex=20`.
- **To know before running it:** Documented on Tick bars. Needs tick data: the added 100-tick series feeds the EMA and the strategy evaluates primary prices and bid/ask on each tick. The long-position branch calls short exits linked to ShortEntry and the short-position branch calls long exits linked to LongEntry.
- **Comparison with the author's class:** 15 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

**Each-tick variant.** [`Strategy89OptimizedEachTick.cs`](../optimized-originals/Strategy89OptimizedEachTick.cs): the author's calculation mode, one contract, studied on the exported tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 42-minute bars on NQ and MNQ, 42 on ES and MES; `MaxEntriesPerBar` 2.
- **NQ:** 4,223 trades, −$411 a day, Sharpe −0.91, largest drawdown $149,060; the author's settings each tick: without a limit on entries 48,806 trades, −$8,687 a day, Sharpe −15.04, largest drawdown $2,180,435; with one entry a bar 48,651 trades, −$8,484 a day, Sharpe −14.97, largest drawdown $2,129,410.
- **ES:** 4,105 trades, −$400 a day, Sharpe −2.03, largest drawdown $135,330; the author's settings each tick: without a limit on entries 97,315 trades, −$27,676 a day, Sharpe −44.28, largest drawdown $6,725,288; with one entry a bar 97,308 trades, −$27,673 a day, Sharpe −44.26, largest drawdown $6,724,640.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is −1.47 over the whole period, −2.23 in the first half and −0.93 in the second (split 2026-06-01); the author's settings score −29.66 without a limit on entries and −29.61 with one entry a bar. The same choice made on the first half alone scored −0.85 there and −2.07 in the second half, so the choice does not carry over by itself.
- **Doubled costs:** score −1.81; NQ −$500 a day, ES −$497 a day.
- **Search:** 612 sets a market; 0.0% of them score above zero.
- **Port check:** 13 of 13 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 13 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-30, at the delivered settings: 148 of the 164 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (161 within a minute); the simulation makes 164; 136 of them leave within 3 seconds of it; gross result −$24,905 in Playback and −$26,700 simulated. A matched entry time is not a matched price: the gross results show the difference.
- **No tested set earns money on both markets: the delivered settings lose less than the author's, and that is all.**

### `Strategy89_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

The strategy fades a primary bar whose close and full range lie on one side of the EMA calculated from the added 100-tick series. It places limit entries relative to the current bid or ask and can flatten a held position outside its Central-time window.

- **Entry rule:** With Calculate=Calculate.OnEachTick, the entry block runs only on a primary update (BarsInProgress == 0) in the permitted window. If Close[0] > emaTrend[0] and Low[0] > emaTrend[0], it submits EnterShortLimit at the current bid minus two ticks, unless Direction is Long. Otherwise, if Close[0] < emaTrend[0] and High[0] < emaTrend[0], it submits EnterLongLimit at the current ask plus two ticks, unless Direction is Short. Equality gives no signal. The code does not require a cross or a flat position.
- **Exits:** After the warm-up check, an exit block runs on every series update. It recalculates the stop distance as the current primary ATR times 1.0 and the target as ATR times (1.0 × 2). When long it calls ExitShortLimit above the average entry price and ExitShortStopMarket below, both linked to ShortEntry. When short it calls ExitLongLimit below the average and ExitLongStopMarket above, both linked to LongEntry. Each passes quantity 0. Outside the window a primary update requests ExitLong() or ExitShort() for the held side when FlattenAtWindowEnd=true. Native session handling uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** The guard requires CurrentBars[0] >= 20 and CurrentBars[1] >= 21. The built-in time gate defaults to EnableTimeFilter=true, StartTime=170000 and EndTime=214500. It includes the start, excludes the end and wraps over midnight when start exceeds end. Disabling the gate admits all times and bypasses window flattening. Direction=TradeDir.Both permits either order side. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Applying the class to a market other than GC prints a warning and processing continues.
- **Size:** Quantity=1 is passed directly to both managed limit entry calls. The exit calls keyed to an entry signal have a separate literal quantity of zero. The strategy contains no position-sizing calculation.
- **Documented set-up:** The original December 2024 NQ trade export uses 1,000-tick bars. The Wave 3 guide also lists 1,000-tick GC and HG variants. The July 2026 Q3/Q4 roster specifies GC, 1,000-tick primary bars, long and short, and 17:00–21:45 US Central. The Enhanced header gives the equivalent 18:00–22:45 Eastern times. This build enables the time filter and window flatten, allows both sides, and submits one contract per entry.
- **Needs:** NinjaTrader EMA with period 21 on BarsArray[1], the added 100-tick series, and ATR with period 14 on BarsArray[0], the primary bars. A five-minute secondary series is added after the tick series. It can trigger the common exit block, although no indicator uses its bars. Both series follow the primary instrument. The added tick series requires historical ticks for backtesting. The entry calls read GetCurrentBid() and GetCurrentAsk() to price their limits. It calls no custom indicator.
- **Limits:** The release article assigns the trend EMA to the five-minute chart. The Enhanced source binds it to the first added series, which is 100 ticks. The methods and entry names in the ATR exit block address the opposite side of the held position. The source does not say which of these orders the platform accepted. The author also describes different results across data feeds for the original scalper.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:1-5`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:24-31`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:85-92`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:102-126`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:128-146`, `strategies/strategy-89.md:26-36`, `downloads/gdrive/strategy89-1000tick__1C-URDGKtl2vYnsxBR0FihFfnpaw01Xh1/Strategy89_1000tick.csv:1-2`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:240-246`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:1-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-29`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:53-55`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:1-5`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:22-26`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:43`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:13-23`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:27-35`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:39-71`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:75-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:93-123`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:126-149`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:95-99`, `strategies/strategy-89.md:74-80`, `forwardtest/book.csv:230`.

**Files.** [`Strategy89_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 1000 tick | 2026-07-19 to 2026-07-24 | -$4,320 | 0.62 | $7,470 | 26 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Tick 1000 | 2026-08-13 to 2026-11-13 | 28 | $8,690 | 1.45 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 30-minute bars (documented on Tick bars); `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=214500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `TargetToStopRatio=2`, `EntryOffsetTicks=2`, `PrimaryWarmupBars=20`.
- **To know before running it:** Documented on Tick bars. The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Needs tick data: the EMA and secondary warm-up require 100-tick bars and the strategy processes intrabar updates with Calculate.OnEachTick. The 2019–November 2026 study has tick history only from late November 2025. Crossed exit calls: a long position invokes ExitShort methods linked to ShortEntry and a short position invokes ExitLong methods linked to LongEntry. All four calls pass zero quantity. The grid holds both ATR exit settings at their defaults. Study set-up differs from the comparison set-up: the comparison uses the fixed two-tick GC source literal. The study translates the entry offset to one ES/MES tick and four NQ/MNQ ticks.
- **Comparison with the author's class:** 3 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

**Each-tick variant.** [`Strategy89_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy89_EnhancedOptimizedEachTick.cs): the author's calculation mode, one contract, studied on the exported tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 60-minute bars on NQ and MNQ, 60 on ES and MES; `MaxEntriesPerBar` 1.
- **NQ:** 354 trades, $157 a day, Sharpe 0.95, largest drawdown $21,340; the author's settings each tick: without a limit on entries 3,540 trades, −$916 a day, Sharpe −5.59, largest drawdown $230,585; with one entry a bar 3,526 trades, −$870 a day, Sharpe −5.34, largest drawdown $219,035.
- **ES:** 344 trades, −$44 a day, Sharpe −0.68, largest drawdown $21,310; the author's settings each tick: without a limit on entries 4,084 trades, −$1,104 a day, Sharpe −15.57, largest drawdown $268,250; with one entry a bar 4,079 trades, −$1,103 a day, Sharpe −15.53, largest drawdown $268,088.
- **Bar length:** score of the same settings at seven neighbouring bar lengths: 57: −0.80, 58: −1.65, 59: 0.71, **60: 0.14**, 61: −0.69, 62: 0.40, 63: 0.97 (mean −0.13, lowest −1.65; the author's settings on average −9.81). **The mean over the bar lengths is the figure to expect, not the delivered length's own score**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 0.14 over the whole period, 0.34 in the first half and −0.01 in the second (split 2026-06-01); the author's settings score −10.58 without a limit on entries and −10.43 with one entry a bar. The same choice made on the first half alone scored 1.42 there and 0.35 in the second half.
- **Doubled costs:** score −0.05; NQ $145 a day, ES −$64 a day.
- **Concentration:** the best five days bring NQ 125% of the net result.
- **Fill delay:** net result a day when the strategy's own market orders fill 0.25 s (1 s) after the signal: NQ $157 ($157); ES −$44 (−$44) (replayed with the class's order handling; stops, targets and the session close keep their own clock).
- **Search:** 1,500 sets a market; 4.7% of them score above zero.
- **Port check:** 3 of 3 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 3 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-30, at the settings of an earlier choice (not the delivered ones): 48 of the 48 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds; the simulation makes 48; 48 of them leave within 3 seconds of it; gross result −$7,970 in Playback and −$8,955 simulated. A matched entry time is not a matched price: the gross results show the difference.
- The author's class ignores order errors (`RealtimeErrorHandling.IgnoreAllErrors`) and has no handler for a refused order, and some of its exits address a position that is not there (quantity zero).
