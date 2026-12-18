Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine; simulated DEMO
account only. You edit files in your current folder (`bot/impl_drillfix`, a copy of the deployed drill kit `drills/`) only and run
offline tests there. Do not start other agents. Do not use the network. Run nothing on any machine.

Owner decisions in force: "Drills Mon, live Tue 22" (16 Dec ~19:55): both drills on Monday 21 Dec evening after the one-micro
ordinary session (D1 connection cut, then D2 NinjaTrader restart ~20:00 only after a clean D1; owner present; separate D2 restart
consent that evening); "Use the defaults" (one long micro, 90 s, 60 s cut, 30 s down, one HOLD request, no observation-only startup).
Build v44 throughout (no recompilation until Wed 23 Dec: the FastFunded install moves to Wed 23). Two read-only preflights found these
problems (`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/I157_monday_preflight.md` §§2.2 (D2 part), 3.1-3.4, 4.2 and
`.../I156_fri_sun_preflight.md` "Monday drill and review handoff"). Apply exactly these, nothing else (owner's rule: no review churn;
your regression tests are the confirmation; each must fail on the unchanged kit and pass on yours; show both runs):
1. `drills/RUNBOOK_drills_fe.md` (+ `QUESTIONS_drills.md` where it contradicts): the explicit Monday same-evening exception with the
   settings table of I157 §3.2 (EVENING 2026-12-21, DAY 2026-12-22, BUILD v44, PREV_ROUTE ordinary / post_drill, DRILL 18:30 / 20:00,
   START_BY, PACE_UNTIL, WINDOW_OPEN, ENTRY_LATEST, EXIT_LATEST, END_BY, FAULT_MAX_SEC 180 / 600 exactly as given there); D1 rolls the
   ordinary record to 22 Dec, D2 keeps D1's settled floor, model and daily P&L, cash, execution count and predecessor refreshed per run,
   actual signed B8 values; D2 preparation ~19:15 only after D1 settlement, release, removal and chart restoration, with the separate
   consent then, else defer D2; the owner present from ~17:45 (I157 §3.1); D2's P3 uses D1's successful pre-fault `sr_*.txt` (its
   clean_restart PASS) and D2's `history.before.json` is D1's verified `history.json` (I157 §2.2/§2.3); remove wrong example
   dates/builds.
2. I157 §3.3: enforce the one HOLD request per evening across both drill folders of that evening (including the fallback branch);
   if D1 used it, D2 is deferred unless the owner explicitly authorizes another (a recorded owner authorization file, never created by a
   tool).
3. I157 §3.4: require `float(env["CASH_ONLY"]) == -1 or st["entry_cash"] is not None` before publishing READY and in `can_inject()`;
   require a positive verified round turn before setup; check that B8's model cost agrees with the drills' fixed 2.00 (refuse
   otherwise).
4. I157 §4.2: extend the drill-reconciliation output filter to keep the exact lines `fee_check_ok=True` and `fee_check_ok=False`.
Keep every existing check. Run all eight offline suites of the kit (see its tests; `../ord_fe/tests/approved.sh` shows the stub style)
and record exact commands and totals in `TEST_RESULTS.txt`; write `FIXES_MONDAY.md` (one unified diff per file).
End your final message with "IMPLEMENTED" or "NOT COMPLETE".

Note (16 Dec ~20:50): an earlier attempt of this same task stopped because the machine's sandbox could not start (a stale removable-drive mount); that is fixed now. Your folder may already hold that attempt's files: check them, continue from them where they are right, and verify everything with the tests.
