# Strategy112Indep

> **Research record: a partial reproduction, not a clone.** This class does not reproduce the keyed build's trades (see *Native verification* below). It is kept here, beside its findings, as evidence of how far the published material and the build's parameter panel reach. It is not a key-free replacement for the licensed edition and is not on the deployment list.

Independent NinjaScript for the April 2026 **Strategy 112 (108v2)** release, whose Analyzer display name is `Strategy 112 LIC (108v2)`. The April post describes the shape of the signal. The March Strategy 108 open source supplies definitions and managed-order precedents. The independent uses standard NT8 indicators and the audit panel's 39 defaults. Its signal arithmetic is an approximation. [April post:146–155](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [Catalog:24–30](../../../strategies/strategy-112.md#L24)

**Partial.** The first candidate's local model predicted 32 of 71 successive entries and 72 of 72 exits on the keyed entries, and its full-window replay produced 88 trades matching 39 of the 72 keyed trades, including MAE and MFE before comparing export row numbers. Natively the round-2 revision produced 81 trades matching 44 (2026-11-24), and the round-3 revision produces 87 matching 49 on that run and 58 of 96 on the 2-minute run (see *Native verification*). [FINDINGS.md](FINDINGS.md)

## The rule

> **Updated for round 3 (2026-11-25).** The formulas and entry conditions below are the current class's: round 2 replaced the first candidate's magnitude and direction and round 3 widened the momentum test (see *Round 2 revision* and *Round 3 revision* below). The execution test cases further down are unaffected.

At every bar close, update the following series from the first loaded bar. The expressions show the panel defaults once the lookbacks are filled; `[1]` is the preceding bar's value. Before that, and wherever a denominator is not positive, `OnBarUpdate` substitutes fallbacks: the bar itself for `[1]` on the first bar, the earliest close for `Close[20]`, a range ratio of 1, and zero expansion, surge or ROC.

```text
rangeRatio   = (High - Low) / SMA(High - Low, 50)
compression  = 1 if rangeRatio < 0.4, else 0
atrExpansion = max(0, ATR(14) / SMA(ATR(14), 50)[1] - 1)
volumeSurge  = max(0, Volume / SMA(Volume, 20)[1] - 1)
magnitude    = sqrt((compression² + atrExpansion² + volumeSurge²) / 3)
energy       = WMA(magnitude, 5)

roc          = clip(100 × (Close - Close[20]) / Close[20], -1, 1)
flow         = sign(OBV - SMA(OBV, 100))
structure    = SMA(sign(Close - Open), 5)
direction    = EMA((roc + flow + structure) / 3, 5)
```

From bar index 120, enter if flat, the bar is not the last of its session, the entry state is eligible, relative volume (`Volume / SMA(Volume, 20)`, 1 if that average is not positive) exceeds 1, energy exceeds 0.3, the absolute direction exceeds 0.2, and energy or magnitude is above its preceding value (round 3). The panel's daily entry cap (100 per calendar date), optional session-hour filter (off by default) and long and short switches (both on) also apply. Direction sign determines the side. From bar index 500, longs require the close below SMA(500) and shorts require the close above it with the default regime settings. A loss at bar (X) permits the next submission at (X+10). A buy limit is 12 ticks below the submission bar's close and a sell limit is 6 ticks above it. The strategy uses one-bar managed quotes and can quote again on a fresh qualifying bar.

The first candidate (round 1) used a different magnitude, `EMA(coil × ATR(14) / SMA(ATR(14), 50) × max(0, Volume / SMA(Volume, 20) - 1), 5)` with `coil` the highest `min(1, 0.4 / rangeRatio)` over the preceding five bars, and a different direction, `SMA((roc + flow + structure) / 3, 5)` with `roc` scaled by `ATR(14) × sqrt(20)` and `structure` the four-bar close change over the five-bar range.

Set a fill-relative stop at 25 ticks for a long or 50 for a short, and a 330-tick target for either side. NinjaTrader handles stop, target and session-close fills. The chosen historical state reading ends entry eligibility after the first platform session-close exit. Signal score ledger (`replica/Strategy112/analysis/entry_scores.csv`, regenerable, not committed) · Exit replay (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed)

## What is documented, what comes from the panel, and what was measured

