# FastEval50K tools confirmation review — I116

**Neither installation and flat qualification nor unattended calibration is ready for approval as delivered.**

The corrections address most of R129's specific reproductions, including both original S1 and S2 cases. However, I reproduced a different unsafe OFF authorization and an invalid emergency completion. Both remain blocking.

| Decision | Verdict |
|---|---|
| A — Next installation of v37 and supervised flat-account tests | **NO — correct the installation and flat-route findings first.** |
| B — Automated calibration with a separately approved build | **NO — R123 B7 remains open.** |
| Unattended operational rehearsal | **NO — correct the automated path and establish a separate rehearsal procedure first.** |
| Calibration specifically on v37 | **NO — independently withheld by R131.** |

I worked read-only, offline and without other agents. I exercised the Python predicates, generated switch checks and reconciliation logic in memory, including synthetic SQLite observations. I inspected the saved service results. I did not run the file-writing offline runner, contact either machine or operate NinjaTrader.

All references are relative to the review directory.

## 1. Disposition of R129

### Rename, installation and supervised A

| R129 item | Verdict | Assessment |
|---|---|---|
| Rename | **Corrected** | New operational identities agree with v37. The retained legacy identity is appropriate for migration. |
| Historical `demo_reconcile.py` | **Corrected** | Retired at `tools/demo_reconcile.py:1`. |
| December 15 `a0a_check.py` | **Corrected** | Retired at `tools/a0a_check.py:1`. |
| Build selection | **Corrected** | `tools/install_next/pins.py:9–20,105–130` independently pins v36 and v37. Selection is preserved in the dated stage. |
| I1 — predecessor continuity | **Corrected** | Independent v33 receipt, legacy SE, accepted stop digest, locked source and state checks, and repeated exclusion before A3. See `pins.py:95–146`, `install_next.sh:23–51`, `place.ps1:13–41`, `enable_row.sh:13–19`. |
| I2 — regression substitution | **Corrected** | Independent role-specific templates, exact attempt transformations, metadata checks and pinned reference identity. |
| I3 — evidence and loaded module | **Partly corrected** | First-attempt seed provenance, paper backup and per-attempt evidence are substantially corrected. Unchecked evidence creation remains. |
| I4 — guard errors | **Corrected for dispatch wrappers** | `tools/guard_clear.sh:1–9` accepts exactly status 1 with a timeout. A separate supervisor handling defect remains below. |
| Executable checklist | **Corrected** | `tools/flat_steps.sh:20–92` and `FLAT_1216_checklist.md` extract and carry the actual run, audit, request and release values. |
| Independent cash evidence | **Corrected procedurally** | `tools/flat_cash.py:11–31` and the checklist specify an independent export. Feed completeness still requires the prescribed external evidence. |
| Enable rollback | **Corrected** | The automatic disable following uncertain enable has been removed. The confirmation helper is read-only. |
| Installation abort procedure | **Corrected** | `tools/RUNBOOK_cal.md:52–62` separates legacy, partial migration and new-state recovery. |
| Configuration dialog risk | **Corrected in the configuration and save jobs** | Scoped editor operations, form identity, expiry and pre-save disabled verification replace the former Enter path. Other installation UI jobs remain unsafe. |
| Complete Decision A qualification | **Partly corrected** | The current-session, post-reconciliation audit and OFF authorization defects below remain. |

I independently matched the v37 source SHA256 to R131 and the installation pin.

```text
6f4700027bd0ca797aa4bd30de9cff7b52f13207210076855251670202249949
```

Both Analyzer template hashes match their independent pins. The archive comparison now requires the known normalized reference identity, 3,853 rows and byte equality.

R128 §1.4 is respected in the migration design. The separate class locks remain independent. The old-class exclusion checks must remain in place.

### Calibration evidence

