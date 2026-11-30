# Strategy 112 Round 5 findings

> **Superseded (2026-11-30).** The [current class page](../../Strategy112Indep.md) reports the final comparison. This record describes the [round 5 archive](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/).

> **Native results (2026-11-26).** NinjaTrader 8.1.9.1 ran this round's class on the two recorded runs and on all 74 completed keyed probes. On all 76 comparisons the native trade count and the number of rows in common with the keyed build equal this round's replay predictions. All 70 native exports that hold trades differ from the keyed ones: the class shares 61 of 72 and 86 of 96 keyed trades on the recorded runs and 4,729 of 5,950 over the 68 traded probes. Neither build trades on the other six probes. [Native ledger](../../../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_r5v112.json)

**Partial replication.** The revised class reproduces **61 of 72** recorded Second 90 executions and **86 of 96** recorded Minute 2 executions in the native-bar replay. Round 4 reproduced 61 and 85. All six zero-trade probes replay exactly. Entry decisions still differ in **all 68 traded probes** and both recorded runs. The complete run manifest includes each first differing execution, the first mismatch given the keyed position history, and both terminal exits. [Strategy112Indep.cs](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/Strategy112Indep.cs) · [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json) · [Per-run table](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/per_run.tsv)

| Scope | Keyed trades | Replica trades | Shared executions | Exact next fills given keyed history |
|---|---:|---:|---:|---:|
| Recorded Second 90 | 72 | 73 | 61 | 57 |
| Recorded Minute 2 | 96 | 93 | 86 | 87 |
| 18 earlier raw probes | 1,770 | 1,811 | 1,461 | 1,465 |
| 52 Round 5 raw probes | 3,870 | 4,410 | 3,001 | 3,037 |
| All 70 raw probes | 5,640 | 6,221 | 4,462 | 4,502 |

Shared executions include time, side, quantity, prices, order names, profit, MAE and MFE. Next-fill scoring restarts from the preceding keyed exit and uses the run's cooldown and fill rules. Free-running replays use their own position histories. The two earlier base exports match the November 17 recorded trade CSVs byte for byte. [Execution census](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/census.tsv) · [Replay ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_bounded.jsonl)

## Direction, thresholds, and momentum

The Round 4 signed direction reading admits all **5,640** observed raw fills in their recorded direction, including every smoothing and near-open direction probe. At the same magnitude settings, raw runs with different side or direction switches have zero contradictory labels on bars observable in both runs and eligible under their direction settings. The analysis uses only flat decision bars through each traded run's terminal exit. The level comparisons deduplicate observations by frame, coordinate settings, magnitude threshold and bar. They give **4,728 positive** and **79,436 negative** magnitude labels. [Actionable labels](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/observations.txt) · [Verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/verification.txt) · [Round 4 findings](FINDINGS_R4.md)

There were **13,378** jointly observable comparisons at ordered magnitude thresholds. There were **1,459** lower-only positives and zero higher-only positives. This supports an above-threshold level with an additional momentum condition. A strict crossing of the magnitude threshold on the preceding bar cannot explain the **19** Second 90 and **11** Minute 2 adjacent same-side signal pairs in the default raw runs. A strict same-side direction crossing fails on the same pairs. Smoothing the magnitude and requiring it to rise from the prior bar works better than strict crossing in the fixed screens. The rise condition still has observable counterexamples with the implemented components. [Threshold counts](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/thresholds.txt) · [Adjacent-bar witnesses](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/observations.txt) · [Smoothing and gate scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/refine_scores.csv)

Every Round 5 capture has an empty `param_mismatch`. The six magnitude 1.0 or 2.0 runs have `status: no_trades` and zero dumped executions. The ten earlier parameter refusals were excluded before opening trade lists. The uncapped Round 4 reading predicts a short on Minute 2 on April 22 at 19:22 Central in both magnitude 1.0 runs. Capping the signal at one before or after the EMA removes both predictions. The empty runs establish the absence of executable signals at these settings and leave the keyed cap placement unresolved. [Capture census](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/census.tsv) · [Uncapped replay](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_baseline.jsonl) · [Cap comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_capped.jsonl) · [Cap placement](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_bounded.jsonl)

## Lookback assignments and compression witnesses

The lookback changes produce differences even when the keyed runs are both flat and the assumed direction gate is open for both. The table counts those changes relative to the earlier default raw probe. The final two columns score the implemented parameter assignment and the control that holds the affected magnitude input at its default. Swapping lookbacks also worsens agreement for each property tested. The best swaps and the direct mapping are close enough on compression to leave its exact normalization uncertain. [Paired bars](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/windows.tsv) · [Selected window scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/selected_window_scores.csv) · [Round 4 window controls](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/window_scores.csv)

