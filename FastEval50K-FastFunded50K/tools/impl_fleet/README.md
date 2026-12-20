# Fleet v2

Fleet reads NinjaTrader 8 evidence and reports account and fleet health. It polls four times each weekday. Exposure checks are retrospective and cannot prevent an order or guarantee liquidation. A failed check needs owner review. No strategy, existing watcher, SSH configuration, account or timer is changed by this tree.

## Layout and enrollment

- `windows/` contains the dedicated SSH dispatcher, registry and inventory checks, source and PE verifier, dual-sample reader, and local Python replay and grammar.
- `owner/` contains desktop-only HOLD and release commands. Keep these inaccessible to the SSH identity.
- `linux/` contains the Bash entry point and Python configuration, polling, validation and risk code. `systemd/` contains one user service template and four timers.
- The four root examples show matching settings for one enrollment. Replace every placeholder privately, outside the source tree. `tests/` uses disposable synthetic accounts. `FLEET_V2.md` is the original design.

| Firm | Feeds | Evaluation | Funded | MaxMicros ceiling |
|---|---|---|---|---:|
| lucid | tradovate, cqg | FastEval50K | FastFunded50K | 40 |
| boxcar | rithmic | FastEval50K | FastFunded50K | 40 |
| mffu | tradovate | FastEval50K_MFFU | FastFunded50K_MFFU | 30 |
| fundednext | tradovate, cqg | FastEval50K | FastFunded50K | 40 |

Use exactly `<firm>_[ef][1-9][0-9]?` in lowercase. The prefix must match both registry firm and Linux FIRM. The phase fixes the bot. A promotion gets a new alias and a fresh, unique 32-character lowercase hex binding. The binding is an enrollment identifier. Keep it identical on both hosts. Never put raw account names or stems on Linux.

Each Windows host has one firm, feed, contract and revision. Fleet combines multiple hosts. The standard evaluation and funded builds are v46 and v7 respectively. Both MFFU builds are v1. The four strategy namespace suffixes in evaluation, funded, MFFU evaluation and MFFU funded order are `FastEval`, `FastFunded`, `FastEvalMffu` and `FastFundedMffu`. Test each installation and live adapter separately before use.

## Windows

Use PowerShell 7.2+ and an owner-pinned Python 3.11+ installation with IANA timezone data available in isolated mode (on Windows install `tzdata` into that interpreter). Use Chicago local time. Install the `windows` and `owner` subdirectories under `C:\ats-fleet`. Protect code, runtime and private configuration from changes by the monitoring identity.

In `C:\ats-fleet\private` provision `fleet_accounts.json`, `profiles.json` and `hmac.key`. The key file holds a unique, random 32-byte host key as 64 lowercase hex characters. Keep it on that VPS. Use UTF-8 without a BOM. Set `ntRoot` to the owner's absolute Documents\NinjaTrader 8 folder and `python` to the absolute interpreter executable. Pin SHA-256 for the interpreter, each installed strategy source and the compiled DLL. Use lowercase hashes and GUIDs. Obtain disk and loaded MVID independently. Include one source pin per enrolled bot type and one profile per alias.

