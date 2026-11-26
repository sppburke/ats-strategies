# Strategy4EnhancedIndep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 3 recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the June 2026 Strategy 4 Enhanced release, whose keyed class is `Strategy4_Enhanced_LIC`. The class uses standard NT8 `MACD` and `ADX` and NinjaTrader's managed orders. Its specification comes from the archived posts and visible Analyzer panel. The recorded trade exports score the fixed interpretations.

The local 15-minute replay is **byte-identical across 1,238 trades**. The local 5-minute replay reproduces all **1,048** keyed trades and adds two. Native compilation and the primary Range 36 replay are pending.

## The rule

Evaluate the primary series at each bar close once the configured 30 bars are available. Allow all instrument trading hours at the defaults.

```text
trend = ADX(14)[0] > 25 and ADX(14)[0] > ADX(14)[2]
long  = trend and MACD(12,26,9).Default crosses above MACD.Avg on this bar
short = trend and MACD(12,26,9).Default crosses below MACD.Avg on this bar

for an allowed signal while flat or holding the opposite side:
    enter with "Long" or "Short", reversing an opposite position
    manage a 40-tick stop-market and 80-tick profit limit from the fill
```

The platform supplies the exit names `Close position`, `Stop loss`, `Profit target`, and `Exit on session close`. Historical market orders fill on the next bar and use that bar's closing timestamp. A stop or target can execute on the same bar as entry. The Analyzer applies two ticks of adverse slippage to market and stop-market fills, capped at the fill bar's price bounds in the local model.

## What is documented, what comes from the panel, what was measured

