# ATS offline telemetry

This directory contains an independent Linux reader, private SQLite warehouse, JSONL mirror, optional read-only Windows inventory and a daily Markdown scorecard. It uses Python 3.11+ with SQLite and the America/Chicago time zone database, Bash and standard Linux utilities. The optional VPS probe uses OpenSSH and Windows PowerShell. There are no Python packages to install.

## Isolation and privacy

Run after the close against **local copies of completed evidence**. Never call this suite from NinjaTrader or a watcher. No trade, safety rule, poll or lock depends on the reader. Ingestion opens regular source files read-only, takes no source locks, never follows a final file symlink and reads at most the size seen at open. Only the telemetry database and mirror coordinate writers. Neither the sync nor its service installs hooks, copies remote logs, updates other units, controls a process, invokes a broker API or writes a watcher directory. SSH is disabled unless explicitly configured.

Use a dedicated local state directory with owner-only access. The default is `~/.local/state/ats_telemetry`. Set `ATS_TELEMETRY_DIR` to override it. Keep it separate from every source. The CLI uses a private umask. Report stdout inherits the caller's redirection permissions. Never pass identifying values as labels, references or free text. Use stable public labels such as `lane-a`, independent of account names. Ensure one source maps to one firm and alias. Labels are case sensitive.

The reader projects only recognized fields. It redacts the supported account patterns, address literals, profile paths, credential assignments, email-like names, GUIDs and long hexadecimal pins before persistence. Object sanitization also masks sensitive keys. It sanitizes report dimensions and final output again. Rejections expose counts, not original content. It stores only hashes of input paths and consumed bytes. Arbitrary names or unlabeled secrets cannot be identified reliably by regex. Use controlled public vocabulary for emitter detail, and never submit raw credentials or personal data. Masked labels may collapse together.

## Commands

Run from this directory. The paths below refer to separate local evidence copies. See [the emitter specification](TELEMETRY_SPEC.md) for the eight golden wire records.

