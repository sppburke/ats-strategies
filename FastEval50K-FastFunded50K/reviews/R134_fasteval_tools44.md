# FastEval50K tools confirmation review — I118

**Neither Decision A nor Decision B is ready for approval.** I118 corrects the original R132 exposure-fault reproductions, the original emergency heartbeat regression and the ordinary timed-exit grammar. I reproduced additional unsafe OFF authorizations and invalid settlement acceptances.

| Decision | Verdict |
|---|---|
| A — Installation and supervised flat tests of v37 | **NO — correct the remaining A findings first.** |
| A — Installation and supervised flat tests of v38 | **NO — same corrections, plus independent v38 staging support.** |
| B — Automated calibration with an approved successor | **NO — R123 B7 remains open.** |
| First unattended operational rehearsal | **NO — the new procedure is substantially improved, but execution remains unqualified.** |
| Calibration on v37 or v38 | **NO — independently withheld by R131 and R133.** |

I worked read-only, offline and without other agents. I exercised the event predicates, generated Windows switch logic, supervisor methods and reconciliation jobs in memory, using mocked UI controls and synthetic SQLite databases. I inspected the saved wrapper and service results. I did not execute the file-writing offline runner, operate NinjaTrader or contact either machine.

All file references below are relative to the review directory.

## 1. Disposition of R132

| Finding | Verdict | Confirmation |
|---|---|---|
| F1 — Unsafe OFF | **Partly corrected — CRITICAL** | The original exposure HOLD and additional-fault cases are rejected. A remaining dispatch interval and unresolved entry evidence still permit OFF. |
| F2 — Emergency shutdown | **Partly corrected — HIGH** | The original regressed frozen heartbeat and changed manual history fail. A later regression between two observed stopped states passes. |
| F3 — Database and protection | **Partly corrected — HIGH** | Intermediate database contradictions and the original early cancellation fail. Retained cancellation evidence before the first coverage report can escape. |
| F4 — Ordinary timed exit | **Corrected for the reported grammar defect** | The actual scheduled checking decision, attributed attempt, synchronous callbacks and resolved waits are accepted. A separate live-monitoring incompatibility remains. |
| F5 — Booking and exposure | **Partly corrected — HIGH** | All six R132 mutations fail. Additional contradictory execution and position histories remain acceptable. |
| F6 — Stopped CAL | **Partly corrected — HIGH** | The original record substitutions, inventory mutations, $49,000 balance and conflicting cash events fail. Unexplained commission economics can still reconcile. |
| F7 — Session and advancing audits | **Partly corrected — HIGH** | The active qualification requirements work. Continuity through stopped A and final qualification remains incomplete. |
| F8 — Installation dialogs | **Partly corrected — HIGH** | The cited Remove and Output operations are corrected. Other installation UI operations still lack sufficient dialog and origin checks. |
| F9 — Stale installer evidence | **Corrected for the reported cases** | Exclusive creation and current raw evidence checks address the stale-file reproductions. An ambiguous raw DLL capture remains possible. |
| F10 — Monitoring guard | **Corrected** | A completed monitoring worker returning 7 now immediately raises and permanently disputes authority. |
| F11 — Premature END | **Corrected** | The disposition and pending END are committed together before delivery. Interrupted delivery and restart preserve that disposition. |
| F12 — First rehearsal | **Partly corrected** | Separate admission, isolation, restoration, custody and timing requirements now exist. The isolated prerequisite qualification path remains incomplete. |

### R132 Decision A requirements

| Requirement | Verdict |
|---|---|
| Dialog-safe installation and exclusive evidence | **Partly corrected** |
| Fault-aware OFF, accepted identity, session and post-FLAT audits | **Partly corrected** |
| Negative retests through wrappers and generated jobs | **Partly corrected** — the tests exercise more of the real code, but substitute the actual toggle invocation and several prerequisite operations |
| Independent v33 evidence, archive, operating dependencies and cash/account source | **Corrected procedurally** in `tools/RUNBOOK_cal.md:13–22`. Actual evidence remains outstanding. |

