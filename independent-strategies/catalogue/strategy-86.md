# Strategy 86: the author's open-source classes

Written 2026-11-30 17:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-86.md`](../../strategies/strategy-86.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `ContinuationStrategy`

*Version:* the author's release.

This NQ strategy enters pullbacks in the direction of the trend defined by two simple moving averages. It checks volume on the pullback bar and prepares protective stops before placing the entry.

- **Entry rule:** The strategy evaluates each completed bar. From flat, fastMA[0] > slowMA[0] and Close[0] < fastMA[0] submit a LongEntry market buy. From flat, fastMA[0] < slowMA[0] and Close[0] > fastMA[0] submit a ShortEntry market sell short. Equality in either comparison makes the corresponding entry ineligible.
- **Exits:** Before each entry the class calls SetTrailStop in ticks with a distance of 20 and then SetStopLoss in price mode at Low[1] for a long or High[1] for a short. Each pair of calls uses the same entry signal and passes false for simulated stops. The class sets no profit target and issues no opposite-signal or timed exit. Session-close handling is left at its platform default.
- **Filters and limits:** Calculate=Calculate.OnBarClose. CurrentBar must be at least Math.Max(FastMAPeriod, SlowMAPeriod) + 1, which is 201 at the defaults. Volume[0] must be at least VolumeThreshold. The configuration requires Instrument.MasterInstrument.Name to equal NQ. The class defines no clock or weekday filter.
- **Size:** EnterLong and EnterShort take only the entry signal name and leave quantity to the platform. EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and the flat-position test allow one entry at a time.
- **Documented set-up:** The October 2024 source requires NQ and sets FastMAPeriod=50, SlowMAPeriod=200 and VolumeThreshold=10000, describing the volume value as an example. The release describes a volume-confirmed pullback. It gives no chart period or trading-hours window for the basic strategy.
- **Needs:** The class uses two built-in SMA instances, the primary bar’s prices and volume, and NinjaTrader managed orders. It adds no data series or custom indicators and reads no individual ticks.
- **Limits:** The NQ root check also excludes MNQ. Both protective stop instructions address the same entry signal. The source gives no execution trace showing which orders were accepted or filled.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-86.md:19-35`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:1-5`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:140-150`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:170-174`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:13-47`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:49-78`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:80-98`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:100-122`.

**Files.** [`ContinuationStrategy.cs`](../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 5,705 | -$10,240 | -0.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `FastMAPeriod=50`, `SlowMAPeriod=200`, `VolumeThreshold=10000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StopReferenceBarsAgo=1`, `TrailTicks=20`.
- **To know before running it:** NQ only: the original and optimized classes throw in State.Configure on ES, MNQ and MES. The ES grid is present for the study schema and cannot execute. 30-minute reference is a fallback. The earlier five-minute backtest marked its bar period as assumed. SetTrailStop and SetStopLoss use the same entry signal on each side.
- **Comparison with the author's class:** 7,220 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `WyckoffStrategy`

*Version:* the author's release.

A high-volume rejection of a stored swing low triggers a spring buy, and a rejection of a stored swing high triggers an upthrust short. The strategy places a stop beyond the rejected swing and a fixed profit target from the entry.

- **Entry rule:** At each eligible bar close, update the stored swing low and high independently from the current Swing outputs when each is nonzero. For SpringEntry, the current low must be strictly below the stored low and the current close strictly above it. For UpthrustEntry, the high must be strictly above the stored high and the close strictly below it. Each condition requires current volume strictly above VolumeMultiplier times the 20-bar SMA of volume, including the current bar. The strategy submits a managed market order for each qualifying condition, testing long before short in independent if statements.
- **Exits:** Immediately after each entry call, the strategy configures a managed stop-market order priced 10 ticks below the stored swing low for SpringEntry or 10 ticks above the stored swing high for UpthrustEntry. It then sets a profit-target limit order 50 ticks from the entry price for the same entry signal. It submits no other explicit exit orders.
- **Filters and limits:** Calculate=Calculate.OnBarClose and VolumeMultiplier=1.5. The Swing indicator uses strength 5. OnBarUpdate returns while CurrentBar is below 25. The source applies no clock, weekday, flat-position or trade-count filter.
- **Size:** EnterLong and EnterShort take only the signal name, so order size comes from the strategy quantity. The source supplies no quantity setting or resizing rule.
- **Documented set-up:** The Q2 2025 Incubator sheet lists WyckoffStrategy enabled on NQ 03-25 with 30-minute bars and VolumeMultiplier=1.5. The sheet supplies no session hours, and the class imposes no clock window.
- **Needs:** The strategy uses the primary bar series, its volume, and the built-in NinjaTrader Swing and SMA indicators. It adds no secondary series and requires no intrabar tick updates.
- **Limits:** The release text labels Wyckoff 86b in the comparison and 86c in the download caption. The Incubator sheet identifies it by class name. A wide bar can satisfy both independent entry tests. Each stored swing starts at zero, and the entry tests have no separate check that a swing has been recorded.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs:1-39`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs:41-72`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs:74-94`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:2-5`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:146-150`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:174-174`, `strategies/strategy-86.md:17-30`, `strategies/strategy-86.md:34-36`, `content/strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md:207-207`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-1`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:60-60`.

**Files.** [`WyckoffStrategy.cs`](../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 forward test), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 13,821 | -$99,785 | -1.11 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `VolumeMultiplier=1.5`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VolumeAveragePeriod=20`, `StopOffsetTicks=10`, `ProfitTargetTicks=50`.
- **Comparison with the author's class:** 4,640 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `LivermoreStrategy`

