This is a short confirmation review of the flat-account test tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec).
The v31 installation is accepted (R115) and runs from 16:00 CT; the flat-account tests A2-A13 (after 17:00 CT) are withheld by your
eighth review `R116_tools_review8.md` until F1, F4 and F6. Please confirm those three fixes in `evening_tools/` (previous versions
kept as `*_before_r116.*`; the v31 source is `FastPass50K_v31.cs`):
- F1 `state_eval.py` / `runs_check.py`: v31's exact field grammar (run ids `[0-9a-f]{32}` from Guid "N"; live signals
  `FP[LS]<n>_<32 hex>`; startup ends "recovery required=True <signal> <date>" or "False <signal or empty>" with the separator
  space; stop line with its mandatory separator; MANUAL time "O" format with seven fractional digits; drill times hh:mm[,hh:mm]);
  every line matched exactly, without stripping (box receipt `box_receipt_trailing_space_1539.txt` / `box_trailing_space_test.ps1`:
  the transport keeps trailing spaces); any non-empty cut-off of an event's leading words is a candidate; a time-stamp-only line is
  malformed.
- F4 `state_eval.py`: trade forms recognised on the text without any white space; the exposure line only as the exact all-zero
  agreeing form (no trailing space).
- F6 `state_eval.py`: other runs' manual lines are checked from `lo` (the preamble included); `runs_check.py` requires a valid log
  digest before any fallback hint.
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (208, all as intended; fixtures now use v31-style 32-hex run ids
through `hexify`); shutdown cases `runs_check_test.py` / `_out.txt` (23). Work read-only. Do not start other agents. Do not use the
network. Keep it short.

Do this:
1. A table: F1, F4, F6, each corrected, partly, or not.
2. Only defects that can change tonight's flat-account outcome or certify a wrong state there, each with severity, file and line,
   scenario and the smallest fix.
3. Are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