```bash
umask 077
python3 -B ingest.py --strategy-log evidence/session.log --firm lucid --alias lane-a --bot v46 --json
python3 -B ingest.py --fleet-dir ~/.local/state/live_watch_fleet/checks --json
python3 -B ingest.py --livewatch-dir ~/.local/state/live_watch --firm lucid --alias lane-a --bot v46 --json
python3 -B ingest.py --ops-json evidence/ops.json --json
python3 -B report.py --days 7 --firm lucid --bot v46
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
- Trade markers and labeled P&L, quantities, fees and modeled net values create partial rows. Unknown measurements remain null. Cash expectations, standalone execution fees, active contract state, range, yardstick and watchdog start/stop entries stay in `legacy_observations`. HOLDs, recoveries, stale events, disconnects and reconnects enter `safety_events`. Legacy `fDayCap` maps to DailyTargetCap and MaxMicros to MaxMicrosCap. No heuristic joins standalone fees or cash to a nearby trade. Validate recognition against a sanitized sample of each actual build before assuming full coverage.
- Fleet recursively selects `summary.json`. Live Watch selects a directory's summary when present, otherwise files named for evidence, health, checks, watcher, status, results, snapshots, summaries or probes, and JSON directly under checks or evidence. Use a dedicated evidence tree to avoid unrelated files. Common snake_case and camelCase spellings, nested health/metrics, account lists, results, account-keyed maps and alias-tagged checks are supported. Explicit aliases are preferred. Private map keys are discarded. Missing aliases in multi-member summaries use a row ordinal. Keep their order stable.
- Ops accepts one object or a list. Public fields include `ts`, `tradingDate`, `firm`, `bot`, `alias`, `sshRttMs`, `ntpOffsetMs`, `ntPid`, `ntSessionId`, `ntCpuSec`, `ntWorkingSetMB`, `sshdStatus`, `updateStatus`, `pendingReboot`, `diskFreeGB`, `connected`, `openOrders`, `openPositions`, `watcherLatencyMs`, `stale` and `status`. Include a stable timestamp on every check. Missing snapshot times fall back to file modification time, so copied timestamp-free evidence can look new. Dates default to Chicago calendar dates.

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

`telemetry.db` uses WAL and full synchronous commits. The `events` registry has a unique SHA-256 hash of canonical sanitized event JSON including source dimensions and normalized UTC time. Normalized tables are `trades`, `blocked_signals`, `sessions`, `safety_events`, `ops_health`, `prop_ledger`, `legacy_observations`, `session_starts`, `signal_evals`, `order_submits` and `fills`. Their indexed dimensions are trading date, firm and bot. `ingested_sources` tracks offsets, verified prefix hashes and context hashes. An unchanged prefix skips parsing older lines. Truncation or replacement forces replay. Keep labels stable across retries. Content deduplication cannot distinguish two identical records or reconcile a wire completion with a separate legacy representation of it.

Each committed event is mirrored once to `events.jsonl`. An export cursor advances only after the append is synced. The next ingestion can resume a matching partial append or rebuild a missing mirror from SQLite. On an unexpected suffix, preserve the damaged mirror separately for investigation and let a subsequent ingestion rebuild it. Use SQLite's online backup API for a consistent database copy. Retain protected backups and monitor available disk space. There is no automatic deletion or retention cutoff.

## Reading the scorecard

The default window is all history. Choose 7, 30 or 90 inclusive Chicago calendar days ending today or at `--through`. The same exact firm and bot filters apply to **every** table, so untagged infrastructure and cash disappear from filtered views. Run an unfiltered report for fleet-wide coverage. Missing data and zero denominators render as a dash or JSON null. Profitable samples with no losses show infinity in Markdown and a separate JSON indicator.

| Measurement | Definition |
|---|---|
| Slippage | Positive means adverse. Compute distribution in ticks and again in trade USD using filled quantity times tick value. Percentiles use linear interpolation at (n−1)p |
| Tick assumption | Default $0.50 per contract tick. Override for the instrument. Use a single tick value per report and separate incompatible instruments by bot or state directory |
| Fill and fee | Multi-fill fraction among measured fill counts, partial fraction by filled versus requested, entry span p95, and total actual fees divided by matching filled contracts |
| Excursions | MFE capture is total gross divided by total favorable excursion dollars on measured rows. MAE loss capture uses absolute gross losses divided by adverse excursion dollars on losing rows. MFE/MAE compares matched excursion totals |
| Statistical health | Wins are positive actual net trades. Profit factor divides positive net sum by absolute negative sum. Expectancy is average actual net. Per-risk expectancy divides paired actual net sum by total initial stop risk in USD |
| Drift | Sum actual less modeled net on paired completions. EOD drift and legacy expected cash gaps are independent cross-checks. Model quality depends on upstream matched values. No backtest is executed here |
| Trading days | Distinct observed dates with starts, EODs, evaluations, blocks or trades. Each slot uses the same denominator, including days with zero slot trades |
| Firm economics | Pass rate uses completed evaluations. Cost/pass includes eval, reset and allocated VPS dollars. Net cash is payouts less costs. ROI is net cash divided by costs. Payout velocity is count and USD per 30 calendar days using the selected window or first-to-last ledger date in all history |
| Reliability | Disconnect and HOLD events are incidents. Disconnected and stale checks are samples. Absolute clock offset, RAM peaks, minimum free disk, service states and reboot samples describe observed evidence only |

Priorities put safety and service failures first, followed by execution and drift, then coverage, rule and cash reviews. Flags trigger on mean stop slippage above 2 ticks, fee above $2.00 or the $2.90 ceiling, more than 25% multi-fill, and negative paired drift. WINRATE_UNDER_BAND requires at least 20 measured trades and the upper two-sided 95% Wilson bound below the configured reference floor (default 50%). Set the floor from an independent baseline. These are investigation prompts. No rule changes a trading parameter.

## Optional Windows inventory

`bash ops_probe.sh` reads `ATS_TELEMETRY_SSH_HOST` or one positional public SSH configuration alias. It requires existing noninteractive authentication and a known host. It never adds a host key, sends a file, requests a tunnel or changes services. Two bounded SSH commands measure fresh end-to-end SSH command time including handshake, then read the PowerShell sample. The RTT metric includes authentication and process startup. Windows Time phase offset uses the English status label. Missing, inaccessible or ambiguous measurements stay null. Windows Update reports service state and common reboot indicators, not patch compliance. Connection and open-order or position state require watcher evidence. A process alone does not establish these facts.

## Daily user service

For later deployment, place this suite's Python and shell files plus the PowerShell script in `~/.local/lib/ats_telemetry/` and the two user units in `~/.config/systemd/user/`. No deployment is performed by this repository. The optional environment file is `~/.config/ats_telemetry/environment`. Use absolute paths and keep it free of credentials.

Create `sources.tsv` in the telemetry state directory. Each non-comment row has four nonempty tab-separated fields in order, the absolute local log path, firm, public alias and bot. Do not use shell quoting or wildcards. The following settings are optional.

| Environment variable | Default |
|---|---|
| ATS_TELEMETRY_DIR | ~/.local/state/ats_telemetry |
| ATS_TELEMETRY_SOURCES | sources.tsv under the state directory |
| ATS_TELEMETRY_FLEET_DIR | ~/.local/state/live_watch_fleet/checks |
| ATS_TELEMETRY_LIVEWATCH_DIR | ~/.local/state/live_watch |
| ATS_TELEMETRY_OPS_JSON | disabled |
| ATS_TELEMETRY_SSH_HOST | disabled |
| ATS_TELEMETRY_DAYS | 30 |
| ATS_TELEMETRY_TICK_USD | 0.50 |
| ATS_TELEMETRY_WIN_FLOOR | 0.50 |

After configuring the installed copy, run the sync manually against local fixtures before enabling the timer.

```bash
bash telemetry_sync.sh
systemctl --user daemon-reload
systemctl --user enable --now ats-telemetry-daily.timer
systemctl --user list-timers ats-telemetry-daily.timer
```

The user manager must be running. Weekdays at 15:15 Chicago time follow the 15:05 SafetyFlat and 15:06 Fleet checks. Missed starts do not trigger catch-up during another trading session. The low-priority sync attempts each configured source independently and atomically publishes `reports/YYYY-MM-DD.md` under the state directory. A partial ingestion produces a marked report and nonzero exit. A failed render preserves the prior report. Absent default directories are optional. Explicit missing paths are errors.

## Verification

Tests generate synthetic local evidence, use temporary state under this project and substitute a local executable for SSH. They never require a broker, remote access or a running watcher.

```bash
python3 -B -m unittest discover -s tests -v
python3 -B -m py_compile schema.py store.py ingest.py report.py tests/test_telemetry.py
bash -n ops_probe.sh
bash -n telemetry_sync.sh
ruff check --no-cache .
shellcheck ops_probe.sh telemetry_sync.sh
systemd-analyze calendar 'Mon..Fri *-*-* 15:15:00 America/Chicago'
```
