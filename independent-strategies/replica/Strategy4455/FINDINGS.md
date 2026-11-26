# Strategy 4455 replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy4455Indep.md](../../Strategy4455Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Partial replication on the primary oracle.** The independent replay recovered 1,958 of 1,958 primary oracle trades within local coverage, including entry and exit prices, time stamps, labels, quantity, MAE, MFE and P&L. It produced three extra longs, giving 100% recall and 99.847% precision. The complete 740-row 15-minute replay is byte-identical to its keyed oracle. Native NT8 verification remains pending. [Machine-readable result](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy4455/RESULT.json)

## Oracle census

| Audit | Trade count | Long / short | Stop / target | MACD / session close / reversal | Same-bar exits | Net |
|---|---:|---:|---:|---:|---:|---:|
| Primary, NQ 5m, 2019–2026 | 3,814 | 1,827 / 1,987 | 2,066 / 924 | 698 / 95 / 31 | 1,283 | −$101,800 |
| NQ 15m, 2023–2026 | 740 | 330 / 410 | 492 / 220 | 14 / 14 / 0 | 504 | −$16,535 |
| NQ 5m, Nov 2025–Nov 2026 | 562 | 273 / 289 | 376 / 157 | 19 / 10 / 0 | 355 | −$16,715 |

Every export starts at trade index 0 and uses one NQ contract at $20 per point. The primary has entries in all 24 hours, Sunday evening through Friday, and 1–12 entries per active date or session. Its median holding time is 10 minutes, 95th percentile 100. The 15-minute and short-window 5-minute medians are zero. The primary has 526 next entries one bar after the previous exit, including 12 after `MACD Exit` within the local window. All 31 same-stamp re-entries in the full primary are opposite-side reversals with outgoing `Close position` labels. All 1,301 targets across the three exports earn 20 points. P&L per point, exit and entry distributions, session counts and UI settings are in the census output (`replica/Strategy4455/analysis/census.txt`, regenerable, not committed).

## Evidence and local replay scope

