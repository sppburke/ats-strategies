# Strategy 112 Round 4 findings

> **Superseded (2026-11-30).** The [current class page](../../Strategy112Indep.md) reports the final comparison. This record describes the [round 4 archive](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/).

> **Superseded (2026-11-26).** Round 5 revised this round's class; the [round 5 source](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/Strategy112Indep.cs) records that revision. Round 4's class was not run natively.

**Partial replication.** The revised class shares **61 of 72** recorded Second 90 executions and **85 of 96** recorded Minute 2 executions in the local replay. Round 3 shared 49 and 58. Across the 18 raw exports, the revised rule shares **1,470 of 1,770** executions, including excursions, and predicts **1,462 of 1,770** next entries when given the preceding keyed position history. All 22 successful probes have at least one entry divergence. Both base probes are byte-identical to their November 17 keyed counterparts. [Revised class](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/Strategy112Indep.cs) · [Per-run results](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json) · [Export identity and execution audit](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/census.txt)

## Direction and threshold behavior

The probes isolate a direction reading with **zero violations** over 1,238 observed signed positives and 1,359 side-specific negatives. The negatives come from runs with the same magnitude settings where the oracle was flat and a different direction setting exposed a signal. For the same settings, the unrestricted and single-side runs have zero same-side conflicts on jointly observable bars. This supports computing one signed direction and masking submissions with the side switches. [Direction scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/direction_scores.csv) · [Cross-probe constraints](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/constraints.txt) · [Constraint counts](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_audit.txt)

```text
ROC       = 100 × (Close − Close[ROCPeriod]) / Close[ROCPeriod]
flow      = sign(OBV − SMA(OBV, OBVSmaPeriod))
structure = SMA(sign(Close − Open), BarStructureLookback)
direction = EMA(0.50 × clip(ROC, −1, 1) + 0.30 × flow + 0.20 × structure,
                StateSmoothBars)
```

