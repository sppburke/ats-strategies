This is a short confirmation review of the corrections to your last review (R123, `reviews/R123_tools_review.md` here) for
Wednesday 16 December's installation and flat-account tests on the simulated DEMO account. R123 approved both conditionally, after
I1-I3 (installation) and F1 (flat qualification); the calibration (section B, B1-B7) is not part of this review: it waits for a
later evening. Work read-only. Do not start other agents. Do not use the network. Everything is under `evening_tools/` with the
reviewed versions beside the changed ones (`*.before_r123`); diffs and test outputs are in this folder.

What changed:
- I1: `install_1216/12_state_aside_v31.py` now compares the record and the heartbeat byte for byte with the 15 Dec 20:41 values as
  v31 writes them (SaveState: UTF-8 without BOM, LF; the watchdog's WriteAllText, LF; see `v31_writers.txt`), reads the heartbeat
  twice 7 s apart, and keeps the exact log digest. New `a0a_check.py` (runbook A0a): a fresh state read must equal the 20:41 read
  `1215_sr_diag_stop_204059.txt` line by line except the two box times, which must be at least 7 s apart; `runs_check.py` as well.
  Tests: `tests_1216/aside_results.txt` (15 mock cases incl. every mutation you reproduced) and `tests_1216/a0a_results.txt`.
- I2: `install_1216/install_1216.sh` `run_queue`: with no loaded module id, only the baseline queue (role `seed`) may run, and its
  attempt id is pinned in `10_seed_attempt.txt` before the runner starts; only that attempt's verified Output may seed
  `10_loaded_mvid.txt`; a rerun, the extreme queue, or another attempt without a seed stops. Tests: `tests_1216/i2_test.sh`,
  `i2_blocks.sh` (the two blocks extracted verbatim by line range), `i2_results.txt`.
- I3: runbook v16 (`RUNBOOK_1216_evening.md`, diff `runbook_r123.diff`): A0 staging (`stage_v32.sh`), A0a as above, A1's archival
  criterion for the four v31 files; `state_eval.py` help and message text name the loaded module id of the install in use.
- F1: `log_grammar.py` `conn_problems()` and its use in `state_eval.py` (this run's interval, and the predecessor's at a restart;
  a settlement check in the stopped stage, so a proven stop with a bad history is exit 3): only fully connected reports and, on an
  unscheduled run, the documented Connecting/Connecting deferral with both live values Connected followed by its clearance; any
  deferral on a scheduled run, other adverse reports, live services not Connected, an uncleared deferral, a clearance without a
  permitted deferral, or a malformed connection line fails. Tests: `tests_1216/se_conn_run.py` and `se_conn_results.txt` (da2's 232
  evaluator cases unchanged and 21 connection cases over A4, A7, A8, A11 with the predecessor, A12, B3 and B5), `rc_results.txt`
  (runs_check 31 cases).

v33 installation path (added 15 Dec ~22:10; the owner chose "newest approved build": Wednesday installs v33 if your colleague's
code review R124 of v33 accepted it for the installation and the flat tests, otherwise v32). v33 (`v33/FastPass50K_v33.cs`, changes in
`v33/v33_CHANGES.md`, full diff `v33/v32_to_v33.diff`) applies R122 2.7 (the narrower startup deferral: only DrillOnly with empty
DrillTimes; a live deferral abandoned at termination now becomes a HOLD) and 3.1-3.8. R124's report is `reviews/R124_code_review_v33.md`
(or `reviews/R124_MISSING.txt`); R122's is `reviews/R122_code_review_v32.md`. Tool changes for v33:
- `install_1216/stage_v33.sh` (diff against stage_v32.sh: `stage_v32_to_v33.diff`): same steps, v33's hash, CHECK 'FastPass50K v33,
  module ', BUILD=v33. The installer itself takes everything build-specific from target.env. Tests on a mirror tree:
  `tests_1216/stage_v33_results.txt` (5 cases).
- `log_grammar.py` (`log_grammar_v33.diff`): the connection-update pattern accepts "?" (v33 writes it for a live value it could not
  read), so such a line fails as "live service not Connected" rather than as malformed; the outcome was already FAIL. Tests:
  `tests_1216/se_conn_results_v33.txt` (259 cases: the 232 evaluator cases and 27 connection cases incl. v33's) and
  `tests_1216/v33_grammar_bodies.txt` (v33's exact read-failure bodies from its CHANGES.md).
- `FLAT_1216_checklist.md` (`checklist_v33.diff`): BUILD read from install_1216/target.env instead of a fixed v32.
- Runbook v17 (`runbook_v17.diff`): A0 stages v33 or v32 by R124's result; section B (calibration) is not run on 16 Dec.

Do this:
1. For I1, I2, I3 and F1: corrected, partly, or not? Defects only if they can change Wednesday's installation or flat-test outcome or
   certify a wrong state, each with severity, file and line, scenario and the smallest fix.
2. Are the installation (16:00) and the flat-account tests A2-A13 acceptable for Wednesday, separately for build v33 (staged by
   stage_v33.sh) and build v32 (stage_v32.sh)? For v33, check in particular whether its changed startup, watchdog and termination
   behaviour (R122 2.7 B-D as applied, see v33_CHANGES.md) changes any expectation the tools hold in A2-A13 (state_eval stages, the
   grammar, enable_row/disable_row, the A3 notice, the restart at A11), e.g. a switch-off before the first watchdog check now leaving
   a HOLD. Name the build(s) the tools are ready for.
End with "RESULT: TOOLS READY", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
