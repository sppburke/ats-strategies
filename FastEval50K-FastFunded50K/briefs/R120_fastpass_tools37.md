This is a short confirmation review of the flat-account test tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec).
The v31 installation is accepted (R115) and runs from 16:00 CT; the flat-account tests A2-A13 (after 17:00 CT) are withheld by your
eleventh review `R119_tools_review11.md` until unterminated log snapshots are rejected. Please confirm that one correction in
`evening_tools/` (previous versions kept as `*_before_r119.*`; v31 source `FastPass50K_v31.cs`):
- `state_read.ps1` prints `log.terminated` (the one byte snapshot ends with LF; v31 `Note()` appends Environment.NewLine);
  `state_eval.py` requires it as a core check in every stage, `runs_check.py` as part of a complete read. Box receipt
  `box_receipt_sr_1555.txt` (old v3 log: terminated True, digest unchanged).
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (232, all as intended); shutdown cases `runs_check_test.py` /
`_out.txt` (31). Work read-only. Do not start other agents. Do not use the network. Keep it short.

Tonight's flat sequence: the bot runs with an empty drill schedule and DrillOnly on the simulated DEMO account; the evaluators read
logs that v31 writes through `Note()`. Weigh a finding by whether it could make tonight's flat-account tests certify a wrong state
with logs v31 can actually produce, or with damage that plausibly happens to a file; label purely constructed text as such.

Do this:
1. Is the correction right and complete?
2. Only defects that can change tonight's flat-account outcome or certify a wrong state there, each with severity, file and line,
   scenario (v31 output, plausible file damage, or constructed text) and the smallest fix.
3. Are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
