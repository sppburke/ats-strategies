# FastEval50K tools review

**Neither installation nor unattended calibration is ready for approval as delivered.** The rename is substantially correct, and the original R123 B1–B6 reproductions have been addressed. The remaining defects include an unsafe OFF authorization, acceptance of the predecessor’s shutdown as emergency completion, incomplete monitoring of exposure, and weaknesses in installation qualification.

| Decision | Verdict |
|---|---|
| Next installation and supervised flat-account tests | **NO — correct the installation and A-route findings first.** |
| Automated calibration with an approved strategy build | **NO — B7 remains open.** |
| Calibration specifically on v35 | **NO — independently prohibited by R128 §4.** |

I worked read-only and offline, without other agents. I reproduced the earlier fixture verdicts and focused checks in memory, inspected the saved supervisor results, and exercised additional adverse cases against the actual Python predicates and extracted Bash checks. I did not execute the file-writing offline runner, contact either machine, or operate NinjaTrader.

All file references below are relative to the review directory.

## 1. Rename

**PASS for the intended v35 execution paths.**

The reviewed source hash is `46a905f235ab86adf3e6b88b29d2f78e0ae4ab62e76059a299a88f93ff8f3d7a`, matching the installation pin.

| Area | Review |
|---|---|
| Strategy identity | `v35/FastEval50K.cs:32–34,646,704–706,2746–2749` confirms class and UI name `FastEval50K`, with the exact v35 build label. The `FastPass` namespace is intentional in v35. |
| State and switches | `tools/state_read.ps1:2`, `manual_on.ps1:5`, `manual_release.ps1:8`, `manual_state.ps1:4`, `live_log.ps1:2`, `err_check.ps1:5–9` use the new folder. |
| UI jobs | `fp_1_configure_v18.py:26,151–163`, `fp_2_press_ok_v18.py:162–166,255`, the `fp_3`, `fp_4` and `fp_5` jobs at their strategy constants, and `conf_ok.py:29` select the new identity. |
| Analyzer | Both `install_1216/queue_fastpass_eval_{base,extreme}_1216.json:1` select `FastEval50K`. `sa_reopen_fastpass.py:9,59–65` checks the new picker identity. Staged run IDs and CSV paths agree with `install_next/install_next.sh:269,272`. |
| Build and Output | `state_eval.py:281–309`, `install_next/outclear/output_clear.py:6`, `output_read.py:7`, `check_meta.py:27,52–61,74` use the new label and property-grid prefix. |
| Reconciliation | `demo_reconcile2.py:237,311,408` uses the new state and new-order strategy name. Keeping the historical order identities unchanged is correct. |

I found **no unintended operational dependency on `FastPass50K` in the normal new-build route**. The old identity in `install_next/stage.sh:8–11,21–27` and `install_next.sh:11,24,45,54–55,156` is necessary for migration. Historical archive paths, repository names and retained filenames containing `fastpass` or `fp` do not select the old strategy.

Two housekeeping items remain.

- `tools/demo_reconcile.py:3–8,77` describes a historical v3 examination while pointing at the renamed state folder. Retire this probe from operational use or explicitly identify its historical input.
- `tools/a0a_check.py:7` remains specific to the December 15 evidence. It cannot establish the next installation’s predecessor state.

The supplied v36 notes now identify the namespace change to `FastEval`, the v36 label and three new fault reasons (`v36/CHANGES.md:45–46,58–75`). The general HOLD and additional-fault recognition covers those forms, but the v35 pins and approval must not carry forward. R130 is absent from this review copy.

## 2. Next installer

### What works

The normal sequence is sensible.

- `install_next/stage.sh:13–35` verifies the reviewed source and creates a new dated installation directory.
- `install_next.sh:37–56` requires predecessor shutdown evidence, r2 settlement, old-account FLAT, absence of new DEMO state, disabled removal or verified prior absence, and an independent 270-row inspection.
- `fp_5_remove_old_remove.py:474–512` checks the other DEMO inventory, disabled states and unchanged remaining rows.
- `place.ps1:9–26` checks the known predecessor source hash, opens the old instance lock exclusively, moves the old source outside `Strategies`, and copies the reviewed new source without overwriting its destination. The strategy source and both state folders are preserved.
- `install_next.sh:89–112,148–166,169–275` checks compilation, build text, DLL hash, file module ID, snapshot, picker, Output, metadata and both comparisons.
- `install_next/empty.ps1:3–8` rejects existing DEMO evidence, including hidden entries, and rejects a replacement directory that is a reparse point. The check is repeated at installation completion and prescribed again before A3.

