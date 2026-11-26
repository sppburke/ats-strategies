# Auction Translator v1 and v2

> **Superseded.** Round 1 worked from the posts, the sources' factory inputs and video frames, before the keyed CSV logs were captured. Round 2 ([FINDINGS.md](FINDINGS.md)) replaced its draft classes with the ones in `independent-strategies/`; links to the classes below lead to those.

**Round 1 verdict is spec-draft.** The v2 video and the Volumetric dump agree on all 36 sampled panel displacements, including all 16 held-out values, and on all nine `VOL AHEAD` decisions. The two independent indicators and Python reference implement those measurements and provide draft readings for the event and state rules. The compiled defaults, keyed CSV contract, and keyed event fidelity still need a native capture.

## Source evidence

- The [v1 post](../../../content/strategy-descriptions/2026-06-26-the-auction-translator-reading-order/index.md#L85) specifies an Order Flow Volumetric chart, with a five-minute example, and a top-left panel updated every bar. It shows TRADE IDEA, STATE, CONTEXT, ACCEPT, STORY, EVIDENCE, MEANING, and WATCH, alongside on-bar labels and a bottom-left legend. The numbered examples, boxes around groups of bars, and caution flag in the teaching chart are the author's annotations. The panel's TRADE IDEA line is indicator output. Its screenshot shows a 50-/20-/5-bar vocabulary, but the v1 lookback arithmetic was unscored. [V1 chart](../../../content/strategy-descriptions/2026-06-26-the-auction-translator-reading-order/images/285e12b5-e5b8-4f0e-9d71-c4649be43228_1632x964.png)
- The [v2 post](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/index.md#L91) describes seven weeks of loop data instead of one, with some labels given less weight or removed. It describes a TRADE IDEA downgrade when the larger and near-term auctions disagree, and names the states Topping, Bottoming, Imbalance UP/DOWN, Two-way, and Balanced. The demo distinguishes a 50-versus-20-bar transition from a strong larger auction with near-term two-way action. STATE, CONTEXT and ACCEPT can disagree. Even a Balanced state can display ACCEPTED markup or markdown.
- The v2 chart labels structural events in bold with boxes, context in plain text, and narration in small, faded text. Green favors buyers and red favors sellers. Tag fractions such as `17/26 (30d)` are right calls out of calls over the trailing 30 days. The video shows examples such as `43/69 (30d)` on selling absorption; the denominator, success test, and whether counts come from bundled research, a local runtime history, or both are open. The selector behind `showWinners` is also open. [V2 event glossary](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/images/eb78f228-54b2-4c49-b4b0-bb3d5aefa0c2_1162x1774.png) · [V2 video](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/media/auctiontranslator-v2-chart-659am-to-11am.mp4)
- `NEXT` is described as learned next-token frequencies tested on unseen days, with about 3.5 percentage points of calibration error. The example `reject↑ 32% · accept↑ 27% · inside 12%` is one forecast. The token definition, conditioning, sample selection, table, and activation gate are open. The line is absent in the sampled video panels. The post's proposed v3 changes to intrabar letters do not establish v1/v2 release behavior. [V2 panel description](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/index.md#L103) · [V2 development notes](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/index.md#L137)
- `VOL AHEAD` uses the latest completed NQ five-minute bar's absolute delta, inclusive at 156 contracts in the released post's pictured panel. The roughly 65% larger next-bar range describes the author's June 15–July 11 sample. The orange `THRUST` tag describes a move of at least 62 NQ points in either direction within 30 minutes. The 94% give-back statistic refers to the author's sample. The thrust price anchor, trigger timing, debounce, and give-back grading are open. The playback shows a separate forming-bar delta annotation while the sampled panel continues reading completed bars. [V2 panel screenshot](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/images/0aa3f76e-2ac0-4505-aad0-6cce0d5d256a_2192x500.png) · [V2 event glossary](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/images/eb78f228-54b2-4c49-b4b0-bb3d5aefa0c2_1162x1774.png)
- The earlier box audit observed both legends followed by the request for a Volumetric series. The offline archive search used BM25 in both Strategy Descriptions and ATS Research and checked literal mentions in the posts. The July 3 mention explains the author's daytime manual use. No additional release algorithm, open implementation of either Auction Translator, or sample log schema turned up in the checked material. [Audit](../../../../ats-strategies-backtests/2026-11-17/REPRODUCTION.md#L422) · [July 3 note](../../../content/ats-research/2026-07-03-intermittent-alpha-how-i-actually/index.md#L82)

### Events, inputs and open rules

| Event or output | Published mechanic and Volumetric input | Draft behavior and remaining question |
|---|---|---|
| Context and story | Context compares longer and recent price moves. STORY strings recent clues together. In v2, latest close minus close at lags 49 and 19 reproduces the 50- and 20-bar tick figures. The fast price and single-bar POC figures both use lag 5. | The independent files use that arithmetic for both versions. Draft direction is the sign of displacement. The video labels some nonzero displacements flat, so the direction filter, state votes and clue-selection order are still open. |
| Value migration and ACCEPT | Price and POC moving together are evidence of accepted markup/markdown. Value tags show the migration direction and may print a price. The draft logs the native per-bar POC separately from any rolling profile. | Agreement of nonzero price and POC signs gives 8/9 sampled ACCEPT decisions. The additional two-sided gate, acceptance-versus-rejection tiers, value tag price and thresholds are open. |
| Absorption, countertrend absorption, weak rally/drop | A bar can rise with net selling or fall with net buying. Against larger context, absorption may read as a countertrend bounce/dip. The v1 chart also describes price action weakly backed by flow. | Draft absorption compares candle body direction with signed delta, with an optional percentage gate on abs(delta)/bar volume. The exact displacement anchor, amplitude gate and weak-rally/drop criteria are open. Two tested formulas fail to explain the screenshot's separate buy-side pressure percentages. |
| Possible iceberg and absorption retest | Heavy aggressive flow hitting a level without clearing it is a clue to resting size. A later return to a prior absorption level is a decision point. | Draft retest uses first revisit of the latest absorption bar's POC per side. Refill confirmation, quantity, qualifying price, retest tolerance and expiry are open. Bar and ladder totals alone cannot show the sequence of replenishment. |
| Buyers/sellers stacking and absorbed/deep stacks | Aggressor imbalances stack on adjacent price levels. V2 evidence ties direction to the net bar flow and shows both deep and absorbed stacks. | Draft compares ask at the upper price with bid one tick lower, requires both positive, and tests the configured ratio and consecutive minimum. The real comparison, treatment of empty levels, volume floors, deep multiplier, and priority are open. |
| Exhaustion and unfinished auction | Buyers or sellers run out of pressure at an extreme. An unfinished auction has bid and ask volume at the extreme. | Draft exhaustion uses zero same-side extreme volume at a probed high or low followed by a close off the extreme. Draft unfinished auction checks positive bid and ask at that price. The keyed gates and tie/zero rules are open. |
| Failed auction, stops run, traps | A probe beyond a level finds no acceptance. The posts describe a high/low sweep and rejection and late aggressors reversed. The v2 video's stops-run legend instead mentions fuel in the break's direction. | Draft uses a breach and close back inside the prior pivot or bar, and a next-bar reversal after a directional breakout for traps. An accepted breach and a rejected breach both need capture to resolve the Stops run label. The keyed reference level, timing, trap evidence and suppression rules are open. |
| Changepoints | The v2 legend shows continuation pivots HH/LL, lower-high/higher-low on a turn and TREND FLIP on a structural break. | Draft uses symmetric, strict confirmed swings and compares same-side pivots. The swing strength, lookahead, alternation and flip/confirmation rules are open. Chart tags may be anchored earlier than the bar that made them knowable. |
| Setups and trade idea | V1 describes an aggression → absorption → trapped traders sequence and trade ideas such as fading a sweep or a lower high. V2 can downgrade the trade idea. | The independent logic illustrates an absorption → qualifying pivot → break setup and the v2 downgrade. The real setup list, `setupLookback` / `leadBars` semantics, strength/veto criteria and relationship to the numbered teaching examples are open. |
| Profile | Both posts discuss value as the volume concentration. The wrapper has a profile-bars input. | Draft sums bid+ask by price over the configured number of bars and reports the rolling max, using the lower price on ties. The keyed profile horizon, session scope, value-area logic, tie rules and chart display are open. |
| Alerts | Both wrappers expose an alert toggle. | Draft alerts on the first-priority label per completed realtime bar when enabled. The keyed events, chart versus Analysis/Playback behavior, sound, text and cooldown are open. |
| Raw tape | NT8 exposes OHLC, volume, bid/ask per price, buy/sell, delta, max/min seen delta, cumulative delta, delta since high/low, trades, and maximum-volume price. | Both drafts log these raw quantities. The posts do not establish how the released indicators use max/min, cumulative, delta-since-extreme or trade count. A developing bar label in the video does not establish the shipped callback schedule. |

## Factory inputs and defaults

The generated `AuctionTranslator_LIC` and `AuctionTranslator_V2_LIC` wrappers have identical behavior parameters in the order below, plus the separate credential argument. Both expose overloads for implicit or explicit `ISeries<double>` input. The files contain types, cache comparison and assignments. They expose no `SetDefaults`, series declarations or public plot definitions. The newsletter screenshot title has an unlabeled, differently ordered tuple under `AuctionTranslator`, including `0.6,1.5,true,3,3,5,true,20,5` and later `80,3,300,6,5,true,10`. Its signature order and types cannot establish the keyed defaults. The audit establishes that legends are drawn, but supplies no safe parameter-grid readback. **U** means the actual keyed default is unverified for both versions. Numbers in the draft-default column are source-stated horizons or initialization values that stand for disabled/unconfigured behavior. [V1 generated wrapper](../../../downloads/gdrive/auctiontranslator__1U25XPk0HZ0PwO1MkIFkta4ecDKOA9OUb/src/AuctionTranslator.cs#L36) · [V2 generated wrapper](../../../downloads/gdrive/auctiontranslatorv2__1cZWvgLu8TQ5U0RtE_-n6UOSHnJz-Xc0x/src/AuctionTranslatorV2.cs#L36)

| Factory parameter | Type | Role and limit of evidence | Keyed default | Independent default |
|---|---|---|---|---|
| `window` | int | Lookback by name. Draft assigns it to slow CONTEXT, for which both sample charts show 50 bars. The binding is unverified. | U | 50 |
| `signalThresholdPct` | double | Percent-style signal gate by name. Units, denominator and call sites open. Draft applies a percent floor to absolute delta share for absorption and state. | U | 0, no percent floor |
| `imbalanceRatio` | int | Imbalance comparison multiplier by name. Exact ratio convention and zero handling open. | U | 0, stack scan disabled |
| `stackMin` | int | Minimum consecutive imbalance levels by name and stacking glossary. | U | 0, stack tags disabled |
| `verboseMode` | bool | Verbosity control by name. Draft adds the legend and extended panel lines. | U | true |
| `showBarTags` | bool | On-bar labels. The posts show enabled behavior. | U | true |
| `enableAlerts` | bool | Enables alerts. The trigger is open. | U | false |
| `logToCsv` | bool | Enables CSV logging. The released file semantics are open. | U | false |
| `logIntervalSeconds` | int | Logging interval in seconds. Clock, lower bound and effect on row types open. | U | 0, each completed bar |
| `showChangepoints` | bool | Toggles swing-structure labels in the draft. Whether it also gates calculations is open. | U | false |
| `swingBars` | int | Pivot lookback/confirmation setting by name. Draft treats it as bars on each side. | U | 0, no pivot detection |
| `showWinners` | bool | Exact referent open. V2 shows trailing report cards. The draft displays an unavailable-data line if enabled with verbosity. | U | false |
| `showSetups` | bool | Setup visibility by name. Draft enables draft setup detection as well. | U | false |
| `setupLookback` | int | Setup history horizon by name. Draft limits bars since absorption. | U | 0, setup unconfigured |
| `leadBars` | int | Possible lead, setup or outcome horizon. Exact consumer and time direction open. | U | 0, reserved |
| `profileBars` | int | Possible rolling volume-profile lookback. Draft enables rolling POC. | U | 0, rolling profile disabled |
| `stepDelta` | double | Possible intrabar delta step. Units, sampling and comparator open. | U | 0, reserved |
| `stepTicks` | int | Possible intrabar price step in ticks. Stream and comparator open. | U | 0, reserved |
| `argDecay` | double | Decay by name. Target series and update equation open. | U | 0, reserved |
| `argScale` | double | Scale by name. Target series and update equation open. | U | 0, reserved |

## CSV evidence and independent output

The v1 post says the author is developing with file loops. The v2 post says the research tool records an observation with exact price and time, then grades it a few minutes later against realized price. It refers to observations and grades banked over sessions, frequencies learned from logged tape, and separate capture of large-order data for future work. It supplies no released CSV example. Whether the factory logger emits these research records, intrabar snapshots, a per-bar row, a grading row, or several streams is open. Market Replay in the video establishes Playback rendering. It does not establish file writes on a history-only load, during Playback, or only in a real-time-state callback. Path, header, time basis, sampling clock and buffering are unverified. [V1 post](../../../content/strategy-descriptions/2026-06-26-the-auction-translator-reading-order/index.md#L121) · [V2 research loop](../../../content/strategy-descriptions/2026-08-13-loop-development-tokenizing-market/index.md#L73)

Import [AuctionTranslatorIndep.cs](../../AuctionTranslatorIndep.cs) and [AuctionTranslatorV2Indep.cs](../../AuctionTranslatorV2Indep.cs) together. The v2 class shares the v1 implementation and enables the v2 trade-idea downgrade, thrust and volume warning. The draft uses completed-bar callbacks for history and realtime. With `LogToCsv=true`, it writes one row per admitted completed bar to a unique UTF-8 CSV per instance under the existing absolute directory in `ATS_AUCTION_LOG_DIR` in the NinjaTrader process environment. Set the variable before starting the process. At interval 0 it writes every close. Positive intervals use elapsed chart bar time from the previous emitted row. A backwards timestamp starts a fresh interval. The native schema and independent header can be mapped after capture.

The independent file records version, bar index, local close time to milliseconds, all VolDump bar fields, signed delta percent, four panel displacements, optional rolling POC, longest buy/sell stacks, extreme bid/ask counts, draft state, acceptance, trade idea, volume warning and pipe-delimited event codes. Empty cells represent warm-up or unavailable price-level data. The draft assumes one tick per level for its ladder logic. Other grouping is supported for raw bar measurements, with ladder-derived fields unavailable. The independent drawing uses grouped colored tags and orange thrust text. Box styling, forming-bar narration, iceberg detection, winner statistics, `NEXT` frequencies, and the intrabar argument step builder remain open. The Python reference emits the same diagnostic schema and implements the same configurable close-bar calculations.

```bash
stem=../../_data/bardump/VOL_NQ_Minute5_tpl1_20251121
python3 -B analysis/reference.py "${stem}_bars.csv" --levels "${stem}_levels.csv" \
  --version 2 --period Minute5 --start '2026-08-05 05:55' --end '2026-08-05 09:50'
python3 -B analysis/score_video.py "${stem}_bars.csv"
python3 -B analysis/score_labels.py "${stem}_bars.csv"
```

Use `--version 1` for v1 and the Tick1000 dump stem with `--period Tick1000` for tick bars. Set command flags for any captured behavior inputs exercised by the draft. Analyze from the same first loaded bar even when filtering which rows to print. Byte-level equality between the independent implementations still needs a native NT8 export.

## All scored readings

The 16 uniform and one mixed displacement readings and six label readings below total **23**. The fixed definitions, video timestamps, and held-out selection are recorded in [READINGS.md](analysis_r1/READINGS.md). All times match data rows after the Eastern-to-Central conversion. No trading threshold or level-price offset was fitted. The held-out frames share the same session and recording. The scores cover sampled panel measurements. Broader fidelity of the keyed builds remains open.

| Clock | Latest | Lag | Past price | 50 | 20 | 5 price | 5 POC | Total |
|---|---|---|---|---:|---:|---:|---:|---:|
| CT | closed | N | close | 0 | 0 | 0 | 0 | 0 |
| CT | closed | N | open | 0 | 0 | 0 | 0 | 0 |
| CT | closed | N-1 | close | 0 | 0 | 0 | 0 | 0 |
| CT | closed | N-1 | open | 0 | 0 | 0 | 0 | 0 |
| CT | ceiling | N | close | 0 | 0 | 0 | 0 | 0 |
| CT | ceiling | N | open | 0 | 0 | 0 | 0 | 0 |
| CT | ceiling | N-1 | close | 0 | 0 | 0 | 0 | 0 |
| CT | ceiling | N-1 | open | 0 | 0 | 0 | 0 | 0 |
| ET | closed | N | close | 0 | 0 | 5 | 5 | 10 |
| ET | closed | N | open | 0 | 0 | 0 | 5 | 5 |
| ET | closed | N-1 | close | 5 | 5 | 0 | 0 | 10 |
| ET | closed | N-1 | open | 0 | 0 | 1 | 0 | 1 |
| ET | ceiling | N | close | 0 | 0 | 0 | 0 | 0 |
| ET | ceiling | N | open | 0 | 0 | 0 | 0 | 0 |
| ET | ceiling | N-1 | close | 0 | 0 | 0 | 0 | 0 |
| ET | ceiling | N-1 | open | 0 | 0 | 0 | 0 | 0 |

| Mixed reading | CT bar close | Predicted (50, 20, 5, POC) | Observed |
|---|---|---|---|
| Original | 05:55 | (-398, 110, -4, 11) | (-398, 110, -4, 11) |
| Original | 06:45 | (40, 247, 34, 77) | (40, 247, 34, 77) |
| Original | 08:25 | (320, -118, -19, -13) | (320, -118, -19, -13) |
| Original | 09:25 | (437, 82, -357, -148) | (437, 82, -357, -148) |
| Original | 09:50 | (139, -150, -270, -327) | (139, -150, -270, -327) |
| **Original score** | | **20/20** | |
| Held out | 07:10 | (-71, 151, -42, -121) | (-71, 151, -42, -121) |
| Held out | 08:45 | (684, 586, 539, 330) | (684, 586, 539, 330) |
| Held out | 09:00 | (744, 498, 143, 66) | (744, 498, 143, 66) |
| Held out | 09:45 | (5, -302, -446, -652) | (5, -302, -446, -652) |
| **Held out score** | | **16/16** | |

| Reading | Exact | Predictions in video order |
|---|---:|---|
| VOL AHEAD, Selected close | 9/9 | 0, 0, 0, 0, 1, 1, 1, 1, 1 |
| VOL AHEAD, One earlier close | 7/9 | 0, 0, 0, 0, 0, 1, 0, 1, 1 |
| VOL AHEAD, Ceiling proxy | 6/9 | 0, 1, 0, 1, 0, 1, 1, 1, 1 |
| ACCEPT, matching signs | 8/9 | 0, 1, -1, -1, 1, 1, -1, -1, -1 |
| EVIDENCE, absolute net share | 0/2 | 1% buy, 2% buy |
| EVIDENCE, gross share | 0/2 | 51% buy, 51% buy |

The ACCEPT miss is at video 01:30, where price and POC fell 19 and 13 ticks and the panel said two-sided. The two buy-side percentage readings both fail. The draft's `delta_pct` is a raw diagnostic and a configurable signal proxy.

## Exact capture for the box

1. **Read the defaults separately for both installed builds.** On a fresh chart instance, enter the credential manually on the box. Record the 20 behavior inputs in the order above, with types, raw values and visible labels, and record the generic Calculate setting. Capture the non-sensitive parts of the parameter grid and confirm the panel renders on Volumetric bars. Crop the credential field and chart title before saving images, and keep credentials out of exported text, settings templates and host logs. Record NT8 build, instrument, merge policy, tick size, chart time zone, trading-hours template, Break at EOD, delta type, ticks per level, size filter, Tick Replay, first/last loaded bars, and state in each capture. The v1 installation note names NT8 8.1.7.2.
2. **Primary video window, history-only for both versions.** Use **NQ 09-26**, **DoNotMerge**, Last, **Order Flow Volumetric / Minute / 5 / BidAsk / 1 tick per level**, size filter 0, **CME US Index Futures ETH**, Break at EOD on, US Central platform time, Tick Replay off. Load July 1 through August 5, 2026 for warm-up, then retain **August 5, 05:55–10:05 CT inclusive**. Keep all recorded keyed defaults including Calculate and set only `logToCsv=true` for the first pass. Repeat with `logIntervalSeconds=5` seconds if the grid accepts it, preserving the UI readback if it clamps. Keep one keyed version attached per pass to identify file ownership. Take a directory/file-size baseline before enabling the instance, after the history-only chart finishes loading and after removal, covering the NinjaTrader user-data area and any path reported in Output or Log. Record the file creation and modification times, safe header, and behavior rows. Read no credential-named columns or credential values. Record a zero-file or zero-row result explicitly.
3. **Repeat the primary window in offline Market Replay.** Duplicate the series and parameter settings, connect Playback to already stored NQ 09-26 Market Replay data, start at **August 5, 05:50 CT**, stop at **10:06 CT**. Use speed **1×** at the verification snapshots. Keep the same chart history warm-up when available. Record the actual history-to-realtime transition and the first file write, file growth, timestamps, row kinds and row counts before, during and after Playback. Run the identical slice again at the controlled `logIntervalSeconds=20` if accepted. Run the opening **05:50–06:00 CT** portion at the video's **100×** with the same settings to distinguish Playback time from wall time if rows appear between closes. If the cached replay is unavailable, record that fact. Local historical-tick Playback is a secondary comparison if fresh VolDump confirms the same footprint, and it should be labelled by mode.
4. **Fill the event-visibility gaps.** Repeat once with explicit `verboseMode=true`, `showBarTags=true`, `showChangepoints=true`, `showWinners=true`, `showSetups=true`, `enableAlerts=false`, `logToCsv=true`, `logIntervalSeconds=5`. All other behavior numbers remain the defaults read from that build. A brief Playback repeat with only `enableAlerts=true` records alert timestamps, texts and event associations through NT's Alerts Log. For each additional targeted toggle, keep the same warm-up, bar series and timestamp. Save a fresh `VolDump` bars-and-levels pair for each distinct series/connection and verify its raw row data before interpreting a mismatch.
5. **Secondary bar construction and a dump-aligned window.** Use **NQ 12-26**, Merge Back Adjusted, the same ETH/BidAsk/one-tick/size-filter settings and Central clock, and load from **November 21, 2025 at 15:00 CT**. Compare **November 24, 2025 at 08:30–11:00 CT inclusive** first using Minute/5 and then Tick/1000. Use the readback defaults with logging enabled, interval 5 seconds if accepted. The supplied filenames omit expiry and merge metadata. This series uses the prior NQ box configuration as a proposed reproduction and must pass the raw VolDump comparison before it is called dump-aligned. If it disagrees, record the exact configuration and use the newly paired dump as the comparison input.
6. **Oracle order and artifacts.** Collect safe native CSV columns first, preserving the header, column order, original numeric/text formatting, row order, time zone, observed writing state, first and last record, granularity and file lifecycle. Collect matching `VolDump` files. If the keyed indicator exposes public plots through the supported UI/Data Box, a chart-host script may instantiate the generated factory on the same Volumetric input with the secret supplied transiently by the operator, and capture only public numeric plot slots with names, bar timestamps and update state. Never persist or print the host's credential input. A wrapper signature alone does not establish plot availability. For text-only output, capture the panel, legend and all bar tags at each completed bar in the primary window. During Playback also capture a forming-bar update before the next close, the tag's plotted bar and the bar where it first appeared. For a quick subset capture the nine CT closes in the score table, plus all bars surrounding a tagged pivot, sweep, trap, retest or setup.
7. **Compare once row meanings are known.** First require agreement of the native footprints, then align on series configuration, timestamps, window, row kind and sequence ordinal for equal timestamps. Compare labels by bar and direction, with numeric fields and human-readable text checked separately. Account for any warm-up, columns reserved for future outcomes, and intrabar rows visibly sourced from ticks. Compare raw bytes when schemas and format are identical. For differing schemas compare canonicalized rows, including explicit missing rows and raw formatting differences in the report. Keep historical and Playback runs independently reproducible.

The Python reference processed 69,181 five-minute rows with v2 and 128,199 tick rows with v1, using both ladder dumps. A short replay with draft stack, swing, setup and profile controls enabled produced 31 records with rolling POC and populated stack counts. Native compile, generated independent factories, rendering and keyed CSV comparison were unavailable in this offline workspace. The C# reads Volumetric data with the same cast and bar API as the provided `VolDump`.