The June post specifies strict AND and filter switches. The 2021 Strategy 4 post gives ADX rising versus two bars ago. The open Strategy 5 strategy supplies the two-bar event-style entry cross, the one-bar MACD exit, and the exact indicators. Open archive `@MACD.cs`, `@ADX.cs`, `@RSS.cs`, `@RSI.cs` and `DoubleStochasticsinput.cs` supply the indicator formulas. All trading thresholds and protection distances come from the documented rules and panel. The settings extraction accepts whitelisted UI scalar names and skips restricted fields. [Source citations](../../Strategy4455Indep.md#evidence-for-the-rule)

The replay builds session-aligned end-stamped OHLC bars from the original NQ minute dump. It uses 17:00–16:00 Central sessions and actual early finishes in the dump. The last minute ends at 15:59 on November 13, 2026, and the final 5- and 15-minute buckets retain the regular 16:00 label. Every local oracle entry and exit stamp maps to a bar. The primary score begins on December 12, 2022 at 19:10 CT, after 300 locally available signal bars. The shorter runs use the prior local bars to seed indicators and require 50 bars after their run starts before they can trade. [Replay code](analysis/replay.py)

Conditional entry tests start each next-entry search when the oracle's own position is flat, or one bar before a recorded managed reversal while the prior oracle position is open. They require the same entry stamp and direction. Conditional exits start at the oracle's entry stamp and price and require the same exit stamp, price and label. The free-running replay starts flat and uses only prices, indicators and the fixed candidate rules. Exact row counts compare all economic and descriptive fields. The ordinal column is checked separately by byte comparison when the full trade list is available.

## Fixed entry readings

Each number below is the count of exact conditional next entries. Denominators are 1,957 for the primary overlapping 5-minute run, 739 for 15-minute and 561 for short-window 5-minute. The exact readings and per-bar signal coverage are in the replay output (`replica/Strategy4455/analysis/replay.txt`, regenerable, not committed).

| MACD entry and filters | Primary 5m | 15m | Short 5m |
|---|---:|---:|---:|
| Two-bar crossover, ADX above two-bars-back, strict AND | **1,956** | **739** | **560** |
| Two-bar crossover, ADX above one-bar-back, strict AND | 1,515 | 589 | 451 |
| One-bar crossover, ADX above two-bars-back, strict AND | 1,171 | 390 | 310 |
| One-bar crossover, ADX above one-bar-back, strict AND | 917 | 317 | 248 |
| Current MACD relative to two-bars-back endpoint, ADX above two-bars-back, strict AND | 1,704 | 664 | 477 |
| Current MACD relative to two-bars-back endpoint, ADX above one-bar-back, strict AND | 1,347 | 533 | 390 |
| Two-bar crossover, two-bar ADX rise, ANY | 450 | 239 | 156 |
| Two-bar crossover, two-bar ADX rise, ADX only | 770 | 331 | 235 |
| Two-bar crossover, DS only | 707 | 306 | 232 |

Every observed entry has the selected signal on its immediately preceding bar. The local model predicts an earlier trade in the same one search interval in the two 5-minute runs. The entry-fill rule is next-bar open plus 2 ticks in the order direction, bounded by the bar's range. It gives 1,958/1,958, 740/740 and 562/562 exact entry prices. Unbounded slippage gives 1,836, 715 and 541 respectively.

## Position and MACD exit readings

Cells give conditional next entries / exact conditional exits as counts. Exit denominators are 1,958, 740 and 562.

| Reading | Primary 5m | 15m | Short 5m |
|---|---:|---:|---:|
| Reversal before MACD exit, one-bar exit crossover | **1,956 / 1,958** | **739 / 740** | **560 / 562** |
| Reversal before MACD exit, two-bar exit crossover | 1,956 / 1,889 | 739 / 731 | 560 / 548 |
| MACD exit before reversal, one-bar exit crossover | 1,948 / 1,950 | 739 / 740 | 560 / 562 |
| MACD exit before reversal, two-bar exit crossover | 1,948 / 1,881 | 739 / 731 | 560 / 548 |
| Flat-only entry, one-bar exit crossover | 1,948 / 1,950 | 739 / 740 | 560 / 562 |
| Flat-only entry, two-bar exit crossover | 1,948 / 1,881 | 739 / 731 | 560 / 548 |

## Historical fill readings

The selected fill model applies bounded slippage to market and stop-market fills. Limits need trade-through and use no slippage. When both protection levels are reached, the simulated path visits the extreme closer to the open first. Pending market exits take the next open. On the last bar, protection can fill during the bar and the remaining position exits at the session close with bounded slippage. The NinjaScript uses NT's native fill engine for these events.

| Exit reading | Primary 5m, out of 1,958 | 15m, out of 740 | Short 5m, out of 562 |
|---|---:|---:|---:|
| Fill base, nearest extreme first | **1,958** | **740** | **562** |
| Fill base, stop first | 1,935 | 713 | 547 |
| Fill base, target first | 1,897 | 668 | 533 |
| Signal close base, nearest extreme first | 516 | 107 | 96 |
| Signal close base, stop first | 515 | 106 | 95 |
| Signal close base, target first | 506 | 96 | 90 |
| Selected model with unbounded market and stop slippage | 1,852 | 716 | 540 |
| Selected model with limit fill on touch | 1,937 | 737 | 558 |
| Selected model with unbounded session-close slippage | 1,953 | 740 | 561 |
| Selected model with session close ahead of protection | 1,954 | 732 | 560 |

## Excursions and free-running scores

MAE and MFE use both executions and the OHLC range of each held bar that closes before exit. The session-close exit bar also contributes its range. These are reporting calculations for the Python replay. Native NinjaTrader reports the excursions for its own orders.

| OHLC reporting reading | Exact MAE and MFE, primary 5m | 15m | Short 5m |
|---|---:|---:|---:|
| Before exit plus session-close bar | **1,958** | **740** | **562** |
| Before exit only | 1,928 | 728 | 555 |
| Include all exit bars | 219 | 27 | 31 |
| Before exit, exclude entry bar | 1,242 | 575 | 399 |

| Free-running metric | Primary 5m | 15m | Short 5m |
|---|---:|---:|---:|
| Simulated / oracle trades | 1,961 / 1,958 | 740 / 740 | 565 / 562 |
| All-fields exact, ignoring ordinal | 1,958 | 740 | 562 |
| Recall / precision by entry time and side | 100% / 99.847% | 100% / 100% | 100% / 99.469% |
| Identical rows divided by the union of trade lists | 99.847% | 100% | 99.469% |
| Simulator / oracle net | −$49,160 / −$49,425 | −$16,535 / −$16,535 | −$16,450 / −$16,715 |

The independently serialized 15-minute CSV and the oracle both hash to `baf66534811f8a9ddae28548941941a09fe94ebc738a07ea2a260fc456095a88`. All 562 short-window oracle rows occur in the primary export and agree apart from row numbers. The primary also has a November 2, 2025 19:10 entry during the short run's 50-bar startup warm-up. Both 5-minute runs show the same October 2026 discrepancy. Excursion diagnostics (`replica/Strategy4455/analysis/excursions.txt`, regenerable, not committed), simulated 15-minute CSV (`replica/Strategy4455/analysis/cmp15_simulated_trades.csv`, regenerable, not committed)

## Residual and native follow-up

The October 19, 2026 trading session contains the only residual. Both keyed runs close a long at 22:25 on October 18 and next enter at 07:35 on October 20. The independent produces these three additional longs between them.

| Local fill stamp, CT | Simulated exit | P&L |
|---|---|---:|
| 2026-10-18 22:30 | `Profit target` at 22:30 | +$400 |
| 2026-10-18 22:35 | `MACD Exit` at 23:00 | +$75 |
| 2026-10-19 01:10 | `Stop loss` at 01:15 | −$210 |

All 276 bars in the session have continuous 5-minute stamps. At 22:25, MACD diff rises through zero, ADX is 41.156947 versus 38.280679 two bars earlier, and DS is 97.788041. The 22:30 signal bar continues to pass on the second lookback bar. At 01:05, a separate upward cross has ADX 32.252839 versus 32.055019 and DS 91.338509. The keyed exports supply no fills in this interval to independently compare the decisive OHLC and indicator values. A platform data difference or an additional entry gate remains possible. The replica uses the same published rule throughout. Signal and continuity diagnostics (`replica/Strategy4455/analysis/excursions.txt`, regenerable, not committed), primary replay differences (`replica/Strategy4455/analysis/doc5_replay_diffs.csv`, regenerable, not committed)

The local dump cannot establish trade parity for 2019 through the start of the scored window. The native box comparisons in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy4455/RESULT.json) cover the full audits and can distinguish a local data difference from a native execution or signal difference. The optional risk and window controls were off in all three oracles, so their independent implementation has no keyed parity claim.

## Reproduce the local evidence

Run `python3 -B analysis/census.py`, `python3 -B analysis/replay.py`, `python3 -B analysis/excursions.py` and `python3 -B analysis/deliver.py` from the workspace. Console outputs are saved in the matching `.txt` files. The replay writes its score JSON and mismatch-ledger CSVs. The excursion script writes its own score JSON and the complete simulated 15-minute CSV. The delivery script checks the source defaults, verifies the CSV and regenerates `RESULT.json`. [Source and installation](../../Strategy4455Indep.md)
- 2026-11-24 orchestrator: added 'using NinjaTrader.Gui;' (PropertyEditorAttribute) after a CS0246 compile failure on a7-max; no logic change.