Keeping the loaded MVID separate from the file MVID follows R123 and R127 correctly.

### I1 — HIGH — Predecessor identity and continuity are insufficiently established

`tools/install_next/install_next.sh:37–47,83–86,277–281`  
`tools/install_next/place.ps1:11–22`  
`tools/RUNBOOK_cal.md:17,30–36`

The installer takes its expected old run ID from the very heartbeat it is supposed to verify. It receives an old date and minimum audit, without independently binding the accepted old R2, A12 digest, build label or loaded module.

I confirmed that the predecessor stopped predicate used here accepts an otherwise clean synthetic r2 with a different run or an old/missing build label.

There is also a gap between the first state check and placement. The old lock establishes exclusion at the instant of opening. It does not establish that the earlier accepted evidence remained unchanged. A new old-class run could start and stop in the intervening period, leaving a changed marker or switch. The source hash is likewise checked before opening the lock, then the archive is compared with a newly calculated hash.

**Smallest fix:** require an independently recorded predecessor run, A12 count and digest, A11 audit, v33 label and loaded MVID. Verify those using the legacy identity. Under the matching old lock, recheck the source against the reviewed v33 hash and the accepted old state immediately before moving it. Repeat the no-old-authority check before the first new enable.

This matters particularly because R128 §1.4 establishes separate instance locks.

### I2 — HIGH — The extreme regression can silently become another baseline regression

`tools/install_next/install_next.sh:178–191,259–274`  
`tools/install_next/check_meta.py:21–34,60–78`

The staged queue supplies the expectations against which its own metadata is checked.

I reproduced `META: OK` using an extreme-labelled queue in which the 18 strategy parameters were replaced with the seven baseline parameters, retaining the extreme run identity and path. The comparison can still pass because both intended evaluations should reproduce the same archived chain.

**Smallest fix:** independently pin the two reviewed queue templates. Require exactly one job with the expected role, settings, dates, instrument, required parameter set and output path. Allow only the documented attempt suffix and capture flag changes.

Also pin the archive identity and expected 3,853-row reference. `tools/compare_full.py:7–11,30–32` compares normalized CSV fields and reports byte equality separately. Its successful exit alone does not establish archive provenance or byte equality.

### I3 — MEDIUM — Evidence preservation and loaded-module provenance

`tools/install_next/install_next.sh:36,117–118,173–176,195–199,227–228,243–259,270–273`

The ordinary first-attempt seed procedure is correct. However, a syntactically valid seed appearing after the initial absence check can bypass the first-attempt establishment branch. Later uses do not compare the seed against the preserved first Output again.

The paper configuration backup also has no checked result before replacement. Several downloaded evidence filenames and comparison reports are explicitly removed if present.

**Smallest fix:** require the first-attempt record, preserved verified Output and seed to agree before subsequent use. Fail on an unsuccessful paper backup. Use fresh per-attempt evidence destinations and refuse existing evidence.

The existing cleanup of generated temporary scripts is separate from preservation of strategy and operational evidence.

### I4 — HIGH — Guard errors can allow operations

`tools/box_ps.sh:5`, `row_setup.sh:13`, `enable_row.sh:11`, `disable_row.sh:9`, `reconcile.sh:24`

These wrappers block when the guard exits zero, but accept every nonzero result. A missing guard returning 127, a script error or another unexpected failure can therefore permit an operation.

The installer’s initial guard check correctly requires exit 1. It cannot protect all later calls.

**Smallest fix:** make every wrapper accept exactly exit 1. Block on every other result, including timeout. Apply the check immediately before dispatch.

## 3. R123 B1–B6

