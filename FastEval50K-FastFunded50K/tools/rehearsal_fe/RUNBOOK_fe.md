# FastEval50K installation and flat tests (DEMO, Simulation connection only)

Set `DAY` to the evening session's trading date. For example, a Thursday 17 Dec install uses `DAY=2026-12-18`.
`TAG` is the install day in CT (MMDD, e.g. `1217`), written by A0 in `I/target.env`. End after A13 or A-abort.

    B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
    H=$B/rehearsal_fe
    I=$B/install_fe
    OLD=$B/rehearsal

All times CT. H, I and OLD below stand for those directories. J = `bash /mnt/data/orderflox-research/box/a7/job.sh <script> <timeout>` piped through the key mask and
`sed -E 's/DEMO[0-9]+/DEMO/g'`; a job passes only if its LAST non-empty line is `[exit 0]` (job_ok). SR = `bash H/box_ps.sh
H/state_read.ps1 90 "<since, box clock>" > f` (use `$H/${TAG}_sr_<step>_<HHMMSS>.txt`, a new file each time; it counts only when box_ps.sh exits 0). SE = `python3
H/state_eval.py <stage> f --day $DAY ...`. R105 7.11.3: every SE, abort and emergency checks included, reads a fresh SR that
succeeded; an SR file is never reused. BUILD and the module id: `BUILD` in I/target.env and the LOADED module id in I/10_loaded_mvid.txt (step 10; NinjaTrader runs its own in-memory compilation, so the id in I/05_mvid.txt, read from the DLL file, differs: 15 Dec 16:11). install_fe.sh seeds I/10_loaded_mvid.txt from this install's FIRST Analyzer attempt (exactly one Output line `FastEval50K <BUILD>, module <id>, Calculate=OnBarClose`, BUILD from I/target.env) and never reseeds it; that id is used for A1, A4 and A11, and any other id at A4/A11 is a FAIL (A-abort).
Account printed as DEMO only. Direct, continuous supervision throughout; no step starts before the previous one passed.

SE verdicts: `PASS` (exit 0); `FAIL` (exit 1); for the stopped stage also `STOPPED, RECOVERY UNRESOLVED` (exit 3): the run gave up
submission authority (its own stop line, heartbeat frozen) but its stop line, record or heartbeat does not show the expected
settlement. Exit 3 is never a pass. R113 F6: in section A every FAIL, every exit 3 and every unsuccessful or uncertain step goes to
A-abort and only there (never to B or C); section C belongs to section B. Each SE prints what the next step needs: an active stage
prints `accepted audit (the next stop's --min-audit): <time>`, a stopped stage prints `A10 release argument (log lines:digest): <n>:<sha256>`.

## A. Install and flat tests

