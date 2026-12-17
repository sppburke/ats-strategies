# FastEval50K v44 stopped calibration record swap

Use once for the owner's **Simulation DEMO** calibration dated 2026-12-18 on a7-max. The 16 December decisions select Path B and authorize the session to perform §5.2 of [the recovery procedure](../../impl_recrec/PROCEDURE_record_recovery.md). Keep NinjaTrader open. Leave the process, loaded build, charts, timers and connection alone. This tool does not disable, remove, set up or enable a row, operate on orders, or release a switch.

## When to run

1. Require normal, matching B6 shutdown evidence (`cal_fe/run_20261217/cal_b6*_off_result.txt` ending in `SESSION OFF OK: <tag>` with matching `cal_b6*_off_*` receipts for the latest attempt) and **B7 PASS** in `cal_fe/run_20261217/morning_summary.txt` ending in `RESULT: ALL CHECKS PASSED` with matching `B6: SESSION OFF OK: <tag>`. An emergency B6 resolution file (`cal_b6_emergency.txt` or `B6: recorded emergency resolution`) stops the normal swap immediately (`STOP: separate reconciliation`). Require B8's final **`RESULT: FEE MODEL VERIFIED`** line with all three values in `2026-12-08-per-future/reports/R149_cal_evidence.md` (in cash-only mode, `verify_record_recovery.py` requires the entry debit to be established by observed `entry_cash` or the strategy's timestamped `USD CashValue` events). Check the reviewed values and normal one-micro outcome. A missed entry, emergency, other activity, unknown fees or a manual switch requires separate stopped reconciliation.
2. Require M4 complete (`cal_fe/run_20261217/cal_m4_remove_*` — or retry `cal_m4_r<n>_remove_*` — receipts for the latest attempt confirming row removal and `cal_m4*_remove_check.txt`, plus `ROW REMOVED OK: <tag>` if a `_remove_result.txt` receipt is present). The disabled calibration row has been removed. Keep the Control Center available, Simulation connected, all rows disabled, no positions or working orders, and no concurrent operators or automation changing the grid or files. The grid and account checks are snapshots. Keep the machine idle until the final verdict.
3. Prefer Friday 18 December at 16:05 CT after the close. Alternatives are Saturday after 10:30 or Sunday before 15:30 CT. Finish before ordinary setup on Sunday 20 December around 16:45 CT. Scheduling is a session responsibility. The tool does not schedule itself.
4. Stay clear of the entire protected intervals in Chicago time, including both endpoint minutes. Weekdays protect 06:25–06:45, 07:25–07:45 and 08:10–08:30. Saturday protects 09:55–10:20. Allow about 30 minutes for all timeouts. Each call requires silent exit 1 from `guard.sh` and an independent clock and overlap check. The wrapper reserves 1,150 seconds before the write for the swap and follow-up calls. PowerShell also checks the box clock.

## Session command

From `bot/impl_recswap`, with shell tracing off, run only this wrapper.

```bash
bash recswap/record_swap_fe.sh cal_recovery_20261218
```

The tag is fixed. No saved read, pasted proof, fee overrides or account input are accepted. The wrapper resolves the calibration run (`cal_fe/run_20261217`, including its `cal_b6*_off_*` and `cal_m4_remove_*` receipts), B8 report and sibling tools from the documented project layout. Each attempt creates a private `impl_recswap/recswap/receipt-*/` directory. Keep it separate from the immutable B7/B8 evidence. Only share the fixed terminal lines. Even masked receipts contain private history. Never paste file listings, log lines, hashes or proofs into chat.

**Success requires exit 0 and all four lines in order.**

