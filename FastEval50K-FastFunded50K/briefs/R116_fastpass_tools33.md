This is a short confirmation review of the flat-account test tools for FastPass50K on the simulated DEMO account (Tuesday 15 Dec).
The v31 installation (16:00-16:50 CT) was accepted in your seventh review `R115_tools_review7.md`; the flat-account tests A2-A13
(after 17:00 CT) are withheld until F1, F4 and F6. Please confirm those three fixes in `evening_tools/` (previous versions kept as
`*_before_r115.*`; the v31 strategy source is included as `FastPass50K_v31.cs` for the exact message forms; `target.env` is now
the operational copy, v31):
- F1 `state_eval.py` / `runs_check.py`: the startup grammar requires the date exactly when recovery is required (v31: " <signal>"
  plus " <date>" only when recovery is required); cut-off event lines are candidates (a line whose whole text, without spaces, is a
  prefix of an event's leading words, e.g. "watchdog stoppe", "MANUAL", "startu"; every "watchdog st..." line must be a complete
  start or stop line; HOLD and fault texts naming the watchdog are not event lines).
- F4 `state_eval.py`: in a flat run the exposure line is allowed only as "signed strategy 0, PositionAccount 0, account row 0,
  ledger 0, other exposure False: agree" (any other form, any spacing, is trading evidence).
- F6 `state_eval.py`: every manual line in the run's interval must name this run (core failure otherwise, any route);
  `runs_check.py`: every manual line must belong to the open run; the no-run fallback hint only when nothing else is wrong
  (`RUNBOOK_1215_evening.md` v13 A-abort step 2 says the same).
State cases `se113_gen.py` + `se113_new_cases.py` / `se113_out.txt` (180, all as intended; one R112 case deliberately moved from
exit 3 to exit 1, see the comment there); shutdown cases `runs_check_test.py` / `_out.txt` (16). Work read-only. Do not start other
agents. Do not use the network. Keep it short.

Do this:
1. A table: F1, F4, F6, each corrected, partly, or not.
2. Only defects that can change tonight's flat-account outcome or certify a wrong state there, each with severity, file and line,
   scenario and the smallest fix.
3. Are the flat-account tests acceptable tonight?
End with "RESULT: TOOLS READY FOR FLAT TESTS", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
