You are reviewing the DRILL KIT for the owner's NinjaTrader 8 strategy FastEval50K v43 on the owner's own test machine (simulated DEMO
account only; no real account or money). Your current folder holds everything. Work read-only. Do not start other agents. Do not use
the network.

The owner's decision (14 Dec 2026, verbatim scope): "All drills": "connection cut + NinjaTrader restart during demo trades,
forward/paper charts closed/restored"; the purchase of the evaluation waits until the drills pass (the owner decides). Their purpose
(review R143 section 5 item 4): the bot's observed behaviour under connection loss and a NinjaTrader restart while a DEMO trade is
open, and the recovery afterwards. The owner's rules: tools never switch a row off (the owner does); a NinjaTrader restart only with
the owner's consent for that evening; "Make sure to avoid review churn": this is the only review of the kit; required fixes must be
small and exact (the session applies them and confirms them with the tests; no second review); the rest goes to notes.

Files: the kit `drills/` (tools, `RUNBOOK_drills_fe.md`, `DELTA_drills.md`, `QUESTIONS_drills.md`, `tests/`), the brief
`implementation_brief.md`, the implementer's report `implementer_report.md`; the approved bases `approved/rehearsal_fe/` (R138) and
`approved/cal_fe/` (R139), reviews in `reviews/`; the strategy `ref/FastEval50K_v43.cs` with `ref/RECOVERY.md` and `ref/ANALYZER.md`;
the 11 Dec restart scripts in `ref/restart_1211/`; the paper/forward chart upkeep scripts in `ref/upkeep/`.

1. Scope and reuse: is every change to an approved or reused file listed in `DELTA_drills.md` and needed for the drills?
2. Safety: can any tool switch a row off, close a position, cancel an order, request a HOLD or press a dialog beyond what the runbook
   states and RECOVERY.md's emergency path requires on the owner's request; is the NinjaTrader restart impossible without the recorded
   consent; does the connection cut always restore the connection (also on errors and timeouts); are box jobs bounded (`# timeout=N` on
   line 1), masked (no account names or numbers, no NinjaTrader log lines), outside the guard windows, under the command-length limit;
   are the paper/forward charts and their timers paused and restored without losing their state?
3. Correctness against v43 (code, RECOVERY.md): the expected bot behaviour in D1 and D2 (HOLD texts, protective orders and exits on the
   server side, state file, heartbeat), the pass criteria, the recovery and stopped reconciliation, and the post-drill checks.
4. Test safety: in this kit every wrapper falls back to the real box helpers (`/mnt/data/orderflox-research/box/a7`) when the test
   override `DRILL_TEST_T` is missing, and at least one test case (`tests/test_wrappers.sh` line 178, `row_setup_drill.sh`) runs
   without it (the session ran the suites only inside a network-less sandbox: all 8 passed). Give the smallest exact fix so that no test
   can reach the box (for example every case sets the overrides, or the tests refuse to start unless they are set).
5. Re-run the offline tests (in your sandbox there is no network). Is `QUESTIONS_drills.md` complete and correctly framed?
Required fixes: only defects that could act on the box unintentionally, leave the connection or NinjaTrader down, leak private data,
lose the charts' state, or misjudge the drill, each as an exact small patch. End with exactly one line: "RESULT: DRILL KIT READY",
"RESULT: DRILL KIT READY AFTER FIXES" or "RESULT: NOT READY".