| Element | Evidence | Application |
|---|---|---|
| NQ 90-second setup, cooldown and regime windows | [April post:169–187](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L169) · [Primary panel:69–95](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L69) | **Documented and panel.** Central, 90 seconds for the primary audit, 10-bar cooldown, 500-bar regime. The secondary audit uses two minutes. |
| Magnitude, direction and positive momentum | [April post:146–155](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [Primary panel:37–54](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L37) | **Documented components and panel windows.** The hard compression flag, prior-bar ATR and volume references, RMS combination, percentage ROC, candle-body vote, equal mean, WMA and EMA smoothing, momentum test and volume gate are a **scored reading** (rounds 2 and 3; the first candidate used a bounded reciprocal, preceding maximum, normalized ROC and close displacement). |
| Range ratio, ROC, OBV against its SMA, equal contributions | [March post:100–107](../../../content/strategy-descriptions/2026-03-27-automated-trading-strategy-108-detecting/index.md#L100) · [Open Strategy108.cs:445–547](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L445) | **Open-source precedent.** The published four-gate engine and its dip scalp are a different release. |
| Bars required and regime | [Primary panel:69–88](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L69) · [Open Strategy108.cs:233–248](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L233) · Coordinate diagnostics (`replica/Strategy112/analysis/coordinates.txt`, regenerable, not committed) | **Panel** 20 and 500. **Scored** warm-up is 20 plus the longest coordinate window. The fully ready contrarian SMA is compatible with 72/72 immediate predecessor bars, counting the six bars before regime readiness. |
| Limit anchors and time in market | [March post:109–117](../../../content/strategy-descriptions/2026-03-27-automated-trading-strategy-108-detecting/index.md#L109) · [Open Strategy108.cs:360–411](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L360) · [Primary panel:55–69](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L55) | **Panel and measured.** 72/72 prices match the preceding close with the corresponding offset. The fills support next-bar quotes. The export contains no record of unfilled orders. |
| Protective orders and exit names | [Primary panel:57–69](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L57) · [Primary trades:1–72](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/trades.csv#L1) | **Panel and measured.** Native stops and targets are fill-relative. Trade labels are `PolarLong`, `PolarShort`, `Stop loss`, `Profit target`, and `Exit on session close`. |
| Post-loss cooldown and daily limit | [April post:125–131](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L125) · [Primary panel:66–72](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L66) · Execution ledger (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed) | **Scored** 10 bars before the next submission. **Panel** 100 daily entries, counted on calendar date as in the open predecessor. This cap never binds at the recorded defaults. |
| Time-based breakeven | [Primary panel:63–65](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L63) · [Open Strategy108.cs:318–339](../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L318) | Default 0 keeps the control disabled. A positive value uses the predecessor's losing-position market exit `BEExit`. |
| Max duration and optional modes | [Primary panel:47–54](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L47) · [Primary panel:63–68](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L63) · Execution ledger (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed) | Properties are exposed. The selected reading leaves the 240-minute duration inactive. Adaptive, rotation, error correction and MFE-breakeven behavior is unspecified at the recorded disabled defaults. The cancellation fields are present while managed quotes use the one-bar reading. |
| Session-close state | [Primary trades:72](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/trades.csv#L72) · [Secondary trades:96](../../../../ats-strategies-backtests/2026-11-17/runs/key_Strategy_112_LIC_108v2_key/trades.csv#L96) · State comparison (`replica/Strategy112/analysis/replay.txt`, regenerable, not committed) | **Measured terminal pattern.** The independent latches after a historical session-close fill. Real-time entries continue using the normal managed position state. |

## Behaviour notes

- Warm-up uses full-length lookbacks for entry eligibility and causal partial-history indicators at startup. The regime filter comes online independently at bar index 500.
- A bar that merely touches a limit does not fill it in the local standard-resolution model. Stops can fill on the entry bar. Stop slippage in the local model is bounded by the bar low for a long and high for a short. NinjaTrader implements the historical fills in the C# class.
- The session filter defaults to off. When enabled, the independent uses the platform clock, includes the start hour and excludes the end hour. An end earlier than the start wraps through midnight.
- A zero limit offset uses the predecessor's market-entry fallback. The measured entries all use nonzero offsets and the recorded one-contract defaults.
- The first true session-close exit ends historical entry eligibility, without a date or a trade-count cutoff. The keyed engine's internal cause remains unknown.

## Clock and Analyzer setup

Install the single `Strategy112Indep.cs` file under `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in NinjaScript Editor. Both Analyzer recipes in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy112/RESULT.json) use US Central, Last, instrument trading hours, break at EOD (the audit's `IsStableSession` flag), no commissions and order quantity set by the strategy. The C# defaults set OnBarClose, Standard order-fill resolution, no limit fill on touch, two ticks of slippage, 20 required bars, (256)-bar maximum lookback, GTC, one entry per side with AllEntries, and exit on session close. Analyzer dates and periods belong to the Analyzer input, while strategy property defaults are declared in the source.

| Replay | Instrument | Bars | Analyzer dates |
|---|---|---|---|
| Primary | NQ DEC26 | Second 90 | 08/13/2026 to 11/13/2026 |
| Secondary | NQ 12-26 | Minute 2 | 11/01/2025 to 11/13/2026 |

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| Warm-up and regime | Qualifying coordinates at bars 119, 120 and 500 | Start entry eligibility at 120. Apply the SMA comparison at 500. |
| Long limit | Submission close 100.00, next low 97.00 then a separate test at 96.75 | Price 97.00, touch alone leaves it unfilled, penetration fills it. |
| Short limit | Submission close 100.00, next high 101.50 then a separate test at 101.75 | Price 101.50, touch alone leaves it unfilled, penetration fills it. |
| Native bracket | Long fill 100.00 and enough bar range for full stop slippage | Stop level 93.75, stop fill 93.25, or target 182.50 if it fills first. |
| Same-bar and clipped stop | Primary rows 1 and 9 | Row 1 stops on its fill bar. Row 9 exits at 30525.00 as stop slippage is limited by the bar high. |
| Cooldown | Losing exit on bar 100 | Earliest new order is submitted on bar 110 and can fill on 111. |
| Historical session close | Open position survives to the platform closing exit | Native exit carries its standard name. Later historical bars continue indicator updates with entry eligibility latched off. |

The execution boundary cases and complete signal-formula transcription were checked locally. Verification output (`replica/Strategy112/analysis/verify.txt`, regenerable, not committed)

## Local verification (before the native runs)
The actual NinjaTrader bar dump contains 61,479 bars. An independently written transcription of the C# formula agrees with the research replay on all 61,479 signal decisions. All 39 source property defaults match both audit panels. The local replay recovers 39/72 keyed trades, for 54.17% recall and 44.32% precision. The replay yields −$7,225 versus −$2,110 in the keyed export. Native compilation and the two Strategy Analyzer replays are pending. Verification output (`replica/Strategy112/analysis/verify.txt`, regenerable, not committed) · Reproducible scores (`replica/Strategy112/analysis/replay.txt`, regenerable, not committed)

## Round 2 revision (2026-11-24)

Natively the first candidate shared 39 of the 72 keyed trades on the 90-second run (88 trades) and 46 of the 96 on the 2-minute run. A second pass started from the keyed build's first order and scored 11,756 replays of fixed readings of the post's magnitude and direction coordinates over four passes. The winner was chosen from that many, so its gain is weak evidence about the keyed rule. It changed:

- M=hard compression, prior-window ATR and volume excess (RMS) / WMA / rising smooth magnitude; D=ROC % + OBV sign + body vote / EMA; warm-up=120; smoothing=coordinates; joint crossing=False
- Added two-minute session-aligned reconstruction, validated against the native candidate.
- Refined the Python fill price for a fully marketable limit by bounding it to the fill bar range.

NinjaTrader ran this revision on 2026-11-24: 81 trades sharing 44 of the 72 keyed trades on Second 90, and 88 sharing 55 of the 96 on Minute 2. Evidence and every reading scored: [FINDINGS_R2.md](FINDINGS_R2.md). 

## Round 3 revision (2026-11-25)

A third pass (2026-11-25), with NinjaTrader's own 2-minute bars exported for the purpose, cross-walked the panel's 39 strategy properties to the April post and the March Strategy 108 source (several, such as the adaptive, rotation and error-correction settings, are off at the recorded defaults and their mechanics are unspecified) and scored 1,574 more fixed readings, on top of round 2's 11,756, so its gain is weaker evidence still. It changed:

- Accept positive energy momentum when either raw RMS magnitude or its WMA rises. Keep the WMA level threshold and the existing direction and volume gates.
- Score conditional and free-running entry fidelity using both native bar dumps. All 99 executions previously shared by Round 2 and the oracles are retained in the local replay.
- Include exit-bar extremes in the local session-close excursion calculation, reproducing both Round 2 native exports byte for byte.

The class file in this folder is now this round's revision, and the *Native verification* table below measures it (the round-2 class's are under *Round 2 revision* above). Evidence and every reading scored: [FINDINGS_R3.md](FINDINGS_R3.md).

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-25)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **0 of 2 runs match the keyed build**: 0 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy112Indep` | `doc_Strategy_112_LIC_108v2` | NQ 12-26 | Second 90 | 08/13/2026–11/13/2026 | 87 vs 72 keyed | −$2,730 vs −$2,110 keyed | differs: 87 vs 72 trades, recall 68.06%, precision 56.32% |
| `Strategy112Indep` | `key_Strategy_112_LIC_108v2_key` | NQ 12-26 | Minute 2 | 11/01/2025–11/13/2026 | 96 vs 96 keyed | +$15 vs +$430 keyed | differs: 96 vs 96 trades, recall 60.42%, precision 60.42% |

The independent's exports are regenerable from the class and these settings; they are not committed.
