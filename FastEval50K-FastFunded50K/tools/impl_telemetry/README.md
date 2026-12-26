# ATS offline telemetry

This directory contains an independent Linux reader, private SQLite warehouse, JSONL mirror, optional masked log pull, bar pull and read-only Windows inventory over SSH, a fill by fill comparison with the backtest model, and a daily Markdown scorecard. It uses Python 3.11+ with SQLite and the America/Chicago time zone database, Bash and standard Linux utilities. The optional VPS scripts use OpenSSH and Windows PowerShell. Only `ncd_bars.py` and `drift_audit.py` need Python packages: pandas, pyarrow and numba.

## Isolation and privacy

Run after the close against **local copies of completed evidence**. Never call this suite from NinjaTrader or a watcher. No trade, safety rule, poll or lock depends on the reader. Ingestion opens regular source files read-only, takes no source locks, never follows a final file symlink and reads at most the size seen at open. Only the telemetry database and mirror coordinate writers. Neither the sync nor its service installs hooks, updates other units, controls a process, invokes a broker API or writes a watcher directory. SSH is disabled unless explicitly configured. A configured log pull stores only text that was masked on the VPS and passed a second check here.

Use a dedicated local state directory with owner-only access. The default is `~/.local/state/ats_telemetry`. Set `ATS_TELEMETRY_DIR` to override it. Keep it separate from every source. The CLI uses a private umask. Report stdout inherits the caller's redirection permissions. Never pass identifying values as labels, references or free text. Use stable public labels such as `lane-a`, independent of account names. Ensure one source maps to one firm and alias. Labels are case sensitive.

The reader projects only recognized fields. It redacts the supported account patterns, address literals, profile paths, credential assignments, email-like names, GUIDs and long hexadecimal pins before persistence. Object sanitization also masks sensitive keys. It sanitizes report dimensions and final output again. Rejections expose counts, not original content. It stores only hashes of input paths and consumed bytes. Arbitrary names or unlabeled secrets cannot be identified reliably by regex. Use controlled public vocabulary for emitter detail, and never submit raw credentials or personal data. Masked labels may collapse together.

## Commands

Run from this directory. The paths below refer to separate local evidence copies. See [the emitter specification](TELEMETRY_SPEC.md) for the eight golden wire records.

```bash
umask 077
python3 -B ingest.py --strategy-log evidence/session.log --firm lucid --alias lane-a --bot FastEval50K --build v49 --json
python3 -B ingest.py --fleet-dir ~/.local/state/live_watch_fleet/checks --json
python3 -B ingest.py --livewatch-dir ~/.local/state/live_watch --firm lucid --alias lane-a --bot FastEval50K --build v46 --json
python3 -B ingest.py --ops-json evidence/ops.json --json
python3 -B ingest.py --backfill-fill-latencies --json
python3 -B report.py --days 7 --firm lucid --bot FastEval50K
python3 -B report.py --days 30 --through 2026-12-21 --tick-usd 0.50 --win-rate-floor 0.50 --json
python3 -B report.py --days all
```

Use one ingestion mode per command. Exit 0 means success, 1 means a read, validation, persistence or report error, and 2 means invalid arguments. A directory with no matching files reports zero files. Inspect `ignored` and `rejected` before relying on coverage. Unsupported plain messages are ignored. Malformed wire lines are rejected, valid neighbors still commit, and the failed log's checkpoint does not advance. A malformed JSON snapshot rolls back as a unit. Re-run with corrected evidence. Per-line and per-snapshot limits are 1 MiB and 16 MiB.

### Cash ledger

```bash
python3 -B ingest.py --record-ledger --firm lucid --alias lane-a --phase eval --date 2026-12-01 --status purchase --eval-cost-usd 80
python3 -B ingest.py --record-ledger --firm lucid --alias lane-a --date 2026-12-05 --status fail
python3 -B ingest.py --record-ledger --firm lucid --alias lane-a --date 2026-12-06 --status reset --reset-cost-usd 10
python3 -B ingest.py --record-ledger --firm lucid --alias lane-a --date 2026-12-11 --status pass
python3 -B ingest.py --record-ledger --firm lucid --alias lane-a --phase funded --date 2026-12-21 --status payout --payout-usd 220 --vps-cost-usd 20
```

Supply a public firm label such as `lucid`, `boxcar`, `mffu` or `fundednext`, alias, date and status. Use `cost` for a standalone VPS allocation. Allocate shared cost once. All amounts are nonnegative USD. Phase defaults to eval except on payouts. Add `--bot` if the entry should appear under that bot filter. Use different public `--reference` values for genuinely distinct but otherwise equal transactions on one day. An identical retry inserts nothing. Record exactly one terminal outcome per evaluation. A reset cost alone is not an outcome.

### Input adapters

