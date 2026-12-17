# FastEval50K offline readiness changes

This copy implements I169 §§6–7 for the Monday 21 Dec DEMO evidence review. All changes are within `impl_readiness/`. The deployed kits and the baseline in `prev/` are unchanged.

## What changed

- **R1** — The review checks the HOLD request, dispatch, acknowledgment or stopped control and full run before using the recorded authorization time. HAND needs an independently observed intact position after authorization, the subsequent closed view and a matching original-bracket exit in POST. The execution times must strictly enclose authorization. A first view already flat can settle D1 or D2 without demonstrating HAND. A contradictory view fails the affected claims.
- **R2** — The review replays P3 against the saved startup read, verifies the Sunday swap and calibration binding, and compares the final ORD archive with session-off, removal and D1 history before rollover. It checks the contiguous bracket reads, installer proof, independent installed record, switch release where applicable, row removal and restoration receipts. Monday D2 requires its settled D1, the eleven-step completion receipt and the matching start before 19:15 CT. A veto, mismatched predecessor or missing conditional extra-HOLD approval blocks D2.
- **R3** — Supply the signed R149 fee verdict using `--b8` for calibration, ordinary or drill evidence. The round turn must be positive and the model cost must equal 2.00. The signed fee values must agree with the observed calibration, ordinary settings, Sunday plan and drill inputs as applicable. Human verification of B8 remains open.
- **R4** — The review requires the exact successful verdicts, full identities and matching completion evidence. It checks ordinary timing, the pair of reads used for the watch decision, qualifying END and fresh stopped POST, including fee and release details. Every summary states that even exit 0 leaves manual review and grants no authorization.
- **Procedures** — The session completes the drills and performs the verified session-off inspection. The Monday checklist distinguishes saved receipts from independent checks such as console results, timer state and operator authority. Only the owner can give the go for the first live trade.

## Verification

`TEST_RESULTS.txt` records local commands, totals and the comparison against the unchanged implementation. The original 31 test methods remain. Fixtures now carry the additional receipts, and the new regression suite uses the same synthetic archives on both implementations. The integrated synthetic control substitutes the installed identity and uses a zero-trade ordinary day. No production evidence or live system was exercised.

## Unified diffs

Paths are relative to each `impl_readiness/` tree. The before side is `prev/impl_readiness/`. New files start at `/dev/null`. This change log excludes its own contents.

### `READINESS.md`

````diff
--- a/READINESS.md
+++ b/READINESS.md
@@ -17,11 +17,27 @@
 |---|---|
 | I-set | `install_fe/{target.env,pins.env,FastEval50K_vNN_TAG.cs,05_*,09_*,10_*,12_*}`, matching installed-assembly compiler receipt and source manifest. |
 | F-set | `rehearsal_fe/TAG_sr_a{4,7,8,11,12}_*.txt`, A2–A13 step receipts, three FLAT reconciliations and the manual request/release. SR means the complete masked state read from the kit. |
-| C-set | `cal_fe/run_*/cal.env`, `state.json`, `sr_*`, accepted clean_restart and cal_done, `tf_*`, `morning_*`, matching `rehearsal_fe/*_reconcile_CAL_*.txt` and independent stopped database evidence. TF is a complete four-tab account view. |
+| C-set | `cal_fe/run_*/cal.env`, `state.json`, `sr_*`, accepted clean_restart and cal_done, `tf_*`, `morning_*`, matching `*_reconcile_CAL_*.txt` in that same run and independent stopped database evidence. TF is a complete four-tab account view. |
 | O-set | Every `ord_fe/run_*` including setup readbacks, settings, disabled, attempt, calendar, pin, startup evidence, all dated due, evidence and summary files through each last complete trading date. |
 | P-set | First drill's `prior.state` and `history.before.json`, `pre_first.json`, `pre_baseline.json`. The SR carries the stopped ordinary log. PRE carries provider order and execution terms. Match the full startup run ID to the ordinary run digest in private memory. |
 | D-set | Each `drills/run_D*_*/` including P-set, drill.env, state.json, complete SRs and TFs, fault and duration markers, accepted check, handoff evidence, post files, `reconcile_POST.*`, history, replacement, installed.state and restoration evidence. |
 | Independent | Kept provider statements, terminal order and execution views, recovery timeline, separate control route, owner decisions and monitoring qualification. Inspect locally. If unavailable, record the gap. |
+
+## Monday checklist
+
+Run the review after the session completes the drills and performs the verified session-off inspection. **Exit 0 leaves manual duties and grants no authorization.** Only the owner can give the go for the first live trade. For each step check the successful command status, exact current-run verdict and matching fresh receipts. Match the full run, trading date, Chicago times and attempt tag privately. Retain failed attempts. A poll, watch, POST or transport return code alone proves nothing about qualification.
+
+- [ ] **Calibration and B8.** Match B6, the exact NORMAL cal_done verdict, B7 `morning_done`, final `RESULT: ALL CHECKS PASSED`, stopped SR and CAL detail to the signed review. Check the unique final `RESULT: FEE MODEL VERIFIED:` line in `R149_cal_evidence.md`. Require positive VerifiedRoundTurn, measured CashOnlyEntryPerMicro and CostPerMicro **2.00** throughout the signed B8, swap plan, ordinary settings and both drill environments. Monday uses cash-only posting. Stop on execution-reported fees. Finish B4 by hand.
+- [ ] **Sunday start and P3.** Match the successful swap and Sunday re-verification privately. Keep `expected_replacement.json`, `cal_reconcile.txt`, `manual_ids.json` and `sunday.json`. Replay the saved `startup.state` against the loaded MVID, pin and stopped history. Require full-ID `diag_conn.py` success with `CONNECTING AT START: no` or the single cleared v44 pair in F. D2 P3 uses D1's accepted pre-fault clean_restart SR. Never substitute a later stopped read.
+- [ ] **Ordinary shutdown.** Check morning, night, open and midday at 08:31, 08:35, 11:20 and 14:35 CT. Match each `ORD OK <slot>` to timely `due.json`, `evidence.json` and `sent`. Require morning before 08:37, night before 08:44, final reconciliation and the digest of `2026-12-21_midday/history.before.json`. Verify timer retirement independently. Compare both `ord_one_{off,remove}_history.json` views and D1’s unchanged copy to the archive. Verify the first PRE before rollover.
+- [ ] **Fault and END.** Check both supervision markers, P1–P7 including independent emergency control, ROW READY, enable, ARMED, qualified trade, READY and timed fault under the drill runbook. Require `SIMULATION CONNECTED` for D1 or `D2 restart verified` for D2 and bound markers through `fault_ended.txt`. Match the successful state check and account view to `check_at` and `tf_started` in `state.json`. Both must fall within the watch's 90-second decision window. Match `watch.log` END to POST. Accept only D1_FLAT, D1_OPEN_HELD, D1_OPEN_UNHELD, D2_FLAT_BRACKET or D2_OPEN_PROTECTED on their respective routes. D1_OPEN_HANDOFF is a HOLD code.
+- [ ] **Open route only.** Match `hold.request`, the single `hold_*.txt` creation receipt, switch and `handoff.json` with actual `authorized_ct`. Require D1's running `sr_*.txt.handoff_ack.txt` and its marked SR or D2's verified stopped control with disabled row, frozen heartbeat and switch installed after shutdown. Preserve independent manual-route receipts for private review if no watch acknowledgment exists. Replay every contiguous `bracket/state_N.txt`, `state_N.verdict` and `view_N.txt` through **BRACKET CLOSED**. Confirm the original fill and cancelled sibling against POST. Never infer intervention from OPEN alone.
+- [ ] **Session off and settlement for each drill.** Match the tagged `SESSION OFF OK: <tag>`, inspection, `ALL RUNS STOPPED`, frozen run and flat account histories. Check `post_done`, `post_summary.txt` ending in `RESULT: ALL CHECKS PASSED`, current SR, TF, `post_reconcile_*.txt`, `reconcile_POST.*`, `fee_check_ok=True`, final `[exit 0]`, `history.json` and `replacement.json`.
+- [ ] **Record, release and removal.** Check `record_install/before.txt`, `record_install/readback.state`, sole `DRILL INSTALL VERIFIED` in `record_install/result.txt` and the independent `installed.state`. Match run, pending signal, stopped log, heartbeat, hashes, fields and timing. Verify the archive privately. For a switch require the summary's A10 count and digest, `release.private`, 20-second still check, exclusive removal and retained gate and lock. Check exact `ROW REMOVED OK: <tag>`, tagged removal and inventory receipts, 270 rows disabled, sole expected VORB row and final P6 `No drill rows. All 270 rows off.`
+- [ ] **Restore.** Require `timers.before`, preserved contracts, labels, chart inventory, `charts_after.txt`, fresh ES/NQ bars in `hb_after.txt`, `charts.restored` saying `CHARTS RESTORED OK` and no `charts.failed`. Manually confirm D2's verified start update before timer resume and all originally active timers restored. Abort recovery cannot qualify.
+- [ ] **Before Monday D2.** Require the supplied settled D1, `d1_complete.json` with all eleven PASS entries, no `bracket/defer_d2`, and `d2_start.json` bound to that completion. Require completion ≤ D2-0 start **before 19:15:00 CT**. A clean late D1 can stand alone. Match D1's installed history, full PRE balances, IDs and `post_drill` predecessor. If D1 reserved HOLD require both `owner_extra_hold.decision.txt` with `2026-12-16 Pre-authorize one more` and `owner_extra_hold.ok` for Monday D2 with that exact request UTC. Otherwise require neither. Verify restart consent separately.
+
+The reviewer checks console-only verdicts, transport status, the independent control route, timer state, private archive and operator timeline under A–F. Record missing proof as pending or attention. P3 and the bracket view verdicts are recomputed offline because the kits print them without a separate verdict file.
 
 ## Automated observations
 
@@ -44,9 +60,9 @@
 | RESID | Residual FPX sizing | No | Multi O-set and P-set. A partial close precedes the last checking decision for a filled FPX. Sum unique credited entry minus closing quantities at that point. Require positive residual below filled size, matching signed and requested sizes, and retirement. | No residual event stays conditional. Wrong size, sign or unresolved allocation fails. Check partial FPX allocation separately in H2. |
 | D1 | Connection cut and recovery | Fault reachable | D1 D-set. Require qualified D1 outcome, bound cut and recovery markers, held advancing SR inside outage, kit loss and reconnect audit with elapsed protection, cash and deadline checks, no authored exit/cancel, verified flat or authorized open route, and POST below. | No cut stays open. Pre-fault closure cannot pass. A failed or ambiguous injection, missing outage sample or unverified disposition fails. |
 | D2 | Platform stop and restart | Fault reachable | D2 D-set. Require same-evening prior consent, verified shutdown, timed downtime, later process start, same DLL, runner stopped, disabled row, matching frozen offline and final SR, no new startup, unauthorized order, HOLD or fault, and POST. | No restart stays open. Process disappearance alone is insufficient. Mismatched state, duration or DLL fails. |
-| HAND | Open-position handoff in a drill | Yes | D-set. Require an accepted open outcome with switch present, either D1 acknowledged running handoff or D2 stopped control, or verified independent handoff under the kit gate, and POST. | A bracket that flattened before handoff does not demonstrate intervention. An uncertain switch or unauthorized manual close fails. R4 still requires human review. |
+| HAND | Open-position handoff in a drill | Yes | D-set. Require exclusive authority after acknowledged D1 or stopped D2 control, a post-authorization BRACKET INTACT account view, then BRACKET CLOSED and the same original exit in POST. The independent entry and exit ticks must strictly enclose authorization. | A first view already flat, including a close during acknowledgment, can still resolve recovery separately. HAND remains unexercised. An uncertain switch or unauthorized manual close fails. R4 still requires human review. |
 
-**POST** requires the same run in the check and stopped verdicts, owner-off inspection, ALL RUNS STOPPED, passing post summary and raw reconciliation, fee check, no emergency/unresolved marker, complete flat TF, unchanged prior terms, original leg IDs, one entry and one opposing exit, no extra order, no FPX, and original OCO. Verify the authorized closing IDs when manual. Check final cash against pre-cash plus signed gross less the verified round turn, zero overlapping charges, confirmed profit against fixed start, and model and daily deltas against gross less two. Compare history and replacement to the raw receipt and the installed record to the 16 non-account fields. The account field stays private. A terminal evaluation status requires separate review.
+**POST** requires the same run in the check and stopped verdicts, verified session-off inspection, ALL RUNS STOPPED, passing post summary and raw reconciliation, fee check, no emergency/unresolved marker, complete flat TF, unchanged prior terms, original leg IDs, one entry and one opposing exit, no extra order, no FPX, and original OCO. Manual closing orders and emergency recovery require separate review and cannot qualify. Check final cash against pre-cash plus signed gross less the verified round turn, zero overlapping charges, confirmed profit against fixed start, and model and daily deltas against gross less two. Compare history and replacement to the raw receipt and the installed record to the 16 non-account fields. The account field stays private. A terminal evaluation status requires separate review.
 
 ## R144 §2.2, in source order
 
@@ -114,7 +130,7 @@
 2. Use the preserved database evidence, including raw Orders and Executions rows from the stopped CAL job and independent archived database extract. Privately match by account, instrument, execution and order IDs against B4 tabs, B5 callbacks, B7 views and subsequent PRE. Require numeric nonnegative Commission and Fee separately. Check execution times, direction, entry/exit flags, quantity, tick prices, weighted order average and terminal OCO. Check callback commissions as observed and any later amendment. Never treat a missing component as zero.
 3. Verify signed long one before protected coverage, correct stop and target, exactly one attributed exit application, signed zero after application and before booking, then booking and commission HOLD. Check the target limit or better, execution versus order update times, every cash sequence index, realized model and absence of any late duplicate application. These address R132 F5/F6 and R134 §§3.6–3.7.
 4. In cents, calculate gross as two dollars per MNQ point times signed exit proceeds less signed entry cost. For the calibration long, gross equals twice exit minus twice entry. Compute total charges as pre-cash plus gross minus settled cash. Compute entry debit as pre-cash minus the first confirmed post-entry, pre-exit cash. Cross-check each logged USD update, cached sample, TF, both stopped views at least 15 seconds apart and the next independent opening value. Trace gross-before-net, reversals, split debits and corrections individually. Missing entry observation cannot establish a cash-only debit.
-5. For reported charges, sum Commission plus Fee per unique fill, require the sum to explain total charges and the entry components to explain entry debit. CashOnlyEntryPerMicro is −1. For cash-only, require zero reported components, a positive independently verified round turn and an observed entry debit between zero and the round turn inclusive. Do not assume half. Reject overlap, unexplained cash or a provider charge schedule inconsistent with the evidence. Confirm VerifiedRoundTurn per filled micro and the separately selected CostPerMicro against the owner's cost model. Compare all O settings/readbacks and the drill fee settings. Retain the signed B8 calculation. CAL's POSTING UNVERIFIED warning remains meaningful.
+5. The Monday ordinary kit stops on reported charges. For historical comparisons of reported charges, sum Commission plus Fee per unique fill, require the sum to explain total charges and the entry components to explain entry debit. CashOnlyEntryPerMicro is −1. For cash-only, require zero reported components, a positive independently verified round turn and an observed entry debit between zero and the round turn inclusive. Do not assume half. Reject overlap, unexplained cash or a provider charge schedule inconsistent with the evidence. Require positive VerifiedRoundTurn per filled micro and the signed CostPerMicro of 2.00. Compare all O settings/readbacks and the drill fee settings. Retain the signed B8 calculation. CAL's POSTING UNVERIFIED warning remains meaningful.
 6. For ordinary partials, let F be credited filled units, X credited closed units, D the approved entry debit and R the round turn. From pre-cash add realized signed gross and subtract `(F − X) × D + X × R` for cash-only, or actual cumulative reported charges for the reported model. At final settlement subtract `F × R` exactly once. Compare every intermediate event and cached value before each authorization, including a one-cent shortfall later corrected. Check daily/model P&L separately using CostPerMicro, the session reset to confirmed profit and the rolled floor. Multiple distinct partial postings need their own explanations.
 
 ### C. Reconstruct request and callback order
````

### `RUN.md`

````diff
--- a/RUN.md
+++ b/RUN.md
@@ -1,14 +1,14 @@
 # Evening review
 
-Use the offline review workspace after the owner has finished the drills and stopped reconciliation. Keep the five adjacent kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.
+Run this offline review on Monday 21 Dec night after the session completes the drills, performs the verified session-off inspection for each row and finishes stopped reconciliation, settlement and restoration. Keep the adjacent install, rehearsal, calibration, ordinary, drill and session_off kits in place. Use Python 3.10+ on Linux with the standard library and America/Chicago zone data. No installation, network, desktop access, shell wrappers, guard operations or account credentials are needed. The review reads files and prints fixed IDs, verdicts and counts only.
 
 ## Prepare the inputs
 
 1. Use Thursday 17 Dec's v44 install and rehearsal directories. The one loaded module ID from `install_fe/10_loaded_mvid.txt` must match flat, calibration, ordinary and both drills. Preserve the original Analyzer seed through review. The FastFunded install moves to Wed 23 Dec. Keep the retained source, target and pins, step 5/9/10 files including both CSVs, and exactly one matching TAG set of the flat step files. Use the matching archive if staging has already replaced target.env. Confirm the original step receipts and compiler manifest under procedure F.
