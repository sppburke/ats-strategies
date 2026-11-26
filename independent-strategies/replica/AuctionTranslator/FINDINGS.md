# Auction Translator v1 and v2

> **Native results (2026-11-26).** NinjaTrader 8.1.9.1 compiled both classes and ran them on the same data and parameters as the 17 keyed captures: all 17 CSV logs are byte-identical to the keyed indicators' own logs. See *Native verification* in [AuctionTranslatorIndep.md](../../AuctionTranslatorIndep.md). Where the text below calls the C# loggers unverified, it predates those results.

**Verdict `exact-candidate`.** The Python replay regenerated all 17 keyed CSVs byte for byte, covering 51,373 data rows and 1,387,071 fields. The two C# indicators implement the same replay rules. Native NinjaTrader 8.1.9.1 compilation and export remain unverified in this offline workspace. [Verification and per-column counts](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/RESULT.json)

## Timing and look-ahead

Let (i) denote a completed bar, with (i=0) at the first bar loaded in that run. A callback for bar (i+1) writes the row for bar (i). The row's `time` is the close of (i), and its `barIdx` is (i+1). The first row has `barIdx = Window + 3`. The replay retains the final loaded bar as the trigger for the last row. For example, the November five-minute run loads through 15:55 CT, and the final row has the 15:50 footprint and the 15:55 bar's index.

The score on that row belongs to the argument through (i-1). `outcomeTicks` grades it with the move from the close of (i-1) to the close of (i), and `outcomeDir` is that move's sign. This is **one completed bar of look-ahead relative to the score**. The outcome is already known at the logged timestamp. The row's current footprint, letter and setup also use bar (i). The callback index (i+1) contributes no price or volume data to the row. `LeadBars=1` and the default of 3 produce identical captures.

The first replay bars are September 30, 2026 at 17:05 CT for October, November 1 at 17:05 CT for November five-minute, and November 1 at 17:01:06.748 CT for Tick1000. The reference slices the dump before building state. The two available host plot files corroborate the November first and last indices, and report zero plots. The October and tick first/last times reconcile the keyed row indices against the two dump series. [Host strategy](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/ATSHostAT.cs) · [Volumetric dump source](../../../../ats-strategies-backtests/2026-11-24-replication/_tools/VolDump.cs)

## Column computations

