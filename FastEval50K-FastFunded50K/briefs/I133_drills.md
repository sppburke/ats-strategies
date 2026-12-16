Context (please read first): this is the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine (a7-max).
Every account here is the owner's simulated DEMO account; no real account or money is involved. You only write documents and scripts
in your current folder; you run nothing on any machine.

Work alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows),
even if other instructions you have suggest it. Do not use the network (your commands have none). Write only inside this folder; the
rest of the file system is read-only for you.

Task: the DRILL KIT for the owner's decision "All drills" (14 Dec 2026, verbatim scope: "connection cut + NinjaTrader restart during
demo trades, forward/paper charts closed/restored"), for FastEval50K v43 on the DEMO account
(`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_v43/FastEval50K.cs`, its `RECOVERY.md` and `ANALYZER.md`). The drills
come after the ordinary DEMO sessions; their purpose (review R143 section 5 item 4, in
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R143_fasteval_live39.md`) is to establish the bot's observed
behaviour under connection loss and a NinjaTrader restart while a DEMO trade is open, and the recovery afterwards.

Read first: the calibration kit `bot/cal_fe/` (`RUNBOOK_cal_fe.md`: a one-micro drill trade at a fixed time on a DrillOnly row, an
automated watch with at most one manual HOLD request, the owner switches the row off; reviewed in `reports/R139_calfe.md`), the
approved tools `bot/rehearsal_fe/` (row setup, switch-on, state read, account view, `manual_on.ps1`/`manual_release.ps1`, emergency
`pos_close_*.py`/`order_cancel_any.py`, reconciliation; `reports/R138_toolsfe.md`), the NinjaTrader restart used once on 11 Dec
(`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/results/nt_restart_1211.sh`, `.../2026-11-28-optimization/a7/win/nt_exit.py`,
`.../2026-12-08-per-future/prep_1214_m3/lib/nt_recover.sh`), the box helpers in `/mnt/data/orderflox-research/box/a7/` (`job.sh`,
`run.sh`), and the paper/forward chart upkeep scripts (`/mnt/data/ats-strategies-backtests/2026-12-03-regime-research/paper/box/upkeep/`
and `.../fwd/upkeep/`), which keep other charts open on the same NinjaTrader.

Deliver in `drills/`:
1. `RUNBOOK_drills_fe.md`: two drills, each on its own evening, each a one-micro drill trade at a fixed time on a DrillOnly row (the
   calibration pattern): D1 connection cut (disconnect the trading connection a fixed time after the entry while the bracket is
   working, reconnect after a fixed interval) and D2 NinjaTrader restart (exit NinjaTrader with the position open, restart it, restore
   the workspace). For each: preconditions (the owner's consent for that evening's restart, given in the session; the paper/forward
   charts closed before and restored after, with the upkeep scripts; no other enabled row; guard windows), exact steps, what the bot
   must show (from the code and RECOVERY.md: its HOLD texts, the protective orders and exits on the server side, the state file and
   heartbeat), what the tools observe and record, pass criteria, and the recovery (RECOVERY.md's stopped reconciliation, the manual
   switch). The owner switches the row off; tools never switch a row off, close or cancel anything except where RECOVERY.md's emergency
   path requires it and the owner has asked for it.
2. The scripts the runbook needs, reusing the approved tools and the 11 Dec restart scripts (copies with the smallest changes, each
   change listed in `DELTA_drills.md`), and offline tests with stubs for every script that decides anything.
3. `QUESTIONS_drills.md`: what only the owner can decide (for example the evening, the cut length), each with a recommended option.
Box and privacy rules your tools must follow: box output always through `/mnt/data/orderflox-research/playback/mask.py` plus
`sed -E 's/DEMO[0-9]+/DEMO/g'`; print "DEMO", never account names or numbers; never print NinjaTrader log lines (only counts, times,
yes/no flags); never read or print `C:\ats\secret\*` or any key file; nothing on the box in the guard windows (weekdays 06:25-06:45,
07:25-07:45, 08:10-08:30 CT; `/mnt/data/orderflox-research/box/guard.sh`, exit 0 = blocked); `# timeout=N` on the first line of every
box job; encoded PowerShell command lines under ~8,100 base64 characters; UI jobs only through `job.sh` in the a7-max session; never
`pkill -f` a pattern in your own command line.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
