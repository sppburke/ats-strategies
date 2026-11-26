# Strategy3EnhancedIndep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 22 recorded runs (1 of them against the keyed build as re-run on 2026-11-24, which no longer reproduces its own 2026-11-17 export there): byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the February 2026 **Strategy 3 Enhanced** class `Strategy3_Enhanced_LIC`. It uses standard NT8 PFE and managed orders. The source and public-facing specification were read in the archive. The audit trades were used to score fixed interpretations, and protected build internals were left unopened.

The selected replay matches all **5,283** primary 88-minute trades in the scored local window, including excursion values. It also matches the 30-minute, 60-minute and short-window 88-minute NQ runs from independent startup. Native NinjaTrader compile and replay are pending. The 2019–2022 portion of the primary run precedes the local market data, and three other futures contracts retain small differences.

## The rule

> **Round 2 changed this rule (2026-11-24).** The class implements the revision listed under *Round 2 revision* below; where this section or the test cases below differ from that list, the list and the code are current.

At each primary bar close, use the platform’s US Central clock. After 20 bars, read the slope of NinjaTrader’s PFE on the close, using period 14 and smoothing 10. A rise requests a long named `L`. A flat or falling value requests a short named `S`.

| Signal bar close, US Central | Permitted new position |
|---|---|
| 02:00 to 04:00 | Long |
| 04:00 to 08:30 | Short |
| 08:30 to 10:00 | Either |
| 10:00 to 12:00 | Either |
| 12:00 to 14:00 | Long |
| 14:00 to 16:00 | Short |
| 16:00 to 02:00 | Neither |

Each range includes its start and excludes its end. Submit a market order when the requested direction is allowed and differs from the current position. A contrary order uses NinjaTrader’s managed reversal and produces a `Close position` trade. NinjaTrader attaches the 40-tick stop and 80-tick target from each fill, and closes any remaining position at session end. Count filled entry orders and realized P&L separately for each Central calendar date. Once either 20 entries or −$1,000 realized P&L is reached, block further entries for that date.

The historical replay has a second order check. On a bar with a managed reversal and an immediate stop in the new direction, check whether the same bar traded strictly through the old position’s profit target. If the current PFE direction is permitted when that happens, suppress it through the next eligible opposite submission or the next date. Round 2 narrowed this: the hold-off applies only when the old stop was also reachable on that bar or the old target lies at or beyond the new stop; when the old target was the only reachable old bracket and came strictly before the new stop, the signal submits normally. This reading reproduced the observed NQ order sequence, and the native comparisons later matched on all 17 markets; the native order events behind it were not traced.

The historical defaults reproduce the tested behavior with the win pause inactive. In real time, the class implements the published pause on three consecutive closed winners. A nonpositive trade breaks the streak, and the pause resets with the next calendar date. The monitored live behavior is an independent interpretation of the post.

## What is documented, what comes from the panel, and what was measured

| Element | Source | Status |
|---|---|---|
| PFE on Close, period 14, smoothing 10 | `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62–76`; `src/Strategies/Strategy3.cs:62–84`; `src/Indicators/@PFE.cs:55–81` (original open Strategy 3 download) | Documented and open-source. The class calls NT8’s standard PFE, and the Python replay implements the shipped open formula. |
| Rising long, otherwise short, with managed reversal | `src/Strategies/Strategy3.cs:75–84`; `content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md:146–150` | Open-source and documented. A managed reversal reproduces the oracle’s exit name. |
| Time windows and direction | February post at lines 154–164 | Documented schedule. The selected half-open interpretation uses signal time, including a block in the post’s 16:00–18:00 gap. |
| 40-tick stop, 80-tick target, both enabled | Primary `meta.json` parameter panel, summarized in analysis/characterize.txt (`replica/Strategy3Enhanced/analysis/characterize.txt`, regenerable, not committed) | Panel. The fill-relative base matches all 5,223 protective exits in the scored primary window. |
| 20 entries and $1,000 daily loss limit | Primary panel and entry tests E7/E8/E14 | Panel. The 30-minute trade cap and inclusive realized loss gate are observable. Date reset is an implementation choice. The permitted hours do not distinguish it from resetting at the start of the CME session. |
| Three-win pause | February post at lines 164–166 and primary panel | Documented and panel. The recorded backtests keep trading after winning streaks and the tested pause variants overblock. The independent counts consecutive winners live. |
| Order collision after a same-bar reversal stop | Open managed-reversal entry pattern and panel profit target. Fixed readings G1–G6 in [analysis/Readings.md](replica/Strategy3Enhanced/analysis/Readings.md). | Measured historical rule. The exact cause inside the native order engine remains unresolved. |
| Entry names `L` and `S`, built-in exit names | `trades.csv` columns 8 and 9 | Measured. Managed NT8 orders supply `Stop loss`, `Profit target`, `Close position` and `Exit on session close`. |
| Regime filters and chart options | February post at lines 108–119, 172 and primary panel | Four filter switches default off. Their exact enabled trading rules and the chart overlay remain outside the scope of this replay. Their original panel properties and defaults are exposed and have no effect in this class. |