| Fields | Replay rule |
|---|---|
| `time`, `barIdx` | Bar (i)'s local close timestamp to whole seconds, and bar (i+1)'s zero-based callback index. Milliseconds are discarded. |
| `score` | Start the argument at zero. The first vote is from completed index 2. On each bar, emit `100 × tanh(argument / ArgScale)` before updating `argument = ArgDecay × argument + vote`. Both `B` and `b` vote +1, both `S` and `s` vote −1. Empty and `^` vote zero. The recurrence continues across sessions and during log warm-up. |
| `outcomeDir`, `outcomeTicks` | Sign and signed tick count of `(close[i] − close[i−1]) / TickSize`. |
| `rangeTicks` | `(high[i] − low[i]) / TickSize`. |
| `barDelta`, `cumDelta`, `buyVol`, `sellVol` | Native `BarDelta`, `CumulativeDelta`, `TotalBuyingVolume`, `TotalSellingVolume`. The cumulative delta uses NinjaTrader's session behavior. |
| `deltaPct`, `closeLoc` | `BarDelta / Volume` as a signed fraction, and `(close − low) / (high − low)`. The independent code uses zero for zero volume and 0.5 for zero range. |
| `poc` | Native total-volume POC from `GetMaximumVolume(null, out price)`. |
| `stackBuy`, `stackSell` | Compare ask at each upper price to bid one tick below it. Both volumes must be positive. Buy qualifies when ask ≥ `ImbalanceRatio × bid`, and sell uses the reciprocal comparison. For each side, a contiguous run of length (L) contributes `max(0, L − StackMin + 1)`. Sum the contributions from all runs. |
| `absorb` | −1 for positive delta share at or above the version's pressure threshold with a close in the bottom 40% of the range. +1 for the symmetric selling case with a close in the top 40%. The pressure threshold is 30% in the v1 candidate and 10% in v2. All four limits are inclusive. |
| `diverge` | Return the sign of bar delta when it opposes the sign of the close-to-close move. Otherwise return zero. |
| `vwapDist` | Use exactly the preceding `ProfileBars` bars, ending at (i-1). Form typical price `(high + low + close) / 3` for each. The numerator is bar (i)'s close minus the volume-weighted mean of those typical prices. The denominator is their equally weighted population standard deviation around the equally weighted mean. Output zero until (i ge `ProfileBars`+1). |
| `valuePos` | Use the same prior window and warm-up. Sum bid + ask at every traded tick price. Rank levels by decreasing volume. For equal volumes, keep the order of first encounter when scanning the prior bars newest first and each ladder low to high. Select levels until their volume reaches at least 70% of total profile volume. Use the lowest and highest selected prices as the area bounds. A close strictly below the lower bound gives −1, strictly above the upper gives +1, and either boundary or the interior gives zero. |
| `deltaSh`, `deltaSl` | Native `DeltaSh` and `DeltaSl` since the bar's high and low. |
| `barString` | Let (x) be signed candle-body ticks and (d) be signed bar delta. When both `abs(x) < StepTicks` and `abs(d) < StepDelta`, print empty. Otherwise print `^` when (x) and (d) oppose and `abs(d) ≥ 0.6 × StepDelta`. For the remaining bars take direction from delta when `abs(d) ≥ StepDelta/2`, or from the body otherwise. Use upper case when `abs(x) ≥ 2 × StepTicks` or `abs(d) ≥ 2 × StepDelta`. Positive gives `B/b`, negative gives `S/s`. |
| `archetype` | `DRIVE UP` for `B/b`, `DRIVE DOWN` for `S/s`, `BALANCE` for `^`, and literal `—` for an empty letter. |
| `setup` | `TOP` requires a strict high above the preceding `SetupLookback` bars and either nonpositive delta or bearish absorption. `BTM` requires a strict low and either nonnegative delta or bullish absorption. Each side has its own cooldown. The next emission on that side must be more than `SetupLookback` bars after the previous emission. Otherwise the cell is empty. |
| `high`, `low`, `close` | Native OHLC prices for bar (i). |

The byte format is invariant-culture UTF-8 without a BOM, comma separators, CRLF after the header and every row, and a final CRLF. The time format is `yyyy-MM-dd HH:mm:ss`. Scores, tick quantities and prices use two decimal places, `deltaPct` four, and `closeLoc` and `vwapDist` three. The Python formatter reproduces the observed midpoint-away-from-zero rounding and prints rounded zero unsigned.

## Version and parameter effects

Across the shared five-minute dates, v2 changed **74 absorption cells and 16 setup cells** in November and **114 absorption cells and 37 setup cells** in October. The other 25 columns agree cell for cell between the keyed versions. The v2 pressure floor creates additional qualified sweeps. An earlier v2 setup can also suppress a later one on the same side, even when neither version marks absorption on the later bar. The two October v1 absorption events also qualify in v2.

| November v1 change | Effect compared with November v1 default |
|---|---|
| `Window=20` | First `barIdx` moves from 13 to 23. All 2,736 overlapping rows are identical. |
| `SignalThresholdPct=60`, `SwingBars=3`, `LeadBars=1` | Each log is byte-identical to the default. The captured CSV calculations have no dependency on these settings. |
| `ImbalanceRatio=2` | Changes 1,788 buy-stack and 1,802 sell-stack cells. |
| `StackMin=2` | Changes 2,067 buy-stack and 2,098 sell-stack cells. |
| `SetupLookback=10` | Changes 213 setup cells. |
| `ProfileBars=50` | Changes 2,732 VWAP-distance cells and 400 value-position cells. |
| `StepDelta=150` | Changes 1,613 score cells, 157 letters and 155 archetypes. |
| `StepTicks=3` | Changes 1,078 score cells, 246 letters and 75 archetypes. |
| `ArgDecay=0.9`, `ArgScale=1.0` | Each changes all 2,746 score cells and leaves the current-bar letter intact. |

