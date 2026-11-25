# Strategy 130 replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy130Indep.md](../../Strategy130Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Exact candidate.** The free-running Python implementation independently produced
byte-identical trade exports in both audit windows. The NinjaScript source implements the
selected rule. Native NT 8.1.7.2 compilation and Strategy Analyzer replay remain pending.

| Local test | 1000-tick primary | Five-minute secondary |
|---|---:|---:|
| Oracle trades | 48 | 91 |
| Conditional entry, including the first trade | 48/48 | 91/91 |
| Consecutive next-entry predictions | 47/47 | 90/90 |
| Conditional exit, name + bar + price | 48/48 | 91/91 |
| Free-running shared entries (time + side) | 48/48 | 91/91 |
| Entry recall and precision | 100% / 100% | 100% / 100% |
| All 16 trade fields identical, including MAE/MFE | 48/48 | 91/91 |
| Simulated and keyed net | −$2,180 each | −$4,945 each |
| Shared SHA-256 of independent Python and oracle CSVs | `1b151baa28e1a1da37364f679e7d215294cef3557793d1b31236a0f1a9487077` | `149c0b0d11044624a85dc67fe4a7d74d3793c612864567fb1308e734c944f476` |

## Evidence and oracle census

The July 11 post names the 90-minute midday deployment and withholds the mechanics. The
catalog points to that post and the July add-on. The extracted C# is an empty generated
wrapper. The audit panel provides MACD 12/26/9 with threshold 2, trend period 200, a Central
12:00–13:30 window, an initial 50-tick stop, trail activation/distance 100/60, and daily
loss/profit thresholds 50/100 ticks. The secondary panel has the same values.
[July post:62](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L62),
[July post:89](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L89),
[catalog:29](../../../strategies/strategy-130.md#L29),
[KEY-FREE-DEPLOYMENT.md:66](../../../KEY-FREE-DEPLOYMENT.md#L66),
[WORKFLOW.md:147](../../WORKFLOW.md#L147),
[primary meta.json:36](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L36),
[secondary meta.json:29](../../../../ats-strategies-backtests/2026-11-17/runs/key_Strategy130_Enhanced_LIC_key/meta.json#L29).

| Census | 1000-tick, 08/13/2026–11/13/2026 | Five-minute, 11/01/2025–11/13/2026 |
|---|---:|---:|
| Long / short | 21 / 27 | 55 / 36 |
| `Stop loss` / `TrailCatchup` | 47 / 1 | 85 / 6 |
| Winners / losses, all losses exactly −50 ticks | 15 / 33 | 22 / 69 |
| Entries stamped in 12:xx / 13:xx Central | 40 / 8 | 56 / 35 |
| Entries by weekday, Mon through Fri | 7 / 9 / 11 / 11 / 10 | 21 / 16 / 23 / 16 / 15 |
| Exits stamped in 12:xx / 13:xx / 14:xx / 15:xx | 36 / 12 / 0 / 0 | 45 / 40 / 4 / 2 |
| Active dates with one / two trades | 38 / 5 | 89 / 1 |
| Median / maximum holding time | 152.358 s / 2,748.396 s | 0 s / 7,500 s |
| Same-stamp entry and exit | 11 | 46 |
| Exits stamped after 13:30 | 0 | 14 |

All trades use quantity 1, zero commission, and $20 per point. The primary bars are the
36,887-bar NT dump from CurrentBar 0. All 48 entry and exit stamps map, and all fill
prices equal the mapped open. The secondary is 73,036 end-labelled five-minute bars
built from the local minute file, bucketed to the next five-minute boundary from the
CME session start. All 91 entries also match the local bar open. Entry signal time is
the previous bar's close in both runs. The census ledger classifies all primary trades
and identifies all six multi-entry dates across the two oracles in the census output.
Census (`replica/Strategy130/analysis/census.txt`, regenerable, not committed), primary per-trade census (`replica/Strategy130/analysis/census_primary.csv`, regenerable, not committed).

## Entry readings and scores

Conditional tests reset position state to each preceding oracle exit, retain the oracle's
closed daily P&L, and predict the first eligible bar and side from there. The first interval
starts at bar 200. The test also checks for extra signals after the final keyed exit.

The first comparison used a flat position, an inclusive 12:00–13:30 submission window and
a net daily gate strictly between −50 and +100 ticks. Each cell shows the primary and
secondary conditional hit counts, out of 48 and 91 respectively.

| Oscillator reading | EMA(200) trend | SMA(200) trend | No trend control |
|---|---:|---:|---:|
| Diff state beyond ±2 | 0 / 5 | 0 / 5 | 0 / 1 |
| MACD line state beyond ±2 | 2 / 2 | 3 / 2 | 3 / 2 |
| Diff crosses ±2 | 0 / 7 | 0 / 7 | 0 / 3 |
| MACD line crosses ±2 | 2 / 2 | 3 / 2 | 2 / 1 |
| MACD crosses signal, line beyond ±2 | 42 / 87 | **47 / 91** | 37 / 80 |
| MACD crosses signal, Avg beyond ±2 | 40 / 83 | 43 / 86 | 36 / 78 |
| MACD crosses signal without magnitude qualifier | 26 / 50 | 25 / 48 | 10 / 20 |
| Diff moves in the trade direction beyond ±2 | 0 / 5 | 0 / 5 | 0 / 1 |
| MACD line moves in the trade direction beyond ±2 | 3 / 3 | 4 / 3 | 4 / 3 |
| Contrarian MACD cross with Avg beyond ±2 | 0 / 0 | 0 / 0 | 0 / 0 |

With MACD line/signal cross, SMA(200) and the otherwise stated defaults:

| Daily/clock reading | Tick exact | Five-minute exact |
|---|---:|---:|
| Closed net, strict P&L bounds | 47/48 | 91/91 |
| Closed net, entry allowed at both P&L bounds | 31/48 | 83/91 |
| Closed net, reset by exchange session | 47/48 | 91/91 |
| One entry per date | 43/48 | 90/91 |
| No daily gate | 27/48 | 83/91 |
| **Gross closed loss floor, net closed profit ceiling** | **48/48** | **91/91** |
| Gross closed loss floor and gross closed gain ceiling | 48/48 | 91/91 |
| Realized drawdown floor, net closed profit ceiling | 48/48 | 91/91 |
| Last closed trade floor, net closed profit ceiling | 48/48 | 91/91 |
| Closed net counting only `Stop loss` exits | 48/48 | 91/91 |
| Exclude 12:00, net gate / selected gate | 47/48 / 48/48 | 88/91 / 88/91 |
| Exclude 13:30, net gate / selected gate | 47/48 / 48/48 | 86/91 / 86/91 |
| Exclude both endpoints, net gate / selected gate | 47/48 / 48/48 | 83/91 / 83/91 |
| Wait a bar after exit, net gate / selected gate | 47/48 / 48/48 | 91/91 / 91/91 |

The 47/48 net-P&L miss is an early extra short at signal bar 19060 on 2026-10-08 at
12:05:49.004 CT. The keyed day had a +16-tick catchup and a −50-tick stop. The strategy
skipped that next submission despite realized net P&L of −34 ticks. The selected gross
realized loss gate explains the skip. Other readings in the table do so too. The panel
name and the observed −50-tick lock support a 50-tick gross loss gate as a simple candidate.

All 48 primary oracle bars satisfy the winning entry predicate. The secondary supplies
three exact 12:00 and five exact 13:30 submissions, confirming inclusive bounds. Closed net
alone simulates 49 primary trades, 48 of which match, and −$2,430. The selected daily gate
removes that extra 50-tick loss. Complete candidate scores, including every free-running
combination tested, are preserved in analysis/replay.txt (`replica/Strategy130/analysis/replay.txt`, regenerable, not committed) and
analysis/scores.json (`replica/Strategy130/analysis/scores.json`, regenerable, not committed). The rule definitions predate their
comparisons. [Reading definitions](analysis/READINGS.md), primary predicates and misses (`replica/Strategy130/analysis/entry.txt`, regenerable, not committed).

## Exit readings and scores

Run these tests starting from the oracle's own entry fill and side. An exact exit
requires the name, timestamp and price. Each paired count is primary / 48, secondary / 91.

| Initial stop base | Trail watermark | Activation measurement | Catchup at equality or beyond | Catchup strictly beyond | Catchup off |
|---|---|---|---:|---:|---:|
| Fill | High/low | High/low | **48 / 91** | 48 / 91 | 47 / 85 |
| Fill | High/low | Close | 44 / 85 | 44 / 85 | 44 / 81 |
| Fill | Close | High/low | 34 / 70 | 34 / 70 | 34 / 69 |
| Fill | Close | Close | 34 / 69 | 34 / 69 | 34 / 69 |
| Signal close | High/low | High/low | 29 / 31 | 29 / 31 | 28 / 25 |
| Signal close | High/low | Close | 25 / 25 | 25 / 25 | 25 / 21 |
| Signal close | Close | High/low | 15 / 11 | 15 / 11 | 15 / 10 |
| Signal close | Close | Close | 15 / 10 | 15 / 10 | 15 / 10 |

| Other exit reading | Primary exact | Secondary exact |
|---|---:|---:|
| Existing stop wins on an opening gap overlapping catchup market exit | 48/48 | 91/91 |
| Fill-relative fixed stop with no trailing | 33/48 | 69/91 |
| Signal-close fixed stop with no trailing | 14/48 | 10/91 |
| Flatten at the end of the entry window | 48/48 | 79/91 |

For primary trade 28, the short fills at 30958.25. The low of 30933 reaches +101 ticks,
proposing a buy stop at 30948. The bar closes at 30954.25, making that stop already through
the market. The model submits `TrailCatchup`, which fills at the next open of 30954.25.
That trade gets the same price and stamp with the always-update stop control, but the
exit label differs. All seven catchup exits match under the selected rule. Complete exit
results are in analysis/exits.txt (`replica/Strategy130/analysis/exits.txt`, regenerable, not committed) and analysis/replay.txt (`replica/Strategy130/analysis/replay.txt`, regenerable, not committed).

## Excursions and exact export

For the selected model, replay tracks extremes on completed holding bars, then uses
the exit-bar open and execution price for its MAE/MFE. The two platform CSVs use CRLF,
quote instrument and signal fields, and serialize zero as `0`. The simulated CSVs are
constructed solely from replayed trades and that format.

| Exit-bar excursion reading | Tick all 16 fields | Five-minute all 16 fields |
|---|---:|---:|
| Exclude its high/low on an exit during the bar | **48/48** | **91/91** |
| Include favorable extreme on every intrabar stop | 36/48 | 36/91 |
| Include favorable extreme if it is nearest the open | 36/48 | 41/91 |
| Include favorable extreme if it is farthest from the open | 48/48 | 86/91 |

Primary replay ledger (`replica/Strategy130/analysis/primary_replay.csv`, regenerable, not committed), secondary replay ledger (`replica/Strategy130/analysis/secondary_replay.csv`, regenerable, not committed),
primary simulated export (`replica/Strategy130/analysis/primary_sim_trades.csv`, regenerable, not committed), secondary simulated export (`replica/Strategy130/analysis/secondary_sim_trades.csv`, regenerable, not committed).

## Remaining distinctions

- Gross-loss accounting ties several other loss-floor readings at 48/48 and 91/91.
  Calendar-date boundaries fit these midday runs. Gross versus net gains, equality at
  the profit ceiling and multi-contract scaling remain unmeasured.
- Waiting one bar after an exit, catchup stop/market priority, and a proposed stop exactly
  at the close remain tied. The candidate allows a new submission as soon as it is flat, uses
  the managed stop/market orders, and requests catchup on equality.
- Native compilation and managed-order sequencing still require the box. The C# places
  managed `SetStopLoss` orders, and NinjaTrader generates its own excursions and export.
  The Python hash comparison verifies the reconstruction on the supplied inputs.

## Reproduce

Run from the Strategy130 directory. The scripts use Python 3 standard library only, read
the inputs in place and write the artifacts under `analysis/` plus the run manifest.

```sh
python3 -B analysis/census.py > analysis/census.txt
python3 -B analysis/entry.py > analysis/entry.txt
python3 -B analysis/exits.py > analysis/exits.txt
python3 -B analysis/replay.py > analysis/replay.txt
python3 -B analysis/verify.py > analysis/verify.txt
```