## 2. Reproduction of earlier adverse cases

### R129 S1 and R132 F1

I repeated the marked reservation, reported Buy Filled, signed long one, missing execution and cancelled-zero account/database contradiction.

| Input | I118 outcome |
|---|---|
| Reported fill and signed long one | Rejected |
| Reported fill with the signed line removed | Rejected |
| Consistent completed trade | Preparation and dispatch predicate accepted |
| A12 idle exposure HOLD | Rejected |
| Unmarked emergency acknowledgment followed by an exposure fault | Rejected |
| Marked acknowledgment followed by target settlement and an exposure fault | Rejected |
| Same marked case with entry near D+60 | Rejected |
| MANUAL OFF/ON or a foreign transition after the accepted handoff | Rejected |

The shared replay in `tools/demo_reconcile2.py:248–294` is a substantial improvement. The original R129 S1 and R132 F1 inputs no longer authorize OFF.

The additional reproductions in §3.1 and §3.2 remain blocking.

### R129 S2 and R132 F2

The stale predecessor R2 with a newly present manual switch fails scheduled emergency qualification. Successor capture requires a distinct post-enable startup. The independent no-start route refuses an attempted enable.

I repeated the R132 emergency chronology.

| Event | Chicago time |
|---|---|
| Startup | 18:13:30 |
| Manual acknowledgment | 18:26:55 |
| Accepted active audit | 18:27:25 |
| Watchdog stop | 18:28:30 |

| Frozen audit | I118 outcome |
|---|---|
| 18:15:00 | Rejected |
| 18:27:24 | Rejected |
| 18:28:29 | Accepted |

The original R132 defect is corrected. The additional regression in §3.3 concerns evidence observed during OFF inspection.

### R132 F4 — Genuine timed settlement

I independently exercised the scheduled decision containing the strategy's actual message.

```text
exit (scheduled CT deadline 2026-12-15T18:40:01) checking FPX1_<signal> qty 1 signed 1
```

I also included the startup signed-zero observation, a legitimate `waiting for FPX1_<signal>` decision, execution application and final signed zero.

| Predicate | Outcome |
|---|---|
| Active completed qualification | PASS |
| `cal_done` | PASS |
| Generated disable preparation | Accepted |
| Bundled Windows dispatch predicate | Accepted |
| Stopped CAL | RECONCILED |

The correction agrees with `v37/FastEval50K.cs:2587–2605,4724–4725,4868–4919`. R133 §1.3 establishes that v38 retains the same emitted messages apart from its build identifier.

### Other R132 reproductions

The earlier cancellation gap, premature commission HOLD, duplicate application, contradictory realized model, unsupported cash sequence, missing coverage, missing signed evidence, stopped record mutation, heartbeat mutation, inventory changes and conflicting final cash are rejected.

The missing session, wrong date, wrong cash and reused audit pair are also rejected at the corrected active checkpoints.

I confirmed the F10 guard exception and exercised the F11 interruption, pending-delivery and restart tests with in-memory storage. The new F12 receipt revision and five timing-limit checks also passed their offline cases.

## 3. Remaining defects

### 3.1 CRITICAL — An exposure fault can arrive after the last authorization check and before OFF

`tools/cal_check.py:325–336`  
`tools/cal_click.py:191–231`  
`tools/fp_4_disable.py:318–343`

The generated job inserts `check_cal_click()` at `# SWITCH_FENCE`.

After that function returns, the program still queries the foreground window, Control Center, selected tab, click point, checkbox state and visible windows. It then obtains and invokes the toggle interface.

I executed the generated `switch()` function with mocked UI controls. I injected a strategy exposure fault on the first foreground query following the completed authorization check.

| Route | Fault inserted after authorization | Result |
|---|---|---|
| A12 | `HOLD: unexpected exposure while idle` | Mocked OFF invoked |
| C | `additional safety fault: unexpected exposure while idle` | Mocked OFF invoked |
| B6 | `additional safety fault: unexpected exposure after close` | Mocked OFF invoked |