-2. Select the masked calibration run with `--cal`. Its `morning_reconcile_*.txt` points to a full `MMDD_reconcile_CAL_HHMMSS_PID.txt` in that same calibration run folder. `cal_fe/cal_morning.sh` passes this folder as `CAL_EVIDENCE_DIR`. The tool uses only the constrained basename under `--cal`. The run folder must contain the original successful SRs, stage verdicts, TF and stopped receipts. Multiple final attempts require review of all attempts. Preserve the originals and use an unambiguous reviewed set.
-3. Include **every** ordinary run since calibration. For each give the last reviewed **trading date**, in Chicago time, from the independent schedule and stop timeline. A future week in calendar.json is fine. Never shorten the interval to hide a missed check. Each included open date needs all due claims, including the last ORD even on a zero-trade day. Keep the startup and dated evidence JSON files, including failed claims.
-4. Include each drill directory in the same history chain. Retain the ordinary `startup.state` for D1 P3. The first drill needs the full `prior.state` taken after the ordinary stop, the two PREs and `history.before.json` from the reconciled final ORD. Keep all fault markers, raw masked reconciliations and the verified installed record. The review orders drills by `(EVENING, DRILL)`. On one evening only D1 followed by a later D2 qualifies. Require completed D1 shutdown and settlement, D1's exact run ID as D2's predecessor, `post_drill`, D1's verified `history.json` as D2's `history.before.json`, and matching terms, manual IDs and cash. D2 also needs the stopped read, consent and process evidence. Do not source any env file. Resolve duplicate, missing or interrupted attempts with the owner before drawing conclusions.
-5. Have the private independent evidence for procedures A–F available. Never export a raw log, database, account identifier, unmasked tab or key into this folder or a report.
+2. Select the masked calibration run with `--cal`. Its `morning_reconcile_*.txt` points to a full `MMDD_reconcile_CAL_HHMMSS_PID.txt` in that same calibration run folder. `cal_fe/cal_morning.sh` passes this folder as `CAL_EVIDENCE_DIR`. The tool uses only the constrained basename under `--cal`. Supply the affirmative R149 report with `--b8` whenever reviewing calibration, ordinary or drill evidence. Its unique final fee verdict must match the signed B8 round turn, entry debit and model cost. The run folder must contain the original successful SRs, stage verdicts, TF and stopped receipts. Multiple final attempts require review of all attempts. Preserve the originals and use an unambiguous reviewed set.
+3. Include **every** ordinary run since calibration. For each give the last reviewed **trading date**, in Chicago time, from the independent schedule and stop timeline. A future week in calendar.json is fine. Never shorten the interval to hide a missed check. Each included open date needs all due claims, including the last ORD even on a zero-trade day. Keep the original private permissions on Sunday's plan, CAL detail and manual IDs. Preserve `sunday.json`, the complete `startup.state`, the dated JSON, summaries, `sent` receipts, final archive, both session histories and all failed claims.
+4. Include each drill directory in the same history chain. Retain the ordinary `startup.state` for D1 P3. The first drill needs the full `prior.state` taken after the ordinary stop, the two PREs and `history.before.json` from the reconciled final ORD. Keep all fault markers, raw masked reconciliations and the verified installed record. The review orders drills by `(EVENING, DRILL)`. On one evening only D1 followed by a later D2 qualifies. Require completed D1 shutdown and settlement, D1's exact run ID as D2's predecessor, `post_drill`, D1's verified `history.json` as D2's `history.before.json`, and matching terms, manual IDs and cash. Keep Monday's original sibling names. D2 also needs consent, the stopped and process evidence, D1's `d1_complete.json`, D2's `d2_start.json` and both extra-HOLD files if D1 used HOLD. Completion and start must both precede 19:15 CT. Do not source any env file. Resolve duplicate, missing or interrupted attempts with the owner before drawing conclusions.
+5. Use the [Monday checklist](READINESS.md#monday-checklist) for the HOLD, bracket, installer, release, removal and restoration receipts. Have the private independent evidence for procedures A–F available. Never export a raw log, database, account identifier, unmasked tab or key into this folder or a report.
 
 ## Commands
 
@@ -18,12 +18,13 @@
 python3 -IB checks/test_review.py
 ```
 
-Owner decision 16 Dec ~19:55 ("Drills Mon, live Tue 22"): the review runs Monday 21 Dec night, after both drills, on the calibration, the one-micro session and the drills; the multi-micro run (Tue 22 -> Wed 23) is added before full size. For the review substitute the retained run paths and through-dates. The following names and dates illustrate the command syntax only. A multi run is optional. Omit that entire argument pair if it was never attempted. Repeat `--ordinary DIR LAST_DAY` and `--drill DIR` as needed.
+Review the calibration, one-micro session and both drills together. Add the 22–23 Dec multi-micro run before full size. For the review substitute the retained run paths and through-dates. The following names and dates illustrate the command syntax only. A multi run is optional. Omit that entire argument pair if it was never attempted. Repeat `--ordinary DIR LAST_DAY` and `--drill DIR` as needed.
 
 ```bash
 python3 -IB checks/review.py \
   --install ../install_fe --flat ../rehearsal_fe \
   --cal ../cal_fe/run_20261217 \
+  --b8 ../../../2026-12-08-per-future/reports/R149_cal_evidence.md \
   --ordinary ../ord_fe/run_20261220_one 2026-12-21 \
   --drill ../drills/run_D1_20261221 \
   --drill ../drills/run_D2_20261221
@@ -31,9 +32,11 @@
 
 Omit `--cal-install` and `--cal-flat` for this run. Separate archive paths must verify the same v44 loaded identity.
 
-The tool accepts a single installation chain for ordinary runs and drills. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It uses the flat and calibration state evaluators in process with both streams captured, the ordinary kit's schedule and trade checker, and the drill kit's read-only parsing, gate, timing and record comparisons.
+The tool accepts a single installation chain for ordinary runs and drills. Do not combine unrelated state histories. The source code for parsers always comes from the adjacent kits. The paths passed as evidence are data only. The review never invokes the watch, controller, desktop reader, installer, reconciler jobs or any drill action. It replays the local state evaluators for flat and calibration, P3 on saved startup reads and the bracket view checks. It compares the saved drill state verdicts and evidence. It never executes code or follows tool paths from a run folder.
 
 ## Read the result
+
+**Require successful command status, the exact current-run verdict and matching fresh receipts at every step.** A poll can do nothing. A watch END may describe an unresolved outcome. A prior POST or a transport exit cannot confirm a new reconciliation. Check all attempts and record any uncertainty under R4.
 
 Match the 50 IDs to [READINESS.md](READINESS.md). The 16 supporting observations identify which parts of the 34 cited rows were demonstrated. The last line counts all rows. Its `inspect` field gives fixed hints about where to look first when a check fails. A dash means there is no extra hint. It never authorizes trading.
 
@@ -41,9 +44,9 @@
 |---|---|---|
 | 2 | At least one ATTENTION | Check the evidence for the first affected supporting row. A failed dependency also marks dependent items. If every row is attention, check invocation, Python, timezone data and adjacent parser availability. Review failed attempts independently. |
 | 1 | No automated contradiction, at least one non-size observation still NOT EXERCISED | Record missing events. A reported-commission or zero-debit model can leave L04 here. Document inapplicability only after B8. No supplied evidence also exits 1. |
-| 0 | Automated observations complete except any size-only or historical cases | Finish all MANUAL rows. An exit zero is never permission to trade. |
+| 0 | Automated observations complete except any size-only or historical cases | Finish every MANUAL duty. Exit 0 grants no authorization. Only the owner can give the go for the first live trade. |
 
-RESOLVED covers the stated evidence only. A single bad run dominates later success. The tool reserves NOT EXERCISED for absent observations and routes. If an entire required run is omitted it remains a gap. A supplied but incomplete or failed run gets ATTENTION. Pre-fault closure requires stopped review and provides no drill credit. MANUAL stays pending until reviewed privately. `pending-review` counts manual, attention and missing observations except unexercised size-only or separate historical routes. Counts include related source rows and are not a defect count.
+RESOLVED covers the stated evidence only. A single bad run dominates later success. The tool reserves NOT EXERCISED for absent observations and routes. If an entire required run is omitted it remains a gap. A supplied but incomplete or failed run gets ATTENTION. Pre-fault closure requires stopped review and provides no drill credit. When the original bracket closes during acknowledgment or before the first independent open view, a verified recovery may still resolve D1 or D2. HAND stays NOT EXERCISED unless another drill demonstrates it. MANUAL stays pending until reviewed privately. `pending-review` counts manual, attention and missing observations except unexercised size-only or separate historical routes. Counts include related source rows and are not a defect count.
 
 The ordinary kit stores aggregates and digests. The checker joins the masked pre-drill SR to the run digest, uses the PRE order and execution term maps and rechecks each trade. Masking changes log bytes. It cannot independently reproduce the raw prefix or history hashes from a masked SR or prove object identity, unobserved callback timing, replay completeness or continuous protection. Verify the original evidence chain privately. A failed ordinary join can affect many rows at once. Check the matching install, first PRE, complete calendar, daily ORD, adverse summaries, original order history and cash sequence in that order.
 
````

### `TEST_RESULTS.txt`

````diff
--- a/TEST_RESULTS.txt
+++ b/TEST_RESULTS.txt
@@ -1,26 +1,143 @@
 FastEval50K implementation readiness
+Local synthetic verification on 17 Dec 2026
 
-Status   NOT RUN
-The owner requested no execution on any machine. No strategy, watcher, provider
-job, evidence review program or synthetic test suite was run. No pass count or
-provider verdict is claimed.
+Working directory
+/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_readyfix
 
-Static review only
-Compared the item list with R144 sections 2.2 and 4, R140's seven bullets,
-R143 section 5 and the five requested backlog rows. Inspected kit source,
-runbooks, receipt formats and synthetic fixture definitions. Checked the
-checklist and output IDs by inspection. This does not establish runtime success.
+The commands below used only the local copies and disposable synthetic files.
+No network, desktop, watcher, provider job, strategy or installer was run.
+These tests grant no authorization and do not qualify the actual session.
 
-Working directory for all commands
-/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_readiness
+Before-run setup
 
-Exact synthetic suite command for a later authorized run
-python3 -IB checks/test_review.py
+The direct command python3 -IB prev/impl_readiness/checks/test_review.py
+could not import cal_eval because the adjacent kits are one level higher.
+The comparison helper copies prev/impl_readiness unchanged into a disposable
+directory under impl_readiness/checks with links to the adjacent reference
+kits. This also keeps the old suite's temporary writes out of prev/.
+It runs the original suite, then runs the new tests with the old review,
+parsers and documents. Both versions get the same synthetic evidence.
 
-Exact no-input check for a later authorized run
-python3 -IB checks/review.py
+Before, original suite only
+$ python3 -IB impl_readiness/checks/compare_previous.py --original-only
+synthetic checks 31 failed 0
+Exit 0
 
-Expected only, unverified
-The suite should exit 0 with failed 0. The no-input check should emit 50 item
-lines plus a summary, no resolved observations and exit 1. RUN.md provides
-the separate evidence command with example folder names and trading dates.
+Before, original suite and new cases
+$ python3 -IB impl_readiness/checks/compare_previous.py
+synthetic checks 31 failed 0
+regressions and controls 81 failures 77 errors 0
+Exit 1 as expected. All 77 regressions failed by assertion.
+All four controls passed. The individual failures are listed below.
+
+After, full suite
+$ python3 -IB impl_readiness/checks/test_review.py
+synthetic checks 112 failed 0
+Exit 0
+
+After, new cases alone
+$ python3 -IB impl_readiness/checks/regressions.py
+regressions and controls 81 failures 0 errors 0
+Exit 0
+
+After, no evidence supplied
+$ python3 -IB impl_readiness/checks/review.py
+50 item lines plus the following summary
+SUMMARY  resolved=0  not-exercised=26  manual=24  attention=0  pending-review=41  inspect=-  EVEN EXIT 0 REQUIRES MANUAL REVIEW  NO AUTHORIZATION
+Exit 1 as expected for missing observations.
+
+Breakdown                         Cases   Before failed   After failed
+Original review                      31               0              0
+I169 R1                               4               4              0
+I169 R2                              50              50              0
+I169 R3                               7               7              0
+I169 R4                              15              15              0
+Session language and checklist        1               1              0
+Controls                              4               0              0
+Total                               112              77              0
+
+The 31 original methods retain their names. Their updated synthetic inputs
+include the current receipts. The isolated ordering test substitutes the
+admission helper. The new chain tests exercise actual admission logic.
+The combined control supplies a synthetic installed identity and exercises
+the remaining offline parsers including a zero-trade Monday. It checks that
+ONE is still unexercised and B4 stays manual.
+
+Individual failures on the unchanged copy, all passing on the edited copy
+FAIL test_documents_session_and_receipts
+FAIL test_r1_acknowledgment_race_preserves_recovery
+FAIL test_r1_equal_authorization_time
+FAIL test_r1_no_independent_intact_view
+FAIL test_r1_post_claims_intact_after_database_exit
+FAIL test_r2_ack_absent
+FAIL test_r2_ack_different_run
+FAIL test_r2_archive_missing
+FAIL test_r2_authority_too_early
+FAIL test_r2_bracket_altered_leg
+FAIL test_r2_changed_daily_balance_before_rollover
+FAIL test_r2_changed_remove_history
+FAIL test_r2_changed_sunday_plan
+FAIL test_r2_d1_completion
+FAIL test_r2_d1_verdict
+FAIL test_r2_d2_cannot_be_first
+FAIL test_r2_d2_restarted_process
+FAIL test_r2_d2_start_binding
+FAIL test_r2_defer_d2_veto
+FAIL test_r2_deferred
+FAIL test_r2_dispatch_failed
+FAIL test_r2_extra_decision
+FAIL test_r2_extra_decision_without_request
+FAIL test_r2_extra_hold_request
+FAIL test_r2_install_log
+FAIL test_r2_install_result
+FAIL test_r2_install_run
+FAIL test_r2_late_completion
+FAIL test_r2_late_start
+FAIL test_r2_missing_hold_approval
+FAIL test_r2_missing_preinstall
+FAIL test_r2_missing_release
+FAIL test_r2_missing_restore
+FAIL test_r2_missing_startup
+FAIL test_r2_missing_view
+FAIL test_r2_missing_zero_probe
+FAIL test_r2_no_restore_after_abort
+FAIL test_r2_off_history_run
+FAIL test_r2_off_verdict
+FAIL test_r2_open_last_view
+FAIL test_r2_p3_diagnostic_adverse
+FAIL test_r2_readback_digest
+FAIL test_r2_reject_changed_pre_roll_floor
+FAIL test_r2_release_unlocked
+FAIL test_r2_remove_inventory
+FAIL test_r2_remove_switch_still_present
+FAIL test_r2_reservation
+FAIL test_r2_stale_installed_state
+FAIL test_r2_startup_prefix_collision
+FAIL test_r2_stopped_control
+FAIL test_r2_timer_receipt
+FAIL test_r2_unknown_p3
+FAIL test_r2_unmatched_calibration
+FAIL test_r2_unvalidated_predecessor
+FAIL test_r2_wrong_closing_execution
+FAIL test_r3_ambiguous_b8
+FAIL test_r3_internal_ordinary_cost
+FAIL test_r3_no_signed_b8
+FAIL test_r3_positive_reported_rt
+FAIL test_r3_signed_cost
+FAIL test_r3_signed_rt_without_ordinary
+FAIL test_r3_zero_calibration_rt
+FAIL test_r4_cal_wrong_current_end
+FAIL test_r4_conflicting_exit
+FAIL test_r4_conflicting_post_run
+FAIL test_r4_exit_zero
+FAIL test_r4_extra_fee_verdict
+FAIL test_r4_failed_verdict
+FAIL test_r4_late_morning
+FAIL test_r4_missing_paired_view
+FAIL test_r4_missing_sent
+FAIL test_r4_no_post_done
+FAIL test_r4_stale_a10
+FAIL test_r4_stale_check
+FAIL test_r4_stale_slot
+FAIL test_r4_stale_watch_end
+FAIL test_r4_wrong_paired_view
````

### `checks/cases.py`

````diff
--- a/checks/cases.py
+++ b/checks/cases.py
@@ -1,12 +1,10 @@
 """Synthetic CAL, disconnect and restart archives for test_review."""
-from datetime import datetime
-import json
 
 from samples import DAY, ID, RID, SIGNAL, OK, flat, fx, put, snapshot, sr, start, stop
 
 
 def tabs(path, snap):
-    rows = dict(Accounts=[{"Connection":"Simulation"}], Positions=[], Orders=[], Executions=[])
+    rows = dict(Accounts=[{"Connection":"Simulation", "Display name":"DEMO", "Cash value":f"${snap['cash']:.2f}"}], Positions=[], Orders=[], Executions=[])
     rows["Orders"] = [dict(ID=k, State="Filled" if v[5] == 2 else "Cancelled") for k,v in snap["order_terms"].items()]
     rows["Executions"] = [{"ID":k, "Name":v[7], "Order ID":v[8], "Quantity":str(v[3]), "Price":str(v[4]),
                            "Commission":f"\u0024{v[5]+v[6]:.2f}"} for k,v in snap["exec_terms"].items()]
@@ -22,136 +20,56 @@
     put(path.with_name(path.name+"."+name+".txt"), f"VERDICT {name}: PASS | run {RID}\n")
 
 
-def environment(root, kind, prev, tag, day):
+def environment(root, prev, tag, day):
     env = dict(EVENING=tag, DAY=day, MVID=ID[1], BUILD=ID[0], H="unused", PREV_RUN=prev, DRILL="18:30",
                WINDOW_OPEN="18:29:30", ENTRY_LATEST="18:33:00", EXIT_LATEST="18:45:00", START_BY="18:24:30",
                END_BY="19:00:00", PACE_UNTIL="18:27")
-    if kind:
-        env.update(DRILL_KIND=kind, DH="unused", PREV_ROUTE="ordinary", START_BALANCE="50565.08",
-                   PRE_FLOOR=-1991, PRE_CONFIRMED_PROFIT=9, PRE_MODEL_PROFIT=9, PRE_DAY_PNL=0,
-                   PRE_CASH=50574.08, BASE_EXEC=7, DRILL_SIDE=1, HOLD_MIN=10, VERIFIED_RT=1, CASH_ONLY=.45, COST="2.00",
-                   FAULT_AFTER_SEC=90, CUT_DURATION_SEC=60, RESTART_DOWN_SEC=30, FAULT_MAX_SEC=180,
-                   AUTO_HANDOFF_OPEN="yes")
-    else:
-        env.update(CH="unused", PREV_ROUTE="r2", START_CASH=50565.08, BASE_EXEC=5)
-    put(root / ("drill.env" if kind else "cal.env"), "".join(f"{k}={v}\n" for k,v in env.items()))
+    env.update(CH="unused", PREV_ROUTE="r2", START_CASH=50565.08, BASE_EXEC=5)
+    put(root / "cal.env", "".join(f"{k}={v}\n" for k,v in env.items()))
 
 
 def fixture(root, f, kind=None):
     if kind:
-        tag, day, prefix = "2026-12-20", "2026-12-21", "post"
-        logs, prev = [s.replace(fx.NAME,"DEMO") for s in f.log], fx.RID
-        logs.append(stop(prev, "2026-12-18 15:00:00.000 "))
-        sr(root / "prior.state", logs, prev, "2026-12-18T15:00:00", frozen=True)
-        a = snapshot(f)
-        put(root / "pre_first.json", a)
-        put(root / "history.before.json", a)
-        put(root / "pre_baseline.json", dict(a, lastEod=day))
-    else:
-        tag, day, prefix = "2026-12-17", DAY, "morning"
-        logs, prev = flat(root)
-    environment(root, kind, prev, tag, day)
+        from drill_samples import drill_run
+        return drill_run(root, f, kind)
+    tag, day = "2026-12-17", DAY
+    logs, prev = flat(root)
+    environment(root, prev, tag, day)
     logs.extend(start(RID, tag+" 18:10:00.000 ", True))
     def save(name, t, **kw):
         path = root / name
         sr(path, logs, RID, tag+"T18:"+t, **kw)
         return path
     stage(save("sr_181100_123.txt", "11:00"), "clean_restart")
-    sig = "FPL1_"+"e"*32 if kind else SIGNAL
+    sig = SIGNAL
     def message(t, s):
         logs.append(tag+" 18:"+t+".000 "+s)
     message("30:00", f"recovery marker installed for {sig}, entry cutoff CT {tag}T18:33:00")
     message("30:00", f"submitting drill entry {sig} side 1 qty 1 stop 40 target 80 ticks, CT deadline {tag}T18:40:00")
     st = dict(run=RID, start_ok=True, recon_ok=True, baseline_ok=True, flat_done=True, enable="ok", hold=None)
-    if not kind:
-        end = "NORMAL"
-        message("39:58", "cash expected NaN from 50565.08, gross 10.00, modeled net 8.00, execution fees 0, execution sequence 1")
-        message("39:59", "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
-        message("40:00", f"closed long 1 micros, 25000 -> 25005 (FPX1_{sig}), model 8.00, daily 8.00 on {DAY}")
-        stage(save("sr_184010.txt", "40:10", marker=sig, held=True), "cal_done")
-        logs.append(stop(RID, tag+" 18:41:00.000 ", sig))
-        final = save("morning_sr_184100_final.txt", "41:00", frozen=True, marker=sig, held=True)
-        st.update(entry_cash=50564.63, cash_series=[["18:30:10",50564.63],["18:40:00",f.cash]])
-        full = "new executions 2, new orders 4\n"
-        for name,x in zip(("entry", "exit"), f.fills[-2:]):
-            st[name] = dict(id=x[9], order_id=x[8], name=x[7], price=str(x[4]))
-            full += "   exec "+repr([str(v) for v in x[1:]])+" | time "+str(x[0])+"\n"
-        filename = "1218_reconcile_CAL_090000_123.txt"
-        put(root / filename, full + OK + "[exit 0]\n")
-        put(root / "morning_reconcile_090000.txt", OK + "evidence: /elsewhere/" + filename+"\n")
-        summary = "calibration morning checks"
-        action = "CAL reconciliation: RECONCILED (evidence: archived)"
-    else:
-        end = "D1_FLAT" if kind == "D1" else "D2_FLAT_BRACKET"
-        message("30:00", "drill deadline CT "+tag+"T18:40:00")
-        st.update(kind=kind, evening=tag, entry=dict(id="910000_1", order_id="910000", name=sig, price="25000"),
-                  exit=dict(id="910002_1", order_id="910002", time="12/20/2026 06:32:30 PM"),
-                  legs=dict(stop="910001", target="910002"), entry_cash=50573.63,
-                  check_ok=True, shutdown_verified=True, fault_valid=True, qualified_outcome=kind,
-                  fault_started="18:32:00", fault_ended="18:33:10", down=tag+"T18:32:03",
-                  outage_pair=[tag+"T18:32:10", tag+"T18:32:17"])
-        leg = dict(Instrument="MNQ MAR27", Quantity="1", Action="Sell", OCO="910000_1", State="Working", Filled="0")
-        stop_order = dict(leg, ID="910001", Name="Stop loss", Type="Stop Market", Stop="24990", Limit="0")
-        target = dict(leg, ID="910002", Name="Profit target", Type="Limit", Stop="0", Limit="25020")
-        position = dict(Instrument="MNQ MAR27", Quantity="1", Side="Long")
-        execution = {"ID":"910000_1", "Order ID":"910000", "Name":sig, "Quantity":"1", "Price":"25000", "E/X":"Entry"}
-        put(root / "tf_183150_456.txt",
-            f"Orders: grid rows 2, other accounts 0, DEMO rows 2\n    {stop_order!r}\n    {target!r}\n"
-            f"Positions: grid rows 1, other accounts 0, DEMO rows 1\n    {position!r}\n"
-            f"Executions: grid rows 1, other accounts 0, DEMO rows 1\n    {execution!r}\nAccounts: grid rows 1, other accounts 0, DEMO rows 1\n"
-            "    {'Connection': 'Simulation'}\nSUMMARY: DEMO orders 2, non-terminal 2 | DEMO positions 1 | DEMO executions 1 | cash 50573.63\n"
-            "RESULT: COMPLETE\n[exit 0]\n")
-        for filename, t, name in [
-            ("fault_started", "32:00", "disconnect" if kind=="D1" else "nt_exit"),
-            ("fault_ended", "33:10", "reconnect" if kind=="D1" else "nt_restarted"),
-            (("cut_start" if kind=="D1" else "d2_nt_exited"), "32:03", "disconnected" if kind=="D1" else "zero"),
-            (("cut_verified" if kind=="D1" else "d2_stopped"), "33:04" if kind=="D1" else "32:30", "duration" if kind=="D1" else "stopped")]:
-            put(root / (filename+".txt"), f"utc={day}T00:{t}Z\nkind={kind}_{name}\nrun={RID}\nevening={tag}\n")
-        if kind == "D1":
-            def update(t, status, prior):
-                message(t, f"connection update Status={status}, PriceStatus={status}, PreviousStatus={prior}, PreviousPriceStatus={prior}, live Status={status}, live PriceStatus={status}, deferred=False")
-            update("32:01","Disconnected","Connected")
-            message("32:02","HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)")
-            save("sr_183210_456.txt","32:10", marker=sig, held=True)
-            message("32:17","additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection")
-            update("33:05","Connected","Disconnected")
-            message("33:06","reconnect 1, new order callback=False, position callback=False, changed cash=True, matching executions 1, replay completion unverified, manual reconciliation required")
-            put(root / "cut_end.txt", f"utc={day}T00:33:09Z\nkind=D1_connected\nrun={RID}\nevening={tag}\n")
-            stage(save("sr_183320_123.txt","33:20",marker=sig,held=True),"d1_check")
-            logs.append(stop(RID,tag+" 18:35:00.000 ",sig))
-            final = save("post_sr_183500_456_final.txt","35:00",marker=sig,held=True,frozen=True)
-        else:
-            logs.append(stop(RID,tag+" 18:32:02.000 ",sig))
-            save("sr_d2_down_456.txt","32:02",marker=sig,frozen=True)
-            stage(save("sr_183320_123.txt","32:02",marker=sig,frozen=True),"d2_check")
-            final = save("post_sr_183500_456_final.txt","32:02",marker=sig,frozen=True)
-            put(root / "d2_stopped.check",f"VERDICT stopped: PASS | run {RID}\n")
-            put(root / "owner_restart_consent.ok",f"consented_ct={tag} 17:50:00\n")
-            put(root / "d2_row.txt","INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off")
-            put(root / "d2_dll_before.sha256","d"*64)
-            for path, at in (("d2_state_before_exit.txt","16:00:00"), ("recover_state_after.txt","18:33:03")):
-                put(root / path, f"ninjatrader_running=1\nrunner_running=0\nrunner_stop_flag=True\nninjatrader_started_ct={tag} {at}\ndll_sha256="+"d"*64)
-        entry, exit_ = [datetime.fromisoformat(tag+"T18:"+t) for t in ("30:00","32:30")]
-        f.order("910000",sig,0,1,1,1,entry,avg=25000)
-        f.order("910001","Stop loss",2,4,1,0,exit_,"910000_1",stop=24990)
-        f.order("910002","Profit target",2,0,1,1,exit_,"910000_1",limit=25020,avg=25020)
-        f.fill("910000",1,1,25000,sig,0,entry,True)
-        f.fill("910002",1,1,25020,"Profit target",1,exit_,False)
-        f.cash = 50613.08
-        hist = dict(snapshot(f),lastEod=day,confirmedProfit=48,modelProfit=47,dayPnl=38)
-        rec = dict(format="9",mode="evaluation",FundedVersion="10",start=50565.08,floor=-1991,
-                   confirmedProfit=48,modelProfit=47,dayPnl=38,lastEod=day,confirmedDate=day,modelDate=day,
-                   dayPnlDate=day,status="",recoveryRequired="0",pendingSignal="",pendingDate="")
-        put(root / "history.json",hist)
-        put(root / "replacement.json",rec)
-        put(root / "installed.state","records=1\nrecmeta.lines=17\nrecmeta.accountLines=1\nrecmeta.accountMatchesStem=True\n"+
-            "".join(f"rec.{k}={v}\n" for k,v in rec.items()))
-        put(root / "reconcile_POST.ABC123","fee_check_ok=True\nREPLACEMENT_JSON: "+json.dumps(rec)+"\nHISTORY_JSON: "+json.dumps(hist)+"\n"+OK+"[exit 0]\n")
-        put(root / "post_reconcile_183600.txt",OK)
-        summary, action = f"drill post checks ({kind})", "POST reconciliation: RECONCILED"
+    message("39:58", "cash expected NaN from 50565.08, gross 10.00, modeled net 8.00, execution fees 0, execution sequence 1")
+    message("39:59", "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
+    message("40:00", f"closed long 1 micros, 25000 -> 25005 (FPX1_{sig}), model 8.00, daily 8.00 on {DAY}")
+    stage(save("sr_184010.txt", "40:10", marker=sig, held=True), "cal_done")
+    logs.append(stop(RID, tag+" 18:41:00.000 ", sig))
+    final = save("morning_sr_184100_final.txt", "41:00", frozen=True, marker=sig, held=True)
+    st.update(entry_cash=50564.63, cash_series=[["18:30:10",50564.63],["18:40:00",f.cash]])
+    full = "new executions 2, new orders 4\n"
+    for name,x in zip(("entry", "exit"), f.fills[-2:]):
+        st[name] = dict(id=x[9], order_id=x[8], name=x[7], price=str(x[4]))
+        full += "   exec "+repr([str(v) for v in x[1:]])+" | time "+str(x[0])+"\n"
+    filename = "1218_reconcile_CAL_090000_123.txt"
+    full += "".join("   order " + repr(list(map(str, row))) + "\n" for row in f.orders[-4:])
+    put(root / filename, full + "checks: 172, failed 0\n" + OK + "[exit 0]\n")
+    put(root / "morning_reconcile_184100.txt", OK + "evidence: /elsewhere/" + filename + "\n")
     stage(final, "stopped")
-    st["end"] = end+": ok"
-    put(root / "state.json",st)
-    put(root / (prefix+"_summary.txt"), f"{summary} CT, run {RID}, watch end: {end}, hold: -\nrow off: INSPECTION OK\nALL RUNS STOPPED\n{action}\nRESULT: ALL CHECKS PASSED\n")
-    tabs(root / (prefix+"_tf_123.txt"),snapshot(f))
+    st["end"] = "NORMAL: VERDICT cal_done: PASS | run " + RID
+    put(root / "state.json", st)
+    tabs(root / "morning_tf_184100.txt", snapshot(f))
+    account = next(x for x in (root / "morning_tf_184100.txt").read_text().splitlines() if x.startswith("SUMMARY:"))
+    put(root / "morning_summary.txt",
+        f"calibration morning checks {tag} 18:41:00 CT, run {RID}, watch end: NORMAL, hold: -\n"
+        f"row off: INSPECTION OK\nstopped: VERDICT stopped: PASS | run {RID}\nALL RUNS STOPPED\naccount: {account}\n"
+        f"CAL reconciliation: RECONCILED (evidence: /elsewhere/{filename})\nB6: SESSION OFF OK: cal_b6\nRESULT: ALL CHECKS PASSED\n")
+    put(root / "morning_done", "")
     return prev
````

### `checks/compare_previous.py`

````diff
--- /dev/null
+++ b/checks/compare_previous.py
@@ -0,0 +1,21 @@
+"""Run the unchanged baseline and the new regression cases with its parsers."""
+from pathlib import Path
+import shutil
+import subprocess
+import sys
+import tempfile
+
+here = Path(__file__).resolve().parent
+bot = here.parents[1]
+with tempfile.TemporaryDirectory(dir=here) as scratch:
+    # The old adapter resolves the adjacent kits relative to its own file.
+    # Its original suite creates scratch directories beside itself, too.
+    base = Path(scratch)
+    for name in ("cal_fe", "ord_fe", "drills", "rehearsal_fe", "session_off"):
+        (base / name).symlink_to(bot / name, target_is_directory=True)
+    old = base / "impl_readiness"
+    shutil.copytree(bot / "prev/impl_readiness", old)
+    python = [sys.executable, "-IB"]
+    subprocess.run([*python, old / "checks/test_review.py"], check=True)
+    if "--original-only" not in sys.argv:
+        sys.exit(subprocess.call([*python, here / "regressions.py", old]))
````

### `checks/completion.py`

````diff
--- /dev/null
+++ b/checks/completion.py
@@ -0,0 +1,184 @@
+"""Read-only replay of the session, stopped installation and Monday receipts."""
+from datetime import datetime, timedelta
+import hashlib
+import re
+
+from kits import (HEX, absent, baseline, data, drill, fields, local, need,
+                  one, only, read, state, sunday)
+from cal_fe import evidence as session
+from session_off.history import compare_archive
+import monday
+
+
+def command(path):
+    text = read(path)
+    need(text.startswith("command exit 0\n") and text.count("command exit ") == 1)
+    lines = [s for s in text.splitlines()[1:] if s.strip()]
+    need(lines and not any(s.lstrip().startswith(session.FAILURES) for s in lines))
+    return lines
+
+
+def attempt(root, name, mode):
+    # A partially written later attempt must not revive an earlier success.
+    tags = set()
+    for path in root.glob(f"{name}*_{mode}_*"):
+        m = re.fullmatch(rf"({name}(?:_r[23])?)_{mode}_.+", path.name)
+        need(m)
+        tags.add(m[1])
+    return max(tags)
+
+
+def row_receipts(root, name, rid, history, earliest, *, post=None, installed=None):
+    previous = None
+    log_hash = post["log.sha256"] if post else None
+    for mode in ("off", "remove"):
+        tag = attempt(root, name, mode)
+        prefix = f"{tag}_{mode}_"
+
+        def path(step):
+            return root / (prefix + step + ".txt")
+
+        def job(step):
+            lines = command(path(step))
+            session.job(lines)
+            return lines
+
+        session.inspected(job("inspect"))
+        if mode == "off":
+            need(read(path("result")) == f"command exit 0\nSESSION OFF OK: {tag}\n")
+            need(command(path("confirm")) == [session.INSPECTION, "ROW OFF: " + tag])
+            session.disabled(job("disable"))
+            command(path("prestate"))
+            pre = session.heartbeat(path("prestate"), rid, frozen=False)
+            need(local(pre["nowUtc"]) >= earliest)
+            earliest = local(pre["nowUtc2"])
+        else:
+            removed = job("remove")
+            need(session.field(removed, "RESULT:") == "RESULT: old DEMO FastEval50K row removed; "
+                 "rows 271 -> 270; every other row unchanged and off")
+            need(session.field(removed, "other DEMO rows:") == "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]")
+            check = job("check")
+            need(session.field(check, "DEMO FastEval50K rows:") == "DEMO FastEval50K rows: 0 | rows 270")
+            need(session.field(check, "enabled accounts:") == "enabled accounts: []")
+            inventory = re.fullmatch(r"DEMO inventory: \[\(([1-9]\d*), 'VORB Open', 'MNQ MAR27', False\)\]",
+                                     session.field(check, "DEMO inventory:"))
+            need(inventory and int(inventory[1]) <= 270)
+        command(path("state"))
+        kv = session.heartbeat(path("state"), rid)
+        need(local(kv["nowUtc"]) >= earliest and kv["log.since"] == "")
+        if mode == "remove":
+            need(kv["files.manual"] == "0" and kv["rec.recoveryRequired"] == "0")
+            if installed:
+                need(local(kv["nowUtc"]) >= installed)
+        elif post:
+            need(local(kv["nowUtc2"]) <= local(post["nowUtc"]) and kv["files.manual"] == post["files.manual"])
+        if log_hash is None:
+            log_hash = kv["log.sha256"]
+        need(kv["log.sha256"] == log_hash)
+        earliest = local(kv["nowUtc2"])
+        session.stopped(command(path("runs")))
+        saved = data(root / (prefix + "history.json"))
+        need(saved["run"] == rid and saved["matched"] is True)
+        if name == "ord_one":
+            need(saved["archive"] == sunday.digest(history))
+        views = saved["views"]
+        need(set(views) == ({"before", "after"} if mode == "off" else {"before"}))
+        for view in views.values():
+            compare_archive(view, history)
+            need(previous is None or previous == view)
+            previous = view
+    return earliest
+
+
+def installation(root, st, post, summary_time, manual):
+    directory = root / "record_install"
+    need(directory.is_dir() and not directory.is_symlink())
+    need(read(directory / "result.txt") == "DRILL INSTALL VERIFIED\n")
+    proof_path = directory / "before.txt"
+    proof = fields(proof_path)
+    need(len(read(proof_path).splitlines()) == len(proof) == 7)
+    receipt = directory / "readback.state"
+    back = fields(receipt)
+    need(len(read(receipt).splitlines()) == len(back) == 22)
+    need(proof["run"] == post["hb2.run"] == st["run"])
+    need(proof["pendingSignal"] == post["rec.pendingSignal"] == st["entry"]["name"])
+    need(post["rec.recoveryRequired"] == "1" and post["rec.status"] == "RECOVERY")
+    keys = "dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired".split()
+    hb = "".join(k + "=" + post["hb2." + k] + "\n" for k in keys)
+    need(proof["log.sha256"] == post["log.sha256"] and
+         proof["heartbeat.sha256"] == hashlib.sha256(hb.encode()).hexdigest())
+    old, new = proof["marked.sha256"], proof["replacement.sha256"]
+    need(re.fullmatch(HEX, old) and re.fullmatch(HEX, new) and old != new and back["record.sha256"] == new.upper())
+    baseline.verify_record(root, receipt)
+    installed = root / "installed.state"
+    baseline.verify_record(root, installed)
+    actual, logs = state(installed)
+    need(logs == state(only(root, "post_sr_*_final.txt"))[1])
+    need(all(actual[k] == v for k, v in post.items() if k.startswith(("hb", "files.", "stem.", "log."))))
+    need(post["files.manual"] == str(int(manual)) and post["stem.manual"] == str(manual))
+    need(post["files.manual.gate"] == "1" and post["stem.manual.gate"] == "True")
+    need(local(post["nowUtc2"]) < local(proof["nowUtc2"]) < local(back["nowUtc2"]) <= local(actual["nowUtc"]))
+    need(summary_time <= local(proof["nowUtc2"]) and local(actual["nowUtc2"]) - local(actual["nowUtc"]) >= timedelta(seconds=7))
+    if manual:
+        release = re.fullmatch(r"removed: DEMO\.manual while holding the instance lock \| heartbeat still since (\S+) "
+                               r"\| gate kept: True \| lock kept: True\n", read(root / "release.private"))
+        need(release and local(post["hb2.dispatchUtc"]) <= local(release[1]) <= local(post["nowUtc2"]))
+    else:
+        absent(root / "release.private")
+    return local(actual["nowUtc2"])
+
+
+def restoration(root, env, after):
+    absent(root / "charts.failed")
+    need(read(root / "charts.restored") == "CHARTS RESTORED OK\n")
+    timers = read(root / "timers.before").splitlines()
+    need(len(timers) == len(set(timers)) and
+         all(re.fullmatch(r"ats-(paper|fwd)-[A-Za-z0-9_.@-]+\.timer", t) for t in timers))
+    labels = read(root / "paper_labels_before.sha256").strip()
+    restored = fields(root / "charts_after.txt")
+    need(re.fullmatch(HEX, labels.lower()) and restored["ninjatrader_running"] == "1"
+         and labels == restored["labels_sha256"] == fields(root / "charts_before.txt")["labels_sha256"])
+    if env["DRILL_KIND"] == "D2":
+        need(restored["ninjatrader_started_ct"] == fields(root / "recover_state_after.txt")["ninjatrader_started_ct"])
+    need(read(root / "inventory_status.txt").splitlines() == ["INVENTORY paper=1 ES=1 NQ=1", "[exit 0]"])
+    lines = read(root / "hb_after.txt").splitlines()
+    for symbol in ("ES", "NQ"):
+        line = one(s for s in lines if s.startswith("FWD2 " + symbol + " "))
+        need(line.startswith(tuple(f"FWD2 {symbol} instrument={symbol} {c} " for c in ("03-27", "MAR27"))))
+        bar = dict(re.findall(r"(\w+)=(\S+)", line))
+        need(bar["session_day"] == env["DAY"] and bar["coverage"] in ("building", "ok")
+             and int(bar["prior_cash"]) >= 23 and -5 <= int(bar["bar_age_s"]) <= 180
+             and datetime.fromisoformat(bar["last_bar_ct"]) >= after.replace(microsecond=0))
+
+
+def admission(first, second, env, pre, hist):
+    """Replay the saved Monday decision without checking today's clock or creating a receipt."""
+    need(first == second.parent / "run_D1_20261221" and second.name == "run_D2_20261221")
+    need(not second.is_symlink() and env["DAY"] == "2026-12-22")
+    baseline.same_snapshot(pre, hist)
+    need(data(second / "history.before.json") == hist)
+    need(state(second / "prior.state")[1] == state(first / "installed.state")[1])
+    result = monday.settled(first)
+    done = data(first / "d1_complete.json")
+    completed = datetime.fromisoformat(done.pop("completed_ct"))
+    need(done == result and result["run"] == env["PREV_RUN"])
+    need(drill.at(env, result["recovered_ct"]) <= completed < monday.CUTOFF)
+    need(local(session.heartbeat(first / "d1_remove_state.txt", result["run"])["nowUtc2"]) <= completed)
+    for line in read(first / "hb_after.txt").splitlines():
+        if line.startswith(("FWD2 ES ", "FWD2 NQ ")):
+            need(datetime.fromisoformat(re.search(r"last_bar_ct=(\S+)", line)[1]) <= completed)
+    saved = data(second / "d2_start.json")
+    started = datetime.fromisoformat(saved.pop("started_ct"))
+    need(saved == dict(evening=monday.EVENING, predecessor=result["run"], completed_ct=completed.isoformat()))
+    need(completed <= started < monday.CUTOFF)
+    consent = datetime.strptime(read(second / "owner_restart_consent.ok"), "consented_ct=%Y-%m-%d %H:%M:%S\n")
+    need(started.replace(microsecond=0) <= consent)
+    decision, grant = second / "owner_extra_hold.decision.txt", second / "owner_extra_hold.ok"
+    request = result["request"]
+    if request:
+        need(local(request) <= completed)
+        need(monday.private(decision) == "2026-12-16 Pre-authorize one more\n")
+        need(monday.private(grant) == f"authorize_extra_hold=D2 {monday.EVENING} {request}\n")
+    else:
+        absent(decision)
+        absent(grant)
````

### `checks/drill_samples.py`

````diff
--- /dev/null
+++ b/checks/drill_samples.py
@@ -0,0 +1,307 @@
+"""Synthetic private archives. No watchers, transports or installer entry points."""
+from datetime import datetime, timedelta
+import hashlib
+import json
+import runpy
+
+from kits import ORD, baseline, data, drill, read
+from samples import ID, RID, fx, ordinary_day, put, snapshot, sr, start, stop
+import sunday
+
+MONDAY = "2026-12-21"
+CURRENT = "v44", ID[1]
+INSPECTION = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
+SWITCH = "manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"
+
+
+def account(f, at, opened=False):
+    f.save(at.isoformat())
+    rows = json.loads(read(f.root / "view.json").replace(fx.NAME, "DEMO"))["rows"]
+    if opened:
+        for order in rows["Orders"][-2:]:
+            order.update(State="Working", Filled="0", **{"Avg. price": "0"})
+        rows["Executions"].pop()
+        rows["Positions"].append(dict(Instrument=fx.PRODUCT, Side="Long", Quantity="1"))
+        rows["Accounts"][0]["Cash value"] = f"${f.cash-39.45:.2f}"
+    cash = f.cash - 39.45 if opened else f.cash
+    view = dict(cash=cash)
+    lines = []
+    for key, values in rows.items():
+        lines.append(f"{key}: grid rows {len(values)}, other accounts 0, DEMO rows {len(values)}")
+        lines.extend("    " + repr(r) for r in values)
+        if key in ("Orders", "Executions"):
+            view["orders" if key == "Orders" else "execs"] = {
+                r["ID"]: {k: v for k, v in r.items() if k not in ("ID", "Strategy", "Account display name")} for r in values}
+    summary = (f"SUMMARY: DEMO orders {len(view['orders'])}, non-terminal {2*int(opened)} | "
+               f"DEMO positions {int(opened)} | DEMO executions {len(view['execs'])} | cash {cash:.2f}")
+    return view, "\n".join(lines + [summary, "RESULT: COMPLETE", "[exit 0]", ""])
+
+
+def rows(root, tag, rid, view, stopped, off, remove, archive=None):
+    for mode, when in (("off", off), ("remove", remove)):
+        original = read(stopped)
+        if mode == "remove" and tag != "ord_one":
+            original = read(root / "installed.state").replace("files.manual=1", "files.manual=0").replace(
+                "stem.manual=True", "stem.manual=False")
+        def save(step, body):
+            put(root / f"{tag}_{mode}_{step}.txt", "command exit 0\n" + body)
+        def sample(t):
+            lines = original.splitlines()
+            for i, line in enumerate(lines):
+                if line.startswith("nowUtc="):
+                    lines[i] = "nowUtc=" + fx.iso(t)
+                if line.startswith("nowUtc2="):
+                    lines[i] = "nowUtc2=" + fx.iso(t + timedelta(seconds=7))
+            return "\n".join(lines) + "\n"
+        hist = dict(run=rid, matched=True, views=dict(before=view))
+        if archive:
+            hist.update(archive=sunday.digest(archive))
+        if mode == "off":
+            hist["views"]["after"] = view
+            save("prestate", sample(when - timedelta(seconds=15)))
+            save("disable", "DEMO off\nDEMO final observed state: False\nenabled accounts: []\n[exit 0]\n")
+            save("confirm", INSPECTION + f"\nROW OFF: {tag}\n")
+            save("result", f"SESSION OFF OK: {tag}\n")
+        else:
+            save("remove", "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]\n"
+                 "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n[exit 0]\n")
+            save("check", "DEMO FastEval50K rows: 0 | rows 270\nDEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]\n"
+                 "enabled accounts: []\n[exit 0]\n")
+        save("inspect", INSPECTION + "\n[exit 0]\n")
+        save("state", sample(when))
+        save("runs", f"run {rid[:8]}: stop verified\nALL RUNS STOPPED (1 runs)\n")
+        put(root / f"{tag}_{mode}_history.json", hist)
+
+
+def ordinary_monday(root, f):
+    logs, _ = ordinary_day(root, f, slot=None)
+    runpy.run_path(str(ORD / "tests/sunday_fixture.py"))["stage"](root, f)
+    for path in list(root.glob("2026-12-18_*")):
+        path.rename(root / path.name.replace(fx.FIRST, MONDAY))
+    def move(text):
+        return (text.replace("v43,", "v44,").replace(fx.FIRST, MONDAY)
+                .replace("2026-12-17", "2026-12-20"))
+    for path in [*root.glob("2026-12-21_*/*"), *(root / (n + ".json") for n in ("pin", "attempt", "calendar", "evidence"))]:
+        put(path, move(read(path)))
+    logs = list(map(move, logs))
+    snap = dict(snapshot(f), lastEod=MONDAY)
+    folder = root / "2026-12-21_midday"
+    put(folder / "history.before.json", snap)
+    put(folder / "evidence.json", dict(data(folder / "evidence.json"), archive=sunday.digest(snap)))
+    put(root / "sunday.json", sunday.binding(root, data(root / "settings.json")))
+    sr(root / "startup.state", logs[:-1], fx.RID, "2026-12-20T17:05:00",
+       override=dict(floor=-1991, confirmedProfit=9, modelProfit=9))
+    t = datetime.fromisoformat(MONDAY+"T15:00")
+    sr(root / "stopped.state", logs, fx.RID, t.isoformat(), frozen=True)
+    rows(root, "ord_one", fx.RID, account(f, t)[0], root / "stopped.state", t, t+timedelta(minutes=2), snap)
+    return logs, snap
+
+
+def drill_run(root, f, kind, route="flat", *, monday=False, prior=None):
+    d1 = kind == "D1"
+    tag = MONDAY if monday else "2026-12-20"
+    day = "2026-12-22" if monday else MONDAY
+    build = "v44" if monday else ID[0]
+    rid, sig = (RID, "FPL1_"+"e"*32) if d1 else ("d"*32, "FPL1_"+"f"*32)
+    origin = datetime.fromisoformat(tag + ("T20:00" if monday and not d1 else "T18:30"))
+    def t(offset):
+        return origin + timedelta(seconds=offset)
+    def ct(offset):
+        return t(offset).strftime("%T")
+    def utc(offset):
+        return fx.iso(t(offset)).split(".")[0]+"Z"
+    def name(prefix, offset):
+        return f"{prefix}_{t(offset):%H%M%S}_456.txt"
+    if prior is None:
+        logs = [s.replace(fx.NAME, "DEMO").replace("v43,", build+",") for s in f.log]
+        logs.append(stop(fx.RID, "2026-12-18 15:00:00.000 "))
+        snap = snapshot(f)
+    else:
+        logs, snap = prior
+        logs = list(logs)
+    prev = logs[-1].split("run=")[-1]
+    sr(root / "prior.state", logs, prev, t(-1800).isoformat(), frozen=True)
+    pre = baseline.rolled(snap, day)
+    for file, value in (("history.before", snap), ("pre_first", snap), ("pre_baseline", pre)):
+        put(root / (file + ".json"), value)
+    env = dict(EVENING=tag, DAY=day, DRILL_KIND=kind, MVID=ID[1], BUILD=build, H="unused", DH="unused",
+               PREV_RUN=prev, PREV_ROUTE="ordinary" if d1 or prior is None else "post_drill",
+               DRILL=ct(0)[:5], WINDOW_OPEN=ct(-30), ENTRY_LATEST=ct(180), EXIT_LATEST=ct(900),
+               START_BY=ct(-330), END_BY=ct(1800), PACE_UNTIL=ct(-180)[:5], START_BALANCE="50565.08",
+               PRE_FLOOR=pre["floor"], PRE_CONFIRMED_PROFIT=pre["confirmedProfit"], PRE_MODEL_PROFIT=pre["modelProfit"],
+               PRE_DAY_PNL=pre["dayPnl"], PRE_CASH=pre["cash"], BASE_EXEC=len(pre["exec_ids"]),
+               DRILL_SIDE=1, HOLD_MIN=10, VERIFIED_RT=1, CASH_ONLY=.45, COST="2.00",
+               FAULT_AFTER_SEC=90, CUT_DURATION_SEC=60, RESTART_DOWN_SEC=30, FAULT_MAX_SEC=180 if d1 else 600,
+               AUTO_HANDOFF_OPEN="yes")
+    put(root / "drill.env", "".join(f"{k}={v}\n" for k,v in env.items()))
+    put(root / "workspace_saved.ok", f"preserved_ct={tag}\n")
+    put(root / "owner_recovery.ok", f"supervised_ct={tag}\n")
+    logs.extend(s.replace("v43,", build+",").replace("18:30 Chicago", env["DRILL"]+" Chicago")
+                for s in start(rid, f"{t(-1200)}.000 ", True))
+    def stage(path, label):
+        put(path, f"VERDICT {label}: PASS | run {rid}\n")
+    def save(offset, label=None, *, filename=None, **kwargs):
+        path = root / (filename or name("sr", offset))
+        sr(path, logs, rid, t(offset).isoformat(), **kwargs)
+        if label:
+            stage(path.with_name(path.name+"."+label+".txt"), label)
+        return path
+    def message(offset, text):
+        logs.append(f"{t(offset)}.000 " + text)
+    save(-1140, "clean_restart")
+    message(0, f"recovery marker installed for {sig}, entry cutoff CT {t(180).isoformat()}")
+    message(0, f"submitting drill entry {sig} side 1 qty 1 stop 40 target 80 ticks, CT deadline {t(600).isoformat()}")
+    message(0, "drill deadline CT "+t(600).isoformat())
+    for filename, offset, action in [
+        ("fault_started", 120, "disconnect" if d1 else "nt_exit"),
+        ("fault_ended", 190, "reconnect" if d1 else "nt_restarted"),
+        ("cut_start" if d1 else "d2_nt_exited", 123, "disconnected" if d1 else "zero"),
+        ("cut_verified" if d1 else "d2_stopped", 184 if d1 else 150, "duration" if d1 else "stopped")]:
+        put(root / (filename+".txt"), f"utc={utc(offset)}\nkind={kind}_{action}\nrun={rid}\nevening={tag}\n")
+    opened = route != "flat"
+    check = 902 if opened and d1 else 200
+    authorized = check + 50
+    close = 150 if not opened else authorized + {"open": 45, "early": -23, "equal": 0, "first_closed": 3}[route]
+    order, loss, target = [str((910000 if d1 else 920000)+i) for i in range(3)]
+    eid, xid = order+"_1", target+"_1"
+    f.order(order,sig,0,1,1,1,t(0),avg=25000)
+    f.order(loss,"Stop loss",2,4,1,0,t(close),eid,stop=24990)
+    f.order(target,"Profit target",2,0,1,1,t(close),eid,limit=25020,avg=25020)
+    f.fill(order,1,1,25000,sig,0,t(0),True)
+    f.fill(target,1,1,25020,"Profit target",1,t(close),False)
+    f.cash = round(f.cash+39, 2)
+    hist = dict(snapshot(f), lastEod=day, floor=pre["floor"], confirmedProfit=round(f.cash-50565.08, 2),
+                modelProfit=pre["modelProfit"]+38, dayPnl=pre["dayPnl"]+38)
+    view, flat = account(f, t(close))
+    _, intact = account(f, t(110), opened=True)
+    put(root / name("tf", 110), intact)
+    put(root / name("tf", check+10), intact if opened else flat)
+    end = (("D1_OPEN_HELD" if d1 else "D2_OPEN_PROTECTED") if opened
+           else ("D1_FLAT" if d1 else "D2_FLAT_BRACKET"))
+    label = kind.lower()+"_check"
+    verdict = f"VERDICT {label}: PASS | run {rid}"
+    entry = dict(id=eid, order_id=order, name=sig, price="25000", time=fx.tab(fx.ticks(t(0))),
+                 order_time=fx.tab(fx.ticks(t(0))), commission="$0.00", action="Buy", seen=ct(10))
+    st = dict(run=rid, kind=kind, evening=tag, start_ok=True, recon_ok=True, baseline_ok=True,
+              flat_done=not opened, enable="ok", hold=None, ack=False, entry=entry, phase="POST_FAULT",
+              exit=None if opened else dict(id=xid, order_id=target, name="Profit target", time=fx.tab(fx.ticks(t(close)))),
+              legs=dict(stop=loss,target=target), leg_actions=dict(stop="Sell", target="Sell"),
+              check_ok=True, check_rc=0, check_verdict=verdict, post_tf_ok=True, post_open_protected=opened,
+              base_order_ids=pre["order_ids"], base_exec_ids=pre["exec_ids"], entry_cash=round(pre["cash"]-.45,2),
+              shutdown_verified=not d1, fault_valid=True, qualified_outcome=kind,
+              check_at=ct(check+8), tf_started=ct(check+10),
+              fault_started=ct(120), fault_ended=ct(190), down=t(123).isoformat(),
+              outage_pair=[t(130).isoformat(), t(137).isoformat()])
+    old = {k:pre[k] for k in ("floor","confirmedProfit","modelProfit","dayPnl")}
+    if d1:
+        def update(offset, status, previous):
+            message(offset, f"connection update Status={status}, PriceStatus={status}, PreviousStatus={previous}, "
+                    f"PreviousPriceStatus={previous}, live Status={status}, live PriceStatus={status}, deferred=False")
+        update(121, "Disconnected", "Connected")
+        message(122,"HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)")
+        save(130, marker=sig, held=True, override=old)
+        message(137,"additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection")
+        update(185, "Connected", "Disconnected")
+        message(186,"reconnect 1, new order callback=False, position callback=False, changed cash=True, matching executions 1, replay completion unverified, manual reconciliation required")
+        put(root / "cut_end.txt", f"utc={utc(189)}\nkind=D1_connected\nrun={rid}\nevening={tag}\n")
+        if opened:
+            reason = "scheduled CT deadline "+t(600).isoformat()
+            message(600, "exit wanted: "+reason)
+            message(600, "exit ("+reason+") waiting for ownership or platform recovery")
+        save(check, label, marker=sig, held=True, override=old)
+    else:
+        logs.append(stop(rid, f"{t(122)}.000 ", sig))
+        for offset, path, stage_name in [(125,"sr_d2_down_456.txt",None), (check,None,label)]:
+            save(offset, stage_name, filename=path, marker=sig, frozen_at=t(122), override=old)
+        stage(root / "d2_stopped.check", "stopped")
+        put(root / "d2_probe_1.txt", f"now_ct={t(123)}\nninjatrader_running=0\n")
+        put(root / "owner_restart_consent.ok", f"consented_ct={t(-3000)}\n")
+        put(root / "d2_row.txt", INSPECTION+"\n[exit 0]\n")
+        put(root / "d2_dll_before.sha256","d"*64)
+        for path, at in (("d2_state_before_exit.txt",t(-3600)), ("recover_state_after.txt",t(183))):
+            put(root / path, f"ninjatrader_running=1\nrunner_running=0\nrunner_stop_flag=True\nninjatrader_started_ct={at}\ndll_sha256="+"d"*64)
+    code = "-"
+    text = verdict
+    wait = dict(held=d1, manual=opened and d1, switch=opened, marker=sig, override=old)
+    if opened:
+        req, code = utc(check+20), kind+"_OPEN_HANDOFF"
+        put(root / "hold.request", req+"\n")
+        put(root / name("hold", check+20), f"Request creation completed at {fx.iso(t(check+21))} UTC for C:\\x\\DEMO.manual\n")
+        st.update(hold=dict(code=code,state="completed",request_utc=req,asked=ct(check+19)), ack=d1)
+        if d1:
+            message(check+22, f"MANUAL ON UTC {fx.iso(t(check+22))} C:\\x\\DEMO.manual, run={rid}, HOLD, no authored orders until reconciliation and restart")
+            save(check+30, "handoff_ack", **wait)
+            text = "acknowledged; session watches read-only for bracket exit and verifies flatness and no working orders before switch-off"
+        else:
+            text = "manual switch installed (instance stopped), 1 micro open with intact bracket; session verifies exclusive control and watches read-only for bracket exit"
+        if route == "early":
+            st.update(bracket_closed=True, post_open_protected=False, exit_seen=ct(check+29))
+        put(root / "handoff.json", dict(run=rid,exclusive=True,verified=True,route="owner",authorized_ct=t(authorized).isoformat()))
+        directory = root / "bracket"
+        directory.mkdir()
+        for i, tf in enumerate(([intact] if route == "open" else []) + [flat], 1):
+            save(authorized+10+(i-1)*40, filename=f"bracket/state_{i}.txt", frozen_at=None if d1 else t(122), **wait)
+            stage(directory / f"state_{i}.verdict", "handoff_ack" if d1 else "stopped")
+            put(directory / f"view_{i}.txt", tf)
+    st["end"] = end+": "+text
+    put(root / "state.json", st)
+    put(root / "watch.log", (ct(check+40)+" END "+st["end"]+"\n")*2)
+    frozen = t(check+150 if d1 else 122)
+    if d1:
+        logs.append(stop(rid, f"{frozen}.000 ", sig))
+    final = save(check+200, "stopped", filename=name("post_sr", check+200).replace(".txt","_final.txt"), frozen_at=frozen, **wait)
+    post = drill.parse_sr(final)[0]
+    rec = dict(format="9", mode="evaluation", FundedVersion="10", start=50565.08, floor=pre["floor"],
+               lastEod=day, confirmedDate=day, modelDate=day, dayPnlDate=day,
+               status="", recoveryRequired="0", pendingSignal="", pendingDate="",
+               **{k:hist[k] for k in ("confirmedProfit","modelProfit","dayPnl")})
+    put(root / "history.json", hist)
+    put(root / "replacement.json", rec)
+    math = (f"drill arithmetic: kind {kind} | pre_cash {pre['cash']:.2f} | gross 40.00 | final_cash {f.cash:.2f} | charges 1.00"
+            + "".join(f" | new_{k} {hist[k]:.2f}" for k in ("confirmedProfit","modelProfit","dayPnl")))
+    put(root / "reconcile_POST.ABC123", f"{math}\nfee_check_ok=True\nREPLACEMENT_JSON: {json.dumps(rec)}\n"
+        + f"HISTORY_JSON: {json.dumps(hist)}\nRESULT: RECONCILED\n[exit 0]\n")
+    put(root / name("post_reconcile",check+250), math+"\nRESULT: RECONCILED\n")
+    put(root / name("post_inspect",check+185), INSPECTION+"\n[exit 0]\n")
+    put(root / name("post_tf",check+220), flat)
+    put(root / "post_done","")
+    put(root / "post_summary.txt", "\n".join([
+        f"drill post checks ({kind}) {t(check+280)} CT, run {rid}, watch end: {end}, hold: {code}",
+        "row off: INSPECTION OK", "stopped check passed", "ALL RUNS STOPPED", *([SWITCH] if opened else []),
+        "account: "+flat.splitlines()[-3], "POST reconciliation: RECONCILED", math,
+        "A10 release argument (log lines:digest): "+post["log.count"]+":"+post["log.sha256"],
+        "RESULT: ALL CHECKS PASSED", ""]))
+    installed = save(check+360, filename="installed.state", frozen_at=frozen, **dict(wait, override=rec))
+    folder = root / "record_install"
+    folder.mkdir()
+    hb = "".join(k+"="+post["hb2."+k]+"\n" for k in
+                 "dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired".split())
+    put(folder / "before.txt", f"run={rid}\npendingSignal={sig}\nnowUtc2={utc(check+310)[:-1]}+00:00\n"
+        + f"log.sha256={post['log.sha256']}\nheartbeat.sha256={hashlib.sha256(hb.encode()).hexdigest()}\n"
+        + "marked.sha256="+"a"*64+"\nreplacement.sha256="+"b"*64+"\n")
+    put(folder / "readback.state", "record.sha256="+"B"*64+"\n" +
+        "".join(s+"\n" for s in read(installed).splitlines() if s.startswith(("rec.","recmeta.","records=")))
+        + "nowUtc2="+fx.iso(t(check+340))+"\n")
+    put(folder / "result.txt", "DRILL INSTALL VERIFIED\n")
+    if opened:
+        put(root / "release.private", "removed: DEMO.manual while holding the instance lock | heartbeat still since "
+            + fx.iso(frozen)+" | gate kept: True | lock kept: True\n")
+    rows(root, kind.lower(), rid, view, final, t(check+165), t(check+415))
+    put(root / "timers.before", "ats-fwd-example.timer\n")
+    put(root / "charts.restored", "CHARTS RESTORED OK\n")
+    put(root / "inventory_status.txt","INVENTORY paper=1 ES=1 NQ=1\n[exit 0]\n")
+    put(root / "paper_labels_before.sha256", "a"*64+"\n")
+    for phase in ("before","after"):
+        put(root / f"charts_{phase}.txt", f"ninjatrader_running=1\nninjatrader_started_ct={t(183)}\nlabels_sha256="+"a"*64+"\n")
+    put(root / "hb_after.txt", "".join(f"FWD2 {r} instrument={r} MAR27 last_bar_ct={t(check+600).isoformat()} "
+        f"bar_age_s=12 session_day={day} coverage=ok prior_cash=25\n" for r in ("ES","NQ")))
+    if monday and d1:
+        put(root / "d1_complete.json", dict(run=rid,evening=tag,end=end,request=req if opened else None,
+            recovered_ct=ct(190),verdicts={f"D1-{i}":"PASS" for i in range(11)},completed_ct=tag+"T19:05:00"))
+    if monday and not d1:
+        put(root / "d2_start.json", dict(evening=tag,predecessor=prev,completed_ct=tag+"T19:05:00",started_ct=tag+"T19:08:00"))
+        first = root.parent / "run_D1_20261221"
+        if (first / "hold.request").exists():
+            put(root / "owner_extra_hold.decision.txt","2026-12-16 Pre-authorize one more\n")
+            put(root / "owner_extra_hold.ok",f"authorize_extra_hold=D2 {tag} "+read(first / "hold.request"))
+    return logs, hist
````

### `checks/handoff.py`

````diff
--- /dev/null
+++ b/checks/handoff.py
@@ -0,0 +1,101 @@
+"""Distinguish a verified recovery from exposure during exclusive control."""
+from datetime import datetime, timedelta
+import re
+
+from kits import (data, drill, grammar, local, need, number, one, only, read, stage, state, ticks)
+from receipts import accepted
+import bracket
+
+
+def acknowledged(kv, logs, st, requested):
+    rid = st["run"]
+    need(kv["hb2.run"] == rid and kv["rec.pendingSignal"] == st["entry"]["name"])
+    need(kv["files.manual"] == "1" and kv["stem.manual"] == "True")
+    current = logs[next(i for i, s in enumerate(logs) if grammar.g_su(s) and grammar.g_su(s)[2] == rid):]
+    transition = one(m for m in map(grammar.g_mn, current) if m)
+    need(transition[1] == "ON" and transition[3] == rid and not any(map(grammar.g_st, current)))
+    prior = local(transition[2])
+    need(requested - timedelta(seconds=2) <= prior)
+    for index, clock in (("1", "nowUtc"), ("2", "nowUtc2")):
+        prefix = "hb" + index + "."
+        need(all(kv[prefix + k] == "True" for k in drill.FLAGS))
+        now = local(kv[clock])
+        dispatch, audit = (local(kv[prefix + k]) for k in ("dispatchUtc", "lastCompletedAuditUtc"))
+        need(now - timedelta(seconds=60) <= dispatch <= audit <= now + timedelta(seconds=2))
+        need(prior <= dispatch if index == "1" else prior < dispatch)
+        prior = audit
+    need(local(kv["nowUtc2"]) - local(kv["nowUtc"]) >= timedelta(seconds=7))
+
+
+def control(root, env, st, finish, ended, logs):
+    h = data(root / "handoff.json")
+    need(set(h) == {"run", "route", "authorized_ct", "exclusive", "verified"})
+    # baseline.gate also checks the full identity and delegated route.
+    authorized = datetime.strptime(h["authorized_ct"], "%Y-%m-%dT%H:%M:%S")
+    request = read(root / "hold.request")
+    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\n", request))
+    requested = local(request[:-1])
+    need(finish <= requested <= authorized and requested.date() == authorized.date() and ended <= authorized)
+    if st["hold"]:
+        need(st["hold"]["request_utc"] == request[:-1])
+        need(drill.at(env, st["hold"]["asked"]).replace(microsecond=0) <= requested)
+    dispatch = read(only(root, "hold_*.txt"))
+    created = re.fullmatch(r"Request creation completed at (\S+) UTC for [^\r\n]*DEMO\.manual\n", dispatch)
+    need(created and requested <= local(created[1]) <= authorized)
+    if st["kind"] == "D1":
+        path, ack = accepted(root, "handoff_ack", st["run"], drill)
+        kv, _ = state(path)
+        acknowledged(kv, ack, st, requested)
+        need(logs[:len(ack)] == ack and local(kv["nowUtc2"]) <= authorized)
+    else:
+        # D2 has no running acknowledgment. restart() checks the offline stop,
+        # process restart, row inspection and frozen state against POST.
+        need(st["shutdown_verified"] is True and not st.get("ack"))
+        need(not list(root.glob("sr_*.txt.handoff_ack.txt")))
+    return requested, authorized
+
+
+def protected_wait(root, env, st, finish, ended, post, logs, entry, close):
+    need(not st.get("exit") and (st["post_open_protected"] is True or st.get("bracket_closed") is True))
+    requested, authorized = control(root, env, st, finish, ended, logs)
+    directory = root / "bracket"
+    need(directory.is_dir() and not directory.is_symlink())
+    names = {p.name for p in directory.iterdir()} - {"defer_d2"}
+    count = len(names) // 3
+    need(count and names == {f"{name}_{i}.{ext}" for i in range(1, count + 1)
+                             for name, ext in (("state", "txt"), ("state", "verdict"), ("view", "txt"))})
+    running = st["kind"] == "D1"
+    through = authorized
+    for i in range(1, count + 1):
+        path = directory / f"state_{i}.txt"
+        kv, prefix = state(path)
+        stage(path.with_suffix(".verdict"), "handoff_ack" if running else "stopped", st["run"])
+        need(kv["files.manual"] == "1" and kv["stem.manual"] == "True" and kv["hb2.run"] == st["run"])
+        need(logs[:len(prefix)] == prefix and all(kv[k] == v for k, v in post.items() if k.startswith("rec.")))
+        need(through <= local(kv["nowUtc"]))
+        through = local(kv["nowUtc2"])
+        need(local(kv["nowUtc"]) + timedelta(seconds=7) <= through <= local(post["nowUtc"]))
+        if running:
+            acknowledged(kv, prefix, st, requested)
+        else:
+            need(prefix == logs and all(kv[k] == v for k, v in post.items() if k.startswith(("hb", "log."))))
+        path = directory / f"view_{i}.txt"
+        read(path)
+        # The loop saves no view verdict file. Replay the same pure validator,
+        # including strict TF parsing, prior terms, entry, OCO and sibling.
+        verdict = bracket.check_view(root, env, st, path)
+        if i < count:
+            need(verdict == "BRACKET INTACT" and through < ticks(close.ticks))
+        else:
+            need(verdict == "BRACKET CLOSED")
+            view, _ = drill.parse_tf(path, strict=True)
+            for fill in (entry, close):
+                row = one(x for x in view["execs"] if x["ID"] == fill.id)
+                need(row["Order ID"] == fill.order and row["Name"] == fill.name)
+                need(drill.num(row["Price"]) == fill.price and
+                     drill.tab_time(row["Time"]) == ticks(fill.ticks).replace(microsecond=0))
+                need(number(drill.num(row["Commission"])) == number(fill.commission) + number(fill.fee))
+    # A first view already flat, including closure during acknowledgment, can
+    # settle the drill. It supplies no independent post-authority open view.
+    return (count > 1 and not st.get("bracket_closed") and st["post_open_protected"] is True
+            and ticks(entry.ticks) < authorized < ticks(close.ticks))
````

### `checks/kits.py`

````diff
--- a/checks/kits.py
+++ b/checks/kits.py
@@ -15,7 +15,7 @@
 BOT = Path(__file__).resolve().parents[2]
 ORD = BOT / "ord_fe"
 sys.dont_write_bytecode = True
-sys.path[:0] = [str(BOT / d) for d in ("cal_fe", "drills", "rehearsal_fe", "ord_fe")]
+sys.path[:0] = [str(BOT / d) for d in ("cal_fe", "drills", "rehearsal_fe", "ord_fe", "")]
 import cal_eval as cal
 import drill_eval as drill
 import baseline
@@ -23,6 +23,7 @@
 import observations
 import log_grammar as grammar
 import slots
+import sunday
 
 CT = ZoneInfo("America/Chicago")
 HEX = r"[a-f0-9]{64}"
@@ -57,6 +58,16 @@
     return path.read_text(encoding="utf-8-sig")
 
 
+def absent(path):
+    need(not path.exists() and not path.is_symlink())
+
+
+def local(value):
+    """Convert a UTC receipt timestamp to the naive CT used in the kits."""
+    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?(?:Z|\+00:00)", value))
+    return drill.utc(value).astimezone(CT).replace(tzinfo=None)
+
+
 def data(path):
     def invalid(_):
         raise ValueError()
@@ -80,14 +91,39 @@
 def receipt(path, expected):
     lines = read(path).rstrip().splitlines()
     need([s for s in lines if s.startswith("RESULT:")] == ["RESULT: " + expected])
-    need(not any(s.startswith(("FAIL", "[job.sh] still running")) for s in lines))
+    need(not any(s.lstrip().startswith(("FAIL", "STOP", "[job.sh] still running", "Traceback ")) for s in lines))
+    exits = [s for s in lines if "[exit " in s]
+    need(not exits or exits == lines[-1:] == ["[exit 0]"])
     return lines
 
 
 def stage(path, name, rid):
     lines = read(path).splitlines()
-    need([s for s in lines if s.startswith("VERDICT")] == [f"VERDICT {name}: PASS | run {rid}"])
-    need(not any(s.startswith("FAIL") for s in lines))
+    need([s for s in lines if s.startswith("VERDICT")] == lines[-1:] == [f"VERDICT {name}: PASS | run {rid}"])
+    need(all(s.startswith(("PASS ", "accepted audit (the next stop's --min-audit): ",
+                           "A10 release argument (log lines:digest): ")) for s in lines[:-1]))
+
+
+def diagnostic(path, rid, deferred):
+    """Replay P3 from the retained read. The kit prints its verdict to stdout only."""
+    script = BOT / "cal_fe/diag_conn.py"
+    argv, search = sys.argv, sys.path[:]
+    out, err = StringIO(), StringIO()
+    try:
+        sys.argv = [str(script), str(path), rid]
+        with redirect_stdout(out), redirect_stderr(err):
+            try:
+                runpy.run_path(str(script))
+            except SystemExit as exc:
+                need(exc.code == 0)
+            else:
+                raise ValueError()
+    finally:
+        sys.argv, sys.path[:] = argv, search
+    lines = out.getvalue().splitlines()
+    expected = "CONNECTING AT START: " + ("yes" if deferred else "no")
+    need(not err.getvalue() and [s for s in lines if s.startswith("CONNECTING AT START")] == lines[-1:] == [expected])
+    need(one(s for s in lines if s.startswith("run ")).startswith(f"run {rid[:8]}: "))
 
 
 def offline_stage(script, path, name, day, *args):
@@ -96,11 +132,16 @@
     argv, search = sys.argv, sys.path[:]
     try:
         sys.argv = [str(script), name, str(path), "--day", day, *args]
-        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
+        out, err = StringIO(), StringIO()
+        with redirect_stdout(out), redirect_stderr(err):
             try:
                 runpy.run_path(str(script))
             except SystemExit as e:
-                need(e.code == 0)
+                need(e.code == 0 and not err.getvalue())
+                rid = state(path)[0]["hb2.run"]
+                verdict = f"VERDICT {name}: PASS | run {rid}"
+                lines = out.getvalue().splitlines()
+                need([s for s in lines if s.startswith("VERDICT")] == lines[-1:] == [verdict])
                 return
         raise ValueError()
     finally:
````

### `checks/ordinary.py`

````diff
--- a/checks/ordinary.py
+++ b/checks/ordinary.py
@@ -2,16 +2,18 @@
 from datetime import date, datetime, timedelta
 import re
 
-from kits import (BASE, HEX, archive, banner, data, evaluator, grammar, need, number, one,
-                  read, segment, slots, startup, ticks)
+from kits import (BASE, CT, HEX, archive, banner, baseline, data, diagnostic, evaluator, grammar,
+                  local, need, number, one, read, segment, slots, startup, state, sunday, ticks)
+from completion import row_receipts
+from startup_pin import startup_id
 
 
 def settings(root):
     cfg = data(root / "settings.json")
     need(cfg == data(root / "disabled.json") and cfg["MAX_MICROS"] in ("1", "40"))
     rt, debit, cost = (number(cfg[k]) for k in ("VERIFIED", "DEBIT", "COST"))
-    need(number(cfg["START_BALANCE"]) == number(BASE["BASE_CASH"]) and rt >= 0 and cost >= 0)
-    need(debit == -1 or (0 <= debit <= rt and rt > 0))
+    need(number(cfg["START_BALANCE"]) == number(BASE["BASE_CASH"]) and rt > 0 and cost == 2)
+    need(debit == -1 or 0 <= debit <= rt)
     return cfg, (rt, debit, cost)
 
 
@@ -66,9 +68,17 @@
         expected.add(folder.name)
         due = data(folder / "due.json")
         need((due["day"], due["slot"], due["mode"], due["due"]) == (day, slot, mode, when.isoformat()))
-        need(0 <= (datetime.fromisoformat(due["observed"]) - when).total_seconds() < 180)
+        observed = datetime.fromisoformat(due["observed"])
+        need(0 <= (observed - when).total_seconds() < 180)
         need(read(folder / "summary.txt") == f"ORD OK {slot}\n")
         current = report(folder, day, slot, mode, prev)
+        t1, t2 = (datetime.fromisoformat(t).astimezone(CT).replace(tzinfo=None) for t in current["sampleTimes"])
+        sent = datetime.fromisoformat(read(folder / "sent").strip())
+        # Match the admission and finish limits in controller.py and monitor.py.
+        limit = (when.replace(hour=8, minute=37 if slot == "morning" else 44)
+                 if slot in ("morning", "night") else when + timedelta(seconds=615))
+        need(observed <= t1 < when + timedelta(minutes=3) and t2 <= sent < limit)
+        need(current.get("pin", pin) == pin)
         if prev["day"] == day:
             for name in slots.SLOTS:
                 need(all(current["slots"][name][k] >= v for k, v in prev["slots"][name].items()))
@@ -78,6 +88,37 @@
     observed = {p.name for p in root.iterdir() if re.match(r"^\d{4}-\d\d-\d\d_", p.name)}
     need(observed == expected and through in days)
     return cal, pin, days, initial, attempt
+
+
+def saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports):
+    path = root / "startup.state"
+    kv, early = state(path)
+    need(kv["hb2.run"] == rid and logs[:len(early)] == early and len(early) >= initial)
+    pre, rows = segment(early, rid, banner(*identity), False)
+    diagnostic(path, rid, startup(rows, identity[0], True))
+    need(slots.trading_day(local(kv["nowUtc"])) == pin["day"])
+    need(local(kv["nowUtc2"]) >= local(kv["nowUtc"]) + timedelta(seconds=7))
+    if identity[0] == "v44":
+        need(startup_id(root, identity[1]) == rid)
+    if pin["day"] != sunday.DAY:
+        return
+    need(cfg["MAX_MICROS"] == "1" and number(cfg["DEBIT"]) >= 0)
+    binding = sunday.binding(root, cfg)
+    need(binding == data(root / "sunday.json"))
+    need(0 < binding["lines"] == len(early) - len(pre) - len(rows))
+    previous = grammar.g_st(early[binding["lines"] - 1])
+    need(previous and previous.groups() == ("True", binding["signal"], "True", "True", binding["predecessor"]))
+    need(number(pin["cash"]) == number(binding["cash"]) and number(pin["floor"]) == number(binding["preview"]["floor"]))
+    need(local(kv["nowUtc"]).date().isoformat() == "2026-12-20")
+    for key in ("floor", "confirmedProfit", "modelProfit", "dayPnl"):
+        need(number(kv["rec." + key]) == number(binding["preview"][key]))
+    need(kv["rec.lastEod"] == sunday.DAY and kv["rec.status"] == "" and kv["rec.recoveryRequired"] == "0")
+    folder = root / (sunday.DAY + "_midday")
+    history = data(folder / "history.before.json")
+    need(sunday.digest(history) == reports[sunday.DAY]["archive"] and history["lastEod"] == sunday.DAY)
+    need(history["manual_ids"] == data(root / "manual_ids.json"))
+    baseline.same_snapshot(snap, baseline.rolled(history, snap["lastEod"]))
+    row_receipts(root, "ord_one", rid, history, datetime.fromisoformat(read(folder / "sent").strip()))
 
 
 def posting_check(api, lines, posts, qty, entry_fees):
@@ -179,6 +220,7 @@
     calendar, pin, reports, initial, attempt = schedule(root, through, identity, cfg)
     api = evaluator(cfg, pin["day"], calendar)
     rid = one(grammar.g_su(s)[2] for s in logs if grammar.g_su(s) and api.digest(grammar.g_su(s)[2]) == pin["run"])
+    saved_start(root, identity, rid, logs, initial, cfg, pin, snap, reports)
     pre, rows = segment(logs, rid, banner(*identity), True)
     need(len(pre) == 3 and pre[0][24:].startswith("session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro="))
     need(number(pre[0].split("=")[-1]) == fees[0])
````

### `checks/receipts.py`

````diff
--- a/checks/receipts.py
+++ b/checks/receipts.py
@@ -3,8 +3,9 @@
 import hashlib
 import re
 
-from kits import (BASE, BOT, GUID, HEX, PINS, banner, cal, data, fields, grammar, need,
+from kits import (BASE, BOT, GUID, HEX, PINS, absent, banner, cal, data, fields, grammar, need,
                   number, offline_stage, one, only, read, receipt, segment, stage, startup, state)
+from cal_fe import evidence as session
 
 CSV_HASH = "43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937"
 
@@ -87,27 +88,29 @@
 
 
 def accepted(root, name, rid, parser):
-    matches = []
-    for file in sorted(root.glob(f"sr_*.txt.{name}.txt")):
-        if f"VERDICT {name}: PASS | run {rid}" in read(file).splitlines():
-            stage(file, name, rid)
-            path = file.with_name(file.name.removesuffix("." + name + ".txt"))
-            kv, logs = state(path, parser)
-            need(kv["hb2.run"] == rid)
-            matches.append((path, logs))
-    need(matches)
-    return matches[-1]
+    # Earlier attempts can fail while a condition is still pending. The last
+    # stage run must itself pass, with its own complete SR and full identity.
+    suffix = "." + name + ".txt"
+    latest = max(root.glob("sr_*.txt" + suffix))
+    stage(latest, name, rid)
+    path = latest.with_name(latest.name.removesuffix(suffix))
+    kv, logs = state(path, parser)
+    need(kv["hb2.run"] == rid)
+    return path, logs
 
 
 def stopped(root, prefix, rid, parser):
     summary = receipt(root / (prefix + "_summary.txt"), "ALL CHECKS PASSED")
-    need(f"run {rid}," in summary[0] and "ALL RUNS STOPPED" in summary and "row off: INSPECTION OK" in summary)
+    need(summary[-1] == session.PASS and f"run {rid}," in summary[0] and "ALL RUNS STOPPED" in summary
+         and "row off: INSPECTION OK" in summary)
     final = only(root, prefix + "_sr_*_final.txt")
     stage(final.with_name(final.name + ".stopped.txt"), "stopped", rid)
     kv, logs = state(final, parser)
     need(kv["hb2.run"] == rid and grammar.g_st(logs[-1])[5] == rid)
     need(all(kv["hb2." + k] == kv["hb1." + k] for k in (*parser.FLAGS, "dispatchUtc", "lastCompletedAuditUtc")))
-    view, _ = parser.parse_tf(only(root, prefix + "_tf_*.txt"))
+    tf = only(root, prefix + "_tf_*.txt")
+    need(receipt(tf, "COMPLETE")[-1] == "[exit 0]")
+    view, _ = parser.parse_tf(tf, strict=True)
     need(view and not view["nonterm"] and not view["pos"])
     recon = receipt(only(root, prefix + "_reconcile_*.txt"), "RECONCILED")
     return summary, final, logs, view, recon
@@ -118,7 +121,11 @@
     rid = st["run"]
     need((env["BUILD"], env["MVID"]) == identity and env["PREV_RUN"] == previous and env["PREV_ROUTE"] == "r2")
     need(env["DRILL"] == "18:30" and number(env["START_CASH"]) == number(BASE["BASE_CASH"]) and env["BASE_EXEC"] == "5")
-    need(st["enable"] == "ok" and not st["hold"] and st["end"].startswith("NORMAL:"))
+    need(not st["hold"])
+    session.normal(st)
+    need(st["enable"] == "ok" and read(root / "morning_done") == "")
+    absent(root / "morning_failed")
+    session.accepted(root, rid)
     need(all(st[k] is True for k in ("start_ok", "baseline_ok", "recon_ok", "flat_done")))
     parser = BOT / "cal_fe/tools/state_eval.py"
     p, early = accepted(root, "clean_restart", rid, cal)
@@ -131,14 +138,19 @@
     done, done_logs = accepted(root, "cal_done", rid, cal)
     offline_stage(parser, done, "cal_done", env["DAY"], "--run", rid)
     summary, final, logs, view, report = stopped(root, "morning", rid, cal)
-    need("watch end: NORMAL, hold: -" in summary[0] and any(s.startswith("CAL reconciliation: RECONCILED") for s in summary))
+    need(re.fullmatch(r"calibration morning checks \d{4}-\d\d-\d\d \d\d:\d\d:\d\d CT, run " + rid +
+                      ", watch end: NORMAL, hold: -", summary[0]))
+    need(re.fullmatch(r"B6: SESSION OFF OK: cal_b6(?:_r[23])?", session.field(summary, "B6:")))
     offline_stage(parser, final, "stopped", env["DAY"], "--run", rid, "--expect-recovery", "True", "--route", "r3")
     need(logs[:len(done_logs)] == done_logs and done_logs[:len(early)] == early)
     segment(logs, rid, banner(*identity), True)
     # CAL_EVIDENCE_DIR is the calibration run. Keep only the constrained basename.
     ref = one(s for s in report if s.startswith("evidence: ")).split("/")[-1]
     need(re.fullmatch(r"\d{4}_reconcile_CAL_\d{6}_\d+\.txt", ref))
+    need(only(root, "*_reconcile_CAL_*.txt").name == ref)
+    need(session.field(summary, "CAL reconciliation:").endswith("/" + ref + ")"))
     full = receipt(root / ref, "RECONCILED")
+    session.cal_detail([s for s in full if s.strip()])
     need(full[-1] == "[exit 0]" and one(s for s in full if s.startswith("new executions "))
          in ("new executions 2, new orders 3", "new executions 2, new orders 4"))
     need(all(s in full for s in report if not s.startswith("evidence: ")))
@@ -165,10 +177,23 @@
     base = number(BASE["BASE_CASH"])
     gross = 2 * (number(rows[1][3]) - number(rows[0][3]))
     rt = base + gross - number(view["cash"])
-    need(rt >= 0 and (sum(fees) == 0 or sum(fees) == rt))
+    need(rt > 0 and (sum(fees) == 0 or sum(fees) == rt))
     debit = base - number(st["entry_cash"]) if st["entry_cash"] is not None else None
+    need(sum(fees) or debit is not None)
     if debit is not None:
         need(0 <= debit <= rt and (not sum(fees) or debit == fees[0]))
     need(all(number(v) in {base, number(view["cash"]), base - debit if debit is not None else base}
              for _, v in st["cash_series"]))
     return rt, number(-1) if sum(fees) else debit
+
+
+def signed_fees(path):
+    lines = [s for s in read(path).splitlines() if s.strip()]
+    need(session.field(lines, "RESULT:") == lines[-1])
+    amount = r"(-?[0-9]+(?:\.[0-9]+)?)"
+    match = re.fullmatch(r"RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=" + amount +
+                         " CashOnlyEntryPerMicro=" + amount + " CostPerMicro=" + amount, lines[-1])
+    need(match)
+    rt, debit, cost = map(number, match.groups())
+    need(rt > 0 and (debit == -1 or 0 <= debit <= rt) and cost == 2)
+    return rt, debit, cost
````

### `checks/recovery.py`

````diff
--- a/checks/recovery.py
+++ b/checks/recovery.py
@@ -2,13 +2,17 @@
 from datetime import datetime, timedelta
 import re
 
-from kits import (HEX, archive, banner, baseline, data, drill, drill_faults, evaluator, evidence,
+from kits import (HEX, absent, diagnostic, local, archive, banner, baseline, data, drill, drill_faults, evaluator, evidence,
                   fields, grammar, need, number, observations, one, only, read, receipt,
                   segment, stage, startup, state, ticks)
 from receipts import accepted, stopped
+from completion import installation, restoration, row_receipts, session
+from handoff import protected_wait
+import bracket
 
 
 def before(root):
+    read(root / "drill.env")
     env = drill.load_env(root / "drill.env")
     a, b = (data(root / name) for name in ("pre_first.json", "pre_baseline.json"))
     baseline.validate(env, a)
@@ -17,9 +21,9 @@
         need(abs(number(b[k]) - number(expected[k])) < number("0.000001"))
         expected[k] = b[k]
     need(b == expected)
-    if len(a["exec_ids"]) > 5 or len(a["order_ids"]) > 9:
+    if env["EVENING"] == "2026-12-21" or len(a["exec_ids"]) > 5 or len(a["order_ids"]) > 9:
         prior = data(root / "history.before.json")
-        need(all(prior[k] == a[k] for k in ("order_terms", "exec_terms", "manual_ids")))
+        baseline.same_snapshot(a, prior)
     kv, logs = state(root / "prior.state")
     need(kv["hb2.run"] == env["PREV_RUN"] == grammar.g_st(logs[-1])[5])
     need(all(kv["hb1." + k] == kv["hb2." + k] for k in ("dispatchUtc", "lastCompletedAuditUtc")))
@@ -28,8 +32,6 @@
 
 def working_pair(root, env, st, begin):
     """Require the qualified IDs in an actual pre-dispatch tab view."""
-    side = env["DRILL_SIDE"]
-    actions = drill.ROLES_BY_SIDE[side]["stop"][0]
     for path in sorted(root.glob("tf_*.txt"), reverse=True):
         match = re.fullmatch(r"tf_(\d{6})_\d+\.txt", path.name)
         if not match:
@@ -37,24 +39,18 @@
         at = datetime.strptime(env["EVENING"] + match[1], "%Y-%m-%d%H%M%S")
         if at > begin:
             continue
-        view, _ = drill.parse_tf(path)
-        need(view and len(view["pos"]) == 1 and len(view["nonterm"]) == 2)
-        entry = one(x for x in view["execs"] if x["ID"] == st["entry"]["id"])
-        need(entry["Order ID"] == st["entry"]["order_id"] and entry["Name"] == st["entry"]["name"]
-             and entry["Quantity"] == "1" and entry["E/X"] == "Entry"
-             and drill.num(entry["Price"]) == drill.num(st["entry"]["price"]))
-        position = view["pos"][0]
-        need(position["Side"] == ("Long" if side == "1" else "Short")
-             and abs(int(position["Quantity"])) == 1 and position["Instrument"] in drill.CONTRACTS)
-        for role, name in (("stop", "Stop loss"), ("target", "Profit target")):
-            order = one(o for o in view["nonterm"] if o["ID"] == st["legs"][role])
-            need(order["Name"] == name and order["State"] == "Working" and order["Filled"] == "0"
-                 and drill.terms(order, role, st["entry"], int(side), actions))
+        read(path)
+        view, _ = drill.parse_tf(path, strict=True)
+        # A later closure flag applies only after the handoff, never at READY.
+        need(view and bracket.check_trade(env, dict(st, bracket_closed=False), view,
+                                          *bracket.check_history(root, view, st)) == "BRACKET INTACT")
+        if number(env["CASH_ONLY"]) >= 0:
+            need(number(env["PRE_CASH"]) - number(view["cash"]) == number(env["CASH_ONLY"]))
         return
     raise ValueError()
 
 
-def restart(root, rid, logs, begin):
+def restart(root, rid, logs, begin, zero, finish):
     consent = only(root, "owner_restart_consent.ok")
     need(not consent.is_symlink() and consent.is_file())
     when = datetime.strptime(read(consent).strip(), "consented_ct=%Y-%m-%d %H:%M:%S")
@@ -65,11 +61,16 @@
              and snapshot["runner_stop_flag"] == "True")
     need(re.fullmatch(HEX, before["dll_sha256"].lower()) and
          before["dll_sha256"] == after["dll_sha256"] == read(root / "d2_dll_before.sha256").strip())
-    need(datetime.fromisoformat(before["ninjatrader_started_ct"]) < datetime.fromisoformat(after["ninjatrader_started_ct"]))
-    need("INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off" in read(root / "d2_row.txt").splitlines())
+    probes = sorted(root.glob("d2_probe_*.txt"))
+    need(1 <= len(probes) <= 8 and probes == [root / f"d2_probe_{i}.txt" for i in range(1, len(probes)+1)])
+    need([fields(p)["ninjatrader_running"] for p in probes] == ["1"] * (len(probes)-1) + ["0"])
+    need(datetime.fromisoformat(before["ninjatrader_started_ct"]) < begin <= zero
+         < datetime.fromisoformat(after["ninjatrader_started_ct"]) <= finish)
+    need(read(root / "d2_row.txt").splitlines() == [session.INSPECTION, "[exit 0]"])
     stage(root / "d2_stopped.check", "stopped", rid)
     offline, down = state(only(root, "sr_d2_down_*.txt"))
-    need(down == logs and offline["hb2.run"] == rid)
+    need(down == logs and offline["hb2.run"] == rid and offline["files.manual"] == "0")
+    need(zero <= local(offline["nowUtc"]) < local(offline["nowUtc2"]) <= finish)
     for k in (*drill.FLAGS, "dispatchUtc", "lastCompletedAuditUtc"):
         need(offline["hb1." + k] == offline["hb2." + k])
     return offline
@@ -78,12 +79,14 @@
 def post_trade(root, env, st, pre, view, api):
     raw = only(root, "reconcile_POST.*")
     out = receipt(raw, "RECONCILED")
-    need("fee_check_ok=True" in out and out[-1] == "[exit 0]")
+    need(len(out) == 6 and out[1] == "fee_check_ok=True" and out[-2:] == ["RESULT: RECONCILED", "[exit 0]"])
     hist = data(root / "history.json")
     replacement = data(root / "replacement.json")
     need(hist == baseline.extract(raw, "HISTORY_JSON: ") and
          replacement == baseline.extract(raw, "REPLACEMENT_JSON: "))
-    baseline.verify_record(root, root / "installed.state")
+    need(hist["manual_ids"] == pre["manual_ids"] and hist["lastEod"] == replacement["lastEod"] == env["DAY"])
+    for key in ("start", "floor"):
+        need(number(hist[key]) == number(replacement[key]) == number(pre[key]))
     need(replacement["recoveryRequired"] == "0" and replacement["status"] == "" and
          replacement["pendingDate"] == replacement["pendingSignal"] == "")
     previous, _ = archive(pre, api)
@@ -104,7 +107,7 @@
     new = set(orders) - set(previous)
     legs = st["legs"]
     need(len({entry.order, legs["stop"], legs["target"]}) == 3)
-    need(new == {entry.order, legs["stop"], legs["target"], close.order})
+    need(new == {entry.order, legs["stop"], legs["target"]} and close.order in (legs["stop"], legs["target"]))
     need(orders[entry.order].type == 1 and not any(orders[k].name.startswith("FPX") for k in new))
     for k in new:
         o = orders[k]
@@ -114,16 +117,18 @@
         need(leg.oco == entry.id and leg.name == name)
         need((leg.type, leg.stop, leg.limit) == ((4, entry.price - side * 10, 0) if k == "stop"
                                                 else (0, 0, entry.price + side * 20)))
-    if close.order not in legs.values():
-        h = baseline.handoff(root)
-        need(h["order_id"] == close.order and h["execution_id"] == close.id and orders[close.order].type == 1)
-        need(datetime.fromisoformat(h["authorized_ct"]) <= ticks(close.ticks))
-    else:
-        need(close.name == orders[close.order].name)
-        if close.order == legs["target"]:
-            need(side * (close.price - orders[close.order].limit) >= 0)
+    need(close.name == orders[close.order].name and orders[entry.order].name == entry.name)
+    need(orders[close.order].average == close.price and orders[entry.order].average == entry.price)
+    if close.order == legs["target"]:
+        need(side * (close.price - orders[close.order].limit) >= 0)
     if st.get("exit"):
-        need(st["exit"]["id"] == close.id and st["exit"]["order_id"] == close.order)
+        need((st["exit"]["id"], st["exit"]["order_id"], st["exit"]["name"]) == (close.id, close.order, close.name))
+        need(drill.tab_time(st["exit"]["time"]) == ticks(close.ticks).replace(microsecond=0))
+    need(bracket.check_trade(env, st, view, *bracket.check_history(root, view, st)) == "BRACKET CLOSED")
+    for x in fresh:
+        row = one(r for r in view["execs"] if r["ID"] == x.id)
+        need(drill.tab_time(row["Time"]) == ticks(x.ticks).replace(microsecond=0)
+             and drill.num(row["Price"]) == x.price and row["Order ID"] == x.order)
     gross = side * 2 * (number(close.price) - number(entry.price))
     rt, debit = number(env["VERIFIED_RT"]), number(env["CASH_ONLY"])
     final = number(pre["cash"]) + gross - rt
@@ -136,7 +141,92 @@
         v = (final - number(pre["start"]) if k == "confirmedProfit" else
              number(round(float(number(pre[k])) + float(gross) - 2.0, 2)))
         need(number(hist[k]) == v == number(replacement[k]))
-    return entry, close, hist
+    amounts = dict(pre_cash=number(pre["cash"]), gross=gross, final_cash=final, charges=rt,
+                   new_confirmedProfit=number(hist["confirmedProfit"]), new_modelProfit=number(hist["modelProfit"]),
+                   new_dayPnl=number(hist["dayPnl"]))
+    arithmetic = " | ".join(["drill arithmetic: kind " + st["kind"], *(f"{k} {v:.2f}" for k, v in amounts.items())])
+    need(out[0] == arithmetic)
+    return entry, close, hist, arithmetic
+
+
+def watch(root, st, env, end):
+    kind, rid = st["kind"], st["run"]
+    verdict = f"VERDICT {kind.lower()}_check: PASS | run {rid}"
+    need(st["phase"] == "POST_FAULT" and st["enable"] == "ok" and st.get("run_seen") in (None, rid))
+    need(st["check_rc"] == 0 and st["check_verdict"] == verdict)
+    need(all(st[k] is True for k in ("start_ok", "baseline_ok", "recon_ok", "check_ok", "fault_valid", "post_tf_ok")))
+    descriptions = {
+        "D1_FLAT": verdict, "D2_FLAT_BRACKET": verdict,
+        "D1_OPEN_HELD": "acknowledged; session watches read-only for bracket exit and verifies flatness "
+                        "and no working orders before switch-off",
+        "D1_OPEN_UNHELD": f"verified past {env['EXIT_LATEST']} with zero FPX and intact bracket; "
+                          "establish exclusive control and verify switch before read-only bracket watch",
+        "D2_OPEN_PROTECTED": ("manual switch installed (instance stopped), 1 micro open with intact bracket; "
+                              "session verifies exclusive control and watches read-only for bracket exit" if st["hold"]
+                              else "1 micro open with intact bracket after NinjaTrader restart; "
+                              "session verifies exclusive control and switch before read-only bracket watch"),
+    }
+    need(st["end"] == end + ": " + descriptions[end] and st["flat_done"] is ("OPEN" not in end))
+    # decide() records the END, then act() records it once more before exit.
+    lines = read(root / "watch.log").splitlines()
+    endings = [s for s in lines if re.match(r"^\d\d:\d\d:\d\d END ", s)]
+    need(len(endings) == 2 and lines[-2:] == endings)
+    need(all(re.fullmatch(r"\d\d:\d\d:\d\d END " + re.escape(st["end"]), s) for s in endings))
+    ended = drill.at(env, lines[-1][:8])
+    need(ended >= drill.at(env, st["fault_ended"]).replace(microsecond=0))
+    need(read(root / "workspace_saved.ok") == "preserved_ct=" + env["EVENING"] + "\n")
+    need(read(root / "owner_recovery.ok") == "supervised_ct=" + env["EVENING"] + "\n")
+    return ended
+
+
+def paired_reads(root, env, st, check_file, finish, ended):
+    """Bind the last successful check to the account read used for the watch decision."""
+    checked = drill.at(env, st["check_at"])
+    started = drill.at(env, st["tf_started"])
+    # For automatic HOLD, the watch pairs the reads when it requests control.
+    # The acknowledgment and END can come considerably later.
+    decision = drill.at(env, st["hold"]["asked"]) if st["hold"] else ended
+    second = timedelta(seconds=1)
+    need(decision < ended + second)
+    for at in (checked, started):
+        need(finish <= at < decision + second and decision - at <= timedelta(seconds=90))
+    check, _ = state(check_file)
+    need(check["files.manual"] == "0" and check["rec.pendingSignal"] == st["entry"]["name"])
+    need(finish <= local(check["nowUtc"]) <= local(check["nowUtc2"]) - timedelta(seconds=7))
+    need(local(check["nowUtc2"]) <= checked + timedelta(seconds=2))
+    if st["kind"] == "D1" and not st["flat_done"]:
+        need(started >= drill.at(env, env["EXIT_LATEST"]))
+    # The watch samples the seconds clock and then names the file with a second clock call.
+    path = one(p for t in (started, started + second) for p in root.glob(f"tf_{t:%H%M%S}_*.txt"))
+    read(path)
+    view, _ = drill.parse_tf(path, strict=True)
+    need(view)
+    trade = dict(st, bracket_closed=False)
+    verdict = bracket.check_trade(env, trade, view, *bracket.check_history(root, view, trade))
+    if st["flat_done"]:
+        need(verdict == "BRACKET CLOSED")
+        need(any(x["ID"] == st["exit"]["id"] for x in view["execs"]))
+    else:
+        need(verdict == "BRACKET INTACT")
+        if number(env["CASH_ONLY"]) >= 0:
+            need(number(env["PRE_CASH"]) - number(view["cash"]) == number(env["CASH_ONLY"]))
+
+
+def post_checks(root, summary, report, post, st, end, arithmetic, after):
+    kind, rid = st["kind"], st["run"]
+    hold = (st["hold"] or {}).get("code", "-")
+    need(read(root / "post_done") == "")
+    need(read(only(root, "post_inspect_*.txt")).splitlines() == [session.INSPECTION, "[exit 0]"])
+    need(report == [arithmetic, "RESULT: RECONCILED"])
+    when = datetime.strptime(summary[0], f"drill post checks ({kind}) %Y-%m-%d %H:%M:%S CT, run {rid}, watch end: {end}, hold: {hold}")
+    need(after <= local(post["nowUtc"]) and local(post["nowUtc2"]).replace(microsecond=0) <= when)
+    account = one(s for s in read(only(root, "post_tf_*.txt")).splitlines() if s.startswith("SUMMARY:"))
+    switch = ["manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"]
+    release = post["log.count"] + ":" + post["log.sha256"]
+    need(summary[1:] == ["row off: INSPECTION OK", "stopped check passed", "ALL RUNS STOPPED",
+                         *(switch if "OPEN" in end else []), "account: " + account, "POST reconciliation: RECONCILED",
+                         arithmetic, "A10 release argument (log lines:digest): " + release, "RESULT: ALL CHECKS PASSED"])
+    return when
 
 
 def recovery(root, identity):
@@ -144,32 +234,34 @@
     st = data(root / "state.json")
     rid, kind = st["run"], env["DRILL_KIND"]
     need((env["BUILD"], env["MVID"]) == identity)
-    need(st["kind"] == kind and st["start_ok"] and st["baseline_ok"] and st["recon_ok"])
+    need(st["kind"] == kind)
     end = st["end"].split(":")[0]
     need(end in {"D1": ("D1_FLAT", "D1_OPEN_HELD", "D1_OPEN_UNHELD"),
                  "D2": ("D2_FLAT_BRACKET", "D2_OPEN_PROTECTED")}[kind])
     # Only the read-only gate branch. It binds outcome, acknowledged handoff, fault and markers.
-    baseline.main(root, "gate", [])
+    baseline.gate(root)
+    ended = watch(root, st, env, end)
     begin, down, finish = evidence.fault_times(root, env, st)
     need(datetime.fromisoformat(st["down"]) == down)
     working_pair(root, env, st, begin)
-    summary, final, logs, view, _ = stopped(root, "post", rid, drill)
-    need(f"({kind})" in summary[0] and f"watch end: {end}," in summary[0] and "POST reconciliation: RECONCILED" in summary)
-    _, early = accepted(root, "clean_restart", rid, drill)
-    _, check = accepted(root, kind.lower() + "_check", rid, drill)
+    summary, final, logs, view, report = stopped(root, "post", rid, drill)
+    post, _ = state(final)
+    start_file, early = accepted(root, "clean_restart", rid, drill)
+    check_file, check = accepted(root, kind.lower() + "_check", rid, drill)
     need(logs[:len(check)] == check and check[:len(early)] == early and early[:len(prior)] == prior)
     expected = banner(*identity)
     setup, start = segment(early, rid, expected, False)
-    startup(start, identity[0], True)
+    diagnostic(start_file, rid, startup(start, identity[0], True))
+    need(rid != env["PREV_RUN"] and start[0][:10] == env["EVENING"])
+    paired_reads(root, env, st, check_file, finish, ended)
     need(one(s for s in setup if grammar.g_dr(s)).endswith(f"at {env['DRILL']} Chicago, DrillOnly=True"))
     _, rows = segment(logs, rid, expected, True)
     need(observations.no_requests(rows))
-    if "OPEN" in end:
-        need("files.manual=1" in read(final).splitlines())
+
     cfg = dict(START_BALANCE=env["START_BALANCE"], MAX_MICROS="1", VERIFIED=env["VERIFIED_RT"],
                DEBIT=env["CASH_ONLY"], COST="2")
     api = evaluator(cfg, env["DAY"], {})
-    entry, close, hist = post_trade(root, env, st, pre, view, api)
+    entry, close, hist, arithmetic = post_trade(root, env, st, pre, view, api)
     need(ticks(entry.ticks) < begin <= down <= ticks(close.ticks))
     need(grammar.g_st(rows[-1]).groups()[:4] == ("True", entry.name, "True", "True"))
     if kind == "D1":
@@ -194,7 +286,18 @@
             raise ValueError()
     else:
         need(not any(grammar.low(s).startswith(("hold:", "additionalsafetyfault:")) for s in rows))
-        off = restart(root, rid, logs, begin)
-        now, _ = state(final)
-        need(all(now[k] == v for k, v in off.items() if k.startswith(("rec.", "hb2.", "log.sha256"))))
-    return kind, rid, hist, "OPEN" in end
+        off = restart(root, rid, logs, begin, down, finish)
+        need(all(post[k] == v for k, v in off.items() if k.startswith(("rec.", "hb2.", "log.sha256"))))
+    manual = "OPEN" in end
+    handed = False
+    if manual:
+        handed = protected_wait(root, env, st, finish, ended, post, logs, entry, close)
+    else:
+        for name in ("hold.request", "handoff.json", "bracket"):
+            absent(root / name)
+        need(not list(root.glob("hold_*.txt")) and not list(root.glob("sr_*.txt.handoff_ack.txt")))
+    summary_time = post_checks(root, summary, report, post, st, end, arithmetic, max(ended, ticks(close.ticks)))
+    installed = installation(root, st, post, summary_time, manual)
+    removed = row_receipts(root, kind.lower(), rid, hist, max(ended, ticks(close.ticks)), post=post, installed=installed)
+    restoration(root, env, removed)
+    return kind, rid, hist, handed
````

### `checks/regressions.py`

````diff
--- /dev/null
+++ b/checks/regressions.py
@@ -0,0 +1,381 @@
+"""Run identical synthetic evidence against either implementation, never the deployed evidence."""
+from contextlib import redirect_stderr, redirect_stdout
+import io
+from pathlib import Path
+import sys
+import tempfile
+import unittest
+from unittest.mock import patch
+
+HERE = Path(__file__).resolve().parent
+TARGET = Path(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) == 2 else HERE.parent
+sys.path.insert(0, str(TARGET / "checks"))
+import review
+import kits
+from ordinary import ordinary, settings
+from receipts import calibration
+from recovery import recovery
+
+# The same new fixture builders feed both implementations.
+sys.path[:0] = [str(HERE), str(kits.BOT)]
+from cal_fe.evidence import Stop
+from cases import fixture
+from drill_samples import CURRENT, MONDAY, drill_run, ordinary_monday
+from samples import CONFIG, ID, RID, b8, fx, put
+
+
+def alter(path, old, new):
+    text = kits.read(path)
+    assert old in text
+    put(path, text.replace(old, new))
+
+
+class Archives(unittest.TestCase):
+    def setUp(self):
+        temp = tempfile.TemporaryDirectory(dir=HERE)
+        self.addCleanup(temp.cleanup)
+        self.root = Path(temp.name)
+        self.f = fx.Fixture(self.root)
+        self.addCleanup(self.f.conn.close)
+        self.ord, self.d1, self.d2 = [self.root / k for k in ("run_20261220_one", "run_D1_20261221", "run_D2_20261221")]
+        for path in (self.ord, self.d1, self.d2):
+            path.mkdir()
+        self.b8 = b8(self.root)
+
+    def drill(self, route="open", kind="D1"):
+        folder = self.d1 if kind == "D1" else self.d2
+        drill_run(folder, self.f, kind, route, monday=True)
+        return folder
+
+    def chain(self, first="open", second="open"):
+        prior = ordinary_monday(self.ord, self.f)
+        post = drill_run(self.d1, self.f, "D1", first, monday=True, prior=prior)
+        drill_run(self.d2, self.f, "D2", second, monday=True, prior=post)
+
+    def collect(self, *drills, ordinary_run=False):
+        argv = ["--install", "i", "--flat", "f"]
+        if ordinary_run:
+            argv += ["--ordinary", str(self.ord), MONDAY]
+        for path in drills:
+            argv += ["--drill", str(path)]
+        args = review.arguments(argv)
+        # Pass the same data even to the old collector, which discarded the cost.
+        args.b8 = self.b8
+        with patch("receipts.installed", return_value=(CURRENT, "1217")), patch("receipts.rehearsal",return_value=RID):
+            return review.collect(args)
+
+
+    def calibration(self):
+        folder = self.root / "cal"
+        folder.mkdir()
+        fixture(folder, self.f)
+        for path in folder.iterdir():
+            put(path, kits.read(path).replace(RID, "c"*32).replace("v43", "v44"))
+        return folder
+
+    def combined(self, folder):
+        argv = ["--install", "i", "--flat", str(folder), "--cal", str(folder),
+                "--ordinary", str(self.ord), MONDAY, "--drill", str(self.d2), "--drill", str(self.d1)]
+        args = review.arguments(argv)
+        args.b8 = self.b8
+        with patch("receipts.installed", return_value=(CURRENT, "1216")):
+            return review.collect(args)
+
+
+class Regression(Archives):
+    def test_r1_acknowledgment_race_preserves_recovery(self):
+        self.drill("early")
+        result = self.collect(self.d1)
+        self.assertEqual((result["D1"], result["HAND"]), (review.OK, review.NO))
+
+    def test_r1_equal_authorization_time(self):
+        self.assertFalse(recovery(self.drill("equal"), CURRENT)[-1])
+
+    def test_r1_no_independent_intact_view(self):
+        self.assertFalse(recovery(self.drill("first_closed", "D2"), CURRENT)[-1])
+
+    def test_r1_post_claims_intact_after_database_exit(self):
+        root = self.drill("equal")
+        for path in (root / "bracket").glob("*_1.*"):
+            path.rename(path.with_name(path.name.replace("_1.", "_2.")))
+        for ext in ("txt", "verdict"):
+            put(root / f"bracket/state_1.{ext}", kits.read(root / f"bracket/state_2.{ext}"))
+        put(root / "bracket/view_1.txt", kits.read(root / "tf_183150_456.txt"))
+        with self.assertRaises(ValueError):
+            recovery(root, CURRENT)
+
+    def test_r2_d2_cannot_be_first(self):
+        self.drill("flat", "D2")
+        self.assertEqual(self.collect(self.d2)["D2"], review.BAD)
+
+    def test_r2_extra_decision_without_request(self):
+        self.chain("flat")
+        put(self.d2 / "owner_extra_hold.decision.txt", "2026-12-16 Pre-authorize one more\n")
+        self.assertEqual(self.collect(self.d1, self.d2)["D2"], review.BAD)
+
+    def test_r2_reject_changed_pre_roll_floor(self):
+        self.chain()
+        path = self.d2 / "pre_first.json"
+        put(path, dict(kits.data(path), floor=-1992))
+        # The first PRE and the settings agree with one another but disagree with D1.
+        for name in ("pre_baseline.json", "history.before.json"):
+            put(self.d2 / name, kits.data(path))
+        alter(self.d2 / "drill.env", "PRE_FLOOR=-1991", "PRE_FLOOR=-1992")
+        self.assertEqual(self.collect(self.d1, self.d2)["D2"], review.BAD)
+
+    def test_r2_defer_d2_veto(self):
+        self.chain()
+        put(self.d1 / "bracket/defer_d2", "DEFER D2\n")
+        result = self.collect(self.d2, self.d1)
+        self.assertEqual((result["D1"],result["D2"]), (review.OK,review.BAD))
+
+    def test_r2_late_completion(self):
+        self.chain()
+        for path in (self.d1 / "d1_complete.json", self.d2 / "d2_start.json"):
+            alter(path, "19:05:00", "19:15:00")
+        alter(self.d2 / "d2_start.json", "19:08:00", "19:15:01")
+        self.assertEqual(self.collect(self.d1,self.d2)["D2"], review.BAD)
+
+    def test_r2_no_restore_after_abort(self):
+        root = self.drill()
+        put(root / "charts.failed", "")
+        with self.assertRaises(ValueError):
+            recovery(root, CURRENT)
+
+    def test_r2_unmatched_calibration(self):
+        folder = self.calibration()
+        self.chain()
+        alter(kits.only(folder,"*_reconcile_CAL_*.txt"), "checks: 172", "checks: 174")
+        self.assertEqual(self.combined(folder)["G3"], review.BAD)
+
+    def test_r2_changed_daily_balance_before_rollover(self):
+        self.chain()
+        for name in ("history.before.json", "pre_first.json"):
+            path = self.d1 / name
+            put(path, dict(kits.data(path), dayPnl=1))
+        result = self.collect(self.d1, self.d2, ordinary_run=True)
+        for key in ("O", "D1", "D2", "HAND", "G3"):
+            self.assertEqual(result[key], review.BAD)
+
+    def test_r2_unvalidated_predecessor(self):
+        logs, snap = ordinary_monday(self.ord, self.f)
+        old = logs[4]
+        logs[4] = old.replace("validated=True", "validated=False")
+        self.assertNotEqual(logs[4], old)
+        alter(self.ord / "startup.state", old, logs[4])
+        with self.assertRaises(ValueError):
+            ordinary(self.ord, MONDAY, CURRENT, logs, snap)
+
+    def test_r2_p3_diagnostic_adverse(self):
+        logs, snap = ordinary_monday(self.ord, self.f)
+        # P3 also searches for adverse service text outside a primary HOLD.
+        extra = "2026-12-20 17:04:01.000 audit: order or price connection unavailable"
+        logs.insert(-1, extra)
+        path = self.ord / "startup.state"
+        for key in ("log.sent", "log.count"):
+            alter(path, key+"=12", key+"=13")
+        put(path, kits.read(path)+"log: "+extra+"\n")
+        with self.assertRaises(ValueError):
+            ordinary(self.ord, MONDAY, CURRENT, logs, snap)
+
+    def test_r3_positive_reported_rt(self):
+        cfg = dict(CONFIG, VERIFIED="0", DEBIT="-1")
+        for name in ("settings", "disabled"):
+            put(self.ord / (name+".json"), cfg)
+        with self.assertRaises(ValueError):
+            settings(self.ord)
+
+    def test_r3_zero_calibration_rt(self):
+        self.f.cash += 1
+        prev = fixture(self.root, self.f)
+        path = self.root / "state.json"
+        put(path, dict(kits.data(path),entry_cash=50565.08,cash_series=[["18:40:00", self.f.cash]]))
+        with self.assertRaises(ValueError):
+            calibration(self.root, self.root, ID, prev)
+
+    def test_r3_internal_ordinary_cost(self):
+        prior = ordinary_monday(self.ord, self.f)
+        cfg = dict(CONFIG, COST="1.99")
+        for name in ("settings", "disabled"):
+            put(self.ord / (name+".json"), cfg)
+        path = self.ord / "attempt.json"
+        put(path, dict(kits.data(path), config=cfg))
+        with self.assertRaises(ValueError):
+            ordinary(self.ord, MONDAY, CURRENT, *prior)
+
+    def test_r3_signed_cost(self):
+        self.chain()
+        b8(self.root, cost="1.99")
+        result = self.collect(self.d1, self.d2, ordinary_run=True)
+        for key in ("O", "B4", "D1", "D2", "HAND", "G3"):
+            self.assertEqual(result[key], review.BAD)
+
+    def test_r3_signed_rt_without_ordinary(self):
+        self.drill("flat")
+        b8(self.root, rt="1.01")
+        self.assertEqual(self.collect(self.d1)["D1"], review.BAD)
+
+    def test_r3_no_signed_b8(self):
+        self.drill("flat")
+        self.b8 = None
+        self.assertEqual(self.collect(self.d1)["D1"], review.BAD)
+
+    def test_r3_ambiguous_b8(self):
+        self.drill("flat")
+        put(self.b8, "RESULT: NOT VERIFIED: incomplete\n"+kits.read(self.b8))
+        self.assertEqual(self.collect(self.d1)["B4"], review.BAD)
+
+    def test_r4_cal_wrong_current_end(self):
+        prev = fixture(self.root, self.f)
+        path = self.root / "state.json"
+        put(path,dict(kits.data(path), end="NORMAL: VERDICT cal_done: PASS | run " + "e"*32))
+        with self.assertRaises(Stop):
+            calibration(self.root, self.root, ID, prev)
+
+    def test_r4_exit_zero(self):
+        out = io.StringIO()
+        with patch("review.collect",return_value=review.verdicts(set(review.ITEMS),set())), redirect_stdout(out):
+            self.assertEqual(review.main([]), 0)
+        self.assertIn("EXIT 0 REQUIRES MANUAL REVIEW  NO AUTHORIZATION", out.getvalue().splitlines()[-1])
+
+    def test_documents_session_and_receipts(self):
+        for name in ("READINESS.md", "RUN.md"):
+            text = kits.read(TARGET / name)
+            self.assertIn("verified session-off inspection", text)
+            self.assertIn("session completes the drills", text)
+        checklist = kits.read(TARGET / "READINESS.md")
+        for receipt in ("startup.state", "BRACKET CLOSED", "hold.request", "handoff_ack",
+                        "owner_extra_hold.decision.txt", "record_install/", "release.private",
+                        "charts.restored", "d1_complete.json", "d2_start.json", "19:15"):
+            self.assertIn(receipt, checklist)
+
+
+def mutation(scope, pattern, old=None, new=None):
+    def test(self):
+        if scope == "ordinary":
+            args = ordinary_monday(self.ord, self.f)
+            folder = self.ord
+        elif scope == "chain":
+            self.chain()
+            folder = self.root
+        else:
+            folder = self.drill(kind=scope)
+        path = kits.only(folder, pattern)
+        if old is None:
+            path.unlink()
+        else:
+            alter(path, old, new)
+        if scope == "chain":
+            self.assertEqual(self.collect(self.d2, self.d1)["D2"], review.BAD)
+        else:
+            with self.assertRaises((ValueError, OSError, KeyError, Stop)):
+                if scope == "ordinary":
+                    ordinary(folder, MONDAY, CURRENT, *args)
+                else:
+                    recovery(folder, CURRENT)
+    return test
+
+
+# Each independent mutation has its own test and before/after result.
+for label, spec in {
+    "r2_missing_startup": ("ordinary", "startup.state"),
+    "r2_startup_prefix_collision": ("ordinary", "startup.state", fx.RID, fx.RID[:-1]+"b"),
+    "r2_unknown_p3": ("ordinary", "startup.state", "log.sent=12", "log.sent=11"),
+    "r2_changed_sunday_plan": ("ordinary", "expected_replacement.json", '"b8_cost_per_micro": "2"', '"b8_cost_per_micro": "3"'),
+    "r2_off_history_run": ("ordinary", "ord_one_off_history.json", fx.RID, "f"*32),
+    "r2_changed_remove_history": ("ordinary", "ord_one_remove_history.json", "26435.25", "26435.50"),
+    "r2_archive_missing": ("ordinary", "*midday/history.before.json"),
+    "r2_ack_absent": ("D1", "sr_*.handoff_ack.txt"),
+    "r2_ack_different_run": ("D1", "sr_*.handoff_ack.txt", RID, RID[:-1]+"a"),
+    "r2_reservation": ("D1", "hold.request"),
+    "r2_dispatch_failed": ("D2", "hold_*.txt", "completed", "failed"),
+    "r2_authority_too_early": ("D1", "handoff.json", "18:45:52", "18:45:30"),
+    "r2_stopped_control": ("D2", "bracket/state_1.verdict", "PASS", "FAIL"),
+    "r2_missing_view": ("D1", "bracket/view_1.txt"),
+    "r2_open_last_view": ("D2", "bracket/view_2.txt"),
+    "r2_bracket_altered_leg": ("D1", "bracket/view_1.txt", "910001", "910003"),
+    "r2_wrong_closing_execution": ("D1", "bracket/view_2.txt", "910002_1", "910002_5"),
+    "r2_missing_release": ("D1", "release.private"),
+    "r2_release_unlocked": ("D2", "release.private", "lock kept: True", "lock kept: False"),
+    "r2_off_verdict": ("D2", "d2_off_result.txt", "OK: d2", "OK: d1"),
+    "r2_remove_inventory": ("D1", "d1_remove_check.txt", "rows 270", "rows 271"),
+    "r2_missing_restore": ("D1", "charts.restored"),
+    "r2_d2_restarted_process": ("D2", "charts_after.txt", "20:03:03", "20:03:04"),
+    "r2_remove_switch_still_present": ("D1", "d1_remove_state.txt", "files.manual=0", "files.manual=1"),
+    "r2_missing_zero_probe": ("D2", "d2_probe_1.txt"),
+    "r2_missing_hold_approval": ("chain", "run_D2*/owner_extra_hold.ok"),
+    "r2_timer_receipt": ("D2", "timers.before"),
+    "r2_install_result": ("D1", "record_install/result.txt", "VERIFIED", "UNCONFIRMED"),
+    "r2_missing_preinstall": ("D2", "record_install/before.txt"),
+    "r2_readback_digest": ("D1", "record_install/readback.state", "B"*64, "C"*64),
+    "r2_install_run": ("D1", "record_install/before.txt", RID, "f"*32),
+    "r2_install_log": ("D1", "record_install/before.txt", "log.sha256=", "wrong.sha256="),
+    "r2_stale_installed_state": ("D1", "installed.state", RID, "f"*32),
+    "r2_d1_completion": ("chain", "run_D1*/d1_complete.json"),
+    "r2_d1_verdict": ("chain", "run_D1*/d1_complete.json", "PASS", "FAIL"),
+    "r2_deferred": ("chain", "run_D2*/d2_start.json"),
+    "r2_late_start": ("chain", "run_D2*/d2_start.json", "19:08:00", "19:15:00"),
+    "r2_d2_start_binding": ("chain", "run_D2*/d2_start.json", RID, "e"*32),
+    "r2_extra_decision": ("chain", "run_D2*/owner_extra_hold.decision.txt"),
+    "r2_extra_hold_request": ("chain", "run_D2*/owner_extra_hold.ok", "Z", ".000Z"),
+    "r4_missing_sent": ("ordinary", "*morning/sent"),
+    "r4_late_morning": ("ordinary", "*morning/sent", "08:31:30", "08:37:00"),
+    "r4_stale_slot": ("ordinary", "*night/evidence.json", "08:35:", "08:34:"),
+    "r4_stale_watch_end": ("D1", "watch.log", "D1_OPEN_HELD", "D1_OPEN_HANDOFF"),
+    "r4_failed_verdict": ("D1", "state.json", "d1_check: PASS", "d1_check: FAIL"),
+    "r4_stale_check": ("D1", "state.json", "18:45:10", "18:41:10"),
+    "r4_missing_paired_view": ("D2", "tf_200330_*.txt"),
+    "r4_wrong_paired_view": ("D1", "tf_184512_*.txt", "910001", "910003"),
+    "r4_no_post_done": ("D2", "post_done"),
+    "r4_conflicting_post_run": ("D1", "post_summary.txt", "CT, run ", "CT, run "+"f"*32+", prior run "),
+    "r4_extra_fee_verdict": ("D1", "reconcile_POST.*", "fee_check_ok=True", "fee_check_ok=False\nfee_check_ok=True"),
+    "r4_conflicting_exit": ("D2", "reconcile_POST.*", "[exit 0]", "[exit 9]\n[exit 0]"),
+    "r4_stale_a10": ("D1", "post_summary.txt", "digest): ", "digest): 77"),
+}.items():
+    setattr(Regression, "test_"+label, mutation(*spec))
+
+
+class Controls(Archives):
+    def test_combined_zero_trade_day(self):
+        folder = self.calibration()
+        self.chain()
+        result = self.combined(folder)
+        self.assertEqual([k for k, v in result.items() if v == review.BAD], [])
+        for key in ("C", "F", "O", "D1", "D2", "HAND", "G3"):
+            self.assertEqual(result[key], review.OK)
+        self.assertEqual(result["ONE"], review.NO)
+        self.assertEqual(result["B4"], review.MAN)
+
+    def test_wrong_post_run(self):
+        root = self.drill()
+        alter(root / "post_summary.txt", "run "+RID, "run "+RID+"a")
+        with self.assertRaises(ValueError):
+            recovery(root, CURRENT)
+
+    def test_monday(self):
+        self.chain()
+        result = self.collect(self.d2, self.d1, ordinary_run=True)
+        for key in ("O", "D1", "D2", "HAND"):
+            self.assertEqual(result[key], review.OK)
+
+    def test_d2_only_handoff(self):
+        self.chain("flat", "open")
+        result = self.collect(self.d1, self.d2, ordinary_run=True)
+        self.assertEqual((result["D1"], result["D2"], result["HAND"]), (review.OK, review.OK, review.OK))
+
+
+def suite():
+    tests = unittest.defaultTestLoader.loadTestsFromTestCase(Regression)
+    tests.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
+    return tests
+
+
+if __name__ == "__main__":
+    result = unittest.TestResult()
+    with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
+        suite().run(result)
+    for status, issues in (("ERROR", result.errors), ("FAIL", result.failures)):
+        for test, _ in issues:
+            print(status, test._testMethodName)
+    print("regressions and controls", result.testsRun, "failures", len(result.failures), "errors", len(result.errors))
+    sys.exit(0 if result.wasSuccessful() else 1)
````

### `checks/review.py`

````diff
--- a/checks/review.py
+++ b/checks/review.py
@@ -57,7 +57,7 @@
 
 def arguments(argv):
     p = Parser(add_help=False, allow_abbrev=False)
-    for key in ("install", "flat", "cal", "cal-install", "cal-flat"):
+    for key in ("install", "flat", "cal", "cal-install", "cal-flat", "b8"):
         p.add_argument("--" + key, type=Path)
     p.add_argument("--ordinary", nargs=2, action="append", default=[])
     p.add_argument("--drill", type=Path, action="append", default=[])
@@ -65,10 +65,11 @@
 
 
 def collect(args, inspect=None):
-    from kits import need, number
+    from kits import data, need, number, only, read, sunday
     from ordinary import ordinary
-    from receipts import calibration, installed, rehearsal
+    from receipts import calibration, installed, rehearsal, signed_fees
     from recovery import before, recovery
+    from completion import admission
 
     failed, seen, flags = set(), set(), set()
     # A rejected folder cannot be cleared by another passing attempt.
@@ -85,7 +86,11 @@
                           "check_trade": "trade", "demonstrations": "callbacks", "segment": "run",
                           "startup": "startup", "before": "PRE", "complete_history": "history",
                           "evaluate_drill": "drill", "fault_times": "timing", "working_pair": "bracket",
-                          "restart": "restart", "post_trade": "POST", "stopped": "stop"}
+                          "restart": "restart", "post_trade": "POST", "stopped": "stop",
+                          "signed_fees": "fees", "saved_start": "startup", "diagnostic": "P3",
+                          "row_receipts": "rows", "admission": "admission", "watch": "watch",
+                          "protected_wait": "bracket", "paired_reads": "watch", "control": "HOLD", "installation": "record",
+                          "restoration": "restore", "post_checks": "POST"}
                 trace, hint = exc.__traceback__, "inputs"
                 while trace:
                     hint = labels.get(trace.tb_frame.f_code.co_name, hint)
@@ -123,7 +128,7 @@
     # Recover ordinary history from the earliest drill PRE, before fault injection.
     sources = []
     for root in args.drill:
-        snap = check("D1 D2 L08 R4 G3", before, root)
+        snap = check("D1 D2 HAND L08 R4 G3", before, root)
         if snap:
             env, before_db, history = snap
             sources.append(((env["EVENING"], env["DRILL"]), root, env, before_db, history))
@@ -135,6 +140,18 @@
                        sources[0][4] if sources else [], sources[0][3] if sources else {})
         if result:
             run, fees, observed = result
