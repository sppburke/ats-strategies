You are reviewing a tool kit for the ORDINARY DEMO sessions of the owner's NinjaTrader 8 strategy FastEval50K v43 on the owner's own
test machine (simulated DEMO account only; no real account or money). Your current folder holds everything. Work read-only. Do not
start other agents. Do not use the network.

The owner's decision (16 Dec 2026, verbatim): "Bot + morning checks (Recommended)": the row stays on across sessions; the bot's own
safety holds stop new entries on any anomaly; an automated check after each slot and each morning reads the state, the account and a
reconciliation, and reports to the agent session; tools never switch anything off. One-micro first, then multi-micro. "Make sure to
avoid review churn": this is the only review of this kit; required fixes must be small and exact (the session applies them and
confirms them with the tests; no second review); the rest goes to notes.

Files: the kit `ord_fe/` (tools, `RUNBOOK_ord_fe.md`, `tests/`), `DELTA.md`, the implementer's brief `implementation_brief.md` and
report `implementer_report.md`; the approved bases `approved/rehearsal_fe/` (R138) and `approved/cal_fe/` (R139) with their reviews in
`reviews/`; the strategy source `ref/FastEval50K_v43.cs` with `ref/RECOVERY.md` and `ref/ANALYZER.md`.

1. Scope: is every change to an approved file listed in `DELTA.md` and needed for ordinary sessions; any behaviour change hidden in a
   copied file?
2. Safety: can any tool switch a row off, close a position, cancel an order, request a HOLD or press a dialog (other than the approved
   switch-on path, which refuses desired=False)? Are box jobs bounded (`# timeout=N` on line 1), masked (no account names or numbers, no
   NinjaTrader log lines), outside the guard windows, under the command-length limit?
3. Correctness: are the slot ends and check times right for v43 (Strategy 6 at night, VORB at the open, VBreak2 at midday); does the
   running-run evaluation detect each listed anomaly (HOLD or safety fault in the log, stale heartbeat, changed run id, unpaired or open
   orders, open position or working order after a slot, connection loss) without false alarms on normal one- and multi-micro slots; is
   the ordinary reconciliation right against v43's state record and both fee models (reported commission and cash-only), read-only; are
   the timers idempotent, with weekend/holiday handling and missed checks reported?
4. Re-run the offline tests.
Required fixes: only defects that could switch something off, leak private data, miss an anomaly listed above or raise false alarms on
normal sessions, each as an exact small patch. End with exactly one line: "RESULT: ORD KIT READY", "RESULT: ORD KIT READY AFTER FIXES"
or "RESULT: NOT READY".
