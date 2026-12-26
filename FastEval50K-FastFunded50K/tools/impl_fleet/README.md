# Fleet v2

Fleet reads NinjaTrader 8 evidence and reports account and fleet health. It polls four times each weekday. Exposure checks are retrospective and cannot prevent an order or guarantee liquidation. A failed check needs owner review. No strategy, existing watcher, SSH configuration, account or timer is changed by this tree.

## Layout and enrollment

- `windows/` contains the dedicated SSH dispatcher, registry and inventory checks, source and PE verifier, dual-sample reader, and local Python replay and grammar.
- `owner/` contains desktop-only HOLD and release commands. Keep these inaccessible to the SSH identity.
- `linux/` contains the Bash entry point, Python evaluator and trading-hours pulse. `systemd/` contains the Fleet check template, four check timers and the pulse service and timer.
- The four root examples cover four enrollments on two Windows hosts. Replace every placeholder privately, outside the source tree. `tests/` uses disposable synthetic accounts. `FLEET_V2.md` is the original design.

| Firm | Feeds | Evaluation | Funded | MaxMicros ceiling |
|---|---|---|---|---:|
| lucid | tradovate, cqg | FastEval50K | FastFunded50K | 40 |
| boxcar | rithmic | FastEval50K | FastFunded50K | 40 |
| mffu | tradovate | FastEval50K_MFFU | FastFunded50K_MFFU | 30 |
| fundednext | tradovate, cqg | FastEval50K | FastFunded50K | 40 |

Use exactly `<firm>_[ef][1-9][0-9]?` in lowercase. The prefix must match both registry firm and Linux FIRM. The phase fixes the bot. A promotion gets a new alias and a fresh, unique 32-character lowercase hex binding. The binding is an enrollment identifier. Keep it identical on both hosts. Never put raw account names or stems on Linux.

Each Windows host has one firm, feed, contract and revision. Fleet combines multiple hosts. The standard evaluation and funded builds are v49 and v10 respectively. Both MFFU builds are v3. The four strategy namespace suffixes in evaluation, funded, MFFU evaluation and MFFU funded order are `FastEval`, `FastFunded`, `FastEvalMffu` and `FastFundedMffu`. Test each installation and live adapter separately before use.

### Canonical production pins and example enrollments

| Host and alias | Strategy | Mode | Source SHA-256 |
|---|---|---|---|
| chi1 / lucid_e1 | FastEval50K v49 | Evaluation | `19f303254050d648421d947725f1afb75aa24c0152e5c4f69fdf7fc02cd1e557` |
| chi1 / lucid_f1 | FastFunded50K v10 | Preset 11 | `36717c41b2e26fbca647dfa76a8cf75c90bac2580b44ddfb85bfff57b56896a8` |
| chi4 / mffu_e1 | FastEval50K_MFFU v3 | Evaluation | `64aac0e38b115e1216d6d12c434cfcafecd69c13d01e20e425596183cd04ea38` |
| chi4 / mffu_f1 | FastFunded50K_MFFU v3 | Preset 21 | `8df0641a48c8bf18d94925cc79533b122af7b2eef608119a9e40cc5302798a4b` |

All four builds include the Dec 21 NinjaTrader 8.1.9.3 primary-series fix. Exposure checks use `Positions[0]` and `PositionsAccount[0]` even when `BarsInProgress` selects a secondary series where `PositionAccount` can report a different position. Both MFFU builds retain the Dec 20 multi-fill hardening.

1. On Windows, select the **inner object for the same host** from both `fleet_accounts.json.example` and `profiles.json.example`. For example, `(Get-Content -Raw .\profiles.json.example | ConvertFrom-Json).chi4 | ConvertTo-Json -Depth 8` prints the MFFU template. Remove the host wrapper before installing each file. The live parser accepts one host per file.
2. On Linux, use the entire `fleet.json.example` for this fleet. Copy `alias.env.example` once per alias. Its active lines are for `lucid_e1`. For each other alias, replace the corresponding lines with that alias's uncommented overrides. Each key must appear exactly once. Match each binding across the three files that contain it.
3. Funded presets are fixed in code (`FastFunded50K v10` fixes Preset 11; `FastFunded50K_MFFU v3` fixes Preset 21). Fleet checks the mode and version in the record and log, and derives the reserve from the firm. The MFFU funded example uses Preset 21, a $1,500 strategic reserve and a $1.90 round turn.

