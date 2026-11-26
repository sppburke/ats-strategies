# AuctionTranslatorIndep and AuctionTranslatorV2Indep

> **Status (2026-11-26): exact on the keyed indicators' own CSV log, verified in NinjaTrader 8.1.9.1.** All 17 independent CSV captures are byte-identical to the corresponding keyed indicator's own CSV log, written on the same NQ Order Flow Volumetric data with the same parameters. The captures cover 51,373 data rows and 27 columns. On-chart display, tags, alerts, real-time behaviour and settings outside the captures are outside this comparison. [Native comparison ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_atind.json)

## Setup

Install both indicators together in `Documents\NinjaTrader 8\bin\Custom\Indicators\` and compile in the NinjaScript Editor. V2 uses the base class in the v1 file. The v1 file ends with NinjaTrader's standard generated-code block, which supplies the factory methods other NinjaScript uses to create both indicators. These are the files NinjaTrader compiled for the comparison below. [AuctionTranslatorIndep.cs](AuctionTranslatorIndep.cs) · [AuctionTranslatorV2Indep.cs](AuctionTranslatorV2Indep.cs)

Use NQ 12-26 Order Flow Volumetric bars, BidAsk delta, one tick per level, trading hours `<Use instrument settings>` and US Central platform time. Order Flow Volumetric requires NinjaTrader's Order Flow+. Every capture ran with Tick Replay off and `IsStableSession` on. The captures use a Minute 5 base and one v1 Tick 1000 probe. Match the loaded session boundary because the score and setup cooldown accumulate from early bars. The October Minute 5 data first closes on September 30, 2026 at 17:05. The November Minute 5 data first closes on November 1 at 17:05, and its Tick 1000 data first closes at 17:01:06.748. [November baseline capture specs](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap.json) · [Probe capture specs](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap2.json) · [Round 2 timing findings](replica/AuctionTranslator/FINDINGS.md#timing-and-look-ahead)

Set `LogToCsv = true` and use a separate writable `LogFilePath` for each instance. A blank path uses `<class name>.csv` in NinjaTrader's user-data directory. The first eligible row opens the file and overwrites any existing file at that path. The independent logger writes every eligible row and uses `LogIntervalSeconds` to flush the writer by elapsed wall-clock time. It closes the file when the indicator terminates. [Writer code](AuctionTranslatorIndep.cs#L324)

### Parameter panel

| Setting | Independent default |
|---|---|
| `Window`, `SignalThresholdPct` | `10`, `80` |
| `ImbalanceRatio`, `StackMin` | `3`, `3` |
| `VerboseMode`, `ShowBarTags`, `EnableAlerts` | `true`, `true`, `true` |
| `LogToCsv`, `LogFilePath`, `LogIntervalSeconds` | `false`, blank, `5` |
| `ShowChangepoints`, `SwingBars` | `true`, `5` |
| `ShowWinners`, `ShowSetups` | `true`, `true` |
| `SetupLookback`, `LeadBars`, `ProfileBars` | `5`, `3`, `20` |
| `StepDelta`, `StepTicks` | `300`, `6` |
| `ArgDecay`, `ArgScale` | `0.6`, `1.5` |
| `ShowCluesKey` (v2 only) | `true` |

Both classes set `Calculate.OnEachTick`. Every capture set `EnableAlerts = false`, `LogToCsv = true`, `LogIntervalSeconds = 5` and an explicit `LogFilePath`. The table under *Native verification* lists changes from that capture baseline. [Shared defaults](AuctionTranslatorIndep.cs#L40) · [V2 defaults](AuctionTranslatorV2Indep.cs#L11) · [Baseline capture specs](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap.json)

## The logged row

Index loaded bars from zero. The first primary callback for bar `i + 1` processes bar `i` once. The row uses bar `i`'s footprint and close timestamp and bar `i + 1`'s index. The first logged index is `Window + 3`. Argument and setup state start updating with completed bar index 2, during warm-up. The score represents the argument through bar `i − 1` and the outcome grades it with the move to bar `i`. That move is already known at the timestamp printed in the row, so the outcome looks one completed bar ahead of the score. The last loaded bar only supplies the callback for the row before it and gets no row of its own: in the November Minute 5 capture the last row is stamped 15:50 and the last loaded bar closes at 15:55. [Timing findings](replica/AuctionTranslator/FINDINGS.md#timing-and-look-ahead) · [Callback code](AuctionTranslatorIndep.cs#L86)

| CSV columns, in order | Meaning |
|---|---|
| `time`, `barIdx` | Bar `i`'s Central close time to whole seconds and the following bar's zero-based callback index. |
| `score` | `100 × tanh(argument / ArgScale)` using the argument before bar `i`'s vote, or zero when `ArgScale` is not positive. Start the argument at zero. After the score, update it to `ArgDecay × argument + vote`. `B/b` votes +1, `S/s` votes −1, and `^` and empty vote zero. The argument carries across sessions. |
| `outcomeDir`, `outcomeTicks` | Sign and signed tick count of the change from the previous close to bar `i`'s close. |
| `rangeTicks` | Bar high minus low in ticks. |
| `barDelta`, `cumDelta`, `buyVol`, `sellVol` | NinjaTrader's bar delta, cumulative delta, total buying volume and total selling volume. Cumulative delta follows NinjaTrader's session handling. |
| `deltaPct`, `closeLoc` | Signed `barDelta / Volume` as a fraction and `(close − low) / (high − low)`. Use zero for zero volume and 0.5 for zero range, respectively. |
| `poc` | The platform's price of maximum total volume on the bar. |
| `stackBuy`, `stackSell` | Compare each ask to the bid one tick below it, with both volumes positive. A buy imbalance has ask at least `ImbalanceRatio × bid`. A sell imbalance has bid at least `ImbalanceRatio × ask`. A contiguous run of length `L` contributes `max(0, L − StackMin + 1)` on its side. Both counts are computed only at one tick per level and are zero otherwise. |
| `absorb` | −1 when positive delta share reaches the pressure floor and the close location is at or below 0.40. +1 when negative delta share reaches the floor in magnitude and the close location is at or above 0.60. Otherwise zero. The floor is 0.30 in v1 and 0.10 in v2. Only two captured v1 bars have nonzero absorption, so several v1 floors tie; 0.30 with the inclusive symmetric cutoff shared with v2 is the selected reading. |
| `diverge` | Sign of bar delta when it strictly opposes the close-to-close move, otherwise zero. |
| `vwapDist` | Use the `ProfileBars` completed bars preceding `i`, ending with `i − 1`. For each bar use typical price `(high + low + close) / 3`. Subtract the volume-weighted mean of those prices from bar `i`'s close, then divide by their equally weighted population standard deviation. The field is zero before `i = ProfileBars + 1`, when the profile is disabled or when the division is undefined. |
| `valuePos` | Over the same prior window, sum bid plus ask at each price. Rank prices by descending volume. Break ties in first-seen order, visiting bars newest first and each ladder low to high. Select prices until their volume reaches at least 70% of the total. Use the lowest and highest selected prices as bounds. Output −1 below the lower bound, +1 above the upper bound or zero at either bound or inside. Warm-up, an empty profile, `ProfileBars = 0` or a level size other than one tick also gives zero. A price enters the first-seen order only when its bid plus ask volume is positive. The 70% target uses a mathematical ceiling and zero-volume levels are skipped; the captures tie between these and some equivalent conventions. |
| `deltaSh`, `deltaSl` | NinjaTrader's delta since the bar's high and delta since its low. |
| `barString` | Let `x` be the signed open-to-close body in ticks and `d` be bar delta. Use an empty string when `abs(x) < StepTicks` and `abs(d) < StepDelta`. Otherwise use `^` when body and delta oppose and `abs(d) >= 0.6 × StepDelta`. For the remaining bars use the sign of delta when `abs(d) >= StepDelta / 2`, or the sign of the body otherwise. Positive gives `B/b` and negative gives `S/s`. Uppercase requires `abs(x) >= 2 × StepTicks` or `abs(d) >= 2 × StepDelta`. A zero direction gives an empty string. |
| `archetype` | `DRIVE UP` for `B/b`, `DRIVE DOWN` for `S/s`, `BALANCE` for `^`, or `—` for an empty letter. |
| `setup` | `TOP` requires a high strictly above the prior `SetupLookback` highs and either nonpositive delta or bearish absorption. `BTM` requires a low strictly below the prior `SetupLookback` lows and either nonnegative delta or bullish absorption. While fewer than `SetupLookback` bars after loaded bar zero precede bar `i`, the comparison uses only those bars; loaded bar zero never counts. Each side can emit again only more than `SetupLookback` bars after its previous emission. `TOP` takes priority if both qualify on one bar. Otherwise the cell is empty. |
| `high`, `low`, `close` | Bar `i`'s native high, low and close prices. |

The CSV uses invariant-culture UTF-8 without a BOM, comma separators, and a CRLF after the header and every row. `time` uses `yyyy-MM-dd HH:mm:ss`. The score, tick quantities and prices have two decimal places, `deltaPct` has four, and `closeLoc` and `vwapDist` have three. [Column findings and byte format](replica/AuctionTranslator/FINDINGS.md#column-computations) · [CSV row code](AuctionTranslatorIndep.cs#L144)

## Sources

| Element | Evidence |
|---|---|
| Volumetric chart and released display | The posts describe the order-flow panel and on-bar events. [June v1 post](../content/strategy-descriptions/2026-06-26-the-auction-translator-reading-order/index.md#L85) · [August v2 post](../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/index.md#L91) |
| Bar series, dates and parameter probes | The capture queues specify NQ series, dates and the parameters passed to each keyed instance. [Baseline queue](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap.json) · [Probe queue](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap2.json) |
| Column definitions and tested alternatives | Round 2 measured the 27-column log against NinjaTrader's bar dumps. [Round 2 findings](replica/AuctionTranslator/FINDINGS.md) · [Per-column replay results](../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/RESULT.json) |
| Native CSV parity | The ledger records each paired capture and SHA-256 prefix. [Native results](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_atind.json) |

## Behaviour notes

- In the shared October and November Minute 5 captures, only `absorb` and `setup` differ between versions. V2's lower pressure floor changes 114 absorption cells and 37 setup cells in October and 74 absorption cells and 16 setup cells in November. An earlier v2 setup can suppress a later one through the same-side cooldown. `ShowCluesKey` controls the independent v2 chart legend. [Version findings](replica/AuctionTranslator/FINDINGS.md#version-and-parameter-effects) · [V2 chart code](AuctionTranslatorV2Indep.cs#L18)
- `SignalThresholdPct`, `SwingBars`, `LeadBars`, `ShowChangepoints` and `ShowWinners` are on the panel to match the keyed one, but the independent class uses none of them: it computes nothing from them and draws no changepoint or winner markers. On the keyed side, single probes of the first three left the log unchanged: The keyed v1 probes at 60, 3 and 1, respectively, each match the November v1 baseline byte for byte. `VerboseMode`, `ShowBarTags`, `EnableAlerts`, `ShowChangepoints`, `ShowWinners`, `ShowSetups` and v2's `ShowCluesKey` leave the independent CSV calculations and row selection unchanged. `ShowSetups` gates the independent drawing and alerts while the `setup` cell continues to be computed. [Parameter findings](replica/AuctionTranslator/FINDINGS.md#version-and-parameter-effects) · [Callback and display code](AuctionTranslatorIndep.cs#L135)
- `Window` moves the first logged row. `LogFilePath` changes the destination. `LogIntervalSeconds` changes independent writer flushing. The Tick 1000 capture includes 66 adjacent timestamps less than five seconds apart with the interval set to 5. The keyed writer's actual flush schedule remains unverified. [Logging findings](replica/AuctionTranslator/FINDINGS.md#version-and-parameter-effects)

## Test cases

| Test | Setup | Expected outcome |
|---|---|---|
| Callback and warm-up | November Minute 5 v1, `Window = 10`. | First row is 2026-11-01 18:05 at `barIdx = 13`, with `score = 27.02` and `outcomeTicks = 150.00`. The last row is 2026-11-13 15:50 at `barIdx = 2758`. [Keyed v1 CSV](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/at_v1_keyed.csv) |
| Extended warm-up | Same series, `Window = 20`. | First row is 2026-11-01 18:55 at `barIdx = 23`. The 2,736 retained rows equal the overlapping baseline rows. [Window probe CSV](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/at_v1_w20.csv) · [Probe findings](replica/AuctionTranslator/FINDINGS.md#version-and-parameter-effects) |
| Stack count | Four consecutive qualifying buy diagonals with `StackMin = 3`. | The run contributes two to `stackBuy`. A zero-volume side breaks the run. [Stack code](AuctionTranslatorIndep.cs#L199) |
| Version pressure floor | November Minute 5, 2026-11-03 05:25. Delta share is −0.1385 and close location is 0.760 in the log. | V1 has `absorb = 0` and an empty `setup`. V2 has `absorb = 1` and `BTM`. [Keyed v1 CSV](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/at_v1_keyed.csv) · [Keyed v2 CSV](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/at_v2_keyed.csv) |
| Profile boundary | Close equals one of the selected value-area bounds. | `valuePos = 0`. A close beyond the upper or lower bound gives +1 or −1, respectively. [Value-area code](AuctionTranslatorIndep.cs#L253) |

## Replication history

1. **Round 1.** The first draft compared archived v2 video frames with Volumetric bar dumps. It matched 36 sampled panel displacement values and all nine sampled `VOL AHEAD` decisions. The released CSV format and controls still needed a capture. [FINDINGS_R1.md](replica/AuctionTranslator/FINDINGS_R1.md) · [Fixed readings](replica/AuctionTranslator/analysis_r1/READINGS.md)
2. **Round 2.** The keyed CSV captures replaced the draft diagnostic format as the verification target. The local replay recovered the timing, recurrence, footprint fields and version-specific absorption and setup cells. It regenerated all 17 keyed CSVs byte for byte. The native comparisons below confirm the two C# loggers. [FINDINGS.md](replica/AuctionTranslator/FINDINGS.md) · [Round 2 replay results](../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_AT/RESULT.json)

## Native verification (NinjaTrader 8.1.9.1, 2026-11-26)

The baseline is the corresponding v1 or v2 Minute 5 capture from November 2–13, 2026 with the logging settings above. The October captures use October 1–14, 2026. The Tick 1000 capture uses the November dates. All row counts exclude the header. [Capture specifications](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap.json) · [Probe specifications](../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/queue_atcap2.json) · [Native comparison ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_atind.json)

| Capture | Keyed log | Settings changed | Rows | Result |
|---|---|---|---:|---|
| `v1_1102` | `at_v1_keyed.csv` | November baseline | 2,746 | `e664cfacb6d6…` identical |
| `v2_1102` | `at_v2_keyed.csv` | November baseline | 2,746 | `0016031d6de0…` identical |
| `v1_w20` | `at_v1_w20.csv` | `Window = 20` | 2,736 | `d36c7449acf5…` identical |
| `v1_sig60` | `at_v1_sig60.csv` | `SignalThresholdPct = 60` | 2,746 | `e664cfacb6d6…` identical |
| `v1_imb2` | `at_v1_imb2.csv` | `ImbalanceRatio = 2` | 2,746 | `fa20c29a3ff0…` identical |
| `v1_stack2` | `at_v1_stack2.csv` | `StackMin = 2` | 2,746 | `0db68000e8e8…` identical |
| `v1_swing3` | `at_v1_swing3.csv` | `SwingBars = 3` | 2,746 | `e664cfacb6d6…` identical |
| `v1_setup10` | `at_v1_setup10.csv` | `SetupLookback = 10` | 2,746 | `3d4b836249a4…` identical |
| `v1_lead1` | `at_v1_lead1.csv` | `LeadBars = 1` | 2,746 | `e664cfacb6d6…` identical |
| `v1_prof50` | `at_v1_prof50.csv` | `ProfileBars = 50` | 2,746 | `d5d5f0b25528…` identical |
| `v1_step150` | `at_v1_step150.csv` | `StepDelta = 150` | 2,746 | `078a9e7b479d…` identical |
| `v1_stept3` | `at_v1_stept3.csv` | `StepTicks = 3` | 2,746 | `92c881e8915f…` identical |
| `v1_decay09` | `at_v1_decay09.csv` | `ArgDecay = 0.9` | 2,746 | `126515ace209…` identical |
| `v1_scale1` | `at_v1_scale1.csv` | `ArgScale = 1` | 2,746 | `cbe023d6c2fe…` identical |
| `v1_oct` | `at_v1_oct.csv` | 10/01/2026–10/14/2026 | 2,746 | `0a7204f4b91f…` identical |
| `v2_oct` | `at_v2_oct.csv` | 10/01/2026–10/14/2026 | 2,746 | `6b95be94557f…` identical |
| `v1_t1000` | `at_v1_t1000.csv` | Tick 1000 base | 7,447 | `f3cf1721908a…` identical |