| Finding | Verdict | Evidence |
|---|---|---|
| B1 | **Corrected** | `cal_supervisor.sh:219,236–237,349–352` supplies predecessor r2, the scheduled drill on handoff, and emergency shutdown on exceptional routes. |
| B2 | **Corrected** | `state_eval.py:287–302` applies the trading-history exclusion to scheduled startup, permits exactly one authorized preamble drill, and rejects scheduled connection deferral. |
| B3 | **Original reproduction corrected. Broader chronology partly corrected.** | `demo_reconcile2.py:437–474` derives the deadline from the actual execution. The 18:30:09 fill with an 18:40:00 timed exit fails. Additional timestamp contradictions remain possible. |
| B4 | **Partly corrected** | `demo_reconcile2.py:356–389,458–493,553–558` rejects all four R123 reproductions. It still accepts some contradictory callback and settlement histories. |
| B5 | **Corrected for the R123 scenarios** | `state_eval.py:379–393` and `demo_reconcile2.py:528–552,576–586` check execution attribution, observation before booking, individual commissions and aggregate fees. `POSTING UNVERIFIED` remains appropriate. |
| B6 | **Corrected for CAL** | `cal_supervisor.sh:228–231`, `reconcile.sh:16–25`, `demo_reconcile2.py:310–325,562–575` carry the accepted stop pin, require the final stop and reread the log after the second account and database observations. |

### B3/B4 remaining defect — HIGH — Contradictory event chronology can reconcile

I obtained `RESULT: RECONCILED` with each of these additional synthetic changes.

- An FPX `Working 0` callback following its `Filled 1` callback and settlement.
- A settlement timestamp preceding the request, while retaining the expected line order.
- An effective-deadline Note timestamp preceding the entry fill, while keeping its text and file position correct.

The checks at `demo_reconcile2.py:448–453,459–493` establish several useful ordering relationships but do not establish a consistent event sequence throughout. A truncated `FP` outcome candidate is also ignored by the recognition at lines 363–380.

**Smallest fix:** validate each order’s callback progression and all relevant event timestamps. Reject post-terminal regressions, contradictory settlement times and truncated outcome candidates. Preserve legitimate synchronous callbacks before the managed return. Do not infer an exact managed-call timestamp that v35 never recorded.

### B5-related remaining defect — HIGH — Contradictory protective-order callbacks

`tools/demo_reconcile2.py:363–389,498–558`

The new callback checks concentrate on FPX. I could introduce a contradictory protective-order observation with a wrong price, signal and OCO while retaining accepted B5, r3 stop and CAL evidence.

Some such changes would be detected during live monitoring. The stopped reconciliation must independently reject them, including changes arriving after monitoring ends.

**Smallest fix:** bind every entry and protective-order callback to its order identity, signal, action, quantities, prices, OCO and terminal disposition.

### The 27 changed verdicts

**All 27 are justified.**

| Suite | Original tools | Corrected tools with original evidence | Adapted evidence |
|---|---:|---:|---:|
| State evaluator and connection cases | 307/307 | 284/307 | 307/307 |
| Reconciliation harness | 26/26 | 22/26 | 26/26 |

The 23 state changes comprise 20 old build-label controls and three incomplete execution-observation controls. The latter correctly produce two failed `cal_done` verdicts and one unresolved stopped verdict.

The four reconciliation changes comprise the old target, stop, FPX and offsetting-commission successes. Their evidence lacks requirements now enforced, including the stopped pin, current identity and effective-deadline evidence. The offsetting commissions additionally violate B5.

I reproduced those differences and all 48 focused checks. The saved six FLAT and 31 runs-check outcomes are unchanged.

One qualification to `CHANGES.md:43–51` is important. `tests_i111/replay.py:19–76` supplies additional evidence and changes the old timed example’s chronology, including moving the timed fill by one second. The adapted successes establish consistency of the new fixtures. They cannot certify the original historical observations.

## 4. B7 and the supervisor

**B7 is partly implemented and remains blocking.**

The foreground clock and asynchronous PowerShell request are a substantial improvement. The supplied hang cases demonstrate initiation at 18:15 and 18:25 while desktop work remains outstanding.

I found no scheduled call to the residual Close tools, cancellation tools, confirmation helper or manual release. The generated calibration switch removes the inherited enable rollback. The treatment of OFF as potentially cancelling protection is correct.

The implementation nevertheless fails the owner’s protection and completion requirements in the following cases.