The original file paths appear in [the archive catalog](../strategies/strategy-3.md#L39). The open strategy and formula are available in [Strategy3.cs](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L62) and [@PFE.cs](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs#L64). See the [2021 post](../content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md#L62) and the [February post](../content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md#L146).

## Behaviour notes

- A standard historical market entry fills at the next bar’s open and carries that bar’s closing stamp. A 03:16 direction decision on an 88-minute series can produce a 04:44 long. The 15:00 decision can produce a 16:00 short on the final bar of the session.
- Stops and targets can fill on the entry bar. The strategy can enter again from that bar’s close unless the schedule, a daily gate, or the measured order rule blocks it.
- If both bracket prices are within a bar, the local NinjaTrader Standard-fill reconstruction traverses the distance from open to the nearer extreme first. Equal distances traverse the high first. A limit requires penetration under the audited settings. The C# class submits native managed orders to get native fills.
- A disallowed signal leaves an existing position with its bracket and session-close protection. Its submission gate applies to entire reversals, so it also prevents the closing leg of an otherwise disallowed reversal.
- The default exit-on-session-close setting uses the final bar for historical fills. NinjaTrader’s normal live session-close behavior uses the configured 30-second lead from the open base source.

## Compile and run

1. Copy [Strategy3EnhancedIndep.cs](Strategy3EnhancedIndep.cs) into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and press F5 in the NinjaScript Editor. The class has no extra source dependency.
2. Use US Central, NQ 12-26, Minute 88, Last, instrument trading hours and the 01/01/2019–11/13/2026 primary window. Preserve the audited session setting (`IsStableSession=true`) and data merge policy. [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy3Enhanced/RESULT.json) lists the exact instrument, bar and date settings for all 22 audit directories.
3. Use Standard fills, no limit-on-touch, zero slippage, no commission, strategy quantity 1, one entry per direction, AllEntries, GTC, 20 bars required, 256 maximum lookback and exit on session close. The source sets the corresponding strategy defaults.

## Independent test cases

| # | Setup | Expected |
|---|---|---|
| T1 | 03:16 Central, flat, PFE higher | Submit `L`, fill at the 04:44 bar’s open on Minute 88. |
| T2 | 04:00 Central, flat, equal PFE values | European window permits the short fallback. Submit `S`. |
| T3 | 08:30 Central, long, PFE lower | A managed reversal closes the long as `Close position` and opens `S`. |
| T4 | 14:00 Central, flat, PFE higher | No order. An otherwise equivalent falling PFE submits `S`. |
| T5 | Long fill 20,000.00, NQ tick 0.25 | Stop 19,990.00 and target 20,020.00. Price levels follow the fill. |
| T6 | The NQ long fill bar reaches both levels, and the open is equally far from high and low | Standard-fill replay visits the high first and exits at the target. A sole exact target touch leaves the limit active. |
| T7 | Five consecutive one-unit NQ stops or 20 filled entries on one date | Block subsequent entry orders for the date. Brackets and session-close orders still manage existing exposure. |
| T8 | A reversal closes a long, the new short stops on that bar, and the bar exceeded the old long target. The current PFE requests a permitted short. | Historical order model holds off on another short until a permitted long can be submitted or a new date starts, unless only the old target was reachable and it came strictly before the new stop (round 2). |
| T9 | Three consecutive positive closed trades live | Pause new orders through the date reset. Equivalent all-trade pausing was rejected in the archived historical runs. |
| T10 | Position survives the last session bar and neither bracket fires | Use `Exit on session close` at the historical last close. |
| T11 | The next PFE signal is opposite but its direction is blocked | The existing trade remains governed by its bracket and the session-close order. |

## Local verification (before the native runs)
**Independent Python replay complete. Native NT8.1.7.2 compile and strategy export pending.** The primary conditional entry and exit tests both score **5,283/5,283**. The free-running primary replay scores **100% recall, 100% precision** and **+$90,580** before costs on entries from 2023-01-09 13:32 through 2026-11-13 16:00 Central. All matching fields including MAE/MFE are checked independently.

See [FINDINGS.md](replica/Strategy3Enhanced/FINDINGS.md) for full-oracle counts, run scores, the remaining non-NQ differences and the limits of the historical and live rules. The recorded configuration is in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy3Enhanced/RESULT.json).

## Round 2 revision (2026-11-24)

The first candidate matched 11 of the 22 keyed runs byte for byte in NinjaTrader: every NQ run and the 6B, ZB, ZC, ZN and ZS runs. Eleven other markets differed by 1 to 523 trades. A second pass, working from NinjaTrader's own 88-minute bars for those markets, changed:

- Refine the historical same-bar reversal stop latch using the order of the old target and new stop, and the reachability of the old stop.
- Measure daily closed-trade currency as the change from the start-of-date net of separately accumulated lifetime gross gains and losses.
- Latch the inclusive loss halt until the Central calendar date changes.

