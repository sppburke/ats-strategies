# FastEval50K flat tests A2–A13 · Sunday 20 December 2026

This is the authoritative procedure after A1 in [RUNBOOK_fe.md](RUNBOOK_fe.md). Use the simulated DEMO account on the Simulation connection only. All times are CT. Supervise each step directly. Run **one Bash block at a time**, require exit 0 and check the stated evidence before continuing. Never repeat a step to replace evidence. From A3 onward, any failure, exit 3, timeout, missing evidence or uncertainty means **stop and follow A-abort in the runbook immediately**. No ordinary handoff on that route.

## After A1 passes

Require Friday's retained A1, the separately authorized stopped swap and Sunday's fresh pre-setup verification in the runbook. Set SWAP to the absolute path of the single verified receipt directory. The first source verifies the seven wrapper files and binds them in `1218_recovery_v1.json`. Re-source with the same directory after a shell change. Check the manifest before resuming. No wildcard selection, fresh start or calibration replay.

```bash
source /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/flat_env_1220.sh "$SWAP"
```

Require a successful source. It sets `B` to the bot directory, `I="$B/install_fe"`, `H="$B/rehearsal_fe"`, `C="$B/cal_fe"`, `CH="$C/tools"` and trading date `DAY=2026-12-21`. It reads `BUILD=v45` and `TAG=1218` from `$I/target.env` and `MVID` from `$I/10_loaded_mvid.txt`. Never reseed it or use the DLL file ID.

- `SR` takes a new complete read with empty SINCE. On success it sets `SR_FILE="$f"` to the private `$H/1218_sr_<step>_<HHMMSS>.txt`. Keep each SR and its SE together in the same shell. `SE` consumes that read once. Require the exact stage's `VERDICT …: PASS | run …` and exit 0.
- The helpers save the values described below in `$H/1218_flat.env` and restore them on source. The two saved startup paths are for connection diagnostics and P3. Never reuse a read for another SE.
- `flat_receipt` saves masked command receipts in `$H`, each named `1218_<step>_<HHMMSS>.txt` with the step argument shown below. Inspect each file it names. Require first line `command exit 0` and the step's evidence. Keep failures, all SRs, row receipts and underlying reconciliation detail for readiness F. Each step updates `1218_flat_1220.json` with the 1218 and 1220 filenames and SHA-256 digests. The underlying scripts use the actual Sunday CT date. Require one unique receipt per step. Read each wrapper file privately to see the command output.

## A2 · Set up the disabled flat row after Sunday 17:00 CT

```bash
flat_receipt a2_setup bash "$H/row_setup.sh" flat 50565.08 - 1
```

Wait for `ROW READY (disabled): flat`. If setup fails or is uncertain, stop before enabling. The clock alone never authorizes A3.

## A3 · Switch on at or after 17:00

```bash
flat_receipt a3_enable bash "$H/enable_row.sh" flat
```

Require `ROW ON: flat` and `INSPECTION OK` with 271 rows, FastEval50K row 1 on and all others off. Only the documented Order Confirmation interruption handled by the helper is allowed. Its rollback blocker list may include up to two Chart - ES MAR27 and one Chart - NQ MAR27 before the notice. Any other ending means possibly enabled. Go to A-abort immediately.

## A4 · Verify the first recovered startup

```bash
SR a4 && SE recovered_start --mvid "$MVID" --build "$BUILD"
```

Require the pinned build and loaded module immediately before the only new startup following the full stopped v44 prefix through marked R3 and no drill. Check the following in the read and verdict.

- Session close enabled at 30 s, tick 0.25, point value 2, fees unknown, MaxMicros 1, quantity Strategy and brackets PerEntryExecution.
- Startup stateOk, connected, flat and no recovery. Live on MNQ MAR27, start 50565.08, active contract True and evaluation mode before the watchdog starts.
- Clean 17-key record with all four dates equal to `$DAY`. Require the single Dec 18 prior confirmed close at −22.38, cash 50542.70, confirmedProfit and modelProfit −22.38, dayPnl 0, floor −2000, room 1977.62, empty status and pending fields, recoveryRequired 0. Require those same balances through A12b. Fresh ordered samples at least 7 s apart with advancing audits and flags T/F/F/T/T/F.

SE saves the full run ID after `| run` as `R1` and the successful SR path as `A4_FILE`.

```bash
SR_FILE="$A4_FILE"
flat_receipt diag4 python3 -I "$C/diag_conn.py" "$SR_FILE" "$R1"
```