*Version:* the author's release.

On NQ, the strategy trades a close beyond the most recently stored swing price when EMA direction and volume confirm the move. It can add market entries in the same direction and places a fixed tick stop and target.

- **Entry rule:** Calculate=Calculate.OnBarClose. On an eligible bar, the strategy first checks the current SwingHigh and SwingLow values against the retained pivot prices. To go long, the current fast EMA must exceed the current slow EMA, the fast EMA must be rising, volume must exceed the current volume SMA times VolumeMultiplier, and the close must exceed the last stored pivot. To go short, the fast EMA must be below the slow EMA and falling, the same strict volume condition must hold, and the close must be below the last stored pivot. From flat, EnterLong or EnterShort submits a market order. With a position in the signaled direction, the same test can submit another market order while the pyramid counter is below MaxPyramids. An opposite signal leaves the held position alone.
- **Exits:** Configure sets a global stop loss 20 ticks from entry and a profit target 100 ticks from entry using SetStopLoss and SetProfitTarget. There is no coded signal exit or explicit session-close override.
- **Filters and limits:** CurrentBar must reach the largest of FastEMAPeriod, SlowEMAPeriod and VolumeSMAPeriod plus the swing strength of 5. At defaults, that first eligible index is 55. At least one pivot must be stored. On each eligible close, the current nonzero SwingHigh is appended if its price is absent, then the same test is made for SwingLow. If the list now contains more than 10 prices, the strategy removes the oldest price once. Either side compares the close with the same last list element. There is no clock or weekday filter.
- **Size:** The market entry calls omit quantity and use the configured strategy quantity for each entry. From flat, the signal is LongEntry or ShortEntry and the counter is set to 1. An addition uses PyramidLong or PyramidShort followed by the current counter, then increments it. The method resets the counter to 0 at the end of an eligible update if the position still reports flat. In SetDefaults, MaxPyramids=3, EntriesPerDirection=MaxPyramids and EntryHandling=EntryHandling.UniqueEntries.
- **Documented set-up:** The October 6, 2024 release describes trend, pivotal points, volume confirmation and pyramiding. The source requires the NQ master instrument and sets FastEMAPeriod=20, SlowEMAPeriod=50, VolumeSMAPeriod=20, VolumeMultiplier=1.5 and MaxPyramids=3. The source does not say which bar type, period or trading-hours template the author used, and the release gives no Livermore chart settings.
- **Needs:** The class uses NinjaTrader EMA on the primary input, SMA on Volume and Swing with strength 5. It requests no additional data series or tick feed.
- **Limits:** The SwingHigh and SwingLow series carry their last confirmed prices forward. A price trimmed from the strategy’s list can therefore be appended again without a newly confirmed swing on that bar. If both values are appended on one close, the low is last. The trimming step removes only one price even when two have just been added. A close can qualify repeatedly without crossing the pivot anew. The pyramid counter records submissions and may reset before an entry fill if the position still reports flat. The exact NQ master-name check rejects ES and the micro contracts.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:2-5`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:140-150`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:158-160`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:170-174`, `strategies/strategy-86.md:21-35`, `forwardtest/book.csv:1-257`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:14-50`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:52-84`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:87-125`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:127-147`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:149-175`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:142-164`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:179-202`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:340-347`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:363-370`.

**Files.** [`LivermoreStrategy.cs`](../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 50,001 | -$486,040 | -2.60 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `FastEMAPeriod=20`, `SlowEMAPeriod=50`, `VolumeSMAPeriod=20`, `MaxPyramids=3`, `VolumeMultiplier=1.5`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StopTicks=20`, `TargetTicks=100`, `PivotTrimThreshold=10`.
- **To know before running it:** NQ only: the reference throws during Configure on ES, MNQ and MES. Skip the required ES grid at execution. Bar period unpublished: 30-minute fallback; the earlier back-test assumed 5 minutes. Same-direction signals can add one-unit entries under the published MaxPyramids=3 setting.
- **Comparison with the author's class:** 14,334 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
