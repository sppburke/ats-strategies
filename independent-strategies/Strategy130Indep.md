# Strategy130Indep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on both recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the July 2026 ATS Strategy 130, measured against
`Strategy130_Enhanced_LIC`. The release post gives the deployment window and leaves the
engine mechanics unpublished. The parameter panel supplies the numbers. The two Analyzer
trade lists score fixed readings of those parameters. The strategy uses standard NT8 MACD,
SMA and managed orders. The archived build was left untouched.

**Local result.** The Python replay reconstructs all 48 trades on the exact NT8 tick bars and all
91 trades on locally aggregated five-minute bars. Both simulated CSVs match their oracles
byte for byte, including sequence number, MAE and MFE. Native NinjaTrader compilation and
replay are pending.

## The rule

At each bar close, manage any open position. When flat and past warm-up, the strategy
can submit an entry on the Central clock from 12:00:00 through 13:30:00 inclusive. The
daily risk gate allows entries while realized gross losses are below 50 ticks and net
closed P&L is below 100 ticks for the calendar date. Each closed execution contributes
signed price ticks multiplied by its quantity.

| Long | Short |
|---|---|
| Close above SMA(200) | Close below SMA(200) |
| MACD(12,26,9) line above +2 points | MACD line below −2 points |
| MACD line crossed from at or below its signal to above it | MACD line crossed from at or above its signal to below it |
| Submit `MACDLong` for one contract | Submit `MACDShort` for one contract |

Place a 50-tick protective stop relative to the entry fill. Starting with the fill bar,
track the favorable high for a long or favorable low for a short. When that extreme
reaches 100 ticks of favorable movement from entry, tighten the stop to 60 ticks behind
the extreme. It can tighten on subsequent bar closes. When the proposed tighter stop is
already at or through the close, submit the `TrailCatchup` market exit. Otherwise modify
the protective order, which retains the platform's `Stop loss` label. The protective
orders stay active outside the entry window. The Analyzer's exchange session-close exit
is enabled.

## What is documented, what comes from the panel, and what was measured

The source citations below use the archive and audit file line numbers. The two saved
Analyzer panels expose identical strategy defaults.