- The wire contract uses explicit offset-aware timestamps and a strategy trading date. Keep the CLI alias consistent with wire completions. The wire bot, build and alias take precedence where present.
- Plain logs accept timestamped messages like the following synthetic examples. Local timestamps use Chicago time. Formats include ISO, slash dates, compact calendar dates, optional square brackets and fractional seconds. Use `--trading-date YYYY-MM-DD` for a clock-only single-session log or an overnight assignment. A line's explicit trading date wins. Supply `--build` for known legacy release labels.
- Trade markers and labeled P&L, quantities, fees and modeled net values create partial rows. Unknown measurements remain null. Cash expectations, standalone execution fees, active contract state, range, yardstick and watchdog start/stop entries stay in `legacy_observations`. HOLDs, recoveries, stale events, disconnects and reconnects enter `safety_events`. Legacy `fDayCap` maps to DailyTargetCap and MaxMicros to MaxMicrosCap. Routine mentions of the recovery record at a normal start, entry or exit are ignored. A line that starts with HOLD is always a HOLD, even if its reason mentions recovery. A RECOVERY event means that recovery is still needed, unless its detail states an outcome such as `RECOVERY MARKER CLEARED`. No heuristic joins standalone fees or cash to a nearby trade. Validate recognition against a sanitized sample of each actual build before assuming full coverage.
- v48+, v9+ and MFFU v2+ write a timing line after each entry and each exit they send. Its milliseconds go to `exec_timings`, and a value the line leaves out stays null. v49, v10 and MFFU v3 also emit `BarGap` `signal_blocked` events with optional `barMinute` (`0` = session-wide VBreak2 invalidity, `1..1440` = specific CT bar minute) and `EvidenceContention` safety detail on lock contention. The startup line with the number of compiled methods appears only in the NinjaTrader Output window, never in the log file, so no log pull can deliver it. To store it, save the window's text to a file and ingest that with the labels of the log. The line has no clock and takes the time of the next dated line. All other lines of that text are already known and add nothing. The [specification](TELEMETRY_SPEC.md) lists the fields.
- Fleet recursively selects `summary.json`. Live Watch selects a directory's summary when present, otherwise files named for evidence, health, checks, watcher, status, results, snapshots, summaries or probes, and JSON directly under checks or evidence. Use a dedicated evidence tree to avoid unrelated files. Common snake_case and camelCase spellings, nested health/metrics, account lists, results, account-keyed maps and alias-tagged checks are supported. Explicit aliases are preferred. Private map keys are discarded. Missing aliases in multi-member summaries use a row ordinal. Keep their order stable.
- Ops accepts one object or a list. Public fields include `ts`, `tradingDate`, `firm`, `bot`, `alias`, `sshRttMs`, `ntpOffsetMs`, `ntPid`, `ntSessionId`, `ntCpuSec`, `ntWorkingSetMB`, `ntPriorityClass`, `ntStartTimeUtc`, `logicalProcessorCount`, `sshdStatus`, `updateStatus`, `pendingReboot`, `diskFreeGB`, `connected`, `openOrders`, `openPositions`, `watcherLatencyMs`, `stale` and `status`. Include a stable timestamp on every check. Missing snapshot times fall back to file modification time, so copied timestamp-free evidence can look new. Dates default to Chicago calendar dates.

```text
[2026-12-21 08:30:00] WATCHDOG START
[2026-12-21 08:30:01] activeContract=true
[2026-12-21 08:35:00] OR high=20 low=12 yardstick=4.5
[2026-12-21 08:36:00] EXEC fee=$1.25
[2026-12-21 08:37:00] TRADE COMPLETE VORB LONG StopLoss qty=2 gross=-$10.00 fees=$5.00 net=-15 modeledNet=-14
[2026-12-21 08:37:01] CASH expected=-15 modeled=-14 drift=-1
[2026-12-21 08:40:00] HOLD
[2026-12-21 08:42:00] HOLD CLEARED
[2026-12-21 15:05:00] WATCHDOG STOP
```

## Persistence and recovery

`telemetry.db` uses WAL and full synchronous commits. The `events` registry has a unique SHA-256 hash of canonical sanitized event JSON including source dimensions and normalized UTC time. Normalized tables are `trades`, `blocked_signals`, `sessions`, `safety_events`, `ops_health`, `prop_ledger`, `legacy_observations`, `session_starts`, `signal_evals`, `order_submits`, `fills` and `exec_timings`. Their indexed dimensions are trading date, firm and bot. `ingested_sources` tracks offsets, verified prefix hashes and context hashes. An unchanged prefix skips parsing older lines. Truncation or replacement forces replay. Keep labels stable across retries. Content deduplication cannot distinguish two identical records or reconcile a wire completion with a separate legacy representation of it. The current strategies write each HOLD, and some skipped signals, as both plain text and a wire event, so those counts can exceed the number of incidents.

The first ingestion after an upgrade adds missing tables and columns and leaves every existing row alone. Until then a read-only report treats missing timing columns as null. Use `--backfill-fill-latencies` to rescan retained strategy logs in `snapshots/` and `snapshots/archive/` (32 MiB per file, 1 MiB per line). It inserts only new timing events, preserves existing hashes and incremental checkpoints, and is safe to repeat. Keep the pull map and source labels consistent.