| Element | Status and evidence |
|---|---|
| MACD line crossing Avg, both directions | **Documented.** The one-bar `CrossAbove` / `CrossBelow` reading produces all 1,238 15-minute raw entry signals and all 1,045 5-minute signals after warmup. [2021 post:45–67](../content/newsletter/2021-01-14-automated-trading-strategy-4/index.md#L45) |
| MACD 12/26/9, ADX 14, ADX above 25 and above its two-bars-ago value | **Documented and panel.** The offline indicators use the recurrences in the archived standard indicator source. The NinjaScript uses the built-in indicators. [2021 post:49–67](../content/newsletter/2021-01-14-automated-trading-strategy-4/index.md#L49), [MACD source:61–100](../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@MACD.cs#L61), [ADX source:69–119](../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@ADX.cs#L69) |
| All hours with session filter disabled, both sides enabled | **Panel and measured.** The June version makes the session filter optional. The 2021 hard-coded hours cut the conditional 15-minute score to 663/1,237. [June post:84–86](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L84), [Range meta:42–52](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4_Enhanced_LIC/meta.json#L42) |
| Stop 40 ticks, target 80 ticks, both enabled | **Panel.** The fill-relative bracket reproduces all 1,200 bracket exits in the 15-minute run. The fill-base test and alternatives are in [FINDINGS.md](replica/Strategy4Enhanced/FINDINGS.md). [June post:231–252](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L231), [Range meta:53–58](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4_Enhanced_LIC/meta.json#L53) |
| Managed reversal and entry labels | **Measured.** Every `Close position` exit is paired with an opposite-side entry at the same timestamp. The labels are `Long` and `Short`. Oracle census (`replica/Strategy4Enhanced/analysis/census.txt`, regenerable, not committed) |
| Standard fills, strict limit penetration, GTC, session-close exit, 2 ticks slippage, 30 bars, 1 entry per direction, AllEntries, 256-bar maximum lookback | **Analyzer settings.** SetDefaults expresses the strategy-owned settings. Instrument, bars, dates, trading hours, and Break at EOD are series/run selections. [Range meta:68–87](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4_Enhanced_LIC/meta.json#L68) |
| Session filter, week-of-month, trail, daily P&L/count and drawdown | **Documented controls and panel defaults.** All are disabled in the oracles. Their enabled semantics below are independent choices. [June post:231–252](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L231), [Range meta:44–67](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4_Enhanced_LIC/meta.json#L44) |

## Behavior notes

- When session filtering is enabled, the signal window includes its start and excludes its end, with support for a window spanning midnight. The time editor defaults to 08:30–15:00 on the platform clock. The week filter uses calendar days 1–7, 8–14, 15–21, 22–28 and 29 through month-end.
- When trailing is enabled, favorable closes activate a stepped stop. The stop follows one step behind the last reached level and tightens only. With a fixed stop enabled, the trail amends that managed stop. With a trail alone, the strategy submits a named stop-market order once the activation threshold is reached.
- Daily P&L uses realized strategy trades attributed by exit trading day. The trade count uses filled entry order IDs by exchange trading day. A limit blocks new entries and signal reversals while the existing stop, target, trail, and session exit continue operating.
- Drawdown is measured as a percentage retracement from a positive high-water mark in cumulative realized strategy P&L. The filter starts to apply once the high-water mark becomes positive.
- Initial bars and historical execution are handled by NT8. The local fill/MAE/MFE simulator is an independent verification tool. The C# uses native strategy reports and fill orders.

## Compile and run

Copy the single `Strategy4EnhancedIndep.cs` file into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile from NinjaScript Editor with F5 on NT 8.1.7.2. The primary Analyzer comparison uses NQ DEC26 Last, Range 36, 08/13/2026 through 11/13/2026. Use US Central platform time, instrument trading hours, Break at EOD enabled, and commissions disabled. The three exact saved-run inputs are in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy4Enhanced/RESULT.json).

## Independent test cases

| Case | Setup | Expected |
|---|---|---|
| T1 | Flat, MACD below Avg at N−1 and above Avg at N, ADX[0] = 28 and ADX[2] = 27 | `Long` market entry on bar N+1. Mirror for `Short`. |
| T2 | Same cross with ADX[0] = 25 or ADX[0] = ADX[2] | No entry. |
| T3 | ADX rises sufficiently one bar after the MACD cross | No entry until another cross. |
| T4 | Fresh, eligible cross at 01:00 with default switches | Entry. Enabling the default 08:30–15:00 session filter blocks the signal. |
| T5 | Holding long when a qualified short signal occurs | Next-bar reversal fills both the long's `Close position` exit and the new `Short`. |
| T6 | Long fills at F and the bar penetrates F + 80 ticks without reaching the stop | `Profit target` at F + 80 ticks. A mere touch leaves the limit working. |
| T7 | Long stop at F − 40 ticks with a bar low three ticks below it | `Stop loss` at F − 42 ticks. If the stop is the low, the local model fills at F − 40 ticks. |
| T8 | Both brackets lie inside the bar and the open is closer to the low | The low is traversed first in Standard fill resolution. The long stop wins or the short target wins, as applicable. |
| T9 | Long survives to the last bar of the session | `Exit on session close` at close minus two ticks, capped by the bar low in the local model. |
| T10 | Trail enabled, long favorable close reaches 30 ticks with a 10-tick step | Stop can move to F + 20 ticks and never ratchets back. |
| T11 | Max daily trades enabled, the cap is reached and a new signal qualifies | The entry is blocked until the next exchange trading day. |

## Local verification (before the native runs)
The Python 3 standard-library replay scores **1,237/1,237** next entries conditionally and **1,238/1,238** exits on the 15-minute run. Its free-running CSV matches all 16 fields and the SHA-256 of the recorded export, `9e8a5bb266585515e6080ed0e793f56ba507252da6a85f5a6ffffdeb6dd0115b`. Both net results are −$30,675.

The 5-minute score is **1,042/1,044** conditional entries after warmup, **1,048/1,048** conditional exits over the full window, and **1,048/1,050** precision in the free-running replay. Every keyed row matches by entry time and side after omitting the export's ordinal. The additional trades account for the $800 difference, −$31,340 locally against −$32,140 keyed.

Native NT8 compilation and trade export comparison remain pending. The Range 36 oracle requires tick history for bar-by-bar verification. See [FINDINGS.md](replica/Strategy4Enhanced/FINDINGS.md) for the discrepancy and all tested readings.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **3 of 3 runs match the keyed build**: 3 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy4EnhancedIndep` | `cmp_S4Enh_LIC_NQ15_key2` | NQ 12-26 | Minute 15 | 01/01/2023–11/13/2026 | 1,238 | −$30,675 | `9e8a5bb26658…` identical |
| `Strategy4EnhancedIndep` | `doc_Strategy4_Enhanced_LIC` | NQ 12-26 | Range 36 | 08/13/2026–11/13/2026 | 1,664 | −$22,135 | `d8d9b1ead94a…` identical |
| `Strategy4EnhancedIndep` | `key_Strategy4_Enhanced_LIC_key` | NQ 12-26 | Minute 5 | 11/01/2025–11/13/2026 | 1,048 | −$32,140 | `51b99ee6653b…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
