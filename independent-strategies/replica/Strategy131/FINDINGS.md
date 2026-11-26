# Strategy 131 Enhanced replication findings

> **Superseded (2026-11-26).** Round 4 recovered the entry rule, and its class reproduces the keyed build at the recorded settings: [Strategy131Indep.md](../../Strategy131Indep.md). This record is kept as written; links to the class page now lead to the clone's page, and the earlier classes are in the repository history.

> **Native results.** This is the first research pass's record, written before the NinjaTrader runs. NinjaTrader ran this first class on 2026-11-24: 144 trades taking 70 of the 76 keyed trades over 2019–2026, and 28 taking all 14 over 2025–2026; [FINDINGS_R2.md](FINDINGS_R2.md) analyses those runs. Round 3 (2026-11-25) revised the class, and *Native verification* in [Strategy131Indep.md](../../Strategy131Indep.md) measures that revision. Where the text below calls native runs pending, or gives a verdict, it predates those results.

The best Minute candidate reproduced **39 of 40 covered oracle trades** from 71 simulated trades. It predicted **21 of 39** next entries when restarted from the oracle's own previous exits and reproduced **40 of 40** exits when started from the oracle's own entry fills. The extra entries are the main fidelity gap. The technical verdict is **partial**.

## Source and scope

The July post reports 338 trades in its four-hour overnight deployment and explicitly withholds the engine. The table image at line 58, row 43, specifies NQ **Order Flow (Volumetric) 5-Min** from 21:30–01:30 Central. Both supplied audit oracles used **ordinary Minute 5**. The archived wrapper contains imports and generated partial classes. The catalog, deployment assessment, and workflow record no Strategy 131 engine source. [July post:56–71](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56) · [Deployment table image](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/images/f533fecd-ca94-4cab-988a-642d18f16cdc_1320x1538.png) · [Catalog:24–31](../../../strategies/strategy-131.md#L24) · [Key-free deployment:66](../../../KEY-FREE-DEPLOYMENT.md#L66) · [Workflow:147](../../WORKFLOW.md#L147)

The Strategy 120a workflow supplied the alignment and testing method. The supplied task text supplied the Strategy 131 panel and Analyzer settings. Both target metadata files were left unopened. No binaries were inspected and no archived downloads were built or executed. An excerpt from the prior-strategy replay documentation printed an unrelated license fingerprint during the documentation read. It was excluded from the models and artifacts. That exposure conflicts with the task's license-metadata rule.

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](../../replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table of [Strategy131Indep.md](../../Strategy131Indep.md).

## Oracle profile

| | Primary audit | Shorter audit |
|---|---:|---:|
| Window | 2019-01-01 to 2026-11-13 | 2025-11-01 to 2026-11-13 |
| Total trades | 76 | 14 |
| Long / short | 36 / 40 | 5 / 9 |
| Entry at 21:35 / 21:40 CT | 41 / 35 | 8 / 6 |
| Holding for 5 / 10 / 15 minutes | 66 / 8 / 2 | 11 / 2 / 1 |
| Net before costs | −$205 | −$1,150 |

There was one contract and one trade per active CME session or calendar date. No Friday or Saturday entries. Every entry was `FMA_Long` or `FMA_Short` and every exit was `FMA_RevExitLong` or `FMA_RevExitShort`, with exit stamps from 21:40 to 21:55. Each NQ point was $20. The shorter export's 14 trades are identical to the 14 primary trades in its date range after accounting for row index. Oracle profile (`replica/Strategy131/analysis/profile_oracle.txt`, regenerable, not committed)

The one-minute NQ input aggregates into 277,481 end-labelled five-minute bars from 2022-12-11 17:05 to 2026-11-13 16:00 Central. Scoring starts on 2022-12-12 at 19:05 after a 300-bar seed allowance. Local data covers 40 primary trades and all 14 shorter trades. Across the covered primary sample, both entry and exit prices match the **next bar open 40/40**, with five-minute consecutive signal and fill bars in all cases. Signal-bar closes match only 8/40 entry prices and 10/40 exit prices. Raw alignment (`replica/Strategy131/analysis/diagnose.txt`, regenerable, not committed)

## Entry and exit readings

The tests use fixed panel periods and thresholds. The one-bar indicator offset and the opening or carried transition are timing interpretations. Tests were written down before scoring. [Reading definitions](analysis/READINGS.md)

### Entry

At the preceding bar, all 40 covered oracle entries agree with the side on Force Index level and slope, MACD line level and slope, and close-to-close movement. ADX is at least 30 on all 40. The MACD histogram agrees with 29 and the corresponding current-bar Force slope agrees with only 5. These are qualifying condition counts. The conditional test separately asks whether the **first** signal after the previous oracle exit has the exact next fill bar and side.

The following comparisons use the same forced-exit winner. Free-running exact counts compare side, quantity, entry and exit timestamps, prices and names. The exact shares in this table also match trade excursions.

| Entry interpretation | Oracle signals qualified | Exact subsequent entries | Free-running exact / simulated |
|---|---:|---:|---:|
| Opening transition or carry, lagged Force/MACD agreement and impulse, delta unavailable | 40/40 | **21/39** | **39/71** |
| Entire window, otherwise same | 40/40 | 0/39 | 39/1,912 |
| Opening transition only, otherwise same | 25/40 | 18/39 | 25/38 |
| Transition or carry, omit MACD slope and close impulse | 40/40 | 10/39 | 38/114 |
| Transition or carry with the full setup and opposite close location on submission bar | 27/40 | 20/39 | 27/45 |
| Same with opposite candle-signed volume | 25/40 | 19/39 | 25/42 |
| Same with opposite close-to-close-signed volume | 24/40 | 19/39 | 24/40 |
| Same with opposite sum of one-minute candle-signed volume | 22/40 | 16/39 | 22/43 |
| Same with strict zero delta | 0/40 | 0/39 | 0/0 |
| Transition or carry, same full setup on the current bar | 5/40 | 2/39 | 2/74 |
| EMA Force with a newly qualifying lagged setup | 29/40 | 19/39 | 29/56 |
| EMA Force with rising ADX versus previous bar | 32/40 | 19/39 | 31/59 |
| EMA Force with rising ADX versus two bars back | 27/40 | 16/39 | 26/55 |
| Wilder Force with unqualified lagged trend setup | 36/40 | 13/39 | 31/75 |
| SMA Force with unqualified lagged trend setup | 37/40 | 14/39 | 18/92 |

The auditable scoring list contains 288 joint entry readings, 136 exit readings, and 84 refinements. Every combination has its own recorded result. The separate sign diagnostics show counts on the actual signal, preceding, holding, and exit bars. Entry grid (`replica/Strategy131/analysis/entry_readings.csv`, regenerable, not committed) · Exit grid (`replica/Strategy131/analysis/exit_readings.csv`, regenerable, not committed) · Refinements (`replica/Strategy131/analysis/refine_readings.csv`, regenerable, not committed) · Sign diagnostics (`replica/Strategy131/analysis/inspect_transitions.txt`, regenerable, not committed) · [Result JSON](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy131/RESULT.json)

### Exit

The selected reversal submits a named market order when `Force[1] − Force[2]` first opposes the position. The order executes at the next bar open. In forced-entry replay, the 40 excursion pairs also agree, using the traded bars' adverse and favorable extremes through the exit order's submission bar and including the exit fill open.

| Exit interpretation | Exact bar, price and name |
|---|---:|
| Lagged opposite slope of EMA Force | **40/40** |
| Current opposite slope of EMA Force | 22/40 |
| Lagged opposite level of EMA Force | 1/40 |
| Lagged opposite MACD line slope | 14/40 |
| Lagged opposite MACD histogram slope | 18/40 |
| Lagged opposite candle direction | 30/40 |
| Lagged opposite close-to-close movement | 29/40 |
| Lagged either Force or MACD slope opposes, or the lagged Force/MACD setup fails | 40/40 for each tied reading |
| Lagged opposite slope of SMA / Wilder Force | 24/40 / 36/40 |
| Stops, trailing, and window exit only | 0/40 |

The simpler Force-slope rule wins the tied cases by requiring fewer conditions. The deepest observed pre-exit adverse move from the fill was 187 ticks and the largest favorable move was 168 ticks. Neither crossed 200 ticks. The fill-relative and signal-close initial stops and the close and high/low trailing references tie with the chosen reversal. The implementation uses a fill-relative initial stop and an improving best-close trail. The oracle has no recorded window or session-close exits to determine boundary behavior or signal names. Exit grids (`replica/Strategy131/analysis/exit_readings.csv`, regenerable, not committed) · Excursions and range checks (`replica/Strategy131/analysis/diagnose.txt`, regenerable, not committed)

## Free-running fidelity

| Sample | Oracle | Simulated | Exact with excursions | Entry recall | Entry precision | Replay net | Oracle net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full local primary overlap | 40 | 71 | 39 | 97.5% | 54.9% | −$170 | −$1,000 |
| Before the shorter run starts | 26 | 43 | 25 | 96.2% | 58.1% | +$420 | +$150 |
| Shorter audit window | 14 | 28 | 14 | 100.0% | 50.0% | −$590 | −$1,150 |

The one missing oracle trade is a long stamped 2023-02-28 21:40. The candidate qualified the same long but also entered on the earlier 21:35 fill and was still long at the keyed fill. No other covered primary oracle trade is missing. The 32 primary extras are listed in the comparison ledger. The shorter oracle uses overlapping market history, so its score measures a repeated run window. Comparison ledger (`replica/Strategy131/analysis/comparison_ledger.csv`, regenerable, not committed) · Replay checks (`replica/Strategy131/analysis/finalize.txt`, regenerable, not committed)

## What remains unresolved

- The exact entry trigger, including why entries are filtered within the two observed audit fill bars. The approximation's opening gate improves precision from 2.0% over the full window to 54.9%, retaining the same 39 shared complete trades.
- The keyed meaning of `RequireOppositeDelta` on Minute bars. A Minute OHLCV aggregate lacks the aggressor classification required to recover bid/ask delta. The published series gives reason to test Volumetric data, and the two provided Minute oracles cannot identify whether delta accounts for the extras. The candidate's Volumetric branch and risk-order controls have no native comparison result.
- The full primary range has 36 trades earlier than the local input. Native NinjaScript compilation, native historical replay against both full oracle windows, and file hash comparisons are pending. The two exact replay recipes are in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy131/RESULT.json).

## Reproduce the analysis

The Python scripts use the standard library, read input in place, and write only into this deliverable. From the workspace, run `analysis/profile_oracle.py`, `analysis/diagnose.py`, `analysis/inspect_transitions.py`, `analysis/replay.py`, `analysis/refine.py`, and `analysis/finalize.py` with Python 3 in that order. Redirect standard output to the like-named `.txt` file in `analysis/`. Raw replay log (`replica/Strategy131/analysis/replay.txt`, regenerable, not committed) · Refinement log (`replica/Strategy131/analysis/refine.txt`, regenerable, not committed) · Final verification (`replica/Strategy131/analysis/finalize.txt`, regenerable, not committed)