`LogIntervalSeconds=5` was held fixed. The Tick1000 capture includes 66 adjacent logged timestamps less than five seconds apart, including equal seconds. The independent logger uses that option as a flush interval and writes each eligible historical row. The specific keyed flush schedule and tick-by-tick live tokenization are outside what the captures establish. The released chart-only panels, changepoints, winner statistics, and alerts were outside this CSV comparison. The independent classes expose the UI parameters and provide a basic chart summary and tags.

## Scored readings

The scores below and in the linked ledgers count exact field agreement. The recurrence identity check propagates the rounded input score's interval. The alternatives were written as fixed formulas using panel and published quantities, structural offsets and ordinary unit conversions. For cutoffs whose roles were open, the candidate values used panel-scale tenths (one and three units against the default Window 10), the panel-visible six-tenths and its complement, and their complements for coverage. The parameter variants tested the roles independently. For example, the 70% profile candidate is the complement of three tenths. The fixed six-tenths letter conflict gate and configurable `ArgDecay` have distinct roles. These roles are replay inferences. The replay takes bar dumps and capture settings as inputs. [V1 post](../../../content/strategy-descriptions/2026-06-26-the-auction-translator-reading-order/index.md) · [V2 post](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/index.md) · [Round 1 source and wrapper notes](FINDINGS_R1.md)

| Reading on November v1 default | Matches |
|---|---:|
| Outcome from completed close-to-close move | 2,746 / 2,746 |
| Outcome from next close, candle body | 9, 317 / 2,746 |
| Divergence from opposing close-to-close move, opposing body | 2,746, 2,692 / 2,746 |
| Stack counts from overlapping groups, whole qualifying groups | Buy 2,746, 2,506 and sell 2,746, 2,529 / 2,746 |
| Prior letter with unit votes and decay, same rule with half votes for mild letters | 2,745, 2,572 / 2,745 adjacent pairs |
| Full-step letter guard, no full-step guard | 2,746, 2,734 / 2,746 |
| Full-step guard with score seeding at completed index 2, seeding at index 1 | 2,746, 2,736 / 2,746 |
| Prior typical-price VWAP and population dispersion with unsigned rounded zero | 2,746 / 2,746 |
| Densest 70% of footprint levels with ascending-price ties, newest-first stable ties | 2,733, 2,737 / 2,737 active profile rows |
| Strict sweep with same-side cooldown, absorption OR delta, signed delta excluding zero, then including zero | 2,743, 2,746 / 2,746 |

The active profile result also selects newest-first and low-to-high traversal on all 7,438 active Tick1000 rows. The captures tie for some equivalent target rounding conventions and for skipping versus retaining zero-volume levels during first encounter. The implementation uses a mathematical 70% ceiling and skips zero levels. Both cases place all observed closes in the same categories. Some absorption thresholds also tie in v1 because only two captured v1 bars have nonzero absorption. The inclusive symmetric cutoff shared with v2 is the selected v1 reading.

### Full score ledger

Each JSON object records the score for every named reading and every run scored for that reading. Ordinary tests use all rows of the named runs. Active profile tests use 2,737 rows for a default minute capture, 2,707 for `prof50`, and 7,438 for Tick1000. The ledgers name the offset, comparison, threshold, state and tie policy used, as applicable. Companion Python files reproduce the readings. `readings_scored` counts the named reading and field pairs within each suite once across its runs.