| Property | Assigned operation | Keyed switches | Reproduced switches | Variant label disagreements with panel value / fixed default |
|---|---|---:|---:|---:|
| `CompressionLookback` | SMA of high minus low | 4 | 2 | 68 / 69 |
| `ATRLookback` | Short true-range SMA | 111 | 31 | 78 / 101 |
| `ATRAvgLookback` | SMA of the short ATR | 81 | 28 | 51 / 72 |
| `VolumeLookback` | SMA of volume | 141 | 100 | 53 / 146 |
| `StateSmoothBars` | EMA of magnitude | 345 | 260 | 123 / 396 |
| `CompressionThreshold` | Cutoff of the relative range term | 50 | 7 | 124 / 131 |

The lookback 20 compression probe exposes a Second 90 signal at bar 889. The relative range is **0.3550** with the default 50 bars and **0.2872** with 20 bars. Bar 4200 gives a complementary witness. Its current range is over three times its mean, but a recent range ratio of **0.3329** under the default window becomes at least **0.4011** over the corresponding last ten bars under the 20-bar window. The default run enters and the shorter-window run is flat there. Some compression effects therefore depend on preceding bars. The compression 0.6 probe also exposes bar 910 on Second 90 and bar 682 on Minute 2. At both bars, current volume and the candidate short ATR are below their respective averages. A hard above-average current-volume gate conflicts with these fills and with 17 low-threshold default-compression fills. [Compression witnesses](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/witnesses.txt) · [Standalone gate scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/standalone_scores.csv)

Bar 910 rules out exact fidelity for the inherited small compression contribution under a rising EMA. For an EMA to rise and exceed 0.30, its current input must exceed 0.30. The positive-excess ATR and volume terms are both zero there, so a unit-bounded compression term weighted by 0.10 can supply at most 0.10. The revised reading gives energy **0.080189** and misses the keyed entry. The evidence requires either more magnitude on that bar from compression or another component, or a different level and momentum construction. At compression 0.6 bar 163 also changes from a default negative into a positive even though its current range ratio is **1.5434**. This is consistent with the earlier compression readings feeding the smoother. [Compression witnesses](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/witnesses.txt) · [Per-run comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json)

## Implemented magnitude and recorded residuals

