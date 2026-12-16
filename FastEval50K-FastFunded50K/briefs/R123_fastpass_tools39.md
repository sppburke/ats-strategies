This is a review of the tools for Wednesday 16 December's evening on the simulated DEMO account: the installation of FastPass50K
v32 at the 16:00 CT break, the flat-account tests A2-A13 after 17:00 and, only if every A step passes and the code review approves
it, the supervised one-micro calibration (section B). Your earlier tool reviews are in `reviews/` (`R115` accepted the 15 Dec
installation, `R120` the flat-account tools, `R121` the loaded-module-id change). Everything is in `evening_tools/` with the
previous accepted versions beside the changed ones (`*.before_*`, `install_1215/`, `RUNBOOK_1215_evening.md`). Work read-only.
Do not start other agents. Do not use the network.

What happened on 15 Dec (simulated DEMO only): the v31 installation qualified (`install_1215/`, accepted). A3 then stopped twice
(`1215_flat_enable.txt` at 17:03 and `1215_flat_diag_enable.txt` at 20:36) because `enable_row.sh` accepts only the exact 11-line
"Order Confirmation" interruption of 14 Dec (`03_enable_b.txt`) and its line 7 listed `['Chart - ES MAR27', 'Order Confirmation']`
(`fp_3_enable.py` `blockers()` lists windows whose UI Automation IsModal is true; one restored ES chart window reported that while the
notice was open; `disable_row.sh` after `conf_ok.py` was not affected). Every v31 start also held 5 s after its startup line
(`HOLD: connection lost, orders Connecting, prices Connecting`), which v32 changes (item 5; the code review R122 judges the code;
its result is `R122_result.md` here if it has finished). v32's two new log texts are in `v32/CHANGES.md` (lines 27-38) and
`v32/FastPass50K_v32.cs`.

The changes to review:
1. `enable_row.sh` line 7 (diff against `enable_row.sh.before_a3chart`): accepts, in front of 'Order Confirmation' only, 'Chart - ES
   MAR27' at most twice and 'Chart - NQ MAR27' at most once (sorted as `blockers()` sorts). Tests: `tests_1216/a3_results.txt`.
2. `enable_row.sh`, `disable_row.sh`, `row_setup.sh`, `reconcile.sh`: the fixed `1215_` evidence prefix became the CT date
   (`DAY=$(TZ=America/Chicago date +%m%d)`), so Wednesday cannot overwrite Tuesday's evidence (diffs against `*.before_1216names`).
3. `install_1216/install_1216.sh` (diff against `install_1215/install_1215.sh`, which you accepted): 1216 names; OLD = v31; step 1
   unchanged except its text (the v31 row is removed before 16:00 by the runbook's A0b with the A13 tool); step 10 seeds
   `10_loaded_mvid.txt` from this install's FIRST Analyzer attempt (exactly one Output line `FastPass50K <BUILD>, module <guid>,
   Calculate=OnBarClose`), never reseeded; step 12 sets the v31 files aside with the new `12_state_aside_v31.py` (tests:
   `tests_1216/aside_results.txt`, runner `aside_run.sh`); `launch_1600.sh`; `stage_v32.sh`; the two regression queues.
4. `RUNBOOK_1216_evening.md` v16 and `FLAT_1216_checklist.md` (diffs against the v15 versions): the owner's decision, A0a (box
   state pre-check against the 15 Dec 20:41 state read `1215_sr_diag_stop_204059.txt`), A0b (v31 row removal), the launcher, the
   trading date 2026-12-17 for Wednesday evening, A3's note.
5. v32's new log lines against the evening tools (`log_grammar.py`, `state_eval.py`, `runs_check.py`, `state_read.ps1`): with
   v32's exact texts, could any A4-A12 or B3-B6 verdict now fail wrongly, or pass a wrong state (for example a deferred update
   followed by `connection confirmed` hiding a real loss, or a HOLD caused by the settled deferral)?

Do this:
1. For each change 1-5: correct and minimal? Defects only if they can change Wednesday's installation, flat-test or calibration
   outcome or certify a wrong state, each with severity, file and line, scenario and the smallest fix.
2. Is the installation acceptable for Wednesday 16:00 (given an accepting R122), are the flat-account tests A2-A13 acceptable, and
   are the section B tools acceptable for the calibration that evening? Answer each separately; if not, exactly what must change.
End with "RESULT: TOOLS READY", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