+            if through == sunday.DAY and sources and sources[0][0][0] == sunday.DAY:
+                def original_history():
+                    # Rollover resets dayPnl and can hide a substituted predecessor.
+                    archive = Path(path) / (sunday.DAY + "_midday") / "history.before.json"
+                    need(data(archive) == data(sources[0][1] / "history.before.json"))
+                check("O D1 D2 HAND L08 G3", original_history)
+            if through == sunday.DAY and args.cal:
+                def calibration_link():
+                    plan = data(Path(path) / "expected_replacement.json")
+                    need(plan["run"] == data(args.cal / "state.json")["run"])
+                    need(read(Path(path) / "cal_reconcile.txt") == read(only(args.cal, "*_reconcile_CAL_*.txt")))
+                check("C O B4 G3", calibration_link)
             if run in runs:
                 failed.update(("O", "B7"))
             runs.add(run)
@@ -143,41 +160,42 @@
             seen.update(("O", "B7"))
     seen.update(coverage(flags))
     if args.ordinary and sources:
-        from kits import evaluator, grammar
+        from kits import grammar
         def complete_history():
             # Every ordinary startup since calibration in this stored history needs a folder.
-            api = evaluator(dict(START_BALANCE="50565.08", MAX_MICROS="1", VERIFIED="0",
-                                 DEBIT="-1", COST="2"), "", {})
             logs = sources[0][4]
             expected = []
             for i, s in enumerate(logs):
                 start = grammar.g_su(s)
                 if start and i >= 3 and re.search(r"fees per micro=[0-9.]+$", logs[i-3]):
                     if i < 4 or not grammar.g_dr(logs[i-4]):
