# Ordinary DEMO kit change record

The deployable directory is `ord_fe/`. All paths below are relative to it unless a source is named. H denotes `bot/rehearsal_fe` (R138), C denotes `bot/cal_fe` after the R139 fixes, and T denotes `bot/impl_toolsfe`. The reference is `bot/impl_v43/FastEval50K.cs` with SHA-256 `f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b`. No edits to the reference or either approved kit.

## Row creation and switch-on

| Delivered file | Approved origin and reason |
|---|---|
| `fp_1_configure_v18.py` | H same name. Move the timeout to line one. Keep the DEMO lookup, editor handling, 46-property sequence and readback. Use empty DrillTimes and DrillAccount, DrillOnly false, the approved long DrillSide 1, and explicit size, fee and cost placeholders. Suppress editor dumps and mismatch values. |
| `fp_2_press_ok_v18.py` | H same name. Same settings and timeout relocation. Keep independent pre-save verification, foreground and click-point checks and disabled top-row confirmation. |
| `row_setup.sh` | H same name, now a thin entry point. The controller validates all inputs, renders the two jobs, checks both results and stores separate receipts in a fresh folder. No drill arguments. |
| `fp_3_enable.py` | C `fp_3_enable_cal.py`, itself H `fp_3_enable.py` with the R139 desired-false refusal. Only redact non-DEMO labels in scans. The approved blocked rollback diagnostics remain part of the notice recognizer. |
| `fp_3_inspect_on.py` | H same name. Keep the approved 271-row inspection, redact non-DEMO labels and remove the unreachable switching implementation. |
| `notice.py` | Extracted unchanged from the exact interruption recognizer in C `enable_cal.sh` and H `enable_row.sh`, so it can run on the temporary masked result. |
| `conf_ok.py` | H same name. Allow the exact known notice only on the matched interruption branch. Remove the partial tab dump. The complete account reader runs at startup. |
| `enable_row.sh` | C `enable_cal.sh` and H `enable_row.sh` workflow, now a thin entry point. The controller enforces a single attempt per folder, clean or exact interruption, confirmation result, inspection and initial running-state pin. |

## Read-only monitoring

| Delivered file | Approved origin and reason |
|---|---|
| `log_grammar.py` | Byte-identical H file, shared with C tools. Match raw account identity before normalization. Apply scheduled connection rules to ordinary operation. |
| `state_eval.py` | New running-stage evaluator using H `state_read.ps1`, H and C `tools/state_eval.py` criteria for inventory, physical fields, timestamps, flags and history, plus H `runs_check.py` run boundaries. Prior runs must stop and the pinned ordinary run must remain open. Read state directly within the desktop Python job so raw lines never go to stdout or through a PowerShell command. Check v43 trading status, slot times, individual reservations, OCO, execution attribution, cash, fees, retirement, daily resets and floor. No calibration-only fault waiver. |
| `demo_reconcile2.py` | Derived from C `tools/demo_reconcile2.py`. Keeps the frozen baseline, read-only queries, material comparisons, and the complete grid block shared byte-for-byte with H `tabs_full.py`. Replaces calibration, flat and install branches with START, CHECK and ORD. All three compare database to tabs. ORD adds the approved repeat view and database read and a separate signed-fill reconstruction from the pinned opening cash. Use date-specific box local time and output only structured evidence. |
| `reconcile.sh` | H and C `tools/reconcile.sh` adapted to the ORD mode. Shares the timer's claim, inputs, masking and evidence path so the final check cannot be duplicated. |
| `slots.py` | New shared implementation of v43 slot offsets, session-end caps and Chicago trading dates. Derives checks, guard deferrals and the final reconciliation from explicit session dates. |
| `box.sh` | New common transport from H row/reconciliation wrappers and H `box_ps.sh` guard, mask and whole-pipeline status checks. Uses the approved absolute a7 job path for every desktop action. No custom encoded PowerShell. |
| `controller.py` | New common implementation of the shell workflows above and C `cal_morning.sh` locking, local polling and FINDING publication. Pins reviewed inputs and startup, embeds the evaluator in one job, validates final exit and report, avoids raw output, and records each claimed check exactly once. A missed or interrupted claim produces attention. No calibration watch or manual switch action. |
| `schedule.sh` | New entry point. The controller generates an absolute-path service and persistent systemd user timer for the run, validates seven calendar dates at a time, and supports contiguous extensions. This preserves the B2 user-manager scheduling model across restarts. |
| `RUNBOOK_ord_fe.md` | New ordinary sequence adapted from H `RUNBOOK_fe.md`, H `FLAT_fe_checklist.md` and C `RUNBOOK_cal_fe.md` with v43 `RECOVERY.md`, `ANALYZER.md`, R143 and R144 as references. Records the owner-only intervention boundary, calibration handoff, calendar, findings and change of size. |

The deployed guard, masker, a7 transport and findings waiter are existing external dependencies. Tests substitute the desktop, transport, mask, clock, guard and user manager. No row removal, disable, intervention, key access, installation or drill jobs were imported.

## Offline verification

| Delivered file | Origin and reason |
|---|---|
| `tests/approved.sh` | New runner for T `offline_tests.py` replay and its original state, shutdown, reconciliation, format and A3 fixtures. Uses H and the extracted notice predicate. Runs C `tests/test_cal_eval.py`, `tests/test_morning.sh`, `tests/test_watch_e2e.sh`, `tests/stub_box.py` and `tests/stub_state_eval.py` unchanged. Disposable C `cal_watch.sh` and `cal_morning.sh` copies use the local C `cal_eval.py` and a dummy mask. C fault predicates remain unchanged. |
| `tests/notice.txt` | T `tests/tests_1216/a3_cases/p_doc.txt` unchanged, for the full notice path. |
| `tests/fixture.py` | New synthetic format-9 state, heartbeat samples, strategy events, account grids and SQLite history from approved baseline terms. Includes separate entry prices and short, residual and protective exits. |
| `tests/stub_box.py` | New desktop and clock substitutes following C's stub approach. Executes the actual generated read-only job against temporary files and grid cells. Setup and switch jobs return simulated receipts. |
| `tests/test_ord.py` | New end-to-end exercises of wrappers, rendered configuration, timer registration, monitoring, reconciliation, privacy and fault handling, including holiday and missed-check cases. |
| `DELTA.md` and `../DELTA.md` | This inventory, included both with the kit and at the review-pack root. |

Use `python3 -B ord_fe/tests/test_ord.py` and `bash ord_fe/tests/approved.sh` from the implementation root. The latter also accepts an absolute bot directory when testing a deployed copy. These runs establish offline behavior only. Calibration values, the actual loaded module ID, the applied calendar and native UI behavior remain operating inputs or checks.