Ordinary incremental ingestion skips lines it has already processed. For a full replay of every source, run `DELETE FROM ingested_sources` on the database while nothing ingests. Known events are skipped, and an event that is now classified differently is stored beside the old one.

Each committed event is mirrored once to `events.jsonl`. An export cursor advances only after the append is synced. The next ingestion can resume a matching partial append or rebuild a missing mirror from SQLite. On an unexpected suffix, preserve the damaged mirror separately for investigation and let a subsequent ingestion rebuild it. Use SQLite's online backup API for a consistent database copy. Retain protected backups and monitor available disk space. There is no automatic deletion or retention cutoff.

## Reading the scorecard

Every window combines `drift_cumulative.json` and `drift_latest.json` for plain-log trades. For each overlapping session the newer `generatedUtc` wins. The rolling audit wins ties or missing timestamps. `performance.log_only_uncovered` records gaps in audit coverage. Unmatched, priced `legacy_log` completions contribute to performance, execution and active days. Markdown shows how many came from the plain log only. `counts.trades` remains the SQLite count.

The latency waterfall groups replayed samples by bot and build. A maximum fill-to-stop delay above 2,000 ms or missing Working stop-order callback evidence raises P1 `STOP_PLACEMENT_SLOW`. Verify protection independently. An incomplete log alone cannot establish whether the broker held a stop. The workstation volume containing telemetry has a separate P1 `HOST_DISK_LOW` below 10 GiB, measured in bytes before display rounding.

The default window is all history. Choose 7, 30 or 90 inclusive Chicago calendar days ending today or at `--through`. The same exact firm and bot filters apply to **every** table, so untagged infrastructure and cash disappear from filtered views. Run an unfiltered report for fleet-wide coverage. Missing data and zero denominators render as a dash or JSON null. Profitable samples with no losses show infinity in Markdown and a separate JSON indicator. When all three granular event counts (`signal_eval`, `order_submit`, `fill_exec`) are `0`, the scoped window contains observed builds with zero non-legacy unattributed rows, and every observed `(bot, build)` falls within the verified non-emitting production ranges (`FastEval50K` `v35–v49`, `FastFunded50K` `v1–v10`, `FastEval50K_MFFU` `v1–v3`, `FastFunded50K_MFFU` `v1–v3`), the Markdown summary renders `not logged by this build` while JSON `counts` remain numeric integers; empty, unknown, renamed, below-range, future, mixed-capability, and non-zero windows retain numeric Markdown output.

| Measurement | Definition |
|---|---|
| Slippage | Positive means adverse. Compute distribution in ticks and again in trade USD using filled quantity times tick value. Percentiles use linear interpolation at (n−1)p |
| Tick assumption | Default $0.50 per contract tick. Override for the instrument. Use a single tick value per report and separate incompatible instruments by bot or state directory |
| Fill and fee | Multi-fill fraction among measured fill counts, partial fraction by filled versus requested, entry span p95, and total actual fees divided by matching filled contracts |
| Latency | Median, 95th percentile and maximum of each stage in milliseconds, separately for entries, scheduled exits and startup. `save`, `brackets`, `check` and `enter` add up to `total`. `watch` and `recon` are parts of `barToSub`. `barLag` runs from the bar close to the return of the order call and falls below zero when the strategy clock runs behind. A timer or a callback has no bar to measure from, so the stages can differ in n |
| Excursions | MFE capture is total gross divided by total favorable excursion dollars on measured rows. MAE loss capture uses absolute gross losses divided by adverse excursion dollars on losing rows. MFE/MAE compares matched excursion totals |
| Statistical health | Wins are positive actual net trades. Profit factor divides positive net sum by absolute negative sum. Expectancy is average actual net. Per-risk expectancy divides paired actual net sum by total initial stop risk in USD |
| Drift | Sum actual less modeled net on paired completions. EOD drift and legacy expected cash gaps are independent cross-checks. Model quality depends on upstream matched values. The model audit below replays the backtest itself |
| Trading days | Distinct observed dates with starts, EODs, evaluations, blocks or trades. Each slot uses the same denominator, including days with zero slot trades |
| Firm economics | Pass rate uses completed evaluations. Cost/pass includes eval, reset and allocated VPS dollars. Net cash is payouts less costs. ROI is net cash divided by costs. Payout velocity is count and USD per 30 calendar days using the selected window or first-to-last ledger date in all history |
| Reliability | Disconnect and HOLD events are incidents. An unresolved recovery still needs attention. Disconnected and stale checks are samples. Absolute clock offset, RAM peaks, minimum free disk, service states and reboot samples describe observed evidence only |

Priorities put safety and service failures first (`NT_PRIORITY_DRIFT`, `NT_PROCESS_RESTART` from same-host PID/start-time continuity), followed by execution and drift, then coverage, rule and cash reviews. Flags trigger on mean stop slippage above 2 ticks, fee above $2.00 or the $2.90 ceiling, more than 25% multi-fill, and negative paired drift. WINRATE_UNDER_BAND requires at least 20 measured trades and the upper two-sided 95% Wilson bound below the configured reference floor (default 50%). Set the floor from an independent baseline. These are investigation prompts. No rule changes a trading parameter.

