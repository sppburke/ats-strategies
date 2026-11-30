# Strategy 112 replication findings

> **Superseded (2026-11-30).** The [current class page](../../Strategy112Indep.md) reports the final comparison. This record describes the [round 1 archive](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/).

> **Native results.** This is the first research pass's record, written before the NinjaTrader runs. NinjaTrader ran this first class on 2026-11-24: 88 trades sharing 39 of the 72 keyed trades on Second 90, and 96 sharing 46 of the 96 on Minute 2. Rounds 2 and 3 revised the class ([FINDINGS_R2.md](FINDINGS_R2.md), [FINDINGS_R3.md](FINDINGS_R3.md)); the [round 3 native ledger](../../../../ats-strategies-backtests/2026-11-24-replication/round3/R3_112/BOX_RESULT_r3v112.json) records the round-3 revision. Where the text below calls native runs pending, or gives a verdict, it predates those results.

The result is **partial**. The local exit model reproduces **72/72** primary exits when given the keyed entries. The selected key-free signal predicts **32/71** next entries given the keyed position history. Its full-window replay has **88 trades**, **39** of which match the keyed export's trade fields including MAE and MFE when aligned by entry. The keyed export has **72 trades**. The source uses the fixed reading with the highest full-window execution F1 among the tested alternatives. [Strategy112Indep.cs](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/Strategy112Indep.cs) · [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/RESULT.json)

## Oracle census

| Measurement | NQ DEC26 Second 90 | NQ 12-26 Minute 2 |
|---|---:|---:|
| Trades, including row 0 | 72 | 96 |
| Long / short | 40 / 32 | 46 / 50 |
| Stops / targets / session-close exits | 65 / 6 / 1 | 85 / 10 / 1 |
| Calendar entry dates / futures sessions | 12 / 11 | 21 / 19 |
| Distinct entry hours, Central | 21 | 21 |
| Min / median / max holding minutes | 0 / 3 / 445.5 | 0 / 4 / 692 |
| Same-bar round trips | 23 | 35 |
| More than 240 minutes | 3 | 3 |
| Positive P&L | 7 | 11 |
| Net USD, commission off | −2,110 | +430 |

Every row is one contract with `PolarLong` or `PolarShort` as its entry name. Each point has a P&L value of $20. The most active primary entry hours were 14:00 (10), 08:00 (8) and 19:00 (7). Across individual futures sessions there are 3–9 primary entries. Weekday counts are Mon 16, Tue 13, Wed 18, Thu 16, Fri 9. The full hour, weekday, date and session distributions are in the execution output. Oracle census (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed)

Both runs end on their first and only `Exit on session close`. The primary begins on August 12 at 20:03 in the August 13 futures session. It stops after August 27 at 16:00 with **51,359 later bars** in the dump. The secondary begins on November 2, 2025 at 21:28 and stops after November 27 at 12:00, with an Analyzer end date of November 13, 2026. Both have the same strategy panel defaults. Their Analyzer readbacks differ only in the instrument label, bar type, bar value and From date. Oracle census (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed) · Panel verification (`replica/Strategy112/analysis/verify.txt`, regenerable, not committed)

## Order mechanics

The exact 90-second dump starts at bar 0, August 12 at 17:01:30 Central, and ends at its last exported bar on November 13 at 15:58:30. Every entry and exit timestamp is present. The primary trade timestamps require zero clock shift. Only the primary has the supplied same-run bar dump used here. The two-minute run contributes census, settings and independent corroboration of the terminal state and over-duration trades. Bar and trade alignment (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed)

| Fixed entry-price reading | Oracle trades with at least one feasible placement |
|---|---:|
| Previous close offset, strict penetration, fill at limit | **72/72**, 72 unique |
| Close offset, panel lifetime of 10/3, strict penetration, fill at limit | **72/72**, 70 unique |
| Previous close offset, strict penetration, improve to open when marketable | 71/72 |
| Close offset, panel lifetime, strict penetration and open improvement | 71/72 |
| Submission open offset, panel lifetime, strict penetration and open improvement | 3/72 |
| Touch allowed and fill at limit, either lifetime | 72/72 |

The one-bar fill-price reading is exact on all 72 examples, including trade 67. Its short limit is 29876.00, which is 6 ticks above the prior close of 29874.50. Its fill bar opens at 29876.50, and the keyed price is 29876.00. All 72 have a feasible previous-close order after the prior exit and the 10-bar post-loss pause. The shortest losing-exit to subsequent fill gap is 11 bars. The 10/3 resting-order reading is observationally possible for fills alone. Attempted but unfilled orders, or resubmissions at a new quote, are absent from a Trades export. Entry placement matrix and all 72 origin checks (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed)

| Fixed exit reading on the keyed entries | Name, bar and price exact |
|---|---:|
| Fill-relative, same-bar allowed, bar-bounded stop slippage, no forced duration | **72/72** |
| Competing OHLC order readings, stop/target priority, gap-level and target-touch variants | **72/72** each |
| Unbounded two-tick stop slippage | 66/72 |
| Ignore stops and targets on the entry bar | 49/72 |
| Session close with zero slippage | 71/72 |
| Force a market exit after 240 minutes | 69/72 |
| Submission-close-relative stop/target across feasible origins | 1/72 |

At a 25- or 50-tick stop, the stop price is fill-relative and two ticks of market slippage are applied within the bar extreme. The six smaller losses relative to that full-slippage reading are accounted for by the bar bound. Profit targets are 330 ticks from the entry. The lone session close matches the last close plus two ticks for the short. Three primary trades and three secondary trades exceed 240 minutes. A simple unconditional timeout is inconsistent with both exports. Every exit reading and score (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed)

