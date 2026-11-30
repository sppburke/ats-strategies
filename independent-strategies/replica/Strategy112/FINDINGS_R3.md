# Strategy 112 round 3 findings

> **Superseded (2026-11-30).** The [current class page](../../Strategy112Indep.md) reports the final comparison. This record describes the [round 3 archive](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/).

> **Superseded (2026-11-26).** Rounds 4 and 5 ([FINDINGS_R4.md](FINDINGS_R4.md), [FINDINGS_R5.md](FINDINGS_R5.md)) revised the class again; the [round 5 source](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R5_112/Strategy112Indep.cs) records that revision.

> **Native results (2026-11-25).** NinjaTrader ran this round's class on the runs below; none of the exports is byte-identical to the keyed build's.
>
> | Run | Keyed export | Trades (class / keyed) | Keyed trades taken | Precision |
> |---|---|--:|--:|--:|
> | `rep_Strategy112Indep_Sec90_r3v_0` | `doc_Strategy_112_LIC_108v2` | 87 / 72 | 68.06% | 56.32% |
> | `rep_Strategy112Indep_Min2_r3v_1` | `key_Strategy_112_LIC_108v2_key` | 96 / 96 | 60.42% | 60.42% |

**Partial replication.** The revised class reproduces **49 of 72** keyed executions on Second 90 and **58 of 96** on Minute 2 in local replay. It retains every execution Round 2 shared with the oracles and adds five and three, respectively. The two modeled exports still differ from their keyed CSVs. [Revised class](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/Strategy112Indep.cs) · [Result manifest](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/RESULT.json) · Replay and source verification (`replica/Strategy112/analysis_r3/verification.txt`, regenerable, not committed)

| Run | Keyed trades | Round 2 native, shared / total | Round 3 predicted, shared / total | Round 2 conditional | Round 3 conditional | Byte-exact opening rows, Round 3 |
|---|---:|---:|---:|---:|---:|---:|
| Second 90 | 72 | 44 / 81 | **49 / 87** | 33 / 72 | **37 / 72** | 3 |
| Minute 2 | 96 | 55 / 88 | **58 / 96** | 53 / 96 | **54 / 96** | 1 |

A shared execution matches time, side, quantity, prices, order names, profit, MAE and MFE. Instrument, commission, points and mode use the captured export format and settings. Shared executions can occur at different trade ordinals. Conditional scoring starts from each preceding keyed exit plus the loss cooldown, with the opening trade scored from the strategy warm-up. It compares the first predicted fill up through the corresponding keyed fill. Free-running scoring advances from the candidate's own fills and exits and halts on its own first session-close exit. Second 90 conditional ledger (`replica/Strategy112/analysis_r3/Sec90_conditional.csv`, regenerable, not committed) · Minute 2 conditional ledger (`replica/Strategy112/analysis_r3/Min2_conditional.csv`, regenerable, not committed)

## What the source and trades establish

The two Analyzer readbacks have **57 permitted PDEX fields** each, including 39 strategy properties and 18 Analyzer and bar properties. They also have three selector controls. All strategy defaults match, including the disabled adaptive, rotation and error-correction branches. The crosswalk maps every captured field and the March engine's corresponding computations. The 112 catalog links the April post and a protected download. The open W4 strategy carrying the 108v2 name explicitly retains the older four-gate engine. The April text supplies the two coordinates, their components and a positive energy-momentum condition. It leaves the normalization, weights, smoothing and momentum formula unspecified. [Panel and March crosswalk](analysis_r3/parameter_map.md) · Panel readbacks (`replica/Strategy112/analysis_r3/panel.tsv`, regenerable, not committed) · [April post](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [W4 source note](../../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy108v2_A_Enhanced.cs#L24)

Every keyed fill in both native bar dumps has a one-bar placement at the previous close plus the signed panel offset, with strict penetration and range-bounded fill pricing. Given those entries, the replay also reproduces **168/168 exits and excursion pairs**. The native Round 2 final 90-second short isolates an excursion accounting detail. Its exit bar reaches 29938.25 against entry at 29931.00, producing the recorded $145 MAE, while omitting that bar gives $80. Including the exit bar's extremes for session-close exits reproduces all four terminal trade excursion pairs across the keyed and native Round 2 exports. The Python model with that change serializes both Round 2 native exports byte for byte. NinjaTrader still handles fills and excursions in the C# class. Execution and excursion checks (`replica/Strategy112/analysis_r3/diagnostics.txt`, regenerable, not committed) · Byte comparisons (`replica/Strategy112/analysis_r3/verification.txt`, regenerable, not committed)

