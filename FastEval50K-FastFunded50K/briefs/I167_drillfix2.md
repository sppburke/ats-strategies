Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO
account only. Continue in your current folder (`bot/impl_drillsolo`; rounds I163b and I165, see `CHANGES.md`, `TEST_RESULTS.txt`). Edit
only `drills/` there; the other folders are reference copies (do not edit). The previous round's exact kit is saved in `prev_i165/drills/`
(do not edit; use it for the before-run). You MAY and SHOULD run read-only local commands to read any file and the kit's offline suites.
No network, no other machine, no other agents. The session switch-off tools are deployed at
`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/session_off/` (read them: `session_off_fe.sh <evidence dir> <tag>`,
`session_remove_fe.sh <evidence dir> <tag>`, `confirm_off.sh`; their runbook use is in `bot/cal_fe/RUNBOOK_cal_fe.md` B6/M4).

Apply the review `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R159_drillsolo.md` (owner's rule: one review, fixes
confirmed by regression tests that fail on `prev_i165/` and pass on yours; no re-review):
1. BLOCKER, the session's decision (keeps every earlier review rule; no automatic dialog confirmation, R104 7.10): when D1 ends
   `D1_OPEN_HELD`/`D1_OPEN_UNHELD`/`D1_OPEN_HANDOFF` or D2 ends `D2_OPEN_PROTECTED` with ONE DEMO micro of the drill's instrument and an
   intact, verified protective bracket, the session NEVER cancels the bracket and never closes the position: it keeps the bracket and
   the manual switch and watches read-only (complete account views on an interval, as the drill watch does) until the bracket has
   closed the position (flat, zero working orders, the bracket's fill and the sibling's cancellation verified), then continues with the
   switch-off and the normal post checks and settlement (`route: "owner"`-style delegated handoff, never `$R/emergency`, FIX 4). If D1's
   position is still open at D2's latest preparation time, D2 is deferred. An unprotected position, a second position or instrument,
   an unknown order or any other doubt: STOP, keep everything, report in the session and ask the owner. `order_cancel_any.py` and
   `pos_close_*.py` stay owner-request only (the original wording before I163b), and when used they follow FIX 2 and FIX 3.
2. FIX 2: give the exact guarded, masked command for those owner-requested tools (guard exit 1 with empty output and the runtime
   projection, `timeout`, `job.sh`, `mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'` into a private file under `$R`, without `job_result.py`).
3. FIX 3: the drill's staged copies get a code-level instrument check (`MNQ 03-27` / `MNQ MAR27`) in `order_cancel_any.py` and the
   manual ids injected from `$R/history.before.json` (as `drills/baseline.py:45-53,66` do) - in the drill copies only, never the deployed
   `rehearsal_fe/` originals.
4. FIX 5 and NOTE 9: the drill row's switch-off and removal use `session_off_fe.sh` and `session_remove_fe.sh` (guard, flat checks and
   exact verdicts included) instead of bare `disable_row.sh` or "manually".
5. NOTES 6, 7, 8: the wrapper tests (`welcome_login -> welcome_mode -> control_center`, missing/duplicate OVERLAY/STAGE, `[job.sh] still
   running` on the login job), the runbook line for a `Login job failed` STOP (the owner later checks the box's temporary login file
   was cleared; no credential file names in the runbook), and DELTA_drills.md lines 11, 20, 32 marked as superseded for Monday.
Run all eight suites (`TMPDIR=<your folder>/tmp bash drills/tests/run_all.sh` from your folder) before (prev_i165 with your new tests) and
after; append exact commands and totals to `TEST_RESULTS.txt` and the diffs to `CHANGES.md`. End your final message with "IMPLEMENTED"
or "NOT COMPLETE".
