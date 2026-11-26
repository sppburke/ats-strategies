# Strategy133Indep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on both recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the July 2026 Strategy 133 release, class `Strategy133_Enhanced_LIC`. The author identifies the evening deployment and withholds its mechanics. The independent class uses the audit's Analyzer-visible configuration, the trade export labels, and the measured historical rules below. Its sole indicator dependency is NT8's standard Bollinger. The archive's deployment and workflow tables document the evidence available for this edition. [Release post:62–69](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L62) · [Deployment table:66](../KEY-FREE-DEPLOYMENT.md#L66) · [Workflow:147](WORKFLOW.md#L147)

**Local result.** The Python replay exports are SHA-256-identical to both audit exports, covering 2,414 tick trades and 10,225 minute trades. NinjaTrader compilation and replay are pending. The audit's clean-room verdict is **blocked** because a documentation excerpt returned a historical license-related fingerprint in tool output. That fingerprint played no role in the strategy or the tests. [Findings](replica/Strategy133/FINDINGS.md) · [Machine-readable result](../../ats-strategies-backtests/2026-11-24-replication/Strategy133/RESULT.json)

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table below.

## The rule

At each bar close, use the platform's US Central clock and Bollinger bands calculated from closes with period 20 and 1.5 population standard deviations. Once warm and within 21:45:00–00:00:00 inclusive at whole-second precision:

- While flat, a low at or below the lower band plus four ticks qualifies `IceLong`. A high at or above the upper band minus four ticks qualifies `IceShort`. Exactly one side must qualify. The historical fill is the next bar's open, stamped at that bar's close.
- Attach a 16-tick stop and a 40-tick profit target to the actual entry fill. Both can fill on the entry bar. Once a long closes at or above the mid band, or a short closes at or below it, submit `MidBandExit` for the next open. A position that survives to the first close outside the window submits `Flatten`.
- If the bar after submitting `MidBandExit` trades through the standing target and has a sole signal opposite the closing position, allow only the closing position's direction for subsequent entries. Clear this state on a same-direction entry submission or when the window ends. The competition can occur when the filled trade is labeled either `MidBandExit` or `Profit target`.

## What is documented, what comes from the panel, and what was measured

| Element | Source | Evidence |
|---|---|---|
| Evening deployment, one contract | July release [post:69,89,115](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L69) | **Documented.** Published performance refers to MNQ. The two audit configurations use NQ. |
| Strategy series and dates | User-supplied Analyzer settings for both runs, [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy133/RESULT.json) | **Panel.** Tick 150 and Minute 1, instrument trading hours, last prices, break at EOD enabled. |
| Bollinger period 20, width 1.5, lookback 100, threshold 100%, one ice bar | Audit panel, [common.py](replica/Strategy133/analysis/common.py), [Strategy133Indep.cs](Strategy133Indep.cs) | **Panel.** **Measured** default permits every valid width in the sample. The source uses normalized width and inclusive rolling min/max for smaller percentages. The two default oracles cannot distinguish that formula from other 100% readings. |
| Exactly one outer-band wick within four ticks | Panel `LimitOffsetTicks` and Bollinger controls, entries.txt (`replica/Strategy133/analysis/entries.txt`, regenerable, not committed), conflicts.txt (`replica/Strategy133/analysis/conflicts.txt`, regenerable, not committed) | **Measured.** Raw bands and wick extremes outperform close, crossing and rounded-band variants. Dual qualification suppresses the order. |
| Next-open entry, `IceLong` and `IceShort` | Working bar measurement with ordered duplicate stamps, state.txt (`replica/Strategy133/analysis/state.txt`, regenerable, not committed) | **Measured.** 12,639 of 12,639 fills are at the next open. The class uses historical market orders. The keyed live order API remains unknown. |
| 21:45 to midnight, inclusive whole seconds. Explicit flatten at first close outside | `TradingStartTime=2145`, `TradingEndTime=0`, `FlattenTime=1500`, refine.txt (`replica/Strategy133/analysis/refine.txt`, regenerable, not committed) | **Panel + measured.** The 15:00 cutoff lies outside the audited window. The class also treats an in-window cutoff as an explicit stop time for alternate schedules. |
| 16-tick stop and 40-tick target from fill | `StopOffsetTicks=16`, `Target1Pct=40`, census.txt (`replica/Strategy133/analysis/census.txt`, regenerable, not committed), exits.txt (`replica/Strategy133/analysis/exits.txt`, regenerable, not committed) | **Panel + measured.** Fixed target distance reproduces the results. Band-distance percentage readings score substantially lower. |
| `MidBandExit` on a close reaching the middle | Panel `UseMidBandExit=true`, exits.txt (`replica/Strategy133/analysis/exits.txt`, regenerable, not committed) | **Measured.** On the next bar, a target crossed at the open can displace the queued market exit. |
| Restrict reversals on target overlap with a sole opposing signal | Panel `ReentryBars`, overlap.txt (`replica/Strategy133/analysis/overlap.txt`, regenerable, not committed), replay.txt (`replica/Strategy133/analysis/replay.txt`, regenerable, not committed) | **Measured at the audited value of 2.** The exact internal cause and the effect of changing that value are unknown. |
| Inactive filters, daily caps and trail | Audit panel, [Strategy133Indep.cs](Strategy133Indep.cs) | **Panel.** All inactive options have the supplied defaults. Enabled opaque filters, runner trailing, and changed `ReentryBars` are rejected at configuration. Optional caps use realized session P&L and entry count in this independent implementation. |
| Native Analyzer controls | Audit panel and [Strategy133Indep.cs](Strategy133Indep.cs) | **Panel.** OnBarClose, 50 bars required, 256 lookback, Standard fill, limits require trade-through, zero slippage, no commission, one entry per direction, AllEntries, GTC, strategy quantity, exit on session close. The source uses the native 30-second session-close default, which never binds in either audited run. |