## Optional masked log pull

`bash log_pull.sh` copies live strategy logs from Windows hosts into `snapshots/<alias>_<bot>.log` under the state directory and ingests each one. The daily sync runs it first when a pull map exists. The map is `pull_map.tsv` in the state directory or the file named by `ATS_TELEMETRY_PULL_MAP`. Use four fields separated by single tabs, optionally followed by a fifth field for independently verified deployment mode. Blank lines and lines starting with `#` are ignored.

```text
# ssh_alias	firm	alias	bot
chi1	lucid	lane-a	FastEval50K
```

| Field | Accepted |
|---|---|
| ssh_alias | A host alias from your SSH configuration. A letter, then up to 62 letters, digits, `_` or `-` |
| firm | `lucid`, `boxcar`, `mffu` or `fundednext` |
| alias | Your public label for the account. Same characters as ssh_alias |
| bot | `FastEval50K`, `FastFunded50K`, `FastEval50K_MFFU` or `FastFunded50K_MFFU` |
| mode (optional) | Exactly `broker_sim` or `real_money`. Omit the entire field for monitoring only. |

Use the same firm, alias and bot as any earlier ingestion of that log. Different labels, including a `--build` value, store its plain-text events a second time.

**On the VPS.** `vps_log_pull.ps1` runs from memory through `-EncodedCommand`. Nothing is installed or written. It reads `Documents\NinjaTrader 8\<bot>` in the profile of the Windows user who signs in, so the SSH alias must use the account that runs NinjaTrader. The log opens with read, write and delete sharing and closes before masking starts, so NinjaTrader is never blocked. The folder must hold exactly one log, or exactly one `.txt` account record that names one of the logs. Anything else is refused. Only whole lines are sent. A log above 16 MiB sends its newest lines, and events already in the warehouse stay.

| In the log | Sent |
|---|---|
| Account name, file stem, any name in the `startup` or drill position, Lucid, demo and sim account patterns | `LIVE` |
| Path to a file in the bot folder | `NT8_STATE\LIVE` plus the original suffix |
| Any other drive or network path | `[PATH]` |
| IPv4 or IPv6 address | `[IP]` |
| Module GUID or hash of 64 or more hexadecimal digits | `[ID]` |
| Windows user name, computer name or email address | `[USER]` |

`TELEMETRY_V1` lines, accounting lines and safety lines otherwise arrive unchanged. User and computer names of one or two characters are masked only inside paths.

**On this host.** The reply stays in memory until `schema.guard_log` accepts it. The guard refuses binary data, invalid UTF-8, an unfinished last line and every private form listed above. An accepted log replaces the snapshot atomically with mode 600. A failed pull leaves the previous snapshot in place and still ingests it. Each failure prints public labels and a number.

| Status | Meaning |
|---|---|
| 1 | The script failed on the VPS, for example because the bot folder is missing |
| 3 | No single log could be identified |
| 65 | The guard refused the reply, or a label looks private |
| 73 | The snapshot could not be written |
| 124 | No complete reply within 120 seconds, or the 5-minute pull budget was used up |
| 126 | The SSH account only accepts fixed commands. The restricted watcher accounts do |
| 255 | SSH could not connect or authenticate |

An invalid or duplicate row prints its row number and is skipped. Exit 0 means every row was pulled and ingested, 1 means at least one failed and 2 means the map is missing. Windows limits a command line to 8191 characters, so the wrapper removes comments and indentation from the script and refuses to send more than 8000. A test enforces this.

## Optional bar pull and model audit

Every live trade is compared with the trade the backtest takes on the same bars. The model is the real `twin.py`, `funded.py`, `sig_vorb.py`, `vbreak2_py.py` and `s6_py.py`, loaded read-only from `ATS_TELEMETRY_MODEL_DIR`. Compiled code goes to `cache/numba` under the state directory, never beside those files.

```bash
bash bars_pull.sh
python3 -B ncd_bars.py decode 20261221.Last.ncd
python3 -B ncd_bars.py stitch --hist history.parquet --ncd-dir ncd --out live.parquet --json
python3 -B drift_audit.py --days 30 --through 2026-12-21 --markdown
python3 -B drift_audit.py --days all --legacy-log lane-a_v46.log --write-json drift.json --json
```

**Bars.** `bars_pull.sh` reads NinjaTrader's own MNQ minute files from `ATS_TELEMETRY_SSH_HOST`, or from the first host in the pull map. `vps_bars_pull.ps1` opens only `db\minute\MNQ MM-YY\YYYYMMDD.Last.ncd` for the four quarterly contracts, with read, write and delete sharing, and writes nothing. The request covers the last 14 days, or more when the local cache ends earlier. A file is stored under `bars/ncd` only after it decodes completely, and never replaces a cached file that holds more bars. The files then extend the historical parquet into `bars/MNQ_live_1m.parquet`. The contract changes for the session after the second Friday of March, June, September and December, and one session never mixes two contracts. Every overlapping bar must equal the history in open, high, low and close and within 1% in volume. Otherwise the previous series stays in place.

