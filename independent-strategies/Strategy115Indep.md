# Strategy115Indep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 20 recorded runs (1 of them against the keyed build as re-run on 2026-11-24, which no longer reproduces its own 2026-11-17 export there): byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the July Enhanced edition of ATS Strategy 115, `Strategy115_Enhanced_LIC`. The July deployment table describes the engine as Trend & Momentum. The open Strategy 3 rule for the slope of Polarized Fractal Efficiency (PFE) reproduces its entry and reversal decisions throughout the available data. The implementation uses the standard NinjaTrader PFE and managed orders. Its specification comes from the published material and the visible Analyzer panel, with trade lists used to score fixed readings. No compiled build internals were opened.

**Exact candidate on technical fidelity.** The local NQ simulation matches all 1,083 signed entries and 1,082 complete executions, including prices, entry and exit names, P&L, MAE and MFE. The remaining differences occur at the final session close. The local minute export ends at 15:59 that day. Native NinjaTrader 8.1.7.2 compile and full-period export comparison are pending.

## The rule

Evaluate each primary series bar at its close, after `BarsRequiredToTrade` is satisfied. Use the platform clock for the time filter.

```text
Outside [StartTime, EndTime):
    If FlattenAtWindowEnd is enabled, exit a held position.
    Allow no new entries.
Inside the window or with EnableTimeFilter disabled:
    If the cumulative realized P&L cap has latched, allow no new entries.
    If PFE(Close, 14, 10) rose from its prior value, select Long.
    Otherwise select Short.
    If Direction permits the selected side and it differs from the current
    position, submit a managed market entry for Quantity.
On the session's last historical bar, use the platform's session-close order.
```

An opposite entry reverses a held position in one managed order. The Analyzer records the old trade as `Close position` and the entry into the new trade as `Buy` or `Sell short`. Unreversed positions and the new side of a last-bar reversal close under NinjaTrader's `Exit on session close` handling.

## Sources and verification