| R129 item | Verdict | Assessment |
|---|---|---|
| B1 | **Corrected** | The predecessor route, scheduled handoff and emergency route are carried through. |
| B2 | **Corrected** | Scheduled startup retains the flat-history and connection exclusions. |
| B3 — effective deadline | **Corrected for the original cases** | Fill-derived deadline and early effective-deadline Note checks work. Broader chronology remains incomplete. |
| B4 — FPX chronology | **Partly corrected** | Original regressions, premature settlement, truncated outcomes and invalid retries are rejected. A genuine v37 timed-exit message is rejected too. |
| B5 — protective callbacks | **Corrected for the specific R129 mutations** | Wrong protective price, signal, OCO and identity are rejected. Protection continuity and settlement evidence remain incomplete. |
| B6 — stopped log continuity | **Corrected for the log** | Accepted digest and final stop are checked through the second observation. Other stopped-state continuity remains incomplete. |
| B7 | **Partly corrected, blocking** | The scheduler and recovery architecture are materially improved. The outstanding OFF and completion defects prevent approval. |

### Supervisor

| R129 item | Verdict | Assessment |
|---|---|---|
| S1 — unsafe OFF | **Partly corrected — CRITICAL** | Original signed-long contradiction rejected. New exposure-fault reproductions authorize OFF. |
| S2 — stale R2 | **Partly corrected — HIGH** | Original predecessor substitution rejected. Emergency settlement can still accept a regressed R3 heartbeat and unauthorized switch history. |
| S3 — monitoring | **Partly corrected** | Record, cash, heartbeat and several callback checks improved. Intermediate database evidence and protection losses can escape. |
| S4 — relative deadlines | **Partly corrected** | Independent timestamps and deadlines implemented. Protection invalidation across a skipped phase remains defective. |
| S5 — clocks and workers | **Partly corrected** | Expired ready results, monotonic deadlines, pipeline bounds and final HOLD supervision corrected. A failed guard during B4 can be swallowed. |
| S6 — acknowledgment and uncertain OFF | **Partly corrected** | Fresh gated request and precise acknowledgment implemented. No second OFF is dispatched. Later switch transitions can invalidate authority without detection. |
| S7 — durable recovery | **Partly corrected** | Durable arming, spent authorization, recovery-only restart, long shutdown supervision and delivery retry implemented. Final notification can precede a failed completion decision. |
| S8 — setup dialogs | **Corrected in the reviewed B setup path** | No delayed Enter or confirmation response. Arming precedes setup. Actual Windows behavior requires rehearsal. |
| S9 — admission | **Partly corrected** | Exact receipts, full UTC audit, schedule, session attestation and revalidation implemented. The operational rehearsal admission problem remains. |

## 2. Blocking defects and reproductions

### F1 — CRITICAL — OFF remains possible after explicit evidence of unexpected exposure

`tools/cal_check.py:88–116,139–145,236–270`  
`tools/cal_click.py:82–95,153–173`  
`tools/demo_reconcile2.py:231–346,370–378`  
`tools/cal_service.py:573–610`  
`tools/disable_row.sh:15–19`

**Original R129 S1 reproduction: corrected.**

I repeated the marked reservation, reported Buy Filled 1, signed long one, missing execution, and cancelled-zero account/database scenario.

| Evidence | Corrected outcome |
|---|---|
| Filled 1 and signed long one | Rejected — `signed exposure contradiction` |
| Filled 1 with the signed line removed | Rejected — `unmatched terminal fill` |
| Consistent completed trade control | Disable job generated |

The remaining problem is that the shared event replay ignores HOLD, additional safety faults and manual transitions. Recovery skips the ordinary HOLD-history check altogether.

I reproduced three additional cases.

| Scenario | Actual outcome |
|---|---|
| A12, otherwise idle R2 with `HOLD: unexpected exposure while idle` and held heartbeat | Disable generated and dispatch predicate cleared |
| C, valid unmarked manual acknowledgment followed by `additional safety fault: unexpected exposure while idle` | Both recovery SR samples accepted, disable generated and dispatch predicate cleared |
| C, marked trade, acknowledged manual HOLD, target settlement, signed zero, then `additional safety fault: unexpected exposure after close` | Recovery progressed from open to done, disable generated and dispatch predicate cleared |