Each source lives at `bin\Custom\Strategies\<Bot>.cs`. The shared `bin\Custom\NinjaTrader.Custom.dll` must be newer than the sources. Each state folder `<ntRoot>\<Bot>\` requires exactly `<stem>.txt`, `.txt.heartbeat`, `.log` and `.lock` per registration. The gate `.manual.gate` is optional. A `.manual` switch demands attention. Stems replace every non-letter/non-digit UTF-16 code unit with an underscore. Duplicate bindings, accounts, aliases, case-insensitive stem collisions, digits-only, DEMO and Sim names, links, stray files and wrong folders fail validation.

Use a separate `fleetwatch_ro` identity with read-only access. Configure a fixed OpenSSH ForceCommand running the absolute path to `pwsh.exe -NoProfile -NonInteractive -File C:\ats-fleet\windows\ssh_dispatch_fleet.ps1`. Disable interactive access, TTY, forwarding and transfers. The only accepted requests are `verify` and `state <alias> [offset]`. Line offsets are canonical decimal 0 through 99999999. Exit codes are 0 for a complete response, 1 for an unsafe read or failed verification, 125 for configuration failure and 126 for refusal.

The VPS replays the whole local log (32 MiB input limit), checks exact private paths and identity, and samples twice seven seconds apart. Only projected `fleet.v2` JSON up to 256 KiB crosses SSH. The HMAC covers the original UTF-8 line endings. A response can report HOLD or incomplete evidence. Always evaluate its flags and issues.

## Linux

Use Bash, Python 3.11+, OpenSSH, GNU timeout and Chicago timezone data. Install `linux/` under `~/.local/share/ats-fleet/` for the user service. Put `fleet.json` and `fleet.d/<alias>.env` under `~/.config/live_watch/`, or select a separate directory with `FLEET_CONFIG_DIR`. Use mode 0700 for the configuration root and fleet.d, and 0600 for every configuration file, key and known-hosts file. Files must belong to the invoking user. The parser accepts literal KEY=value lines, blank lines and full-line comments. No shell expansion occurs. An omitted or extra alias fails the pass.

Use matching profiles, builds and pins on both sides. Profile hashes cover host, firm, feed, revision, contract, enrollment, stage, start, size, fee assumptions, modeling cost, abandon room and calibration reopen time. Supported MNQ quarter codes include `03-27`, `MAR27`, `06-27` and `JUN27`. Use the same spelling in both configs.

| Evidence route | Verified round turn | Cash-only entry per micro |
|---|---:|---:|
| Tradovate/CQG four matching debits per side | 1.88 | 0.94 |
| Rithmic execution commission | 1.00 | -1 |
| Rithmic single debit per side | 1.00 | 0.50 |

These are acceptance profiles. Qualify the actual feed, cash path, OCO handling, outages and rollover independently. Ambiguous fills and unexplained cash fail closed. Modeling cost stays at 2.00. Use `observe` for initial observation, `calibrate` with one micro, both fee fields -1 and explicit `YYYY-MM-DDTHH:MM` Chicago reopen for calibration. Otherwise leave the reopen value empty. Only `verified` can advance a healthy cursor. A calibration measurement does not clear HOLD.

Seed each alias's history with its first monitored trading date, independent peak EOD equity and previous confirmed profit relative to start. For funded accounts set numeric cycleNet and bestDay since the last approved payout, including zeroes for a new cycle. Evaluation accounts use null for both. The healthy close snapshot supplies that day's EOD observation. A missing seed or skipped close leaves drawdown unknown and requires reconciliation. The floor alone cannot establish peak equity. A single nonpositive cash or sizing room fails the fleet.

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

Private evidence lives under `~/.local/state/live_watch_fleet/` or `FLEET_STATE_DIR`. Each `checks/<timestamp>/summary.json` precedes cursor updates under `<host>/<alias>/<binding>/state.json`. The enrollment index detects missing or inconsistent cursors. Preserve all evidence on restart, changed pins, payout, missing history or continuity failures. Reconcile flat and stopped before provisioning a fresh state root with updated history. Never reuse a binding for a different account.

Copy the user units to `~/.config/systemd/user/` only during an approved cutover. The timers run Mon–Fri at 08:31, 11:20, 14:35 and 15:06 Chicago time. Audits must be strictly after 08:30, 11:15, 14:30 and 15:05 respectively. Night is disabled. Maintain the shortened-date list privately. Morning warns the day before. The owner must switch rows off before the preceding reopen or earlier exchange cutoff and verify shutdown independently.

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

The frozen regression reads sibling tree hashes and all nine bundle checksums. Runtime code is self-contained. The complete PowerShell lab uses Chicago local time, `python3`, a synthetic assembly and a mocked NT process. The Python suite also runs the PowerShell inventory subset when available. No test connects to a live host.