The class retains the fixed Round 4 direction, loss cooldown, ready-only contrarian regime SMA and managed orders. The selected magnitude uses a square-root compression deficit and caps the combined score before smoothing. It updates from bar zero. The implemented coefficients are the Round 4 fixed proposals derived from panel levels. The number 0.10 is 0.30 minus 0.20, and 0.70 is one minus 0.30. [Class signal code](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/Strategy112Indep.cs#L160) · [April description](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [March range and ROC definitions](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L471)

```text
relative range = (High − Low) / SMA(High − Low, CompressionLookback)
compression    = sqrt(max(0, 1 − relative range / CompressionThreshold))
ATR            = SMA(TrueRange, ATRLookback)
expansion      = sqrt(max(0, ATR / SMA(ATR, ATRAvgLookback) − 1))
surge          = clip(Volume / SMA(Volume, VolumeLookback) − 1, 0, 1)
raw magnitude  = min(1, 0.10 × compression + 0.20 × expansion + 0.70 × surge)
energy         = EMA(raw magnitude, StateSmoothBars)
magnitude gate = energy > MagnitudeThreshold and energy > prior energy

ROC            = 100 × (Close − Close[ROCPeriod]) / Close[ROCPeriod]
flow           = sign(OBV − SMA(OBV, OBVSmaPeriod))
structure      = SMA(sign(Close − Open), BarStructureLookback)
direction      = EMA(0.50 × clip(ROC, −1, 1) + 0.30 × flow + 0.20 × structure,
                     StateSmoothBars)
```

I selected the highest raw execution F1 among replays that reproduced the six empty runs and preserved at least the Round 4 overlap on each recorded run. F1 is twice the number of shared executions divided by the sum of keyed and replica counts. The revision reaches **75.24%** raw execution F1 versus **72.75%** for Round 4 on the expanded set. The overall overlap drops from 4,467 to 4,462 while the replica count drops from 6,640 to 6,221. Other readings fit more of the actionable magnitude labels but give worse free-running results under that selection rule. The class's rule misses **581** positive labels and admits **651** negative labels. [Selected decision score](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/selected_decision_scores.csv) · [Selection and ledger count](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/release.txt) · [End-to-end scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/replay_followup.jsonl)

| Run | First differing keyed fill, Central | Replica result |
|---|---|---|
| Recorded Second 90 | August 12, 2026 at 20:03:00, long | Direction passes at **+0.219429**. Energy rises to **0.283528**, below **0.30**. The first simulated limit fill is at 21:34:30. |
| Recorded Minute 2 | November 3, 2025 at 09:30:00, short, after six matching opening rows | Direction passes at **−0.496697**. Energy rises to **0.238785**, below **0.30**. The next simulated fill is at 17:04:00. |
| Minute 2, raw direction 0.01 and magnitude 0.05 | November 2, 2025 at 21:04:00, short | Energy is **0.081773** and above the threshold, but falls from **0.088723**. The replica starts at 21:18:00. |
| Minute 2, raw magnitude 0.50 | November 3, 2025 at 08:36:00, long | The replica admits an earlier short at 00:32:00 with energy **0.538345**. It liquidates at session close on November 27, while the keyed run continues to December 26. |

Both recorded replays reach their keyed terminal timestamps. Across the probes, 15 first session-close timestamps differ because earlier missing or extra entries change which session ends with an open trade. The per-run manifest gives the first free-running and conditional divergences, including the candidate energy, prior energy, direction and thresholds where applicable. [Per-run table](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/per_run.tsv) · [Decision and fill details](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json)

## Execution and verification

Given the keyed entries, the local model reproduces all **6,118** entry prices, exits and excursion pairs. The three new exports of a Second 90 stop at 01:03 Central on August 13 distinguish the stop-gap readings. The long stop was one tick above the open. The keyed fill is the open, whereas two ticks of slippage from the stop would fill one tick below the open. Applying two ticks from the open also differs. For the supplied bars, filling through-stop openings at the open and applying bar-bounded slippage to regular stop fills reproduces every supplied exit. The C# uses the standard NT8 order APIs for this execution. [Execution scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/execution_scores.csv) · [Run census](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/census.tsv)

The class preserves all 39 panel properties and defaults. An independent price-unit transcription reproduces the analysis metrics on all **76 completed runs**, including the recorded runs, over 38 frame and window profiles. Native NT8 8.1.9.1 compilation and Analyzer execution were unavailable here. The exact compression and ATR normalization, momentum construction, origin of the historical terminal latch, pending-limit lifetime, and inactive adaptive or rotation settings remain unresolved. [Verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/verification.txt) · [Manifest](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/RESULT.json)

## Reproduce the ledgers

The **8,888 scored evaluations** count score rows, including repeated and equivalent readings in different passes. Each file records the fixed reading and its score. The scripts use the captured panel windows, the March source definitions, inherited Round 4 weights and fixed arithmetic readings such as equal shares, powers, unit clipping and weighted means. They use the trade lists to score these readings without fitting numeric coefficients. Core screens use the default lookback profile and the lowest compression probe. Full screens apply every nonempty raw profile. The finalized replay also covers the six empty runs over the available bar history and restores the base panel settings. [Ledger counts](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/analysis/release.txt) · [Fixed reading definitions](analysis_r5/readings.py)

Run from this directory with Python 3.10 or later and its standard library.

```bash
python3 -B analysis/census.py
python3 -B analysis/study.py > analysis/observations.txt
python3 -B analysis/witnesses.py > analysis/witnesses.txt
python3 -B analysis/screen.py
python3 -B analysis/refine.py screen
python3 -B analysis/refine.py interventions
python3 -B analysis/alternatives.py offset
python3 -B analysis/alternatives.py roles
python3 -B analysis/special.py core
python3 -B analysis/special.py all
python3 -B analysis/final_screen.py core
python3 -B analysis/final_screen.py all
python3 -B analysis/coil.py
python3 -B analysis/geometry.py core
python3 -B analysis/geometry.py all
python3 -B analysis/backtest.py baseline > analysis/replay_baseline.txt
python3 -B analysis/backtest.py followup > analysis/replay_followup.txt
python3 -B analysis/backtest.py capped > analysis/replay_capped.txt
python3 -B analysis/backtest.py bounded > analysis/replay_bounded.txt
python3 -B analysis/window_audit.py > analysis/thresholds.txt
python3 -B analysis/verify.py > analysis/verification.txt
python3 -B analysis/release.py > analysis/release.txt
```