The last case had matching terminal account and database observations, record and log digests, heartbeat flags and switch state. I also reproduced it with the entry arriving near D+60.

No toggle was performed.

These are actual strategy fault texts. `v37/FastEval50K.cs:2001–2022,3806–3813,5214–5249` establishes that they can represent ownership loss, including a nonflat callback or contradictory position observation that subsequently disappears from the current account views.

The stopped evaluator rejecting the fault afterward is too late to protect a position.

The A wrapper adds a separate weakness. It passes `- idle` directly to `prepare` without binding the accepted A7 or A11 run, build, module, audit and route-specific authority. The dispatch heartbeat check compares selected flags without checking its audit chronology.

**Smallest fix:** make the shared OFF predicate enforce the complete permitted history for each route, including the exact expected HOLD reasons and manual transitions. Any exposure or ownership fault must permanently veto automated OFF for this attempt. Revalidate the accepted run, build, module, switch, successful advancing audits and unchanged evidence at preparation and dispatch. Require explicit resolution of every outstanding order or execution observation.

This finding alone prevents both approvals.

### F2 — HIGH — Emergency shutdown can certify a regressed heartbeat and invalid switch history

`tools/state_eval.py:173–228,357–379`  
`tools/cal_service.py:397–410,430–449,526–589`

**Original R129 S2 reproduction: corrected.**

I confirmed that an old R2 with a newly present switch fails the scheduled emergency evaluation. Successor capture rejects the absence of a distinct post-enable startup. The no-start route refuses an attempted enable.

The saved `stale` case exits 3 without OFF. The separate `nostart` case exits 1 only through the affirmative pre-enable route, including inspection and an exclusive-lock check.

I then exercised a different R3 failure.

- Startup at 18:13:30.
- Valid current manual acknowledgment at 18:26:55.
- Successful active handoff samples.
- Watchdog stop at 18:28:30.
- Frozen completed heartbeat dated **18:15:00**, with held and manual flags true.

The emergency stopped evaluator returned **PASS, exit 0**.

I also inserted MANUAL OFF and another MANUAL ON after the accepted handoff. Recovery SR, disable preparation, dispatch and emergency stopped SE all passed.

The minimum accepted audit requirement currently applies to r1 and r2. Emergency settlement checks whether any manual ON exists and whether the switch is present.

**Smallest fix:** preserve the latest accepted active audit and transition evidence for R3. Require the frozen completed audit to cover both that audit and the applicable acknowledgment or booking. Require exactly the authorized switch history through shutdown. Reject any subsequent OFF, repeated ON, foreign transition or audit regression.

### F3 — HIGH — Intermediate database contradictions and lost protection can disappear

`tools/tabs_full.py:183–190`  
`tools/cal_service.py:332–358,485–498`  
`tools/cal_check.py:120–145,267–269`  
`tools/demo_reconcile2.py:253–309,347–378`

Every complete tabs job now produces a timed database observation. The live account monitor consumes the UI view and retains its order and execution history. It does not validate the associated database observation at each sample.

I supplied an otherwise valid terminal view containing an additional nonterminal database order. The monitor accepted `DEMO view flat 50603.20`. A later clean observation could supply the disable evidence.

I also reproduced a protection gap using a consistent strategy and database history.

- Both protective orders working.
- Protected coverage reported.
- Stop cancelled at 18:33:55.
- Target fills at 18:34:00.

The preceding active sample saw the protected position. The following sample saw the completed position.

| Predicate | Outcome |
|---|---|
| Active SR | `done` |
| `cal_done` | PASS |
| Disable preparation | Generated |
| CAL | RECONCILED |

