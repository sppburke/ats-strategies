**The handoff protocol is sound. The live watcher needs corrections before deployment.** I found reproducible false OK results and a masking failure on malformed input. All required changes are local to the tools and documentation. Neither strategy needs changing for these findings.

## Required fixes

### 1. Fail closed before emitting private data

`live_watch/live_state_read.ps1:285–365, 492–519, 540–624`

I reproduced three masking failures using synthetic data. A wrong-case `Account=` field exposed the raw account, a mismatched startup account containing spaces survived masking, and a different heartbeat filename survived masking.

Reject malformed account records, identity mismatches and linked/reparse-point inputs **before emitting any record, heartbeat or log content**. Require the exact expected heartbeat and manual paths. Return a static error on failure. Add all three masking regressions to the PowerShell tests.

### 2. Require affirmative flatness and complete order evidence

`live_watch/live_eval.py:939–997, 1064–1215, 1218–1231`

I obtained `LIVE OK` with each of these synthetic histories:

- No signed exposure line anywhere in the current run.
- A completed trade with every order callback removed.
- A working blank-ID stop followed by a cancelled stop belonging to another OCO group.
- An unmatched filled order callback outside a reservation.

Require the latest exposure line to exist and match `EXPO_FLAT`. Restore the ordinary evaluator's orphan-event rejection, require exactly one submission per reservation, reconcile terminal callback quantities against executions, and never resolve an ambiguous blank-ID callback by name, signal and action alone.

Add the initial flat exposure line to `tests/fixture.py` to match the actual strategies.

### 3. Validate heartbeat and HOLD evidence exactly

`live_watch/live_state_read.ps1:368–412` and `live_watch/live_eval.py:599–647, 834–846`

A truncated `held`, `manualHold` or `recoveryRequired` value of `Tru` returned OK. With `LIVE_EXPECTED_HOLD` configured, a held heartbeat with no matching HOLD line also returned OK.

Require exactly nine distinct heartbeat fields, valid Boolean values and the documented flags in both samples. Reject duplicates before the PowerShell dictionary overwrites them. Permit the expected HOLD exception only for the exact recognized reason, with matching heartbeat evidence. Keep all recovery and exposure checks active.

### 4. Restore the deployed startup boundaries

`live_watch/log_grammar.py:198–269` and `live_watch/live_eval.py:735–859`

The **16 Dec correction is preserved**. I confirmed that clearance after order activity or watchdog stop is refused. Both deployed grammar originals are identical.

Three extensions need adjustment:

- A legitimate startup that reconciles a previous trading date before starting the watchdog rejects the permitted C4 pair. Treat the initial `prior confirmed close` separately from a subsequent rollover.
- A `PreviousStatus=ConnectionLost` update immediately after the watchdog line passes when both timestamps share the same millisecond. Use line ordering, as the ordinary evaluator does.
- An extra HOLD or connection-loss line in the startup preamble passes. Restore the exact three-line preamble and require matching startup/live-on contracts and valid live-on status.

For this deployment, retain the approved `03-27` / `MAR27` contract check until rollover. The current numeric contract expression even accepts invalid months.

Repeated qualifying reports before the first timer check may share one deferral, as v44 and v5 explicitly permit. Clarify that wording in the runbook.

### 5. Close the ledger and slot-time gaps

`live_watch/live_eval.py:462–473, 1081–1209, 1252–1262`

I reproduced OK with four micros against a pinned maximum of one, missing cash observations and postings, an unexplained intermediate cash posting, and an evaluation record at exactly the pass threshold with empty status.

Restore the applicable ordinary evaluator checks for submission quantity, execution/confirmation sequence, required final cash observation, intermediate cash movement and terminal thresholds. Apply funded STUCK at the strategy's new-day decision point.

Also enforce that the sampled audit is after the applicable slot boundary. A `close` request currently returns OK at 08:31 CT. Preserve the separate Sunday evening startup exception.

### 6. Preserve trustworthy history across checks and recovery

`live_watch/live_eval.py:515–537, 649–684, 849`

- Deleting the local masked-log cache while retaining `state.json` permits a changed VPS history to be accepted on a fresh offset-zero read. Reject incomplete cache pairs and verify a saved digest of the local masked cache.
- A historical manual handoff permanently causes ATTENTION after an otherwise healthy, authorized restart. Keep historical identity validation, but restrict the manual-transition veto to the current run.

I reproduced both behaviors. The latter defeats the documented recovery/restart procedure.

### 7. Report notification failures honestly

`live_watch/live_check.sh:242–258`

When `wake.sh` fails after a successful evaluation, the runner still prints `LIVE OK` and subsequently exits 1. Replace that outward result with `LIVE ATTENTION ...: session notification failed`, preserve the reminder and failure evidence, and test a failing wake stub. Ensure evidence-directory creation and write failures also produce a sanitized ATTENTION.

## Handoff review

`handoff/manual_on_live.ps1` and `manual_release_live.ps1` correctly preserve the essential protocol.

| Step | Finding |
|---|---|
| Request gate | Matches DEMO and RECOVERY §2 |
| CreateNew, flush, dispose | Correct ordering |
| Accepted stopped-log digest | Preserved through same-console `-CheckStop` |
| Existing exclusive instance lock | Correct |
| Heartbeat stillness | Full 20 seconds, with additional byte verification |
| Release gate | Stronger than DEMO, correctly held through removal |
| Removal | Only the verified `.manual` switch is removed |

One small Windows sharing correction is warranted at `manual_on_live.ps1:49`. Replace `ReadAllLines` with the watcher's shared-read pattern including `FileShare.Delete`. Otherwise, a simultaneous strategy `File.Replace` can fail during emergency discovery.

I found no order API, desktop notification, automatic row switch-off or undocumented strategy-file write in either production tool set.

## Saturday setup corrections

All three documentation diffs match their originals exactly. Five hunks verified.

- **`RUNBOOK_live_watch.md:85`** — use an absolute `LIVE_ENV` path in the systemd service. The suggested `~/.config/...` value remains literal and causes `config missing`.
- **`INSTALL_LIVE.diff` and `RECOVERY.diff`** — supersede the old C4 instructions in INSTALL §6B check 10 and RECOVERY lines 56–58 for v44/v5. They currently instruct the owner to stop on the newly permitted startup pair. Update the handoff guide's funded reference to v5.
- **Shutdown instructions** — distinguish keeping NinjaTrader open for the emergency request and stopped-row checks from closing NinjaTrader before any durable-record replacement, as INSTALL §6C requires.
- **Shortened days** — the 23 December morning reminder works, including on SSH failure. If first activation is Wednesday after 08:31, explicitly check the calendar before enabling monitoring so the 24 December reminder is not missed. Replace INSTALL §6C's older “supervise or disable” alternative with the owner's mandatory switch-off decision.

## Verification

- Both supplied suites require writable temporary directories, which this sandbox denies. I could not rerun them. The supplied results record 15 watcher tests and 84 handoff calls passing.
- I independently ran read-only Python fixture checks, PowerShell masking checks, PowerShell syntax parsing, shell syntax checks and dispatcher checks with a no-op child. All five permitted dispatcher test requests passed and all 18 disallowed requests were refused.
- All nine recorded watcher checksums matched.
- Windows NTFS sharing, installed OpenSSH restrictions and actual NinjaTrader acknowledgment remain host-side verification items.

No files were changed, no network was used and no other agents were started. Apply the fixes once and confirm them with regression tests. This review grants no live-trading authorization.

RESULT: LIVE TOOLS READY AFTER FIXES