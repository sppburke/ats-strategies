# Strategy 120a Enhanced replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy120aEnhIndep.md](../../Strategy120aEnhIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

## Result

| Run | Conditional next entries | Conditional exits | Full trade matches | Entry recall and precision | Net replay vs oracle |
|---|---:|---:|---:|---:|---:|
| Primary NQ, warm overlap | 996/996 | 996/997 | 996/997 (99.90%) | 100% each | $73,065 vs $73,365 |
| Primary NQ, through November 12 | 995/995 | 996/996 | 996/996 | 100% each | $76,590 vs $76,590 |
| Short NQ, warm overlap | 252/252 | 253/253 | 253/253 | 100% each | $18,660 vs $18,660 |
| Short NQ, full run including start-up | — | — | 266/266 | 100% each | $29,440 vs $29,440 |
| ES fit, warm overlap | 998/998 | 998/999 | 998/999 | 100% each | $7,087.50 vs $7,162.50 |
| YM fit, warm overlap | 990/990 | 990/991 | 990/991 | 100% each | $1,360 vs $1,415 |
| RTY fit, warm overlap | 889/889 | 890/890 | 890/890 | 100% each | −$12,960 vs −$12,960 |

A trade match requires the entry and exit stamps, prices, side, quantity,
signal names, commissions, points, dollars and mode to agree. Prices are
compared to the tick. Entry recall and precision use entry stamp and side.
The model does not calculate MAE or MFE. The 300-bar warm-up lets the local
ATR converge with the already-running native ATR. The primary warm scoring
range is 2022-12-29 20:00 Central through 2026-11-13 16:00 Central.

The primary's sole residual is a 16:00 session-close exit on 2026-11-13.
The minute file ends at 15:59 Central with close 27912.25. Subtracting two
ticks gives 27911.75, versus the native fill of 27926.75. Both entries were
28088.00 and both trades exited on the 16:00 bar. The $300 difference is
consistent with the missing final minute. ES and YM each have one remaining
residual on that same closing bar. The short NQ configuration hit its bracket
before the incomplete final close. Detailed replay (`replica/Strategy120aEnh/analysis/replay.txt`, regenerable, not committed)

