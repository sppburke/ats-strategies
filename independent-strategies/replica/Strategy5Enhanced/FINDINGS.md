# Strategy 5 Enhanced replication

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy5EnhancedIndep.md](../../Strategy5EnhancedIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The June 2026 entry and exit rule is pinned on both local minute windows. A free-running replay matches **3,818/3,818** 15-minute and **418/418** 44-minute executions. Conditional next-entry and oracle-entry exit replays also match every scored case. The primary Range 36 oracle still requires a native NT8 test. Replay (`replica/Strategy5Enhanced/analysis/replay.txt`, regenerable, not committed), [Native run specifications](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy5Enhanced/RESULT.json)

## Oracle census

| Run | Long / short | Stop loss | Profit target | MACD Exit | Close position | Session close | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| NQ DEC26 Range 36 | 2,732 / 2,719 | 3,082 | 1,629 | 685 | 44 | 11 | −$94,835 |
| NQ DEC26 Minute 15 | 1,883 / 1,935 | 2,567 | 1,110 | 76 | 5 | 60 | −$97,135 |
| NQ 12-26 Minute 44 | 211 / 207 | 263 | 151 | 0 | 0 | 4 | +$5,530 |

- Every trade has one contract and zero commission. The nonzero executions imply $20 per index point. Every `Close position` exit coincides with an opposite entry, with zero overlapping trades.
- The Range 36 oracle spans 67 CME sessions, with a median 63 trades on traded sessions (12–356), first entry August 12 at 19:16:46.920 Central. The August 12 evening activity is part of the August 13 session. Median holding time is 0.61 minutes. The 15-minute run spans 972 traded sessions with a median four trades (1–12). The 44-minute run spans 194 traded sessions with a median two (1–6).
- Entries occur on six weekdays (Sunday through Friday) across overnight and day hours. The session-filter and week-filter switches are off in all three panels. There were 2,732 same-stamp trades on Minute 15, 408 on Minute 44 and 18 on Range 36. All same-stamp minute exits are brackets or session close.
- All 15-minute entry stamps and entry prices align with the ETH minute series. The 44-minute entries comprise 410 regular stamps aligned to 17:00 and eight shortened final bars closing at 16:00. All 418 entry prices match after the two-tick adverse market slippage cap. Full weekday, hour, duration and signed exit-distance histograms are retained with the permitted panel settings. Oracle census (`replica/Strategy5Enhanced/analysis/profile.txt`, regenerable, not committed)

## Conditional versus free-running tests

For a conditional entry prediction, advance from the prior oracle exit bar using only the fixed signals. For `Close position`, evaluate the immediately preceding bar in the prior position and allow the native reversal on the exit bar. The 15-minute last-bar label reading restores the one pair the initial reconstruction could not map. The first trade in each run has no preceding trade and is checked by the free-running test.

The exit test forces only the observed entry bar, side and fill price. It walks forward to the predicted exit and scores all three of the exit bar, label and price. The free-running replay builds its own position history from the input OHLC and panel. Shared entries are keyed by fill timestamp and side. An identical execution also matches entry and exit prices and the exit timestamp and label. The order-sensitive checksums additionally verify quantity, entry label, per-trade P&L and commission. [Replay implementation](analysis/replay.py)

| Full local window | Next entry exact | Exit exact | Recall / precision | Identical | Sim net / oracle net |
|---|---:|---:|---:|---:|---:|
| 15-minute | 3,817/3,817 | 3,818/3,818 | 100% / 100% | 3,818/3,818 | −$97,135 / −$97,135 |
| 44-minute | 417/417 | 418/418 | 100% / 100% | 418/418 | +$5,530 / +$5,530 |

## Why the first replay missed five 15-minute executions

1. **Two Standard-fill bracket collisions.** Trades 2300 and 3156 are both longs on bars where the open is equidistant from the high and low and both brackets are penetrated. Choosing high first on equal distances gives the oracle target on both and preserves the stop on short trade 3570. The one-minute sequence reaches the target first on trade 2300 and the stop first on trade 3156. The same virtual path explains the Standard-fill decision in both cases.
2. **Two capped session-close exits.** On trades 633 and 638 the bar closes one and zero ticks above its low, respectively. Applying two adverse ticks but capping at the low reproduces both oracle prices.
3. **One nominal stamp on an interrupted session.** The local April 5, 2023 series ends at 13:03, with no further prints in that session. Leaving the final 15-minute bar at its nominal 13:15 label gives trade 218 exactly. Both readings produce the same exit price, 16,375.25. Template-aligned early closes still use their observed labels.

The three follow-up readings concern the historical fill engine and data labels. The C# uses the native NT8 orders and bars for those mechanics. Discrepancy evidence (`replica/Strategy5Enhanced/analysis/diagnose.txt`, regenerable, not committed), [Registered readings](analysis/READINGS.md)

## Reproduce the local checks

```bash
PYTHONDONTWRITEBYTECODE=1 python3 analysis/profile.py > analysis/profile.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/replay.py > analysis/replay.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/diagnose.py > analysis/diagnose.txt
PYTHONDONTWRITEBYTECODE=1 python3 analysis/package.py > analysis/package.txt
```

## Fixed readings and scores

<!-- SCORES START -->

Each single-change reading holds the first replay's other assumptions fixed. Except where a row says full window, the table excludes the first 300 bars of each requested run. Each cell reports conditional next entry, conditional exit, shared entries over oracle and simulated totals, identical executions, and simulated net P&L.

| Rule or fill reading | 15-minute | 44-minute |
|---|---|---|
| original + risk | 3803/3803 entry, 3800/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3800 identical, USD -97,575 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| full window baseline | 3816/3816 entry, 3813/3817 exit, 3818/3818 recalled, 3818/3818 precise, 3813 identical, USD -98,370 simulated net | 417/417 entry, 418/418 exit, 418/418 recalled, 418/418 precise, 418 identical, USD 5,530 simulated net |
| current cross only | 1838/3803 entry, 3800/3804 exit, 1840/3805 recalled, 1840/1852 precise, 1838 identical, USD -50,745 simulated net | 161/399 entry, 400/400 exit, 162/400 recalled, 162/162 precise, 162 identical, USD 1,255 simulated net |
| two-bar endpoint | 3456/3803 entry, 3800/3804 exit, 3457/3805 recalled, 3457/3509 precise, 3452 identical, USD -95,295 simulated net | 369/399 entry, 400/400 exit, 370/400 recalled, 370/370 precise, 370 identical, USD 5,850 simulated net |
| lookback + current sign | 3618/3803 entry, 3800/3804 exit, 3618/3805 recalled, 3618/3631 precise, 3613 identical, USD -92,180 simulated net | 384/399 entry, 400/400 exit, 385/400 recalled, 385/385 precise, 385 identical, USD 5,750 simulated net |
| strict DS thresholds | 3803/3803 entry, 3800/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3800 identical, USD -97,575 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| flat only | 3798/3803 entry, 3795/3804 exit, 3799/3805 recalled, 3799/3804 precise, 3789 identical, USD -97,450 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| MACD exit before reversal | 3798/3803 entry, 3795/3804 exit, 3799/3805 recalled, 3799/3804 precise, 3789 identical, USD -97,450 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| one use per directional crossover | 2608/3803 entry, 3800/3804 exit, 2605/3805 recalled, 2605/2614 precise, 2601 identical, USD -79,715 simulated net | 251/399 entry, 400/400 exit, 252/400 recalled, 252/252 precise, 252 identical, USD 50 simulated net |
| skip bracket and MACD exit bars | 2542/3803 entry, 3800/3804 exit, 2586/3805 recalled, 2586/2604 precise, 2582 identical, USD -81,295 simulated net | 249/399 entry, 400/400 exit, 252/400 recalled, 252/252 precise, 252 identical, USD 50 simulated net |
| skip MACD exit bars | 3785/3803 entry, 3800/3804 exit, 3788/3805 recalled, 3788/3794 precise, 3783 identical, USD -99,555 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| opposing cross lookback two | 3803/3803 entry, 3751/3804 exit, 3803/3805 recalled, 3803/3812 precise, 3749 identical, USD -95,020 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| opposing MACD ordering | 3803/3803 entry, 3759/3804 exit, 3804/3805 recalled, 3804/3808 precise, 3758 identical, USD -95,450 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| no MACD exits | 3803/3803 entry, 3725/3804 exit, 3795/3805 recalled, 3795/3795 precise, 3717 identical, USD -99,795 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| absolute signal-close brackets | 3803/3803 entry, 553/3804 exit, 3778/3805 recalled, 3778/3788 precise, 549 identical, USD -93,385 simulated net | 399/399 entry, 37/400 exit, 400/400 recalled, 400/400 precise, 37 identical, USD 7,735 simulated net |
| target touch | 3803/3803 entry, 3780/3804 exit, 3805/3805 recalled, 3805/3808 precise, 3780 identical, USD -92,715 simulated net | 399/399 entry, 399/400 exit, 400/400 recalled, 400/400 precise, 399 identical, USD 6,260 simulated net |
| brackets active next bar | 3803/3803 entry, 1098/3804 exit, 2602/3805 recalled, 2602/2613 precise, 861 identical, USD -60,620 simulated net | 399/399 entry, 12/400 exit, 252/400 recalled, 252/252 precise, 7 identical, USD -30,095 simulated net |
| stop first | 3803/3803 entry, 3661/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3661 identical, USD -182,365 simulated net | 399/399 entry, 328/400 exit, 400/400 recalled, 400/400 precise, 328 identical, USD -38,270 simulated net |
| target first | 3803/3803 entry, 3382/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3382 identical, USD 159,735 simulated net | 399/399 entry, 290/400 exit, 400/400 recalled, 400/400 precise, 290 identical, USD 72,745 simulated net |
| no slippage clamping | 3803/3803 entry, 3681/3804 exit, 3805/3805 recalled, 3805/3806 precise, 3549 identical, USD -99,290 simulated net | 399/399 entry, 399/400 exit, 400/400 recalled, 400/400 precise, 395 identical, USD 5,645 simulated net |
| gap bracket before market | 3803/3803 entry, 3800/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3800 identical, USD -97,575 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| session close without slippage | 3803/3803 entry, 3744/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3744 identical, USD -96,975 simulated net | 399/399 entry, 396/400 exit, 400/400 recalled, 400/400 precise, 396 identical, USD 5,690 simulated net |
| close slippage clamped | 3803/3803 entry, 3802/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3802 identical, USD -97,560 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| nearer extreme, high first on tie | 3803/3803 entry, 3802/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3802 identical, USD -96,355 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| nearer extreme, low first on tie | 3803/3803 entry, 3799/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3799 identical, USD -96,965 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| nearer extreme, toward close on tie | 3803/3803 entry, 3800/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3800 identical, USD -96,355 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| nominal label for data interruption | 3804/3804 entry, 3801/3805 exit, 3805/3805 recalled, 3805/3805 precise, 3801 identical, USD -97,575 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| high-first ties + close clamp + nominal interruption | 3804/3804 entry, 3805/3805 exit, 3805/3805 recalled, 3805/3805 precise, 3805 identical, USD -96,340 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |
| full window combined | 3817/3817 entry, 3818/3818 exit, 3818/3818 recalled, 3818/3818 precise, 3818 identical, USD -97,135 simulated net | 417/417 entry, 418/418 exit, 418/418 recalled, 418/418 precise, 418 identical, USD 5,530 simulated net |
| full local prehistory | 3803/3803 entry, 3800/3804 exit, 3805/3805 recalled, 3805/3805 precise, 3800 identical, USD -97,575 simulated net | 399/399 entry, 400/400 exit, 400/400 recalled, 400/400 precise, 400 identical, USD 5,650 simulated net |

| Alignment reading | 15-minute | 44-minute |
|---|---|---|
| ETH | 3818/3818 entry stamps, 3817/3818 exit stamps, 3818/3818 exact entry prices | 418/418 entry stamps, 418/418 exit stamps, 418/418 exact entry prices |
| wall | 3818/3818 entry stamps, 3817/3818 exit stamps, 3818/3818 exact entry prices | 8/418 entry stamps, 9/418 exit stamps, 0/418 exact entry prices |
| first print | 3796/3818 entry stamps, 3795/3818 exit stamps, 3796/3818 exact entry prices | 414/418 entry stamps, 414/418 exit stamps, 414/418 exact entry prices |
| ETH irregular nominal | 3818/3818 entry stamps, 3818/3818 exit stamps, 3818/3818 exact entry prices | 418/418 entry stamps, 418/418 exit stamps, 418/418 exact entry prices |

The oracle and final replay share these order-sensitive execution checksums.

- minute15  `1b409a2e2fabe424b6f2d0cb1c73b7a9f026c9817ef4ab8e9b0d49cb241986d7`
- minute44  `c6d00d182b39240f3d58e60cf397841f5e13a241a9df1a8986802e653d8d083b`

<!-- SCORES END -->

## What remains to verify

- Run native NT8 8.1.7.2 compile and all three backtests in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy5Enhanced/RESULT.json). Compare native CSVs including MAE, MFE, export fields and row order.
- The 5,451 Range 36 trades characterize the published rule's behavior but cannot be replayed with the supplied one-minute OHLC. Exact range construction, intrabar fill timing and native Range 36 trade parity remain open.
- The inclusive and strict DS threshold readings tie in both minute windows. The implementation uses the open source's inclusive comparisons. Opening-market versus gap-bracket order priority also ties because no observed minute market exit opens through a bracket.
- The optional filters and risk controls that are disabled in all three panels use the documented independent readings in [Strategy5EnhancedIndep.md](../../Strategy5EnhancedIndep.md#optional-controls).
