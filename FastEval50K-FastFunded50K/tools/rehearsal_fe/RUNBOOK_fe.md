# FastEval50K installation and flat tests (DEMO, Simulation connection only)

Friday 18 Dec 2026 installs v45 with TAG 1218 over the **stopped, marked v44 calibration**. Keep R149 only after the scoped review confirms equivalence. Keep the accepted B8 pack, report, compiler manifest, R3 run, session evidence and Thursday receipts immutable. Do not rerun calibration. Sunday 20 Dec is receipt date 1220 and trading DAY 2026-12-21. End after A13 or A-abort.

    B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
    H=$B/rehearsal_fe
    I=$B/install_fe
    OLD=$B/rehearsal

All times CT. H, I and OLD below stand for those directories. J = `bash /mnt/data/orderflox-research/box/a7/job.sh <script> <timeout>` piped through the key mask and
`sed -E 's/DEMO[0-9]+/DEMO/g'`; a job passes only if its LAST non-empty line is `[exit 0]` (job_ok). After A1 use the Bash environment in
[Sunday checklist](FLAT_fe_checklist_1220.md) for full state reads (SR) and evaluations (SE), including A-abort.
R105 7.11.3: every SE, abort and emergency checks included, reads a fresh SR that
succeeded; an SR file is never reused. BUILD and the module id: `BUILD` in I/target.env and the LOADED module id in I/10_loaded_mvid.txt (step 10; NinjaTrader runs its own in-memory compilation, so the id in I/05_mvid.txt, read from the DLL file, differs: 15 Dec 16:11). install_fe.sh seeds I/10_loaded_mvid.txt from this install's FIRST Analyzer attempt (exactly one Output line `FastEval50K <BUILD>, module <id>, Calculate=OnBarClose`, BUILD from I/target.env) and never reseeds it; that id is used for A1, A4 and A11, and any other id at A4/A11 is a FAIL (A-abort).
Account printed as DEMO only. Direct, continuous supervision throughout; no step starts before the previous one passed.

SE verdicts: `PASS` (exit 0); `FAIL` (exit 1); for the stopped stage also `STOPPED, RECOVERY UNRESOLVED` (exit 3): the run gave up
submission authority (its own stop line, heartbeat frozen) but its stop line, record or heartbeat does not show the expected
settlement. Exit 3 is never a pass. Before A3, stop on any failure and keep the row off. From A3, any unsuccessful or uncertain step goes directly to A-abort. Each SE prints what the next step needs: an active stage
prints `accepted audit (the next stop's --min-audit): <time>`, a stopped stage prints `A10 release argument (log lines:digest): <n>:<sha256>`.

## A. Install and flat tests

The freeze covers the local installation evidence only. It preserves the relative paths and hashes of all step 8 receipts under `08_fwd/`, then retires that active directory after archive verification. Step 8 produces a new set for v45. Keep both pinned `outclear/` Python jobs in place for step 10. Leave the five stopped DEMO state files in place throughout A1. Never use `impl_archive` for this upgrade.

For the independent Friday A0a check, use a private temporary directory. Run `bash "$H/reconcile.sh" RETAINED_ACCOUNT 2026-12-18` and require the exact profile and settled view. Render `python3 -IB "$H/recovery.py" reader` into a private temporary Python file, check exit 0, then use J with that file and timeout 60. Require `DEMO files now: 5`, `RETAINED R3 VERIFIED`, job exit 0 and complete masked receipts. Keep those outside the active install filenames. The installer repeats both checks before any change and after the Analyzer.

