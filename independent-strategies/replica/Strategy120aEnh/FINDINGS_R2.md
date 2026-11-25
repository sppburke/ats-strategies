# Round 2 findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy120aEnhIndep.md](../../Strategy120aEnhIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The supplied native exports are byte-identical in 38 of 40 runs. The two NG runs are consistent with an older historical feed that contains the January 22 evening bars and a January 23 closing print, with the bars between them absent. That input explains both extra entries and a two-tick difference in Strategy 120a's next-session target. The delivered C# files preserve the trading logic and document the input dependency. Both NG runs still diverge on the supplied feed.

## First divergences on January 23, 2026

The candidate feed opens the NG session on Thursday evening and ends it on Friday at 16:00 Central. The 60-minute export jumps from Thursday 19:00 to Friday 01:00. The 73-minute export jumps from Thursday 18:13 to Friday 00:18. Both then have bars at the regular daytime labels. The Friday closing price is 4.461. [60-minute bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NG_Minute60_20190101.csv#L41525), [73-minute bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NG_Minute73_20190101.csv#L34318).

| Strategy | Signal and candidate fill | What changes with a sparse feed |
|---|---|---|
| 115 | The 13:41 close is inside the 12:30–16:00 window. PFE(14, 10) rises from −0.01273097 at 12:28 to 0.17007746 at 13:41 and rises again to 0.31960318 at 14:54. The order fills long at the 14:54 bar's 4.332 open, with no reversal. It exits at the 16:00 close, 4.461. | The evening bar is outside the window. The next observed bar is the terminal 16:00 bar, which cannot submit a historical entry. The keyed trade list goes directly from January 22 to January 26. |
| 120a Enhanced | The 08:00 and 09:00 bars straddle the 08:30 panel clock on the same date. The order fills at the 10:00 bar's 4.234 open plus two ticks, 4.236. The signal close is 4.233, with ATR 0.217890959 and rounded stop/target at 3.361/4.560. Neither bracket fills. The trade exits at 16:00 for 4.459 after slippage. | The first Friday bar is at 16:00. Its prior bar belongs to Thursday, so the same-calendar-date entry gate fails. The keyed trade list has no January 23 entry. |

Strategy 115 has no further trade-field differences after ignoring row numbering. Strategy 120a has one. The January 26 long enters at 10:00 and exits at 12:00 by profit target in both exports. The candidate fills the target at 4.691 for $1,760. The keyed export fills it at 4.693 for $1,780. Its points, P&L and MFE all follow from that price. The 09:00 signal close is 4.512. With the full supplied bars, ATR(14) is 0.119619567 and `4.512 + 1.5 × ATR` rounds to 4.691. With the evening prefix and closing print retained, ATR is 0.120512628 and the same formula rounds to 4.693. The 12:00 bar trades through both levels. Native differences and replay (`replica/Strategy120aEnh/analysis_r2/audit.json`, regenerable, not committed).

## Evidence for the feed difference

- An older 88-minute export of the open Strategy 3 has a short that enters and exits at 16:00 on January 23, with both prices at 4.461 and zero excursion. On the supplied 88-minute bars, the closing bar opens at 4.411 and spans 4.410–4.467. A flat terminal bar at 4.461 reproduces all five observed side, price and excursion fields in the local closing-bar check. Keeping the current terminal OHLC reproduces two of the five fields. [Open Strategy 3 decision](../../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L71), [Older Strategy 3 export](../../../../ats-strategies-backtests/2026-11-17/runs/fit_Strategy3__NG/trades.csv#L4648), [Current 88-minute bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NG_Minute88_20190101.csv#L28891).
- An older NG AutoStrategy97 trade enters Thursday at 17:44 and reaches its target at 4.461 stamped Friday 16:00. In the current NG 60-minute feed, the 09:00 bar already reaches 4.506. This supplies an independent observation of the closing price and supports missing daytime data. The June Strategy 120a NG audit also lacks a January 23 entry. [Older AutoStrategy97 export](../../../../ats-strategies-backtests/2026-11-17/runs/fit_AutoStrategy97__NG/trades.csv#L5136), [Older June 120a export](../../../../ats-strategies-backtests/2026-11-17/runs/fit_Strategy120a_LIC__NG/trades.csv#L2181).
- The same-date 88-minute dumps for 6E, 6J, CL, GC, HG, RTY, SI and YM contain only the evening opener and a flat 16:00 bar. ES has a full session, and the ES and ZW keyed exports contain January 23 entries for both strategies. The supplied NG session ends at the normal 16:00 close. The first-round NG fit manifests both use instrument trading hours. The author's experiment guide documents NG's monthly roll schedule. The evidence establishes a sparse-data explanation and leaves the provider, cache or merge event responsible for the missing bars unverified. Cross-market bars (`replica/Strategy120aEnh/analysis_r2/audit.json`, regenerable, not committed), [Strategy 115 run settings](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy115/RESULT.json), [120a run settings](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy120aEnh/RESULT.json), [Wave 3 guide](../../../downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt#L359).

The common rule is to evaluate signals and update indicators on the bars NinjaTrader actually supplies. A sparse session can contain neither strategy's eligible signal bar. The indicator then carries that sparse history into the following session. A trade veto on the full feed would still update ATR from all the daytime bars and leave the January 26 difference.

## Readings and scores

The free-running scores cover all complete NG sessions through November 12, 2026. Both bar dumps omit the final 16:00 bar on November 13, so that session is covered by the native comparison only. Scores show comparable matches / keyed rows / predicted rows. Comparisons include fills, directions, order names, quantities, P&L and points, plus MAE/MFE for 115. Floats are normalized to eight decimal places for field comparisons. The full-export projection separately compares raw bytes.

| Reading | 115 | 120a | 120a January 26 target |
|---|---:|---:|---:|
| Current feed and candidate logic | 2047/2047/2048 | 2021/2022/2023 | 4.691 |
| Suppress entries after any in-session gap larger than the bar period | 2043/2047/2043 | 2017/2022/2018 | 4.691 |
| Suppress entries on observed shortened sessions | 2045/2047/2046 | 1957/2022/1959 | 4.691 |
| Omit the entire affected exchange session | 2047/2047/2047 | 2019/2022/2022 | 4.714 |
| Keep the evening prefix and omit every Friday bar | 2047/2047/2047 | 2020/2022/2022 | 4.700 |
| Keep the evening prefix and current terminal OHLC | 2047/2047/2047 | 2022/2022/2022 | 4.693 |
| Keep the evening prefix and a closing print at 4.461 | 2047/2047/2047 | 2022/2022/2022 | 4.693 |

The current-feed replay matches 2,048/2,048 and 2,023/2,023 comparable native candidate rows over the same coverage, respectively. The gap veto loses valid entries on February 27, 2019, November 7 and 30, 2022, and November 28, 2025, in both strategies. The shorter-session veto loses valid trades and still takes the extra January 23 trades. Both terminal-bar readings fit the two target runs, and the independent Strategy 3 closing fill favors the print reading. The exact older NG bar records and their provider provenance are unavailable. All clock, PFE and ATR settings are fixed from the original source and panel. The ATR sensitivity grid records each alternative input slice and its score. [Fixed readings](analysis_r2/READINGS.md), Scores and sensitivity grid (`replica/Strategy120aEnh/analysis_r2/audit.txt`, regenerable, not committed).

The byte projection applies the modeled deltas to the native candidate CSVs, preserves all unaffected rows and the native endpoint, and regenerates row indexes. For the 120a target change it computes the new price, points, P&L and MFE from the simulated fill. The two terminal-bar readings each project byte identity for both NG runs. Native verification uses the supplied Analyzer exports. Byte identity on matched NG history remains a projection.

## Per-run expected outcome

The suffix in each row applies to `rep_Strategy115Indep_Min73_v3_` and `rep_Strategy120aEnhIndep_Min60_v2_`. Counts are keyed trade counts. The predictions use the same feed and settings as the supplied candidate runs, with the NG counterfactual called out in its row.

| Suffix | Run | Strategy 115 | Strategy 120a Enhanced |
|---:|---|---|---|
| 0 | Documented NQ | Identical, 2,259 | Identical, 2,028 |
| 1 | Short NQ | Identical, 291 | Identical, 266 |
| 2 | Fit, unsuffixed ES | Identical, 2,308 | Identical, 2,030 |
| 3 | 6B | Identical, 2,123 | Identical, 2,023 |
| 4 | 6E | Identical, 2,125 | Identical, 2,023 |
| 5 | 6J | Identical, 2,135 | Identical, 2,023 |
| 6 | CL | Identical, 2,110 | Identical, 2,029 |
| 7 | ES | Identical, 2,308 | Identical, 2,030 |
| 8 | GC | Identical, 2,211 | Identical, 2,023 |
| 9 | HG | Identical, 2,126 | Identical, 2,023 |
| 10 | NG | 2,049 vs 2,048; January 23 extra. Sparse-feed projection byte-identical. | 2,024 vs 2,023; January 23 extra and January 26 target two ticks low. Sparse-feed projection byte-identical. |
| 11 | NQ | Identical, 2,259 | Identical, 2,028 |
| 12 | RTY | Identical, 2,253 | Identical, 2,022 |
| 13 | SI | Identical, 2,178 | Identical, 2,023 |
| 14 | YM | Identical, 2,308 | Identical, 2,022 |
| 15 | ZB | Identical, 2,138 | Identical, 2,025 |
| 16 | ZC | Identical, 1,947 | Identical, 1,946 |
| 17 | ZN | Identical, 2,105 | Identical, 2,025 |
| 18 | ZS | Identical, 1,950 | Identical, 1,948 |
| 19 | ZW | Identical, 1,951 | Identical, 1,949 |

The full-run native failure is one candidate-only row for 115 and one candidate-only row plus one price-altered row for 120a. The projected 40/40 outcome depends on equivalent historical inputs. The verdict remains `partial` until matched NG history is available to verify both native exports.

## Reproduce

Run from this directory with Python 3.10 or later. The audit uses the supplied trade exports and bar dumps as inputs and reuses the first-round Python models.

```sh
python3 -B analysis_r2/audit.py > analysis_r2/audit.txt
python3 -B analysis_r2/audit.py --json > analysis_r2/audit.json
```