### S1 — CRITICAL — OFF can be authorized despite evidence of an open position

`tools/cal_supervisor.sh:343–385`  
`tools/cal_check.py:232–249,252–274`  
`tools/cal_click.py:23–40`

I reproduced this case using the actual preparation and SQLite click predicates.

1. The current run has a reservation and valid marked manual acknowledgment.
2. The strategy log reports its entry as `Buy Filled qty 1 filled 1` and an agreeing signed long position of one.
3. The execution callback has not yet appeared.
4. The account view and database report the same entry ID as cancelled with zero fills and no position.

The handoff passed, the disable job was generated, and its click predicate accepted the database evidence.

No desktop click was performed.

The cancelled-entry branch checks membership of observed IDs without reconciling the strategy’s reported fills and signed exposure against the terminal account evidence. The click guard checks its database for internal consistency and a matching ID set. The log digest merely preserves the contradictory evidence.

**Smallest fix:** establish one shared OFF predicate that vetoes any outstanding signed exposure, unmatched fill, pending execution, contradictory terminal observation, missing return or unresolved order. Match identities and material terms across the strategy, current account view and fresh database. Repeat the checks at dispatch. Any disagreement must leave the row untouched and produce a residual finding.

This finding alone prevents approval.

### S2 — HIGH — Emergency completion can use R2’s old stop

`tools/cal_supervisor.sh:211–234,308–314,348–355,381–386`  
`tools/state_eval.py:222–228,287`  
`tools/demo_reconcile2.py:295–300`

R3 is recorded only after successful startup qualification. If enable was attempted and startup fails before publishing a new heartbeat, `run` can remain `-`.

I confirmed that the emergency stopped evaluator accepts a clean predecessor R2 with the newly present switch. The supervisor can then accept an independent grid OFF and FLAT and report exit 1 without establishing the disposition of the attempted new instance.

The unmarked emergency route also lacks the ordinary flat-history check. Its FLAT reconciliation does not pin or reread the shutdown log.

**Smallest fix:** capture the first post-enable startup identity before qualification, require it to differ from R2, retain its accepted evidence and require its own stationary shutdown. Provide an explicit, independently verified no-start route when no new run exists, including queue disposition, exclusive lock and unchanged evidence. Otherwise return unresolved. Apply the trading-history exclusion and stopped-log continuity checks to unmarked emergency FLAT.

### S3 — HIGH — Live evidence checks miss abort triggers

`tools/cal_check.py:46–174,184–249`  
`tools/cal_supervisor.sh:242–278`

Additional in-memory cases accepted by the monitoring predicates included:

- An idle record with format 8 or an inconsistent recovery status.
- An idle cash event reporting an unexpected balance.
- An open trade retaining an earlier protected coverage report after a contradictory cancelled, incorrectly priced stop observation.
- A signed zero report inconsistent with the observed open execution.
- Changed child order identities across separate account views.

The active evaluator checks many individual fields, but it does not maintain a complete order and exposure history matching the independently observed account history. A preceding coverage message can survive evidence that invalidates it.

**Smallest fix:** validate the complete record and both heartbeat states, track each order and execution across samples, check cash-event history, and invalidate coverage immediately upon contradictory evidence. Require attributed callbacks and returns to resolve. Send unexplained changes to C.

### S4 — HIGH — Several relative deadlines can be lost

`tools/cal_supervisor.sh:104–120,239–278`  
`tools/cal_check.py:86–98,142–174`

`started=1` is set for every non-idle phase. A reservation alone therefore disables the D+60 missing-submission check. A reservation before that boundary can remain pending after it.

The coverage check tests whether a protected message is present when the evaluator finally runs. A first late coverage report can satisfy it. A later phase can also bypass an exposure deadline that was never established because the earlier phase was missed between samples.

The service clears `watch` immediately after `cal_done`, before the pending account view, fresh terminal view, disable and inspection. The SR outage and exposure checks then cease while OFF remains unverified.

**Smallest fix:** retain independent deadlines for reservation, actual submission, fill, coverage, exit and shutdown. Compare observed event timestamps against each deadline, retain missed deadlines across phase transitions, and continue independent state monitoring through confirmed OFF. Preserve fractional timestamps when calculating entry-relative limits.