-                        expected.append(api.digest(start[2]))
+                        expected.append(sunday.digest(start[2]))
             need(len(expected) == len(runs) and set(expected) == runs)
-            need(api.digest(sources[0][2]["PREV_RUN"]) in runs)
+            need(sunday.digest(sources[0][2]["PREV_RUN"]) in runs)
         check("O R2 R3 B7 G3", complete_history)
     previous = None
     for index, (when, root, env, pre, _) in enumerate(sources):
         kind = env["DRILL_KIND"]
         def evaluate_drill():
             if index == 0:
-                need(env["PREV_ROUTE"] == "ordinary")
+                need(kind == "D1" and env["PREV_ROUTE"] == "ordinary")
             else:
                 # Only a completed recovery (including stopped and POST) can be the predecessor.
                 need(previous is not None)
-                earlier, prior_kind, rid, hist = previous
+                earlier, prior_kind, rid, hist, previous_root = previous
                 need(earlier < when)
                 if earlier[0] == when[0]:
                     need((prior_kind, kind) == ("D1", "D2"))
                 need(env["PREV_RUN"] == rid and env["PREV_ROUTE"] == "post_drill")
                 need(all(hist[k] == pre[k] for k in ("exec_terms", "order_terms", "manual_ids", "cash")))
+                if kind == "D2" and when[0] == sunday.DAY:
+                    need(earlier[0] == when[0] and prior_kind == "D1")
+                    admission(previous_root, root, env, pre, hist)
             return recovery(root, identity)
         result = check(kind + " L08 L11 R4 H3 G3", evaluate_drill)
         if result:
             _, rid, hist, handed = result
