# Strategy4455Indep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 3 recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the June 2026 Strategy 4455, audited as `Strategy4455_LIC`. The implementation uses the author's post, open indicator and predecessor strategy source, the Strategy Analyzer panel, and the audit trade exports. No compiled build internals were used.

The local replay reproduces the complete 740-trade 15-minute CSV byte for byte. It matches all 1,958 primary 5-minute trades in the overlapping window on every trade field other than the run-specific row number, and generates three additional trades. Native NinjaTrader compilation and replay are pending.

## The rule

The strategy evaluates this rule at each bar close once 50 bars are available.

```text
trend = ADX(14)[0] > 25 and ADX(14)[0] > ADX(14)[2]
momentum = DoubleStochasticsinput(RSS(Close, 10, 40, 5), 10)[0]
long  = CrossAbove(MACD(12,26,9).Default, MACD.Avg, 2) and trend and momentum >= 90
short = CrossBelow(MACD(12,26,9).Default, MACD.Avg, 2) and trend and momentum <= 10

if long and not already long: EnterLong("Long")
else if short and not already short: EnterShort("Short")
else if holding long and CrossBelow(MACD.Default, MACD.Avg, 1): ExitLong("MACD Exit", "Long")
else if holding short and CrossAbove(MACD.Default, MACD.Avg, 1): ExitShort("MACD Exit", "Short")
```

An entry can reverse an open opposite position. The native managed reversal records `Close position` on the outgoing trade. The default protective orders are a 40-tick stop and an 80-tick target from each entry fill. Session-close exits and Standard fills are enabled.

## Evidence for the rule