### S5 — HIGH — Clock, timeout and recovery-worker behavior

`tools/cal_supervisor.sh:52–54,80–141,239–279,325–367,390`

The ordinary phase boundary has priority over a completed desktop result. Individual worker deadlines are less reliable.

- `ready` is considered before the individual lane limit. I reproduced acceptance of expired ready results.
- The B4 SR loop does not independently enforce its 23-second lane deadline. It relies on the broader 30-second outage threshold.
- The worker timeout surrounds the producer, leaving the rest of the masking pipeline outside that timeout.
- All service deadlines use wall time. A backward jump can delay protective actions and outage detection.
- A forward jump beyond 18:55 initiates the first HOLD worker and immediately proceeds to unresolved termination. Worker completion or survival is unverified.
- C can spend up to 320 seconds awaiting its own account-view job without continuing independent state reads.

**Smallest fix:** enforce lane expiry before consuming results, bound the complete pipeline, and use monotonic elapsed timers alongside the Chicago schedule. Treat material clock disagreement as an armed abort. Keep the protective worker supervised through a bounded completion attempt, including final-cutoff handling. Continue SR while recovery UI work is outstanding.

A failed PowerShell transport or blocked guard can genuinely prevent delivery. The service must preserve that uncertainty. It must never bypass the guard.

### S6 — HIGH — Acknowledgment freshness and uncertain OFF

`tools/state_eval.py:334–342`  
`tools/cal_supervisor.sh:325–355,356–385`

The acknowledgment allows an embedded transition as early as two seconds before the supplied request, which itself is rounded to whole seconds. An already-existing switch and sufficiently recent prior acknowledgment can therefore qualify after a failed creation attempt.

Also, failure of an ordinary OFF or its inspection can lead C to generate another disable before independently determining the previous attempt’s disposition. The switch template recognizes an already-off row, which mitigates this but does not establish queued-job disposition.

**Smallest fix:** retain pre-request transition evidence and require a demonstrably current acknowledgment. Distinguish existing verified authority from acknowledgment of the new request. Inspect the actual row and outstanding work before any further OFF dispatch.

### S7 — HIGH — Service termination and restart lack persistent recovery state

`tools/cal_supervisor.sh:55–76,283–308,392–396`  
`tools/RUNBOOK_cal.md:62–67`

INT, TERM and HUP set an interruption flag during the normal route. Recovery ignores that flag. A fresh process initializes `armed=0`.

The lock prevents concurrent supervisors. It provides no durable record of an uncertain click or outstanding recovery. A restarted service can encounter a live predecessor, fail admission and report a preflight failure without initiating recovery for the earlier attempt.

`TimeoutStopSec=60min` is also shorter than the full 75-minute admission-to-cutoff window. An early service stop can result in forced termination before recovery completes.

Finding-delivery failures set the interruption flag, but C and final exit handling can still terminate without confirmed delivery.

**Smallest fix:** durably record arming before any action that may enable the strategy. Consume the authorization once. On intervention or restart, enter recovery-only handling for any unfinished attempt. Preserve outstanding owner obligations until explicitly reconciled. Provide sufficiently long shutdown supervision and a reliable, retryable finding-delivery path.

### S8 — HIGH — The no-dialog rule is insufficiently enforced during setup

`tools/fp_1_configure_v18.py:131–149,176,218–247`  
`tools/fp_2_press_ok_v18.py:162–210,262–292`  
`tools/cal_supervisor.sh:302–308`

The authorized New Strategy form save is distinct from answering a confirmation dialog. The final save performs useful control and foreground checks.

However, the configuration job uses unscoped keyboard input, including a delayed `send_keys("{ENTER}")` at line 222. A modal appearing during that delay could receive Enter. The job also accepts an existing matching form and has no independent dispatch expiry.

The disabled checkbox is positively verified after saving. An uncertain save occurs before the supervisor arms.

**Smallest fix:** use operations scoped to the verified editor, reject unexpected forms and modals throughout configuration, verify the disabled state before saving, and expire outstanding setup actions. Treat any uncertain operation capable of enabling a row as armed.

The December 15 informational Order Confirmation remains operationally important. B cannot rely on A’s human dismissal procedure. Require an unattended rehearsal establishing that the approved enable path completes without requiring a dialog response.