In each case the new fault was already present in the strategy log when the mocked toggle was invoked.

The ordinary account view is obtained even earlier, before the full Strategies grid scan. A later position observation can therefore be absent from the account evidence used for authorization.

The supplied tests miss this interval. `tests_i118/flat_job.py:45–49` and `tests_i118/machine.py:193–214` execute the predicate and substitute the subsequent desktop action.

**Smallest fix:** resolve the intended UIA invocation and complete the potentially slow UI checks first. Perform the final independent authority, account, database, heartbeat, log and expiry checks immediately at invocation. Test changes during every remaining provider operation. If the platform cannot prevent an intervening exposure change from invalidating authorization, require a cooperating strategy/platform interlock before unattended OFF.

An OFF can cancel live protection. Detecting the fault in the following inspection is insufficient.

### 3.2 CRITICAL — A generic reconciliation message clears evidence of a possible entry fill

`tools/demo_reconcile2.py:374–405,493–535`  
`tools/cal_click.py:125–132`  
`tools/cal_service.py:685–716`

I constructed a marked emergency recovery with a returned entry, a cancelled-zero terminal callback, no executions and matching cancelled-zero UI and database evidence.

I inserted each of the following strategy observations separately, followed by `closing updates reconciled`.

| Additional observation | Handoff SE | Recovery SR | Generated OFF predicate |
|---|---|---|---|
| `waiting: position before entry execution` | PASS | Accepted | Accepted |
| `waiting: possible fill before entry execution` | PASS | Accepted | Accepted |
| `waiting: entry snapshot pending Filled, callback Cancelled` | PASS | Accepted | Accepted |
| `waiting: entry snapshot pending Cancelled, callback Filled` | PASS | Accepted | Accepted |

I also exercised the supervisor's recovery path with the first mutation. It accepted the cancelled account view and reached the disable queue boundary. I stopped the mock there.

These observations have substantive meaning in `v37/FastEval50K.cs:3814–3829,3951–3962,4283–4289,4328–4333`. In particular, `drillPositionSeen` records actual position evidence.

The replay reduces these observations to a common `closing` wait. A later generic reconciliation clears it without establishing the disposition of the reported position or fill.

The final replay permits a zero-execution cancellation without requiring any subsequent signed-flat observation.

**Smallest fix:** retain the specific outstanding exposure, fill, snapshot and callback observations. Require a matching attributable resolution. A cancelled-zero terminal report cannot independently resolve prior positive position or fill evidence. Unresolved contradictions must permanently veto automated OFF.

A later failed stopped CAL cannot protect a position against an OFF already dispatched.

### 3.3 HIGH — Emergency completion can discard a newer stopped heartbeat

`tools/cal_service.py:321–347,489–525`  
`tools/cal_check.py:73–81`

When monitoring observes a watchdog stop during OFF inspection, `monitor()` checks the attempted disable and accepted log prefix. It records the log and skips the remaining state and audit validation.

I reproduced the following sequence with the same R3, acknowledged manual switch and unchanged stop log.

| Evidence | Chicago time |
|---|---|
| Latest accepted active audit | 18:28:23 |
| Windows dispatch audit | 18:28:24 |
| Watchdog stop | 18:28:30 |
| First monitored frozen audit | 18:28:29 |
| Subsequent stopped frozen audit | **18:28:24** |

The two stopped observations had different heartbeat hashes.

The first was recorded as `stop observed while inspecting OFF`. The later regressed observation passed `runs_check` and stopped SE. The supervisor proceeded to stopped FLAT, which also accepted the supplied flat evidence.

I separately confirmed that an active pair whose first audit regresses behind the previous pair's completed audit can pass when its second audit advances.

**Smallest fix:** retain the latest successful observation across all samples, including workers finishing during OFF inspection. Bind the first observed stationary heartbeat, record, switch, gate and stop evidence to subsequent stationary qualification. Reject regression within or between consecutive read pairs.

### 3.4 HIGH — Retained loss of protection can be hidden by the first coverage report

`tools/demo_reconcile2.py:306–316,346–359,364–373,487–509`  
`tools/cal_check.py:124–138`