| Element | Status | Source |
|---|---|---|
| July Strategy 130 has a 90-minute midday window | Documented. The release withholds the mechanics. | [July post:62](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L62), [July post:89](../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L89), [catalog:24](../strategies/strategy-130.md#L24) |
| Both directions, quantity 1, 12:00–13:30 Central | Panel. Both bounds are inclusive for the bar that submits the entry. The five-minute oracle includes three submissions at 12:00 and five at 13:30. | [primary meta.json:36](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L36), replay (`replica/Strategy130/analysis/replay.txt`, regenerable, not committed) |
| MACD 12/26/9, threshold 2 | Panel numbers. The line crossing its signal with the line already beyond the signed threshold is the strongest measured reading. Open Strategy40 provides precedent for the standard MACD plots and a one-bar cross with a separate qualifier. | [primary meta.json:39](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L39), [open Strategy40.cs:84](../downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs#L84), entry tests (`replica/Strategy130/analysis/entry.txt`, regenerable, not committed) |
| Trend period 200, bars required 200 | Panel and Analyzer. Close versus SMA(200) beats EMA(200) on the conditional test in both windows. | [primary meta.json:43](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L43), [primary meta.json:64](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L64), replay (`replica/Strategy130/analysis/replay.txt`, regenerable, not committed) |
| Initial stop 50, trail activation 100, distance 60, all in ticks | Panel numbers. Stop relative to fill and high/low watermark reproduce all exits in both windows. | [primary meta.json:48](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L48), exit tests (`replica/Strategy130/analysis/exits.txt`, regenerable, not committed) |
| Daily loss floor 50 and profit ceiling 100 ticks | Panel numbers. Gross realized losses and net realized profit are the selected reading. Several other daily accounting rules also match the two default replays. | [primary meta.json:51](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L51), [findings](replica/Strategy130/FINDINGS.md) |
| Signal names, same-bar stop eligibility, next-open market fills | Measured. Primary has 11 same-bar stops and secondary has 46. Catchup fills at the next bar's open with the exit bar's stamp. | census (`replica/Strategy130/analysis/census.txt`, regenerable, not committed), per-trade primary ledger (`replica/Strategy130/analysis/census_primary.csv`, regenerable, not committed), replay (`replica/Strategy130/analysis/replay.txt`, regenerable, not committed) |
| Standard fill, zero slippage, one entry per direction, AllEntries, exit on session close, Strategy size, GTC, 256-bar lookback, commission off | Analyzer. The implementation uses OnBarClose and the standard 30-second session-close setting carried over from the solved example. | [primary meta.json:61](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy130_Enhanced_LIC/meta.json#L61), [solved example:56](Strategy120aIndep.cs#L56) |

## Behavior notes

- The 13:30 gate applies to submitting an entry. A five-minute order submitted at 13:30 fills
  at the next open and carries a 13:35 timestamp. Fourteen five-minute oracle trades exit after
  13:30. The latest closes at 15:00.
- The guard permits multiple entries on a day after a modest win. On 2026-10-08 the primary
  records +16 ticks, then −50. The loss floor prevents a third qualifying signal under the
  selected reading.
- A trailing change made on one bar close can fill on the next bar. A fill-through uses the
  open. A trailing stop can be armed from the entry bar's high or low if the trade survives
  its initial stop. The platform supplies the exported MAE/MFE from executions and bars.

## Compile and run

1. Add `Strategy130Indep.cs` to `Documents\NinjaTrader 8\bin\Custom\Strategies\`.
2. Compile in NinjaScript Editor and select `Strategy130Indep` in Strategy Analyzer.
3. Use Central platform time, Last data, merged back-adjusted NQ 12-26, instrument trading
   hours, and the class defaults. The primary audit's order instrument displays as NQ DEC26.
   Run Tick 1000 from 08/13/2026 to 11/13/2026 and Minute 5 from 11/01/2025 to 11/13/2026.

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| Long crossover | Flat, daily gate open, Close > SMA, MACD was at or below its Avg and crosses above, MACD > 2 | Submit `MACDLong` to fill at the next open |
| Short crossover | Flat, daily gate open, Close < SMA, MACD was at or above its Avg and crosses below, MACD < −2 | Submit `MACDShort` to fill at the next open |
| Threshold and trend | A qualifying cross occurs with MACD line exactly at its threshold or Close exactly at SMA | No entry |
| Session endpoints | Qualifying five-minute signal at 12:00 or 13:30 | Entry order eligible with a fill stamp at 12:05 or 13:35 |
| Initial stop | Long fills at 30,000, and the fill bar trades below 29,987.50 | `Stop loss` at 29,987.50 with the fill bar's stamp |
| Trailing stop | Long fills at 30,000, a surviving bar reaches 30,025 and closes above 30,010 | Tighten stop to 30,010 at the close. A touch on the next bar fills it |
| Catchup | Same long and extreme, with the bar closing at 30,009 | Request `TrailCatchup` to fill at the next open |
| Daily floor | +16 ticks followed by −50 on one date | Block subsequent entries that date, reopen the next date |
| Daily ceiling | Closed P&L reaches +100 ticks | Block subsequent entries that date |
| Exit after entry cutoff | Position remains open beyond 13:30 | Continue managing its stop or catchup until the position exits |

## Local verification (before the native runs)
| Run | Conditional entry | Conditional exit | Full replay | Net sim and oracle |
|---|---:|---:|---:|---:|
| NQ DEC26, 1000-tick, 08/13/2026–11/13/2026 | 48/48 | 48/48 | 48/48, all columns | −$2,180 each |
| NQ 12-26, five-minute, 11/01/2025–11/13/2026 | 91/91 | 91/91 | 91/91, all columns | −$4,945 each |

Entry recall and precision are each 100% in both runs. The primary indicators warm up from
bar 0 of the platform export. The secondary uses five-minute OHLC aggregated from the supplied
one-minute file. The local model and C# use the same rule. The native C# build, execution and CSV
export are the remaining verification steps. See [FINDINGS.md](replica/Strategy130/FINDINGS.md) for the full comparison
and observational ties.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **2 of 2 runs match the keyed build**: 2 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy130Indep` | `doc_Strategy130_Enhanced_LIC` | NQ 12-26 | Tick 1000 | 08/13/2026–11/13/2026 | 48 | −$2,180 | `1b151baa28e1…` identical |
| `Strategy130Indep` | `key_Strategy130_Enhanced_LIC_key` | NQ 12-26 | Minute 5 | 11/01/2025–11/13/2026 | 91 | −$4,945 | `149c0b0d1104…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
