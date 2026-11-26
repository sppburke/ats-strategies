# Strategy 121 replication findings

> **Native results (2026-11-25).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy121Indep.md](../../Strategy121Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Exact candidate.** The order-flow condition is `BarDelta > 0 && DeltaSl > 0` with `(Close - Low) / (High - Low) <= 0.34` and a positive range. Eligibility requires a flat position, a signal close in the half-open window, and a bar before the session’s final bar when session-close handling is enabled. The selected reading predicts the next keyed entry from all 2,049 flat intervals and generates the same 2,049 executions independently. All six local CSVs are byte-identical, including row order, prices, timestamp milliseconds, MAE and MFE. Native NinjaTrader 8.1.7.2 compile and Analyzer comparison are pending. Replay counts and hashes (`replica/Strategy121/analysis/replay_scores.json`, regenerable, not committed)

## Evidence

- The July 11 ATS release describes one long-only order-flow engine used across three windows and withholds the mechanics. The forward-test table ties row 21 to Tick 1000 and rows 40 and 41 to Minute 5 with their respective windows. [July release](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L62) · [Deployment table](../../../downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt#L26)
- The six Strategy Analyzer readbacks provide the numeric strategy settings and Analyzer defaults. The trades and NinjaTrader bar dumps discriminate comparisons at zero, clock boundaries, close-location equality, exit timing and fill behavior. The level files were unnecessary because the winning signal uses whole-bar Volumetric fields. [Volumetric exporter](../../../../ats-strategies-backtests/2026-11-24-replication/_tools/VolDump.cs) · [Allowlisted readback and source checks](analysis/verify.py)
- NinjaTrader conventions come from the supplied execution model and prior independent source. In particular, the final-session-bar entry guard uses the same standard Bars property as the independent Strategy 2 implementation. [Strategy 2 source](../../Strategy2EnhancedIndep.cs#L127)

## Exit identification

Every keyed entry is at the open of the bar with the exported entry stamp, always named `ExhFade`. With those fills fixed, the selected exit model predicts all exit times, names and prices. The stop and target are calculated from the execution price. The 17 `TimeStop` rows each have a fill index exactly 20 bars after entry, which puts submission at the 20th held close with the entry bar counted as one. The 82 `WinExit` rows fill at the open immediately after the first outside close. On Minute 5 that triggering close is exactly the configured end time. On Tick 1000 it is the first bar closing after it. Exit observations (`replica/Strategy121/analysis/exit_study.txt`, regenerable, not committed)

The nearest-extreme Standard-fill reading explains A 2526 row 123. The exit bar opens at 25749.25, has a high of 25761.00 and a low of 25710.25. Both brackets are reachable, but the high is closer to the open and the target fills at 25760.50. C 2526 row 7 reaches the Thanksgiving 12:00 session close and exits at that bar’s close of 26348.50. The replay gives a pending market exit priority at the open on its fill bar. The C# uses NinjaTrader’s managed orders for these fills.

MAE and MFE use execution endpoints and the highs and lows of held bars before the exit bar. On a same-bar trade they use only the two executions. A 2526 row 267 demonstrates the exit-open boundary. Its 2026-06-25 05:16:39.544 exit bar opens at 30428.00, one tick below its 30428.25 entry, yet export MAE is $0. Including that open would raise MAE to $5.

## Entry identification

The bare positive-bar-delta reading finds every keyed signal and triggers on hundreds of additional flat bars. For example, A’s bar 1174 on 2025-11-26 at 02:36:38.648 closes at its low with a bar delta of 3 and a delta since low of 0. Requiring positive delta since the low removes those flow-rule false positives. Strictly positive comparisons matter for both values. B’s bar 20959, 2026-03-12 22:00, has a close 17 ticks above its low over a 50-tick range, exactly 0.34. The keyed order fills at 22:05. Rows with a previous exit on the signal bar also distinguish immediate eligibility from a one-bar delay. Entry observations (`replica/Strategy121/analysis/entry_study.txt`, regenerable, not committed)

The sole difference from applying the flow rule and time window alone is C’s 2026-07-03 12:00 bar 43009. The close is 16 ticks above the low in a 59-tick range, bar delta is 13, and delta since low is 19. This is the holiday session’s last bar. A next-open replay without the session guard adds a buy at 30229.50 on the 2026-07-05 17:05 bar and a same-bar target at 30269.50. The final-session-bar guard removes that trade and yields exact C 2526. [Bar-level verification](analysis/verify.py)

The final replay has no remaining bar-level divergence across the six exports. Two exit readings tie across all six. A target gap can be modeled at the open or at the limit, and window flatten can precede or follow the time stop when both are due at the same close. The candidate uses the supplied open-gap convention in replay and checks window flatten first in source. The default runs leave behavior for untested panel settings and live fills open.

## Reading scores

Scored **69 readings** across all six runs, including 35 entry readings, 31 exit readings and 3 excursion readings. Only the panel threshold 0.34, the panel timing and bracket values, and fixed structural comparisons were used. The G rows retain the initial session-guard variants. X00 and the P rows retain the provisional exit-label comparisons. Per-run entry scores (`replica/Strategy121/analysis/entry_scores.json`, regenerable, not committed) · Per-run exit and excursion scores (`replica/Strategy121/analysis/exit_scores.json`, regenerable, not committed)

### Entries

For each keyed trade, start at the prior keyed exit bar, or at the first eligible bar for the first trade. Score whether the first predicted signal fills at the next keyed entry. Extra and missing signals are counted within those flat intervals, including the final interval after the last keyed exit. Free-running exact executions compare entry/exit stamps, both prices and exit labels. The underlying ledger also reports entry-only matches.

| Reading | Next entries exact / 2,049 | Extra | Missing | Free-running exact / predicted |
|---|---:|---:|---:|---:|
| E01 Close location &lt;= CloseLocMax and BarDelta &gt; 0 | 1,721 | 405 | 0 | 2,021 / 2,412 |
| E02 Close location &lt; CloseLocMax and BarDelta &gt; 0 | 1,721 | 404 | 1 | 2,020 / 2,411 |
| E03 Close location &lt;= CloseLocMax alone | 378 | 8,731 | 0 | 1,527 / 9,025 |
| E04 Close location &lt;= CloseLocMax and BarDelta &lt; 0 | 0 | 8,291 | 2,049 | 0 / 7,360 |
| E05 Close location &lt;= CloseLocMax and BarDelta &gt;= 0 | 1,698 | 440 | 0 | 2,014 / 2,439 |
| E06 Close location &lt;= CloseLocMax and DeltaSl &gt; 0 | 546 | 5,570 | 0 | 1,677 / 6,834 |
| E07 E01 plus DeltaSl &gt; 0 | 2,048 | 1 | 0 | 2,049 / 2,050 |
| E08 E01 plus down candle | 1,329 | 356 | 518 | 1,522 / 1,909 |
| E09 E01 plus delta positive after a nonpositive preceding bar | 947 | 187 | 1,025 | 1,021 / 1,238 |
| E10 E01 plus POC above close | 1,475 | 390 | 293 | 1,733 / 2,146 |
| E11 E01 plus lower low than preceding bar | 817 | 166 | 1,170 | 876 / 1,078 |
| E12 E01 with exclusive start | 1,686 | 396 | 48 | 1,975 / 2,368 |
| E13 E01 with inclusive end | 1,689 | 449 | 0 | 2,021 / 2,455 |
| E14 E01 with exit bar ineligible for re-entry | 1,628 | 376 | 117 | 1,888 / 2,257 |
| E15 E07 with strict close location | 2,047 | 1 | 1 | 2,048 / 2,049 |
| E16 E07 with exclusive start | 2,000 | 1 | 48 | 2,000 / 2,013 |
| E17 E07 with inclusive end | 2,012 | 37 | 0 | 2,049 / 2,086 |
| E18 E07 with exit bar ineligible for re-entry | 1,931 | 1 | 117 | 1,936 / 1,947 |
| E19 E07 allowing zero BarDelta | 2,023 | 26 | 0 | 2,042 / 2,068 |
| E20 E07 allowing zero DeltaSl | 1,895 | 170 | 0 | 2,040 / 2,209 |
| E21 E07 requiring DeltaSl &gt; BarDelta as evidence of earlier net selling | 857 | 1 | 1,192 | 855 / 905 |
| E22 E07 with a guard against submitting on the last bar of a session | 2,049 | 0 | 0 | 2,049 / 2,049 |
| E01G Close location &lt;= CloseLocMax and BarDelta &gt; 0, with the session-end guard | 1,722 | 404 | 0 | 2,021 / 2,411 |
| E02G Close location &lt; CloseLocMax and BarDelta &gt; 0, with the session-end guard | 1,722 | 403 | 1 | 2,020 / 2,410 |
| E03G Close location &lt;= CloseLocMax alone, with the session-end guard | 378 | 8,728 | 0 | 1,527 / 9,022 |
| E04G Close location &lt;= CloseLocMax and BarDelta &lt; 0, with the session-end guard | 0 | 8,289 | 2,049 | 0 / 7,358 |
| E05G Close location &lt;= CloseLocMax and BarDelta &gt;= 0, with the session-end guard | 1,699 | 439 | 0 | 2,014 / 2,438 |
| E06G Close location &lt;= CloseLocMax and DeltaSl &gt; 0, with the session-end guard | 546 | 5,567 | 0 | 1,677 / 6,831 |
| E08G E01 plus down candle, with the session-end guard | 1,330 | 355 | 518 | 1,522 / 1,908 |
| E09G E01 plus delta positive after a nonpositive preceding bar, with the session-end guard | 947 | 187 | 1,025 | 1,021 / 1,238 |
| E10G E01 plus POC above close, with the session-end guard | 1,476 | 389 | 293 | 1,733 / 2,145 |
| E11G E01 plus lower low than preceding bar, with the session-end guard | 817 | 166 | 1,170 | 876 / 1,078 |
| E12G E01 with exclusive start, with the session-end guard | 1,687 | 395 | 48 | 1,975 / 2,367 |
| E13G E01 with inclusive end, with the session-end guard | 1,690 | 448 | 0 | 2,021 / 2,454 |
| E14G E01 with exit bar ineligible for re-entry, with the session-end guard | 1,629 | 375 | 117 | 1,888 / 2,256 |

### Exits and excursions

Exit scores are exact exit bar, name and price with keyed entries supplied. Excursion scores are exact MAE and MFE pairs on keyed executions.

| Reading | A 2526 / 473 | A 2608 / 144 | B 2526 / 674 | B 2608 / 210 | C 2526 / 430 | C 2608 / 118 |
|---|---:|---:|---:|---:|---:|---:|
| X00 Preliminary X01 run with provisional WindowEnd label | 452 | 142 | 638 | 202 | 417 | 116 |
| X01 Fill-relative bracket eligible on fill bar, strict target, near extreme first, market first at open, time stop fills at entry + MaxBarsInTrade, flatten submitted on first outside bar | 473 | 144 | 674 | 210 | 430 | 118 |
| X02 As X01, bracket from signal close | 145 | 41 | 108 | 26 | 80 | 23 |
| X02P As X01, bracket from signal close, with the provisional WindowEnd label | 125 | 39 | 73 | 18 | 67 | 21 |
| X03 As X01, bracket active one bar after entry | 128 | 41 | 352 | 96 | 109 | 34 |
| X03P As X01, bracket active one bar after entry, with the provisional WindowEnd label | 107 | 39 | 316 | 88 | 96 | 32 |
| X04 As X01, fill target on touch | 470 | 143 | 670 | 209 | 430 | 118 |
| X04P As X01, fill target on touch, with the provisional WindowEnd label | 450 | 141 | 636 | 202 | 417 | 116 |
| X05 As X01, time stop fills at entry + MaxBarsInTrade + 1 | 473 | 144 | 659 | 208 | 430 | 118 |
| X05P As X01, time stop fills at entry + MaxBarsInTrade + 1, with the provisional WindowEnd label | 452 | 142 | 623 | 200 | 417 | 116 |
| X06 As X01, time stop fills at entry + MaxBarsInTrade - 1 | 473 | 144 | 657 | 208 | 430 | 118 |
| X06P As X01, time stop fills at entry + MaxBarsInTrade - 1, with the provisional WindowEnd label | 452 | 142 | 621 | 200 | 417 | 116 |
| X07 As X01, window exit submitted at first outside bar, inclusive end | 473 | 144 | 638 | 202 | 417 | 116 |
| X07P As X01, window exit submitted at first outside bar, inclusive end, with the provisional WindowEnd label | 452 | 142 | 638 | 202 | 417 | 116 |
| X08 As X01, window exit fills on first outside bar | 445 | 139 | 622 | 197 | 405 | 113 |
| X08P As X01, window exit fills on first outside bar, with the provisional WindowEnd label | 445 | 139 | 622 | 197 | 405 | 113 |
| X09 As X01, stop first within bar | 471 | 143 | 674 | 210 | 429 | 118 |
| X09P As X01, stop first within bar, with the provisional WindowEnd label | 450 | 141 | 638 | 202 | 416 | 116 |
| X10 As X01, target first within bar | 464 | 140 | 672 | 209 | 407 | 112 |
| X10P As X01, target first within bar, with the provisional WindowEnd label | 443 | 138 | 636 | 201 | 394 | 110 |
| X11 As X01, far extreme first within bar | 462 | 139 | 672 | 209 | 406 | 112 |
| X11P As X01, far extreme first within bar, with the provisional WindowEnd label | 441 | 137 | 636 | 201 | 393 | 110 |
| X12 As X01, up candle visits low first and down candle visits high first | 473 | 144 | 674 | 210 | 427 | 118 |
| X12P As X01, up candle visits low first and down candle visits high first, with the provisional WindowEnd label | 452 | 142 | 638 | 202 | 414 | 116 |
| X13 As X01, bracket before pending market exits | 462 | 142 | 662 | 206 | 427 | 117 |
| X13P As X01, bracket before pending market exits, with the provisional WindowEnd label | 452 | 142 | 637 | 202 | 417 | 116 |
| X14 As X01, no target gap improvement | 473 | 144 | 674 | 210 | 430 | 118 |
| X14P As X01, no target gap improvement, with the provisional WindowEnd label | 452 | 142 | 638 | 202 | 417 | 116 |
| X15 As X01, stop gap fills at stop | 472 | 144 | 674 | 210 | 430 | 118 |
| X15P As X01, stop gap fills at stop, with the provisional WindowEnd label | 451 | 142 | 638 | 202 | 417 | 116 |
| X16 As X01, time stop takes priority over window flatten on the same close | 473 | 144 | 674 | 210 | 430 | 118 |
| M01 Before exit bar plus execution endpoints | 473 | 144 | 674 | 210 | 430 | 118 |
| M02 Before exit bar plus execution endpoints and exit-bar open | 472 | 144 | 674 | 210 | 430 | 118 |
| M03 Include entire exit bar plus execution endpoints | 2 | 0 | 33 | 4 | 6 | 0 |