Longs require direction above `DirectionThreshold` and shorts require direction below its negative. The 50/30/20 proposal gives the post's primary ROC term half the weight and assigns the remaining half in the panel's 0.30 to 0.20 proportions. Percentage ROC and the OBV reference come from the March code. The zero-violation result also holds with clipping after the weighted sum or omitting it. The class keeps the inherited ROC clip. Starting an EMA at the first eligible bar with a zero-padded history misses three positive constraints. [April signal description](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [March statistical engine](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L471) · [Clipping and startup scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_scores.csv)

The raw runs contain 19 Second 90 and 11 Minute 2 consecutive same-side signal pairs on adjacent bars. For example, the Second 90 longs at 21:34:30 and 21:36:00 on August 12 come from adjacent decisions. A strict one-bar crossing of either the magnitude or same-side direction threshold cannot fire on both bars. Lowering magnitude reveals 46 additional Second 90 and 20 additional Minute 2 same-side signals on jointly observable bars, with zero default-only signals there. Lowering direction similarly exposes 21 and 36 additional signals. Both low-magnitude runs end on an earlier session-close exit. Their smaller full-run trade counts are consistent with a level test and a changed position path. [Threshold witnesses](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_audit.txt)

## Magnitude reading implemented

The selected reading uses an additive compression term, a square-root ATR expansion term, and clipped relative volume, then requires the EMA to clear the magnitude threshold and rise over its prior value. It starts updating the coordinates at bar zero. Entry eligibility starts at the longest coordinate lookback plus the Analyzer's 20 required bars. There is no additional raw-volume gate in this reading. [Source](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/Strategy112Indep.cs) · [SMA ATR scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/sma_atr_scores.csv) · [End-to-end follow-up scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/replay_followup_scores.jsonl)

```text
rangeRatio = (High − Low) / SMA(High − Low, CompressionLookback)
coil       = max(0, 1 − rangeRatio / CompressionThreshold)
ATR        = SMA(TrueRange, ATRLookback)
expansion  = sqrt(max(0, ATR / SMA(ATR, ATRAvgLookback) − 1))
surge      = clip(Volume / SMA(Volume, VolumeLookback) − 1, 0, 1)
energy     = EMA(0.10 × coil + 0.20 × expansion + 0.70 × surge, StateSmoothBars)
```

The fixed weight proposal uses 0.20 for expansion, 0.30 minus 0.20 for compression, and the complement of 0.30 for volume. These are interpretations of the published components with fixed panel-derived weights. The weights, transform, and smoother remain hypotheses about the keyed magnitude implementation. The selected rule has 277 missed or extra magnitude decisions on bars where the direction reading supplies the other gate. It has the highest aggregate raw execution overlap among the full replays. A unit cap on the combined magnitude ties it on these exports. [Magnitude constraint scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/sma_atr_scores.csv) · [Interaction scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/interaction_scores.csv) · [End-to-end follow-up scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/replay_followup_scores.jsonl)

- On Second 90, the first keyed raw order is submitted at bar 120 on August 12 at 20:01:30 Central. The replica has direction **+0.219429** and rising energy **0.283528**, below **0.30**. Its first raw fill is at 20:04:30 versus 20:03:00 keyed. With base limit settings its first fill is at 21:34:30. [Opening-bar verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/verification.txt) · [First differing rows](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json)
- On Minute 2, the first raw submission at bar 132 qualifies. The selected rule reproduces four opening raw rows and six opening base rows. The first raw residual is a premature 00:50 short on November 3. The next keyed fill is the 01:08 short. [First differing rows](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json)
- The compression threshold of 1 is the strongest residual. At that setting the model predicts 88 Second 90 and 91 Minute 2 trades, versus 29 and 33 keyed. Missing or extra early entries leave the model flat at the keyed terminal liquidation and it continues until its own first session-close exit. Second 90 with smoothing 2 similarly ends one session later. [Per-run cutoff and entry comparisons](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/per_run.tsv)

## Execution and restored settings

All 22 successful probes and both recorded exports end at their first `Exit on session close`. With the entries supplied, the inherited close-offset limit and next-open market models match every recorded entry price. Fill-relative brackets and bar-bounded slippage recover **2,248 of 2,248** execution and MAE/MFE pairs, counting both recorded exports. A smooth-10 Second 90 trade distinguishes two stop-gap readings. A long enters at 29760.50, the stop is 29754.25, and the next bar opens at 29753.75. The keyed stop fills at 29753.75, the stop less two ticks. Applying two further ticks from that bar's open predicts 29753.25. The C# class uses NinjaTrader's brackets. [Execution audit](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/census.txt)

The ready-only contrarian regime SMA agrees on all 206 positive and 288 negative regime constraints. Those negatives are simultaneously observable flat bars at which a raw export exposes an otherwise usable signal. Current and prior SMA, activated at index 499 or 500, tie on these constraints. The class retains the Round 3 choice of current SMA from index 500 and a ten-bar post-loss pause under the base settings. The base replays reach both keyed cutoffs. Because the entries differ, the restored settings do not yield equal trade lists. [Regime scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_scores.csv) · [Base results](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json)

## Per-run results

Each cell is **predicted count / keyed count, with shared executions in parentheses**. Shared rows require time, side, quantity, prices, signal names, realized P&L, MAE and MFE to agree. The manifest also gives the first divergence, matching prefix, conditional entry counts, and both terminal exits. [Detailed manifest](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/RESULT.json)

| Probe | Second 90 | Minute 2 |
|---|---:|---:|
| Base and November 17 recorded run | 72 / 72 (61) | 92 / 96 (85) |
| Market entries | 38 / 36 (28) | 101 / 106 (91) |
| Raw | 132 / 140 (114) | 90 / 95 (86) |
| Raw, longs only | 79 / 76 (67) | 235 / 255 (213) |
| Raw, shorts only | 107 / 120 (99) | 51 / 53 (49) |
| Raw, compression 0.05 | 131 / 136 (110) | 90 / 94 (85) |
| Raw, compression 1 | 88 / 29 (18) | 91 / 33 (21) |
| Raw, direction 0.01 | 63 / 68 (57) | 113 / 115 (103) |
| Raw, magnitude 0.01 | 50 / 61 (49) | 42 / 39 (32) |
| Raw, smoothing 2 | 48 / 31 (28) | 131 / 137 (113) |
| Raw, smoothing 10 | 206 / 207 (159) | 78 / 81 (67) |

On both frames the Analyzer refused compression 0 and 10, direction 0, magnitude 0, and smoothing 1. Their ten trade files were skipped. The revised class keeps the 39 property names and defaults and enforces the four probed range constraints. No probe activates the adaptive, rotation, error-correction or MFE-breakeven options. The trades also give limited evidence on unfilled limit lifetimes and the underlying reason for the session-close cutoff. [Panel and C# verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/verification.txt) · [Refusals](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/census.txt)

## Score ledgers and reproduction

The analysis logs **164,878 scored evaluations**, counting each ledger row. This includes repeated formulas across stages and algebraically equivalent configurations. The comparisons measure fidelity on this probe set. Candidate selection consumes that same evidence, so the scores do not estimate future trade fidelity. The tests use periods and cutoffs from the panel or March source, including the March ROC level and fixed arithmetic combinations of the documented values. No numeric parameter was optimized against a trade list. [Ledger counts](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/release.txt)

| Pass | Evaluations | Ledger |
|---|---:|---|
| Initial magnitude constraints with direction inferred from companion probes | 44,000 | [Scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/magnitude_scores.csv) |
| Independent direction readings | 25,600 | [Scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/direction_scores.csv) |
| Energy once direction is fixed | 73,575 | [Scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/energy_scores.csv) |
| Clipping and fixed weighting follow-up | 16,320 | [Scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/clipping_scores.csv) |
| Alternative references and startup | 1,635 | [Normalization](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/normalization_scores.csv) · [Startup](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/startup_scores.csv) |
| Interactions and simple ATR follow-up | 3,636 | [Interactions](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/interaction_scores.csv) · [Simple ATR](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/sma_atr_scores.csv) |
| Direction clip/startup, regime, and bracket gap readings | 32 | [State](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/state_scores.csv) · [Brackets](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/census.txt) |
| Full replays, including the preliminary shortlist | 80 | [Preliminary](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/replay_rank.txt) · [Main](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/replay_scores.jsonl) · [Follow-up](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/replay_followup_scores.jsonl) |

Python 3.10 or later and its standard library regenerate the main ledgers from this directory. The long grids can be run independently. The preliminary replay log retains each of its reading definitions and aggregate scores. A separate source transcription agrees on every eligible bar across 16 signal profiles. The Round 3 control also reproduces its 87 and 96 saved native execution and excursion rows. Round 4 has no new native compilation or Analyzer run. [Verification](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R4_112/analysis/verification.txt)

```bash
python3 -B analysis/census.py > analysis/census.txt
python3 -B analysis/probe_constraints.py > analysis/constraints.txt
python3 -B analysis/screen.py m
python3 -B analysis/screen.py d
python3 -B analysis/energy.py
python3 -B analysis/targeted.py
python3 -B analysis/followup.py
python3 -B analysis/interactions.py
python3 -B analysis/sma_atr.py
python3 -B analysis/state_audit.py > analysis/state_audit.txt
python3 -B analysis/compare.py > analysis/replay_rank_new.txt
python3 -B analysis/compare.py followup > analysis/replay_followup_rank.txt
python3 -B analysis/release.py > analysis/release.txt
python3 -B analysis/verify_source.py > analysis/verification.txt
```