-            previous = (when, kind, rid, hist)
+            previous = (when, kind, rid, hist, root)
             seen.add(kind)
             if handed:
                 seen.add("HAND")
@@ -186,14 +204,22 @@
             failed.add("HAND")
 
     def fee_match():
-        need(len(terms) == 1)
-        rt, debit, _ = next(iter(terms))
+        signed = signed_fees(args.b8)
+        if terms:
+            need(terms == {signed})
         if args.cal:
-            need(amounts is not None and amounts == (rt, debit))
+            need(amounts == signed[:2])
         for _, _, env, _, _ in sources:
-            need((number(env["VERIFIED_RT"]), number(env["CASH_ONLY"])) == (rt, debit))
-    if terms:
-        check("C O L03 L04 L05 B4 R2", fee_match)
+            need(tuple(number(env[k]) for k in ("VERIFIED_RT", "CASH_ONLY", "COST")) == signed)
+    if args.cal or terms or sources or args.b8:
+        affected = {"L03", "L04", "L05", "B4", "G3"}
+        if args.cal:
+            affected.add("C")
+        if terms:
+            affected.update(("O", "R2"))
+        for _, _, env, _, _ in sources:
+            affected.update((env["DRILL_KIND"], "HAND"))
+        check(" ".join(affected), fee_match)
     if {"I", "F", "C", "O", "D1", "D2"} <= seen:
         seen.add("G3")
     # Blocking findings also reach their source rollups. No summary ever grants authority.
