# Strategy159Indep

> **Status (2026-11-24): exact clone, verified in NinjaTrader.** It matches the keyed build on both recorded runs: byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 source for the September 2026 **Strategy 159, Thick Skin** release, keyed class `Strategy159_LIC`. The implementation uses the Strategy 159 post, the two saved Analyzer panels and the publisher's open Strategy 90 as a related executable specification. The archive catalog identifies the Strategy 159 delivery as compiled. Both observed trade lists were used to score fixed readings. [Strategy 159 catalog:22–30](../strategies/strategy-159.md#L22)

**Result.** The local Python replay reproduces all 78 secondary trades. Its 16-column CSV is byte-for-byte identical to the keyed export. The primary run's 250 entries predate the local data. The selected rule reproduces the primary run's later silence conditional on earlier realized results. The NinjaScript still needs native compilation and replay.

## The rule

> **Round 2 changed this rule (2026-11-24).** The class implements the revision listed under *Round 2 revision* below; where this section or the test cases below differ from that list, the list and the code are current.

At a bar close after the warm-up, consume closed trade results and allow new signals from 02:00 inclusive to 05:00 exclusive on a Central platform. At or after 05:00, an open position is submitted for market exit if `FlattenAtWindowEnd` is enabled. The normal 05:00 submission fills at the next five-minute bar's open, stamped 05:05.

1. Calculate the trend weight from the two playbooks' recent profit factors in the preceding confirmed regime. For Mixed, average each playbook's profit factor across the two history groups. The candidate keeps the most recent 36 results in each group.
2. The tentative regime is Bullish when trend weight is above 0.60 and RSI is above 65, or Bearish when trend weight is above 0.60 and RSI is below 35. Otherwise an RSI strictly inside 20–80 gives Range and the remaining values give Mixed. An eligible comparison advances the confirmation counter, even when it disagrees. A disagreement can switch the regime once the counter has reached three. The counter then resets to one.
3. In Mixed, a `PredictiveFactor` above 10 enables two alerts. Trend continuation uses the EMA 20/50 ordering, close relative to EMA 20, and the matching sign of MACD and its lead over or lag behind its signal line. Mean reversion uses RSI below 20 or above 80, plus the corresponding 10-point extension when price is on the correct side of the Bollinger middle band.
4. The Bullish and Bearish branches retain the open source's strict close-versus-current-inclusive high or low and MACD confirmation. With ordinary OHLC, a close cannot clear that inclusive high or low. The Range branch requires an RSI extreme and price at or beyond the reactive Bollinger band. At the default width of 20 standard deviations with 73 closes, these reactive bands cannot be reached. The measured default entries use the Mixed branch.
5. Start with base size, reduce size in Mixed, Range or high-volatility conditions as in the archival reading, then apply the one-contract minimum and configured cap. When both playbooks alert, round `total × trend weight` to the nearest even integer at a tie and allocate the remainder to range. Exit on an opposing alert even if allocation gave it zero contracts. An allocated opposite order can reverse at the same open. Entry names are `TrendLong`, `TrendShort`, `RangeLong` and `RangeShort`. Generic market exits use NinjaTrader's `Sell` and `Buy to cover`.
6. Set the stop five ATR beyond its anchor, using the corresponding panel multiplier: the signal close for trend trades, and (round 2) the lower Bollinger band for a range long or the upper band for a range short. Range trades also set a limit at the signal bar's Bollinger middle. Round levels to the instrument tick. When the active signal is allocated again, refresh its protection on that signal bar. Closed results use the latest submitted signal and regime for attribution, including the new order's tags on a same-bar reversal.

## Specification and evidence