I took the completed target fixture and inserted the following sequence.

- Both protective callbacks Working.
- At 18:30:02.000, retained account evidence for the stop showing Cancelled, filled zero.
- At 18:30:02.100, the first protected coverage message.
- At 18:34:00, target fill and terminal stop cancellation.

The replay records a retained cancellation as a loss only if coverage has already been established. The later coverage check consults the earlier Working callback. Final reconciliation sees the matching terminal cancellation and accepts it.

| Retained stop state | `cal_done` | OFF predicate | CAL |
|---|---|---|---|
| CancelPending | PASS | Accepted | RECONCILED |
| CancelSubmitted | PASS | Accepted | RECONCILED |
| Cancelled | PASS | Accepted | RECONCILED |

The two pending-state variants also passed an intermediate active SR.

`v37/FastEval50K.cs:3919–3948` explicitly retains these observations to prevent higher fills and terminal evidence from being overwritten.

**Smallest fix:** incorporate retained observations into the current protective state from their first occurrence. A stale Working callback must never establish coverage over a later unresolved cancellation. Require source-consistent refresh and reject any unexplained loss before the actual closing execution.

### 3.5 HIGH — Ordinary asynchronous observations can initiate unnecessary manual HOLD

`tools/cal_check.py:125–145,193–228`  
`tools/cal_click.py:53–78`  
`tools/cal_service.py:356–393,571–582`  
`tools/tabs_full.py:141–149,192–210`

The account monitor compares the completed UI/database view with the most recently completed SR as though both observations represented the same instant.

I reproduced two ordinary progressions.

1. A valid protected long and its two working children appear in the account and database before the matching SR is published. The monitor reports `order without matching reservation` and sets `disputed=True`. The next matching observation passes, but the dispute remains.
2. During a legitimate timed exit, the entry and both protective children remain present, the scheduled FPX is Working, and the position remains long one. The account and strategy histories agree. `tabs()` rejects this as `unprotected or disputed long` because the one-execution branch requires exactly three orders.

The second example is a four-order protected long with an identified outstanding exit attempt.

The active SR also rejects an observation containing the authorized exit request before its managed return, and requires complete booking immediately upon observing the closing execution.

These cases matter because C's manual HOLD disables new authored exit actions. An unnecessary abort while long can eliminate the strategy's remaining timed-exit authority.

The positive service simulation explicitly waits for the matching SR before returning its synthetic account transition in `tests_i118/machine.py:167–174`.

**Smallest fix:** distinguish demonstrably attributable in-progress transitions from contradictions. Preserve timed observations and obtain the matching SR within the applicable existing deadline, withholding OFF throughout. Recognize the precise authorized pending FPX and bounded execution-to-booking interval. Preserve permanent rejection for genuine inventory, exposure and protection disputes.

Test independently advancing UI, database and strategy observations.

### 3.6 HIGH — Active authorization and stopped CAL still disagree on execution evidence

`tools/demo_reconcile2.py:295–346,450–469,530–535,909–927`  
`tools/cal_click.py:64–78,158–187`

I reproduced the following results.

| Mutation | OFF predicate | CAL |
|---|---|---|
| Remove the signed long-one observation, retaining final zero | Accepted | RECONCILED |
| Move the final signed zero after booking | Accepted | RECONCILED |
| Delay the entry Filled callback and corresponding database update by five seconds relative to execution | Accepted | Rejected |
| Target limit 25920.25, closing execution 25919.25, matching UI/DB and recalculated economics | Accepted | Rejected |

The below-limit target also passed `cal_done`.

The last two cases demonstrate that evidence already known to contradict stopped reconciliation can authorize OFF. The first two demonstrate incomplete strategy chronology.

`v37/FastEval50K.cs:4902–4933` performs exposure agreement before the applicable booking and protective checks.

**Smallest fix:** enforce signed entry agreement before protected coverage, and signed flat agreement after execution application and before booking. Move the fill/update time tolerance and target execution-price requirements into the shared active and dispatch predicates. Retain support for legitimate synchronous callbacks.