@@ -233,7 +259,7 @@
     pending = sum(v != OK and not (k in LATER and v == NO) for k, v in result.items())
     print(f"SUMMARY  resolved={counts[OK]}  not-exercised={counts[NO]}  manual={counts[MAN]}  "
           f"attention={counts[BAD]}  pending-review={pending}  "
-          f"inspect={','.join(sorted(inspect)) or '-'}  NO AUTHORIZATION")
+          f"inspect={','.join(sorted(inspect)) or '-'}  EVEN EXIT 0 REQUIRES MANUAL REVIEW  NO AUTHORIZATION")
     return 2 if counts[BAD] else 1 if any(v == NO and k not in LATER for k, v in result.items()) else 0
 
 
````

### `checks/samples.py`

````diff
--- a/checks/samples.py
+++ b/checks/samples.py
@@ -63,7 +63,8 @@
     return t + f"watchdog stopped, recovery required={bool(signal)} {signal}, stateOk=True, validated=True, run={rid}"
 
 
-def sr(path, logs, rid, when, frozen=False, manual=False, marker="", held=False):
+def sr(path, logs, rid, when, frozen=False, manual=False, marker="", held=False,
+       override=None, frozen_at=None, switch=None):
     t = datetime.fromisoformat(when)
     a, b = t, t if frozen else t + timedelta(seconds=7)
     day = slots.trading_day(t)
