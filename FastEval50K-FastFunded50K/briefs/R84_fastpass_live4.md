This is your fourth look at the live mode of a NinjaTrader 8 strategy. Your third review is `R83_third_review.md` in your
current folder (result: READY FOR DRILLS AFTER FIXES, with ten fixes before the order-failure drills and three before funded
qualification). The author has written v7: `FastPass50K_v7.cs` (diffs: `v6_to_v7.diff`, and `v3_to_v7.diff` against the version
whose back-test matches the Python twin on 3,853 trades). Other files: `FastPass50K_v6.cs`, `FastPass50K_v3_installed.cs`,
`NOTES.md`, `README.md`, `twin.py`, `funded.py`, the demo settings and `src_ref/`. Work read-only. Do not start other agents.
Do not use the network.

v7 in short: the Analyzer branch of the order and execution callbacks is v3's code again (`BacktestExecution`), with funded-only
bookkeeping; the mode barrier is complete. Live: a ledger that completes a trade only when the entry order has ended and every
filled micro has an exit execution; executions counted once (execution id) and checked for direction; a single exit routine
(`RequestExit`) that first cancels any rest of the entry, never sends a second exit while one is working and waits 30 seconds
after a refused one; protection = acknowledged (Working or Accepted) stop-market orders of this entry, on the right side of the
market, for exactly the position's quantity, with 15 seconds of grace from the first mismatch seen; a 30-second entry limit; a
15-second check that NinjaTrader's position equals the executions; one reconciliation (`Reconcile`) at start and at each session
that needs the real cash value (entries wait meanwhile); a baseline mismatch or an unreadable file is never written; the timer
is guarded at termination; the hold is published under a lock; the account must hold nothing (all instruments, all working
orders) before an entry; funded: the last Analyzer day is settled, the day's result persists, room under $400 sets STUCK.

Do this:
1. A table of your ten pre-drill fixes and three funded fixes from R83: done, partly (what is left), or not; blocks the drills or not.
2. New defects in v7 (severity, file and line, scenario, a small C# 7.3 patch). Look especially at TryCompleteTrade with
   RequestEntryCancellation, the order of OnOrderUpdate versus OnExecutionUpdate for the same fill, RequestExit's quantity and
   its throttle, the protection check during a normal target fill (OCO), Reconcile at start in the middle of a session and after
   a restart while flat, and anything that makes the Analyzer path differ from v3.
3. Your verdict for the demo drills now, and for funded qualification.
End with "RESULT: READY FOR DRILLS", "RESULT: READY FOR DRILLS AFTER FIXES" (list them) or "RESULT: NOT READY".
