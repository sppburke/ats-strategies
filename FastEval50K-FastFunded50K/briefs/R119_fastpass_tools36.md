This is a short confirmation review of the flat-account test tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec).
The v31 installation is accepted (R115) and runs from 16:00 CT; the flat-account tests A2-A13 (after 17:00 CT) are withheld by your
tenth review `R118_tools_review10.md` until F1 and F4. Please confirm the four corrections in `evening_tools/` (previous versions
kept as `*_before_r118.*`; the v31 source is `FastPass50K_v31.cs`):
- `log_grammar.py`: paths may hold no comma and no "run=" (box receipt `box_receipt_path_1550.txt`: the real documents path has
  neither); time stamps are validated as real times (`ts_ok`, strptime); "reconnect" is a trade form (v31 audits a reconnect only
  with an active entry; `LiveWatch` returns before `AuditReconnect` when idle).
- `state_eval.py`: no watchdog line at all in the preamble (from `lo`) and none of another run in the run's interval.
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (228, all as intended); shutdown cases `runs_check_test.py` /
`_out.txt` (30). Work read-only. Do not start other agents. Do not use the network. Keep it short.

Tonight's flat sequence: the bot runs with an empty drill schedule and DrillOnly on the simulated DEMO account; the evaluators read
logs that v31 writes through `Note()`. Weigh a finding by whether it could make tonight's flat-account tests certify a wrong state
(for example, accept trading, a live instance, or the wrong run as stopped) with logs v31 can actually produce, or with damage that
plausibly happens to a file (truncation, a lost or joined line); label purely constructed text that v31 cannot write as such.

Do this:
1. A table: F1, F4, each corrected, partly, or not.
2. Only defects that can change tonight's flat-account outcome or certify a wrong state there, each with severity, file and line,
   scenario (say whether v31 or plausible file damage can produce it) and the smallest fix.
3. Are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