### S9 — MEDIUM — Admission is incomplete

`tools/cal_supervisor.sh:12–16,285–307`  
`tools/state_eval.py:59–62,194–196`

The service correctly checks the installation receipt, loaded MVID, fixed baseline, route, expected run, independent account reconciliation, guard, disabled inventory and repeated predecessor settlement.

Remaining gaps include:

- Only the first approval-receipt line is read. Additional contradictory or withdrawn authorization text is ignored.
- The audit format check permits an inadequate timestamp. A date-only historical lower bound can pass.
- The argument range admits times from 18:00 through 22:59 despite only 18:30 being reviewed.
- The authorized trading session, contract validity and UTC−6 assumption are left to procedure.
- The installation and approval documents are not revalidated immediately before arming.

**Smallest fix:** require the exact single-line authorization, a complete UTC audit and accepted stopped digest, the reviewed schedule and session, and consistent clocks. Revalidate the approval and predecessor immediately before arming.

## 5. Deadline audit

The absolute arithmetic in `cal_supervisor.sh:16–19` matches `SUPERVISOR.md:19–36` for the prescribed drill. The important distinction is whether each deadline actually enforces its stated condition.

| CT deadline | Assessment |
|---|---|
| 17:40 admission | Correct earliest time. Admission weaknesses remain under S9. |
| 18:15 ON and inspection | Correct exclusive phase deadline. The saved hung-enable test initiates C at this time. |
| 18:25 B3 clean restart and FLAT | Correct exclusive phase deadline. The saved hung-B3 test initiates C at this time. The old 18:20 early-request rule has been removed. |
| 18:28 recovery warning | Implemented as an alarm for unacknowledged recovery. It establishes no protective authority. |
| 18:29:55 pre-drill OFF expiry | Windows-side expiry is present. It limits dispatch, without establishing completed shutdown. |
| 18:31 actual submission | **Defective.** A reservation alone suppresses the missed-submission trigger. |
| Reservation +30 seconds | Implemented for an observed pending reservation. Late discovery and phase changes need independent checks. |
| Entry +15 seconds | **Defective.** First evidence of coverage can arrive too late and still be accepted. |
| Entry +600 seconds | Correct effective deadline calculation for the original B3 case. The remaining chronology findings apply. |
| Entry +640 seconds | Enforced for an observed open phase. A skipped phase or later close can defeat the intended observation deadline. |
| 18:43 B5 | Absolute boundary implemented. State monitoring ends prematurely. |
| 18:45 ordinary OFF and inspection | Absolute boundary implemented. The available execution budget needs rehearsal. |
| 18:52 B6 | Absolute boundary implemented. A failure enters C even after OFF. |
| 18:54 recovery OFF expiry | Implemented for a new acknowledged or completed-trade disable. One remaining minute cannot guarantee verification. |
| 18:55 recovery cutoff | Explicit unresolved termination exists. Final protective-request delivery and service lifetime remain unresolved. |

### Timing feasibility

The configured maximum durations do not fit all the available windows.

- B1 through confirmed ON has 2,100 seconds from earliest admission. The sequential maximum is approximately 4,135 seconds.
- B3’s nominal maximum of approximately 436 seconds fits the available 600 seconds.
- A disable and independent inspection can consume 1,180 seconds against 120 seconds between the B5 and OFF boundaries.
- B6 can require approximately 452 seconds against 420 seconds after the latest ordinary OFF.

Earlier phase deadlines appropriately preempt longer jobs. These calculations establish that the configured timeouts cannot demonstrate completion feasibility.

There is also a strategy-side deadline. `v35/FastEval50K.cs:3182–3200,3310,4597–4605` starts the cash timer at booking, produces an unverified expected cash value and can issue an additional safety fault after 60 seconds. The supervisor’s ordinary end times do not constrain OFF relative to that event. A valid close followed by slow observation and disable can invalidate its own accepted settlement.

Require an explicit booking-relative budget and a representative end-to-end timing rehearsal on the actual approved build.

## 6. Runbook

**Partly complete.** The installation sequence, distinction between supervised A and unattended B, restriction on manual release, owner-only residual route, and explicit withholding of v35 calibration are good.

