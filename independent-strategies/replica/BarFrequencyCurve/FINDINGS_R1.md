# ATS Bar Frequency Curve, round 1

> **Superseded.** Round 1 worked from the post and one screenshot. Round 2 ([FINDINGS.md](FINDINGS.md)) used 24 captures of the keyed indicator and replaced the draft class with the one in `independent-strategies/`; links to the class below lead to that.

**Verdict: spec-draft.** The archive establishes the eight series and the meaning of the display. The one keyed table lets us check how its displayed scores translate into labels, counts, and a banner. There are **zero time-aligned numeric observations** with which to identify the estimator. The independent indicator and reference implement the fixed draft below.

## What the sources establish

| Item | Evidence and open questions |
| --- | --- |
| Scores | The author describes direct autocorrelation, motivated by serial correlation in returns. Positive scores indicate continuation and negative scores indicate reversion. Lag one is the first reading of “successive” returns. The post gives no return formula, lag, estimator, sample boundary, or treatment of zero variance. |
| Series | The post describes eight simultaneous tick series. Its first figure lists **50, 100, 200, 300, 500, 750, 1,000, and 1,500**, in the same order as the keyed table on an NQ DEC26 **5-minute** primary. This supports computing on eight separate tick series of the chart instrument. The wrapper offers no per-scale inputs. Series behavior on a tick primary, trading hours, session breaks, and event scheduling still need capture. |
| Parameters | The generated factory takes the runtime credential and two integers, `lookbackBars` and `overlayHeight`. The supplied lookback is **100**, corroborated by the keyed footer. The wrapper gives no default, range, or units for overlay height. Capture the numerical value shown in the UI. |
| Labels and counts | The documentation lists Momentum, Mean Reversion, Weak / Flat, and CROSSOVER. The keyed table uses **Mean Rev**, corroborates the other two ordinary labels, and its footer counts the eight classified rows as `MR:2 MOM:5 weak:1`. The post's clean crossover illustration motivates a draft row-label rule. The keyed example contains several sign crossings with no CROSSOVER label. Weak boundaries, crossover eligibility, and crossover counting remain open. |
| Banner | The post describes a color-coded dominant regime. The keyed banner selects momentum with a count of five out of eight. A strict majority and a unique plurality agree here. The post discusses its six curve shapes as a manual taxonomy. |
| Curve | Each tick size has an evenly spaced horizontal position in the keyed display. The signed score is the vertical position. Green and red zones meet at the gold random-walk zero line. The keyed axis shows marks at ±0.10 and ±0.25. The graph and table display three decimal places. |
| Footer chart field | The keyed footer says `chart: 1500 tick` while the toolbar says `5 Minute`. This agrees with the last scale in the table. The source of the field on other primaries remains open. |

