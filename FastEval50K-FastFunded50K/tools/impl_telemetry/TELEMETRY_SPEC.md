# telemetry.v1 emitter contract

This is the shared log contract for `FastEval50K` (`v47+`), `FastFunded50K` (`v8+`), `FastEval50K_MFFU`, and `FastFunded50K_MFFU`. The reader schema defines all eight wire event types below; current production builds (`v49`, `v10`, `MFFU v3`) actively emit four wire event types (`signal_blocked`, `trade_complete`, `session_eod`, `safety_event`) with `"v":1`, whole-second UTC timestamps, and the documented nullable measurement fields under `Reader compatibility`. No telemetry reader runs inside a strategy. Emit only through the strategy's existing bounded `Note()` log path wrapped in `try/catch` (drop silently on any telemetry formatting or write failure). Never retry on telemetry failure, call a watcher, write SQLite, latch HOLD for telemetry errors, or change an order or safety decision for logging.

## Bytes on disk

Each record is the ASCII literal `TELEMETRY_V1`, **one ASCII space**, one compact UTF-8 JSON object, and LF. No BOM, surrounding array, trailing comma, text suffix, nested payload, duplicate property, comments or embedded physical newline. Emit properties in the order below. JSON property names and enum strings are case sensitive. Use ordinary JSON escaping, invariant decimal numbers, lowercase booleans and no nulls. Each physical line is at most 1 MiB including its terminator.

The discriminator is `event`. The marker carries the version. No separate schema field is required. All eight objects start with exactly these five keys in order.

| Key | JSON type | Meaning |
|---|---|---|
| event | string | One of the eight literal names below |
| ts | string | UTC event time formatted by C# as `utcInstant.UtcDateTime.ToString("O", CultureInfo.InvariantCulture)` for a DateTimeOffset. Seven fractional digits and Z |
| tradingDate | string | Strategy session date in `yyyy-MM-dd`, including the assigned session date for overnight trading. Never infer it from UTC in the emitter |
| bot | string | Public strategy label |
| build | string | Public release label, never a deployment fingerprint |

The following lines are complete golden examples. Each is a standalone event. Every key shown is required. No other keys belong in the wire object. To integrate in C#, serialize the ordered properties with a compact JSON writer, then concatenate `"TELEMETRY_V1 " + compactJson` and use the existing line writer once. Keep the timestamp fixed on retries. Distinguish otherwise identical fills with their real event times.

```text
TELEMETRY_V1 {"event":"session_start","ts":"2026-12-21T14:30:00.0000000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","alias":"lane-a","yardstick":8,"roomStart":400,"activeContract":true}
TELEMETRY_V1 {"event":"signal_eval","ts":"2026-12-21T14:31:00.0000000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","slot":"VORB","side":"LONG","signalPrice":100,"yardstick":8,"room":400,"dayPnl":0,"intendedQty":2,"cappedQty":2}
TELEMETRY_V1 {"event":"signal_blocked","ts":"2026-12-21T14:32:00.0000000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","slot":"VBreak2","side":"SHORT","reason":"NewsBlackout","signalPrice":100,"yardstick":8,"room":400,"dayPnl":0,"intendedQty":2,"cappedQty":0,"barMinute":690}
TELEMETRY_V1 {"event":"order_submit","ts":"2026-12-21T14:35:00.0000000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","slot":"VORB","side":"LONG","entrySignal":"break","qtyRequested":2,"signalPrice":100}
TELEMETRY_V1 {"event":"fill_exec","ts":"2026-12-21T14:35:00.0100000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","slot":"VORB","side":"LONG","entrySignal":"break","qtyFilled":2,"fillPrice":100.25,"actualFeeUSD":2.5}
TELEMETRY_V1 {"event":"trade_complete","ts":"2026-12-21T14:36:20.0100000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","alias":"lane-a","slot":"VORB","side":"LONG","entrySignal":"break","qtyRequested":2,"qtyFilled":2,"fillCount":1,"entrySpanMs":0,"signalPrice":100,"avgEntryPrice":100.25,"entrySlipTicks":1,"exitReason":"StopLoss","expectedExitPrice":98.5,"avgExitPrice":97.75,"exitSlipTicks":3,"mfeTicks":5,"maeTicks":12,"grossUSD":-10,"actualFeeUSD":5,"modeledFeeUSD":4,"netActualUSD":-15,"netModeledUSD":-14,"driftUSD":-1,"holdSeconds":80,"yardstick":8,"roomBefore":400,"stopTicks":7,"targetTicks":20}
TELEMETRY_V1 {"event":"session_eod","ts":"2026-12-21T21:05:00.0000000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","yardstick":8,"orWidthPts":10,"roomStart":400,"roomEnd":385,"floorRel":-500,"confirmedProfit":-15,"modelProfit":-14,"driftUSD":-1,"dayPnl":-15,"tradesCount":1,"blockedCount":1,"holdCount":1}
TELEMETRY_V1 {"event":"safety_event","ts":"2026-12-21T14:37:00.0000000Z","tradingDate":"2026-12-21","bot":"v47","build":"b1","kind":"HOLD","detail":"connection review"}
```

