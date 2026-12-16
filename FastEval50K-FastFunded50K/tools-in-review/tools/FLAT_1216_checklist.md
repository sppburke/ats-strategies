# Supervised empty-schedule qualification on DEMO

Use only after A0 and A1 in the [runbook](RUNBOOK_cal.md). Use the same Bash session, tools folder, Chicago evening and staged build. These are four separate checkpoints. Run each once. Stop on any ambiguity, nonzero status, missed evidence or absent PASS. Use the appropriate supervised abort procedure. Never invoke the underlying switches by hand to continue a failed checklist.

## A2 · Prepare

From the project folder, after the launcher exits successfully, verify the approved build, baseline and new installation receipt independently. Keep the session exclusive. Disable all test overrides.

```bash
set -euo pipefail
umask 077
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
unset CAL_MOCK_DIR CAL_JOB CAL_GUARD CAL_MASK CAL_EVIDENCE CAL_SETUP_EXPIRES
H="$PWD/tools"
EVENING=$(date +%F)
DAY=$(date -d "$EVENING +1 day" +%F)
I="$H/install_next/$EVENING"
E="$I/flat_evidence"
test "${BUILD:?retain the A0 selection}" = "$(sed -n 's/^BUILD=//p' "$I/target.env")"
test "${FLAT_OFF_MODE:?retain the supervised selection}" = owner
MVID=$(python3 "$H/install_next/pins.py" seed "$I" "$BUILD")
bash "$H/flat_steps.sh" setup "$EVENING" "$BUILD"
```

Require the intended evaluation settings, DrillOnly true, no time, side 1, one MNQ MAR27, balance 50565.08, the same identified disabled editor before save, and an independent 271-row OFF inspection. The other DEMO row is VORB Open. An unexpected form or menu, unavailable UI Automation control, failed save or unknown queue state ends the test.

## OFF at A8 and A12

Use the owner mode described in [section A](RUNBOOK_cal.md) for this installation. Keep the terminal interactive. Do not touch the desktop during the job. When the wrapper reports the remaining time, independently confirm that the queue is clear and the exact connected account, row, audit, log and independent exposure evidence remain safe. Require the original gate and the acknowledged switch for A8, then that same gate and no switch for A12. If all checks hold, turn the row off by hand once and type `OFF` before expiry. Do not proceed if anything changes. The last Windows audit in this mode is the preflight audit. The wrapper separately verifies the disabled row and the actual shutdown.

## Independent cash evidence for both runs

Before each enable start a separate continuous capture from the owner's independent Simulation account-event ledger or recorder, including an initial USD cash snapshot. Keep it running through the final stopped account check for that run. Preserve the original account identity, feed sequence, source count, UTC interval, cash snapshots and raw export under restricted custody. Review every intervening cash change and any disconnect, rollover, fee, attachment, order, execution or position change. Confirm the native event sequence has no gaps, and independently verify the start and end snapshots. A feed gap, uncertain completeness or any transient change ends A, even if the final balance has recovered.

Supply a masked transcription of that export as `$E/R1.csv` and later `$E/R2.csv`. This is an input format for `flat_cash.py`. It requires a separate evidence source. The tool cannot establish the completeness of the original feed. Use ASCII CSV, no header, final LF, six fields per row in the following order.

| Field | Required content |
|---|---|
| 1, 2 | DEMO, Simulation |
| 3 | Consecutive export index from 0 including the two snapshots |
| 4 | BEGIN, then one USD-CashValue row per original event, then END |
| 5 | Complete UTC timestamp ending in Z, in order, spanning startup through stop |
| 6 | Actual cash as recorded to cents. Every value must equal 50565.08 |

Retain every event including repeats. A zero-event export needs independent proof of uninterrupted capture. Never create a synthetic pair of snapshots, reconstruct from heartbeats or omit an event. Check transcription against the original count and times. The checker records the count and digest. SE separately checks every logged USD CashValue sequence and amount.

## A3 through A9 · First run

Start the first independent capture. At or after 17:00 Chicago, on the verified next session, run the following block.

```bash
bash "$H/flat_steps.sh" first "$EVENING" "$BUILD"
R1=$(sed -n 's/^VERDICT flat_start: PASS | run //p' "$E/A4.se")
REQ=$(sed -n 's/^Request started UTC //p' "$E/A6.request")
AUD7=$(sed -n 's/^accepted audit .*: //p' "$E/A7.se")
REL=$(sed -n 's/^A10 release argument (log lines:digest): //p' "$E/A8.se")
printf '%s\n' "$R1" "$REQ" "$AUD7" "$REL"
```