@@ -71,13 +72,17 @@
                   lastEod=day, confirmedProfit=0, confirmedDate=day, modelProfit=0, modelDate=day,
                   dayPnl=0, dayPnlDate=day, pendingSignal=marker, pendingDate=day if marker else "",
                   recoveryRequired=int(bool(marker)), status="RECOVERY" if marker else "")
+    if override:
+        record.update(override)
+    if frozen_at:
+        a = b = frozen_at
     kv = {"rec." + k: v for k, v in record.items()}
-    kv.update({"nowUtc": fx.iso(a), "nowUtc2": fx.iso(t + timedelta(seconds=7)), "records": 1,
+    kv.update({"nowUtc": fx.iso(t), "nowUtc2": fx.iso(t + timedelta(seconds=7)), "records": 1,
                "recmeta.accountLines": 1, "recmeta.accountMatchesStem": True, "recmeta.lines": 17,
                "log.sent": len(logs), "log.count": len(logs), "log.since": "", "log.terminated": True,
                "log.sha256": hashlib.sha256(("\n".join(logs) + "\n").encode()).hexdigest()})
     for n in ("log", "lock", "manual", "manual.gate", "txt.heartbeat"):
-        kv["stem." + n] = n != "manual" or manual
+        kv["stem." + n] = n != "manual" or (manual if switch is None else switch)
         kv["files." + n] = int(kv["stem." + n])
     for k, prefix in (("startup", "startup "), ("drill", "Simulation drills "), ("manualOn", "MANUAL ON ")):
         count = sum(s[24:].startswith(prefix) for s in logs)
@@ -141,11 +146,13 @@
                   dailyMicros=sum(s["micros"] for s in counts.values()), dailyExecutions=len(f.fills)-7)
         put(folder / "evidence.json", ev)
     write(root, "start", "START", datetime.fromisoformat(fx.START))
+    sr(root / "startup.state", [s.replace(fx.NAME, "DEMO") for s in f.log], fx.RID, fx.START)
     for day, key, t, mode in slots.due(CAL):
         folder = root / (day + "_" + key)
         folder.mkdir()
         put(folder / "due.json", dict(day=day, mode=mode, slot=key, due=t.isoformat(), observed=t.isoformat()))
         put(folder / "summary.txt", f"ORD OK {key}\n")
+        put(folder / "sent", (t + timedelta(seconds=30)).isoformat() + "\n")
         if key == slot:
             f.trade(slot, multi=multi)
             counts[key] = dict(entries=1, micros=5 if multi else 1, pairs=2 if multi else 1, exits=2 if multi else 1)
@@ -174,3 +181,9 @@
         f.log[idx] = f.log[idx].replace("qty 5", "qty 6")
         f.orders[13][4], f.orders[13][6] = 6, 1
         f.log.insert(idx+2, f.log[idx][:24] + "cancellation requested for remaining " + sig)
+
+
+def b8(root, rt="1", debit="0.45", cost="2.00"):
+    path = root / "R149_cal_evidence.md"
+    put(path, f"RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn={rt} CashOnlyEntryPerMicro={debit} CostPerMicro={cost}\n")
+    return path
````

### `checks/test_review.py`

````diff
--- a/checks/test_review.py
+++ b/checks/test_review.py
@@ -17,7 +17,7 @@
 from ordinary import ordinary
 from receipts import calibration, installed, rehearsal
 from recovery import before, recovery
-from samples import CONFIG, DAY, ID, RID, STAMP, flat, fx, ordinary_day, put, setup_install, sr, start, stop
+from samples import CONFIG, DAY, ID, RID, STAMP, b8, flat, fx, ordinary_day, put, setup_install, sr, start, stop
 
 
 class Review(unittest.TestCase):
@@ -114,7 +114,7 @@
 
     def test_review_requires_one_loaded_v44_identity(self):
         opts = review.arguments(["--install", "i", "--flat", "f", "--cal", "c",
-                                 "--cal-install", "i2", "--cal-flat", "f2"])
+                                 "--cal-install", "i2", "--cal-flat", "f2", "--b8", str(b8(self.root, debit="-1"))])
         current = ("v44", ID[1])
         def collect(first, second):
             with patch("receipts.installed", side_effect=[(first, "1217"), (second, "1217")]), \
