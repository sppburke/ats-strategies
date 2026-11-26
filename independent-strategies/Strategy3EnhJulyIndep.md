# Strategy3EnhJulyIndep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on all 6 recorded runs: 4 with byte-identical `trades.csv` exports and 2 where neither build trades, so there is no export to compare. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for July 2026 Strategy 3 Enhanced, measured against the Strategy Analyzer outputs for `Strategy3Enh_Enhanced_LIC`. The implementation uses the published Strategy 3 rule, the July panel, and the historical trades. It calls the standard NT8 `PFE` indicator. The archived open `@PFE.cs` and `@EMA.cs` specify the Python calculations, and the NinjaScript requires only the standard platform installation.

## The rule

At each primary bar close, with at least 20 prior bars by default, check the Central platform clock.

```
If the time filter is enabled, evaluate entry signals only when 01:00 <= bar close < 01:30.
Rising PFE(Close, 14, 10) selects long. Otherwise it selects short.
If Direction allows the selected side and the current position differs, submit a managed
market entry for Quantity contracts under L or S.
```

An opposite entry reverses the position and records the former trade's exit as `Close position`. The default brackets are disabled. The last position stays open for the platform's `Exit on session close`. `FlattenAtWindowEnd` is exposed with the observed default `true` as a compatibility property. Its value does not alter order placement in this implementation.

## What is documented, what comes from the panel, and what was measured

| Element | Evidence | Status |
|---|---|---|
| PFE on closes, period 14, EMA smooth 10 | `content/strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md:62-76`, open `Strategy3.cs:60-84`, `@PFE.cs:64-81`, `@EMA.cs:52-62`, July panel | **Documented and panel.** Use standard NT8 PFE. The strict-falling alternative tied in the local comparison, so the original open branch determines equal-value handling. |
| 01:00 inclusive, 01:30 exclusive | July panel `StartTime=10000`, `EndTime=13000`, `EnableTimeFilter=true`. Open W4 `Strategy3_A_Enhanced.cs:75-82` gives the boundary test and midnight wrapping. | **Panel and open source.** The local replay rejects either change in the default boundaries. |
| Managed reversals and labels | Open `Strategy3.cs:74-84`. Primary `doc_Strategy3Enh_Enhanced_LIC_m5/trades.csv:1-7` shows label `L` or `S` and the first paired `Close position` fill. | **Open source and measured.** All 1,929 reversals in the full primary export close and open opposite sides at the same stamp and price. |
| Carry after the gate | July panel `FlattenAtWindowEnd=true`. Primary `trades.csv:1-7` and full exit census. | **Measured.** All 2,030 final positions in the primary export exit at session close. The open W4 wrapper's explicit flatten appears in `Strategy3_A_Enhanced.cs:93-102` and fails the July replay. |
| Quantity 1 and both sides | July panel `Quantity=1`, `Direction=Both`. Open W4 `Strategy3_A_Enhanced.cs:30,104-115` defines the enum and directional suppression. | **Panel and open source.** All usable exports use one contract. |
| Optional tick brackets | July panel `UseStopLoss=false`, `StopLossTicks=40`, `UseTakeProfit=false`, `TakeProfitTicks=80`. July correction in `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-101`. | **Panel.** When enabled in this class, these are standard managed brackets in ticks from the entry execution. Keyed runs with either switch enabled are unavailable. |
| Analyzer defaults | Primary Analyzer panel. Open base `Strategy3.cs:34-55` gives the same order-processing defaults and bar requirement. | **Panel and open source.** OnBarClose, one entry per direction, AllEntries, session close enabled, Standard fills, zero slippage, no fill-limit-on-touch, 256 lookback, 20 required bars, GTC. |

Archive source paths for the abbreviated file names are `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@PFE.cs`, `downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Indicators/@EMA.cs`, and `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_A_Enhanced.cs`. Paths are relative to `/mnt/data/ats-strategies`. The primary trade citation is relative to `/mnt/data/ats-strategies-backtests/2026-11-17/runs`.

## Behavior and clock

- Use the NinjaTrader **US Central** platform clock. A 01:00 5-minute signal fills at the following bar's open and is stamped 01:05. The last eligible 5-minute signal is at 01:25 and fills on the bar stamped 01:30.
- On 30-minute and 60-minute bars, the only eligible bar closes at 01:00. The fill is stamped 01:30 or 02:00 respectively. Both use the opening price just after 01:00.
- On the standard 17:00-anchored 88-minute series, the neighboring closes are 00:20 and 01:48. That schedule gives zero entries, consistent with both audit statuses.
- The clock filter gates orders. PFE uses the complete primary price series. With the time filter disabled, the directional rule can place orders throughout the session. For a clock window across midnight, the gate accepts times at or after the start or before the end.