**Trades.** The audit reads the warehouse. Trades from before `TELEMETRY_V1` come from `snapshots/*_v46.log` and any `--legacy-log`. Other snapshots add settings, starting balances and exact fill times. One round trip counts once, whichever sources hold it. Each session starts from the recorded live balance and floor. Within the day the model follows the live balance and position, so one early stop does not turn later trades into mismatches. Separately, the audit runs an exact unconditioned sequential model replay (`model_path_net`, `model_end_room`, `live_minus_model_path`) across full comparable sessions to track total path impact alongside matched-trade execution drift, explicitly noting that missed trades caused by a HOLD are excluded from execution drift and are not execution outperformance. Reader-side `Evidence.session_eod_view(day, who)` exposes completed copies of blank post-restart rollover `session_eod` rows (`completedByReader=True`) reconstructed strictly from same-session, same-alias, same-bot evidence without mutating immutable SQLite `events`/`sessions` or `events.jsonl` (and remains excluded from downstream forensic prompt extractors). Outcome-blind `execution_physics.v1` calibration accepts verified matched fills across `v48+` (`FastEval50K >= v48`, `FastFunded50K >= v9`, `MFFU >= v2`) strictly within a single verified deployment mode (`--trading-mode broker_sim` or `--trading-mode real_money`; broker-simulated and real-money fills are never pooled, and mixed-mode inputs fail closed) once `>= 30` distinct trades accumulate, capturing post-close matching target-cancel clock evidence strictly inside `[0, 5s)`, suppressing provisional EOF bounds across active and archived snapshots, reconciling same-fill intervals order-independently (permanently clearing bounds on contradiction), and requiring affirmative compatible timing-build provenance before publishing `fill_latency`.

| Status | Meaning |
|---|---|
| MATCHED | Live and model took the trade. Path divergence means a different exit, not a parity break |
| MISSED_BLOCKED | Only the model traded, and live recorded why: a blocked signal at that bar and on that side, a HOLD, a lost connection, a stopped strategy or a short session |
| MISSED_UNEXPLAINED | Only the model traded and nothing explains it |
| PHANTOM_SIGNAL | Only live traded |
| PENDING, PENDING_LIVE_LOG | The bars, or the live log, do not cover the session yet. Live slippage and fees are still shown |
| DRILL | A calibration trade without a model signal |

A trade is booked when it completes. It is settled once the durable account record holds it. The audit reports both, for every session and in total.

| Settlement | Meaning |
|---|---|
| CONFIRMED | After the trade the strategy logged `recovery marker cleared`, or a later start read a record without a pending trade |
| UNSETTLED | A HOLD followed on the same trading date and nothing confirmed the settlement since. `unsettled_trades` counts these |
| UNPROVEN | Neither, for example because the plain log is missing or ends too early |

| Session bar_status | Meaning |
|---|---|
| COMPLETE | Compared trade by trade |
| PENDING_BAR_FLUSH | NinjaTrader has not written the whole cash session, or the pull has not run. NinjaTrader does not write the running day continuously, so today usually stays pending until a later pull |
| INSUFFICIENT_HISTORY | Fewer than 120 full cash sessions before it, or a gap that shifts the yardstick |
| UNSUPPORTED_BOT, MODEL_UNAVAILABLE | No model for this bot or preset, or the model could not run |

Adverse slippage is positive. Entries compare with the open of the model's fill bar. When live and model exits are both FPX within one bar, the audit compares the live fill with the model exit price and preserves the wire slippage separately. Live less model equals fees less entry slippage less exit slippage plus the path remainder, which holds everything a shifted bracket changed. Parity is ALERT on any phantom or unexplained trade, a yardstick more than 0.25 points off, or a different side, entry minute, quantity, stop or target.

The informational blocked-signal line compares eligible live blocks with raw model signals in the same slot and direction within one minute. It shows price differences in ticks and counts expected shortened-session differences separately. It never changes parity or excuses an unexplained miss. Gate D counts post-cutoff `PENDING_LIVE_LOG` rows as pending even if build attribution is missing.

Slippage regimes are calibrated by measured fill count against the January–May 2026 Databento CME tick archive (pre-August 2026, 1 micro at 531 ms with +1 tick when L1 touch is depleted, linear interpolation between anchor rows and clamped at `30+` fills; archive normal averages: pooled VORB entry `+6.9`, VORB 09:00 entry `+8.6`, VORB later entry `+5.2`, VBreak2 entry `+1.9`, round trip `+3.8` ticks):

| Measured fills | Pooled VORB 95th / 99th | VORB 09:00 95th / 99th | VORB later 95th / 99th | VBreak2 95th / 99th | Round trip 95th / 99th (ticks) |
|---:|---:|---:|---:|---:|---:|
| 3 | 27.0 / 49.0 | 38.0 / 52.0 | 15.0 / 18.0 | 9.0 / 13.0 | 21.0 / 47.0 |
| 5 | 25.0 / 36.0 | 31.0 / 40.0 | 12.0 / 15.0 | 7.0 / 10.0 | 16.0 / 31.0 |
| 10 | 20.0 / 26.0 | 24.0 / 31.0 | 10.0 / 12.0 | 6.0 / 7.0 | 13.0 / 19.0 |
| 20 | 16.0 / 20.0 | 20.0 / 24.0 | 9.0 / 10.0 | 5.0 / 6.0 | 10.0 / 13.0 |
| 30+ | 14.0 / 17.0 | 18.0 / 22.0 | 8.0 / 9.0 | 4.0 / 5.0 | 9.0 / 11.0 |