| Fixed submission-bar test | Second 90 accepted | Minute 2 accepted |
|---|---:|---:|
| Volume above current SMA(20) | 72 / 72 | 96 / 96 |
| Volume above prior SMA(20) | 72 / 72 | 96 / 96 |
| Current range / SMA(range, 50) below 0.40 | 0 / 72 | 0 / 96 |
| At least one such compression in the last 5 bars including current | 8 / 72 | 10 / 96 |
| ATR above its current SMA(50) | 44 / 72 | 63 / 96 |
| Raw ROC sign agrees | 58 / 72 | 79 / 96 |
| Raw OBV minus SMA(100) sign agrees | 71 / 72 | 96 / 96 |
| Sign of EMA(5) of OBV votes agrees | 72 / 72 | 96 / 96 |
| Ready-only contrarian SMA(500) | 72 / 72 | 96 / 96 |
| Partial-history contrarian SMA(500) | 67 / 72 | 90 / 96 |
| Ready-only contrarian EMA(500) | 65 / 72 | 89 / 96 |

A hard current compression prerequisite and a hard current ATR-expansion prerequisite each conflict with keyed fills. Raw ROC sign also fails as a standalone side gate. The contrast between OBV and ROC supports persistent flow as a direction input, but the standalone smoothed OBV sign and volume/regime controls still admit many executable opportunities before the keyed fills. The exact guard and component scores are in the diagnostics. Standalone scores and bar traces (`replica/Strategy112/analysis_r3/diagnostics.txt`, regenerable, not committed)

## Revised entry reading

