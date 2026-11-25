# Strategy112Indep

> **Research record: a partial reproduction, not a clone.** This class does not reproduce the keyed build's trades (see *Native verification* below). It is kept here, beside its findings, as evidence of how far the published material and the build's parameter panel reach. It is not a key-free replacement for the licensed edition and is not on the deployment list.

Independent NinjaScript for the April 2026 **Strategy 112 (108v2)** release, whose Analyzer display name is `Strategy 112 LIC (108v2)`. The April post describes the shape of the signal. The March Strategy 108 open source supplies definitions and managed-order precedents. The independent uses standard NT8 indicators and the audit panel's 39 defaults. Its signal arithmetic is an approximation. [April post:146–155](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [Catalog:24–30](../../../strategies/strategy-112.md#L24)

**Partial.** The first candidate's local model predicted 32 of 71 successive entries and 72 of 72 exits on the keyed entries, and its full-window replay produced 88 trades matching 39 of the 72 keyed trades, including MAE and MFE before comparing export row numbers. The round-2 revision produces 81 trades matching 44 (see *Native verification*). [FINDINGS.md](FINDINGS.md)

## The rule

> **Round 2 changed this rule (2026-11-24).** The class implements the revision listed under *Round 2 revision* below; where this section or the test cases below differ from that list, the list and the code are current.

At every bar close, update the following series from the first loaded bar. The expressions show the panel defaults.

```text
rangeRatio  = (High - Low) / SMA(High - Low, 50)
compression = min(1, 0.4 / rangeRatio)
coil        = maximum compression over the preceding 5 bars, excluding this bar
relativeAtr = ATR(14) / SMA(ATR(14), 50)
relativeVol = Volume / SMA(Volume, 20)
magnitude   = EMA(coil × relativeAtr × max(0, relativeVol - 1), 5)

roc         = clip((Close - Close[20]) / (ATR(14) × sqrt(20)), -1, 1)
flow        = sign(OBV - SMA(OBV, 100))
structure   = (Close - Close[4]) / (highest High - lowest Low over the last 5 bars)
direction   = SMA((roc + flow + structure) / 3, 5)
```

From bar index 120, enter if flat, the entry state is eligible, relative volume exceeds 1, magnitude exceeds 0.3 and the absolute direction exceeds 0.2. Direction sign determines the side. From bar index 500, longs require the close below SMA(500) and shorts require the close above it with the default regime settings. A loss at bar (X) permits the next submission at (X+10). A buy limit is 12 ticks below the submission bar's close and a sell limit is 6 ticks above it. The strategy uses one-bar managed quotes and can quote again on a fresh qualifying bar.

Set a fill-relative stop at 25 ticks for a long or 50 for a short, and a 330-tick target for either side. NinjaTrader handles stop, target and session-close fills. The chosen historical state reading ends entry eligibility after the first platform session-close exit. Signal score ledger (`replica/Strategy112/analysis/entry_scores.csv`, regenerable, not committed) · Exit replay (`replica/Strategy112/analysis/execution.txt`, regenerable, not committed)

## What is documented, what comes from the panel, and what was measured

| Element | Evidence | Application |
|---|---|---|
| NQ 90-second setup, cooldown and regime windows | [April post:169–187](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L169) · [Primary panel:69–95](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L69) | **Documented and panel.** Central, 90 seconds for the primary audit, 10-bar cooldown, 500-bar regime. The secondary audit uses two minutes. |
| Magnitude, direction and positive momentum | [April post:146–155](../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L146) · [Primary panel:37–54](../../../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy_112_LIC_108v2/meta.json#L37) | **Documented components and panel windows.** The bounded reciprocal, preceding maximum, normalized ROC, close displacement, equal mean, choice of smoothing and volume gate are a **scored reading**. |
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

Install the single `Strategy112Indep.cs` file under `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in NinjaScript Editor. Both Analyzer recipes in RESULT.json (see *Native verification*) use US Central, Last, instrument trading hours, break at EOD (the audit's `IsStableSession` flag), no commissions and order quantity set by the strategy. The C# defaults set OnBarClose, Standard order-fill resolution, no limit fill on touch, two ticks of slippage, 20 required bars, (256)-bar maximum lookback, GTC, one entry per side with AllEntries, and exit on session close. Analyzer dates and periods belong to the Analyzer input, while strategy property defaults are declared in the source.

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

Evidence and every reading scored: [FINDINGS_R2.md](FINDINGS_R2.md). The *Native verification* table below is for the revised class.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **0 of 2 runs match the keyed build**: 0 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy112Indep` | `doc_Strategy_112_LIC_108v2` | NQ 12-26 | Second 90 | 08/13/2026–11/13/2026 | 81 vs 72 keyed | −$5,545 vs −$2,110 keyed | differs: 81 vs 72 trades, recall 61.11%, precision 54.32% |
| `Strategy112Indep` | `key_Strategy_112_LIC_108v2_key` | NQ 12-26 | Minute 2 | 11/01/2025–11/13/2026 | 88 vs 96 keyed | +$1,220 vs +$430 keyed | differs: 88 vs 96 trades, recall 57.29%, precision 62.50% |

The independent's exports are regenerable from the class and these settings; they are not committed.
