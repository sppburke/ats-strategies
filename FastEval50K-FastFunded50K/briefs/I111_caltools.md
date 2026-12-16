You are correcting the calibration tools of FastPass50K, a NinjaTrader 8 strategy, and replacing their human operator with an
automated supervisor, in your current folder. Do not start other agents. Do not use the network. Write only inside this folder.
Never contact the trading machine: no ssh, no `job.sh`, no `run.sh`, no `box_ps.sh` against the real host. Everything here is
tested offline with mocks. Do not modify the strategy source.

## Background

The bot trades a simulated DEMO account on a Windows machine (a7-max, NinjaTrader 8.1.9.1). The owner has renamed it **FastEval50K**
(formerly FastPass50K; its funded counterpart is FastFunded50K). The calibration build is **FastEval50K v35**
(`v35/FastEval50K.cs`, notes `v35/CHANGES.md` with the rename section and the exact text audit of every changed literal,
`v35/RECOVERY.md`; its predecessor v34 `v35/FastPass50K_v34.cs`): R126's corrections and the rename (class, `Name`, build label
`FastEval50K v35, module <id>, Calculate=OnBarClose`, state folder `Documents\NinjaTrader 8\FastEval50K`, Print/Note texts).
Its code review is `reviews/R128_code_review_v35.md` when present (R126 for v34: `reviews/R126_code_review_v34.md`). Before ordinary
trading, one supervised calibration trade runs at an 18:30 CT bar close on DEMO: long one micro MNQ, stop 40 ticks, target 80 ticks,
timed exit after 10 minutes. The procedure so far is `tools/RUNBOOK_1216_evening.md` sections B and C (written for the old name;
section A there is Wednesday's installation of v33, still named FastPass50K, and its flat tests). The calibration evening also
installs v35 at the 16:00 break and runs its flat tests first (R126: the successor needs its own installation, regressions and flat
tests), so every tool for that evening must work with the new name.

The last tools review (`reviews/R123_tools_review.md`, section 5) found seven HIGH defects in section B's tools, B1-B7, and decided
"Do not run B1-B6 ... with v32". The owner then decided (15 Dec, verbatim): calibration backstop "Automate it, no one needed":
the human operator of runbook B2 (R109 2.12: the owner at the machine from 18:15 to 18:45 to answer a blocked dialog, inspect the
exposure and close by hand) is replaced by a reviewed automated path. The calibration then runs on the first evening when the
build, these corrections and the automated path are all approved and that build's flat tests have passed.

Fixed rules for the automated path (owner and R123 B7): no human at the machine during the calibration; never an automated Close
of a position and never an automated press of a confirmation dialog (`pos_close_close.py`, `pos_close.py` and `dialog_confirm.py`
are not part of the calibration route); any residual position after the route is left for the owner's own manual route, and the
owner is told. The account is DEMO only (simulated); never any other account.

## The machine interfaces (as the tools use them; see the scripts)

- Desktop jobs: `job.sh <script.py> <timeout>` puts a Python UI-automation job into the machine's inbox; one Session Agent runs
  jobs strictly one after another. A job passes only if its last non-empty line is `[exit 0]`. A running job cannot be preempted
  (restarting the agent does not stop an in-flight job), so a desktop job can outlast any deadline: `enable_row.sh`,
  `disable_row.sh`, `tabs_full.py`, `order_cancel_any.py` are desktop jobs (timeouts up to 570-650 s).
- PowerShell over ssh, independent of the desktop queue: `box_ps.sh <file.ps1> <timeout> [since]` (output masked). The state read
  SR (`state_read.ps1`: record, two heartbeat samples 7 s apart, log) and the bot's file kill switch `manual_on.ps1` (creates
  `DEMO<n>.manual` under the bot's gate; the bot then latches a manual HOLD: "no authored orders until reconciliation and restart",
  RECOVERY.md sections 2-3) use this path. `manual_release.ps1` removes the switch (only after a stopped reconciliation).