| # | Step | Command | Pass when |
|---|---|---|---|
| Freeze | Before staging, with no concurrent installer | From bot run `python3 -IB install_fe/identity.py freeze` once. Verify `(cd install_fe/archive_v44_20261217 && sha256sum -c SHA256SUMS)`. | Read-only complete Thursday archive, both CSVs, original pins, source, queues, generated files and all three seed files. Any missing evidence or interrupted retirement stops staging. Never regenerate a missing receipt. |
| A0 | Log reviewed choice first. Friday 14:35 | Session replaces only the invalid V45 placeholder in I/pins.env with the reviewed SHA-256. Run `bash I/stage_fe.sh v45`. | Both review_v45 and impl_v45 match. Require `src = v45`, `PREFLIGHT v45 1218 OK (header only)` and the exact NEW, BUILD, CHECK and TAG. ANYTIME only admits step 13, never an install. |
| A0a | Predecessor state by 15:30, outside the guard windows. REF is the last successful full FastPass50K read taken **after the last approved predecessor shutdown**. **If that sequence ended by A-abort or there is no such read, stop. The owner decides.** | Use the unchanged OLD tools for a fresh full read of `Documents\NinjaTrader 8\FastPass50K`. Set `f` to a new file and run `bash $OLD/box_ps.sh $OLD/state_read.ps1 90 "" > "$f"`. Only on exit 0 run `python3 $H/a0a_check.py "$f" "$REF"` and `python3 $OLD/runs_check.py "$f"`. | `A0A STATE UNCHANGED` (same key lines in order, including record, both heartbeat samples, log count, digest, termination and identity counts, same log lines, only box times may differ and must be at least 7 s apart) and `ALL RUNS STOPPED`. Otherwise stop and refer to the owner. Independently require the retained R3 checks below. |
| A0b | Remove any remaining DEMO FastPass50K row by 15:50. The two classes have independent instance locks. | Only if present, J `H/fp_5_old_class_remove.py 300`. In either case run both complete scans, J `H/fp_5_old_class_check.py 300` then J `H/fp_5_remove_old_check.py 300`. | If removed, rows 271 -> 270, every other row unchanged and off. Both checks pass, with `DEMO FastPass50K rows: 0` and `DEMO FastEval50K rows: 0` respectively, each `enabled accounts: []` and only VORB Open / MNQ MAR27 off on DEMO. Step 1 repeats both. Anything else stops installation. |
| A1 | Exclusive installation during 16:00–16:50 CT, periodic jobs excluded | `bash I/launch_fe.sh --retained-calibration` (started before 16:00; runs `I/install_fe.sh` once at 16:00:15) | every step (job_ok and whole-pipeline status on every producer); step 4 prints the SHA-256 of FastPass50K.cs (v33, v32 or v31), leaves it in place and adds FastEval50K.cs alongside it (keep NEW unchanged or replace only an earlier build pinned as V44, V43, V41 or V40 and append its hash to `04_fe_replaced_sha256.txt`). Compile and DLL checks require `FastEval50K <BUILD>, module ` and `NinjaTrader.NinjaScript.Strategies.FastEval`; exactly one DLL file module id (`05_mvid.txt`, recorded only); `SNAPSHOT OK` (Strategies/FastEval50K.cs = NEW, Strategies/FastPass50K.cs = step 4 hash, DLL = step 5) and `PF PICKER OK` for FastEval50K; NinjaScript Output open (step 10); runner started and `alive after wait: 0`; before each attempt `OUTPUT CLEARED` (Output 1 cleared and free of any "FastEval50K v" line, R107 2.1); both `META: OK`, which includes every queued setting read back in the property grid and (R105 7.11.1) the loaded build: the Analyzer run's own output holds exactly one `FastEval50K <BUILD>, module <the loaded module id, I/10_loaded_mvid.txt>, Calculate=OnBarClose`; after each attempt `log acquired: True` and `relevant error lines: 0` over the complete NinjaTrader log window (R107 2.2); both comparisons exit 0 with `RESULT: IDENTICAL`; before any changes and again at step 12 require RETAINED_ACCOUNT, exact 12/7, 50542.70, flat, zero working, identical marked 17-key R3 record, stopped log, frozen heartbeat, lock and gate alone. Both retained receipts must pass. Require first baseline seed and `INSTALL 1218 DONE` before 16:50 in the dated CT log. |
| Swap | Verify completion and idle machine. No enable. | Separate authorized round I180b around Fri 17:10 or Sat 10:45. Require all four wrapper confirmations, exit 0, both grid scans and complete pre/post account and state receipts. | Start 50565.08, floor −2000, four dates Dec 18, confirmedProfit −22.38, modelProfit and dayPnl −22.50, empty status and pending fields, recoveryRequired 0. Marked R3 stop and heartbeat remain unchanged. |
| Sunday gate | Before setup | Repeat fresh stopped recovery verification under §§7.3–7.5 of the recovery procedure against that exact receipt, including grid absence, full log, frozen heartbeat and account. | All pass. Any uncertain swap, evidence change or missing approval stops setup. |
| A2 | Set up the disabled row after 17:00 Sunday | Use the [Sunday checklist](FLAT_fe_checklist_1220.md) and v45 helper. [FLAT_fe_checklist.md](FLAT_fe_checklist.md) is Thursday history only. | Require disabled setup and original start 50565.08, one micro, unknown fees, DrillOnly, empty schedule. |
| A3-A13 | Supervise both starts | Follow the Sunday checklist through A12b and removal. | Preserve five reads, two full-ID diagnostics, one locked release and all command and CT receipts with their manifest. R2 is the predecessor for a separate delayed ordinary decision. |