## Types and accounting

- Strings are the five common fields plus `alias`, `slot`, `side`, `entrySignal`, `reason`, `exitReason`, `kind` and `detail`. Labels are 1–96 public ASCII letters, digits or characters from `_.+ /:@-`. Use a stable nonidentifying alias per account and the same alias in the ingest command for events without one. Use short public reason text for detail, at most 512 characters. Never include credentials, account identifiers, operator identities, addresses, paths, raw broker messages, keys or pins.
- `activeContract` is a boolean. `qtyRequested`, `qtyFilled`, `fillCount`, `intendedQty`, `cappedQty`, `tradesCount`, `blockedCount` and `holdCount` are nonnegative JSON integers. On completion require `0 < fillCount <= qtyFilled <= qtyRequested`. Count entry executions only. Per-fill quantity and fee describe that execution alone. A completion is one closed round trip, including all partial fills.
- All remaining fields are finite JSON numbers with magnitude at most 10^15. Use instrument price units for prices, opening range width and yardstick, positive magnitudes for stop/target distance and excursions in ticks, milliseconds between first and last entry fills (zero for one), and nonnegative seconds held. Quantity-weight entry and exit prices. For a long use `(avgEntryPrice - signalPrice) / tickSize` and `(expectedExitPrice - avgExitPrice) / tickSize`. Reverse both signs for a short. Positive slippage is adverse.
- Monetary fields, room, profit, floor and day P&L are USD. Use total all-in round-trip fees across filled contracts as expenses. `netActualUSD = grossUSD - actualFeeUSD`. Supply `netModeledUSD` from the comparable modeled trade after its modeled fee. `driftUSD = netActualUSD - netModeledUSD` on completions and `confirmedProfit - modelProfit` at EOD. Emit one EOD per bot, alias and trading date. The scorecard recomputes paired trade differences independently.
- Emit one blocked event per rejected or size-reduced decision with the binding reason, original intended size and remaining size (zero if rejected). Log the evaluation separately. Do not emit an extra completion for cash adjustments. Keep an authoritative source per trade. A plain-text completion and a wire completion are different records.

## Closed enumerations

| Field | Exact permitted strings |
|---|---|
| slot | `VORB`, `VBreak2`, `Night`, `Drill`, or `GEN_<code>` for the final positive generic sleeve code (composite tapes add three) |
| side | `LONG`, `SHORT` |
| exitReason | `StopLoss`, `ProfitTarget`, `FPX`, `NewsFlatten`, `SessionClose` |
| reason | `DailyTargetCap`, `DailyEntryStop`, `DailyCap`, `DailyLossCap`, `MaxEntriesPerSlot`, `MaxMicrosCap`, `AbandonBelowRoom`, `NewsBlackout`, `ShortenedSession`, `ActiveContractFalse`, `FloorCap`, `DrillOnly`, `NightDisabled`, `HoldActive`, `EntryCutoff`, `Reserved`, `Unreconciled`, `ProfitTarget`, `SizingUnavailable`, `BarGap`, `Other` |
| kind | `HOLD`, `RECOVERY`, `DISCONNECT`, `RECONNECT`, `WATCHDOG_STALE`, `NEWS_FLATTEN`, `MANUAL_SWITCH` |
| detail (`safety_event`) | Public attribution token such as `CommissionUnverified`, `EvidenceContention`, `ManualRecovery`, `Connection`, `Cash`, `Execution`, `Order`, `SafetyFault`, `OwnershipLost`, `ServiceDown`, `ServiceRestored`, `On`, `Off` |

## Reader compatibility

