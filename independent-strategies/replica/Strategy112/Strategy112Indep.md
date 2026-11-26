# Strategy112Indep

> **Research record: a partial reproduction, not a clone.** The independent class reproduces part of the keyed build's trade lists. It is kept here, beside its findings, as evidence of how far the published material, the parameter panel and the observed trades reach. It is outside the deployment list.

Independent NinjaScript for the April 2026 **Strategy 112 (108v2)** release, whose Analyzer display name is `Strategy 112 LIC (108v2)`. The April post describes the signal's components. The March Strategy 108 open source supplies definitions and managed-order precedents. The independent class uses standard NT8 indicators and all 39 recorded strategy property defaults. Its signal arithmetic is an approximation. [April post](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [Catalog](../../../strategies/strategy-112.md#L24) · [Round 5 source](Strategy112Indep.cs) · [Panel crosswalk](analysis_r3/parameter_map.md)

**Partial.** On the recorded Second 90 and Minute 2 runs, round 3 shared 49 of 72 and 58 of 96 keyed executions in NinjaTrader. Round 4's local replays shared 61 of 72 and 85 of 96. Round 5's class, run natively in NinjaTrader 8.1.9.1, shares 61 of 72 and 86 of 96 with 73 and 93 trades of its own, the counts its local replay predicted. It reproduces the six probes where neither build trades. Entries still diverge on all 68 traded probes and on both recorded runs. Round 4's results use NinjaTrader's bars in a local replay; round 4's class was not run natively. The native tables below record rounds 3 and 5. All performance figures are backtests before costs. [Round 3 findings](FINDINGS_R3.md) · [Round 4 results](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json) · [Round 5 results](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json) · [Round 5 native ledger](../../../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r5v112.json)

## The rule

The round 5 class updates the following series at each primary bar close, starting at bar index zero. The formulas show the panel defaults. Averages include the current bar and use available history at startup. `PrevClose` is the first bar's open on that bar. The ROC uses the earliest close until the full lag is available. A nonpositive denominator gives a range ratio of 1 or an ATR expansion, volume surge or ROC of 0, as applicable. [Source, defaults and series](Strategy112Indep.cs#L51) · [Source, bar update](Strategy112Indep.cs#L153)

```text
range        = High - Low
trueRange    = max(range, abs(High - PrevClose), abs(Low - PrevClose))
rangeRatio   = range / SMA(range, 50)
compression  = sqrt(max(0, 1 - rangeRatio / 0.40))
atr          = SMA(trueRange, 14)
atrExpansion = sqrt(max(0, atr / SMA(atr, 50) - 1))
volumeSurge  = clip(Volume / SMA(Volume, 20) - 1, 0, 1)
magnitude    = min(1, 0.10 × compression + 0.20 × atrExpansion + 0.70 × volumeSurge)
energy       = EMA(magnitude, 5)

roc          = clip(100 × (Close - Close[20]) / Close[20], -1, 1)
flow         = sign(OBV - SMA(OBV, 100))
structure    = SMA(sign(Close - Open), 5)
direction    = EMA(0.50 × roc + 0.30 × flow + 0.20 × structure, 5)
```