Evidence and every reading scored: [FINDINGS_R2.md](replica/Strategy3Enhanced/FINDINGS_R2.md). The *Native verification* table below is for the revised class.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **22 of 22 runs match the keyed build**: 22 with a byte-identical `trades.csv` (SHA-256 of the export).

1 of these matches the keyed build as re-run on 2026-11-24. The keyed build itself, re-run with the same settings, no longer reproduces its own 2026-11-17 export there, so that export cannot decide the match. Re-run the same way as the 2026-11-17 exports (one 17-market basket, same settings), each keyed build reproduces them on every other market compared and differs only on NG, on 2026-01-23 and 2026-01-26. That points to NinjaTrader's stored NG history for those days; the 2026-11-17 bars are not available to confirm it. Each such row names the re-run.

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy3EnhancedIndep` | `cmp_S3Enh_LIC_NQ30_key2` | NQ 12-26 | Minute 30 | 01/01/2023–11/13/2026 | 13,134 | +$13,075 | `056196c86255…` identical |
| `Strategy3EnhancedIndep` | `cmp_S3Enh_LIC_NQ60_key2` | NQ 12-26 | Minute 60 | 01/01/2023–11/13/2026 | 7,699 | +$76,485 | `d6083f7ae67b…` identical |
| `Strategy3EnhancedIndep` | `doc_Strategy3_Enhanced_LIC` | NQ 12-26 | Minute 88 | 01/01/2019–11/13/2026 | 10,533 | +$144,225 | `36212c291246…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC` | NQ 12-26 | Minute 88 | 01/01/2019–11/13/2026 | 10,533 | +$144,225 | `36212c291246…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__6B` | 6B DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 4,228 | +$6,569 | `612a2cf27cad…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__6E` | 6E DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 5,157 | +$244 | `13f9ac44184a…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__6J` | 6J DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 4,295 | +$9,700 | `8f832171646c…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__CL` | CL DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 6,652 | −$51,450 | `32ab3981619f…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__ES` | ES DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 6,084 | +$5,050 | `f36b533e00d9…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__GC` | GC DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 7,360 | −$65,530 | `49d58005068e…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__HG` | HG DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 4,842 | −$34,000 | `d2c1affe41e5…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__NG` | NG DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 5,870 (re-run) | +$77,300 | `6f82a36561aa…` identical to the keyed build re-run on 2026-11-24 (`bsk3_K_3Enh_1124__NG` — its NG slice of a 17-market basket re-run, the same way as the export, 5,870 trades); the keyed build's own 2026-11-17 export differs (5,870 vs 5,868 trades) |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__NQ` | NQ DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 10,533 | +$144,225 | `36212c291246…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__RTY` | RTY DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 9,179 | −$46,620 | `b29621b9b601…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__SI` | SI DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 3,619 | +$17,575 | `c553b57ef146…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__YM` | YM DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 9,520 | −$55,925 | `07328177a638…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__ZB` | ZB DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 3,588 | +$47,969 | `5e75653c3ba1…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__ZC` | ZC DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 3,637 | +$13,512 | `cbdca90374be…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__ZN` | ZN DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 3,686 | +$39,922 | `720ac03300d7…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__ZS` | ZS JAN27 | Minute 88 | 01/01/2019–11/13/2026 | 3,899 | −$62 | `a0b36d243035…` identical |
| `Strategy3EnhancedIndep` | `fit_Strategy3_Enhanced_LIC__ZW` | ZW DEC26 | Minute 88 | 01/01/2019–11/13/2026 | 3,914 | +$8,688 | `7c65021e9ad5…` identical |
| `Strategy3EnhancedIndep` | `key_Strategy3_Enhanced_LIC_key` | NQ 12-26 | Minute 88 | 11/01/2025–11/13/2026 | 1,428 | +$34,225 | `9e0b0c08806a…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.

## The keyed build's single-market runs (2026-11-24)

18 of the 22 oracles above come from one 2026-11-17 basket run: its 17 market slices and the basket's own export,
which is byte-identical to its NQ slice. The other four are single-market NQ runs, two from the 2026-11-17 audit and
two from the 2026-11-23 replay. On
2026-11-24 this class also matched the keyed build's basket re-run on all 17 markets. Run on one market at a time, the keyed build itself gives different trades from its own basket runs
on 7 of the 12 markets where both were run (6J, CL, ES, NG, RTY, SI, YM), with the same data and settings on the same
day. On the days that differ, its daily risk controls act differently. Mostly the single-market run stops for the day
after three consecutive winners (the post's win-streak pause), and on two SI days its $1,000 daily loss halt falls on
the other of two adjacent days. Repeated single-market runs gave identical trades: CL four times (6,637), before and
after other runs, and YM twice (9,519). On NQ, 6E, GC, HG and ZW the two modes agree, and this class matches both. Which mode reflects the
author's intent is not established; on the seven markets above this class follows the basket runs, and it applies the
win-streak pause only in real time.