The Round 2 magnitude is the root mean square of the hard range-compression vote, positive ATR excess over its prior SMA and positive volume excess over its prior SMA. The energy level is its WMA over StateSmoothBars. Direction is the EMA of the equal mean of clipped ROC percent, the signed OBV-versus-SMA vote and the average signed candle-body vote. The revision keeps those coordinates and accepts positive momentum when **either the raw magnitude or its WMA rises** from the previous bar. The WMA still has to exceed 0.30, direction has to clear ±0.20 and volume has to exceed its SMA. Native managed orders, brackets, cooldown, warm-up, regime check and the historical session-close stop condition retain their Round 2 behavior. [Entry implementation](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/Strategy112Indep.cs#L159)

The change recovers the third Second 90 execution. At bar 247 on August 12 at 23:12:00 Central, raw energy rises from **0.346044** to **0.444844** even as its WMA falls from **0.372821** to **0.320417**. Direction is **+0.459263**, and volume is **1.647597** times its SMA. The close of 30186.75 sets a 30183.75 long limit. Bar 248 trades down to 30183.00, filling the long at 23:13:30. Round 2 residual trace (`replica/Strategy112/analysis_r3/diagnostics.txt`, regenerable, not committed)

## First remaining divergences

All timestamps are US Central. In both cases the conditional replay finds no executable order from the preceding keyed exit and its cooldown through the expected fill bar.

| Quantity | Second 90, fourth keyed trade | Minute 2, second keyed trade |
|---|---:|---:|
| First bar eligible after preceding loss | 259 | 145 |
| Keyed decision bar and time | 270, 2026-08-12 23:46:30 | 190, 2025-11-02 23:22:00 |
| Decision OHLC | 30178.00 / 30185.75 / 30172.75 / 30182.25 | 27111.25 / 27111.25 / 27103.25 / 27104.50 |
| Current range / SMA | 2.336029 | 1.427297 |
| ATR / prior ATR mean | 1.327461 | 0.982124 |
| Volume / current and prior volume means | 1.398390 / 1.424180 | 1.458465 / 1.464968 |
| ROC percent / OBV gap / body vote | +0.035630 / +362.30 / +0.20 | −0.085706 / −346.56 / −0.80 |
| Raw energy, prior → current | 0.141020 → 0.309386 | 0.432818 → 0.268449 |
| WMA energy, prior → current | 0.143913 → **0.196399** | 0.276428 → **0.295511** |
| EMA direction | +0.343439 | −0.369373 |
| Recovered limit and fill | Long 30179.25, bar 271 at 23:48:00, low 30178.75 | Short 27106.00, bar 191 at 23:24:00, high 27110.00 |

On Second 90 the raw magnitude clears 0.30 and both momentum measures rise. The WMA level still fails. The replica next quotes a long from bar 290, where WMA is **0.982357**, raw energy is **0.929261**, and direction is **+0.648515**. That order fills at 30214.50 on August 13 at 00:18:00. On Minute 2 the WMA rises and direction clears its threshold, but the WMA level falls short by **0.004489**. The replica next quotes a short from bar 208, where WMA is **0.376726** and direction is **−0.202018**. That order fills at 27112.75 on November 3 at 00:00:00. The regime check is still warming up at all four decision bars. Exact bar comparisons (`replica/Strategy112/analysis_r3/verification.txt`, regenerable, not committed)

## Readings and remaining ambiguity

Round 3 scored **1,545 complete rule configurations** and **29 standalone diagnostic readings** on both runs, for **1,574 logged readings**. The complete ledgers record target eligibility, premature predictions, conditional matches, free-running size and overlap, exact opening prefix and last exit. The formulas and eligibility checks are in the generating scripts. The search uses panel periods and thresholds, the March ROC gate scale, and mathematical operations such as unit clipping, rank weights and means. It fits no numeric settings. The large number of comparisons against the same two runs weakens the evidence from any winning score, including the selected one. There is no independent validation sample.

| Pass | Readings | Coverage |
|---|---:|---|
| Coordinate and guard comparisons | 816 | Fixed magnitude and direction hypotheses, with component screens and follow-up pairings. Includes volume references and regime guards. |
| Bounded and release-sensitive energy | 678 | Bounded norms, maximum component, compression boosts and alternative raw/smoothed level checks. |
| Early residuals | 51 | Alternative coil terms using Round 2 energy units and the same direction window. |
| Standalone diagnostics | 29 | Hard guards and component ablations, scored with both conditional and free-running metrics. |

Coordinate scores (`replica/Strategy112/analysis_r3/scores.csv`, regenerable, not committed) · Bounded and release scores (`replica/Strategy112/analysis_r3/followup_scores.csv`, regenerable, not committed) · Early residual scores (`replica/Strategy112/analysis_r3/residual_scores.csv`, regenerable, not committed) · Diagnostic scores (`replica/Strategy112/analysis_r3/diagnostics.txt`, regenerable, not committed)

Eight complete readings recover both original opening divergences in free-running replay. Two are volume-only direction/smoothing combinations with equivalent formulas and an August 14 premature session-close halt. Six use a smaller soft range-deficit contribution and halt the Second 90 run on August 17 or 18, days before the keyed cutoff. The highest conditional reading reaches **51/72** and **71/96** after substituting a compression-boosted, Wilder-smoothed product of relative ATR and clipped volume excess. It misses the second 90-second trade and extends the Minute 2 run to December 1. I selected the minimal momentum change that improved conditional and free-running fidelity on both runs while retaining both Round 2 opening prefixes, cutoffs and all 99 previously shared executions. Its remaining conditional misses comprise 20 premature fills and 15 no-fills on Second 90, and 25 premature fills and 17 no-fills on Minute 2. Primary ranking (`replica/Strategy112/analysis_r3/ranked.txt`, regenerable, not committed) · Release ranking (`replica/Strategy112/analysis_r3/followup_ranked.txt`, regenerable, not committed) · Opening-divergence alternatives (`replica/Strategy112/analysis_r3/residual_ranked.txt`, regenerable, not committed)

The exports constrain which submitted orders filled. Under the one-bar placement model, **295** and **146** modeled flat, warm pre-target bars have no executable limit on either side. Signals at those bars can be invisible in a completed-trade list. Two Second 90 fills also admit an older quote within the applicable panel lifetime and conditional window. Both panels set BarStructureLookback and StateSmoothBars to five, so replacing one with the other at a five-bar operation would give identical series on these inputs. Disabled paths and cancelled orders supply no additional observations. These ambiguities, the undocumented coordinate scale and momentum rule, and the measured failures prevent identification of an exact entry rule from the supplied evidence. Placement and observability counts (`replica/Strategy112/analysis_r3/verification.txt`, regenerable, not committed)

## Expected native outcome

- **Second 90** should produce 87 trades, with 49 shared keyed executions and three byte-identical opening rows. The model's terminal short enters on August 27 at 15:48:00 and exits at 16:00:00, matching the keyed last execution. Predicted Second 90 trade list (`replica/Strategy112/analysis_r3/Sec90_predicted_trades.csv`, regenerable, not committed)
- **Minute 2** should produce 96 trades, with 58 shared executions and one byte-identical opening row. The model reaches the keyed November 27 12:00:00 cutoff with a different final entry. Predicted Minute 2 trade list (`replica/Strategy112/analysis_r3/Min2_predicted_trades.csv`, regenerable, not committed)

These projections come from the native bar dumps. An independent transcription of the revised C# agrees on every executable decision in both dumps. Compilation and revised execution in NinjaTrader 8.1.7.2 are unverified in this workspace. [Orchestrator's note: they have since been run (see the note at the top), and both native exports are byte-identical to this pass's predicted trade lists, `Sec90_predicted_trades.csv` and `Min2_predicted_trades.csv`.] Source transcription and verification (`replica/Strategy112/analysis_r3/verification.txt`, regenerable, not committed)

## Reproduce

Run from the Round 3 directory with Python 3.10 or later and its standard library.

```bash
python3 -B analysis_r3/panel.py > analysis_r3/panel.tsv
python3 -B analysis_r3/diagnose.py > analysis_r3/diagnostics.txt
python3 -B analysis_r3/score.py > analysis_r3/ranked.txt
python3 -B analysis_r3/followup.py > analysis_r3/followup_ranked.txt
python3 -B analysis_r3/residual.py > analysis_r3/residual_ranked.txt
python3 -B analysis_r3/report.py > analysis_r3/verification.txt
```
