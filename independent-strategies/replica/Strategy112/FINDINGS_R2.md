# Strategy 112 round 2 findings

> **Superseded (2026-11-30).** The [current class page](../../Strategy112Indep.md) reports the final comparison. This record describes the [round 2 archive](../../../../ats-strategies-backtests/2026-11-24-replication/round2/R2_112/).

> **Native results.** This is the round-2 research record, written before NinjaTrader ran its class. NinjaTrader ran the round-2 class on 2026-11-24: 81 trades sharing 44 of the 72 keyed trades on Second 90, and 88 sharing 55 of the 96 on Minute 2. Round 3 (2026-11-25) revised the class again; the [round 3 native ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/BOX_RESULT_r3v112.json) records that revision. Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Partial replication.** The revised entry signal reproduces both opening executions and both historical session-close cutoffs in Python. It predicts **44 of 72** keyed executions on 90-second bars and **55 of 96** on two-minute bars. The full lists still diverge. The supplied native results contain two comparisons for this class, and both diverged before the revision. [Revised source](../../../../ats-strategies-backtests/2026-11-24-replication/round2/R2_112/Strategy112Indep.cs) · Replay output (`replica/Strategy112/analysis_r2/comparison.txt`, regenerable, not committed) · [Result manifest](../../../../ats-strategies-backtests/2026-11-24-replication/round2/R2_112/RESULT.json)

| Run | Keyed | Native baseline exact / total | Revised predicted exact / total | Revised recall | Revised precision | Revised F1 |
|---|---:|---:|---:|---:|---:|---:|
| NQ DEC26 Second 90 | 72 | 39 / 88 | 44 / 81 | 61.11% | 54.32% | 57.52% |
| NQ 12-26 Minute 2 | 96 | 46 / 96 | 55 / 88 | 57.29% | 62.50% | 59.78% |

An exact execution includes entry and exit time, side, quantity, prices, order names, and P&L. The excursion model also agrees on all 44 and 55 overlaps. Nineteen and eight rows, respectively, also have the keyed ordinal. The revision retains 30 of 39 individually matching baseline executions on Second 90 and 36 of 46 on Minute 2. It omits 28 and 41 keyed executions and adds 37 and 33 unmatched executions, respectively. Second 90 predicted trades (`replica/Strategy112/analysis_r2/Sec90_predicted_trades.csv`, regenerable, not committed) · Minute 2 predicted trades (`replica/Strategy112/analysis_r2/Min2_predicted_trades.csv`, regenerable, not committed)

## First divergence in each native run

| Run | Keyed order at bar close | Keyed fill at next bar | Baseline reason for taking no order | Baseline first fill |
|---|---|---|---|---|
| Second 90 | Bar 120, 2026-08-12 20:01:30 Central. Close 30127.25 minus 12 ticks gives a long limit of 30124.25. | Bar 121, 20:03:00. Low 30120.75 penetrates the limit. | Magnitude 0.381103 clears 0.30 and volume is 2.250467 times its mean. Smoothed direction +0.123971 is below +0.20. | Short at 20:31:30 from bar 139, after direction −0.449170 and magnitude 0.448603 qualify. |
| Minute 2 | Bar 132, 2025-11-02 21:26:00 Central. Close 27100.00 plus six ticks gives a short limit of 27101.50. | Bar 133, 21:28:00. High 27106.25 penetrates the limit. | Direction −0.585726 clears −0.20 and volume is 1.572945 times its mean. Smoothed magnitude 0.261127 is below 0.30. | Short at 23:24:00 from bar 190, after magnitude 0.306169 and direction −0.550220 qualify. |

The 90-second keyed order is at the first eligible bar under the inherited warm-up, which adds the 20-bar strategy minimum to the longest coordinate lookback of 100. Both coordinate series have been accumulating since bar zero. In Minute 2 the session opens at 17:00 Central and bar zero closes at 17:02. The generated two-minute history groups end-labelled minute bars into session-aligned pairs, with first open, maximum high, minimum low, last close and summed volume. It reproduces every native baseline execution in the entire Analyzer date window when fed to the original signal, including the Thanksgiving cutoff. The 90-second replay on the supplied native dump also reproduces all 88 baseline executions. Bar-level baseline audit (`replica/Strategy112/analysis_r2/audit.txt`, regenerable, not committed)