| Element | Status | Source |
|---|---|---|
| Shared MACD cross, ADX strength and rise, and directional DoubleStochastics thresholds | Documented for strict AND. ANY and the single-filter modes are also documented. | [June post:125–151](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L125) |
| MACD(12,26,9), two-bar **event** lookback and one-bar opposing exit | Panel values and open Strategy 5 semantics. A second-bar entry can still qualify through the recent crossover. | [Panel:37–41](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/meta.json#L37), [open Strategy5.cs:65–105](../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs#L65) |
| ADX(14) strictly above 25 and above its value two bars back | Original Strategy 4 specifies the two-bar comparison. The one-bar alternative was measured. | [Original Strategy 4:45–67](../content/newsletter/2021-01-14-automated-trading-strategy-4/index.md#L45), [panel:50–51](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/meta.json#L50) |
| RSS(10,40,5), DS(10), inclusive 90/10 | Panel values and matched open Strategy 5 signal. RSS uses RSI of the EMA spread followed by the built-in five-bar SMA. | [Panel:52–60](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/meta.json#L52), [open RSS:57–72](../downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Indicators/@RSS.cs#L57), [open DS:58–95](DoubleStochasticsinput.cs#L58) |
| Managed reversal takes priority over a standalone MACD exit | Measured. All 31 primary `Close position` exits have a simultaneous opposite entry. All eight such exits in local coverage match the reversal-first replay. | Trade census (`replica/Strategy4455/analysis/census.txt`, regenerable, not committed), fixed position tests (`replica/Strategy4455/analysis/replay.txt`, regenerable, not committed) |
| 40-tick stop and 80-tick target from the fill | Panel distances. Fill-relative levels beat signal-close-relative levels in the conditional exit test. | [Panel:72–78](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/meta.json#L72), fixed fill tests (`replica/Strategy4455/analysis/replay.txt`, regenerable, not committed) |
| Entry and exit labels | Measured `Long`, `Short`, `MACD Exit`, and the platform-generated protection, reversal, and session-close labels. | [Primary oracle trade export](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/trades.csv), trade census (`replica/Strategy4455/analysis/census.txt`, regenerable, not committed) |
| Daily, session, week, drawdown and trailing controls | The June post lists the controls and the panel supplies their disabled defaults. Enabled behavior below is an independent design choice. | [June post:231–252](../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L231), [panel:42–78](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/meta.json#L42) |

## Behavior notes

- Both directions are enabled. The signal can be evaluated throughout the instrument's session. The 2021 Strategy 4 clock window is superseded by the June strategy's disabled session filter.
- The two-bar lookback examines both crossings in the window. An intrabar stop or target can flatten the position early enough for another qualifying entry to be submitted at that bar's close. `EntriesPerDirection = 1` prevents adding to an existing position.
- The non-default filters combine as AND or OR when both are enabled. A single enabled filter governs its own mode. Disabling both leaves a MACD-only entry. Either side permission gates reversals into that side. An unfiltered opposite MACD exit remains available.
- With `UseSessionFilter` enabled, the start and end are inclusive on the platform clock, including windows spanning midnight. The week filter uses calendar day-of-month buckets 1–7, 8–14, 15–21, 22–28, and 29–31. Both gate entries and reversals.
- The optional daily gates use realized strategy P&L and filled entry orders per instrument trading day. The optional drawdown gate measures percentage loss from the positive peak of cumulative realized P&L. These guards block new exposure. Existing protection and MACD exits continue to operate.
- Optional trailing activates from favorable bar closes. At 30 ticks it moves the stop to breakeven, then locks another 10 ticks for each 10-tick step. It tightens only, updates the fixed stop when enabled, and otherwise places a `Trail stop`. It resets for the next position. The enabled behavior of these optional controls has no oracle coverage.

## Compile and run

1. Put `Strategy4455Indep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\`. Put the bundled `DoubleStochasticsinput.cs` into `bin\Custom\Indicators\` if the identical indicator is absent. The bundle's indicator is byte-identical to the archive's `independent-strategies/DoubleStochasticsinput.cs`. MACD, ADX and RSS are standard NT8 indicators.
2. Compile with F5 in the NinjaScript Editor on NT 8.1.7.2.
3. In Strategy Analyzer, use Backtest, Last, Minute, the instrument's trading hours, and US Central platform time. Use the dates and bar periods in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy4455/RESULT.json). Preserve the recorded session break setting and leave commissions off. The strategy sets OnBarClose, Standard fills, 2 slippage ticks, 50 bars required, 256-bar maximum look-back, no fill on limit touch, one entry per direction, AllEntries, strategy quantity of one, GTC, and session-close exits. [Analyzer panel:80–98](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy4455_LIC/meta.json#L80)

## Independent test cases

| # | Setup | Expected |
|---|---|---|
| T1 | Flat, recent upward crossover, DS exactly 90, ADX 27 vs 26 two bars ago | Submit `Long` at the signal close. Historical market execution occurs at the next bar's open with two ticks of slippage bounded by its high and low. |
| T2 | Same cross, DS 90, ADX exactly 25 or equal to the level two bars back | Strict-AND entry fails. |
| T3 | Downward cross one bar ago, no new cross now, DS exactly 10, ADX above 25 and two bars back | Submit `Short`. |
| T4 | Holding long, fresh down-cross, DS above 10 | Submit the unfiltered `MACD Exit`. |
| T5 | Holding long, fresh down-cross, strict short filters pass | Submit `Short`. The reversal closes `Long` as `Close position` and opens `Short` on the same fill bar. |
| T6 | Long fills at 20,000.50 on a signal close of 20,000.00 | Stop order is 19,990.50 and target is 20,020.50. Fill and bracket may execute on the same stamped bar. |
| T7 | Flat again after a stop, MACD cross still in the lookback, other filters pass | Evaluate a fresh entry at the stop bar's close. |
| T8 | Carry a position into the session's last bar, protection does not fill | Native `Exit on session close` at the last close with bounded slippage. |
| T9 | Enable session filtering, use long cross at 23:00 for a 22:00–02:00 window | Entry window passes. A 03:00 entry fails. |
| T10 | Enable optional trailing, long closes 30 ticks above fill then 40 ticks above | Stop moves to fill, then fill plus 10 ticks, and stays there on a pullback. |

## Local verification (before the native runs)
| Local run | Conditional entries | Conditional exits | Matching trade rows / oracle rows | Simulated rows | Simulated / keyed net |
|---|---:|---:|---:|---:|---:|
| Primary, NQ 5-minute, 2022-12-12 19:10 to 2026-11-13 16:00 CT | 1,956/1,957 | 1,958/1,958 | 1,958/1,958 | 1,961 | −$49,160 / −$49,425 |
| Comparison, NQ 15-minute, 2023-01-01 to 2026-11-13 run | 739/739 | 740/740 | 740/740 | 740 | −$16,535 / −$16,535 |
| Short window, NQ 5-minute, 2025-11-01 to 2026-11-13 run | 560/561 | 562/562 | 562/562 | 565 | −$16,450 / −$16,715 |

The 15-minute CSV generated from the Python replay has SHA-256 `baf66534811f8a9ddae28548941941a09fe94ebc738a07ea2a260fc456095a88`, equal to its oracle. Both 5-minute replays generate the same three extra longs in the October 19, 2026 session. The panel and published rules leave their omission unresolved. The primary oracle's earlier history lies outside the local minute file. See [FINDINGS.md](replica/Strategy4455/FINDINGS.md) and the 15-minute replay export (`replica/Strategy4455/analysis/cmp15_simulated_trades.csv`, regenerable, not committed).

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **3 of 3 runs match the keyed build**: 3 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy4455Indep` | `cmp_S4455_LIC_NQ15_key2` | NQ 12-26 | Minute 15 | 01/01/2023–11/13/2026 | 740 | −$16,535 | `baf66534811f…` identical |
| `Strategy4455Indep` | `doc_Strategy4455_LIC` | NQ 12-26 | Minute 5 | 01/01/2019–11/13/2026 | 3,814 | −$101,800 | `ea36cf8a4ff4…` identical |
| `Strategy4455Indep` | `key_Strategy4455_LIC_key` | NQ 12-26 | Minute 5 | 11/01/2025–11/13/2026 | 562 | −$16,715 | `91445a33ea4b…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