- **Regimes:** `NO_DATA` (0 measured), `TOO_FEW` (1–2 measured), `NORMAL` (`<= p95`), `WATCH` (`<= p99`), `ACT` (`> p99`). Round-trip means and `total_slip_measured` require both entry and exit slippage measurements on the same fill.
- **Alarms (evaluated on the selected window; `trailing_30` is descriptive only):** At `>= 30` complete round trips, a mean above `15` ticks raises P1 `DRIFT_STOP` and above `10` ticks raises P1 `DRIFT_PAUSE`; otherwise overall `ACT` raises P1 `DRIFT_PAUSE` (at most one overall slippage flag). For split-capable documents (fills with `signalBar`), `VORB` raises one deduplicated `VORB_SLIP_WARN` at P1 if `vorb_later_entry_regime == "ACT"` or `vorb_0900_entry_regime == "ACT"`, and P2 if `vorb_later_entry_regime == "WATCH"` (`09:00` `WATCH` alone does not warn); older documents without `signalBar` fall back to pooled `vorb_entry_regime`. Independently, `VBreak2` raises `VBREAK2_SLIP_WARN` at P1 on `ACT` and P2 on `WATCH`. Parity mismatches continue to raise P1 `MODEL_PARITY_MISMATCH`.
- **Idle sessions, historical parity coverage & cumulative Gate D progress:** `drift_audit.py` detects `COMPLETE`-coverage sessions strictly between each `(alias, bot)`'s observed boundaries that have zero live evidence across all telemetry tables and logs, replays them via the independent sequential model path (`live=None`), classifies shortened sessions separately (`short_idle_sessions`), labels `NotRunning` only with affirmative logged stop evidence effective at decision time (never letting future-session startup headers or post-heartbeat midday restarts suppress earlier `MISSED_UNEXPLAINED` alerts or Fleet `MaxMicros` provenance), and keeps idle sessions out of active parity, settlement, slippage, profit, and model-path totals. `report.py` selects date-bounded parity sessions across both `drift_cumulative.json` and `drift_latest.json` (preferring fresher complete sessions on overlap with zero duplicates, distinguishing `requested_through`, `effective_through`, and `source_through`, surfacing uncovered intervals explicitly, and marking empty uncovered selections `UNCOVERED` rather than `OK`). Private cumulative Gate D progress is computed via the exact `_qualify_gate_d_signals()` helper shared with `build_execution_physics()` and displayed by `report.py` only from an actual all-history (`scope.from is None`) audit.
- **Deduplicated incident accounting:** `report.py:operations()` preserves raw `safety` counts and `unresolved_recoveries` while deduplicating `disconnects` (excluding `legacy == 1` startup noise and flagging legacy-only disconnect coverage as unverified) and `holds` (including `legacy == 1`) by `(firm, alias, bot, kind)` within a 120-second adjacency window.
- **Optional macro release calendar (`macro_calendar.py`):** Reads `FINANCE_CALENDAR_API_KEY` exclusively from `${ATS_MACRO_CALENDAR_ENV:-~/.config/ats-strategies/macro_calendar.env}` outside git (never from process environment variables), fetches `45` days back + `60` days forward in `<= 90`-day paginated chunks, atomically caches public US `high`/`medium` timed releases in `us_macro_calendar.json` (with 12-hour attempt cooldown tracked in `us_macro_calendar.attempt.json`), runs non-blockingly after report and physics export in `telemetry_sync.sh`, and descriptively tags matched `09:00 CT` `VORB` rows in private drift output only (never in `execution_physics.json`).
- **Forensic prompt context & validate-before-publish (`forensic_opus_agent.sh`, `forensic_speed_agent.sh`):** Both launchers delegate context assembly and trailing recommendation-array validation to `report.py` (`--forensic-context`, `--extract-recommendations`), stage candidates in private same-directory temporary files, retain valid reports even if prose mentions rate/quota phrases, allocate collision-free final report filenames, and preserve prior published reports and recommendations on any failed retry.
- Sizing follows the strategy sources where they differ from the Python files: the MFFU evaluation risks 25% of the room, and funded bots take a last single micro only within 20% of it. A bot started with other values for settings its log does not print needs the same change in `drift_audit.py`.

## Optional Windows inventory

The probe checks the full encoded command length before opening either SSH connection. `pendingReboot` considers Windows servicing and update flags, nonblank pending renames excluding EdgeUpdate, and enabled triggers with a valid future `StartBoundary` on an enabled UpdateOrchestrator `Reboot_AC` task. A failed task query leaves the result unknown unless another indicator is positive.