The previous coverage remains valid internally because the cancellation check applies only while the replay ends with one execution.

**Smallest fix:** consume and compare every timed database observation. Retain unresolved contradictions across samples. Replay the protection state throughout the event interval, including between the last active sample and closure. Permit demonstrated closing/OCO transitions while rejecting an unexplained protection gap preceding closure.

### F4 — HIGH — Ordinary v37 timed exits are rejected

`v37/FastEval50K.cs:2587–2605,4724–4725,5207–5212`  
`tools/demo_reconcile2.py:310–346`  
`tests_i111/fixtures.py:45–75`  
`tests_i116/common.py:15–42`

The strategy records an exit decision before the timed submission. For the supplied successful FPX fixture, the corresponding message is of this form.

```text
exit (scheduled CT deadline 2026-12-15T18:40:01) checking FPX1_<signal> qty 1 signed 1
```

I inserted that one matching message between the accepted exit request and managed return.

| Input | CAL |
|---|---|
| Supplied complete synthetic FPX fixture | RECONCILED |
| Same fixture with the strategy's decision message | NOT RECONCILED |

Disable preparation also rejected the latter.

The generic unknown-event rejection catches the normal `exit (` message. Other legitimate decision and transient settlement messages need the same source-level audit.

**Smallest fix:** recognize the exact strategy decision grammar, bind it to the corresponding request and attempt, and require any transient wait to resolve. Retain rejection of unknown or uncertain outcomes. Add source-faithful positive fixtures containing the actual sequence of emitted messages.

The saved `timed` success does not establish compatibility with the timed production path.

### F5 — HIGH — Contradictory booking and exposure histories can reconcile

`tools/demo_reconcile2.py:290–378,738–776`  
`tools/state_eval.py:395–423`  
`tools/cal_check.py:127–138`

I confirmed rejection of R129's post-terminal Working callback, early settlement, early effective deadline, truncated `FP` and wrong child terms.

The following additional mutations nevertheless produced `RESULT: RECONCILED`.

- Commission HOLD timestamped before the FPX closing fill, with otherwise chronological lines.
- Duplicate execution-application messages after booking.
- A contradictory realized-model amount.
- An execution cash sequence of 999 without corresponding cash-event evidence.
- All protective coverage messages removed.
- All signed-position messages removed.

Several also passed disable preparation. Missing coverage and signed evidence were rejected there, demonstrating inconsistent acceptance criteria between the checks.

`v37/FastEval50K.cs:2475–2503,3424–3469,4868–4919` establishes the applicable execution, application, booking and commission-HOLD ordering.

**Smallest fix:** enforce a single source-consistent event sequence through active qualification, OFF and stopped reconciliation. Require the attributed application exactly once before booking, correct booking economics and cash sequence, the expected HOLD after booking begins, protection evidence and explicit final signed flatness. Preserve legitimate synchronous callbacks before managed return.

### F6 — HIGH — Stopped CAL can certify changed record or unexplained cash

`tools/demo_reconcile2.py:427–455,500–513,786–818`  
`tools/cal_service.py:283–287,430–449`

I changed the calibration record to invalid bytes during the second account observation. CAL still returned **RECONCILED**.

The corresponding stopped FLAT path rereads the record. CAL rereads the log and database but leaves the original record observation in force.

I also obtained RECONCILED with both final account reads reporting **$49,000.00** against the otherwise normal completed-trade fixture. A conflicting logged cash event and final account value could likewise reconcile.

`POSTING UNVERIFIED` is correct and must remain. It does not resolve a changed recovery record or unexplained balance discrepancy.

**Smallest fix:** bind the accepted stopped record and complete state inventory through both observations. Compare final cash, observed entry cash, logged cash evidence and terminal account history against the accepted B5 observations. An unexplained change requires unresolved settlement and an owner finding. Continue withholding posting-model certification.

### F7 — HIGH — Flat qualification can pass without the required session reconciliation and subsequent audits