## Compile and run

1. Copy `Strategy3EnhJulyIndep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile with F5 in the NinjaScript Editor on NT 8.1.7.2.
2. Use Strategy Analyzer with run-input instrument `NQ 12-26`, matching the audit contract that the populated trade exports label `NQ DEC26`. Use Last, Minute, `<Use instrument settings>` for CME US Index Futures ETH, the same merge/back-adjustment, and commission off. Set order quantity to Strategy. See [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy3EnhJuly/RESULT.json) for the six run windows and bar sizes.
3. Compare the headerless `trades.csv` files, including row 0, and compare SHA-256 if the counts and contents agree.

## Independent test cases

| Case | Setup | Expected |
|---|---|---|
| Start boundary | Flat, 5-minute bar closes at 01:00, PFE rises | Enter `L` at the next open, stamped 01:05 |
| Before start | Flat, bar closes at 00:55, PFE rises | Stay flat |
| Reversal | Long, 01:15 bar closes with a falling PFE | Long exits with `Close position` and `S` opens at the same price, stamped 01:20 |
| Same side | Long, eligible bar closes with PFE still rising | Keep the one-contract long |
| Equal PFE | Flat, two consecutive eligible-bar PFE values equal | Select `S` under the open rule's non-rising branch |
| End boundary | Long, PFE falls on the 01:30 close | Continue holding the long |
| Last reversal | Short, 01:25 closes with rising PFE | Reverse long at the next open, stamped 01:30 |
| Session close | Long remains open after 01:30; daily or early session ends | Use NT's `Exit on session close` at the last bar's close |
| Coarse bars | 30- or 60-minute series; 01:00 close selects a side and the position is flat | Fill at the next open, stamped 01:30 or 02:00 |
| Bar requirement | 01:00 closes before bar index 20 | Stay flat |
| Direction | `Direction=Long`, long position, then falling PFE on an eligible bar | Keep the long until a separate exit condition |
| Enabled brackets | Enable both with their defaults; a one-contract long fills at 20000 on NQ | Submit stop at 19990 and target at 20020 |

## Local verification (before the native runs)
**Exact candidate for the default oracle setup.** The local primary window covers 2022-12-13 through 2026-11-13. The replay predicts all 1,960 next entries from the keyed position history and reproduces all 1,961 entries independently, with matching fill prices. It reproduces 1,960 of 1,961 exits and complete reconstructed trade rows, including excursions. The single difference is a 16:00 close price on the terminal session. The data ends at 15:59 that day. The comparison through 2026-11-12 is 1,960 of 1,960. The three secondary trade lists have the same terminal data limit. See [FINDINGS.md](replica/Strategy3EnhJuly/FINDINGS.md) and analysis/replay.txt (`replica/Strategy3EnhJuly/analysis/replay.txt`, regenerable, not committed).

Native NinjaTrader compilation and byte comparison are pending. The primary oracle's 2019 to December 2022 leading history is outside the local replay.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **6 of 6 runs match the keyed build**: 4 with a byte-identical `trades.csv` (SHA-256 of the export), and 2 where neither build trades.

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy3EnhJulyIndep` | `cmp_S3EnhJul_LIC_NQ30_key2` | NQ 12-26 | Minute 30 | 01/01/2023–11/13/2026 | 997 | +$109,385 | `a09f03e913ed…` identical |
| `Strategy3EnhJulyIndep` | `cmp_S3EnhJul_LIC_NQ60_key2` | NQ 12-26 | Minute 60 | 01/01/2023–11/13/2026 | 997 | −$157,875 | `2428eb379f6a…` identical |
| `Strategy3EnhJulyIndep` | `doc_Strategy3Enh_Enhanced_LIC` | NQ 12-26 | Minute 88 | 01/01/2019–11/13/2026 | 0 | — | both 0 trades |
| `Strategy3EnhJulyIndep` | `doc_Strategy3Enh_Enhanced_LIC_m5` | NQ 12-26 | Minute 5 | 01/01/2019–11/13/2026 | 3,959 | +$24,245 | `bfa3800299c2…` identical |
| `Strategy3EnhJulyIndep` | `key_Strategy3Enh_Enhanced_LIC_key` | NQ 12-26 | Minute 88 | 11/01/2025–11/13/2026 | 0 | — | both 0 trades |
| `Strategy3EnhJulyIndep` | `key_Strategy3Enh_Enhanced_LIC_m5_key` | NQ 12-26 | Minute 5 | 11/01/2025–11/13/2026 | 526 | +$107,475 | `2253d3fa1db2…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