Primary sources. [Post and figures](../../../content/ats-research/2026-03-18-the-bar-frequency-curve/index.md#L121), [generated factory](../../../downloads/gdrive/barfrequencycurve-licn__1V59np3lXxgCFmZpdVqIgw3D8L-330pwE/src/BarFrequencyCurve_LICN.cs#L34), [redacted keyed capture](../../../../ats-strategies-backtests/2026-11-17/key_check_screenshots/bar_frequency_curve_with_key.png), [audit](../../../../ats-strategies-backtests/2026-11-17/REPRODUCTION.md#L420).

Offline archive search used keyword retrieval for bar frequency, sampling frequency, autocorrelation, and crossover. Bryant's earlier article discusses frequency optimization and changing the bar-building clock. His April follow-up reiterates that the tool maps autocorrelation across bar sizes. Neither supplies an estimator or a regime cutoff, and the relevant download's text is the generated factory. [Information Theory, June 2025](../../../content/ats-research/2025-06-01-using-information-theory-to-determine/index.md#L113), [Where We Have Been, April 2026](../../../content/ats-research/2026-04-02-where-we-have-been-and-where-we-are/index.md#L53).

## Fixed readings and scores

The [reading definitions](analysis_r1/READINGS.md) and [machine-readable scoring log](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R1_BFC/analysis/scores.json) cover all readings considered. The table below scores labels and counts **conditional on the observed displayed scores**. Banner readings use the observed aggregate counts and, for B3, the observed signs. The footer is a literal comparison. All ten scores come from the same snapshot.

| Reading | Exact labels / 8 | Exact count fields / 3 | Banner or footer match / 1 | Prediction or consequence |
| --- | ---: | ---: | ---: | --- |
| R1, sign and exact zero | 7 | 1 | | 100 tick is Momentum. Counts 2/6/0. |
| R2, nearest zero when both signs occur | 8 | 3 | | 100 tick is Weak / Flat. Counts 2/5/1. |
| R3, highlight nearest zero as CROSSOVER | 7 | 3 | | 100 tick is CROSSOVER. Counts 2/5/1. |
| R4, inclusive reciprocal-lookback band | 8 | 3 | | At the displayed values, 100 tick is Weak / Flat. It can flip to Momentum if its unrounded score exceeds 1/100. |
| R5, clean upward crossover with R2 otherwise | 8 | 3 | | Three sign crossings, so this falls through to R2. |
| B1, strict majority | | | 1 | MOMENTUM DOMINATES \| 5 of 8 scales |
| B2, unique plurality | | | 1 | MOMENTUM DOMINATES \| 5 of 8 scales |
| B3, multiple crossings override the majority | | | 0 | MIXED REGIME |
| F1, configured primary | | | 0 | 5 minute |
| F2, last plotted scale | | | 1 | 1500 tick |

An inclusive symmetric deadband would need to contain the true score displayed as +0.010 and exclude the true score displayed as −0.032. Ignoring decimal tie endpoints, a cutoff somewhere in the interval from about **0.0095 to 0.0325** can be compatible with some values in those rounding cells. A cutoff at least **0.0105** and less than **0.0315** is compatible throughout both rounding cells. The round-1 code uses a relative rule with no fitted cutoff.

**Unavailable comparisons.** S1–S7 (Pearson close differences, common-centered ACF, simple returns, log returns, candle bodies, one fewer return, and uncentered normalization) each have **0 comparable rows and no error estimate** in the keyed table. A1–A3 (strict-before, inclusive, and event/partial-bar readings) likewise have **0 comparable rows**. The screenshot gives no exact ending timestamp. The archive has a standard 1,000-tick export through **2026-11-13 15:59:50.580 CT**. Its 150-tick export is outside the eight sizes, and its 1,000-tick volumetric export is a different bar type and also stops on November 13. There is no same-window eight-scale match. [Bar dump directory](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump).

One rounded score vector cannot distinguish S1 from any other estimator tested on different bars, rule out other lags, or show what happens when the label is near a boundary, a weak plurality competes with directional counts, or the primary is a tick chart.

## Implemented draft

- **S1 / A1.** On each closed primary bar at time `T`, take the latest 101 delivered closes with timestamps strictly earlier than `T` on each tick series independently. With a different lookback `L`, use `L+1` closes. Form `L` price changes `C[i] - C[i-1]`. Calculate Pearson's correlation between `r[0:L-1]` and `r[1:L]`, with separate means for the two vectors and `sqrt(sum(x²) * sum(y²))` as the denominator for the centered vectors. With `L=100`, that gives 99 paired changes. Prices are in points, so measuring the differences in ticks gives the same mathematical statistic. Insufficient history or a zero denominator leaves the plot unset.
- **R5 / B1 / F2.** Label strong rows by sign and exact zeros as weak. On a fully populated clean upward crossover, mark the zero rows between the last negative and first positive score. If the signs are adjacent, mark the nearer endpoint to zero (both on a tie). On other mixed-sign curves, the closest scores to zero are weak. The footer groups crossover with weak. A dominant banner requires more than half of all eight scales. The footer's chart text reports the last scale, as in the screenshot. These are provisional choices.
- **Presentation and access.** The overlay shows the banner, color-coded table, counts, and signed curve on the latest completed primary bar. `OverlayHeight = 0` is the independent default that fills the chart panel. A positive setting caps the height in chart units. Raw doubles are exposed through `Values[0..7]` and the named `Score50` through `Score1500` plots in table order. The independent file can be added to NT8 under Indicators and compiled in NinjaScript Editor. A NinjaScript that hosts it must register the same eight secondary series before use.

The first command prints the scoring log. The second evaluates the draft at a specified close.

```bash
python3 -B analysis/bfc_reference.py audit
python3 -B analysis/bfc_reference.py predict --at '2026-11-12 09:35:00' \
  --bars 1000=../../_data/bardump/NQ_Tick1000_20260812.csv
```

Pass `--bars SIZE=PATH` for each available series. Use `--reading S1` through `S7` and `--alignment A1` or `A2` for the predeclared numeric comparisons. The reference requires the export to reach the queried timestamp to prevent a stale file from masquerading as coverage. At the smoke-test cutoff above, the last 1,000-tick close is **2026-11-12 09:34:30.296 CT**, bar 35838. S1 yields **−0.042091260033442331**. S2–S4 also round to −0.042 at this anchor, illustrating the loss of resolution in screenshots. The smoke test uses an independent historical sample with no keyed target.

The Python checks covered all seven estimators on the 1,000-tick export, synthetic correlations with values +1 and −1, constant returns, insufficient history, both timestamp cutoffs, classification and crossover edge cases, and absence of November 17 data. NT8 compilation and chart execution remain to be run on the NinjaTrader box.

## Capture plan for the NinjaTrader box

1. **Pin data and settings.** Use locally available history for **NQ 12-26 (NQ DEC26), Last, 5 Minute**, platform time **US Central**, **CME US Index Futures ETH**, **Break at EOD on**, and **DoNotMerge**. Start with historical calculation and Tick Replay off. Use the same actual data range beginning at the **2026-11-10 17:00 CT** session boundary for every series in the host and allow data beyond the last anchor. Use `LookbackBars=100`. Record the keyed UI's actual `OverlayHeight` numerical setting and the displayed units or range if available. Record the history source, template, primary and secondary bar settings, first and last event, NT8 version, whether calculation is historical or replay, and exact bar timestamps. Treat the screenshot's November 17 source time and delayed-feed history as unknown until recovered. If November 17 local ticks are absent, mark that date unavailable and keep the November 12–13 tests.

2. **Export the inputs.** On the same contract and pinned settings, export **standard** Tick bars for sizes **50, 100, 200, 300, 500, 750, 1000, and 1500**, plus Minute 5. Use `bar,time,open,high,low,close,volume`, with Central close timestamps to milliseconds and duplicate timestamps in native bar order. Export at least 201 closes per scale before the first usable sample and through the first close after each last requested cutoff. The existing local [BarDump](../../../../ats-strategies-backtests/2026-11-24-replication/_tools/BarDump.cs) is suitable for per-series exports. If possible, have the host also record the actual delivered secondary bar index and timestamp by `BarsInProgress` at each primary sample, including equal-time delivery order and session-end partial bars. Keep the minute export as the record of primary close timestamps.

3. **Probe typed values first.** Use the installed keyed indicator via the generated factory in a transient NinjaScript host, with the credential entered by the operator into a masked runtime input. Pass it in memory only. Avoid a serializable NinjaScript parameter, source literal, command argument, workspace/template save, or writing any property dump. Register the same eight tick series in the host's `State.Configure` and instantiate in `State.DataLoaded`. On `BarsInProgress == 0` with `Calculate.OnBarClose`, bring the hosted instance current with its standard `Update()` API and attempt typed reads of its public `Values`: record the plot count, each ordinal, the valid-point flag, and the value when valid, using invariant `G17` formatting. Record the primary bar index and exact close, the lookback, and the secondary endpoints. Probe all plotted values, even if the count differs from eight. Ignore empty or unset series and map any valid score plots using the visible rows at the same sampled state. Avoid indicator display names, serialization, reflection, and logs that may include the parameter. If the host cannot initialize the indicator on the chart, or if plots are empty, inaccessible, or unrelated, use the UI capture below.

4. **Capture these primary close anchors.** With the historical plot probe, collect at every available 5-minute close in **08:30–15:55 CT** on each listed date. Mark the fixed anchors below in the export. With UI-only capture, collect the fixed anchors using the same offline Playback data. Warm up through the requested time at low speed, pause immediately after the anchor closes, and record the exact frozen cursor, latest ingested event, latest completed 5-minute bar, and latest delivered tick bar per size. Label a frame with its actual event cutoff if any ticks after the anchor were processed. Use a crop that excludes the entire indicator parameter line before writing any image. Record the eight signed three-decimal scores and exact labels, full banner and count, footer, and visible curve. Keep the redacted source image and the transcribed row together.

   | Role | Date (CT) | 5-minute bar close times (CT) |
   | --- | --- | --- |
   | Resolve candidate readings | 2026-11-12 | 08:35, 09:30, 09:35, 11:00, 14:00, 15:55 |
   | Holdout | 2026-11-13 | 08:35, 09:35, 11:00, 15:55 |
   | Same day as the audit | 2026-11-17, if present | 08:35, 09:35, 11:00, 15:55 |

5. **Disambiguate the open choices.** Repeat **2026-11-12 09:35 and 11:00 CT** on the 5-minute primary with lookbacks **50 and 200**. Repeat those anchors with a **1-minute primary** and lookback 100. For a **1,500-tick primary**, capture the first completed primary bar at or after each of those times and record its actual close rather than rounding to a minute. In offline replay, also capture primary **5 Minute** at **09:30:15, 09:31:00, and 09:33:00 CT on November 12** while recording the latest completed primary close and the exact event cutoff. These within-bar samples test whether the overlay changes on secondary events. From the November 12 primary grid, select the earliest available tie of a secondary close with a primary close to compare A1 and A2. For label and banner checks, capture the earliest additional grid point with a four-scale unique plurality (e.g. counts 4/3/1), an all-weak or all-one-sign vector, or a clean upward crossover if the fixed anchors miss those cases. The frozen draft can nominate timestamps to check before inspecting the keyed labels. Record missing cases as open.

6. **Compare numerically and visually.** Score S1–S7 with A1 and A2 for each mapped scale and anchor. Check logged event delivery before evaluating A3. Log each reading's coverage, exact matches, mean and maximum absolute errors, matching three-decimal cells, and mismatched row labels, counts, and banner. For raw plots use exact parsed doubles initially and report ULP distances on discrepancies. Score the reserved date only after fixing the reading, then compile the independent indicator on NT8 and compare its eight plotted scores and UI from the same inputs. If only screenshots are available, require the predicted values to fall in all observed rounding cells and require exact labels, counts, and banner. Report that result as rendered-precision agreement. Full numeric verification requires unrounded values or another authorized numeric output.