`tools/state_eval.py:103–125,168–172,297–316,339–356`  
`tools/flat_steps.sh:38–55,64–73`  
`v37/RECOVERY.md:28–40`  
`reviews/R131_code_review_v37.md:1024–1039`

I obtained `flat_start` PASS with:

- No successful `session` reconciliation message.
- A contradictory session message reporting the wrong trading date and $51,565.08.
- Two evaluations taken 20 seconds apart using exactly the same two successful heartbeat audits.

The final example satisfies the evaluator's per-sample freshness constraints.

A5 and A11 take another state read after FLAT, but no bound establishes that both accepted audits actually occurred after the reconciliation. This matters particularly at rollover, given R131 §2.3.

**Smallest fix:** require the current run's successful session message with the correct date, cash, model, floor, daily result and status. Establish a reconciliation completion boundary, then require two advancing successful audits after it. Repeat after rollover. Bind the resulting audit and run evidence to the subsequent OFF authorization.

Apply the equivalent session requirement to B3.

### F8 — HIGH — Remaining installation UI paths can dispatch into a dialog

`tools/fp_5_remove_old_remove.py:417–449`  
`tools/install_next/stage.sh:10–13`  
`tools/install_next/outclear/output_clear.py:34–40,61–73`  
`tools/install_next/outclear/output_read.py:35–42`

The rewritten configuration and form-save jobs address S8's original problem.

However, the removal job still retries a failed UI Automation invocation using `click_input()`. An invocation can land before returning an exception. The fallback can therefore reach a changed window or a confirmation that has just appeared. Its cleanup also sends unscoped Escape.

The Analyzer Output helpers use coordinate clicks, global keyboard operations and an insufficiently scoped search for a visible Clear menu item.

These paths affect the initial legacy removal, the regression installation and A13.

**Smallest fix:** remove the second dispatch after an uncertain invocation. Bind menu operations to the verified originating control and popup. Reject foreground, window or modal changes before every operation. Leave unexpected dialogs untouched, including during cleanup.

I found no scheduled B/C call to the residual Close, cancellation, dialog-confirmation or manual-release tools. The unsafe OFF authorization remains the principal live-protection risk.

### F9 — MEDIUM — Installer can reuse stale derived evidence

`tools/install_next/install_next.sh:5,93–113,116–121,160`

The installer uses noclobber, but does not stop on every unsuccessful redirection.

For example, a pre-existing `05_mvid.txt` prevents the new `grep` redirection. The following `cat` and validation can consume the old syntactically valid file. The derived DLL hash file has the same problem. Failure to create the generated build-string script is also unchecked.

An incorrect DLL hash can reach the paper configuration replacement before the later snapshot comparison.

**Smallest fix:** require successful exclusive creation of each generated script and derived evidence file before reading or executing it. Derive the accepted hash and MVID directly from the successful current raw captures, and verify the preserved copies.

### F10 — HIGH — A failed B4 guard can be treated as a recoverable state-read outage

`tools/cal_service.py:37–47,303–311,412–428,485–501,585`

I supplied a completed monitoring worker with exit 7, the dispatch guard's failure status.

During B4-B5, `monitor()` recorded a failed SR, set `disputed=True` and started another reader. It did not initiate recovery.

The normal completion path does not consult `disputed`. A subsequent successful guard and SR can therefore allow ordinary continuation despite the observed guard failure.

The separate periodic guard reduces the opportunity for this case. It cannot establish that the earlier guard was clear.

**Smallest fix:** distinguish an ordinary transient SR transport failure from guard rejection, timeout or evidence failure. Make the latter immediately initiate C and retain any resulting authority uncertainty through dispatch and final disposition.

### F11 — MEDIUM — END can announce a completion that the service subsequently rejects

`tools/cal_service.py:615–666`

`finish()` publishes END before its final clock, interruption and completion checks and before closing the durable obligation.