## Behavior notes

- Most tick trades close on their entry bar. Start checking both bracket legs as soon as an entry fills. With both legs in range, the simulated path visits the closer extreme first. The supplied samples do not discriminate between tie-break directions.
- A long target needs the high strictly above its price, and a short target needs the low strictly below. Historical target fills use the target clipped into the bar's range. Stops that gap through fill at the open.
- A tick bar stamped `00:00:00.384` is still in the window. A bar stamped `00:00:01.000` is outside it. Stops and targets continue working between the last permitted submission and the flatten fill.
- The late-window fill can print after midnight because the time predicate applies at order submission. Tick rows can share timestamps. The two trades at 22:21:47.408 on September 15 are on successive bars.
- Session close remains enabled as an Analyzer fallback. The observed discretionary flatten happens around midnight while the ETH session is still open.
- Chart markers, background, alerts, daily cap behavior and inactive controls outside the audited configuration are independent implementations or unsupported as specified above. Replays verify the trade fields in Analyzer mode.

## Compile and run

1. Copy `Strategy133Indep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\` on the NT8 box.
2. Compile in NinjaScript Editor on NT 8.1.7.2. Use the class `Strategy133Indep` in Strategy Analyzer.
3. Select the US Central platform clock and the appropriate run below. Use **Last**, instrument trading hours, break at EOD, and Analyzer commissions off. All strategy parameters are at their stored defaults.

| Audit | Instrument selected | Series | From | To |
|---|---|---:|---|---|
| Primary | NQ DEC26 | Tick 150 | 08/13/2026 | 11/13/2026 |
| Secondary | NQ 12-26 | Minute 1 | 11/01/2025 | 11/13/2026 |

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| T1 | Flat at 21:45 and low exactly four ticks above lower band. Upper band unqualified. | Submit `IceLong` at the close. Fill the next bar at its open. |
| T2 | Both wick tests qualify. | Stay flat. |
| T3 | Long has filled, same bar hits stop and trades through target. | Closer-extreme path determines the first fill. |
| T4 | A long target equals the bar high. | Order remains working. |
| T5 | A short closes at or below the mid band. The next bar opens beyond the target. | Target takes precedence and fills at its level clipped to the bar range. |
| T6 | Queued mid exit runs on a bar that crosses the old target and has a sole opposing signal. | Ignore opposing entries until a permitted same-side entry or the end of the window. |
| T7 | Same overlap as T6, with a dual-band touch on the execution bar. | Skip the dual touch. A new sole opposing signal on a later bar can trade. |
| T8 | Still open at the first bar close after 00:00:00 Central. | Submit `Flatten` and fill at the next open unless a qualifying working target takes priority. |
| T9 | One trade exits and the next enters on successive tick bars with identical time labels. | Order by bar index. Preserve both event timestamps in the export. |
| T10 | Entry and exit fill on the same bar. | Calculate MAE and MFE from the two fill prices. |

## Local verification (before the native runs)
**Source and local historical replay.** The strategy file was statically checked against all 46 panel defaults. The Python replay produced 2,414/2,414 tick trades and 10,225/10,225 minute trades with every field identical, including MAE, MFE, quantity, signal labels and order. Conditional entry and exit checks have the same counts. This is a native replay candidate, with clean-room acceptance separately blocked as described above. The full settings, hashes and scored readings are in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy133/RESULT.json) and [FINDINGS.md](replica/Strategy133/FINDINGS.md).

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **2 of 2 runs match the keyed build**: 2 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy133Indep` | `doc_Strategy133_Enhanced_LIC` | NQ 12-26 | Tick 150 | 08/13/2026–11/13/2026 | 2,414 | +$6,400 | `2da05b8633b0…` identical |
| `Strategy133Indep` | `key_Strategy133_Enhanced_LIC_key` | NQ 12-26 | Minute 1 | 11/01/2025–11/13/2026 | 10,225 | −$22,690 | `4847205dddd9…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
