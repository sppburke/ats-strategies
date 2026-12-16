Context (please read first): this is the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine (a7-max).
Every account here is the owner's simulated DEMO account on NinjaTrader's Simulation connection; no real account or money is involved.
Every "payout", "account", "floor" and "reserve" in the code is a variable of the strategy's own model.

You are building the tool kit for the ORDINARY DEMO sessions of FastEval50K v43 (the installed build after today's 16:00 installation;
source `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_v43/FastEval50K.cs`, sha256 f46772fd...). Work in your current
folder (`bot/impl_ordfe`); read anything else, write nothing outside it. Do not start other agents. Do not use the network. You never
run anything on the box: all tests are offline (stubs, as in `bot/cal_fe/tests/`).

The owner's decisions (verbatim, 16 Dec 2026): "Bot + morning checks (Recommended)": the row stays on across sessions; the bot's own
safety holds stop new entries on any anomaly; an automated check after each slot and each morning reads the state, the account and a
reconciliation, and reports to the agent session; tools never switch anything off (the owner switches the row off by hand). Order: one-
micro ordinary trades first (`MaxMicros=1`), then multi-micro (`MaxMicros=40`, after a clean one-micro day; changing it needs the owner's
switch-off, then the agent reconfigures and switches on), later the owner's drills (not in this kit). "Make sure to avoid review churn":
one round, one review; reuse the approved tools and change them only where ordinary sessions need it.

Approved tools to reuse (read them first): `bot/rehearsal_fe/` (review R138: row setup `row_setup.sh` + `fp_1_configure_v18.py` +
`fp_2_press_ok_v18.py`, switch-on `enable_row.sh`/`fp_3_enable.py`/`conf_ok.py`, `state_read.ps1`, `state_eval.py`, `tabs_full.py`,
`reconcile.sh` + `demo_reconcile2.py`, `log_grammar.py`, `runs_check.py`, `box_ps.sh`, `RUNBOOK_fe.md`, `FLAT_fe_checklist.md`) and the
calibration kit `bot/cal_fe/` (review R139: `RUNBOOK_cal_fe.md`, `enable_cal.sh` + `fp_3_enable_cal.py` (refuses desired=False),
`cal_morning.sh` (systemd-timer poll, FINDING files), `tools/` copies with `cal_faults`, `tests/`). The reviews are in
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/` (R138_toolsfe.md, R139_calfe.md); the code reviews R143/R144 there
describe v42/v43's ordinary live behaviour; `bot/impl_v43/RECOVERY.md` and `ANALYZER.md` describe the logs and state files.

Build, in `ord_fe/` (with `tests/`):
1. Ordinary row setup: the same disabled-row creation as `row_setup.sh` but with ordinary settings (`DrillOnly=False`, empty
   `DrillTimes` and `DrillAccount`, `MaxMicros` 1 or 40 as an argument, `VerifiedRoundTurn`, `CashOnlyEntryPerMicro`, `CostPerMicro` as
   arguments: their values come from tomorrow morning's calibration evidence review, so they are inputs, never defaults; every other
   property exactly as in the approved row settings). It never switches the row on.
2. Switch-on: the approved switch-on path for that row (like `enable_cal.sh`: refuses any desired=False action; keeps `# timeout=N` on
   the first line of every box job).
3. The checks ("after each slot and each morning"): derive the slot ends and flat times from the v43 code (Strategy 6 at night, VORB at
   the open, VBreak2 at midday) and run a read-only check a few minutes after each slot's flat time and once each morning: state read,
   complete account view, `state_eval`-style evaluation of a RUNNING ordinary run (heartbeat fresh and advancing, flags, run id stable,
   HOLD / safety-fault / connection lines counted, the slot's entries, protective orders and exits paired and closed, account flat with
   zero working orders after the slot), and once per trading day an independent reconciliation of that day's trades and cash with the
   strategy's state record and the configured fee model (a new ordinary mode of `demo_reconcile2.py` / `reconcile.sh`, read-only, masked).
   Each check writes its evidence in a run folder and ONE summary line, and a FINDING file (as `cal_morning.sh` does) that wakes the agent
   session: `ORD OK <slot>` or `ORD ATTENTION <slot>: <reason>`. Never an OFF, Close, cancel, HOLD request or dialog press.
4. The schedule: systemd user timers (absolute paths, like the calibration's B2 units) for the checks across a week, idempotent,
   with weekend and holiday handling (no check where no session ran; a missed check is reported, not retried in a loop).
5. `RUNBOOK_ord_fe.md`: preconditions (the calibration row removed; the fee values from the evidence review; no other enabled row; the
   FastFunded50K Analyzer check finished when it shares the day), steps (row setup, switch-on, timers, what each FINDING means and what the
   session does: report to the owner; the owner switches off), the MaxMicros 1 -> 40 change, and the box rules below.
6. `DELTA.md`: every reused approved file, every changed or new file, with the reason for each change.
Box and privacy rules (they also bind your tools' output): box output always through `/mnt/data/orderflox-research/playback/mask.py`
plus `sed -E 's/DEMO[0-9]+/DEMO/g'`; print "DEMO", never account names or numbers; never print NinjaTrader log lines (only counts,
times, yes/no flags); never read or print `C:\ats\secret\*` or any `.env` key file; nothing on the box in the guard windows (weekdays
06:25-06:45, 07:25-07:45, 08:10-08:30 CT: `/mnt/data/orderflox-research/box/guard.sh`, exit 0 = blocked: a check due in a guard window
runs right after it); encoded PowerShell command lines under ~8,100 base64 characters; UI jobs only through `box/a7/job.sh` in the
a7-max session; never `pkill -f` a pattern in your own command line.

Tests: offline end-to-end cases with stubs (normal one-micro slot, normal multi-micro slot, a HOLD in the log, a stale heartbeat, a
working order left after a slot, an open position after a slot, a reconciliation difference, a missed check, a guard-window deferral,
weekend), all passing; plus the unchanged approved suites you touch.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and exactly what is missing).