The range cutoff of 0.40 is `CompressionThreshold`. OBV accumulates volume with the sign of the close-to-close change. Both EMAs use `StateSmoothBars`, seed from the first input and weight the current input by `2 / (StateSmoothBars + 1)`. [Source](Strategy112Indep.cs#L124) · [Source transcription](analysis_r5/verify.py)

Entry eligibility begins at the longest of the eight coordinate lookbacks plus `BarsRequiredToTrade` (100 + 20 = 120 by default). Those lookbacks are `CompressionLookback`, `ATRLookback`, `ATRAvgLookback`, `VolumeLookback`, `ROCPeriod`, `OBVSmaPeriod`, `BarStructureLookback` and `StateSmoothBars`. The class requires a flat position and eligibility under the cooldown, daily cap, clock filter and historical session-close state. Entry decisions stop before the session's last bar. Energy must be strictly above `MagnitudeThreshold` (0.30) and its prior-bar value. Longs require direction strictly above `DirectionThreshold` (0.20) and shorts require direction strictly below its negative. Both are level tests. Volume contributes through magnitude. [Source, warm-up](Strategy112Indep.cs#L135) · [Source, entry gates](Strategy112Indep.cs#L186)

| Control | Default and behavior |
|---|---|
| `EnableLongs`, `EnableShorts` | Both on. Each switch permits submission for its side of the same signed direction series. |
| `EnableRegimeFilter`, `RegimePeriod`, `RegimeTrendFollow` | On, 500, off. From bar index `RegimePeriod`, the default requires a close below the current SMA of closes for longs and above it for shorts. Trend-follow mode reverses those comparisons. Equality blocks either side with the filter active. Turning the filter off bypasses the comparison. |
| `EnableSessionFilter`, `SessionStartHour`, `SessionEndHour` | Off, 13, 17. When enabled, the class tests the bar's hour, including the start and excluding the end. An earlier end wraps through midnight. Equal hours admit every hour. |
| `CooldownBarsAfterLoss`, `MaxDailyTrades` | 10 bars and 100 filled entry orders per calendar date. A losing exit on bar X allows the next submission from X+10. Zero removes the pause. The first execution of each entry order sets its entry time and counts it once on that execution date. |
| `Contracts`, `LongLimitOffsetTicks`, `ShortLimitOffsetTicks` | One contract. A `PolarLong` buy limit is 12 ticks below the decision close and a `PolarShort` sell limit is 6 ticks above it. Zero on either side selects a market entry for that side. |
| `LongStopTicks`, `ShortStopTicks`, `ProfitTargetTicks` | Fill-relative stops of 25 and 50 ticks and a 330-tick target on each side. A zero target makes the class omit the target order. |
| `BreakevenMinutes` | Zero disables the time check. After a positive delay from the first fill, a bar close at or below the average entry for a long, or at or above it for a short, submits a managed market exit named `BEExit`. |

Managed limits are next-bar quotes. A new qualifying decision can renew the quote. NinjaTrader handles the managed fills, including brackets and session liquidation. In historical processing, the first closed trade named `Exit on session close` blocks all later historical entries. Indicator updates continue. The class exposes `LongCancelBars` (10), `ShortCancelBars` (3) and `MaxHoldMinutes` (240) without using them in its order logic. `AdaptiveEnabled`, `AdaptiveWindow`, `AdaptiveMinWinRate`, `EnableRotation`, `RotationWindow`, `ErrorCorrectionMode`, `ErrorBufferSize` and `BreakevenAtMFETicks` are also panel fields with no effect in this class. [Source, order and exit handling](Strategy112Indep.cs#L205) · [Source, panel declarations](Strategy112Indep.cs#L291)

## What is documented, what comes from the panel, and what was measured

| Element | Evidence | Application |
|---|---|---|
| Signal components and windows | [April post](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [Panel crosswalk](analysis_r3/parameter_map.md) · [Lookback comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/selected_window_scores.csv) | **Documented and panel.** The post names range compression, ATR expansion, volume surge, ROC, OBV, bar structure and positive momentum. The probes show effects from changing the separate windows and support the class's assignments. Exact normalization, weights and smoothing remain scored readings. |
| Direction and side switches | [March post](../../../content/strategy-descriptions/2026-03-27-automated-trading-strategy-108-detecting/index.md#L100) · [Open Strategy108.cs](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L445) · [Round 5 observations](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/observations.txt) | **Scored reading.** Percentage ROC and OBV against an SMA have open-source precedents. The 50/30/20 EMA reading passes the exposed signed fills. Side-only probes support masking submissions from a shared series. The exact direction weights and ROC clip placement remain unresolved. |
| Level tests, momentum and scale | [Threshold counts](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/thresholds.txt) · [Magnitude comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_bounded.jsonl) · [Compression witnesses](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/witnesses.txt) | **Measured constraints.** Adjacent same-side fills rule out strict one-bar crossings of either threshold. The high-magnitude-threshold captures are empty, and some keyed fills have below-average volume. The class's rising EMA, square-root terms, weights and pre-EMA cap remain readings. |
| Warm-up, regime and cooldown | [April post](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L125) · [Panel crosswalk](analysis_r3/parameter_map.md) · [Round 4 state comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_scores.csv) | **Panel and scored.** The longest coordinate window plus 20 gives entry index 120. The default 10-bar loss pause and ready-only contrarian regime SMA are consistent with the probe comparisons. Current and prior SMA and starts at index 499 or 500 tie in the regime test. The daily cap is inactive at the recorded trade counts. |
| Entry prices and exits | [Open Strategy108.cs](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L360) · [Round 5 census](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/census.tsv) · [Exit comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/execution_scores.csv) | **Panel and measured.** Previous-close offsets and next-open market pricing agree with the recorded entries. The local fill-relative brackets and session exits reproduce exits and excursions given those entries. Completed trades leave unfilled order lifetimes unresolved. |
| Terminal state and optional modes | [Panel crosswalk](analysis_r3/parameter_map.md) · [Round 5 findings](FINDINGS_R5.md) | **Measured terminal pattern.** The traded probes end at their first platform session-close exit. The historical latch implements this pattern. The keyed cause, enabled behavior of the optional modes, and use of the duration and cancellation fields remain unresolved. |

## Behaviour notes

- Coordinate series use partial history at startup and continue to update during open positions and after the historical latch. The 20-bar order minimum adds to the longest coordinate lookback. Regime readiness is separate.
- At the recorded Analyzer settings, the local fill model requires penetration of a limit and bounds a marketable quote's fill to the bar range. It prices market entries at the next open with two ticks of adverse slippage, limited by the high for longs and the low for shorts. Stops can fill on the entry bar. The round 5 local model fills a later open through the stop at that open and applies two ticks of bar-bounded slippage to ordinary stop fills. The C# class delegates these fills to NinjaTrader. [Entry replay](analysis_r5/replay.py#L8) · [Exit model](analysis_r5/market.py) · [Stop gap comparison](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/execution_scores.csv)
- The optional clock filter uses the platform's bar timestamp. The daily cap uses the entry execution's calendar date. The platform session-close exit is separate from both.
- The first historical session-close exit latches entry eligibility off. Real-time entry logic has no such latch. The keyed engine's reason for the terminal pattern remains unknown. [Source](Strategy112Indep.cs#L186)

## Clock and Analyzer setup

The independent class is a single `Strategy112Indep.cs` file for `Documents\NinjaTrader 8\bin\Custom\Strategies\`, compiled through NinjaScript Editor. The recorded Analyzer recipes use US Central, Last, instrument trading hours, break at EOD (the audit's `IsStableSession` flag), no commissions and quantity set by the strategy. Analyzer dates, bar periods and the instrument selection belong to the run recipe. [Analyzer crosswalk](analysis_r3/parameter_map.md#analyzer-and-bar-properties) · [Recorded run recipes](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/RESULT.json)

The class defaults to OnBarClose, Standard order-fill resolution, two ticks of slippage, fill-on-touch off, 20 required bars, a 256-bar default lookback with infinite storage for custom series, GTC, one entry per side with AllEntries and per-entry-execution brackets. Session-close exit is on with the seconds setting at 30. The class keeps trade history in backtests and defaults to WaitUntilFlat and StopCancelClose for real-time start and error handling. [Source defaults](Strategy112Indep.cs#L51)

| Replay | Instrument | Bars | Analyzer dates |
|---|---|---|---|
| Primary | NQ DEC26 | Second 90 | 08/13/2026 to 11/13/2026 |
| Secondary | NQ 12-26 | Minute 2 | 11/01/2025 to 11/13/2026 |

The 8.1.9.1 probes use the same NQ contract, bar periods and date windows. Base keeps the recorded settings. Market sets both offsets to zero. Raw also sets the loss cooldown to zero and disables the regime filter. The raw variants change the settings listed in their respective probe queues. [Base example](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819_112_S90_base/) · [Market example](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819_112_S90_market/) · [Raw example](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819_112_S90_raw/)

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| Warm-up and regime | Otherwise qualifying decisions at bar indexes 119, 120 and 500 | Entry eligibility starts at 120. The configured regime comparison starts at 500. |
| Magnitude level and rise | Prior energy 0.31, current energy 0.32, direction +0.21 and other gates open | Long qualifies even though the prior energy was above 0.30. A current energy of 0.31 with that prior energy fails the rise test. Equality to either threshold fails its level test. |
| Magnitude cap | Weighted sum above 1 before smoothing, or magnitude threshold set to 1 | The EMA input is 1 in the first case. A threshold of 1 bars entries because the EMA cannot exceed the cap. |
| Long limit | Decision close 100.00. Test next-bar lows of 97.00 and 96.75 separately | Quote 97.00. The touch leaves it unfilled and penetration fills it. |
| Short limit | Decision close 100.00. Test next-bar highs of 101.50 and 101.75 separately | Quote 101.50. The touch leaves it unfilled and penetration fills it. |
| Market switch | Qualifying decision with that side's offset set to zero | Market entry. The probe replay uses the next open with two ticks of bar-bounded slippage. |
| Bracket in the local replay | Long fill 100.00 and enough range for full slippage on a regular stop hit | Stop 93.75 and fill 93.25, or target 182.50 if it fills first. |
| Same-bar and clipped stop | Primary keyed rows 1 and 9, with entries supplied | Row 1 stops on its fill bar. Row 9 exits at 30525.00, bounded by the bar high. |
| Stop gap | A later bar opens one tick below a long stop | The round 5 local replay fills at the open. The class uses NinjaTrader's stop API. |
| Cooldown | Losing exit on bar 100 | Earliest new submission on bar 110. It can fill on bar 111. |
| Historical session close | A position survives until the platform closing exit | The native exit carries its standard name. Later historical bars still update indicators, with entries latched off. |

The signal cases follow the C# source. The supplied-entry execution cases use the probe bars and trades. An independent price-unit transcription matches the round 5 replay metrics on all 76 completed runs, including the two recorded runs, over 38 frame and window profiles. [Source](Strategy112Indep.cs#L153) · [Primary keyed trades](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819_112_S90_base/trades.csv) · [Round 5 verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/verification.txt)

## Round 1 local verification (before the native runs)

The native 90-second dump contains 61,479 bars. A separate transcription of the first candidate's formula agrees with that round's replay on all 61,479 signal decisions. All 39 source property defaults match both audit panels. The candidate predicts 32 of 71 successive entries and all 72 exits when given the keyed entries. Its own replay produces 88 trades, with 39 of 72 shared keyed executions including MAE and MFE, for 54.17% recall and 44.32% precision. The replay yields −$7,225 versus −$2,110 in the keyed export, before costs. [Round 1 findings](FINDINGS.md)

The first candidate smoothed the product of recent coil, relative ATR and positive volume excess with an EMA. Its direction used an SMA of the equal mean of ATR-scaled ROC, signed OBV and range-normalized close displacement. [Round 1 readings](analysis/READINGS.md)

## Round 2 revision (2026-11-24)

Natively the first candidate shared 39 of the 72 keyed trades on the 90-second run (88 trades) and 46 of the 96 on the 2-minute run. A second pass started from the keyed build's first order and scored 11,756 replays of fixed readings of the post's magnitude and direction coordinates over four passes. It chose the revision on those same runs.

- Combined hard compression and prior-window ATR and volume excess as an RMS. The WMA had to clear its threshold and rise. Direction used an EMA of equally weighted clipped percentage ROC, signed OBV gap and candle-body vote. Entry eligibility began at index 120 and the gates used level tests.
- Added two-minute session-aligned reconstruction, validated against the native candidate.
- Refined the Python fill price for a fully marketable limit by bounding it to the fill bar range.

NinjaTrader ran this revision on 2026-11-24. It returned 81 trades sharing 44 of the 72 keyed trades on Second 90, and 88 sharing 55 of the 96 on Minute 2. [Round 2 findings and score ledgers](FINDINGS_R2.md)

## Round 3 revision (2026-11-25)

A third pass used NinjaTrader's own 2-minute bar dump and cross-walked the panel's 39 strategy properties to the April post and the March Strategy 108 source. The adaptive, rotation and error-correction settings were off at the recorded defaults. The round scored 1,574 more fixed readings on the same recorded runs.

- Accepted positive energy momentum when either raw RMS magnitude or its WMA rose. It kept the WMA level threshold and the existing direction and volume gates.
- Scored conditional and free-running entry fidelity using both native bar dumps. The local replay retained all 99 executions round 2 shared with the keyed build.
- Included exit-bar extremes in the local session-close excursion calculation, reproducing both round 2 native exports byte for byte.

The *Round 3 native verification* table records this revision. Its local replay shares 49 of 72 and 58 of 96 keyed executions. [Round 3 findings and score ledgers](FINDINGS_R3.md)

## Round 4 revision (2026-11-26)

The keyed build ran in NinjaTrader 8.1.9.1 on November 25. Of 32 requested probes, 22 ran and traded. NinjaTrader refused ten, five on each frame. The refused inputs were compression 0 and 10, direction 0, magnitude 0 and smoothing 1. The 22 completed runs comprise two base, two market and 18 raw probes. The raw probes changed the side switches, compression, magnitude, direction and smoothing. Both base exports match their November 17 keyed trade CSVs byte for byte. The replay uses the native dumps of 61,479 Second 90 bars and 182,579 Minute 2 bars, timestamped at bar close in US Central. [Example side-only probe](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819_112_M2_raw_long/) · [Probe census](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/census.txt) · [Second 90 bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Second90_20260812.csv) · [Minute 2 bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Minute2_20251102.csv)

- Weighted the signed direction components 50/30/20 and kept their EMA. This reading satisfies 1,238 signed positive and 1,359 side-specific negative constraints. Single-side probes support masking the same signed signal. [Direction constraints](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/constraints.txt) · [State audit](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_audit.txt)
- Replaced hard compression and the RMS with a linear compression deficit, square-root expansion of the simple ATR, and unit-clipped volume excess at weights 0.10, 0.20 and 0.70. The short ATR is an SMA of true range. All inputs use current reference windows. The uncapped sum feeds an EMA with a strict level-and-rise test. The standalone volume gate was removed. [Round 4 source](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/Strategy112Indep.cs#L159) · [Simple ATR comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/sma_atr_scores.csv)
- Kept the 39 panel defaults and enforced the probed ranges. Compression is 0.05–1, direction is 0.01–1, magnitude starts at 0.01 and smoothing starts at 2. The independent transcription agrees on every eligible bar across 16 profiles. [Source verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/verification.txt) · [Round 4 findings](FINDINGS_R4.md)

Shared executions match entry and exit times, side, quantity, prices, signal names, P&L, MAE and MFE. The free-running replay follows its own trades. Exact next fills are scored separately, restarting from the preceding keyed exit with the probe's rules, or from warm-up for the first trade. The all-probe row includes base and market probes and counts each base export once. [Round 4 manifest](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json) · [Round 4 per-run ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/per_run.tsv)

| Scope | Keyed trades | Local trades | Shared executions | Exact next fills |
|---|---:|---:|---:|---:|
| Recorded Second 90 | 72 | 72 | 61 | 57 |
| Recorded Minute 2 | 96 | 92 | 85 | 86 |
| 18 raw probes | 1,770 | 1,825 | 1,470 | 1,462 |
| All 22 completed probes | 2,080 | 2,128 | 1,735 | 1,725 |

Both recorded replays reach their keyed terminal exits. All 22 traded probes diverge on entries. Compression at 1 gives the largest count residual, with 88 versus 29 trades on Second 90 and 91 versus 33 on Minute 2. Given the keyed entries, the round 4 local execution model matches prices, exits and excursions on all 2,248 supplied rows, including both recorded exports. [Execution audit](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/census.txt)

Round 4 scored 164,878 fixed-reading evaluations, counting repeated and equivalent ledger rows. The direction constraints leave ROC clipping placement open. The regime constraints leave the SMA reference and readiness edge open. Magnitude normalization, compression and momentum remain unresolved. The trade lists leave the lifetime of unfilled quotes, the cause of the session-close terminal pattern and the optional panel modes unresolved. This round has no new native compilation or Analyzer result for the independent class. [Scoring script](analysis_r4/release.py) · [Ledger counts](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/release.txt) · [Round 4 findings](FINDINGS_R4.md)

## Round 5 revision (2026-11-26)

The keyed build ran 52 new raw probes in NinjaTrader 8.1.9.1 on November 26, using the same two bar dumps. NinjaTrader refused none of the new settings. Forty-six runs traded. Six completed with zero trades at magnitude 1.0 or 2.0, including the two magnitude 1.0 runs with direction at 0.01. The new probes varied the magnitude cutoff, range compression cutoff and lookback, the short ATR and its reference lookback, volume lookback and smoothing. Twelve of them tested magnitude with direction at 0.01. With round 4's captures, there are 74 completed probes and ten earlier refusals. [Example zero-trade probe](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819g_112_M2_raw_dir001_mag1.0/) · [Example lookback probe](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819g_112_S90_raw_CompressionLookback20/) · [Round 5 census](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/census.tsv)

- The round 4 direction reading admits all 5,640 signed raw fills. The threshold audit has 13,378 paired comparisons on jointly observable bars, with 1,459 lower-threshold-only signals and zero higher-threshold-only signals. The default raw runs have 19 Second 90 and 11 Minute 2 adjacent same-side signal pairs. The evidence supports a level test and excludes strict one-bar crossings. [Direction and threshold observations](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/observations.txt) · [Threshold audit](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/thresholds.txt)
- Changes in the separate lookbacks support their assigned inputs, with a close comparison on compression normalization. The compression 0.6 variant exposes fills below the volume and short ATR reference averages. At Second 90 bar 910 the class gives energy 0.080189, below 0.30. A unit-bounded compression term weighted at 0.10 cannot clear the level and rise using the proposed EMA when both other inputs are zero. [Compression 0.6 probe](../../../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819g_112_S90_raw_comp0.6/) · [Witnesses](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/witnesses.txt) · [Lookback comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/selected_window_scores.csv)
- The class takes the square root of the compression deficit and caps combined magnitude at 1 before the EMA. The empty captures constrain the scale. A cap after the EMA also explains the empty captures. The class retains the round 4 direction, warm-up and managed order handling. The local stop model now fills through-stop openings at the open. With entries supplied, its prices, exits and excursions match all 6,118 rows, counting the two recorded exports as well as the probes. [Round 5 source](Strategy112Indep.cs#L159) · [Cap comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_bounded.jsonl) · [Execution comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/execution_scores.csv)

The local comparison uses the same scoring as round 4. Both recorded replays reach their keyed terminal timestamps. Fifteen probe terminal timestamps differ after earlier entry differences. The two recorded runs and all 68 traded probes diverge on entries. All six zero-trade probes agree exactly. [Round 5 manifest](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json) · [Round 5 per-run ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/per_run.tsv)

| Scope | Keyed trades | Local trades | Shared executions | Exact next fills |
|---|---:|---:|---:|---:|
| Recorded Second 90 | 72 | 73 | 61 | 57 |
| Recorded Minute 2 | 96 | 93 | 86 | 87 |
| 18 earlier raw probes | 1,770 | 1,811 | 1,461 | 1,465 |
| 52 new raw probes | 3,870 | 4,410 | 3,001 | 3,037 |
| All 70 raw probes | 5,640 | 6,221 | 4,462 | 4,502 |
| All 74 completed probes, including base and market | 5,950 | 6,527 | 4,729 | 4,767 |

The first differing keyed fill is the Second 90 opening long at 20:03:00 on August 12, 2026. On Minute 2 it is the seventh keyed fill, a short at 09:30:00 on November 3, 2025. Direction passes at both decisions. Rising energy reaches 0.283528 and 0.238785, below 0.30. [Round 5 findings](FINDINGS_R5.md)

Round 5 scored 8,888 fixed-reading evaluations, including repeated and equivalent entries. The chosen rule had the highest raw execution F1 among the tested replays that matched all six empty runs and preserved at least round 4's overlap on both recorded runs. On the expanded raw set, F1 rises from 72.75% to 75.24%. The local trade count falls from 6,640 to 6,221 and shared executions fall from 4,467 to 4,462. The selected reading misses 581 positive and admits 651 negative magnitude labels. These scores describe the probe set used for selection. [Fixed readings](analysis_r5/readings.py) · [Ledger counts and selection](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/release.txt) · [Magnitude decisions](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/selected_decision_scores.csv) · [Round 5 findings](FINDINGS_R5.md)

The keyed magnitude normalization, weight of compression, momentum construction and cap placement remain unresolved. The earlier ambiguities in direction clipping, regime readiness, unfilled quote lifetime and the session-close terminal state remain. No active probe verifies the optional adaptive, rotation, error-correction or MFE-breakeven modes, or the duration control. The round 5 results here come from the bar replay and the independent source transcription. [Round 5 findings](FINDINGS_R5.md) · [Round 5 verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/verification.txt)

## Round 3 native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-25)

The round 3 class compiled in NinjaTrader and ran in the Strategy Analyzer with each keyed run's market, bars, window and parameters. **0 of 2 runs match the keyed build.** The comparison used SHA-256 of each `trades.csv` export. [Round 3 findings](FINDINGS_R3.md) · [Native result record](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/BOX_RESULT_r3v112.json)

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy112Indep` | `doc_Strategy_112_LIC_108v2` | NQ 12-26 | Second 90 | 08/13/2026–11/13/2026 | 87 vs 72 keyed | −$2,730 vs −$2,110 keyed | differs: 87 vs 72 trades, recall 68.06%, precision 56.32% |
| `Strategy112Indep` | `key_Strategy_112_LIC_108v2_key` | NQ 12-26 | Minute 2 | 11/01/2025–11/13/2026 | 96 vs 96 keyed | +$15 vs +$430 keyed | differs: 96 vs 96 trades, recall 60.42%, precision 60.42% |

The round 3 exports are regenerable with the round 3 class and these settings.

## Round 5 native verification

NinjaTrader 8.1.9.1 compiled round 5's class with 0 errors at 06:12 CT on 2026-11-26. The class then ran on the two recorded runs and on all 74 completed keyed probes of rounds 4 and 5, each with the keyed run's own settings. The keyed panel refused the values of 10 further probes, so those have nothing to compare. Neither build trades on six probes. All 70 native exports that hold trades differ from their keyed counterparts. On all 76 comparisons, the native trade count and the number of rows in common with the keyed build equal round 5's local-replay predictions. [Native ledger](../../../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r5v112.json) · [Round 5 predictions](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json)

| Runs | Keyed trades | Class trades | Rows in common | Same export |
|---|--:|--:|--:|---|
| `doc_Strategy_112_LIC_108v2` · Second 90, 08/13/2026–11/13/2026 | 72 | 73 | 61 | no |
| `key_Strategy_112_LIC_108v2_key` · Minute 2, 11/01/2025–11/13/2026 | 96 | 93 | 86 | no |
| 68 probes where either build trades | 5,950 | 6,527 | 4,729 | 0 of 68 |
| 6 probes where neither build trades | 0 | 0 | — | no export on either side |

Rows in common are equal in every exported field except the trade number. The native exports are in the replication folder's `_provenance/results/r5v_*`.