The importer tolerates a log prefix, UTF-8 BOM, CRLF, different JSON whitespace or property order, one to seven fractional digits or whole seconds, explicit UTC offsets, and `type` or `eventType` as unambiguous discriminator aliases. It drops unknown fields. A supplied `schema` must equal `telemetry.v1`, and a supplied `v` must be the integer 1. These concessions do not change the emitter contract. The warehouse JSONL is a sanitized projection with added metadata and normalized types. It is separate from the line protocol.

v47 and v8 write `null` for a measurement they could not observe. The reader stores these as unknown and rejects any other null.

| Event | Fields that may be null |
|---|---|
| signal_blocked | `signalPrice`, `yardstick`, `intendedQty` (plus optional `barMinute` integer `0..1440`, emitted on `BarGap` events; `0` denotes session-wide VBreak2 invalidity) |
| trade_complete | `signalPrice`, `entrySlipTicks`, `holdSeconds`, `yardstick`, `expectedExitPrice`, `exitSlipTicks`, `actualFeeUSD`, `netActualUSD`, `driftUSD` |
| session_eod | `yardstick`, `roomStart`, `orWidthPts` |

The `trade_complete` fields from `expectedExitPrice` on and all `session_eod` fields in this table may also be absent. An `actualFeeUSD` of -1 means the fee is unknown.

On disk the strategies place a diagnostic phrase between the timestamp and the marker. The reader accepts any phrase. Current builds use the following three.

```text
2026-12-21 08:30:01.000 no entry: CT session awaiting validation, TELEMETRY_V1 {"v":1,"event":"session_eod",...}
2026-12-21 08:35:01.000 signal skipped, TELEMETRY_V1 {"v":1,"event":"signal_blocked",...}
2026-12-21 08:40:01.000 waiting: TELEMETRY_V1 {"v":1,"event":"trade_complete",...}
```

## Timing lines

v48, v9 and MFFU v2 also write plain lines with milliseconds, one after each entry and one after each exit they send. These lines are no wire events. The reader stores each as an `exec_timing` event in `exec_timings`.

```text
2026-12-21 10:01:00.422 waiting: dispatch timing ms barToSub=0.6 watch=0.2 recon=0.4 total=20.9 save=15.3 brackets=1.0 check=4.0 enter=0.5 barLag=422.0
2026-12-21 11:15:00.104 waiting: exit timing ms barToExit=0.2 prep=0.4 exitCall=0.3 barLag=104.0
FastEval50K live path prepared, methods=563, ms=412
```

| kind | Fields in the log | Columns |
|---|---|---|
| entry_dispatch | `barToSub` `watch` `recon` `total` `save` `brackets` `check` `enter` `barLag` | The same names with `_ms`, such as `bar_to_sub_ms` |
| exit_dispatch | `barToExit` `prep` `exitCall` `barLag` | `bar_to_exit_ms` `prep_ms` `exit_call_ms` `bar_lag_ms` |
| startup_prep | `methods` `ms` | `prep_prepared` `prep_ms`. `prep_attempted` and `prep_failed` stay null until a build reports them |
| fill_latency | Derived from plain-log submissions, broker fills and order callbacks | `slot`, `entry_signal`, `submit_to_fill_ms`, `bar_close_to_fill_ms`, `clock_offset_min_ms`, `clock_offset_max_ms`, `fill_to_stop_ms`, `exit_to_fill_ms`, `missing_working_stops` |

Every field may be absent. A timer or a callback has no bar, so its line omits `barToSub` and `watch`, or `barToExit`. The strategy omits `barLag` outside −2000 to 120000. Entry and exit values always carry a decimal. The reader drops unknown names and rejects a line with a negative duration, a `barLag` outside those limits, a value that is not a plain decimal number, a repeated name or no known field. `ingest.py` stamps `build` onto `exec_timing` events from the active four-family strategy banner (`schema.BANNER`, including across resumed prefixes and startup lookahead) without altering wire or legacy hashes. Timing dates roll at 17:00 CT. Forensic dispatch and exit timing samples take the current file's banner until a new session or watchdog stop.