### 3.7 HIGH — CAL can reconcile unexplained execution commissions

`tools/demo_reconcile2.py:450–458,728–733,960–986,999–1009`  
`tools/cal_click.py:57–78`

The corrected stopped inventory and cash bindings reject the original $49,000 reproduction.

I then supplied a consistent execution callback, database row, UI commission and booking aggregate showing **$99.00 commission on the entry**.

The timed-exit fixture retained:

- Starting cash $50,565.08.
- Observed entry cash $50,564.14.
- Gross $7.00.
- Final cash $50,570.20.
- Implied total charges $1.88.

Both the generated OFF predicate and stopped CAL accepted the case. CAL printed the $1.88 arithmetic and `RESULT: RECONCILED`.

The reported commission evidence agrees internally but remains unexplained by the observed cash history.

I also obtained OFF authorization with final cash showing no charge despite the observed $0.94 entry debit. Stopped CAL rejected that case.

**Smallest fix:** cross-check observed entry debit, terminal cash and explicit nonzero execution commissions together before authorization and settlement. Where the evidence cannot establish a consistent explanation, preserve an unresolved owner finding.

Keep `POSTING UNVERIFIED`. No equal-split commission model should be assumed.

### 3.8 HIGH — Stopped flat qualification can abandon accepted session and state evidence

`tools/flat_steps.sh:71–105`  
`tools/state_eval.py:174–230,335–347,417–426`  
`tools/demo_reconcile2.py:600–605,623–635,684–700`  
`tools/manual_release.ps1:21–30`

A5 and A11 now establish a meaningful post-reconciliation audit boundary. The accepted evidence is carried into disable preparation.

The stopped A routes subsequently accept a new log digest without proving that the complete accepted active history remains its prefix.

Using the same R2 and an otherwise valid handoff/restart history, I obtained:

| Mutation before stopped qualification | Stopped SE | `runs_check` | Pinned FLAT |
|---|---|---|---|
| Remove the accepted R2 session message | PASS | PASS | RECONCILED |
| Change its confirmed cash from 50565.08 to 51565.08 | PASS | PASS | RECONCILED |

I separately introduced a manual file and invalid heartbeat bytes during the second stopped FLAT account observation. FLAT returned **RECONCILED**.

The same inventory omission affects unmarked emergency FLAT. The CAL inventory binding is conditional on `MODE=="CAL"`.

The gate also remains optional in the shared record and dispatch checks. I confirmed acceptance of a manual handoff with `files.manual.gate=0`. The real request creates that persistent gate, and `v37/RECOVERY.md:23,275` requires its preservation.

A10 checks heartbeat modification time while holding the instance lock, without comparing the heartbeat and record against the accepted stopped hashes.

**Smallest fix:** carry the accepted active history through A8 and A12. Bind the stopped record, heartbeat, gate, switch disposition, log and complete inventory through both FLAT observations, A10 release and A13 qualification. Apply the same protection to unmarked C and confirmed no-start reconciliation.

Require the persistent matching gate after a gated request, and reject its disappearance or replacement.

### 3.9 HIGH — Remaining installation UI operations can address unintended windows

`tools/sa_reopen_fastpass.py:11–35,55–59`  
`tools/fp_1_configure_v18.py:168–200`  
`tools/install_next/install_next.sh:182–185`

The rewritten Remove and Output jobs pass their reported modal, foreground, popup-owner and uncertain-invocation cases. I repeated those mock checks successfully.

The Analyzer reopen job still selects every window whose title starts with `Strategy Analyzer` and calls `close()` without verifying its role or modal status.

I supplied a mocked modal titled `Strategy Analyzer - Confirmation`. The script invoked its window-close method before subsequently failing the remaining-window test.

The configuration job also opens a context menu using a coordinate right-click, then searches all process windows for a visible `New Strategy` item without proving that it belongs to the originating grid popup.

I have not established that the real installed UI produces the particular mocked title. The selection defect is present in the script.

