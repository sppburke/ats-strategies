This is a short confirmation review of the corrections to your last review (R125, `reviews/R125_tools_review.md` here) for
Wednesday 16 December's installation of FastPass50K v33 (R124 approved v33 for the installation and the supervised flat-account
tests) and the flat tests A2-A13 on the simulated DEMO account. R125 ended READY AFTER FIXES with three required fixes: I1, I2
and F1. Work read-only. Do not start other agents. Do not use the network. Everything is under `evening_tools/` with the reviewed
versions beside the changed ones (`*.before_r125`); diffs and test outputs are in this folder.

What changed:
- I1 (HIGH): `install_1216/12_state_aside_v31.py` (`state_aside_r125.diff`): after the second heartbeat sample it takes the
  instance lock exclusively, as the bot opens it (`FileShare.None` there; `CreateFileW` with no sharing here), and under that
  lock checks again the active file inventory, the record, the log and a third heartbeat read, then moves the record, log and
  heartbeat, releases the lock and moves the lock last. Tests: `tests_1216/aside_run_r125.sh` -> `aside_results_r125.txt`
  (21 mock cases: the 15 earlier ones unchanged, and the record or log changed during the wait (your two reproductions), a manual
  switch or gate appearing, a heartbeat change after the second sample, the lock refused). The lock primitive itself was run on
  the real Windows machine against a scratch file: `tests_1216/lock_probe.py` -> `lock_probe_box.txt` (refused with Windows
  error 32 while another handle, also from another process, holds it; a rename refused while held; granted after release).
- I2 (MEDIUM): `install_1216/install_1216.sh` (`install_1216_r125.diff`): `run_queue` validates an existing
  `10_loaded_mvid.txt` (exactly one lower-case module id line) before anything of the attempt is written or launched; the
  pinned attempt's verified Output is kept as `10_seed_output_verified.txt`; the seed is written to a temporary file and renamed.
  Tests: `tests_1216/i2_blocks_r125.sh` (the three blocks extracted verbatim by line range), `i2_test_r125.sh` ->
  `i2_results_r125.txt` (16 scenarios: the seven earlier ones and nine for R125).
- F1 (MEDIUM): `log_grammar.py` (`log_grammar_r125.diff`): a line cut off inside the word "connection" (the existing `cut()`
  helper) is a connection line; every status token must be a value of `NinjaTrader.Cbi.ConnectionStatus` as installed (read by
  reflection from the machine's NinjaTrader.Core.dll 8.1.9.1: `tests_1216/enum_probe_box.txt`), `?` only for a live value; a
  renewed deferral after the clearance fails; several eligible deferred updates before the one clearance still pass. Tests:
  `tests_1216/se_conn_run.py` -> `se_conn_results_r125.txt` (307 cases: da2's 232 evaluator cases and 75 connection cases, 48
  of them new for your three reproductions and controls at A4, A7, A8, A11 as predecessor and as R2, and A12) and
  `rc_results_r125.txt` (runs_check, 31 cases, identical to before).

Do this:
1. For I1, I2 and F1: corrected, partly, or not? Defects only if they can change Wednesday's installation or flat-test outcome or
   certify a wrong state, each with severity, file and line, scenario and the smallest fix.
2. Are the installation of v33 at 16:00 CT and the flat-account tests A2-A13 acceptable for Wednesday with these tools?
End with "RESULT: TOOLS READY", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
