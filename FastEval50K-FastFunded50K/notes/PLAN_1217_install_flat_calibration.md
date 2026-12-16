# Thursday 17 Dec 2026: FastEval50K v40 install, flat tests and the first calibration (DEMO, simulated)

Written 16 Dec ~08:00 CT from the owner's decisions of 15-16 Dec (see FASTEVAL50K_STATE.md). Any agent can run it. All times CT.
B = /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot, W = /mnt/data/ats-strategies-backtests/2026-12-08-per-future.

## Gates (all before 14:50 Thursday; record each in W/LOG.md)

1. Wednesday's sequence ended with A13 (or a completed A-abort) and its end state read exists (`B/rehearsal/1216_sr_end_*.txt`,
   ALL RUNS STOPPED). Wednesday's A4/A11 diagnostics: `CONNECTING AT START: no`. If `yes`: no calibration (a scheduled start would
   hold at once); install and flat tests of v40 still go ahead if R138 accepts the tools; tell the owner.
2. R137 (v40 code review) complete. Rare-case items do not stop the calibration (owner: "One more round, then calibrate");
   an item rated likely on the calibration's normal path goes to the owner first (AskUserQuestion, options + recommendation).
3. R138 accepted the next-install tools (`RESULT: DELTA READY`, or `DELTA READY AFTER FIXES` with the fixes applied and checked).
   Then copy: `B/impl_toolsfe/install_fe` -> `B/install_fe`, `B/impl_toolsfe/rehearsal_fe` -> `B/rehearsal_fe` (byte-identical
   copies; check with `diff -r`); write `V40=bb0f4b29a28ec0f26af8c46032061cf31faab14a3b5e682f915898d79a358bf9` into
   `B/install_fe/pins.env`.
4. R139 accepted the calibration watch (`RESULT: CALIBRATION WATCH READY`, or `READY AFTER FIXES` with the fixes applied and the
   offline tests rerun: `python3 B/cal_fe/tests/test_cal_eval.py`, `bash B/cal_fe/tests/test_watch_e2e.sh`, `bash B/cal_fe/tests/test_morning.sh`).
5. `W/results/BOXCTL_OFF` present; no other box job planned 14:50-19:00.

If gate 3 fails, nothing is installed Thursday (the owner is told). If gate 1 (diagnostics), 2 (normal-path item) or 4 fails, the
install and flat tests may still run; the calibration waits for a later evening.

## Afternoon and evening (RUNBOOK_fe.md for A, RUNBOOK_cal_fe.md for B)

| Time | Step |
|---|---|
| 14:50 | A0: `bash B/install_fe/stage_fe.sh v40` |
| by 15:30 | A0a: predecessor check (fresh old-folder state read vs Wednesday's end read; ALL RUNS STOPPED) |
| by 15:50 | A0b: no DEMO FastPass50K row and no DEMO FastEval50K row (complete scans) |
| before 16:00 | A1: `bash B/install_fe/launch_fe.sh` (runs install_fe.sh once at 16:00:15; steps 1-12; any STOP ends the install) |
| from 17:00 | A2-A13 flat tests with the new tools (DAY=2026-12-18); after A4 and A11 run `diag_conn.py` on the step's state read |
| by 18:05 | B0-B1 (only if every gate holds and A13 passed): run folder + cal.env, `row_setup.sh cal 50565.08 18:30 1` |
| 18:08-18:12 | B2: `enable_row.sh cal`, then at once the watch unit and the morning poll (RUNBOOK_cal_fe.md B2) |
| 18:12-18:55 | the watch (B3-B5); the agent reads its findings and reports to the owner (PushNotification) |
| Fri 18 Dec, before 18:30 | B6: the OWNER switches the calibration row off by hand; B7 morning checks run by the poll; B8 evidence review |

If the flat tests end too late for B1 by 18:05, the calibration waits for the next evening with a session (Sunday 20 Dec 18:30 at
the earliest); the flat tests then count (P2: no other start since).