**Disposition.** The measured strategy is a candidate for native exactness.
Acceptance is blocked under the task's hard rules. An excerpt of the archive's
results documentation surfaced a truncated licensing fingerprint in tool
output. The value was neither used in the model nor retained in these
deliverables. The source and replay evidence are preserved so the technical
result can be assessed independently.

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](../../replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table of [Strategy120aEnhIndep.md](../../Strategy120aEnhIndep.md).

## Oracle characterization

- Primary NQ has 2,028 trades from 2019-01-02 through 2026-11-13, all one-contract
  longs labeled `BuyOpen`. All fills are stamped 10:00 Central on weekdays.
  The weekday counts Mon through Fri are 406, 410, 407, 408 and 397. Each traded
  calendar date and exchange session has exactly one entry. Net is $78,160
  before commissions at $20 per point.
- Exits are 1,092 `Profit target`, 265 `Stop loss` and 671
  `Exit on session close`. There are 502 same-bar exits and 654 exits six hours
  after entry. In the local primary overlap 311 trades exit more than five
  elapsed hourly bars after entry. The exit histogram contains no time-cap label.
- The 266-trade short NQ run is the same contract with EntryHour 9 and EntryMinute
  30 on the Central platform. Fills are at 11:00. Exits are 90 targets, 13 stops
  and 163 session closes. The short run begins on 2025-11-03 and ends on 2026-11-13.
- The NQ fit export is byte-identical to the primary. The generic fit export
  is byte-identical to ES fit. The actual per-instrument counts are 1,946–2,030
  across the fit exports. The run matrix uses the export's contract for each
  comparison, including ZS January 2027. The fitting label in the audit is an
  instrument list, with the generic trade export carrying the ES leg.
- The fit exports contain one evening entry, ZC on 2020-10-19 at 21:00. It exits
  via target at 02:00 and the next ZC trade begins at 10:00 that day. Intraday
  filters that exclude the evening session categorically cannot emit the 21:00
  trade. A same-date crossing can emit it if the prior same-date bar is before
  08:30. Without ZC bars, the prior timestamp and cause remain unverified.
  The nominal 60-minute interval reading also cannot generate that evening
  fill from an 08:30 threshold.

The full profiles include the hourly, weekday, direction, size, trade-date,
holding-time, exit-name and P&L distributions, with trade #0 included.
Oracle profiles and allowlisted settings (`replica/Strategy120aEnh/analysis/oracles.txt`, regenerable, not committed)

## Entry readings

The published entry hour and bar period come from the June post. The July
release identifies the engine and the Enhanced panel confirms the numeric
inputs. Conditional tests begin on the actual previous exit bar, or the
following bar for a session-close exit. Free runs use the final exit model.
[June post:177](../../../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L177) [June post:185](../../../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L185) [July post:95](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L95)

| Reading | Conditional next entries | Simulated | Shared | Full matches | Replay net |
|---|---:|---:|---:|---:|---:|
| E1 June calendar date and at-or-after time | 790/996 | 1,203 | 871 | 870 | $137,235 |
| E2 Exchange trading day and at-or-after time | 0/996 | 1,001 | 0 | 0 | $91,190 |
| E3 Adjacent bar clocks cross | 994/996 | 999 | 997 | 996 | $72,965 |
| **E4 Adjacent same-date bar clocks cross** | **996/996** | **997** | **997** | **996** | **$73,065** |
| E5 Adjacent full timestamps cross today's entry time | 790/996 | 1,097 | 891 | 890 | $174,895 |
| E6 Calendar date and at-or-after time before session opens | 996/996 | 997 | 997 | 996 | $73,065 |
| E7 Trading day equals calendar day and at-or-after time | 996/996 | 997 | 997 | 996 | $73,065 |
| E8 Exact bar-close clock | 0/996 | 0 | 0 | 0 | $0 |
| E9 Entry clock falls within the nominal hour | 996/996 | 997 | 997 | 996 | $73,065 |
| E10 Same-date clock crossing strictly above entry time | 995/996 | 998 | 997 | 996 | $74,925 |

E3 emits a Sunday evening trade after each of two Good Friday early closes
in the primary overlap. E10 misses the threshold equality at the 08:30
early close of 2025-01-09. It generates a 19:00 trade that has no corresponding
oracle row. E4, E6, E7 and E9 tie on the local minute files. E4 is the selected
rule because it expresses the first bar crossing the published clock and can
accommodate the isolated ZC evening entry without an instrument-specific
exception. Its support on other bar lengths and session templates is open.
[Fixed readings](analysis/READINGS.md) Entry scores (`replica/Strategy120aEnh/analysis/replay.txt`, regenerable, not committed)

## Exit readings

Each conditional exit starts from the native entry stamp and price. It scores
the first projected exit stamp, label and fill price together. All exit rows
below use E4 in the free run, so all 997 simulated entries share the oracle
stamp and side. The baseline bracket is the solved June absolute-price model
using Enhanced's visible ATR and multipliers. [Strategy120aIndep.cs:73](../../Strategy120aIndep.cs#L73)

| Reading | Conditional exact | Full matches | Primary replay net |
|---|---:|---:|---:|
| X1 June exit approximation with limit touch | 992/997 | 982 | $74,490 |
| X2 Fill-price bracket base with limit touch | 371/997 | 368 | $53,795 |
| X3 Entry-bar open bracket base with limit touch | 448/997 | 444 | $60,435 |
| X4 Signal close and limit trade-through | 994/997 | 984 | $72,960 |
| X5 X4 with target-first double hits | 994/997 | 984 | $72,960 |
| X6 X4 with a market exit after five elapsed bars | 685/997 | 677 | $65,325 |
| X7 X4 with a market exit after five held bars | 638/997 | 631 | $67,130 |
| X8 X4 with zero slippage on session-close exits | 677/997 | 670 | $76,160 |
| X9 X4 with stop/target gaps ignored | 994/997 | 984 | $72,960 |
| X10 Fill-price bracket base and limit trade-through | 371/997 | 368 | $52,580 |
| X11 X4 with slippage bounded to bar high/low | 996/997 | 996 | $73,065 |
| X12 X11 with the closest-to-open extreme first | 996/997 | 996 | $73,065 |
| **X13 X12 with target fill bounded to the bar's low** | **996/997** | **996** | **$73,065** |

- Bounding slippage eliminates all ten primary entry price differences and two
  conditional exit differences. All 997 entry prices then agree. The primary X13
  exits match 544/544 targets, 133/133 stops and 319/320 session closes.
- Nearer-extreme handling recovers double hits in the fit replays that the fixed
  stop-first variant misorders. Bounding the target price recovers the ES and
  YM entries on 2026-06-25, when the signal-close target is below the entire
  fill bar. Both native sell limits fill at the local bar's low.
- On 2023-04-05, NQ and YM end at 13:03 in the minute files while ES continues.
  G1, using YM's own last observed minute as its end label, and G2, checking
  against NQ, each match 989/991 full YM trades. G3, checking against NQ and ES,
  labels the incomplete last YM bar at its 14:00 hour end and matches 990/991.
  Its OHLC and P&L are identical to G1. The only remaining YM discrepancy is
  the terminal session's price.
- The NinjaScript delegates historical execution, order collision and price
  handling to the native engine. The OHLC model measures the candidate against
  those fills. It does not add any custom fill handling to the strategy.

[Fixed readings and data handling](analysis/READINGS.md) All conditional and free-running scores (`replica/Strategy120aEnh/analysis/replay.txt`, regenerable, not committed)

## Verification scope

The files needed for a native compile and direct comparison are
[Strategy120aEnhIndep.cs](../../Strategy120aEnhIndep.cs) and [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy120aEnh/RESULT.json).
The matrix covers all 20 supplied oracle paths and preserves their contract,
bar period, date range, hours and panel values. The primary and NQ fit use
08:30. The short audit alone uses 09:30.

Local coverage starts in December 2022 for NQ, ES and YM and in May 2023 for
RTY. Earlier years, instruments without a local oracle/data pair, full CSV
identity and actual compilation on NT 8.1.7.2 are pending. The C# source
preserves the panel and implements the observed long-only path. Enabled
shorts and the enabled EMA filter have no oracle coverage. The fallback
trigger follows the independently verified June source and is untested in
the scored Enhanced configurations.

## Reproduce the local check

Run from the project directory with Python 3. The scripts read the source
bars and audit exports in place.

```sh
python3 -B analysis/oracles.py > analysis/oracles.txt
python3 -B analysis/replay.py > analysis/replay.txt
python3 -B analysis/result.py > analysis/result.txt
```

The iteration logs `replay_initial.txt`, `replay_second.txt` and
`replay_third.txt` preserve the earlier scores as the historical fill
approximations were refined.