- `fillToStopMs` is the maximum nonnegative broker-time delay from each distinct entry execution to the first Working stop callback with that execution ID as OCO, before close. Every execution must match. With order evidence, a shortfall in distinct Working stops gives the integer `missingWorkingStops`. Enough opaque OCOs leave both measurements unknown.
- `exitToFillMs` measures the nonnegative delay from a scheduled CT deadline to the last corresponding FPX fill. End-of-slot defaults are 11:15 CT for VORB and 14:30 CT for VBreak2. Only a timed request tied to the filled order qualifies. Drills, emergency exits, interrupted entries, withheld exits and bracket fills do not qualify.
- Both delays use milliseconds rounded to three decimals. Bar lag, submit-to-fill, bar-close-to-fill and clock offsets remain signed. The private waterfall groups fills by timestamp, trading date, firm, alias, bot, slot, entry signal and build. It counts exact replays once. A richer sample replaces an earlier one only if it preserves every measured value. A bannerless replay can enrich a single known build. Conflicting measurements and distinct builds remain separate.

The startup line goes to the NinjaTrader Output window only and has no clock. The reader gives it the time of the next dated line, or of the last one before it at the end of a file (deferring an unfinished startup at EOF after an earlier run's stop so later appends never emit duplicate hashes).

## Deployment measurements

Local and pulled sources accept exactly four or five nonempty tab-separated fields. The final optional field is `broker_sim` or `real_money`. Only independently verified source configuration establishes mode. Keep the source identity unchanged across an incremental migration. Newly ingested trades store immutable mode verification and deployment binding alongside the event. An absent binding never qualifies by replay. Opposite classifications conflict. Archived snapshots retain their original attribution. Never use a wire claim alone.

For each verified mode, supply the private UTF-8 JSON object `deployment_<mode>.json` with exactly these fields.

| Field | Contract |
|---|---|
| `candidate_commit`, `registration_sha256` | Lowercase hexadecimal commit (40) and SHA-256 of the frozen `REGISTRATION.sha256` bytes (64) |
| `pack_id`, `strategy_sha256` | Registered pack directory name and lowercase SHA-256 of the frozen strategy bytes |
| `mode`, `eval_mode` | Strategy mode (`standalone` or `composite`) and registered account roles (`same`, `incumbent_v48` or `challenger_eval_only`) |
| `locked_params`, `execution_config` | The selected arm’s exact parameter object and the registered `lucid_bridge.execution_config` object |
| `deployment_mode`, `max_units_per_slot` | Verified mode and integer per-account cap from 1 through 40. Calibrate at 1. |
| `frozen_utc`, `calibration_start_utc` | Explicit UTC instants. Calibration cannot precede freeze. |
| `sources` | Nonempty list of distinct objects each containing only `firm`, public `alias`, `bot` and eligible `build` |

The SHA-256 of those bytes is `deployment_id`. Install only reviewed strategy code. The telemetry host verifies the checkout and registration before running the candidate on platform bars. For the unmodified incumbent twin alone, use `mode=incumbent`, omit `pack_id`, `strategy_sha256` and `eval_mode`, supply empty parameters and disable modifications and fill limits. This cannot qualify a registered challenger.

Signal and fill times must fall after freeze and at or after calibration start. Count once per deployment mode, trading date, slot and signal bar. Require the expected account role, side, entry bar, requested quantity, stop and target. Exit path divergence remains eligible. Apply the per-account cap to requested units. Withhold the entire signal until every synchronized order is verified and settled. Sum requests for the size tier and reject totals above 40 before collecting any measurements. Fees use filled units. Generic identifiers stay private and contribute only to pooled and size measurements. Daily and cumulative private `summary.gate_d` entries track each mode separately. The cumulative report uses `gate_d_cumulative.by_mode`.

After reporting, the service atomically writes `execution_physics_broker_sim.json` and `execution_physics_real_money.json` for configured receipts. The closed `execution_physics.v2` object keeps the thresholds, qualified batch size, status, pooled legs, slot and size strata, latency and mean verified round-trip fee. It adds `deployment_mode`, `deployment_id` and `verified_rt_fee_n`. It omits generation times, source hashes, operational counts, exact source labels, private parameters, balances and outcomes. Each disclosed fee, allowed dispatch stage and paired latency distribution requires ten distinct finite contributors. Suppress small subgroup counts and contract totals as zero, distributions as zero contributors with null statistics, and withhold complementary disclosures that would identify sparse activity. Preserve the clock, build and pooled-leg rules below.

The service invalidates private `ready_<mode>.json` at sync start. Each deployment source needs a verified mapping and a successful ingestion checkpoint from this sync. Pulled logs must be refreshed during the sync. Local logs must be current since the session opened. A successful bar pull must agree with the audit and cover the latest Chicago trading day, skipping weekends and full holidays. No new trade is required. Missing or stale evidence leaves the prior snapshot intact and skips dispatch while monitoring continues.

For a calibrated snapshot with a matching promotion receipt, the private handoff pins the digest, mode, deployment identifier, `evidence_session` and publication time. The harness checks the session against its exchange calendar. Failed dispatch invalidates readiness. The private harness ledger deduplicates publication retries. No raw audit is a deployment input.

## Historical inspection (`execution_physics.v1`)

The pooled exit measurement uses finite `exitVsExpectedTicks`, including zero. Only an absent or null measurement falls back to wire `exitSlipTicks`. For FPX on both sides within one bar, use `side * (model exit - live average exit) / tick size`, with side +1 for long and −1 for short. The wire value stays intact. The closed export schema excludes all three private stop and scheduled-exit measurements.

`drift_audit.py --write-physics` publishes a closed-schema, outcome-blind `execution_physics.v1` JSON document for offline research (`SPD-076`, `SPD-078`):

- **Pooled exit leg:** `leg_slippage_ticks` contains exact keys `{"entry", "exit"}` only (each suppressed unless at least `10` finite contributing signals exist); split exit reasons (`stop`, `target`, `timed`, `StopLoss`, `ProfitTarget`, `FPX`, etc.) are forbidden and rejected recursively by `_assert_outcome_blind`.
- **Fixed 30-signal cadence & separate deployment provenance:** Public snapshots advance strictly at multiples of `30` distinct eligible (`MATCHED`, `CONFIRMED`, post-`2026-12-22`, calibrated-build, non-`Drill`) signals ordered by trading-session minute (`published_n = 30 * (qualified_n // 30)`). Broker-simulated (`broker_sim`) and real-money (`real_money`) fills must NEVER be pooled into one qualification: mixed-mode drift documents fail closed, and passing `--trading-mode {broker_sim,real_money}` qualifies only rows carrying matching verified `tradingMode` provenance (excluding unclassified and opposite-mode rows). Below `30`, one canonical empty `UNCALIBRATED` document is emitted; between multiples, valid existing files are preserved byte-for-byte.
- **Per-slot & per-size sufficiency:** `slot_strata` (`VORB`, `VBreak2`, optional `Night`) and `size_strata` (`1-5`, `6-19`, `20-40`; totals `<= 0` or `> 40` excluded) require at least `10` finite contributing signals per slice and enforce single-snapshot complementary suppression (`29 + 1` and sparse-exit views withhold revealing distributions).
- **Clock-bounded fill latency:** `latency_ms` exports only signal-linked `entry_dispatch` stages (excluding `barLag`, `exit_dispatch`, `startup_prep`) and `fill_latency` (`submit_to_fill`, `bar_close_to_fill`) restricted to trades with a proven triggering bar (`SPD-052`), affirmative compatible timing-build provenance (`obs_build == trade_build`), order-independent reconciled causal clock intervals without contradiction (capturing post-close matching `CancelPending`/`CancelSubmitted`/`Cancelled` callbacks strictly inside `[0, 5s)` while deferring EOF extraction during `[-2s, 5s)` and suppressing provisional EOF plain-log bounds across active and archived snapshots), and unrounded conservative broker-vs-local clock offset bound `<= 50.0 ms`.

## Masked transport

`log_pull.sh` reads these logs from the VPS after `vps_log_pull.ps1` has masked them. The JSON payload never changes, because it holds only fixed codes and numbers. Keep it that way. A payload with an account name, path or address would arrive altered or be refused. The placeholders `LIVE`, `NT8_STATE`, `[PATH]`, `[IP]`, `[ID]` and `[USER]` are reserved for masking. The [README](README.md) lists what each one replaces.

## Minute bar files

`ncd_bars.py` reads NinjaTrader 8 minute files, `db\minute\<contract>\YYYYMMDD.Last.ncd`. One file holds the bars that close from 00:01 to 24:00 on its day, in Chicago time. The 28-byte header is little-endian: uint32 version 1, float64 tick size, float64 first open and int64 .NET ticks of the first bar.

Each record starts with two mask bytes. Payload integers are big-endian and follow in this order.

| Payload | Mask bits | Widths by code | Meaning |
|---|---|---|---|
| time | first, 0–1 | none, 1, 2, 4 bytes | Minutes since the previous bar. Code 0 is one minute |
| open | first, 2–4 | none, 1, 2, 4 bytes, offset 0x80, 0x8000, 0x40000000 | Ticks from the previous open. Codes 4–7 are invalid |
| high | second, 4–5 | none, 1, 2, 4 bytes | Ticks above the open |
| low | second, 6–7 | none, 1, 2, 4 bytes | Ticks below the open |
| close | second, 0–1 | none, 1, 2, 4 bytes | Ticks above the low |
| volume | first, 5–7 | none, 1 byte, 1 byte ×100, ×500, ×1000, 2, 4, 8 bytes | Contracts |

Bits 2–3 of the second byte are zero. The first record repeats the header time with a step of zero. Any other bit pattern, a close outside the bar, a time that does not advance or a partial record refuses the whole file. A header without records is an empty day.

## Drift document

`drift_audit.py --write-json` stores one object with `schema` equal to `telemetry.drift.v1`, `scope`, `bars`, `summary` and `sessions`. A session names its `bar_status`, `twin_audited`, settings, starting balance, reader-side `session_eod` projection (`completedByReader` flag preserving immutable warehouse storage and excluded from forensic prompt extractors), and both yardsticks, and lists its trades by `status`. Complete-coverage days strictly between a bot's observed boundaries with zero attributable live evidence across all warehouse tables and logs are appended as `idle: true` (`short_day`, `twin_audited: false`, independent sequential `live=None` trade count, `ShortenedSession` / affirmative-stop `NotRunning` / `NoLiveLog`, excluded from all active totals). Live values start with `live`, model values with `twin`; matched `09:00 CT` `VORB` rows optionally carry descriptive `macroReleases0900` from the private `us_macro_calendar.json` cache (never exported to `execution_physics.v1`). Each live trade has a `settlement` of `CONFIRMED`, `UNSETTLED` or `UNPROVEN`. A session counts its `unsettled_trades`, and the summary adds `booked_trades`, `settlement_confirmed_trades`, `idle_sessions`, `idle_model_trades`, `short_idle_sessions`, mode-specific `gate_d` progress (`qualified`, `required`, `published_batch`, `excluded_rows`), raw matched counts (`fills`, `vorb_fills`, `vbreak2_fills`), explicit measured counts (`vorb_entry_measured`, `vorb_0900_entry_measured`, `vorb_later_entry_measured`, `vbreak2_entry_measured`, `total_slip_measured`), means, and sample-size-calibrated regimes (`NO_DATA`, `TOO_FEW`, `NORMAL`, `WATCH`, `ACT`) against the January–May 2026 Databento tick-archive 95th/99th percentile bands (`3/5/10/20/30+` fills, including split `09:00` vs later `VORB` and `VBreak2`; `total_slip_measured` and `mean_total_ticks` include only fills with both `entryVsNextOpenTicks` and `exitVsExpectedTicks` observed). Dollar and tick fields use the sign rules above. `report.py` sanitizes the document again, selects date-bounded parity sessions across `drift_cumulative.json` and `drift_latest.json` (preferring fresher complete sessions on overlap with zero duplicate trades, distinguishing `requested_through` / `effective_through` / `source_through`, surfacing incomplete historical coverage explicitly, and setting empty uncovered windows to `UNCOVERED` rather than `OK`) and recomputes the summary through `select()`, displays cumulative `gate_d_cumulative` only from an actual all-history (`scope.from is None`) audit, deduplicates `safety_events` incidents within 120 s by `(firm, alias, bot, kind)` while excluding `legacy == 1` disconnects (flagging legacy-only coverage as unverified), enforces the `>= 30` complete round-trip gate on economic `10`/`15`-tick `DRIFT_PAUSE`/`DRIFT_STOP` alarms alongside split `VORB_SLIP_WARN` (with legacy pooled fallback) and `VBREAK2_SLIP_WARN`, serves shared `--forensic-context` / `--extract-recommendations` helpers for both forensic launchers, and treats an unreadable document as absent. Future-session startup headers (and midday restarts after verified pre-decision Fleet heartbeats) never retroactively mark an earlier session `NotRunning` or suppress Fleet `MaxMicros` provenance; only affirmative logged stops (or an uncorroborated same-session late first start) yield `NotRunning`. The daily sync writes `drift_latest.json` and `drift_cumulative.json` in the state directory, then runs an optional bounded macro-calendar cache refresh last.