- Evaluators run locally: `state_eval.py` (SE; stages flat_start, clean_restart, handoff_ack, stopped with routes r1/r2/r3/
  emergency, cal_done; exit 0 PASS, 1 FAIL, 3 STOPPED, RECOVERY UNRESOLVED), `log_grammar.py`, `runs_check.py`, `reconcile.sh` ->
  `demo_reconcile2.py` (FLAT and CAL modes; RESULT: RECONCILED / NOT RECONCILED; posting always `POSTING UNVERIFIED`).
- Guard windows: `/mnt/data/orderflox-research/box/guard.sh` exit 0 = blocked (weekdays 06:25-06:45, 07:25-07:45, 08:10-08:30 CT).
- The supervising Claude session is woken by a file `/mnt/data/orderflox-research/box/watch/findings/FINDING_<name>` (a few lines
  of plain text); it relays information to the owner. The supervisor must not depend on that session for any action.

## What to do

0. The rename of the tools (owner: the rename goes into the next installed build "together with all tools, runbooks and notes").
   Every tool under `tools/` that names the bot, its files or its texts moves to FastEval50K, matching v35's exact texts (its
   CHANGES.md text audit): the state folder in `state_read.ps1`, `manual_on.ps1`, `manual_release.ps1` and `demo_reconcile2.py`;
   the strategy name the UI scripts select or inspect in NinjaTrader (`fp_*.py`, `conf_ok.py`, `tabs_full.py` and the others);
   the build-label and Output patterns (`state_eval.py`, `log_grammar.py`, `runs_check.py`, `install_1216/outclear/*.py`,
   `install_1216/check_meta.py`); the Analyzer queues and their strategy name; the Analyzer picker check (`sa_reopen_fastpass.py`,
   copied here). Keep each original as `<name>.before_i111`; list every changed line in CHANGES.md. Then derive the next
   installer `tools/install_next/` from `tools/install_1216/` (date and names as parameters): it places `FastEval50K.cs` as a new
   strategy file, removes the remaining FastPass50K DEMO row first and moves `FastPass50K.cs` out of NinjaTrader's strategy folder
   into an archive folder (the old class and its state folder `Documents\NinjaTrader 8\FastPass50K` stay as evidence, never
   deleted), compiles, verifies the loaded build `FastEval50K v35`, runs the evaluation regressions against the archive as before,
   and checks that the new state folder holds no DEMO files before the first start (the v31 set-aside step 12 is not needed for a
   new folder). Write the evening's runbook `tools/RUNBOOK_cal.md` (see 3) to cover the installation and flat tests (A) as well.
1. Correct B1-B6 exactly as R123 section 5 states them, with the smallest changes, in the copies under `tools/` (keep each
   original beside it as `<name>.before_i111`):
   - B1: runbook commands: `--prev-route r2` at B3; `--drill <time>` on unmarked scheduled handoffs; `--route emergency` on the
     abort and missed-entry stopped commands.
   - B2: `state_eval.py`: the flat-history predicate applies to the scheduled clean startup too, allowing exactly its one
     authorized preamble drill line.
   - B3: `demo_reconcile2.py`: the logged fill-based deadline must agree with the entry execution; FPX request, order and fill
     chronology verified against it (R123's case: submission 18:30:00, fill 18:30:09, timed exit 18:40:00 must fail; the
     effective deadline was 18:40:09).
   - B4: sequential FPX1/FPX2 only, the expected Sell 1 Market terms, strict recognition of every outcome candidate, proven
     zero-fill refusal and the 30-second retry interval (R123's cases: `FPX7`, a Limit FPX, a retry one second after refusal, a
     malformed uncertain outcome must all fail).
   - B5: entry and closer signal fields, booking order (no booked close before its execution observation), individual reported
     commissions and aggregate fee evidence checked against the corresponding records; keep `POSTING UNVERIFIED`.
   - B6: B6's accepted log line count and digest passed into CAL; the stop line must remain the final line; the complete log
     rechecked through the second account read (a safety fault appended after the accepted stop must fail).
   Match every pattern against v35's exact literals (v35/CHANGES.md text audit; v33/v34's earlier audits are in the same notes).
   If R128 is present and requires changes to the calibration's evidence (new or changed log texts in a successor), list them as
   open items; do not guess texts that do not exist.