I injected an interruption during successful END delivery. The completion notification was produced, followed by `intervention before completion`, with the obligation still open.

**Smallest fix:** durably establish the final disposition and corresponding pending notification together. Make delivery retry that recorded disposition. An unfinished finalization must leave an explicitly unresolved notification and journal.

## 3. Deadline and timing confirmation

The absolute scheduler arithmetic is correct for the reviewed 18:30 Chicago drill.

| Deadline | Verdict |
|---|---|
| 17:40 admission | Correct, subject to the admission and rehearsal qualification below |
| 18:15 confirmed ON | Correct |
| 18:25 B3 | Correct deadline, incomplete session qualification |
| 18:28 warning | Implemented as an alarm |
| 18:29:55 pre-drill OFF expiry | Implemented |
| 18:31 actual submission | Corrected — a reservation alone cannot satisfy it |
| Reservation +30 seconds | Corrected — execution and identified return checked |
| Entry +15 seconds | First-coverage deadline corrected, subsequent invalidation incomplete |
| Entry +600 seconds | Fill-derived deadline corrected, timed-exit grammar defective |
| Entry +640 seconds | Execution timestamp and late-discovery checks corrected |
| 18:43 B5 | Implemented, with outstanding evidence defects |
| 18:45 ordinary OFF | Implemented, also constrained by booking +50 |
| Booking +60 seconds | Actual shutdown Note checked |
| 18:52 B6 | Implemented |
| 18:54 recovery OFF expiry | Implemented |
| 18:55 final cutoff | Bounded protective attempt implemented, unresolved disposition retained |

The worker expiry checks now precede consumption of ready results. Monotonic time supplements Chicago wall time. The complete masking pipeline is bounded. Monitoring continues during recovery desktop work and through ordinary OFF inspection.

The revised sequential worker arithmetic agrees with `SUPERVISOR.md:62–66`.

| Phase | Configured worker budget | Available window |
|---|---:|---:|
| B1 through inspected ON | 1,905 s | 2,100 s |
| B3 | 344 s | 600 s |
| OFF and inspection | 25 s | 120 s |
| B6 | 350 s | 420 s |

**Operational feasibility remains unproved.** The controlling constraint is booking +50 seconds. Detection, two held heartbeat samples, any outstanding account scan, SE, a fresh terminal scan, guard checks, the 15-second switch and 10-second inspection share that window.

The Windows switch itself performs a fresh four-tab account read and two full strategy-grid audits. See `tools/fp_4_disable.py:129–132,195–238,345–397,419–428` and `demo_reconcile2.py:93–107,175–183`.

The configured maxima can exceed the booking window. The revised documentation correctly acknowledges this.

### F12 — HIGH — No independently authorized first operational rehearsal is provided

`tools/cal_service.py:360–383,451–474,642–654,672–683`  
`tools/RUNBOOK_cal.md:64–95`  
`SUPERVISOR.md:62–66`

Admission requires a prior measured rehearsal receipt on the identified build and loaded module. The dry run prints the plan only.

The package supplies no independent route for obtaining that first operational receipt. Running an actual calibration rehearsal on the qualifying DEMO account would change the frozen nine-order/five-execution baseline and could leave a recovery marker and commission HOLD.

**Smallest fix:** provide a separately reviewed and authorized rehearsal procedure using an isolated, representative simulation environment with independent baseline restoration and evidence custody. Bind the receipt to the actual build, module, supervisor and UI-job revisions. Exercise normal bracket settlement, genuine timed settlement, monitoring failures, delayed jobs and recovery without dialog responses.

Require measured worst-case timing with usable margin before issuing operational approval.

## 4. Changed verdicts and test evidence

**The documented changes in expected verdicts are justified for the supplied inputs.** The positive synthetic cases have important limitations.

I independently replayed the earlier state, reconciliation, runs and focused fixtures in memory.