`bash ops_probe.sh` reads `ATS_TELEMETRY_SSH_HOST` or one positional public SSH configuration alias. It requires existing noninteractive authentication and a known host. It never adds a host key, sends a file, requests a tunnel or changes services. Two bounded SSH commands measure fresh end-to-end SSH command time including handshake, then read the PowerShell sample. The RTT metric includes authentication and process startup. Windows Time phase offset uses the English status label. Missing, inaccessible or ambiguous measurements stay null. Windows Update reports service state and common reboot indicators, not patch compliance. Connection and open-order or position state require watcher evidence. A process alone does not establish these facts.

## Daily user service

For later deployment, place this suite's Python and shell files plus the three PowerShell scripts in `~/.local/lib/ats_telemetry/` and the two user units in `~/.config/systemd/user/`. No deployment is performed by this repository. The optional environment file is `~/.config/ats_telemetry/environment`. Use absolute paths and keep it free of credentials.

Create `sources.tsv` in the telemetry state directory. Each non-comment row lists the absolute local log path, firm, public alias and bot, separated by tabs. As in the pull map, append a fifth field only for verified `broker_sim` or `real_money` sources. Empty fields are invalid. Do not use shell quoting or wildcards. The following settings are optional.

| Environment variable | Default |
|---|---|
| ATS_TELEMETRY_DIR | ~/.local/state/ats_telemetry |
| ATS_TELEMETRY_SOURCES | sources.tsv under the state directory |
| ATS_TELEMETRY_FLEET_DIR | ~/.local/state/live_watch_fleet/checks |
| ATS_TELEMETRY_LIVEWATCH_DIR | ~/.local/state/live_watch |
| ATS_TELEMETRY_PULL_MAP | pull_map.tsv under the state directory |
| ATS_TELEMETRY_SSH_BIN | ssh. Log and bar pulls only, for offline tests |
| ATS_TELEMETRY_BARS_PULL | 1. Set 0 to keep the cached bars |
| ATS_TELEMETRY_HIST_PARQUET | the MNQ_m1.parquet the backtest was verified on |
| ATS_TELEMETRY_MODEL_DIR | the folder with twin.py and funded.py |
| ATS_TELEMETRY_OPS_JSON | disabled |
| ATS_TELEMETRY_SSH_HOST | disabled |
| ATS_TELEMETRY_DAYS | 30 |
| ATS_TELEMETRY_TICK_USD | 0.50 |
| ATS_TELEMETRY_WIN_FLOOR | 0.50 |
| ATS_DEPLOYMENT_DIR | Disabled. Set to the absolute path of the harness state’s private `deployment/` directory before collecting calibration fills. |
| ATS_EXECUTION_PHYSICS_DIR | Disabled. Only the sibling `inputs/` directory can receive automatic publication. |
| ATS_RESEARCH_HARNESS_DIR | Disabled. Set to the reviewed, clean checkout’s `research-harness/` directory for candidate qualification and automatic validation. See the harness playbook for permitted evidence updates. |

After configuring the installed copy, rehearse against isolated local fixtures only (initializing empty fixture files/directories and explicitly unsetting SSH/pull/shared-physics variables so a rehearsal never contacts production hosts or writes shared state) before enabling the timer:

```bash
(
  set -euo pipefail
  FIXTURE_DIR=$(mktemp -d /tmp/ats_telemetry_fixture.XXXXXX)
  trap 'rm -rf "$FIXTURE_DIR"' EXIT
  mkdir -p "$FIXTURE_DIR/fleet" "$FIXTURE_DIR/livewatch"
  : > "$FIXTURE_DIR/sources.tsv"
  env -u ATS_TELEMETRY_SSH_HOST -u ATS_TELEMETRY_PULL_MAP \
      -u ATS_TELEMETRY_OPS_JSON -u ATS_EXECUTION_PHYSICS_OUT \
      -u ATS_EXECUTION_PHYSICS_DIR -u ATS_DEPLOYMENT_DIR -u ATS_RESEARCH_HARNESS_DIR \
      ATS_TELEMETRY_DIR="$FIXTURE_DIR" \
      ATS_TELEMETRY_SOURCES="$FIXTURE_DIR/sources.tsv" \
      ATS_TELEMETRY_BARS_PULL=0 \
      ATS_MACRO_CALENDAR_REFRESH=0 \
      ATS_TELEMETRY_FLEET_DIR="$FIXTURE_DIR/fleet" \
      ATS_TELEMETRY_LIVEWATCH_DIR="$FIXTURE_DIR/livewatch" \
      bash telemetry_sync.sh
)

# Then enable the production user timer separately:
systemctl --user daemon-reload
systemctl --user enable --now ats-telemetry-daily.timer
systemctl --user list-timers ats-telemetry-daily.timer
```

