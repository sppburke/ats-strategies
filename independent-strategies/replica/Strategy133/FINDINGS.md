# Strategy 133 replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy133Indep.md](../../Strategy133Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The free-running historical replay matches both saved trade exports byte for byte. The C# class implements the measured default rule and delegates historical order execution to NinjaTrader's managed orders. Native compilation and the class's native trade export still need verification.

The requested archive replay-standard document returned a historical license-related fingerprint during a tool excerpt. It played no role in the replication or deliverables. The user-defined clean-room acceptance is consequently **blocked**. The technical measurement is an **exact candidate**.

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](../../replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table of [Strategy133Indep.md](../../Strategy133Indep.md).

## Census

The trade exports have no header. Trade 0 is included. All timestamps here use the Central platform clock. CME trading days use the 17:00 session boundary.

| Measure | NQ Tick 150 | NQ Minute 1 |
|---|---:|---:|
| Trades | 2,414 | 10,225 |
| Long / short | 1,206 / 1,208 | 5,418 / 4,807 |
| Stop loss / Profit target | 1,665 / 656 | 6,840 / 2,042 |
| MidBandExit / Flatten | 70 / 23 | 1,267 / 76 |
| Entry hours 21 / 22 / 23 / 00 | 290 / 1,075 / 1,024 / 25 | 1,160 / 4,561 / 4,398 / 106 |
| Sessions | 67 | 266 |
| Trades per session, min / median / max | 2 / 32 / 151 | 14 / 33.5 / 83 |
| Trades by CME weekday, Mon through Fri | 443 / 471 / 457 / 538 / 505 | 2,167 / 2,074 / 2,086 / 1,840 / 2,058 |
| Same entry and exit stamp | 1,690 | 4,960 |
| Median holding time | 0 seconds | 60 seconds |
| Entry one bar after prior exit | 1,856 / 2,413 | 7,741 / 10,224 |
| Quantity and point value | 1, $20/point | 1, $20/point |
| Gross P&L | +$6,400 | −$22,690 |

The primary uses the supplied 245,732 native tick bars starting 2026-08-12 17:00:28.312 at bar 0. Every trade stamp maps to the supplied bars. There are 59 duplicate bar stamps. On September 15 at 22:21:47.408, successive bars share a stamp. Trade 627 exits on bar 69,570 and trade 628 both enters and exits on bar 69,571. Matching the latter's open and its feasible exit resolves the alignment. With ordered mapping, all 2,414 tick fills and all 10,225 minute fills equal the open. Census output (`replica/Strategy133/analysis/census.txt`, regenerable, not committed) · Alignment and state output (`replica/Strategy133/analysis/state.txt`, regenerable, not committed)

## Entry findings

Candidate parameters are taken from the supplied panel. Alternatives change interpretations of those settings and order semantics. The release post places Strategy 133 in the evening and explicitly withholds the order rules. The open archive source listed in the catalog is a generated wrapper without strategy logic. [Release post:62–69](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L62) · [Catalog:8–26](../../../strategies/strategy-133.md#L8)

The conditional test starts each prediction from the preceding oracle exit. It checks the next fill time, direction and exact entry price. The first entry starts from the warm-up history. The table shows representative readings, with every scored variant in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy133/RESULT.json) and the raw logs below.

| Reading | Tick exact / 2,414 | Minute exact / 10,225 |
|---|---:|---:|
| Raw wick within 4 ticks, same-bar re-evaluation after any exit | 2,376 | 9,961 |
| Rounded-band wick proximity with same next-open fill | 2,349 | 9,794 |
| Previous band's wick proximity | 2,195 | 9,313 |
| Raw wick penetration, no offset | 2,146 | 8,828 |
| Raw wick proximity, close-offset marketable limit | 2,253 | 8,594 |
| Average absolute bandwidth gate at 100% | 1,384 | 6,537 |
| Average normalized bandwidth gate at 100% | 1,381 | 6,534 |
| Skip dual-band signals, re-evaluate immediately | 2,385 | 10,055 |
| Skip dual signals, target overlap suppresses reversal only on its bar | 2,389 | 10,066 |
| Skip dual signals, every target overlap restricts reversal for the window | 2,407 | 10,186 |
| Restrict only if target overlap and a sole opposing signal occur together | **2,414** | **10,225** |

With the outer wick proximity reading, early predictions cluster after profitable exits, including dual-band bars and bars where a queued mid-band exit competes with a working target. The dual-band rule eliminates 9 tick misses and 94 minute misses. Restricting the opposite direction only when the overlap bar proposes that sole opposing entry eliminates the rest. A later same-direction submission reopens both directions, as does the end of the trading window. A stop-only overlap fails the test. Requiring the target to trade through in the same bar, with the strict inequality used by historical limits, is enough. The order engine's reason for keeping this state and the behavior of alternate `ReentryBars` values remain unobserved. [Fixed readings](analysis/spec.md) · Entry scores (`replica/Strategy133/analysis/entries.txt`, regenerable, not committed) · Conflict scores (`replica/Strategy133/analysis/conflicts.txt`, regenerable, not committed) · Overlap scores (`replica/Strategy133/analysis/overlap.txt`, regenerable, not committed)

## Exit findings

The exit test uses each oracle fill with the chart's actual bar position. The winning rule matches name, bar stamp and tick price on all entries. The model includes the bracket on the entry bar and requires trade-through for the profit target. Stops apply exactly 16 ticks from the fill and use open gaps. Targets apply 40 ticks from the fill and use the target price clipped to the bar's range. When a target has already been crossed at the open it takes priority over a queued `MidBandExit` or `Flatten`. Otherwise the queued exit fills at the open. The mid-band check uses the close and `Flatten` takes precedence outside the trading window.

| Reading | Tick exact / 2,414 | Minute exact / 10,225 |
|---|---:|---:|
| Closer extreme first, queued market first, target open improvement | 2,408 | 10,199 |
| Always stop first with those order priorities | 2,399 | 10,172 |
| Mid-band wick with those order priorities | 2,339 | 9,299 |
| Brackets start after the entry bar | 719 | 5,239 |
| 40% of fill-to-middle distance | 1,424 | 5,452 |
| 40% of fill-to-opposite-band distance | 1,666 | 6,875 |
| Target at open gap first, exact target level on any gap | 2,414 | 10,221 |
| Target at open gap first, target clipped to bar range | **2,414** | **10,225** |

The minute run distinguishes clipping from always using the nominal target. Four targets improve by 1, 2, 3 and 10 ticks, respectively. Completed entry-through-pre-exit bars plus both fill prices reproduce each excursion. For same-bar round trips, those two prices are sufficient. Exit alternatives (`replica/Strategy133/analysis/exits.txt`, regenerable, not committed) · Gap and excursion output (`replica/Strategy133/analysis/refine.txt`, regenerable, not committed)

## Free-running comparison

The end-to-end replay starts flat, fills each pending entry or exit from the simulated state, and uses the oracle only after producing the trades. Recall and precision include side, entry timestamp, entry signal and exact fill price. Row identity also includes the exit, MAE, MFE and P&L. Byte equality additionally includes instrument label, quantities, order, IDs, number formatting and line endings.

| Run | Sim / oracle trades | Fully identical | Recall | Precision | Sim / oracle gross P&L |
|---|---:|---:|---:|---:|---:|
| Primary Tick 150 | 2,414 / 2,414 | 100% | 100% | 100% | +$6,400 / +$6,400 |
| Secondary Minute 1 | 10,225 / 10,225 | 100% | 100% | 100% | −$22,690 / −$22,690 |

- Tick SHA-256 `2da05b8633b09a6a2440ab85a950fc0d609f2ce2a3c95306678c632dfd3db889`.
- Minute SHA-256 `4847205dddd9d383a740547b47d9e31aa8e96b9a49aff8cacc718cf800fc6801`.

The skip-duals model without overlap handling still produces 2,592 tick trades and 10,980 minute trades, against 2,414 and 10,225. It retains 99.96% and 99.87% of the reference rows while adding trades. Free replay precision drops to 93.09% and 93.01%. Suppressing every overlap creates the opposite error and removes valid trades. Replay output (`replica/Strategy133/analysis/replay.txt`, regenerable, not committed)

## Reproduction and scope

All execution scripts use Python 3's standard library. They read the trade exports and market data in place. The supplied audit settings are transcribed into code and documentation. Protected binaries and build internals were excluded. Run these commands from the working directory to regenerate the logs and verdict:

```sh
for study in census study entries exits refine state conflicts overlap replay package_result; do
    PYTHONDONTWRITEBYTECODE=1 python3 -u "analysis/${study}.py" > "analysis/${study}.txt"
done
```

`replay.py` compares the regenerated export bytes in memory and writes replay_metrics.json (`replica/Strategy133/analysis/replay_metrics.json`, regenerable, not committed). `package_result.py` records all 295 scored comparisons and validates panel/API defaults in the source text. The native candidate and exact replay settings are in [Strategy133Indep.cs](../../Strategy133Indep.cs), [Strategy133Indep.md](../../Strategy133Indep.md) and [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy133/RESULT.json).

The byte match covers the two recorded default configurations. Optional filters, runner settings, exact bandwidth formula below a threshold of 100%, and keyed live order routing remain unverified. The class uses native working brackets and flat re-entry checks, so the order callbacks, fills and excursion accounting should be compared again on NT 8.1.7.2.
