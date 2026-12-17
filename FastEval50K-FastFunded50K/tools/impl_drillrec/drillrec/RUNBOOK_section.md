### Install the stopped D1 or D2 record

After the successful POST and independent review above, keep NinjaTrader open on Simulation, the exact DEMO row disabled and all other rows off. Reconfirm flatness and zero working orders. Keep exclusive supervision and the machine idle through verification. Stop on any intervening change. Run the following once in the foreground for this drill. Use the original `$R` under `$D`, with shell tracing off. Never chain this command to a watch, poll or POST.

~~~bash
bash "$B/impl_drillrec/drillrec/record_install_drill.sh" "$R" || exit $?
~~~

**Require exit 0 and exactly `DRILL INSTALL VERIFIED`.** Check the same sole line in `$R/record_install/result.txt`. This confirms the stopped run, the verified archive copy, atomic replacement, matching readback SHA-256 and a second full state read checked against POST. The installer also ran `baseline.py verify` on the record fields from that read. Keep the existing independent `installed.state` read and verification immediately below. Both commands must succeed before any release. A terminal `PASSED` or `FAILED` record requires review and blocks further drill setup.

- For `D1_FLAT` and `D2_FLAT_BRACKET` the switch must be absent. For `D1_OPEN_HELD`, `D1_OPEN_HANDOFF`, `D1_OPEN_UNHELD` and `D2_OPEN_PROTECTED` require the verified normal handoff, bracket exit and same-stem switch still present. D1 requires the acknowledged transition. D2 installs the switch after shutdown. Leave the switch in place for the separate A10 procedure below.
- Allow at least ten minutes clear of guards. The wrapper requires a silent guard exit 1 and projects the runtime before each call. It reserves 600 seconds at the first call and 350 seconds before the write. The writer rechecks the box clock, proof age and NinjaTrader at the commit point.
- Keep `$R/record_install/` private. `before.txt` binds the full run and pending signal to the fresh sample time and marked, expected, log and heartbeat hashes. Its presence alone leaves the outcome unknown. `readback.state` contains the checked record fields and digest. Report only the fixed verdict or STOP reason in the session. Never share names, paths, IDs, hashes, logs or the transport argument.
- The original bytes remain under `Documents\NinjaTrader 8\FastEval50K_archive\drill_<D1|D2>_<EVENING>_<run8>\` as the single same-stem copy with suffix `.txt.marked`. Use the hyphenated CT evening from `drill.env` and the first eight characters of the stopped run. The replacement keeps the original account line on the box, uses UTF-8 without BOM and ends each of the 17 lines with LF. The log and frozen heartbeat still describe the marked stop.

**On any STOP, interruption, extra output, missing receipt or failed independent read or comparison**, keep the row disabled and preserve the switch, active record, archive and all evidence. Withhold release, removal, restart and D2. Report in the session and ask the owner. Never rerun to find out what happened. Wait for any outstanding operation to finish. When dispatch is possible, privately identify the active bytes by comparison with both reference hashes before deciding on any recovery. Exit 2 indicates usage, 7 a guard refusal and 9 another refusal or unconfirmed result.

| Reason after `STOP:` | Action under the stop rule |
|---|---|
| `folder`, `setup` | Check the exact invocation, original run directory, sibling tools, local permissions, idle POST and watch locks and any prior attempt. Preserve any existing receipts. |
| `run`, `route` | Review the environment, dates, full run, fault stamps, qualification, end code, request and handoff. Resolve conflicting authority independently. |
| `stopped` | Reconcile the final state, stopped verdict, predecessor, build, schedule, reservation, signal, frozen heartbeat and all runs. |
| `settlement`, `post` | Review the switch-off receipt, inspection, flat view, successful summary, A10 digest, unique reconciliation, fees, arithmetic, history and replacement. Never edit evidence to pass. |
| `guard` | Check both clocks, protected windows and the 0–120 second proof age. A commit refusal can leave a verified archive with the marker still active. A later read can also be blocked after replacement. Preserve both locations. |
| `nt`, `paths`, `inventory`, `lock` | Check for exactly one running NinjaTrader, redirected Documents, links, extra or missing files, incorrect switch presence and active holders. Never force locks or move a switch. |
| `plan`, `state`, `evidence` | Check transport and masking, the two reference digests, fresh sample times, all POST fields, the full log and unchanged local inputs. Preserve any partial receipt. |
| `proof`, `changed`, `replacement` | Compare the proof inputs, current bytes, heartbeat, log and prospective record against POST. Never construct a proof by hand. |
| `write`, `archive` | Check space, leftover staging files, archive collisions, original and staged hashes and any late file change. Never reuse, rename away or overwrite an archive. |
| `replace`, `install unconfirmed` | Either version may be active. Check the active and archived hashes privately. An unknown digest needs separate stopped reconciliation. |
| `readback`, `verify` | The writer reported success. Treat settlement as unverified. Check the fresh read, record comparison, history, switch and receipt integrity before any further decision. |

**Undo only after owner review and before any later run or change to orders, fills, cash or history.** Undo restores RECOVERY and blocks startup. It never releases a switch.

1. Outside guards, reconfirm the same disabled row, flat account, zero working orders, exact run, all runs stopped, unchanged log and frozen heartbeat, original switch state and unique unlinked inventory. Check the archive against `marked.sha256` in `before.txt` and the active record against `replacement.sha256`. If the marker is already active, leave it alone. Stop on any other discrepancy.
2. In a reviewed private operation on the box, keep NinjaTrader open and take both existing same-stem `.lock` and `.manual.gate` handles exclusively. Recheck all evidence and hashes under both handles. Save and verify a separate, non-overwriting copy of the current clean record outside the active folder.
3. Copy the untouched archived bytes to a unique create-new temporary file beside the active record. Flush to disk and compare its SHA-256 to the marked digest. Recheck the guard and active digest immediately before `File.Replace`. Verify the restored hash before releasing either handle. Keep the archive, switch, gate, lock, log and heartbeat intact.
4. Obtain a fresh full masked read and verify all 17 original fields, the exact pending signal, unchanged stopped run, log and heartbeat and `ALL RUNS STOPPED`. Leave the row disabled and report the result privately.

**After a successful installation only**, run the independent installed-record check below now.