| Output | Meaning |
|---|---|
| `VERDICT PLAN: PASS` | The offline checker reconciled B7 and B8, verified normal matching B6 receipts (excluding emergency B6), and confirmed M4 (`cal_fe/run_20261217/cal_m4_remove_*`). The 17-key plan retains the original 50565.08 baseline, −2000 floor and all four calibration dates. Both current and rollover status allow trading. |
| `GRID CLEAR \| ALL RUNS STOPPED \| SWITCH ABSENT` | All 270 strategies were readable and off, with no FastEval50K on any account and only disabled VORB Open on MNQ MAR27 for DEMO. A fresh pre-write complete account view (`pre_tf.txt`, strict `parse_tf(strict=True)`) confirmed zero positions, zero working orders, unchanged order/execution identities and settled cash matching the plan before the final pre-write full read. The fresh full read matches the marked B7 record, stopped runs, frozen heartbeat, log and five-file inventory. |
| `ARCHIVE AND SWAP VERIFIED` | Under both existing exclusive handles the marked copy, flushed same-directory temporary file and atomic replacement readback all matched their expected SHA-256 values. The record has changed. Wait for the final checks. |
| `VERDICT RECORD_RECOVERY: PASS` | The second fresh full read passed the shutdown and history checks. The checker verified the clean record, unchanged history and cash, flat account and second grid scan. Keep these `impl_recswap/recswap/receipt-*/` files for Sunday. |

The grid job uses the read-only SQLite lookup and scan from `fp_5_remove_old_check.py`, enlarges the Control Center to 1900 × 950 and restores it in a finally block. It inserts the local account name into the canonical marked and planned templates **on the box** and returns only their digests alongside the masked M4 result. The state reader independently hashes the exact bytes it parses. The check-only call before each read validates paths, inventory and both locks, then releases them. It reports `PATHS OK` privately.

The write proof binds the tag, second sample time, current and replacement SHA-256, log and heartbeat SHA-256, confirmed profit and model profit. Daily PnL must equal the model result. The remaining fields are fixed or preserved. The writer rechecks the proof, requiring a read age of 0–120 seconds, and holds the existing `.lock` and `.manual.gate` with exclusive sharing through readback. It creates a new archive directory and copies the original into

```text
Documents\NinjaTrader 8\FastEval50K_archive\cal_recovery_20261218\<stem>.txt.marked
```

Only the active `FastEval50K\<stem>.txt` is replaced. It has 17 LF-terminated lines, UTF-8 without BOM. The stopped log and heartbeat still describe the marked stop. The writer's private `SWAP OK` alone cannot authorize setup.

Real receipt locations: M4 receipts live under `cal_fe/run_20261217/cal_m4_remove_*` (e.g. `cal_m4_remove_check.txt`, `cal_m4_remove_remove.txt`, etc.), and the swap wrapper writes its private receipts under `impl_recswap/recswap/receipt-*/`: `expected_replacement.json`, `m4_rows.txt`, `pre_tf.txt`, `pre_sr.txt`, `post_sr.txt`, `post_tf.txt` and `post_rows.txt` as stages finish. The two digest lines after the inventory and enabled summary in each grid receipt are the marked and replacement hashes, in that order. As required by §7.4, the calibration `state_eval.py stopped` must pass before the swap and exit 3 afterwards with exactly the expected old marker and nonzero pre-trade balance mismatches. The wrapper checks those internally. Both `runs_check.py` calls must pass.

Before Sunday setup repeat the fresh flat view and row checks under §7.5 if time has elapsed. Re-run §7.3 against the accepted `impl_recswap/recswap/receipt-*/expected_replacement.json` and fresh receipts (leaving `cal_fe/run_20261217` immutable). Follow the ordinary runbook for the calendar, fee settings, loaded MVID and START checks. The strategy performs the 21 December rollover itself.

## STOP handling

On **any** STOP, nonzero exit, interruption, timeout or missing confirmation, keep the row absent and do not enable or retry automatically. Wait for outstanding jobs to finish. Preserve receipts and both directories. An earlier `ARCHIVE AND SWAP VERIFIED` means the write completed even if a later check failed. If the write could have been dispatched and confirmation is missing, treat the outcome as unknown. Inspect privately before deciding on any further action.