For both A4 and A11 require no startup HOLD and diagnostic exit 0. Under inherited v45 C4, `CONNECTING AT START: yes` is acceptable with exit 0 for the documented deferred and cleared pair. Unknown (2) and connection problems (3) fail.

## A5 · Reconcile while flat

```bash
flat_receipt a5_reconcile bash "$H/reconcile.sh" RECOVERED_FLAT "$DAY"
```

Require 12 historical orders, 7 executions, no position, no working order, cash 50542.70, `new executions 0, new orders 0` and `RESULT: RECONCILED` here, at A9 and at A12b.

## A6 · Request manual handoff

```bash
flat_receipt a6_manual_on bash "$H/box_ps.sh" "$H/manual_on.ps1" 60
```

Require exactly one `Request creation completed at <timestamp> UTC for …` line. The wrapper saves that receipt's timestamp as `REQ`, including all seven fractional digits and the final Z.

## A7 · Verify acknowledgment

```bash
SR a7 && SE handoff_ack --run "$R1" --request-utc "$REQ"
```

Require the switch present, exactly one MANUAL ON for R1 on DEMO.manual after the request and before both samples, flags T/T/T/T/T/F, a clean baseline and no reservation. SE saves the timestamp on its `accepted audit (the next stop's --min-audit)` line as `AUD7`.

## A8 · Switch off and verify R1 stopped

```bash
flat_receipt a8_disable bash "$H/disable_row.sh" flat_a8
```

Require `ROW OFF: flat_a8` before reading state.

```bash
SR a8 && SE stopped --run "$R1" --expect-recovery False \
  --route r1 --min-audit "$AUD7"
```

Require the manual-recovery HOLD alone and switch present. The valid frozen heartbeat must precede R1's stop, show held/manualHold True and have an audit at least AUD7. Require stateOk and validated True, no pending signal, a clean record and no later log line. SE saves `<lines>:<sha256>` from its `A10 release argument (log lines:digest)` line as `REL`.

## A9 · Reconcile while stopped

```bash
flat_receipt a9_reconcile bash "$H/reconcile.sh" RECOVERED_FLAT "$DAY"
```

Apply the A5 checks before release.

## A10 · Release under the exclusive lock

```bash
flat_receipt a10_release bash "$H/box_ps.sh" "$H/manual_release.ps1" 90 "$REL"
```

The log must match A8's count and digest and end with R1's stop throughout the 20 s still check. Require `removed: DEMO.manual while holding the instance lock` and `gate kept: True | lock kept: True`.

## A11 · Start the same empty schedule again

```bash
flat_receipt a11_enable bash "$H/enable_row.sh" flat_a11
```

Apply the A3 inspection rules and require `ROW ON: flat_a11` before the read.

```bash
SR a11 && SE clean_restart --prev-run "$R1" --prev-route r1 \
  --mvid "$MVID" --build "$BUILD"
```

Require R1's clean route r1 stop, no trade activity, only the expected preamble before the new startup, and no switch transition in the new run and no second rollover. SE saves its full PASS run as `R2`, its accepted audit as `AUD11`, and the successful SR path as `A11_FILE`.

```bash
SR_FILE="$A11_FILE"
flat_receipt diag11 python3 -I "$C/diag_conn.py" "$SR_FILE" "$R2"
```

Apply the A4 diagnostic checks. Keep both startup paths for P3.

## A12 · Switch off and verify R2 stopped

```bash
flat_receipt a12_disable bash "$H/disable_row.sh" flat_a12
```

Require `ROW OFF: flat_a12` before reading state.

```bash
SR a12 && SE stopped --run "$R2" --expect-recovery False \
  --route r2 --min-audit "$AUD11"
```

Require no MANUAL ON, HOLD or switch, frozen held/manualHold False and audit at least AUD11. Keep A8's REL unchanged.

## A12b · Reconcile the final stopped state

```bash
flat_receipt a12b_reconcile bash "$H/reconcile.sh" RECOVERED_FLAT "$DAY"
```

Apply the A5 checks and require cash 50,542.70 and a clean record.

## A13 · Remove the disabled flat row once

```bash
flat_receipt a13_remove flat_remove
```

Require `rows 271 -> 270; every other row unchanged and off`, only VORB Open / MNQ MAR27 off on DEMO, no timeout and the job's own last nonempty line `[exit 0]`. The recorded removal had no confirmation prompt. Leave any dialog open, stop and report in the session. Never retry an uncertain removal. On success retain R2 as the full predecessor run for separately authorized delayed ordinary setup, with route `r2`. Keep the final manifest. Leave the row absent.