The best excursion reading includes the entry bar and intervening bars, excludes the exit bar's extremes, and includes the realized prices. Same-bar trades use the realized endpoint excursion. This matches **72/72** primary MAE/MFE pairs. The version that also adds the exit bar's open ties on this sample. Nine excursion readings and scores (`replica/Strategy112/analysis/excursions.txt`, regenerable, not committed)

## Signal evidence and readings

At the bar before each of the 72 primary fills, volume exceeds its 20-bar average **72/72**, the raw ROC sign agrees with the trade **58/72**, and the OBV versus SMA(100) sign agrees **71/72**. The predecessor's current range / rolling mean ratio is at least 0.655 and never below the panel's 0.4 cutoff. That rules out a hard *current-bar* compression prerequisite under the preceding-close placement reading. A 500-bar contrarian SMA permits all 66 entries at or after its readiness, and the remaining six are earlier. Applying its partial SMA immediately permits 67/72. A ready-only contrarian EMA permits 65/72. The three alternatives help localize the regime feature without determining the upstream decision. Component and regime scores (`replica/Strategy112/analysis/coordinates.txt`, regenerable, not committed)

The April article supplies the components and threshold structure without the numerical mapping, signed weights, smoothing, or exact definition of positive momentum. The open predecessor supplies a range-ratio and OBV comparison, but its discrete four-gate condition is a different engine. The W4 sources explicitly preserve it. [April post:146–155](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [March post:100–117](../../../content/strategy-descriptions/2026-03-27-automated-trading-strategy-108-detecting/index.md#L100) · [W4 source:24–29](../../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy108v2_A_Enhanced.cs#L24) · [Deployment audit:60](../../../KEY-FREE-DEPLOYMENT.md#L60) · [Workflow §3:139](../../WORKFLOW.md#L139)

The full score table contains **448 complete entry/state readings**, and `RESULT.json` includes those plus the scored entry placement, exit, component and excursion readings. Each combined row records the formula, smoothing, regime, warm-up, limit life, cooldown, duration and session state with its score. No numeric optimization was performed. Mathematical normalization and unit vote arithmetic are fixed definitions. All strategy windows and thresholds come from the panel. [Definitions and selection criteria](analysis/READINGS.md) · Complete score table (`replica/Strategy112/analysis/entry_scores.csv`, regenerable, not committed) · [Full result manifest](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/RESULT.json)

| Notable complete readings | Conditional exact | Trades | Exact executions | Net USD |
|---|---:|---:|---:|---:|
| Selected recent-coil product, EMA magnitude, SMA direction using range-normalized close displacement, historical session-close latch | **32/71** | **88** | **39/72** | **−7,225** |
| Same signal with entry state rearmed after session-close exit | 32/71 | 488 | 39/72 | −16,485 |
| Best conditional, recent-coil product using prior-window volume with SMA magnitude and body vote, rearms | **35/71** | 475 | 34/72 | −9,360 |
| Best conditional signal with historical latch | 35/71 | 30 | 6/72 | −5,515 |
| Recent-coil product with EMA magnitude and body vote, rearms | 31/71 | 494 | 40/72 | −12,140 |
| Hard-compression RMS, ATR-scaled ROC and body vote, EMA magnitude and historical latch | 30/71 | 88 | 31/72 | −5,545 |

## Free-running comparison and limits

Conditional exactness requires the proposed next fill time, prior submission bar, side and limit price to agree, starting at each preceding oracle exit and applying the candidate's cooldown. The selected rule misses 27 successor trades by predicting a different first fill and 12 by producing no fill by the expected bar. The initial trade is checked separately and also misses. The keyed first fill is August 12 at 20:03, and the candidate first fills at 20:31:30. The selected signal is eligible on 52/72 recovered submission bars before position and pending order state are applied. Conditional ledger (`replica/Strategy112/analysis/best_conditional.csv`, regenerable, not committed)

The free-running model has 39 exact overlapping fills and exits, 33 omitted keyed trades and 49 extra simulated trades. Its recall is **54.17%**, precision is **44.32%**, and F1 is **48.75%**. All 39 also match modeled MAE/MFE. The match keys include entry/exit time, side, both prices, quantity, both signal names, P&L and excursions. Fixed instrument/mode and derived points and commission agree by construction. No row matches with its original trade ordinal because the very first trade differs and the two lists diverge. A byte-identical export is therefore excluded by the local data. Simulation (`replica/Strategy112/analysis/best_simulated_trades.csv`, regenerable, not committed) · Excursions and ordinals (`replica/Strategy112/analysis/excursions.txt`, regenerable, not committed)

The historical latch reading submits no new orders after its own first session-close exit, at August 27 16:00, matching the primary cutoff stamp without using a date. The candidate's final short enters at 15:51 and 29931.00, versus 15:48 and 29940.00 for the keyed trade. Both exit at 29935.00. In other entry readings, the same latch fires on a different session. Its effect on the secondary run and the keyed build's original termination mechanism remain unknown. Replay and state comparison (`replica/Strategy112/analysis/replay.txt`, regenerable, not committed)

The C# source uses the native managed limit, stop and target APIs. Local checks verified 39 panel properties, the captured strategy defaults, a separate translation of the formula on every dumped bar, and execution boundary cases. Native compilation on NT 8.1.7.2 and both comparative Analyzer runs remain pending. Verification (`replica/Strategy112/analysis/verify.txt`, regenerable, not committed) · [Native run recipes](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/RESULT.json)

## Reproduce the local checks

From this directory with Python 3.9 or later, run the scripts in this order. They read the specified external inputs in place and write only inside this working directory.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 analysis/execution.py > analysis/execution.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/coordinates.py > analysis/coordinates.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/replay.py > analysis/replay.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/excursions.py > analysis/excursions.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/verify.py > analysis/verify.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/report.py > analysis/report.txt
```
