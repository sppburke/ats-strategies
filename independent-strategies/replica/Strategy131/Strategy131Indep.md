# Strategy131Indep

> **Research record: a partial reproduction, not a clone.** This class does not reproduce the keyed build's trades (see *Native verification* below). It is kept here, beside its findings, as evidence of how far the published material and the build's parameter panel reach. It is not a key-free replacement for the licensed edition and is not on the deployment list.

Independent NinjaScript source for the July 2026 Strategy 131 Enhanced audit. The source uses stock NT8 EMA, MACD, and ADX. It supplies its own raw Force input to EMA and can read the standard Volumetric bar delta when the chart provides it.

**Local result.** Ordinary five-minute Minute replay reproduced 39 of 40 covered keyed trades, including excursions, from 71 simulated trades. Forced-entry replay reproduced all 40 exits. The published five-minute Order Flow Volumetric deployment has separate data requirements. The July post withholds the entry mechanics. [July post:56–67](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56)

## The rule

> **Round 3 changed the Volumetric entry (2026-11-25).** The setup below is unchanged. On Order Flow Volumetric bars with a minute base the entry timing and the delta test changed; the paragraph after the code block gives the current behaviour.

At each bar close, calculate `Force = EMA(Volume × (Close − previous Close), ForcePeriod)` and evaluate the directional setup using the preceding completed bar `[1]`.

```text
long setup:
    Force[1] > 0 and Force[1] > Force[2]
    MACD line[1] > 0 and MACD line[1] > MACD line[2]
    Close[1] > Close[2]
    ADX[1] >= AdxThreshold

short setup:
    reverse the Force, MACD and close comparisons
    keep the same ADX floor

flat, time gate and direction pass:
    attach the initial stop in ticks from the fill
    submit FMA_Long or FMA_Short as a market order

open position:
    submit the named reversal exit on the first opposite Force[1] − Force[2]
    also manage the initial stop, close-based trailing stop and window exit
```

With the default time filter, regular Minute entries can be submitted at the first in-window bar close or on the next consecutive bar that carries that transition. Both need the submission bar to come exactly one bar interval after the bar before it (on Volumetric bars, one base interval), and a carry submission also needs the opening bar to come one interval after its own predecessor, so after a gap in the bars neither submits. For five-minute bars those submissions are at 21:30 and 21:35 Central. The default window is start-inclusive and end-exclusive. The position can stay open past the entry gate and is flattened when the bar clock leaves the full window if `FlattenAtWindowEnd` is on.

On ordinary Minute bars the candidate treats bar delta as unavailable and bypasses `RequireOppositeDelta`. Since round 3, on Order Flow Volumetric bars with a minute base the class uses the same opening and carry bars, counted in the base interval, and the switch requires the submission bar's running delta to have reached the opposite sign: below zero for a long (`MinSeenDelta < 0`) or above zero for a short (`MaxSeenDelta > 0`). On Volumetric bars with a tick base the class keeps the first version's behaviour, scanning the whole window and requiring a negative setup-bar `BarDelta` for a long or a positive one for a short; no tick-based run has been made. These are replication choices: the keyed meaning of the switch and its Minute fallback are unresolved.

## Documented, panel and measured elements