- A3 requires fresh ACCOUNT, exclusion of old authority under the old lock, empty new DEMO inventory and one enable with independent ON inspection. Only in supervised A may a person dismiss the exact informational Order Confirmation during the wrapper's 45-second wait. The exact interrupted transcript, zero remaining windows and fresh ON inspection must all pass. No automatic rollback or automated dialog response.
- A4 and A5 require `flat_start`, independent FLAT and another successful two-sample evaluation on the same run after reconciliation. Require the current run's exact session date, cash 50565.08, zero model and daily result, floor −2000.00, room 2000.00 and trading status. The wrapper records FLAT completion plus two seconds and requires both new successful dispatches strictly after it and the prior audit, with the same run, log prefix and record. Verify active contract, loaded module, zero exposure and clean history. A rollover invalidates earlier qualification. Stop for a new approved qualification if the date changes after the checkpoint. An unscheduled startup deferral requires the documented live-connected Connecting pair and a single explicit clearance. No other connection exception qualifies.
- A6 and A7 require a new gated request, completion evidence and `handoff_ack --run "$R1" --request-utc "$REQ"`. The wrapper uses the precise Windows start time. The A6 job records the new switch and gate identities under the gate. Any pre-existing switch, missing gate or replacement disqualifies the attempt.
- A8 and A9 bind the accepted A7 run, build, loaded module, audit, request and full history. Require fresh advancing flat proof before the single OFF, independent OFF inspection, stationary `stopped --run "$R1" --expect-recovery False --route r1 --min-audit "$(cat "$E/flat_a8/latest")" --accepted-active "$E/flat_a8/sr"` and twice-observed stopped FLAT bound to `$E/A8.json`, R1 and REL. Require the full accepted log followed by only the matching final stop. Stop the capture and provide R1.csv only after these pass.

## A10 through A12b · Release and second run

Require accepted R1 evidence, a clean queue and continued independent coverage. Start the second cash capture **before** this block.

```bash
python3 "$H/flat_cash.py" "$E/R1.csv" "$E/A8.sr" "$R1"
bash "$H/flat_steps.sh" second "$EVENING" "$BUILD"
R2=$(sed -n 's/^VERDICT clean_restart: PASS | run //p' "$E/A11.se")
AUD11=$(sed -n 's/^accepted audit .*: //p' "$E/A11.se")
A12=$(sed -n 's/^A10 release argument (log lines:digest): //p' "$E/A12.se")
printf '%s\n' "$R2" "$AUD11" "$A12"
```

- A10 checks R1.csv and repeats stopped FLAT. The wrapper generates `A10.ps1` from the accepted A8 proof. Under the exclusive instance lock require the same complete inventory, hashes and file identities 20 seconds apart. Remove only the verified, open switch by handle and verify all other files including the gate again before enabling. The standalone release template refuses an unbound request. Never repeat the release.
- A11 enables once with the supervised notice rule. Require the unchanged R1 history and gate, a distinct R2 on the same module, `clean_restart --prev-run "$R1" --prev-route r1`, new FLAT and successive successful audits after reconciliation including any rollover.
- A12 and A12b bind the A11 evidence and require no HOLD, safety fault or switch transition. For both OFF jobs require unchanged account, full log and record, and the accepted or a newer completed heartbeat at dispatch. Keep `latest` and `heartbeat` for the final Windows check. If the frozen audit equals it, require the same heartbeat bytes. Otherwise require a newer successful dispatch. Require independent inspection, `stopped --run "$R2" --expect-recovery False --route r2 --min-audit "$(cat "$E/flat_a12/latest")" --accepted-active "$E/flat_a12/sr"` and stopped FLAT using the accepted A12 count, raw SHA256 and complete `$E/A12.json` evidence. End the second capture and supply R2.csv.

## A13 · Remove the disabled row

```bash
python3 "$H/flat_cash.py" "$E/R2.csv" "$E/A12.sr" "$R2"
bash "$H/flat_steps.sh" finish "$EVENING" "$BUILD"
test "$(cat "$I/flat")" = "$DAY $R2 $AUD11 $A12 $MVID $BUILD"
```

Require all runs stopped, another pinned FLAT, removal of only the disabled row, and a separate census of 270 rows, zero FastEval50K, VORB Open alone on DEMO and every row off. Require the same A12 inventory and another two-observation stopped FLAT after removal and census. Preserve all evidence. The flat receipt records these checkpoints. It grants no calibration authority.