The user manager must be running. Weekdays at 15:15 Chicago time follow the 15:05 SafetyFlat and 15:06 Fleet checks. Missed starts do not trigger catch-up during another trading session. The low-priority sync attempts each configured source independently and atomically publishes `reports/YYYY-MM-DD.md` under the state directory. A partial ingestion produces a marked report and nonzero exit. A failed render preserves the prior report. Absent default directories and an absent default pull map are optional. Explicit missing paths are errors. An unreachable host marks the report as incomplete but never stops local sources. The bar pull and the audit run after the log pull and before the report. Neither can fail the sync: the report names the day its bars and its audit end. The first audit compiles the model. That takes half a minute on an idle host and up to two on a busy one, so the sync runs one cumulative audit, derives the selected window and reserves time for the report and publication within ten minutes.

### Calibration and rollback

1. Checkpoint the installed suite, environment, mappings, warehouse, destinations and staged manifests. Rehearse against private fixtures. Record independent source-mode verification. At the migration boundary keep the same source identities and checkpoints. Four fields and old unverified rows remain monitoring-only. A fifth field or `ingest.py --trading-mode` applies to new evidence. Never rewrite old rows, event mirrors or checkpoints to qualify history.
2. Before calibration install `deployment_<mode>.json` in `ATS_DEPLOYMENT_DIR`. Pin its exact bytes and retain every revision privately. After ten matching dry sessions use one unit. A change to the code, parameters, mode, size or receipt starts a new qualification. Keep broker simulation and real money separate even in one warehouse.
3. Set the absolute destinations above. The service ignores the legacy `ATS_EXECUTION_PHYSICS_OUT` for promotion. After successful reporting, inspect the service’s `publication` status for each mode. Missing or incomplete evidence, stale audits and budget skips cannot authorize a new validation. The last valid file alone proves no readiness. After 30 distinct qualifying signals, a current matching `promotion_<mode>.json` and configured harness allow a bounded, asynchronous handoff to the existing serialized sweep. A queued job still requires a passing decision in the harness. Follow its `PLAYBOOK.md` deployment cost validation procedure.
4. For rollback, disable publication and the automatic handoff first. Invalidate outstanding readiness and stop queued validation before restoring destinations or compatible manifests. Retain all private evidence, receipts, append-only trial history, verified mapping columns, mode-aware ingestion, reporting and isolation. Prove incremental ingestion and mixed-mode reporting with publication disabled before resuming. Restore an older suite only after demonstrating retained-data compatibility. No step here changes the trading server.

### Snapshot archiving, Fleet cap proof, and off-hours forensic timers (`SPD-046`, `SPD-050`, `SPD-076`, `SPD-077`, `SPD-078`, `SPD-079`)

- `log_pull.sh` lazily archives genuinely superseded snapshots to `snapshots/archive/<alias>_<bot>_<build>_<date>.log` (`0600`, atomic, fail-closed, skipping identical, append, and clean rolling-tail continuations). `drift_audit.py` reads archived logs with `rebuild=False` and content-only freshness, bounds cross-log open runs at their own log EOF, and accepts Fleet `ops_health.(max_micros, run_since)` fallback cap proof only when firm, alias, bot, build, session, cap, and continuous run start all agree.
- `schema.py` parses `cash confirmed <balance>, real profit <R>[, model <M>]` explicitly while discarding absolute balances, and persists plain-log `fill_latency` records (`exec_timings`, `kind='fill_latency'`) with broker-vs-local clock bounds.
- Both forensic timers (`systemd/ats-forensic-opus.timer` and `systemd/ats-forensic-speed.timer`) run strictly outside weekday trading hours (`Mon..Fri 00..07:25:00` and `17..23:25:00 America/Chicago`, `Persistent=false`, preserving weekend schedules), and both launchers enforce a weekday `[08:20, 17:05) CT` start block plus pre-`08:25 CT` completion deadline and allowlisted structured extraction only (zero raw log lines). `forensic_opus_agent.sh` runs strictly read-only via `claude-da3` (Claude Opus 5.6 max) with automatic failover to read-only `multicodex` (Codex Astra 6.3 Ultra).
- Daily and cumulative reporting keep unclassified evidence for monitoring and show separate calibration progress for each verified mode. See the [private receipt and disclosure rules](TELEMETRY_SPEC.md#deployment-measurements). The legacy `--write-physics` command remains available for historical inspection only.

## Verification

Tests generate synthetic local evidence, use temporary state under this project and substitute a local executable for SSH. They never require a broker, remote access or a running watcher. The PowerShell tests need PowerShell 7, and the audit tests the model folder. Both are skipped without them. They cannot cover Windows PowerShell 5.1, so check that version with one manual pull after deployment.

```bash
python3 -B -m unittest discover -s tests -v
python3 -B -m py_compile schema.py store.py ingest.py report.py ncd_bars.py drift_audit.py tests/*.py
bash -n log_pull.sh
bash -n bars_pull.sh
bash -n ops_probe.sh
bash -n telemetry_sync.sh
ruff check --no-cache .
shellcheck log_pull.sh bars_pull.sh ops_probe.sh telemetry_sync.sh
systemd-analyze calendar 'Mon..Fri *-*-* 15:15:00 America/Chicago'
```

Set `ATS_TELEMETRY_TEST_NCD` to a folder of real `.ncd` files to add a full comparison with the history.