@@ -286,7 +286,7 @@
         # Same trading date, so both PREs already contain the same round-trip doubles.
         pre = kits.data(self.root / "pre_baseline.json")
         pre.update(modelProfit="8.999999999995343", dayPnl="0.000000000004657")
-        for name in ("pre_first.json", "pre_baseline.json"):
+        for name in ("pre_first.json", "pre_baseline.json", "history.before.json"):
             put(self.root / name, pre)
         self.assertEqual(recovery(self.root, ID)[0], "D2")
         raw = kits.only(self.root, "reconcile_POST.*")
@@ -296,7 +296,8 @@
 
     def test_same_evening_d1_then_d2(self):
         first, second = Path("D1"), Path("D2")
-        d1 = dict(EVENING="2026-12-21", DRILL="18:30", DRILL_KIND="D1", PREV_ROUTE="ordinary", PREV_RUN=fx.RID)
+        d1 = dict(EVENING="2026-12-21", DRILL="18:30", DRILL_KIND="D1", PREV_ROUTE="ordinary", PREV_RUN=fx.RID,
+                  VERIFIED_RT="1", CASH_ONLY="0.45", COST="2.00")
         d2 = dict(d1, DRILL="20:00", DRILL_KIND="D2", PREV_ROUTE="post_drill", PREV_RUN=RID)
         hist = dict(order_terms={"910000": [1]}, exec_terms={"910000_1": [1]}, manual_ids={}, cash=50613.08)
         def collect(env=d2, pre=hist, stopped=True):
@@ -308,8 +309,8 @@
                 return env["DRILL_KIND"], "d"*32, {}, False
             sources = {first: (d1, {}, []), second: (env, pre, [])}
             # Deliberately supply the later folder first.
-            with patch("recovery.before", side_effect=sources.__getitem__), patch("recovery.recovery", recover):
-                return review.collect(review.arguments(["--drill", "D2", "--drill", "D1"]))
+            with patch("completion.admission"), patch("recovery.before", side_effect=sources.__getitem__), patch("recovery.recovery", recover):
+                return review.collect(review.arguments(["--drill", "D2", "--drill", "D1", "--b8", str(b8(self.root))]))
         result = collect()
         self.assertEqual((result["D1"], result["D2"]), (review.OK, review.OK))
         self.assertEqual(collect(dict(d2, EVENING="2026-12-22"))["D2"], review.OK)
@@ -360,13 +361,13 @@
             recovery(self.root, ID)
 
     def test_combined_and_prior_failure_persists(self):
-        opts = review.arguments(["--install","i","--flat","f","--cal","c","--ordinary","o",DAY,"--drill","d"])
+        opts = review.arguments(["--b8",str(b8(self.root)),"--install","i","--flat","f","--cal","c","--ordinary","o",DAY,"--drill","d"])
         logs = start(fx.RID)
         logs[0] = logs[0].split("fees per micro=")[0]+"fees per micro=1"
         api = kits.evaluator(CONFIG,DAY,{})
         flags = {"single-working","single-sibling","one","entry-cancel","single-timed","exact-debit"}
         env = dict(EVENING="2026-12-20",DRILL="18:30",PREV_ROUTE="ordinary",PREV_RUN=fx.RID,DRILL_KIND="D1",
-                   VERIFIED_RT="1",CASH_ONLY="0.45")
+                   VERIFIED_RT="1",CASH_ONLY="0.45",COST="2")
         fees = (1,kits.number("0.45"),2)
         with patch("receipts.installed",return_value=(("v44", ID[1]),"1217")), patch("receipts.rehearsal",return_value=RID), \
              patch("receipts.calibration",return_value=fees[:2]), patch("recovery.before",return_value=(env,{},logs)), \
@@ -384,6 +385,8 @@
 if __name__ == "__main__":
     # Keep exception payloads and file paths private, even for a changed kit.
     suite = unittest.defaultTestLoader.loadTestsFromTestCase(Review)
+    import regressions
+    suite.addTests(regressions.suite())
     result = unittest.TestResult()
     with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
         suite.run(result)
````
