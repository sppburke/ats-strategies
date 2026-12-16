This is a short confirmation review of the flat-account test tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec).
The v31 installation is accepted (R115) and runs from 16:00 CT; the flat-account tests A2-A13 (after 17:00 CT) are withheld by your
ninth review `R117_tools_review9.md` until F1 and F4. Please confirm them in `evening_tools/` (previous versions kept as
`*_before_r117.*`; the v31 source is `FastPass50K_v31.cs`):
- F1/F4: the new `log_grammar.py` is now the one shared exact v31 grammar used by `state_eval.py` and `runs_check.py`. Every log line
  must begin with the exact time stamp "yyyy-MM-dd HH:mm:ss.fff " followed by text, and may not hold a second log-style time stamp
  (two joined lines; v31 uses that format only in Note()). Event candidates (startup, drill, MANUAL, watchdog start/stop) are found
  on the text after the time stamp with all white space removed and case ignored (no other v31 literal contains these keywords),
  including cut-offs; each candidate must match its exact grammar; paths may not contain ", run=". Trade forms are recognised on
  that same text, case ignored; the exposure line only in its exact all-zero agreeing form. `runs_check.py` applies the whole-line
  rule (drill candidates included) and offers the no-run fallback only when nothing else is wrong.
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (218, all as intended); shutdown cases `runs_check_test.py` /
`_out.txt` (27). Work read-only. Do not start other agents. Do not use the network. Keep it short.

Do this:
1. A table: F1, F4, each corrected, partly, or not.
2. Only defects that can change tonight's flat-account outcome or certify a wrong state there, each with severity, file and line,
   scenario and the smallest fix. Malformed lines that v31 itself cannot write are relevant only if they could pass as a correct state.
3. Are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