| Element | Source | Status |
|---|---|---|
| NQ, 73-minute, one contract | [Wave 3 guide:263](../downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt#L263) | Documented. |
| Trend & Momentum, both sides, 12:30–16:00 CT | [Q3/Q4 deployment table:11](../downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt#L11) | Documented. |
| `EnableTimeFilter=true`, `StartTime=123000`, `EndTime=160000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both` | Primary Analyzer panel supplied with the audit. The equivalent window and direction wrapper is in [open Strategy1_Enhanced.cs:78](../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs#L78). | Panel. The start is inclusive and end exclusive in the related source. Every primary local entry comes from a signal inside this clock window. |
| PFE over Close, period 14 and EMA smoothing 10. Rising selects long. Falling or equal selects short. | [Open Strategy3.cs:62](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L62), [direction at line 75](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L75), [open @PFE.cs:64](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs#L64) | The open rule belongs to Strategy 3. Applying it to S115 is supported by the exact local direction matches across NQ, ES, YM and RTY. |
| `Maxpnl=50000000`, `Minpnl=-50000000` | Panel and [Wave 3 guide:284](../downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt#L284). [July update:93](../content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md#L93) and its [correction table OCR:2](../data/ocr/9b0b88d70d2baac674274019c995537ff97e55db14e21e9684f98c8dce818654.txt#L2) describe the default correction and the lifetime latch. | Panel and documented cumulative realized P&L reading. Either inclusive threshold in the independent blocks further entries for the run. The audit's caps never bind. |
| Market entry, managed reversal and native session close | [Primary trades.csv:1](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy115_Enhanced_LIC/trades.csv#L1), [reversal example at line 3](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy115_Enhanced_LIC/trades.csv#L3) | Measured. Entry price matches the fill bar's open for all 1,083 local NQ rows. The old position and the new side of every reversal share the same fill price. |
| Bar-close calculation, 20 bars required, one entry per direction with AllEntries, 256-bar maximum lookback, Standard historical fills, zero slippage, fill-on-touch off, native session close and GTC | Primary Analyzer settings supplied with the audit and related [open Strategy3.cs:38](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L38) | Analyzer settings and measured next-open fills. A 30-second live session-close setting follows the open strategy. |

## Behaviour and clock

On a regular NQ session, bars are anchored to 17:00 Central. The late-session bar closes are 12:28, 13:41, 14:54 and 16:00. The last bar is shortened to the trading-hours end.

- The 12:28 bar closes before the 12:30 start. The 13:41 close selects the first position, which fills at the subsequent bar's open and is stamped 14:54.
- A direction change identified at 14:54 reverses at the next open. The old exit, new entry and terminal exit share the 16:00 label. The terminal exit uses the last bar's close price.
- Early closing or missing afternoon bars can eliminate both entry opportunities. The short NQ audit begins from its own warmup, which removes the November 3, 2025 entry found in the longer run.
- When the filter is enabled, `StartTime > EndTime` permits an overnight window and equal endpoints yield an empty window. When the filter is disabled, the window gate is open on all bars. For a one-sided setting, the opposite signal is ignored. These rules follow the related open Enhanced wrapper. The supplied keyed runs exercise the default window and `Both`.

## Compile and run

1. Place [Strategy115Indep.cs](Strategy115Indep.cs) in `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor. PFE ships with NinjaTrader.
2. Use a US Central platform clock. In Strategy Analyzer select `Strategy115Indep`, Backtest, NQ DEC26 (NQ 12-26), Minute 73, Last, and `<Use instrument settings>`. Retain `IsStableSession=true`, quantity from Strategy, commission off, and the audit's merged back-adjusted data.
3. Use 01/01/2019 through 11/13/2026 for the primary run. Compare native exports with the audit, retaining trade #0. [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy115/RESULT.json) contains all 20 requested replay cases.

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| Warmup | CurrentBar below 20 | Skip orders. The November 1, 2025 start therefore first trades on November 4. |
| Clock start | Regular NQ day, flat at 12:28, then 13:41 | No entry at 12:28. Select side at 13:41 for a fill stamped 14:54. |
| Short and hold | NQ January 4, 2023 | `Sell short` 14:54 at 14,374 and `Exit on session close` 16:00 at 14,429. |
| Reverse | NQ January 5, 2023 | `Buy` 14:54 at 14,340.50. At 16:00, `Close position` and `Sell short` at 14,257.25, then `Exit on session close` at 14,282.50. |
| Equal PFE | Two equal PFE values in the eligible window | Short when the direction filter permits it and the strategy is flat or long. |
| Early close | Trading hours end at 12:15 Central | No default-window entry. |
| Window change | End before the session boundary, with a position still open | When the first bar closes outside the configured window, a market exit is submitted if flattening is enabled. |
| Binding cap | A realized result reaches either configured threshold | Further entry orders are blocked for this run. Window flatten and session close remain available. This is the published latch interpretation. |

## Local verification (before the native runs)
NQ, 2023-01-04 through 2026-11-13. From the preceding oracle trade's state, the model predicts **1,082/1,082** consecutive next entries. It matches **1,083/1,083** signed entries in free run and **1,082/1,083** execution tuples and all comparable fields. The simulated terminal close leaves a single **$300** net difference, **+$47,390** simulated vs **+$47,690** keyed. ES, YM and RTY independently match all 3,197 signed entries combined. See [FINDINGS.md](replica/Strategy115/FINDINGS.md) and analysis/verify.txt (`replica/Strategy115/analysis/verify.txt`, regenerable, not committed) for instrument-level counts, data limits and the scored controls.

Local measurements used the standard NinjaTrader formula as published in open source, reimplemented in Python for comparison. NinjaTrader itself provides indicators, native executions and export serialization when the delivered strategy runs. Compile and byte-level replay verification are pending.

## Round 2 revision (2026-11-24)

The first candidate matched 19 of the 20 keyed runs byte for byte in NinjaTrader. The twentieth (NG, 73-minute) had one extra trade on 2026-01-23 (2,049 vs 2,048). A second pass examined NG with NinjaTrader's own bars and left the logic unchanged; its edits are comments only:

- Documented both strategies’ dependence on native bar availability in the delivered C# files. Source edits are comment-only.
- Verified all 40 native export pairs and reproduced both NG residuals with the delivered Python bar replay and conditional byte projections.

Evidence and every reading scored: [FINDINGS_R2.md](replica/Strategy115/FINDINGS_R2.md). The *Native verification* table below is for the revised class.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **20 of 20 runs match the keyed build**: 20 with a byte-identical `trades.csv` (SHA-256 of the export).

1 of these matches the keyed build as re-run on 2026-11-24. The keyed build itself, re-run with the same settings, no longer reproduces its own 2026-11-17 export there, so that export cannot decide the match. Re-run the same way as the 2026-11-17 exports (one 17-market basket, same settings), each keyed build reproduces them on every other market compared and differs only on NG, on 2026-01-23. That points to NinjaTrader's stored NG history for those days; the 2026-11-17 bars are not available to confirm it. Each such row names the re-run.

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy115Indep` | `doc_Strategy115_Enhanced_LIC` | NQ 12-26 | Minute 73 | 01/01/2019–11/13/2026 | 2,259 | +$70,630 | `5ea4aef9e85d…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC` | ES 12-26 | Minute 73 | 01/01/2019–11/13/2026 | 2,308 | +$10,512 | `60250c7aed98…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__6B` | 6B DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,123 | −$2,050 | `a5c5e24a5572…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__6E` | 6E DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,125 | +$588 | `4a84d2fade7c…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__6J` | 6J DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,135 | −$4,019 | `9bc5ad8c9354…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__CL` | CL DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,110 | −$4,720 | `52820459a3ed…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__ES` | ES DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,308 | +$10,512 | `60250c7aed98…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__GC` | GC DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,211 | −$6,820 | `4d480a40c94a…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__HG` | HG DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,126 | −$1,162 | `761fb8f0f9a0…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__NG` | NG DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,049 (re-run) | +$5,450 | `5e78b5e56b8f…` identical to the keyed build re-run on 2026-11-24 (`bsk_K_115_1124__NG` — its NG slice of a 17-market basket re-run, the same way as the export, 2,049 trades); the keyed build's own 2026-11-17 export differs (2,049 vs 2,048 trades) |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__NQ` | NQ DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,259 | +$70,630 | `5ea4aef9e85d…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__RTY` | RTY DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,253 | +$14,945 | `fb1cb86a2d03…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__SI` | SI DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,178 | −$24,600 | `055394b9cc7e…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__YM` | YM DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,308 | +$14,275 | `78dd45d0bdeb…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__ZB` | ZB DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,138 | +$19,125 | `1ff8007ba3c7…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__ZC` | ZC DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 1,947 | +$525 | `df05fbc9807f…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__ZN` | ZN DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 2,105 | +$15,672 | `5dcfda8270b6…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__ZS` | ZS JAN27 | Minute 73 | 01/01/2019–11/13/2026 | 1,950 | +$1,888 | `b219b7a86495…` identical |
| `Strategy115Indep` | `fit_Strategy115_Enhanced_LIC__ZW` | ZW DEC26 | Minute 73 | 01/01/2019–11/13/2026 | 1,951 | +$2,550 | `dde9df293bda…` identical |
| `Strategy115Indep` | `key_Strategy115_Enhanced_LIC_key` | NQ 12-26 | Minute 73 | 11/01/2025–11/13/2026 | 291 | +$7,650 | `abe35a6d27c8…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