For MFFU evaluation, the trading-hours banner must report `0 < EvalRiskFrac <= 1`, `150 <= DailyTargetCap <= 890`, `0 <= DailyEntryStop <= DailyTargetCap` and integer `MaxEntriesPerSlot >= 1`, in that order. For MFFU funded, the Tier-1 calendar must include at least 12 distinct CT releases, a 3–30 minute pad and a validity date covering the Chicago trading date, including after the evening reopen.

## Windows

Use PowerShell 7.2+ and an owner-pinned Python 3.11+ installation with IANA timezone data available in isolated mode (on Windows install `tzdata` into that interpreter). Use Chicago local time. Install the `windows` and `owner` subdirectories under `C:\ats-fleet`. Protect code, runtime and private configuration from changes by the monitoring identity.

In `C:\ats-fleet\private` provision `fleet_accounts.json`, `profiles.json` and `hmac.key`. The key file holds a unique, random 32-byte host key as 64 lowercase hex characters. Keep it on that VPS. Use UTF-8 without a BOM. Set `ntRoot` to the owner's absolute Documents\NinjaTrader 8 folder and `python` to the absolute interpreter executable. Pin SHA-256 for the interpreter, each installed strategy source and the compiled DLL. Use lowercase hashes and GUIDs. Obtain disk and loaded MVID independently. Include one source pin per installed bot type and one profile per active alias.

The alias roster must match Linux exactly. Both approved source files for the host's firm can stay installed when only one phase is active. Linux checks active builds against their alias pins and inactive builds against the canonical pins above. Missing active sources, duplicates, unknown builds, wrong hashes and cross-firm sources fail verification.