**Smallest fix:** verify genuine Analyzer window identity, ownership, enabled state and absence of modal windows before every close and menu operation. Bind the New Strategy command to a newly opened, uniquely owned grid popup using the same approach now employed by Remove and Output. Leave unexpected windows untouched.

I found no scheduled B/C invocation of a position Close, order cancellation, confirmation helper or manual-release job. The Analyzer window-close issue is distinct from closing an account position.

### 3.10 MEDIUM — Ambiguous current installer evidence can pass

`tools/install_next/install_next.sh:107–122,230–235`  
`tools/install_next/ntlog_count.ps1:8–16,33–43`

The original F9 stale-file failures are corrected.

Two residual evidence problems remain.

- The DLL hash selector accepts the first token of the first raw line. Two conflicting syntactically valid DLL hashes leave the first one selected. Comparing the preserved first two lines against the same raw capture does not resolve the conflict.
- A readable daily NinjaTrader log containing no records in the attempt window can return `log acquired: True` and zero errors, unparsed lines and boundary lines. The installer does not require positive evidence that the attempted run's log interval was covered.

**Smallest fix:** require one unambiguous DLL identity from the current capture before paper replacement. Require independently established coverage of the complete Analyzer attempt interval and reject an empty or unverifiable window unless affirmative independent coverage proves it was genuinely silent.

## 4. Rehearsal and timing

`tools/REHEARSAL.md:1–63` and `tools/lab_rehearsal.py:12–36` address the original circular admission problem substantially.

The following provisions are appropriate:

- Separate isolated account and desktop.
- Independent trial authorization and baseline custody.
- Restoration before each trial, with approvals and obligations retained separately.
- Exact build, source, loaded module, supervisor revision and transport hashes.
- Actual clock, representative UI and independent observation.
- Target, stop, timed, delayed, protection, dialog, recovery and restart exercises.
- Separate production approval following independently reviewed results.

The remaining procedural dependency is that `REHEARSAL.md:7–10` requires the same supervised A checks on the replica while prohibiting production paths and inherited overrides.

The supplied A installer and direct PowerShell wrappers still select production-specific paths in `tools/install_next/install_next.sh:6–14`, `tools/box_ps.sh:4–9` and `tools/flat_steps.sh:10–15`.

The lab entry point provides isolated B/C transports. A fully reviewed isolated method of performing or provisioning the prerequisite A qualification remains necessary.

**Severity HIGH.** Provide the lab-specific A execution or independently reviewed equivalent provisioning procedure, including acquisition of the actual loaded-module and flat evidence. Preserve the isolation restrictions.

### Timing limits

The new admission caps correctly reserve the stated minimum 10% margins.

| Measurement | Maximum |
|---|---:|
| B1 through inspected ON | 1,890 s |
| B3 | 540 s |
| Booking through inspected OFF | 45 s |
| Booking through actual stop | 54 s |
| Inspected OFF through B6 | 378 s |

Operational feasibility remains unproved.

The booking-to-OFF interval still includes detection, successful held audits, any outstanding account work, SE, a fresh terminal view, dispatch and inspection. The actual Windows switch performs the account scan and two Strategies grid audits.

No supplied evidence establishes those timings on the representative desktop. The corrected asynchronous monitoring path must also be included in the measurements.

## 5. Changed verdicts and test evidence

**The recorded verdict changes in `CHANGES.md` are correct for the supplied inputs.** I independently regenerated the comparison and the changed-file index in memory. Both matched the saved files exactly, including all 21 preceding-version hashes and corresponding current hashes.

| Suite | I116 agreement | I118 agreement | Changed verdicts |
|---|---:|---:|---:|
| Original state and connection | 284/307 | 271/307 | 14 |
| Earlier adapted state | 307/307 | 271/307 | 36 |
| Original focused | 42/48 | 35/48 | 9 |
| Adapted focused | 48/48 | 35/48 | 13 |
| Original CAL | 22/26 | 22/26 | 0 |
| Adapted CAL | 23/26 | 23/26 | 0 |
| FLAT | 6/6 | 6/6 | 0 |
| Original and adapted runs | 31/31 each | 31/31 each | 0 |