Arm once. The launcher reserves 20 minutes based on Thursday's roughly 14-minute run. The installer checks remaining time at each step and again before placement and queue dispatch. A timeout or uncertain in-flight job requires a stop and supervised resolution, never a blind retry. Verify exit and idle machine before the swap. If Friday admission is missed, keep v44 installed and off. Stage and install in Monday's break with its own tag 1221. Do not reuse the Sunday procedure. Fresh installations omit the retained option and still require the original ACCOUNT 9/5, 50565.08 and zero DEMO files.

### A-abort (R112 F6): any unsuccessful or uncertain step from A3 to A13

Stop the sequence at once and report in the session. Never use section B or C, the calibration tools or the Close helper on this route.
1. Row: J `H/fp_3_inspect_off.py 570` (`INSPECTION OK` = row off, every other row off, the VORB row as expected). When the row may
   be absent (A3, A13 or an uncertain removal), confirmed absence counts instead (R113 F6): J `H/fp_5_remove_old_check.py 300`
   with `DEMO FastEval50K rows: 0`, `enabled accounts: []` and the expected DEMO inventory (VORB Open / MNQ MAR27, off).
   Otherwise `bash H/disable_row.sh flat_abort`; if that fails or cannot complete, ask in the session. The owner switches the row off by hand at once
   and the inspection is repeated until `INSPECTION OK` (or confirmed absence).
2. Instance. Take a fresh full read with `SR abort_1`. Require exit 0. Use a new suffix for every subsequent read.
   **If A3 fails before its first record (records=0): confirm the row is off/absent and refer to the owner (I153 1.6)**.
   Stop there. Without a record the read lacks log evidence, so the no-run fallback cannot apply.
   Require `runs_check.py` to report ALL RUNS STOPPED on the fresh full read. Never apply a no-history fallback to R3.
   - If no v45 instance started, use `abort_state no-start` on that read. Require the exact unchanged R3 log and frozen heartbeat and the **swapped** Dec 18 record. R3 is never a clean predecessor. A marked record means stop and escalate.
   - For a new instance use `abort_state "$FULL_RUN_ID"`. Require its own stop after startup, frozen samples and no later activity. Before rollover require the swapped Dec 18 record. After rollover require the exact Dec 21 balances. Exit 3 proves shutdown only and requires owner resolution.
   - If a run lacks heartbeat evidence, repeat the full read at least 20 seconds later and require identical log.count and log.sha256, still no heartbeat and ALL RUNS STOPPED twice. Escalate any missing or ambiguous evidence. If shutdown is uncertain repeat the row check and fresh reads and involve the owner immediately.
3. After verified shutdown require `bash H/reconcile.sh SWAPPED_FLAT 2026-12-18` before rollover or `bash H/reconcile.sh RECOVERED_FLAT 2026-12-21` afterwards. Require the retained 12/7 and 50542.70. Never treat abort as successful qualification.
4. Keep any manual switch and any damaged record exactly as they are (no release, no removal) until the owner has decided.

## B. Calibration

Thursday is complete. Preserve its original calibration runbook and evidence.