The following changes are required.

1. **Correct the flat checklist commands.** `tools/FLAT_1216_checklist.md:18–24` uses literal `R1`, `R2`, `AUD7`, `AUD11` and `"REL"` in commands. In particular, `"REL"` fails `manual_release.ps1:3–4`. Provide executable variable substitutions and explicit extraction of each accepted value.

2. **Specify independent cash-event verification.** `RUNBOOK_cal.md:9,40–42` requires this, but the checklist lacks a concrete evidence step covering intervening cash changes throughout both flat runs. Recovered current cash and clean heartbeats are insufficient under R128 §4.

3. **Remove or independently gate the flat enable rollback.** `fp_3_enable.py:399–412` can automatically disable following an uncertain enable. The B generator removes this branch. Supervised A still uses it. Require fresh proven idle inventory before any such disable and update `enable_row.sh:20–45` and its notice fixtures accordingly.

4. **Separate predecessor and new-build abort procedures.** `RUNBOOK_cal.md:44–50` primarily describes new-folder evidence. An installation failure before migration or during an incomplete move needs explicit old-folder inspection, correct row identity and preservation of the partial installation.

5. **Document the approved successor installation path.** `install_next/stage.sh:8–16`, `place.ps1:11–12` and `cal_supervisor.sh:13–15` implement the v33-to-fresh-v35 migration. After v35 has been installed, the same procedure cannot install v36 over the existing FastEval50K source and state. Provide a separately reviewed upgrade route preserving that evidence.

6. **Make first-ready-evening handling explicit.** `RUNBOOK_cal.md:54–66` requires same-evening A and a dated installation receipt. If approval is delayed, define fresh predecessor, session and qualification evidence for the next eligible evening. Never reuse a stale scheduled authorization.

7. **Align B and C with the corrected supervisor.** Include the emergency no-start proof, continuous monitoring through OFF, protective-request failure, service interruption, recovery-only restart, delivery failure and outstanding owner obligation.

The existing `RUNBOOK_cal.md:82–88` correctly leaves residual orders and positions to the owner. That restriction should remain unchanged.

## 7. Verification and approval conditions

The supplied 19 supervisor mock cases are useful, particularly for the two hung desktop cases, the rejected scheduled connection, residual exposure, missed entry and unresolved stop.

Their coverage is insufficient for approval. `tests_i111/machine.py:94–128` simulates successful UI jobs instead of executing the complete Windows jobs. `test_supervisor.py:11–19,43–57` uses a synthetic clock and accepts either abort completion or unresolved termination for several cases. It does not establish behavior after actual service termination, a backward clock jump, stale predecessor evidence, delayed worker publication or conflicting position evidence.

I also checked the 19 retained A3 transcript cases, the queue and label controls, syntax and dry-run plan. The actual external v3 archive, real desktop latency, production wrappers and qualified v33 predecessor evidence were unavailable for offline verification. The supplied December 15 state is historical held v31 evidence.

### Decision A — Next installation and flat-account tests

**Not approved as delivered.** Require:

- I1–I4, including independent predecessor binding, locked continuity, pinned regression inputs and fail-closed guards.
- Executable A-checklist commands, explicit cash-event evidence, safe enable-failure handling and the correct installation-abort procedure.
- Resolution of the configuration-job dialog risk shared with B.
- Fresh offline negative tests for these changes and the independently accepted v33 predecessor evidence before installation.

These corrections can be qualified separately from the calibration supervisor. R128 permits the supervised empty-schedule v35 exercise subject to its stated conditions.

### Decision B — Automated calibration

**Not approved, even assuming a separately approved build.** Require all applicable A corrections, the remaining B3–B5 evidence defects, S1–S9, the deadline and timing corrections, and updated automated-route documentation.

The negative retest must demonstrate that conflicting signed exposure, stale R2 shutdown, unverified submissions, expired workers, interrupted service, failed transport and uncertain queued jobs cannot produce an unsafe OFF or a completed recovery verdict.

The approved successor must then receive its own source and loaded-module identification, evaluation regressions, flat qualification and unattended operational rehearsal. No approval receipt should be issued before those conditions are satisfied.

**RESULT: NOT READY**