## Implemented reading

The March strategy defines compression as current high-low range divided by its rolling mean, ROC as percentage change over its lookback, and the OBV feature as the sign of OBV minus its own SMA. It also gives each enabled gate one vote. The April post assigns range, ATR and volume to magnitude and ROC, OBV and bar structure to signed direction. It requires sufficient amplitude in both coordinates and positive energy momentum, with long and short on opposite sides of direction zero. The post leaves the normalization, smoothing and exact direction weights unspecified. [April post](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [March open source](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L471)

- **Magnitude** takes the root mean square of the compression cutoff vote, the positive excess of ATR over its previous rolling average, and the positive excess of volume over its previous rolling average. The StateSmoothBars WMA weights the latest magnitude most heavily. The gate requires the smoothed value above MagnitudeThreshold and rising from the previous bar.
- **Direction** takes the mean of the clipped ROC percentage, the signed OBV vote, and the BarStructureLookback mean of signed close-minus-open votes. The StateSmoothBars EMA is applied to that signed coordinate. A positive value above DirectionThreshold permits longs, and a negative value below the negative threshold permits shorts.
- The above-average current volume check, ready-only contrarian regime SMA, warm-up, loss cooldown, native limit and bracket calls, and historical session-close latch apply in both replays. The source keeps all 39 panel properties and the matching captured strategy defaults. Source verification (`replica/Strategy112/analysis_r2/source_verification.txt`, regenerable, not committed)

At Second 90 bar 120 the new magnitude rises from 0.082963 to **0.322653**, and direction is **+0.215797**. At Minute 2 bar 131 the magnitude is still 0.284105 despite above-average volume and a strong short direction. At bar 132 it rises to **0.326542** with direction **−0.442341**. These decisions produce the keyed fills at the first qualifying opportunity in each replay. The bracket model reproduces both first exits, at 30117.50 and 27114.50 respectively. Revised opening-bar traces (`replica/Strategy112/analysis_r2/comparison.txt`, regenerable, not committed)

## Execution checks and remaining entry differences

Strict next-bar penetration at the prior close plus the panel offset explains every keyed placement when the simulated fill price is bounded to the bar's traded range. Minute 2 trade 38 is the only keyed placement that needs the bound. The prior close was 26783.50, making the short quote 26785.00. Its fill bar opened at its low of 26785.25, which the export recorded. On Second 90 trade 67, the short opened beyond the quote and traded through it. The export recorded the quote of 29876.00. The adjustment belongs in the Python fill model. The C# source continues to request the same managed order and quote. Fill model comparison (`replica/Strategy112/analysis_r2/fill_models.txt`, regenerable, not committed)

With keyed entries supplied, fill-relative stops and targets, same-bar bracket eligibility, and bar-bounded stop slippage reproduce **72/72** and **96/96** keyed exits. The excursion model reproduces **72/72** and **96/96** keyed MAE/MFE pairs. Using the selected entry signal with persistent 10/3-bar quotes drops matching executions to 34 and 49, compared with 44 and 55 using one-bar quotes. The trades leave the lifetime of unfilled orders ambiguous. Execution audit (`replica/Strategy112/analysis_r2/audit.txt`, regenerable, not committed) · Persistent quote comparison (`replica/Strategy112/analysis_r2/comparison.txt`, regenerable, not committed)

- **Second 90** first differs again at the keyed long on August 12 at 23:13:30, the third trade. The previous keyed exit and its cooldown leave the strategy available at submission bar 247. Direction +0.459263 and magnitude 0.320417 clear the levels, but the WMA declines from the prior bar. The revision omits that long and first adds an unmatched long at 00:18:00. The replay ends at the keyed cutoff on August 27 at 16:00.
- **Minute 2** first differs again at the keyed short on November 2 at 23:24:00, the second trade. Submission bar 190 has direction −0.369373 and above-average volume, but magnitude 0.295511 falls short of 0.30. The revision first adds an unmatched short at 00:00:00. The replay ends at the keyed Thanksgiving cutoff on November 27 at 12:00. First residuals (`replica/Strategy112/analysis_r2/comparison.txt`, regenerable, not committed)

Assuming the prior keyed exit on each trade still leaves **39 of 72** and **43 of 96** next entries unexplained by the selected rule. On Second 90 the opening entry accounts for the conditional gain. The later conditional count stays at 32 of 71. On Minute 2 it rises from 39 to 52 of 95 later entries. Second 90 conditional ledger (`replica/Strategy112/analysis_r2/Sec90_conditional.csv`, regenerable, not committed) · Minute 2 conditional ledger (`replica/Strategy112/analysis_r2/Min2_conditional.csv`, regenerable, not committed)

## Readings and selection

Each formula uses the panel's fixed periods and thresholds. Ratios, equal averages, normalized rank weights, clipping and smoothing are fixed mathematical definitions. The experiments select between formulas without deriving thresholds or weights from the trade list. Execution F1 is twice the overlap divided by the combined trade counts. Conditional scores restart idle after each keyed exit and apply the cooldown when that exit lost money.

| Fixed reading | Second 90 exact / predicted | Minute 2 exact / predicted | Opening executions matched |
|---|---:|---:|---|
| Round 1 recent-coil product and ATR-scaled ROC direction | 39 / 88 | 46 / 96 | Neither |
| Prior-window RMS, EMA magnitude level, EMA direction | 40 / 99 | 57 / 102 | Both |
| **Prior-window RMS, rising WMA magnitude, EMA direction** | **44 / 81** | **55 / 88** | **Both** |
| Same magnitude, WMA direction | 45 / 78 | 51 / 90 | Both |
| Prior compression-window peak, clipped volume excess, Wilder magnitude, EMA direction, highest unrestricted aggregate F1 | 49 / 66 | 58 / 83 | Minute 2 |

The implementation uses the highest combined F1 among the tested readings that reproduce both opening executions and improve F1 in both runs. The unrestricted F1 leader misses the 90-second opener. The other tested families include percent rank using the March source's at-or-below count, rolling z-score and min-max states, partial and full lookback readiness, threshold and signed-state crossings, alternate direction weights, smoothing before thresholds and smoothing the ternary state after thresholds. The follow-up passes compare inclusive and prior reference windows, release terms and state momentum. The ledgers include individual scores and cutoff timestamps for 11,756 replays across the four passes. Coordinate scores (`replica/Strategy112/analysis_r2/scores.csv`, regenerable, not committed) · Reference windows and ternary-state scores (`replica/Strategy112/analysis_r2/refine_scores.json`, regenerable, not committed) · Release scores (`replica/Strategy112/analysis_r2/release_scores.json`, regenerable, not committed) · State and momentum scores (`replica/Strategy112/analysis_r2/state_scores.json`, regenerable, not committed)

## Reproduce

Run from this directory with Python 3.9 or later. The scripts read the supplied exports and bars in place. The source check compares an independent price-unit transcription, using the standard NT WMA recurrence, with the scoring implementation across all 244,059 bars. One equal-magnitude WMA comparison differs due to floating-point arithmetic on July 6, 2026 at 15:46 in Minute 2, after the historical latch. Both transcriptions yield the same executions. Source verification (`replica/Strategy112/analysis_r2/source_verification.txt`, regenerable, not committed)

~~~bash
python3 -B analysis_r2/audit.py > analysis_r2/audit.txt
python3 -B analysis_r2/fill_models.py > analysis_r2/fill_models.txt
python3 -B analysis_r2/score.py > analysis_r2/ranked.txt
python3 -B analysis_r2/refine.py > analysis_r2/refine_ranked.txt
python3 -B analysis_r2/release.py > analysis_r2/release_ranked.txt
python3 -B analysis_r2/state.py > analysis_r2/state_ranked.txt
python3 -B analysis_r2/package.py > analysis_r2/comparison.txt
python3 -B analysis_r2/verify_source.py > analysis_r2/source_verification.txt
~~~

Native NinjaTrader 8.1.7.2 compilation and revised Analyzer export comparisons are pending. The fidelity figures for the revision are local predictions.