2. B7, the automated supervisor. Write `tools/cal_supervisor.sh` (bash, runs on the Linux host as a user service; parameters: the
   trading date, the drill time, the reconciled baseline cash, the previous run id and route, the loaded module id and build). It
   owns the calibration timeline of runbook B (switch-on by 18:15, clean start qualified by 18:25 or abort, the drill window,
   expected end, stop and reconciliation) and replaces every judgment of the human operator with a rule. Requirements:
   - Clock-driven abort independent of the desktop queue: at each deadline the abort starts on time whatever desktop job is
     running. The first protective action is `manual_on.ps1` over `box_ps.sh`, then SR + SE `handoff_ack` (marked when a
     reservation exists). Desktop jobs run with their own timeouts in the background; the supervisor never waits on one past a
     deadline.
   - R123 B7: OFF, a verified shutdown (SE `stopped` with the right route) and a stopped reconciliation are required
     unconditionally before the route ends; an acknowledged manual HOLD is interim protection only.
   - Never remove live protection from an open position by an automated action. Determine from the repository evidence (the
     earlier reviews in `reviews/`, RECOVERY.md section 5 "Account for disable or shutdown actions that can affect protection",
     and the rehearsal tools) what switching the row off does to the strategy's working stop and target on this installation; if
     the evidence does not settle it, the supervisor treats a switch-off as possibly cancelling them. Design the order of HOLD,
     waiting for the position to end on its own stop, target or timed exit, and OFF accordingly, with hard time limits, and state
     the residual cases in which the owner's manual route is needed (the position stays on its protection, or unprotected if it
     already was; the supervisor writes a FINDING file and stops acting on orders).
   - Every abort trigger as a rule: B3 not PASS by its deadline; any SE FAIL or exit 3; SR unavailable beyond a stated limit
     while a reservation or position is possible; any unexpected HOLD, reservation, order, execution or position; a desktop job
     failing or timing out; the guard window; the wall clock past the route's last deadline.
   - A complete, time-stamped log of every action and evidence file (new file names each time; masked output only), and a
     FINDING file at each abort, residual exposure and at the end.
   - A dry-run mode that prints the planned timeline and commands without running any of them.
3. Rewrite runbook sections B and C for the automated route as `tools/RUNBOOK_cal.md` (date and times as parameters; the start
   conditions: build approved for the calibration, these tools approved, that build's flat tests passed; the supervisor's
   readiness check before the switch-on; what the supervising Claude session may and may not do during the window).
4. Tests, offline: re-run the existing suites unchanged and with your corrections (`harness/rc107/harness.py` and `t113.py`
   for demo_reconcile2.py; `harness/se113/gen.py` with `new_cases.py` and `tests_1216/se_conn_run.py` for state_eval.py; edit
   only their hard-coded paths so that they use your copies and write inside this folder), add a negative retest for each of
   R123's B1-B6 scenarios, and test the supervisor against a mock machine (fake `box_ps.sh`, `job.sh` and outputs, a fake clock),
   including: a desktop job that hangs past a deadline (the abort still starts on time), `manual_on.ps1` failing or finding an
   existing switch, SR failing, SE FAIL at B3, a scheduled startup with a connection exception (v35, like v33 and v34, HOLDs at once on a scheduled
   start; R122: no deferral there), a reservation without an entry, an entry with an incomplete bracket, a timed exit refused,
   and a clean calibration end to end.
5. Write `CHANGES.md` (per finding: what changed, file and lines, the tests) and `SUPERVISOR.md` (the timeline, every rule and
   deadline, the residual cases, what is still manual for the owner). End your final message with `IMPLEMENTED` or, if something
   cannot be done offline or correctly, `BLOCKED: <reason>` with what you did.

## In this folder

`tools/` (the current rehearsal tools, runbook v17, the flat checklist, `install_1216/` and `sa_reopen_fastpass.py`), `v35/`,
`reviews/` (R123, R125 and R127 tools reviews, R121 earlier tools review, R122/R124/R126 code reviews, R128 when present), `tests_1216/` (current
tests and results), `harness/` (the shared test kits; `harness/README.md`), `evidence/` (the 15 Dec state reads).