| Reading suite | Named readings | Run scores |
|---|---:|---:|
| [Outcome, divergence, diagonal stacks and initial letter rules](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/readings.json) | 150 | 2,550 |
| [Prior-score interval and vote recurrence](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/argument_readings.json) | 36 | 612 |
| [Rolling VWAP normalization and first sweep alternatives](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/profile_readings.json) | 108 | 756 |
| [Letter thresholds, score seeding, profile dispersion and sweep gates](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/refinements.json) | 293 | 2,190 |
| [Version-specific absorption and neutral baselines](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/classification_readings.json) | 123 | 861 |
| [VWAP rounding, price bands and exhaustion alternatives](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/last_readings.json) | 304 | 1,456 |
| [Full-step guard, seed, initial volume areas, and sweep pressure](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/structural_readings.json) | 448 | 2,648 |
| [Rounding, profile price bands and setup boundaries](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/boundary_readings.json) | 801 | 4,431 |
| [Setup cooldown and paired profile bands](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/cooldown_readings.json) | 1,850 | 7,400 |
| [Setup zero handling and relative profile bands](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/final_candidates.json) | 416 | 1,712 |
| [Footprint value areas and volume ranking](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/value_readings.json) | 145 | 580 |
| [Empirical price bands and neighboring profile windows](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/quantile_readings.json) | 884 | 3,536 |
| [70% footprint value-area target and tie policy](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/analysis/tie_readings.json) | 130 | 520 |

The suites cover **5,688** named readings.

## Match counts by run

For each run below, **each of the 27 columns** matches the stated count. There are zero missing, extra or differing rows. The full 17 × 27 labeled matrix and per-file byte check are in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/RESULT.json).

| Keyed CSV stem | Matching rows for each column | Whole matching rows | Byte-identical |
|---|---:|---:|---|
| `at_v1_decay09` | 2,746 | 2,746 | Yes |
| `at_v1_imb2` | 2,746 | 2,746 | Yes |
| `at_v1_keyed` | 2,746 | 2,746 | Yes |
| `at_v1_lead1` | 2,746 | 2,746 | Yes |
| `at_v1_oct` | 2,746 | 2,746 | Yes |
| `at_v1_prof50` | 2,746 | 2,746 | Yes |
| `at_v1_scale1` | 2,746 | 2,746 | Yes |
| `at_v1_setup10` | 2,746 | 2,746 | Yes |
| `at_v1_sig60` | 2,746 | 2,746 | Yes |
| `at_v1_stack2` | 2,746 | 2,746 | Yes |
| `at_v1_step150` | 2,746 | 2,746 | Yes |
| `at_v1_stept3` | 2,746 | 2,746 | Yes |
| `at_v1_swing3` | 2,746 | 2,746 | Yes |
| `at_v1_t1000` | 7,447 | 7,447 | Yes |
| `at_v1_w20` | 2,736 | 2,736 | Yes |
| `at_v2_keyed` | 2,746 | 2,746 | Yes |
| `at_v2_oct` | 2,746 | 2,746 | Yes |

## Reproduce the verification

Run the standard-library replay from this directory to use the existing dump and oracle paths.

```bash
python3 -B analysis/reference.py
python3 -B analysis/reference.py --emit-dir analysis/replayed --report analysis/verification.json
```

Use `--no-compare --emit-dir analysis/replayed` to generate CSVs without opening the oracle. `--run` can select one or more captures by CSV stem. `--mismatches` writes a cell-level discrepancy list. The generated CSVs use the keyed filenames inside the chosen output directory.

Import [AuctionTranslatorIndep.cs](../../AuctionTranslatorIndep.cs) and [AuctionTranslatorV2Indep.cs](../../AuctionTranslatorV2Indep.cs) together. Set `LogToCsv=true`, use a separate writable `LogFilePath` for each instance, and match the capture settings and loaded session boundaries. For a blank path, the independent code uses a class-named CSV under NinjaTrader's user-data directory. Logging is opt-in. The v2 `ShowCluesKey` default is enabled for its basic chart legend. Price-level parity was checked for the one-tick-level setting in all supplied runs. The native classes use the platform's completed volumetric footprint and contain no credential inputs.

One archive-wide text search configured to return filenames listed a license-related Markdown file. The search output contained filenames only and surfaced no credential values. The replay used local posts, text signatures, host and dump source, and the captured bar and log data.