The stricter session, minimum-audit, route, execution-history and stopped-evidence requirements justify the changes. The transitions from unresolved to failed reflect missing mandatory evidence. Neither outcome confers completion authority.

The saved service comparison correctly identifies eight new cases and one changed previous case. `nostart` moves from exit 1 to exit 3 because the pre-enable account observation is incomplete. That change is justified.

The 47 saved service outcomes also agree with the reported distribution. The successful `clean` and `timed` controls remain useful.

The test evidence has three important limitations:

1. The positive service simulation coordinates account progression with SR publication.
2. The switch simulations invoke the bundled authorization predicate and substitute the actual toggle sequence.
3. The supervised A orchestration replaces setup, enable, reconciliation, release and removal operations with mocks in several cases.

The new adverse cases above should become permanent tests through the applicable wrappers, generated jobs and actual supervisor decision paths.

I also checked active Bash and Python syntax and independently matched both queue hashes.

## 6. Installation and build identity

The reviewed source hashes agree with the supplied files.

| Build | SHA256 |
|---|---|
| v37 | `6f4700027bd0ca797aa4bd30de9cff7b52f13207210076855251670202249949` |
| v38 | `550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf` |

`tools/install_next/pins.py:10–13` contains v36 and v37 only. The current selection supports v37. It cannot stage v38 as delivered.

**Prefer v38 for the next installation**, consistent with R133. Add its independently reviewed pin, explicitly select it, generate a fresh stage and repeat the identity, regression, installation and flat-route tests against that selection.

The renamed operational identities remain consistent. Legacy FastPass50K references used for migration are appropriate.

The separate instance locks remain material. Preserve the v33 receipt, old-state verification, exclusive old lock, source archive and repeated exclusion before A3 in `tools/install_next/place.ps1:13–41` and `tools/enable_row.sh:14–17`. A FastEval50K lock cannot establish exclusion of FastPass50K.

The fresh migration remains unsuitable for a subsequent same-class upgrade without the separate review already identified in `tools/RUNBOOK_cal.md:76–78`.

## 7. Decisions

### Decision A — Installation and supervised flat-account tests

**Not approved as delivered, for either v37 or v38.**

Before using the installation and qualification package:

1. Correct the final OFF authorization interval in §3.1.
2. Preserve accepted session, heartbeat, record, gate and switch evidence through stopped A, release and final qualification as described in §3.8.
3. Correct the remaining installation UI and evidence issues in §§3.9–3.10.
4. Negatively retest those changes through the actual generated invocation and affected wrappers.
5. For v38, add and verify the reviewed source pin and fresh selection.
6. Obtain the independently accepted v33 predecessor evidence, installed 3,853-row reference archive, reviewed production dependencies and independent account/cash recorder evidence specified in the runbook.

The conditional strategy approvals for empty-schedule supervised flat tests remain intact. Decision A can be requalified independently of the remaining calibration-only work.

### Decision B — Automated calibration with an approved build

**Not approved, including on an otherwise approved successor.**

Require all applicable Decision A corrections and the remaining defects in §§3.2–3.7. Establish continuous protection evidence, explicit resolution of every exposure observation, complete emergency audit continuity, correct asynchronous monitoring and consistent economics before automated OFF and final settlement.

Then require:

- A separately approved strategy successor addressing R133 §§2.1–2.4.
- Its own reviewed installation, identified loaded module, both evaluation regressions and supervised flat qualification.
- A complete isolated prerequisite qualification route.
- Independently authorized unattended rehearsal covering the corrected paths and actual worst-case timings.
- Separate operational approval bound to that exact evidence.

The owner-only residual route, prohibition on automated position Close and confirmation responses, continued protection while exposure is possible, single attempted OFF and mandatory verified shutdown and stopped reconciliation must remain.

The implementer's report overstates completion of all twelve findings. The corrections are substantial, but the demonstrated remaining OFF authorizations and incorrect completion evidence prevent approval.

RESULT: NOT READY