| Element | Source | Status |
|---|---|---|
| NQ, Order Flow Volumetric 5-Min deployment, 21:30–01:30 CT | [July post:56–60, table row 43](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L56) · [July post:67,89](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L67) | Published deployment. The two audit recipes use ordinary Minute 5; round 3 added two keyed runs on Order Flow Volumetric bars with a Minute 5 base. |
| Window on, `StartTime=213000`, `EndTime=13000`, flatten on, quantity 1, both directions | Supplied primary panel, transcribed at [analysis/finalize.py:27](analysis/finalize.py#L27) | Panel defaults. The Minute transition and carry behavior is a tested interpretation. |
| Force 14, MACD 12/26/9, ADX 14 and threshold 30 | Supplied panel at [analysis/finalize.py:30](analysis/finalize.py#L30). Stock indicator formulas from [MACD source:77–102](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@MACD.cs#L77) and [ADX source:69–119](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@ADX.cs#L69). | Periods and threshold from panel. Indicator signs, slopes, and offset are tested readings of the withheld mechanics. |
| Opposite delta on | Supplied panel at [analysis/finalize.py:31](analysis/finalize.py#L31) and Volumetric series in [July post:58](../../../content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md#L58) | Panel default. Tested OHLCV proxies all removed matching entries. Exact delta source, offset, and Minute fallback remain unresolved. |
| Initial, trigger and trailing distance all 200 ticks | Supplied panel at [analysis/finalize.py:29](analysis/finalize.py#L29) | Panel magnitudes. Fill-relative initial stop and trailing from best close are candidate choices. |
| Entry and reversal names and fills | Oracle census (`replica/Strategy131/analysis/profile_oracle.txt`, regenerable, not committed) · Alignment checks (`replica/Strategy131/analysis/diagnose.txt`, regenerable, not committed) | Adopted all four observed labels. Entry and exit prices both match 40/40 next opens at zero slippage. |
| Lagged reversal on opposing Force slope | Forced exits (`replica/Strategy131/analysis/exit_readings.csv`, regenerable, not committed) · Verified replay (`replica/Strategy131/analysis/finalize.txt`, regenerable, not committed) | Matches exit bar, price, name, MAE, and MFE for all 40 local primary trades. Several combined reversal rules tie on those observations. |
| Analyzer defaults | Supplied audit settings at [analysis/finalize.py:33](analysis/finalize.py#L33) · [Strategy131Indep.cs:47](Strategy131Indep.cs#L47) | OnBarClose, 40 bars required, Standard fills, 0 slippage, 256-bar lookback, 1 entry per direction, AllEntries, GTC, limit-on-touch off, exit on session close. |

## Behavior on five-minute Minute bars

- A long setup on the 21:25 bar can submit at 21:30. The historical order fills at the next bar's open and receives the 21:35 stamp. The 21:30 setup can likewise submit at 21:35 for a 21:40 fill.
- Once a trade is open, a decline in the preceding Force value triggers a long market exit. An increase triggers the short market exit. MACD and ADX qualify entries. They can stay aligned at the exit.
- The protective order is 200 ticks from the fill at defaults. Once the best close reaches a favorable 200 ticks, the stop can tighten to 200 ticks behind that close. Keyed oracle exits supply no examples that identify the protective order's exact base, trigger timing, or trail reference.
- The explicit window-flat market orders use `FMA_WindowExitLong` and `FMA_WindowExitShort` as implementation labels. Both audit exports supply only reversal labels. The Analyzer's built-in session-close handling also remains enabled.

## Clock and Analyzer run

Run on a US Central NinjaTrader platform. Set Analyzer backtest, Last market data, Minute 5 (for the Volumetric runs, Order Flow Volumetric with a Minute 5 base, BidAsk delta and one tick per level, which needs Order Flow+), instrument trading hours, strategy order quantity, and commission off. Preserve the recorded session-stability setting. Each run's instrument and date window are in *Native verification* below; the first pass's two Minute recipes are also in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy131/RESULT.json). All four keyed exports identify the filled instrument as NQ DEC26.

Copy `Strategy131Indep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile from the NinjaScript Editor. The strategy uses the platform's standard indicators and bars types.

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| Window opens | Minute 5, flat, aligned long setup at 21:25 | Submit at 21:30 and fill at the next open, stamped 21:35, as `FMA_Long`. |
| Carry bar | Flat through 21:30, aligned short setup at 21:30 | Submit at 21:35 and fill at the next open, stamped 21:40, as `FMA_Short`. |
| Later setup | Flat, aligned setup at 21:35, default regular Minute window | The entry gate has expired when the 21:40 bar closes. |
| Long reversal | Long with a lower Force reading on the preceding bar | Submit `FMA_RevExitLong`. Historical execution occurs at the next open. |
| Short reversal | Short with a higher Force reading on the preceding bar | Submit `FMA_RevExitShort`. Historical execution occurs at the next open. |
| Equal slope | Open position and `Force[1] == Force[2]` | The Force reversal condition stays false. |
| Window boundary | Position survives across midnight and reaches the 01:30 close | Midnight remains inside the window and the 01:30 bar submits the configured flatten. |
| Initial and trailing stop | Long fill at 20,000.00 in NQ with default stops | Initial stop 19,950.00. A close at 20,050.00 moves it to 20,000.00, and subsequent closes can only tighten it. |
| Opposite delta | Aligned long setup on a minute-based Volumetric chart with the delta switch on | The submission bar needs `MinSeenDelta < 0` (round 3; on a tick-based Volumetric chart, a negative setup-bar `BarDelta`). A Minute chart bypasses the gate. |
| Direction and quantity | Direction ShortOnly, Quantity 2, a qualifying setup | A short uses two contracts and a long setup produces no entry. |

## Local verification (before the native runs)
**Source and local Python replay, 2026-11-24.** The static check verifies the class and namespace, 16 panel defaults and properties, the recorded strategy-side Analyzer defaults, and all four observed signal names. The window assertions cover the opening transition, its carry, the midnight boundary, the end boundary and gaps. Native NT 8.1.7.2 compilation and export comparison are pending. Static and replay checks (`replica/Strategy131/analysis/finalize.txt`, regenerable, not committed)

| Local sample | Exact next entries from previous oracle exit | Exact exits from oracle fills | Free-running exact oracle trades | Entry precision | Net replay / oracle |
|---|---:|---:|---:|---:|---:|
| Primary, 40 covered trades | 21/39 | 40/40 | 39/40 | 39/71 (54.9%) | −$170 / −$1,000 |
| Shorter, all 14 trades | 6/13 | 14/14 | 14/14 | 14/28 (50.0%) | −$590 / −$1,150 |

Shared trades match side, quantity, timestamps, prices, names, P&L, commission, points, MAE, and MFE. Row order and byte identity require the native export. The shorter oracle is the primary oracle's exact overlapping subset. See [FINDINGS.md](FINDINGS.md) for coverage, the unresolved entry selectivity, and the full scoring tables.

## Round 2 revision (2026-11-24)

Natively the first candidate took nearly every keyed trade but about twice as many trades: 144 vs 76 over 2019–2026 and 28 vs 14 over 2025–2026. A second pass, working from NinjaTrader's own 5-minute bars for the whole window, traced every keyed and extra trade and scored 194 fixed entry readings besides its first-pass rule. None removed the extras without losing matched trades. It recorded:

- Updated source comments to reference the full native-bar comparison and document the candidate's Minute delta bypass.
- Replayed and verified all 172 native candidate rows, and verified the existing reversal on all 76 long-run and 14 short-run keyed fills.
- Recorded both first divergences, the complete keyed and extra-trade ledgers, all six displaced fills, and all fixed reading scores.

The revised source was not run in NinjaTrader; the first version stayed in use until round 3 replaced it.

Evidence and every reading scored: [FINDINGS_R2.md](FINDINGS_R2.md).

## Round 3 revision (2026-11-25)

A third pass (2026-11-25) used evidence that did not exist before: with NinjaTrader's Order Flow+ active, the keyed build was run on the Order Flow Volumetric 5-minute bars its deployment documents (12 and 3 trades), its two minute-bar exports were repeated and came back byte-identical, and NinjaTrader's own Volumetric bars with true bid/ask delta were exported. It changed:

- On Order Flow Volumetric bars with a minute base, entries are now limited to the window-opening bar and its contiguous carry bar, counted in the base interval (five minutes here), as on minute bars. The earlier class scanned the whole window on those bars and tested the setup bar's delta; in the local replay that combination takes none of the keyed Volumetric trades (0 of 12 from 65 trades, 0 of 3 from 20). Each part fails on its own: the setup-bar delta test rejects all 12 keyed entries, and the whole-window scan keeps them but takes 516 trades over 2025–2026 and 163 over August–November.
- `RequireOppositeDelta` on minute-based Volumetric bars: the submission bar must have reached negative running delta for a long (`MinSeenDelta < 0`) or positive running delta for a short (`MaxSeenDelta > 0`). In the local replay this ties the bypass on all four runs. On minute bars the test is bypassed, and on tick-based Volumetric bars the class still tests the setup bar's `BarDelta` (not run). Both are replication choices: the keyed meaning of the switch and its minute-bar fallback remain unresolved.
- Found, not changed: within the requested 2025–2026 window the minute-bar run has two entries the Volumetric run lacks. 2025-11-04 precedes NinjaTrader's tick history (it starts 2025-11-21). For 2026-01-18 at 21:35, the local replay gives the 21:25 setup bar an ADX(14) of 28.47 on the Volumetric bars, below the panel's floor of 30, against 36.79 on the minute bars. That evening the Volumetric series starts twelve bars earlier (17:05) and its 18:05 bar differs; replacing that session's Volumetric bars with the minute bars restores 36.79. Why the keyed build skipped the entry is not observed.

The class file in this folder is now this round's revision, and the *Native verification* table below measures it (the first version's native figures are in round 2's findings). Evidence and every reading scored: [FINDINGS_R3.md](FINDINGS_R3.md).

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-25)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **0 of 4 runs match the keyed build**: 0 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy131Indep` | `doc_Strategy131_Enhanced_LIC` | NQ 12-26 | Minute 5 | 01/01/2019–11/13/2026 | 144 vs 76 keyed | +$1,740 vs −$205 keyed | differs: 144 vs 76 trades, recall 92.11%, precision 48.61% |
| `Strategy131Indep` | `key_Strategy131_Enhanced_LIC_key` | NQ 12-26 | Minute 5 | 11/01/2025–11/13/2026 | 28 vs 14 keyed | −$590 vs −$1,150 keyed | differs: 28 vs 14 trades, recall 100.00%, precision 50.00% |
| `Strategy131Indep` | `vol_K131_2526` | NQ 12-26 | Volumetric (Minute 5 base) | 11/01/2025–11/13/2026 | 24 vs 12 keyed | −$680 vs −$1,430 keyed | differs: 24 vs 12 trades, recall 100.00%, precision 50.00% |
| `Strategy131Indep` | `vol_K131_2608` | NQ 12-26 | Volumetric (Minute 5 base) | 08/13/2026–11/13/2026 | 6 vs 3 keyed | −$645 vs −$590 keyed | differs: 6 vs 3 trades, recall 100.00%, precision 50.00% |

The independent's exports are regenerable from the class and these settings; they are not committed.