| Suite | Confirmed result |
|---|---:|
| Original state and connection cases | 284/307 |
| Adapted state and connection cases | 307/307 |
| Original CAL harness | 22/26 |
| I111-adapted CAL harness | 23/26 |
| FLAT | 6/6 |
| Runs check | 31/31 |
| Earlier focused cases | 42/48 |
| Adapted focused cases | 48/48 |

The verdict changes are appropriate.

- The 23 original state differences retain the build-identity and incomplete execution-evidence rejections.
- The four original CAL differences remain justified.
- The three newly rejected I111-adapted CAL successes lack the now-required callback evidence.
- The two focused emergency changes lack scheduled evidence. The other four lack complete callback histories.
- All 19 original A3 transcripts are rejected. The five former successes contain rollback evidence and should fail.
- The five saved supervisor changes from exit 1 to exit 3 are conservative and justified. The connection case correctly loses its former OFF.
- Refusal of v35 staging, incomplete installer arguments and ID-only switch inputs is appropriate.

I also verified all 33 indexed `.before_i116` hashes, Bash and Python syntax, and the saved dry-run plan.

The 39 saved service scenarios provide useful evidence of scheduler behavior, including termination, restart, clock disturbances and delivery failure. They do not establish operational readiness.

In particular, `tests_i116/machine.py:25–68,101–104,125–180` couples simulated account changes to state-read progression and substitutes successful desktop operations. The synthetic timed fixture omits the real exit-decision message. The flat orchestration tests replace actual switches with mocks.

The new negative cases above should become permanent regression tests, including independently changing strategy, UI and database observations.

## 5. Runbook confirmation

| R129 §6 requirement | Verdict |
|---|---|
| Executable checklist commands | **Corrected** |
| Independent cash-event procedure | **Corrected**, subject to actual feed availability |
| Remove flat enable rollback | **Corrected** |
| Separate predecessor and partial-installation aborts | **Corrected** |
| Successor installation | **Partly corrected** — appropriate preservation and upgrade requirements documented, executable same-class migration still requires separate review |
| First eligible evening | **Corrected procedurally** — fresh qualification and authorization required |
| Align B and C with supervisor | **Partly corrected** — incorporate the remaining evidence, recovery, notification and rehearsal findings |

The owner-only residual route, prohibition on automated Close and confirmation, retention of the manual switch, and treatment of OFF as potentially cancelling protection should all remain.

## 6. Decisions and required corrections

### Decision A — v37 installation and supervised flat-account tests

**Not approved as delivered.**

Before installation and flat qualification:

1. Correct F8 and F9, covering dialog-safe installation operations and exclusive evidence handling.
2. Correct the A-route portions of F1 and F7, covering fault-aware OFF, accepted run continuity, session reconciliation and advancing post-reconciliation audits.
3. Negatively retest these changes through the actual wrappers and generated jobs.
4. Obtain the independently accepted v33 predecessor evidence and verify the installed reference archive, production dependencies and independent cash/account evidence source.

The supplied historical held v31 evidence cannot establish the required v33 predecessor. The actual Windows environment and installed reference archive were unavailable for this review.

R131's conditional approval of the **strategy** for the empty-schedule flat exercise remains intact. These tools can be requalified separately from the calibration supervisor.

### Decision B — Automated calibration

**Not approved, including on an otherwise approved strategy successor.**

Require all applicable A corrections, F1–F7 and F10–F12, followed by independent negative retesting.

The retest must demonstrate that a later ownership fault, intermediate database contradiction, lost protection, regressed emergency audit, changed switch history, guard failure or changed stopped record cannot authorize unsafe OFF or certify completion.

Then require the separately approved successor, its own installation and loaded-module qualification, both evaluation regressions, supervised flat tests and a successful independently authorized unattended operational rehearsal.

R131 continues to withhold calibration on v37. No calibration approval receipt should be issued on the supplied evidence.

**RESULT: NOT READY**