| STOP reason | Action |
|---|---|
| `tag`, `setup` | Check the exact invocation, deployment paths, dependencies, permissions and local private scratch space. |
| `guard` | Check both clocks, guard status and time remaining. A stale or future proof also stops here. Wait for a clear interval. Discard the proof. If it follows `GRID CLEAR`, the swap's own last check fired: the record is unchanged, but the verified copy `FastEval50K_archive\cal_recovery_20261218\` may already exist, so a rerun would stop at `archive`. Confirm with a masked read that the copy's SHA-256 equals the unchanged record's, rename that folder to `cal_recovery_20261218_guard1` and rerun in a clear interval. **This independently verified guard-interrupted archive rename is the sole exception to the "never rename an archive" rule.** |
| `separate reconciliation` | An emergency B6 resolution file (`cal_b6_emergency.txt`) or `B6: recorded emergency resolution` in `morning_summary.txt` was detected. The normal swap refuses to run; leave the marked record in place and follow separate stopped reconciliation (`RECOVERY.md §§4–6`). |
| `plan` | Review normal B6 (`cal_b6*_off_result.txt` + receipts), B7, B8 (including cash-only entry-debit proof), M4 (`cal_m4_remove_*` receipts), the calibration dates and checker/reader versions. Resolve discrepancies independently. Leave the marked record in place. |
| `grid` | Verify M4, no enabled or ambiguous rows, complete scan, original window restoration, masking and job completion. Never click a row to bypass a failed scan. |
| `paths`, `inventory`, `lock` | Inspect for redirected folders, links, extra or missing files, second stems, manual switches or an active holder. Preserve every file and never force a lock. A switch goes to the separate §6 emergency procedure. |
| `state`, `shutdown`, `history` | Compare fresh timestamps, record, masks, stop lines and signal, both heartbeat samples and log against B7. Resolve any intervening activity or incomplete read before proceeding. |
| `proof`, `changed`, `replacement` | The proof, current bytes, log, heartbeat or prospective bytes failed validation. Investigate differences against the plan. Never hand-build a substitute proof. |
| `archive` | The tag may already exist or the copy may be incomplete. Inspect both locations and check the original digest. Never reuse or overwrite an archive, and never rename an archive except under the sole exception in the `guard` row above (an independently verified guard-interrupted archive copy whose SHA-256 equals the unchanged active record). |
| `write` | Check the verified backup, active record, disk space and any leftover temporary file. Preserve evidence and confirm the actual bytes before further work. |
| `replace`, `swap unconfirmed` | Either record may be active. Compare its hash privately with both reference hashes. A different hash needs separate recovery. Never issue a second swap as a probe. |
| `account view`, `verification` | If `STOP: account view` occurred before `ARCHIVE AND SWAP VERIFIED`, the record is unchanged: resolve any open position, working order, changed history or cash discrepancy before retrying. If it occurred after `ARCHIVE AND SWAP VERIFIED`, treat the installed record as unconfirmed for startup, check the complete Simulation view, order and execution history, cash, grid and §7 verification, and resolve any exposure separately. |

## Undo before any later run

Use only for a reviewed rollback to the original **RECOVERY** state. If a new run, order, execution, cash or history change occurred, or identity is uncertain, stop for a new reconciliation. Never roll back over newer history.

1. Outside guards, reconfirm row absence, flatness, a fresh full masked read, all runs stopped, no switch and unchanged B7 log and frozen heartbeat. Compare the current record to the replacement digest and the untouched archive to the original `record.sha256` in `pre_sr.txt`. Require the same unique stem and regular unlinked files throughout. If the active record already matches the original, leave it alone.
2. Keep NT open and the machine idle. In a private recovery operation on the box, acquire both matching existing handles exclusively as in §5.2. Recheck identity, state and both hashes under the handles. Save a separately verified, non-overwriting copy of the current clean record outside the active folder. Preserve the marked archive.
3. Copy the marked bytes into a unique create-new temporary file in the active directory, flush to disk and verify the original SHA-256. Use `File.Replace` on the active record and verify readback against the original hash before releasing either handle. Leave the log, heartbeat, lock and gate untouched. Stop on any mismatch.
4. Obtain another full masked read and verify the original 17 fields, matching pending signal and stopped run, unchanged log and heartbeat, and `ALL RUNS STOPPED`. Keep the strategy disabled. Undo restores the marker and blocks ordinary setup.

## Offline tests

From `bot/impl_recswap` run the commands recorded in [TEST_RESULTS.txt](TEST_RESULTS.txt). The tests use local PowerShell, a temporary synthetic home inside this folder, stub transports and clocks, and copies of the project checkers. They never run either production transport.