Each source lives at `bin\Custom\Strategies\<Bot>.cs`. The shared `bin\Custom\NinjaTrader.Custom.dll` must be newer than the sources. Each state folder `<ntRoot>\<Bot>\` requires exactly `<stem>.txt`, `.txt.heartbeat`, `.log` and `.lock` per registration. The gate `.manual.gate` is optional. A `.manual` switch demands attention. Stems replace every non-letter/non-digit UTF-16 code unit with an underscore. Duplicate bindings, accounts, aliases, case-insensitive stem collisions, digits-only, DEMO and Sim names, links, stray files and wrong folders fail validation.

Use a separate `fleetwatch_ro` identity with read-only access. Configure a fixed OpenSSH ForceCommand running the absolute path to `pwsh.exe -NoProfile -NonInteractive -File C:\ats-fleet\windows\ssh_dispatch_fleet.ps1`. Disable interactive access, TTY, forwarding and transfers. The only accepted requests are `verify` and `state <alias> [offset]`. Line offsets are canonical decimal 0 through 99999999. Exit codes are 0 for a complete response, 1 for an unsafe read or failed verification, 125 for configuration failure and 126 for refusal.

The VPS replays the whole local log (32 MiB input limit), checks exact private paths and identity, and samples twice seven seconds apart. Only projected `fleet.v2` JSON up to 256 KiB crosses SSH. The HMAC covers the original UTF-8 line endings. A response can report HOLD or incomplete evidence. Always evaluate its flags and issues.

## Linux

Use Bash, Python 3.11+, OpenSSH, GNU timeout and Chicago timezone data. Install `linux/` under `~/.local/share/ats-fleet/` for the user service. Put `fleet.json` and `fleet.d/<alias>.env` under `~/.config/live_watch/`, or select a separate directory with `FLEET_CONFIG_DIR`. Use mode 0700 for the configuration root and fleet.d, and 0600 for every configuration file, key and known-hosts file. Files must belong to the invoking user. The parser accepts literal KEY=value lines, blank lines and full-line comments. No shell expansion occurs. An omitted or extra alias fails the pass.

Use matching profiles, builds and pins on both sides. Profile hashes cover host, firm, feed, revision, contract, enrollment, stage, start, size, fee assumptions, modeling cost, abandon room and calibration reopen time. Supported MNQ quarter codes include `03-27`, `MAR27`, `06-27` and `JUN27`. Use the same spelling in both configs.

| Example evidence route | Verified round turn | Cash-only entry per micro |
|---|---:|---:|
| LucidPro / Tradovate cash debits (live-verified) | 1.00 | 0.50 |
| FundedNext cash debits | 1.88 | 0.94 |
| MFFU cash debits | 1.90 | 0.95 |
| Boxcar cash debits | 1.00 | 0.50 |
| Lucid or Boxcar execution commission | 1.00 | -1 |
| MFFU execution commission | 1.90 | -1 |

The Lucid examples use the live-verified LucidPro rate of $1.00 per micro round turn. Stage 2 and Stage 3 logs showed zero execution commissions, one $0.50 cash debit at entry and one $0.50 debit at exit. Gross P&L posted separately 2 ms after the exit debit. Stage 2 keeps the calibration HOLD. Use the measured rates in Stage 3 (`verified`).

Independently verify the fee route for each firm and feed before using `verified`. The round turn must be positive and at most $2.90. Set the entry field to -1 for execution commissions. For cash-only fees, execution commissions must be zero and the entry debit must be between zero and the round turn. Twice the entry debit must be within $0.02 of the round turn. Replay checks the actual entry debit and full settlement against the pins. The measured per-side value is half the total fee per micro.

All four firms support a single debit per side or fees reported on executions. The latter can settle in one net cash update after the exit. Tradovate and CQG also support four matching components per side within 5 ms. Cash postings must arrive within two seconds of the corresponding fill. Ambiguous fills and unexplained cash fail closed. Modeling cost stays at 2.00. Qualify OCO handling, outages and rollover independently.

A verified cash-only trade can fill in several parts. Every fill posts its own fee, as one debit or four matching components, and all entry fees precede the first exit. After its own fee, a closing fill posts the exact gross of its micros, one entry price per posting. Micros closed at their entry price post nothing. The two-second window runs from each fill separately. Every posting, fee and micro counts exactly once, and the balance must end on the exact net. The search for an explanation is bounded, and running out fails closed.

This is stricter than the strategies. They also settle a gross posting ahead of its fee, and one posting for several fees or entry prices. Fleet flags both. Execution commissions and calibration still need one fill per side.

Fills that share a provider time form one exposure step. Each execution is first checked on its own and in log order.

When a split entry opens multiple bracket pairs with bare pre-broker 32-hex temporary order IDs (carrying no early callbacks), `windows/fleet_replay.py` resolves each `(submission, bracket name)` group only when the unmatched later broker IDs match exact cardinality, every final provider passes full state, OCO, parent, action, quantity, and price-term validation, and sorted temporary last-mention positions strictly precede the corresponding sorted final first-seen positions (preserving `FLEET_V2.md` unchanged and failing closed on any count, state, term, competing-assignment, or chronological violation).

Both `observe` and `calibrate` require one micro and both fee fields set to -1. Set an explicit `YYYY-MM-DDTHH:MM` Chicago reopen only for calibration. Leave it empty otherwise. Only `verified` can advance a healthy cursor. A calibration measurement does not clear HOLD.

Seed each alias's history with its first monitored trading date, independent peak EOD equity and previous confirmed profit relative to start. For funded accounts set numeric cycleNet and bestDay since the last approved payout, including zeroes for a new cycle. Evaluation accounts use null for both. The healthy close snapshot supplies that day's EOD observation. A missing seed, funded skipped close, or unrecoverable evaluation rollover gap leaves drawdown unknown and requires reconciliation. The floor alone cannot establish peak equity. A single nonpositive cash or sizing room fails the fleet.

For evaluation accounts with an established, validated prior cursor (`a in previous`), `linux/fleet_eval.py` recovers automatically across at most one missed eligible trading close (`missed <= 1` in `[stored, current)`, skipping weekends and `shortened` dates, e.g., `2026-12-23` to `2026-12-28` across Christmas) provided validated replay shows no exposure interval overlapping any excluded intervening date (weekend or `shortened`). It reconstructs the missed close's profit from `round(modelProfit - dayPnl, 8)` (within the strategy's `$0.005` `IdleCashMatches` tolerance), updates `peakEodEquity = max(stored_peak, start + previousProfit)` without fabricating peaks from `floor` or `FloorOverride`, preserves all existing `FLOOR` and cursor-continuity checks, and emits a non-failing `ROLLED(<N>)` notice (in `summary.json` `notices` and stdout `<alias>:ROLLED(<N>)`) only when the alias clears every check and stages cursor advancement (preserving `summary.json` → changed `state.json` → `enrollments.json` write order). Missing history, outdated enrollment seeds without a saved cursor, funded accounts, future-dated history (`stored > current`), replay exposure on an excluded intervening date, and multiple missed eligible closes (`missed > 1`) continue to fail closed with `HISTORY` and unknown drawdown.

On dates in `shortened`, `linux/fleet_eval.py` distinguishes remote empty-stdout `exit 1` on `state` (`REMOTE_STATE`) and `verify` (`VERIFY`) from OpenSSH/config/refusal failures (`SSH`), timeouts (`TIMEOUT`), malformed wire payloads (`WIRE`), and local exceptions (`STATE`). Running aliases still fail with `SHORTENED` and do not advance cursors. Missing-state aliases keep full expected coverage (`UNKNOWN` hedge, `ATTENTION`, exit 1, unchanged cursor); when host verification passed and an alias fails solely with `REMOTE_STATE` on a shortened date, Fleet adds an informational `PLANNED_OFF_UNVERIFIED` notice without declaring the account verified flat or the fleet healthy.

Funded cycle reports subtract a $2,100 buffer and a firm-specific strategic reserve. MFFU retains another $1,500 ($3,600 total) and uses 0% consistency. Lucid, Boxcar and FundedNext retain another $2,000 ($4,100 total) and use 40% consistency. Payout review requires at least $500 above the combined amount, at least $500 in cycle net profit and a passing consistency check. Reports do not authorize payouts.

```bash
./linux/fleet_check.sh morning
./linux/fleet_check.sh open
./linux/fleet_check.sh midday
./linux/fleet_check.sh close
./linux/fleet_check.sh evidence boxcar_e1
```

Scheduled passes lock the configuration directory with flock, verify once per host, then allow two concurrent reads per host. Requests have a 30-second ceiling and the pass has 180 seconds. The single public summary goes to stdout. Optionally set `FLEET_WAKE_BIN` to an absolute executable receiving it as one argument. Exit 0 means healthy, 1 means attention, 2 means invalid CLI and 75 means another pass owns the lock. Evidence uses a 30-second total budget, verifies the host and reads the selected alias at offset zero. It prints private JSON without changing caches or invoking wake.

After all hosts finish, Fleet checks each second heartbeat's audit time against the same decision time. An audit older than `LIVE_MAX_HB_AGE` (at most 30 seconds) marks the alias `STALE`, excludes it from coverage and risk totals, leaves its cursor unchanged and makes the hedge verdict `UNKNOWN`.

A startup waiting for its first confirmed cash session reports `PENDING_CASH` even inside the 60-second wait. The alias is excluded from coverage and risk totals, the hedge verdict is `UNKNOWN`, and a close cannot advance its history. Repeat the close after the session confirms.

### Retiring an evaluation

1. Reconcile the evaluation flat and stopped. Archive its Windows state files outside the monitored folders. Remove its account and profile, and retain the source pin if the build remains installed.
2. For a promotion, add a funded alias with a **fresh binding**, matching Windows profile, Linux environment file and independent funded history seed. Update the Windows host revision and every `REVISION` on that host together. Continuing aliases retain their history, log prefix and run checks. A revision change cannot authorize other profile changes.
3. Remove the eval from Linux `accounts` and `fleet.d`. Authorize the retirement in `fleet.json` either by increasing the top-level fleet `revision` (defaults to 1) or by adding the exact prior binding, for example `"retired": {"lucid_e1": "<PRIOR_32_HEX_BINDING>"}`. A fleet revision increase retires **all omitted cached evaluations**. Use the binding map for individual retirements. The fleet revision is independent of each Windows host revision.
4. Check the next pass for the exact active roster. Fleet preserves retired cursor files, records the old aliases and bindings in the enrollment index, and starts the new alias at offset zero. Reusing a retired alias or binding, rolling back the fleet revision, omitting a funded alias or dropping an evaluation without authorization fails the pass.

Private evidence lives under `~/.local/state/live_watch_fleet/` or `FLEET_STATE_DIR`. Each `checks/<timestamp>/summary.json` precedes cursor updates under `<host>/<alias>/<binding>/state.json`. The enrollment index detects missing or inconsistent cursors. Preserve all evidence on restart, changed pins, payout, missing history or continuity failures. Reconcile flat and stopped before provisioning a fresh state root with updated history. Never reuse a binding for a different account.

Copy the user units to `~/.config/systemd/user/` only during an approved cutover. The timers run Mon–Fri at 08:31, 11:20, 14:35 and 15:06 Chicago time. Audits must be strictly after 08:30, 11:15, 14:30 and 15:05 respectively. Night is disabled. Maintain the shortened-date list privately (`fleet.json.example` carries the 3 year-end 2026/2027 dates plus 10 provisional 2027 CME US Equity Index holiday/early-close dates pending official exchange notices). Morning checks the next weekday (`_next_weekday`): it emits `SHORTENED_TOMORROW OWNER_SHUTDOWN_BEFORE_REOPEN` when the next trading session is tomorrow and `SHORTENED_NEXT_SESSION(<YYYY-MM-DD>) OWNER_SHUTDOWN_BEFORE_REOPEN` when skipping a weekend ahead of a Monday holiday. The owner must switch rows off before the preceding reopen or earlier exchange cutoff and verify shutdown independently.

### Trading-hours pulse

The service template invokes `linux/fleet_pulse.py` after each check. `FLEET_ALERT_SLOTS` defaults to `morning` unless explicitly configured. Healthy checks send no Telegram. Each completed morning check, including a manual recheck without wake delivery, replaces the prior verdict before notification. A busy check (exit 75) leaves it intact. The private sibling directory `~/.local/state/live_watch_fleet_pulse/` follows `FLEET_STATE_DIR` with `_pulse` appended. It holds `pulse.lock` and `pulse.json`, separate from enrollment and cursor data.

On ordinary weekdays, verify `FLEET OK morning` at 08:31 CT. The pulse timer starts at 09:02:30 CT and repeats every five minutes. The reader accepts first samples from 09:00 through 14:37:59 CT. Without today's post-08:30 OK it skips all heartbeat reads and warns once about the missing or failed check. A later OK followed by ATTENTION triggers a new warning. A failed delivery is retried on the next eligible pulse.

Pulse uses the existing telemetry SSH aliases in `~/.local/state/ats_telemetry/pull_map.tsv` or `ATS_TELEMETRY_PULL_MAP`. Provide exactly one tab-separated row per active alias in `ssh_host, firm, alias, bot` order. This route runs a bounded PowerShell reader with strict host-key checking. Leave the restricted Fleet dispatcher unchanged. The reader requires a schema-2 `C:\ats-fleet\private\fleet_accounts.json` matching the host, firm, alias, bot, binding and derived stem. It reads only that registration's heartbeat. An ambiguous mapping, missing registry, identity conflict or failed read counts as unhealthy even if only one heartbeat file exists.

Two unhealthy samples 45 seconds apart trigger an alias-only Telegram warning. Two healthy samples clear a reported incident. Delivery requires the sender to exit successfully and return `{"ok":true}`. An HTTP timeout after Telegram accepts a message can cause a duplicate on retry. With the 60-second freshness allowance, five-minute cadence and confirmation delay, detection can take **~6 min 45 s** plus transport time. For any possible exposure, verify independently in Tradovate web immediately and escalate after 60 seconds without recovery. Never wait for pulse.

Weekends and `shortened` dates are silent. An absent or null `off_until` in `fleet.json` means no additional pause. A canonical date such as `"off_until": "2027-01-03"` silences alerts through that Chicago date inclusive. It leaves checks and history reconciliation in force. **Before the Jan 4 live start (SPD-091)**, reconcile each account and its saved Fleet cursor while flat and stopped, verify `history.tradeDate = "2027-01-04"` and confirm the 08:31 CT `FLEET OK morning`.

## Desktop handoff

Use one owner console. Verify the exact alias and private stem independently. Owner commands check the entire registry and the selected account's files. Damage to a sibling's files still fails host verification and state reads. After requesting HOLD, confirm the matching MANUAL ON acknowledgment and verify exposure and orders independently before takeover. Stop the strategy before capturing stop proof. Reconcile broker, record and pending state before acknowledging release.

```powershell
cd C:\ats-fleet
$target = @{Firm='lucid'; Alias='lucid_e1'; Bot='FastEval50K'; Stem='<PRIVATE_DERIVED_STEM>'}
& .\owner\manual_on_fleet.ps1 @target
& .\owner\manual_release_fleet.ps1 @target -CheckStop
& .\owner\manual_release_fleet.ps1 @target -Ack
```

The last two steps share single-use stop proof. Release holds the instance lock and gate through a 20-second stillness check and removes only the selected switch.

## Offline tests from this directory

```bash
python3 -m unittest discover -s tests -v
bash -n linux/fleet_check.sh
python3 -m py_compile windows/fleet_replay.py windows/fleet_grammar.py linux/fleet_eval.py tests/test_fleet.py
for timer in systemd/*.timer; do systemd-analyze calendar "$(sed -n 's/^OnCalendar=//p' "$timer")"; done
pwsh -NoProfile -NonInteractive -File tests/test_windows.ps1
```

The Python suite checks all four build banners and SHA-256 pins against the sibling strategy sources. The frozen regression reads sibling tree hashes and all nine bundle checksums. Runtime code is self-contained. The complete PowerShell lab uses Chicago local time, `python3`, a synthetic assembly and a mocked NT process. The Python suite also runs the PowerShell inventory subset when available. No test connects to a live host.