| # | Step | Command | Pass when |
|---|---|---|---|
| A0 | Stage the approved build before A0a. Log the choice in LOG.md first. | `bash I/stage_fe.sh v44` (also v43, v41, v40 and v39). For v44 fill `V44=<sha256>` in `I/pins.env` after review. Empty refuses. | `src = <BUILD>` and the installer's header test ends `INSTALL <TAG> DONE ...` with no STOP. I/target.env holds NEW equal to the reviewed hash (v44/v43/v41/v40 from pins.env or v39 `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a`), CHECK `FastEval50K <BUILD>, module `, BUILD and TAG. |
| A0a | Predecessor state by 15:30, outside the guard windows. REF is the last successful full FastPass50K read taken **after Wednesday's sequence ended**. **If Wednesday ended by A-abort or there is no such read, stop. The owner decides.** | Use the unchanged OLD tools for a fresh full read of `Documents\NinjaTrader 8\FastPass50K`. Set `f` to a new file and run `bash $OLD/box_ps.sh $OLD/state_read.ps1 90 "" > "$f"`. Only on exit 0 run `python3 $H/a0a_check.py "$f" "$REF"` and `python3 $OLD/runs_check.py "$f"`. | `A0A STATE UNCHANGED` (same key lines in order, including record, both heartbeat samples, log count, digest, termination and identity counts, same log lines, only box times may differ and must be at least 7 s apart) and `ALL RUNS STOPPED`. Otherwise stop and refer to the owner. |
| A0b | Remove any remaining DEMO FastPass50K row by 15:50. The two classes have independent instance locks. | Only if present, J `H/fp_5_old_class_remove.py 300`. In either case run both complete scans, J `H/fp_5_old_class_check.py 300` then J `H/fp_5_remove_old_check.py 300`. | If removed, rows 271 -> 270, every other row unchanged and off. Both checks pass, with `DEMO FastPass50K rows: 0` and `DEMO FastEval50K rows: 0` respectively, each `enabled accounts: []` and only VORB Open / MNQ MAR27 off on DEMO. Step 1 repeats both. Anything else stops installation. |
| A1 | Install (start 16:00-16:50) | `bash I/launch_fe.sh` (started before 16:00; runs `I/install_fe.sh` once at 16:00:15) | every step (job_ok and whole-pipeline status on every producer); step 4 prints the SHA-256 of FastPass50K.cs (v33, v32 or v31), leaves it in place and adds FastEval50K.cs alongside it (keep NEW unchanged or replace only an earlier build pinned as V43, V41 or V40 and append its hash to `04_fe_replaced_sha256.txt`). Compile and DLL checks require `FastEval50K <BUILD>, module ` and `NinjaTrader.NinjaScript.Strategies.FastEval`; exactly one DLL file module id (`05_mvid.txt`, recorded only); `SNAPSHOT OK` (Strategies/FastEval50K.cs = NEW, Strategies/FastPass50K.cs = step 4 hash, DLL = step 5) and `PF PICKER OK` for FastEval50K; NinjaScript Output open (step 10); runner started and `alive after wait: 0`; before each attempt `OUTPUT CLEARED` (Output 1 cleared and free of any "FastEval50K v" line, R107 2.1); both `META: OK`, which includes every queued setting read back in the property grid and (R105 7.11.1) the loaded build: the Analyzer run's own output holds exactly one `FastEval50K <BUILD>, module <the loaded module id, I/10_loaded_mvid.txt>, Calculate=OnBarClose`; after each attempt `log acquired: True` and `relevant error lines: 0` over the complete NinjaTrader log window (R107 2.2); both comparisons exit 0 with `RESULT: IDENTICAL`; step 12: a fresh `reconcile.sh ACCOUNT` = RECONCILED (nine orders, five executions, no position or working order, $50,565.08), then `DEMO files now: 0` in `Documents\NinjaTrader 8\FastEval50K` (any `DEMO.*` file stops the install). Print the old FastPass50K DEMO names and byte sizes and leave all files in place; step 10 additionally prints `first baseline attempt pinned for the loaded module id: <attempt>` and `loaded module id seeded from this install's first attempt (...): <id>` (R123 I2) |
| A2 | Flat row (no drill time) | `bash H/row_setup.sh flat 50565.08 - 1` | `ROW READY (disabled): flat` |
| A3 | Switch on, not before 17:00 CT (the reopen; R109 2.12.1) | `bash H/enable_row.sh flat` | `ROW ON: flat` (only the documented Order Confirmation interruption accepted; v16: its line 7 may also list the known chart titles 'Chart - ES MAR27' (at most twice) and 'Chart - NQ MAR27' (at most once) in front of the notice, as on both 15 Dec enables; notice acknowledged; `INSPECTION OK`: 271 rows, FastEval50K row 1 on, every other row off). Any other ending = possibly enabled: A-abort at once (R113 F6) |
| A4 | Clean flat startup (after 17:00) | SR (no SINCE: the whole new log) and only if it succeeded: SE `flat_start --mvid <id> --build <BUILD>` | VERDICT PASS (exactly one build line `FastEval50K <BUILD>, module <id>, Calculate=OnBarClose`, immediately before this run's startup line; no drill line; settings exactly: session close enabled=True, 30 s, tick 0.25, point value 2, fees unknown; MaxMicros 1, quantity Strategy, brackets PerEntryExecution; startup: stateOk, connected, flat, no recovery; live on MNQ 03-27, start 50565.08, active contract True, evaluation, before its watchdog start; 17-key record, clean; dates $DAY; samples at least 7 s apart, fresh, ordered, advancing, flags T/F/F/T/T/F); write down run R1 |
| A5 | Flat reconciliation | `bash H/reconcile.sh FLAT $DAY` | `RESULT: RECONCILED` (job_ok) |
| A6 | Handoff request | `REQ=$(date -u +%Y-%m-%dT%H:%M:%SZ)`; `bash "$H/box_ps.sh" "$H/manual_on.ps1" 60` | `Request creation completed ...` |
| A7 | Acknowledgment | SR; SE `handoff_ack --run R1 --request-utc $REQ` | VERDICT PASS (switch present; R1's whole switch history is exactly one MANUAL ON for R1 after REQ, before both samples, on DEMO.manual (R113 F3); flags T/T/T/T/T/F; record still the clean baseline; no reservation); write down AUD7 = its `accepted audit` |
| A8 | Stop | `bash H/disable_row.sh flat_a8`; SR; SE `stopped --run R1 --expect-recovery False --route r1 --min-audit <AUD7>` | `ROW OFF`; VERDICT PASS (R110 route r1: R1's one MANUAL ON, the manual-recovery HOLD alone, the switch still present, frozen held/manualHold True with its audit after the handoff; R1's own stop line with no pending signal, stateOk and validated True; heartbeat frozen, valid, written before the stop line, its audit not older than AUD7; nothing logged after the stop; record clean); write down REL = its `A10 release argument` |
| A9 | Reconcile while stopped | `bash H/reconcile.sh FLAT $DAY` | `RESULT: RECONCILED` |
| A10 | Release | `bash "$H/box_ps.sh" "$H/manual_release.ps1" 90 "$REL"` (R113 F5: REL = `<log lines>:<log sha256>` from A8's SE; under the exclusive lock the log must still have exactly that many lines and that SHA-256 digest, end with R1's stop line, and keep both through the 20 s still check) | `removed: DEMO.manual while holding the instance lock`; gate and lock kept |
| A11 | Clean empty-schedule restart | `bash H/enable_row.sh flat_a11` (anything but `ROW ON` = A-abort); SR; SE `clean_restart --prev-run R1 --prev-route r1 --mvid <id> --build <BUILD>` | VERDICT PASS (R1's one clean stop with no pending signal, the preamble boundary; R1 followed route r1: one MANUAL ON, no OFF, the manual-recovery HOLD alone, no entry, order, execution, exit or booking line; nothing but the legitimate preamble since R1's verified stop; no switch transition in R2); write down run R2 and AUD11 = its `accepted audit` |
| A12 | Stop again | `bash H/disable_row.sh flat_a12`; SR; SE `stopped --run R2 --expect-recovery False --route r2 --min-audit <AUD11>` | `ROW OFF`; VERDICT PASS (route r2: no MANUAL ON, no HOLD, no switch, frozen held/manualHold False) |
| A12b | Final stopped reconciliation (R112 F5) | `bash H/reconcile.sh FLAT $DAY` | `RESULT: RECONCILED` (no new order or execution, cash 50,565.08, clean record) |
| A13 | Remove the flat row | J `H/fp_5_remove_old_remove.py 300` | rows 271 -> 270, every other row unchanged and off; the other DEMO row exactly VORB Open / MNQ MAR27, off (R112 I4) |

### A-abort (R112 F6): any unsuccessful or uncertain step from A3 to A13

Stop the sequence at once. Never use section B or C, the calibration tools or the Close helper on this route.
1. Row: J `H/fp_3_inspect_off.py 570` (`INSPECTION OK` = row off, every other row off, the VORB row as expected). When the row may
   already be removed (A13 or an uncertain removal), confirmed absence counts instead (R113 F6): J `H/fp_5_remove_old_check.py 300`
   with `DEMO FastEval50K rows: 0`, `enabled accounts: []` and the expected DEMO inventory (VORB Open / MNQ MAR27, off).
   Otherwise `bash H/disable_row.sh flat_abort`; if that fails or cannot complete, the owner switches the row off by hand at once
   (PushNotification) and the inspection is repeated until `INSPECTION OK` (or confirmed absence).
2. Instance (R113/R114 F6: verified shutdown of every identified run, whether or not its stop line is already there): a fresh SR,
   then `python3 H/runs_check.py <that SR>` must print `ALL RUNS STOPPED`: every run identified by a startup or a watchdog start
   line (an orphan watchdog start counts) has exactly one stop line of its own, in the bot's complete grammar, before any line of
   another run, and the heartbeat (if any) names the last run. Then, if a heartbeat exists: SE `stopped --run <the heartbeat's run>
   --expect-recovery False --route emergency` on the same SR must give PASS or `STOPPED, RECOVERY UNRESOLVED` (both prove the stop).
   If runs are identified but no heartbeat exists: a second SR at least 20 s later must show the same `log.count` and `log.sha256`,
   still no heartbeat, and `ALL RUNS STOPPED` again. Anything else: repeat step 1 and a fresh SR until it holds; if it cannot, the
   owner. Only when no run is identified at all and runs_check says so with nothing else wrong ("the no-run fallback of A-abort step 2
   applies"; R115 F6: any grammar or completeness problem means no fallback, the owner decides): two SRs at least 20 s apart with an unchanged
   log (count and digest) and unchanged heartbeat (or none), and the row check of step 1, confirm that no instance is active.
3. Account: `bash H/reconcile.sh ACCOUNT -` and `bash H/reconcile.sh FLAT $DAY`, both `RESULT: RECONCILED`; anything else
   goes to the owner.
4. Keep any manual switch and any damaged record exactly as they are (no release, no removal) until the owner has decided.

## B. Calibration

the calibration has its own runbook (`RUNBOOK_cal_fe.md`)
