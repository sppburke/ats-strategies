# Strategy 134 replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy134Indep.md](../../Strategy134Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The selected rule is a **two-close reclaim of the latest confirmed Swing(5) level**, with a market exit on a strict close through that adverse level or on the first bar close outside the window. It reproduces every comparable local trade across NQ, ES, YM and RTY. A tool read of the archived replay-format report inadvertently surfaced an unrelated license fingerprint. That incident voids this run under the task's hard rule, so [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy134/RESULT.json) records `blocked`. The technical result and the procedural status are both recorded here.

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](../../replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table of [Strategy134Indep.md](../../Strategy134Indep.md).

## Evidence and oracle profile

The July debut provides the early-evening placement and explicitly withholds the mechanics. The archive lists the July release as compiled. The open Wyckoff example interprets a support bounce as a wick below a confirmed Swing low and a close back above it. It describes the mirror condition for resistance and includes a volume test. The standard Swing source establishes how confirmed levels persist and how the dot plots reset. The open Enhanced wrapper supplies clock and window-end readings. The candidate tests use only those rules, the panel and the trade records. No numeric parameter was fitted. [July post:62](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L62) [July post:89](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L89) [Deployment audit:66](../../../KEY-FREE-DEPLOYMENT.md#L66) [Workflow:147](../../WORKFLOW.md#L147) [WyckoffStrategy.cs:74](../../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs#L74) [@Swing.cs:129](../../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs#L129) [Strategy49_A_Enhanced.cs:95](../../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy49_A_Enhanced.cs#L95)

| Primary NQ oracle | Observation |
|---|---|
| Run | NQ 12-26, Minute 34, 01/01/2019–11/13/2026, 368 trades, +$48,490 before costs. |
| Side and names | 156 longs `BounceOffSupport` → `ExitLong`. 212 shorts `RejectionFromResistance` → `ExitShort`. |
| Quantity and point value | One contract on every row. $20 per point on all 366 nonzero results. Zero commission on every row. |
| Entries by hour, Central | 18h 87, 19h 55, 20h 80, 21h 40, 22h 76, 23h 30. Earliest 18:08, latest 23:14. |
| Exits by hour, Central | 18h 10, 19h 23, 20h 14, 21h 11, 22h 39, 23h 271. The 23:48 stamp accounts for 256 exits. |
| Entries and exits by weekday | Sunday 88, Monday 76, Tuesday 83, Wednesday 61, Thursday 60. |
| Holding times | 34–340 minutes, median 136. No trade crosses into another session. |
| Trades per active evening date and session | 311 with one, 27 with two, 1 with three. |
| Same-session re-entries | 29, all on the preceding trade's side. In 19 of the 29, the re-entry stamp is one bar after the exit stamp, allowing a signal at the exit-fill bar's close. |

All 368 entry stamps and 368 exit stamps are on the 34-minute grid from 17:00 Central. The first signal-eligible bar closes at 17:34. The in-window close at 22:40 can submit an entry stamped 23:14. At 23:14 the window is closed and the market flatten fills at the next open with stamp 23:48. This timing explains the late fills without shifting the clock or applying the time filter to the fill stamp. For the 164 comparable NQ rows, all entry and exit prices equal their fill bars' opens to the tick. The previous close equals only 29 of the 164 exit prices. Oracle census (`replica/Strategy134/analysis/census.txt`, regenerable, not committed) Model output (`replica/Strategy134/analysis/model_NQ.txt`, regenerable, not committed)

The audit contains 20 replay configurations. The fit metadata uses `<ATSFIT>` for the instrument, and the trade rows identify the actual contracts. The unsuffixed fit is 6J 12-26 and its export exactly duplicates `__6J`. The ZS export is ZS 01-27. The other fit exports have distinct trade counts, from 94 for ZW through 362 for 6J. Every fit uses the same default panel, bars, execution settings and 2023–2026 window. Allowlisted inventory (`replica/Strategy134/analysis/inventory.json`, regenerable, not committed) [Replay configurations](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy134/RESULT.json)

## Entry readings

The next-entry test starts each search at the oracle's preceding exit-fill bar, where a flat strategy can evaluate a new signal at the close. It scores the first predicted entry stamp and side, including cases where the candidate would enter too early. The oracle-signal column checks the rule at the actual preceding signal bar in isolation. Free runs use the X02 exit rule and NQ data from the primary overlap. Full trade matching includes MAE and MFE. [Model code](analysis/model.py) [Fixed rules](analysis/readings.py)

| Reading | Next entry | Oracle signal | Full matches / simulated | Simulated net |
|---|---:|---:|---:|---:|
| E01 · Wick strictly through, close strictly back inside | 70/163 | 159/164 | 155/336 | $18,655 |
| E02 · Wick at or through, close strictly back inside | 69/163 | 159/164 | 155/338 | $16,365 |
| E03 · Wick strictly through, close may end at the level | 68/163 | 159/164 | 152/340 | $18,365 |
| E04 · E01 plus directional candle body | 99/163 | 160/164 | 157/249 | $22,080 |
| E05 · E01 with open at or inside the level | 6/163 | 13/164 | 13/232 | $2,120 |
| E06 · E01 with previous close at or inside the level | 1/163 | 3/164 | 3/229 | −$5,505 |
| E07 · E01 with open example's volume rule | 1/163 | 2/164 | 2/5 | $3,195 |
| E08 · E01 using the level known one bar ago | 66/163 | 159/164 | 155/349 | $22,095 |
| E09 · E01 using the prior unbroken dot | 0/163 | 0/164 | 0/166 | −$14,840 |
| **E10 · Two closes reclaim the same current swing** | **163/163** | **164/164** | **164/164** | **$25,915** |
| E11 · Trend breakout on close through opposite swing | 1/163 | 1/164 | 1/279 | $14,435 |
| E12 · Trend breakout on wick through opposite swing | 1/163 | 2/164 | 2/391 | $15,445 |
| E13 · Contrarian entry on wick through adverse swing | 0/163 | 3/164 | 1/434 | $1,760 |
| E14 · E10 requires strict prior-close separation | 159/163 | 160/164 | 160/160 | $24,350 |
| E15 · E14 compares prior close against the previously known swing | 56/163 | 160/164 | 158/497 | $20,220 |
| E16 · E10 compares prior close against the previously known swing | 58/163 | 164/164 | 162/501 | $21,785 |
| E17 · E14 allows equality on the current close | 157/163 | 160/164 | 160/164 | $23,990 |

`E10` also predicts all next entries in the consecutive covered pairs for ES (163/163), YM (128/128) and RTY (148/148). Prior-close equality matters. Using yesterday's or the previous bar's previously known level for that close admits many additional signals, particularly when a swing confirms and is backfilled. ES (`replica/Strategy134/analysis/model_ES.txt`, regenerable, not committed) YM (`replica/Strategy134/analysis/model_YM.txt`, regenerable, not committed) RTY (`replica/Strategy134/analysis/model_RTY.txt`, regenerable, not committed)

## Exit readings

Each reading starts with the oracle's entry bar and side. All test the default market flatten at the first out-of-window close. Exact means exit name, timestamp and price to the tick. The inside-window counts are based on the exit signal bar. Model output (`replica/Strategy134/analysis/model_NQ.txt`, regenerable, not committed)

| Reading | NQ exact | Inside-window exact | ES exact | YM exact | RTY exact |
|---|---:|---:|---:|---:|---:|
| X01 · Window flatten only | 111/164 | 0/53 | 114/164 | 87/129 | 108/149 |
| **X02 · Strict close through current adverse swing** | **164/164** | **53/53** | **164/164** | **129/129** | **149/149** |
| X03 · Close at or through adverse swing | 164/164 | 53/53 | 162/164 | 126/129 | 144/149 |
| X04 · Wick strictly through current adverse swing | 119/164 | 39/53 | 123/164 | 97/129 | 113/149 |
| X05 · Wick at or through current adverse swing | 117/164 | 38/53 | 117/164 | 94/129 | 107/149 |
| X06 · Close through adverse level frozen at entry signal | 150/164 | 50/53 | 131/164 | 113/129 | 139/149 |
| X07 · Wick through adverse level frozen at entry signal | 99/164 | 37/53 | 96/164 | 81/129 | 102/149 |
| X08 · Close through adverse level known one bar ago | 155/164 | 51/53 | 151/164 | 122/129 | 145/149 |
| X09 · Opposite E01 bounce or rejection | 102/164 | 0/53 | 110/164 | 87/129 | 104/149 |
| X10 · Wick reaches opposite swing | 100/164 | 0/53 | 106/164 | 85/129 | 100/149 |
| X11 · Close through opposite swing | 103/164 | 0/53 | 108/164 | 85/129 | 101/149 |
| X12 · X02 adverse break or X10 opposite wick touch | 153/164 | 53/53 | 156/164 | 127/129 | 141/149 |
| X13 · X02 adverse break or X11 opposite close through | 156/164 | 53/53 | 158/164 | 127/129 | 142/149 |
| X14 · Close through adverse extreme of entry-signal candle | 120/164 | 15/53 | 117/164 | 85/129 | 119/149 |
| X15 · Close through adverse extreme of previous candle | 91/164 | 20/53 | 81/164 | 72/129 | 88/149 |
| X16 · X02 with prior close at or on favorable side of current swing | 164/164 | 53/53 | 164/164 | 129/129 | 149/149 |
| X17 · X02 with prior close strictly on favorable side of current swing | 164/164 | 53/53 | 163/164 | 127/129 | 148/149 |
| X18 · X02 with prior close at or on favorable side of previously known swing | 164/164 | 53/53 | 164/164 | 129/129 | 149/149 |

X02, X16 and X18 tie on all measured exits. E10 puts the entry signal close on the favorable side. A swing low confirmed on a bar cannot lie above that bar's low, and a confirmed swing high cannot lie below that bar's high. A strict adverse close against a newly confirmed level can first trigger on a subsequent bar. X02 is the simplest reading consistent with the observed window logic. X03 ties on NQ, and ES, YM and RTY each contain cases that require a strict exit comparison.

MAE and MFE both match 164/164 NQ rows when the simulation uses the entry-through-pre-exit bar ranges and includes the exit open. Using the whole exit-fill bar drops the combined score to 73/164. The half-open and inclusive-end clock readings give the same default result because none of the four reconstructed series contains a bar ending at exactly 17:30 or 22:45. The source follows the archived open Enhanced wrapper's half-open convention. Excursion checks (`replica/Strategy134/analysis/model_NQ.txt`, regenerable, not committed) Clock checks (`replica/Strategy134/analysis/window_replay.txt`, regenerable, not committed)

## Free-running validation

The replay aggregates the local, end-labeled minute data into session-anchored bars and uses the indicator's five-bars-left and five-bars-right confirmation rules. New high/low candidates must beat all older bars and may equal a newer bar. The selected read uses the retained historical Swing series. All comparisons below use E10 and X02, one contract and zero slippage. The primary overlap starts on 2022-12-21 01:30 Central after the 300-bar local warmup. Extending the comparison past the start of January adds zero primary oracle rows.

| Oracle and comparison span | Simulated / oracle | Full matched | Net on each side | Local serialization |
|---|---:|---:|---:|---|
| Primary NQ, 2022-12-21–2026-11-13 | 164 / 164 | 164 | $25,915 | All fields other than the full-run row index |
| NQ fit, 2023-01-01–2026-11-13 | 164 / 164 | 164 | $25,915 | SHA-256 equal, `ee7c8f5f…` |
| Short NQ, 2025-11-01–2026-11-13 | 63 / 63 | 63 | $17,520 | SHA-256 equal, `69fe4ed4…` |
| ES fit, 2023-01-01–2026-11-13 | 164 / 164 | 164 | −$9,075 | SHA-256 equal, `4cc54315…` |
| YM fit, 2023-01-01–2026-11-13 | 129 / 129 | 129 | $510 | SHA-256 equal, `b03be17a…` |
| RTY fit overlap, 2023-05-24–2026-11-13 | 149 / 149 | 149 | $5,745 | Field comparison, ignoring full-run row index and numeric text formatting |

NQ primary overlap has 100% entry recall, 100% entry precision and 100% identical trades. The four complete local CSVs were generated from the minute data and model, then compared with the saved audit bytes. The 164 fit NQ and 63 shorter NQ rows are subsets of the primary export that match it on every column except the row index. Window replay output and hashes (`replica/Strategy134/analysis/window_replay.txt`, regenerable, not committed) Oracle census (`replica/Strategy134/analysis/census.txt`, regenerable, not committed)

Carrying the whole local minute history into a fit run gives 165 ES trades and 130 YM trades. Both extra entries are January 2, 2023 at 19:50 Central. Using the recorded `From` date starts the bar stream at January 2 at 17:34. The 19:16 signal bar is then index 3 and fails the 20-bar trade minimum. The January 2 date is a consequence of the run's loaded bars, with calendar-date and CME-session-date interpretations selecting the same time series. The native strategy uses `CurrentBar` and the Analyzer's date handling. [Window replay](analysis/window_replay.py)

## Remaining verification

The worktree contains a technically exact candidate for the covered defaults. Native compilation on NT 8.1.7.2 and the SHA-256 comparison against the full 368-row primary export are open. The primary's earlier 204 trades and RTY's first 18 oracle trades precede their warmed local coverage. The other contract roots in the audit have no matching minute input here. The custom window, direction and flatten choices follow the open wrapper and panel convention and have no alternate audit settings to test. [Strategy source](../../Strategy134Indep.cs) [Analyzer replay handoff](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy134/RESULT.json)

## Reproduce locally

Run from this directory with Python 3. The audit and minute files are read in place.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 analysis/census.py > analysis/census.txt
for instrument in NQ ES YM RTY; do
    PYTHONDONTWRITEBYTECODE=1 python3 analysis/model.py "$instrument" > "analysis/model_$instrument.txt"
done
PYTHONDONTWRITEBYTECODE=1 python3 analysis/window_replay.py > analysis/window_replay.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/handoff.py > analysis/handoff.txt
```
