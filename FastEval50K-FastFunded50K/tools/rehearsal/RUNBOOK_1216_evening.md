# FastPass50K rehearsal, Wednesday 16 December 2026 evening (DEMO, Simulation connection only), v17: build v33 if R124 approved it for the installation and flat tests, otherwise v32; derived from v16 (after R123)

**Owner 15 Dec 20:57 (AskUserQuestion): "Install + flat + calibration" for Wed 16 Dec: section A (install of v32 and the flat tests)
tonight; section B (the one-micro calibration) only if every step of A passed, R122 approved v32 for the calibration, and the owner
is ready as B2 requires. Otherwise B is not run tonight. v16 changes against v15: I = install_1216 (A0a/A0b before the install, the
loaded module id seeded by the install's first attempt), the trading date 2026-12-17, and A3's enable check (line 7).**

**v17 (owner 15 Dec ~21:13-21:50, AskUserQuestion): "Newest approved build": A0 stages v33 if R124 accepted v33 for the installation
and the flat tests, otherwise v32 (as accepted by R122). Section B is NOT run on 16 Dec: R122 did not approve v32 for the calibration,
R123's B1-B7 are open, and the owner chose an automated backstop in place of B2's human operator ("Automate it, no one needed").
The calibration runs on the first evening when the build, the B1-B7 corrections and the automated backstop are all approved and that
build's flat tests have passed (owner: "Yes, first ready evening"), under its own runbook. Tonight ends after A13 or A-abort.**

Owner's decisions (15 Dec): one supervised one-micro calibration trade today, after the install and the regression checks; the
manual order-control test (done 09:53-09:56, accepted by R101 8.1) and closing any leftover DEMO position from Basic Entry.
All times CT. H = bot/rehearsal, I = bot/install_1216, J = `bash $S/a7/job.sh <script> <timeout>` piped through the key mask and
`sed -E 's/DEMO[0-9]+/DEMO/g'`; a job passes only if its LAST non-empty line is `[exit 0]` (job_ok). SR = `bash H/box_ps.sh
H/state_read.ps1 90 "<since, box clock>" > f` (a new file each time; it counts only when box_ps.sh exits 0). SE = `python3
H/state_eval.py <stage> f --day 2026-12-17 ...`. R105 7.11.3: every SE, abort and emergency checks included, reads a fresh SR that
succeeded; an SR file is never reused. BUILD and the module id: `BUILD` in I/target.env and the LOADED module id in I/10_loaded_mvid.txt (step 10; NinjaTrader runs its own in-memory compilation, so the id in I/05_mvid.txt, read from the DLL file, differs: 15 Dec 16:11). v16: install_1216.sh seeds I/10_loaded_mvid.txt from this install's FIRST Analyzer attempt (exactly one Output line `FastPass50K <BUILD>, module <id>, Calculate=OnBarClose`, BUILD from I/target.env) and never reseeds it; that id is used for A1, A4 and A11, and any other id at A4/A11 is a FAIL (A-abort).
Account printed as DEMO only. Direct, continuous supervision throughout; no step starts before the previous one passed.

SE verdicts: `PASS` (exit 0); `FAIL` (exit 1); for the stopped stage also `STOPPED, RECOVERY UNRESOLVED` (exit 3): the run gave up
submission authority (its own stop line, heartbeat frozen) but its stop line, record or heartbeat does not show the expected
settlement. Exit 3 is never a pass. R113 F6: in section A every FAIL, every exit 3 and every unsuccessful or uncertain step goes to
A-abort and only there (never to B or C); section C belongs to section B. Each SE prints what the next step needs: an active stage
prints `accepted audit (the next stop's --min-audit): <time>`, a stopped stage prints `A10 release argument (log lines:digest): <n>:<sha256>`.

## A. Install and flat tests

| # | Step | Command | Pass when |
|---|---|---|---|
| A0 | Stage the approved build (before A0a; v17: the build chosen from R124's result and logged in LOG.md before this step) | v33 if R124 accepted it for the installation and flat tests: `bash I/stage_v33.sh`; otherwise `bash I/stage_v32.sh` | the script prints `src = v33` (or `src = v32`) and the installer's header test passes (its last line `INSTALL 1216 DONE ...` with no STOP); I/target.env holds, for v33, NEW=f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd, CHECK 'FastPass50K v33, module ', BUILD=v33; for v32, NEW=f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81, CHECK 'FastPass50K v32, module ', BUILD=v32 (R123 I3) |
| A0a | Box state before the install (by 15:30, outside the guard windows) | SR (no SINCE) to a new file; `python3 H/a0a_check.py <that SR>`; `python3 H/runs_check.py <that SR>` | `A0A STATE UNCHANGED` (R123 I1: every key line of the 15 Dec 20:41 state read `1215_sr_diag_stop_204059.txt` in the same order and with the same value: files, the record, both heartbeat samples with their times and flags held=True, manualHold=False, recoveryRequired=False and run 72dda778..., log count 10, sha256 6a79f8c9..., terminated, identity counts; the same log lines; box times at least 7 s apart) and `ALL RUNS STOPPED`. Anything else: no install, the owner decides |
| A0b | Remove the v31 DEMO row (by 15:50) | J `H/fp_5_remove_old_remove.py 300`, then J `H/fp_5_remove_old_check.py 300` | rows 271 -> 270, every other row unchanged and off, the other DEMO row exactly VORB Open / MNQ MAR27, off; then `DEMO FastPass50K rows: 0` and `enabled accounts: []` (install step 1 checks the same). Anything else: no install |
| A1 | Install (start 16:00-16:50) | `bash I/launch_1600.sh` (started before 16:00; runs `I/install_1216.sh` once at 16:00:15) | every step (job_ok and whole-pipeline status on every producer); compile and DLL text check (`FastPass50K <BUILD>, module `); exactly one DLL file module id (`05_mvid.txt`, recorded only); `SNAPSHOT OK` (snapshot source = NEW, DLL = step 5); NinjaScript Output open (step 10); runner started and `alive after wait: 0`; before each attempt `OUTPUT CLEARED` (Output 1 cleared and free of any "FastPass50K v" line, R107 2.1); both `META: OK`, which includes every queued setting read back in the property grid and (R105 7.11.1) the loaded build: the Analyzer run's own output holds exactly one `FastPass50K <BUILD>, module <the loaded module id, I/10_loaded_mvid.txt>, Calculate=OnBarClose`; after each attempt `log acquired: True` and `relevant error lines: 0` over the complete NinjaTrader log window (R107 2.2); both comparisons exit 0 with `RESULT: IDENTICAL`; step 12: a fresh `reconcile.sh ACCOUNT` = RECONCILED (nine orders, five executions, no position or working order, $50,565.08), then (R123 I1/I3) the account's four v31 files, each byte-exact against the 15 Dec 20:41 state (record and both heartbeat samples 7 s apart; log sha256 6a79f8c9..., 10 lines), moved aside as `moved aside: DEMO.txt`, `DEMO.log`, `DEMO.txt.heartbeat`, `DEMO.lock` (suffix .v31_1216) and `DEMO files now: 0`; step 10 additionally prints `first baseline attempt pinned for the loaded module id: <attempt>` and `loaded module id seeded from this install's first attempt (...): <id>` (R123 I2) |
| A2 | Flat row (no drill time) | `bash H/row_setup.sh flat 50565.08 - 1` | `ROW READY (disabled): flat` |
| A3 | Switch on, not before 17:00 CT (the reopen; R109 2.12.1) | `bash H/enable_row.sh flat` | `ROW ON: flat` (only the documented Order Confirmation interruption accepted; v16: its line 7 may also list the known chart titles 'Chart - ES MAR27' (at most twice) and 'Chart - NQ MAR27' (at most once) in front of the notice, as on both 15 Dec enables; notice acknowledged; `INSPECTION OK`: 271 rows, FastPass50K row 1 on, every other row off). Any other ending = possibly enabled: A-abort at once (R113 F6) |
| A4 | Clean flat startup (after 17:00) | SR (no SINCE: the whole new log) and only if it succeeded: SE `flat_start --mvid <id> --build <BUILD>` | VERDICT PASS (exactly one build line `FastPass50K <BUILD>, module <id>, Calculate=OnBarClose`, immediately before this run's startup line; no drill line; settings exactly: session close enabled=True, 30 s, tick 0.25, point value 2, fees unknown; MaxMicros 1, quantity Strategy, brackets PerEntryExecution; startup: stateOk, connected, flat, no recovery; live on MNQ 03-27, start 50565.08, active contract True, evaluation, before its watchdog start; 17-key record, clean; dates 2026-12-17; samples at least 7 s apart, fresh, ordered, advancing, flags T/F/F/T/T/F); write down run R1 |
| A5 | Flat reconciliation | `bash H/reconcile.sh FLAT 2026-12-17` | `RESULT: RECONCILED` (job_ok) |
| A6 | Handoff request | `REQ=$(date -u +%Y-%m-%dT%H:%M:%SZ)`; `box_ps.sh H/manual_on.ps1 60` | `Request creation completed ...` |
| A7 | Acknowledgment | SR; SE `handoff_ack --run R1 --request-utc $REQ` | VERDICT PASS (switch present; R1's whole switch history is exactly one MANUAL ON for R1 after REQ, before both samples, on DEMO.manual (R113 F3); flags T/T/T/T/T/F; record still the clean baseline; no reservation); write down AUD7 = its `accepted audit` |
| A8 | Stop | `bash H/disable_row.sh flat_a8`; SR; SE `stopped --run R1 --expect-recovery False --route r1 --min-audit <AUD7>` | `ROW OFF`; VERDICT PASS (R110 route r1: R1's one MANUAL ON, the manual-recovery HOLD alone, the switch still present, frozen held/manualHold True with its audit after the handoff; R1's own stop line with no pending signal, stateOk and validated True; heartbeat frozen, valid, written before the stop line, its audit not older than AUD7; nothing logged after the stop; record clean); write down REL = its `A10 release argument` |
| A9 | Reconcile while stopped | `bash H/reconcile.sh FLAT 2026-12-17` | `RESULT: RECONCILED` |
| A10 | Release | `box_ps.sh H/manual_release.ps1 90 "<REL>"` (R113 F5: REL = `<log lines>:<log sha256>` from A8's SE; under the exclusive lock the log must still have exactly that many lines and that SHA-256 digest, end with R1's stop line, and keep both through the 20 s still check) | `removed: DEMO.manual while holding the instance lock`; gate and lock kept |
| A11 | Clean empty-schedule restart | `bash H/enable_row.sh flat_a11` (anything but `ROW ON` = A-abort); SR; SE `clean_restart --prev-run R1 --prev-route r1 --mvid <id> --build <BUILD>` | VERDICT PASS (R1's one clean stop with no pending signal, the preamble boundary; R1 followed route r1: one MANUAL ON, no OFF, the manual-recovery HOLD alone, no entry, order, execution, exit or booking line; nothing but the legitimate preamble since R1's verified stop; no switch transition in R2); write down run R2 and AUD11 = its `accepted audit` |
| A12 | Stop again | `bash H/disable_row.sh flat_a12`; SR; SE `stopped --run R2 --expect-recovery False --route r2 --min-audit <AUD11>` | `ROW OFF`; VERDICT PASS (route r2: no MANUAL ON, no HOLD, no switch, frozen held/manualHold False) |
| A12b | Final stopped reconciliation (R112 F5) | `bash H/reconcile.sh FLAT 2026-12-17` | `RESULT: RECONCILED` (no new order or execution, cash 50,565.08, clean record) |
| A13 | Remove the flat row | J `H/fp_5_remove_old_remove.py 300` | rows 271 -> 270, every other row unchanged and off; the other DEMO row exactly VORB Open / MNQ MAR27, off (R112 I4) |

### A-abort (R112 F6): any unsuccessful or uncertain step from A3 to A13

Stop the sequence at once. Never use section B or C, the calibration tools or the Close helper on this route.
1. Row: J `H/fp_3_inspect_off.py 570` (`INSPECTION OK` = row off, every other row off, the VORB row as expected). When the row may
   already be removed (A13 or an uncertain removal), confirmed absence counts instead (R113 F6): J `H/fp_5_remove_old_check.py 300`
   with `DEMO FastPass50K rows: 0`, `enabled accounts: []` and the expected DEMO inventory (VORB Open / MNQ MAR27, off).
   Otherwise `bash H/disable_row.sh flat_abort`; if that fails or cannot complete, the owner switches the row off by hand at once
   (PushNotification) and the inspection is repeated until `INSPECTION OK` (or confirmed absence).
2. Instance (R113/R114 F6: verified shutdown of every identified run, whether or not its stop line is already there): a fresh SR,
   then `python3 H/runs_check.py <that SR>` must print `ALL RUNS STOPPED`: every run identified by a startup or a watchdog start
   line (an orphan watchdog start counts) has exactly one stop line of its own, in the bot's complete grammar, before any line of
   another run, and the heartbeat (if any) names the last run. Then, if a heartbeat exists: SE `stopped --run <the heartbeat's run>
   --expect-recovery False --route emergency` on the same SR must give PASS or `STOPPED, RECOVERY UNRESOLVED` (both prove the stop).
   If runs are identified but no heartbeat exists: a second SR at least 20 s later must show the same `log.count` and `log.sha256`,
   still no heartbeat, and `ALL RUNS STOPPED` again. Anything else: repeat step 1 and a fresh SR until it holds; if it cannot, the
   owner. Only when no run is identified at all and runs_check says so with nothing else wrong ("the no-run fallback of A-abort step 2
   applies"; R115 F6: any grammar or completeness problem means no fallback, the owner decides): two SRs at least 20 s apart with an unchanged
   log (count and digest) and unchanged heartbeat (or none), and the row check of step 1, confirm that no instance is active.
3. Account: `bash H/reconcile.sh ACCOUNT -` and `bash H/reconcile.sh FLAT 2026-12-17`, both `RESULT: RECONCILED`; anything else
   goes to the owner.
4. Keep any manual switch and any damaged record exactly as they are (no release, no removal) until the owner has decided.

## B. Calibration (18:30 bar close, long, one micro; stop 40, target 80 ticks, hold 10 minutes; both fee settings -1, CostPerMicro 2)

**v17: section B (and C, which belongs to it) is not run on 16 Dec; kept here unchanged for reference (see the top).**

| # | Step | Command | Pass when |
|---|---|---|---|
| B1 | Calibration row | `bash H/row_setup.sh cal 50565.08 18:30 1` | `ROW READY (disabled): cal` |
| B2 | Switch on (by 18:15), only when the independent operator is ready (R109 2.12.2: the owner, with immediate access to a7-max until B6 to answer a blocked dialog, inspect the actual exposure and close by hand; otherwise no B2 and no calibration today) | `bash H/enable_row.sh cal` | `ROW ON: cal`. Any other ending = possibly enabled (A3 rule: a successful full ON inspection or a verified shutdown); a live run with the 18:30 schedule is either qualified at B3 or stopped before 18:25 |
| B3 | Clean start, by 18:25 | SR at once (write down R3 from the heartbeat as soon as its startup line is there); SE `clean_restart --prev-run R2 --drill 18:30 --mvid <id> --build <BUILD>` (one 18:30 drill line, positive yardstick); `bash H/reconcile.sh FLAT 2026-12-17` | VERDICT PASS and RECONCILED; write down run R3. Not passed by 18:20 (R109 2.12.3: early enough for an acknowledgment before 18:30; R107 2.12.2): at once `REQ=$(date -u +%Y-%m-%dT%H:%M:%SZ)` (kept) and `manual_on.ps1` (HOLD request over ssh, independent of the desktop job queue), SR and SE `handoff_ack` (also over ssh), then `bash H/disable_row.sh cal_abort` (desktop job; it may wait behind a running job). No other desktop job is started between 18:15 and B3's end. Protection is established only by an acknowledged HOLD (SR + SE `handoff_ack --run <current run> --request-utc $REQ` PASS) or a definitive shutdown (`ROW OFF` + SR + SE `stopped --run <the run actually current, from that SR's heartbeat; never R2 by assumption> --expect-recovery False`); request creation alone protects nothing. If neither is established by 18:28: the owner intervenes at once (R109 2.12.4) and continues until the row is inspected OFF, the instance has stopped and all activity is reconciled. No calibration today |
| B4 | Drill window 18:29-18:45 | J `H/tabs_full.py 300` and SR alternately, no pause, each output kept under its own time-stamped name; NinjaTrader watched directly | R105 7.11.4, kept as evidence: the entry execution and its order; ENTRY CASH = the cash right after the entry fill (comparison $50,564.14) and every later cash value; both protective IDs and their OCO; every `FPX<n>_... returned order`, `returned null` and `submission uncertain` line with its order state; the closing execution. From the first SR showing the reservation until B6 passes, an interruption follows C |
| B5 | Expected end | a fresh SR; SE `cal_done --run R3`; J `H/tabs_full.py 300` | flatness and terminal orders from the complete account view (`RESULT: COMPLETE`, 0 positions, 0 non-terminal), not from the heartbeat; SE PASS: flags T/T/F/T/T/T; record RECOVERY, recoveryRequired=1, the run's one reservation as pendingSignal, pendingDate 2026-12-17, pre-trade values 0; exactly one HOLD, "commission unverified", and no additional safety fault; one submission (drill entry long 1, 40/80 ticks) and one close booked on 2026-12-17 |
| B6 | Stop and reconcile | `bash H/disable_row.sh cal_b6`; a fresh SR; SE `stopped --run R3 --expect-recovery True --route r3`; `bash H/reconcile.sh CAL 2026-12-17 <ENTRY CASH> R3` | `ROW OFF`; stopped PASS (stop line carries the run's one reservation = the record's signal for 2026-12-17; heartbeat frozen before the stop line); `RESULT: RECONCILED` (R107 2.5/2.8/2.9): the one log of this account; R3's startup on this account and its stop; one drill authorisation for this account at 18:30 before the startup; reservation then submission (drill entry long 1, 40/80 ticks) within 60 s of 18:30 and before the bot's cutoff; entry fill within 60 s of the submission; entry and closing orders updated with their fills (2 s); protective and FPX orders updated after the entry; every new order and execution inside R3's interval; every FPX outcome of the run on this signal, at most two attempts, all `returned order` = the FPX orders; exactly one HOLD (commission unverified) and no additional safety fault; one booked close whose closer, prices and model/daily (= gross - 2) match the executions; entry FPL<n>_<id> Buy 1 Market before one Sell 1 close; stop entry-10, target entry+20, one OCO = entry execution ID owned only by them; only entry and closer filled; numeric fees; tab = database on every material term; cash stable over two reads. The posting line is always `POSTING UNVERIFIED` (arithmetic only, R107 2.10); R105 7.11.9: no fee setting changes before a stopped review of the kept posting evidence |

If the entry is missed (R107 2.12.3): `bash H/disable_row.sh cal_missed` (switch-off and enforced inspection), then SR + SE `stopped
--run R3 --expect-recovery False`, then fresh independent checks: J `H/tabs_full.py 300` (no new order, execution or position) and
`bash H/reconcile.sh CAL 2026-12-17 - R3` as evidence collector. A clean-looking heartbeat cannot exclude a submitted or late-filled
entry: any reservation, submission or uncertainty in that evidence invokes C. Never leave a row with the 18:30 schedule enabled (it would fire again the next day). The calibration
row stays off after B6. R105 7.11.6: if the drill is interrupted while an entry submission or exposure is possible (from the
reservation until B6 passes), follow C; disabling the row alone does not complete the recovery.

## C. Emergency sequence (RECOVERY.md sections 2-6; any doubt during B3-B6)

1. Exclusive recovery authority FIRST: either an acknowledged manual HOLD (fresh `REQ=$(date -u ...)`, `manual_on.ps1`, then a fresh
   SR + SE `handoff_ack --run R3 --request-utc $REQ --marked` PASS during a marked trade (the record's signal = this run's one
   reservation, both samples after the MANUAL ON line; re-read if the first sample predates it), without `--marked` otherwise) or a
   definitive loss of submission authority (`bash H/disable_row.sh emergency`: `ROW OFF` with its disabled-row inspection, then a
   fresh SR + SE `stopped --run <current run> --expect-recovery <True if marked> --route emergency`: PASS, or `STOPPED, RECOVERY UNRESOLVED`, which still proves
   the stop and leads to the stopped reconciliation). Request creation alone is not authority. The acknowledged manual HOLD stays
   the route for immediate exclusive intervention. Never two competing liquidation instructions. R107 2.12.4: whatever restored
   flatness (also cancellations alone), the final stopped reconciliation and the release need an inspected `ROW OFF` and a verified
   shutdown (SE `stopped`) first.
2. Inspect every entry, protective order, FPX and platform liquidation request: J `H/tabs_full.py 300` (`RESULT: COMPLETE`).
3. Resolve outstanding requests one at a time: J `H/order_cancel_any.py` with ORDER_ID filled (one request, never retried blind;
   success only from the final complete view: identity unchanged, terminal, fills equal in the order, the Executions tab and the
   database). Re-inspect after every transition until order IDs, executions and signed exposure agree. Every outstanding FPX and
   platform liquidation request is resolved before any Close; if a helper is in doubt, NinjaTrader's own Control Center is used by hand.
4. Residual exposure (R105 7.11.7), only after: the row off with its inspection, verified shutdown (step 1 stopped verdict), every
   order resolved, and a stopped reconciliation showing the exposure (`bash H/reconcile.sh CAL 2026-12-17 <ENTRY CASH> R3` as
   evidence collector); owner informed (PushNotification). Then J `H/pos_close_close.py 300` (acts only with no open order at all
   and the Positions tab and Basic Entry agreeing on one MNQ 03-27 position with an explicit, consistent side). It never confirms by
   itself. Exactly one dialog: `CONFIRMATION PENDING` (exit 3; title, text, buttons, handle, owner and the other windows printed;
   R105 7.11.8: never repeated blind). R109 2.11: tonight the residual Close is done by the owner by hand (supervised manual route);
   `pos_close_close.py` only if the owner cannot act, and then it re-reads the database right before its one press (no new
   execution since its first look, signed execution balance = both displays; otherwise nothing is pressed and the stopped
   reconciliation is repeated). R107 2.11: no automated affirmative confirmation tonight: `dialog_confirm.py` is not used.
   A pending dialog stays open for the owner, who reads it and answers it by hand (supervised manual route); the owner is told at
   once (PushNotification). No dialog or several after the press: `UNRESOLVED` (exit 2), the windows are left as they are and the
   stopped reconciliation decides. NinjaTrader's Control Center by hand (owner) if any helper is in doubt.
5. Fresh exposure check before anything else: tabs_full and J `H/pos_close_dryrun.py` (flat, no open order: a dry run with any open
   order is `DRYRUN NOT ACCEPTED`). Then the final stopped reconciliation (`reconcile.sh CAL ...`, a new evidence file each attempt);
   when the ordinary two-execution assumptions do not hold, or emergency manual orders carry blank attribution, a separate stopped
   reconciliation of every order and execution by hand. Release (`manual_release.ps1`) only after it.
6. Keep the recovery marker and every evidence file until the stopped reconciliation is complete; PushNotification to the owner.

The manual-order helpers `manual_order.py` / `order_cancel.py` were for the one owner-approved manual limit only (R101 8.2).