| Element | Basis and implementation | Source |
|---|---|---|
| Two playbooks, one position, volatility-scaled protection, conditional sizing | Published design. The precise route through the regime states uses the archival reading. | [Strategy 159 post:86–115](../content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md#L86) |
| Clock and flatten | Panel 02:00, 05:00 and flatten enabled. The half-open interval and market fill timing match the observed overnight exits. | Panel comparison and census (`replica/Strategy159/analysis/census.txt`, regenerable, not committed), local execution checks (`replica/Strategy159/analysis/replay.txt`, regenerable, not committed) |
| Indicator and control defaults | All 23 panel values exposed. The 19 non-window defaults agree with open Strategy 90. Standard NT8 EMA, ATR, RSI, Bollinger, MACD, MAX and MIN. | [Strategy 90 source:19–95](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L19), [indicator setup:149–156](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L149) |
| Weighted regime transition | Open-source weighted regime. The archival raw slope classifier has no effect on its order decisions. Uses the earlier count of three specifically mentioned in the source. `RegimeSlopeThreshold` is present for panel parity. | [Strategy 90 source:128–134](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L128), [classifier and transition:170–195](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L170), [weighted regime:261–276](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L261) |
| Predictive permissions and band units | Selected reading allows Mixed RSI extremes and bypasses the central exclusion zone for predictive range. Literal `BBStdDev=20` applies to reactive range. Alternative predictive price filters tie on the saved secondary trades. | [Strategy 90 source:210–234](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L210), [signal predicates:279–321](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L279), [readings and scores](replica/Strategy159/FINDINGS.md) |
| Sizing and result attribution | Archive allocation and group-specific profit factors. Submission labels govern bookkeeping. Both oracles have quantity one in every row. | [Strategy 90 post:139–150](../content/strategy-descriptions/2024-12-23-automated-trading-strategy-90-a-systematic/index.md#L139), [source:323–415](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L323), [order and trade callbacks:417–498](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L417) |
| Initial and repeated protection | Panel 5× ATR and Strategy 159's volatility-at-entry description. Both secondary trend stops and the single middle-band range target reproduce exactly. In the first pass the range stop formula was unseparated from alternatives because no observed range stop fired. Round 2, on NinjaTrader's own bars, separates it: the band anchor reproduces both runs and the signal-close and fill anchors do not, while a 3× and the panel's 5× ATR offset still tie; the class keeps the panel's 5×. | [Strategy 159 post:90–97](../content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md#L90), conditional exits (`replica/Strategy159/analysis/replay.txt`, regenerable, not committed) |
| Output | `ShowOutputPanel` emits regime, weight, RSI and ATR in NinjaScript Output on change and every 20 eligible bar numbers. The diagnostics have no order effect. | [Strategy 90 source:135,238–239,500–518](../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L500) |

## Behavior notes and clock

- Time filtering precedes the regime decision. State persists across calendar days. Disabling the time filter lets the strategy evaluate all bars. Disabling only flatten leaves resting protective orders and the Analyzer's session-close exit active outside the entry window.
- Under the primary history checkpoint, all three context-dependent trend weights exceed 0.60. The weighted classifier can leave Mixed and stay out of it. With the default current-bar reactive comparisons and literal Bollinger bands, the other states issue no entries under that checkpoint. This explains how a clean short-window run can trade the same bars while the earlier-started run stays flat.
- Use a US Central platform clock. Historical five-minute bar stamps are end labels. A market execution uses the open of the bar whose close time appears in the report.

## Compile and replay

Copy [Strategy159Indep.cs](Strategy159Indep.cs) into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor. There are no secondary source files. Replay the two Strategy Analyzer specifications in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy159/RESULT.json) with Last market data, Minute 5, instrument trading hours, stable session enabled, no commission, Standard fill resolution, fill limit on touch off, zero slippage, 20 bars required, 256-bar lookback, one entry per direction, AllEntries, exit on session close enabled, strategy-supplied quantity and GTC. The strategy submits explicit quantities. Contract, interval, date range and trading-hours template are Analyzer inputs.

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| T1 Window start | Eligible alert on bar stamped 02:00 | Submit at 02:00, fill at the open of the bar stamped 02:05. |
| T2 Window end | Position held at 05:00, flatten enabled | No new entry. Generic market exit stamped 05:05 if it fills at the next bar open. |
| T3 Regime counter | Confirmed Mixed with counter at two, tentative Range on the next two eligible bars | First bar keeps Mixed and advances to three. Second switches to Range and resets to one. |
| T4 Weight tie | Both playbooks alert, one contract available, trend weight exactly 0.50 | Range receives the single contract. |
| T5 Alert-only exit | A held range position sees an opposing trend alert that receives zero contracts | Submit generic market exit. No opposite entry is allocated. |
| T6 Reversal | Held short and opposite long allocated. Secondary example on 2026-03-12 at 03:20 | Same-open `Buy to cover` and `TrendLong`. The completed short is filed under the newly submitted long category. |
| T7 Stop and target | Range long signal closes at C with ATR A and middle band M | Stop at the lower Bollinger band − 5A (round 2; the first version used C − 5A) and target M, rounded to the tick. Refresh both on another allocated `RangeLong` while held. |
| T8 Native excursion check | 78-trade secondary replay | Every exported MAE and MFE agrees with the local high/low from entry bar through the bar before exit, plus both fill prices. |
| T9 Primary history | Resume the local model with the primary run's known closed outcomes under the stated attribution assumption | Zero further trades in the local comparison from 2022-12-12 19:05 Central through 2026-11-13. |

## Local verification (before the native runs)
**Source + specification + offline replay. Native compile and native replay are pending.** The independent Python reading has 78/78 exact conditional entries, 78/78 exact conditional exits and 78/78 16-column free-running trades on NQ 12-26, Minute 5, 11/01/2025–11/13/2026. Both CSVs have SHA-256 `b2663bb2015c0ff88c158258d9c27c53c07ad8423bfa712446e817be1d88444e`. Both net $5,760 before costs. Simulated export (`replica/Strategy159/analysis/secondary_replay.csv`, regenerable, not committed), hash and excursion scores (`replica/Strategy159/analysis/excursions.txt`, regenerable, not committed)

The primary's 250 observed trades and $5,490 before costs require 2019–April 2022 bar history for an independent fill comparison. The seeded primary diagnostic uses actual earlier closed outcomes only as a conditional test. Primary-window diagnostic (`replica/Strategy159/analysis/long_window.txt`, regenerable, not committed), [full findings](replica/Strategy159/FINDINGS.md)

## Round 2 revision (2026-11-24)

The first candidate matched the newer keyed runs exactly but diverged elsewhere. A second pass, working from the native NinjaTrader exports and NinjaTrader's own bars, changed:

- Anchor RangeLong stops at the lower Bollinger band and RangeShort stops at the upper band, with the existing ATRStopMultiplierRange offset outward and tick rounding.

Evidence and every reading scored: [FINDINGS_R2.md](replica/Strategy159/FINDINGS_R2.md). The *Native verification* table below is for the revised class.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **2 of 2 runs match the keyed build**: 2 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy159Indep` | `doc_Strategy159_LIC` | NQ 12-26 | Minute 5 | 01/01/2019–11/13/2026 | 250 | +$5,490 | `82dcf0b31b85…` identical |
| `Strategy159Indep` | `key_Strategy159_LIC_key` | NQ 12-26 | Minute 5 | 11/01/2025–11/13/2026 | 78 | +$5,760 | `b2663bb2015c…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
