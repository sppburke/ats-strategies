# R110 — FastPass50K evening tools, third review

| Activity | Decision |
|---|---|
| Installation, 16:00–16:50 CT | **NO as delivered.** Three installation acceptance defects remain. |
| Flat-account tests after 17:00 CT | **NO as delivered.** Conditional approval after installation qualification and the state-checker corrections below. |
| First supervised one-micro calibration, 18:30 CT | **NO as delivered.** Incorrect stopped reconciliations and an unsafe residual Close invocation remain reproducible. |

These decisions assume the separate strategy review accepts the candidate build.

I worked read-only, offline and without other agents. I reviewed the tools and their operational counterparts, not the strategy implementation. All additional experiments used in-memory evidence and simulated controls.

## 1. R109 disposition

| R109 | Disposition | Assessment |
|---|---|---|
| 2.1 Analyzer output | **Partly** | The clear helper and stale-line demonstration are substantially improved. The runner still independently selects an unverified editor. |
| 2.2 NinjaTrader errors | **Partly** | Independent maxima correct the aggregation defect. Malformed records at the beginning of the interval can still disappear. |
| 2.3 Forward repair | **Partly** | Normal five-ending checks and completed progress reads improved. The rollover exception can conceal a missing job ending. |
| 2.4 v3 archival | **Corrected** | The documented record, six-line history, BOM restrictions and both destination checks are present. |
| 2.5 Shutdown and HOLD history | **Partly** | Original safety-HOLD and frozen-flag mutations rejected. Route selection, late evidence and damaged-record handling remain incomplete. |
| 2.6 Manual-path identity | **Partly** | The raw absolute-path predicate and full-log requirement are corrected. Identity counts remain insufficiently bound to delivered lines. |
| 2.7 Account reader | **Corrected** | Blank and padded accounts are rejected before filtering. ID syntax and explicit database averages are enforced throughout the populated readers. |
| 2.8 Cutoff and deadline | **Partly** | The December 16 session cutoff is corrected. CAL still treats the provisional submission deadline as the effective holding deadline. |
| 2.9 Execution and booking attribution | **Partly** | Original contradictory ID, price, gross and close-time mutations rejected. Execution signals and some chronology remain unchecked. |
| 2.10 FPX accounting | **Partly** | The original three-order case fails correctly. Order terms, retry chronology and malformed-outcome recognition remain defective. |
| 2.11 Residual Close | **Partly** | The database-visible late execution is caught. A late fill visible first in the Executions tab still permits invocation. |
| 2.12 Runbook | **Partly** | A3 timing, owner readiness and earlier SSH abort are improved. Abort completion and the automated Close fallback still require correction. |

### Verification evidence

- All **32 Python files** parse. All **eight shell scripts** pass Bash syntax checking.
- Reproduced the supplied **56 state cases, 26 reconciliation cases, 24 metadata cases and reader results** using in-memory adaptations of their harnesses. Results matched the supplied receipts.
- Verified the shared reader in all four consumers and both populated Close variants. Independently exercised whitespace and padded account fields on all four grids.
- The supplied ACCOUNT receipt passes **100/100** checks. The FLAT receipt's 15 failures concern the existing v3 record. The nine orders, five executions, flat account and $50,565.08 baseline remain supported.
- The archival check-only variant matches the production preconditions. The stale-output receipt demonstrates removal of an existing FastPass50K line.

**Staging:** The review copy of `target.env` selects v29. The operational `../install_1215/target.env:1–4` now selects v30, and its SHA256 matches both the staged source and archived candidate.

`eca9d9710ddbb6f888e731515db49d04a68dbf45786ff64eaae7e9516c504973`

Use the separately accepted build and its corresponding operational expectations. The current v30 staging comment still records calibration approval as withheld.

## 2. Remaining material defects

### 2.1 HIGH — Runner capture can lose the verified Output 1 boundary

`outclear_output_clear.py:30–58`  
`runner.py:148–175,499–508`  
`par_runner.py:797,1083–1090`  
`check_meta.py:46–54`

The clear helper verifies Output 1 correctly. The actual runner still chooses the first window and editor, performs an unverified clipboard operation and accepts the entire final capture when the original prefix disappears.

I simulated the following sequence using the actual capture and extraction predicates.

1. Output 1 contains an old build line.
2. The corrected helper clears it successfully, leaving two characters.
3. The runner captures that cleared Output 1.
4. Output 2 becomes selected before final capture and contains an earlier matching build line.
5. The current run contributes no build line.

Both evaluation queues produced **`META: OK`**.

**Smallest fix:** Use the corrected unique-window, selected-Output-1, editor and clipboard checks in the runner's initial and final captures. Require continuity of the cleared editor and reject an unexplained capture boundary change. Make successful capture attribution mandatory in metadata.

### 2.2 HIGH — The first malformed in-window log record can escape detection

`ntlog_count.ps1:13–22`  
`install_1215.sh:183–186`

The `$in` variable changes only after the complete timestamp, level and numeric category expression matches.

Consider a window beginning at 16:29.

| Record | Time | Contents |
|---|---|---|
| Previous valid record | 16:28:52 | Ordinary message |
| Malformed record | 16:30:05 | FastPass50K error with an invalid category field |
| Next valid record | 16:30:06 | Ordinary message |

Replaying the supplied expressions and transitions produced one window line, zero unparsed lines and zero relevant errors. The installer accepts those counts.

The independent maxima correctly preserve detected errors across both files.

**Smallest fix:** Parse the timestamp independently of the remainder of the record. Count a malformed record with an in-window timestamp as unresolved even when it precedes the first fully parsed window record. Reject unassignable records at the interval boundary when their exclusion cannot be established.

### 2.3 HIGH — Four successful endings cannot identify the missing forward job

`install_1215.sh:112–124`  
`fwd_env.sh:30–40`  
`fwd_chart_mode.py:96–114`

The rollover branch permits four successful endings without identifying which of the five jobs lacks its ending.

I exercised the actual installer acceptance conditions with synthetic repair logs.

| Repair evidence | Installer result |
|---|---|
| Five successful jobs, no warning | Accepted |
| Warning, four successes, missing final mode ending | **Accepted** |
| Warning, missing close ending, remaining jobs successful | **Accepted** |
| Warning, explicit final `[exit 8]` | Rejected |
| Warning, duplicate-chart diagnostic, final ending truncated | **Accepted** |

The last case includes both Live messages. The installer never requires the completed mode census or final `done` line.

**Smallest fix:** Capture each repair job's complete output before searching it. Remove the early `grep -q` from the warning producer pipeline. Require all five successful job endings, successful pipelines and the final mode census followed by `done`. Preserve exit 3 for successfully dismissed warnings.

The heartbeat preflight and progress-read corrections are satisfactory.

### 2.4 HIGH — Stopped settlement can accept the wrong handoff history

`state_eval.py:44–50,60–73,133–171,183–204`  
`RUNBOOK_1215_evening.md:27–32,42–43`

The checker infers the expected clean-stop route from whatever `MANUAL ON` evidence it encounters. It does not independently establish which route was authorized.

I reproduced the following.

| Evidence | Actual verdict |
|---|---|
| R2 empty-schedule run with an unexpected manual handoff and matching frozen flags | `stopped: PASS` |
| R1 frozen manual-HOLD heartbeat predating its actual manual handoff by ten minutes | `stopped: PASS` |
| R1 manual handoff with the switch already absent at shutdown | `stopped: PASS` |
| R3 commission HOLD followed by MANUAL ON, with frozen `manualHold=True` and no additional-fault line | `stopped: PASS` |
| Clean restart whose predecessor contains an entry submission | `clean_restart: PASS` |
| Proven stop with an extra malformed record line lacking `=` | `stopped: PASS` |
| Proven stop with a duplicate `rec.floor` | Exit 1 |

The R3 example also passed CAL reconciliation.

**Smallest fixes:**

- Supply an explicit expected settlement route for R1, R2 and ordinary R3. Require their respective HOLD histories, switch disposition and frozen flags.
- Require the frozen audit to follow the handoff or commission HOLD it purports to reflect.
- Recheck the predecessor's absence of reservations and submissions on clean restart.
- Reject malformed record lines. Classify record-only corruption as exit 3 after independent stopping authority has been established. Preserve exit 1 for unresolved authority or account identity.

Keep faulted manual intervention available through the emergency route.

### 2.5 HIGH — Identity counts can certify lines they never checked

`state_read.ps1:27–41`  
`state_eval.py:74–84,238–246`

The PowerShell path correction is sound. Its supplied receipt correctly rejects the other directory and other account.

The evaluator, however, requires only that the numerator equal the denominator. I obtained `handoff_ack: PASS` with a delivered MANUAL ON line and `id.manualOn=0/0`. I also obtained `flat_start: PASS` with a delivered startup and `id.startup=0/0`.

The overall log count remained correct in both experiments.

**Smallest fix:** Independently count the delivered startup, drill and MANUAL ON lines using equivalent predicates. Require each exported fraction to equal the corresponding delivered count in both numerator and denominator.

### 2.6 BLOCKER — CAL uses a provisional deadline and accepts impossible FPX chronology

`demo_reconcile2.py:325–352,377–404`  
`rc107_harness.py:52–63`  
Operational `../review_live27/RECOVERY.md:103,169–173`

The session cutoff correction works. The remaining problem concerns the holding deadline.

The operational recovery contract explicitly describes the submission-line deadline as provisional. An accepted entry execution establishes a fill-based deadline. The contract also identifies a separate `drill deadline CT` observation.

I reproduced these acceptances.

| Evidence | CAL result |
|---|---|
| Entry at 18:30:46, effective deadline 18:40:46, timed exit at 18:40:00.500 | **213 checks, RECONCILED** |
| FPX fill at 18:34, returned-order message at 18:40 | **213 checks, RECONCILED** |
| FPX outcome timestamped 19:23 despite an 18:50 stop | **213 checks, RECONCILED** |

The checker compares the FPX outcome with the provisional deadline. It never binds the particular FPX execution to that request.

**Smallest fix:** Retain the corrected December 16 15:30 cutoff. Validate the effective holding deadline against the accepted build's actual dispatch and execution contract, including the final deadline observation. Bind every timed FPX request, order and execution to that deadline and the actual startup-through-stop interval, applying the approved clock tolerance.

Add a delayed-entry fixture where provisional and effective deadlines differ materially.

### 2.7 BLOCKER — Execution attribution and booking evidence can still contradict the trade

`demo_reconcile2.py:361–366,419–452`  
`state_eval.py:260–280`

The execution regex captures the attached signal in group 7. `agrees()` never examines that group.

I exercised the complete B5, B6 stopped and CAL sequence.

| Mutation | B5 | B6 stopped | CAL |
|---|---|---|---|
| Closing execution's attached signal identifies another reservation | PASS | PASS | **RECONCILED** |
| Cash booking line timestamped 18:15 for an 18:30 entry | PASS | PASS | **RECONCILED** |

Separately, CAL accepted an entry return preceding the reservation, an execution observation timestamped before its fill and a cash line reporting execution sequence 1 for the two-execution trade.

The execution commission predicate also compares the log with literal zero without comparing that observation to the corresponding database commission. The harness's offsetting-commission case demonstrates this distinction.

**Smallest fix:** Validate the execution's attached signal according to the emitted entry and closing contract. Require the closing signal to identify this reservation. Bind entry return, execution observations and the cash booking to their actual events, checking the cash execution sequence and applicable clock tolerance. Send unexplained execution-commission discrepancies to stopped review.

Retain `POSTING UNVERIFIED`. Establishing the fee model can remain a separate decision.

### 2.8 BLOCKER — FPX order terms and retry eligibility have regressed

`demo_reconcile2.py:339–369,388–404,414–417,453–458`

The previous implementation's explicit requirement that every FPX be Sell 1 Market has been removed.

The current implementation counts distinct outcomes and matches returned orders, but does not establish whether another attempt was eligible.

| Mutation | Actual CAL result |
|---|---|
| Filled FPX Sell Limit | **213 checks, RECONCILED** |
| Second FPX after the first FPX already filled | **220 checks, RECONCILED** |
| Second FPX before the first order's cancellation | **220 checks, RECONCILED** |
| Retry four seconds after cancellation, without refusal evidence | **220 checks, RECONCILED** |
| Additional cancelled FPX Buy Limit | **220 checks, RECONCILED** |

The filled Limit and post-fill retry also passed B5 and B6 stopped.

Additionally, the initial outcome detector requires exact single-space separators. An extra `FPX2_<signal>  returned null...` with two spaces escaped detection and reconciled.

**Smallest fixes:**

1. Restore the explicit Sell 1 Market requirement for every FPX, including cancelled attempts.
2. Detect outcome-like lines broadly, then require successful strict parsing of each.
3. Require a second attempt to follow an independently established zero-fill refusal of the first, with the documented retry interval and no intervening closing fill or unresolved request.
4. Reject outcomes following an already established close.

The original three-orders-under-one-name defect is corrected.

### 2.9 HIGH — Evidence arriving after the stop line is silently discarded

`state_eval.py:151–160,183–188`  
`demo_reconcile2.py:305–310,339–356`

Both acceptance paths discard the remaining log after the matching watchdog stop.

I obtained B5 PASS, B6 stopped PASS and **207 successful CAL checks** after appending either an additional safety fault or an uncertain FPX outcome immediately after the stop line.

A shutdown can establish loss of submission authority while a delayed observation still requires investigation.

**Smallest fix:** Preserve the startup-through-stop interval for attributing ordinary activity. Separately inspect the remainder of the current account log for late faults, submissions, execution observations, FPX outcomes or another startup. Any such evidence requires unresolved settlement and renewed stopped reconciliation.

### 2.10 BLOCKER — A late execution visible in the tab still permits Close

`pos_close.py:21–28,227–267,302–307`  
`pos_close_close.py` and `pos_close_dryrun.py`, corresponding lines  
`RUNBOOK_1215_evening.md:63–83`

The second database read correctly blocks the original R109 example when the database already contains the late Sell.

I reproduced the remaining race using simulated controls.

| Evidence | Initial view | Immediate pre-press view |
|---|---:|---:|
| Positions | Long 1 | Long 1 |
| Basic Entry | Long 1 | Long 1 |
| Non-terminal orders | 0 | 0 |
| Executions tab signed balance | +1 | **0** |
| Database signed balance | +1 | +1 |

**The helper invoked Close once.**

The second tab view already contained the new filled Sell. Its execution rows are never compared with the database or the initial view.

I also obtained `RESULT: FLAT` with both displays Flat and a database execution balance of +1.

**Smallest safe fix tonight:** Exclude `pos_close_close.py` from tonight's route entirely. Retain the owner-operated Close with an immediate independent comparison of the complete order and execution history, signed database and tab balances, both position displays, account and contract against the stopped reconciliation. Any change requires renewed reconciliation.

Require signed exposure agreement for the already-flat and DRYRUN acceptance paths too. Keep `dialog_confirm.py` excluded.

The supplied flat DRYRUN receipt remains useful. It does not qualify non-flat invocation.

### 2.11 HIGH — Abort completion still depends on the branch taken

`RUNBOOK_1215_evening.md:10,39–40,54–62,68–79`  
`enable_row.sh:12,39–48`  
`disable_row.sh:10–15`

Moving the abort decision to 18:20 and using the SSH-only request is a material correction.

Two remaining cases matter.

- A long-running B2 or B3 desktop operation can still be outstanding at 18:20. The general sequential-step rule does not explicitly allow the abort procedure to interrupt that wait.
- If HOLD is acknowledged but `disable_row.sh cal_abort` subsequently fails, the 18:28 condition for owner intervention is false. The runbook does not impose the same explicit completion requirement on this branch as it does when neither protection succeeds.

C4 also initially instructs the operator to invoke the Close helper before describing the owner-operated exception.

**Smallest fix:** Make the 18:20 abort decision independent of outstanding commands. Once triggered, abandon calibration for the evening, preserve the original request timestamp and switch, and require completion of inspected ROW OFF, actual-instance shutdown and independent stopped reconciliation on every abort branch. Escalate a failed disable to the owner even after acknowledged HOLD.

Make the owner-operated residual Close the sole authorized route tonight.

## 3. Decisions for Tuesday 15 December

| Activity | Decision | Exactly what must change first |
|---|---|---|
| **16:00 installation** | **NO as delivered** | Correct §§2.1–2.3. Use the separately accepted source and matching operational target. Require fresh compilation, snapshot and MVID agreement, both loaded-build qualifications, complete log checks, both identical comparisons, fresh ACCOUNT reconciliation and successful v3 archival. |
| **Flat-account tests after 17:00** | **NO as delivered** | Complete installation qualification. Correct §§2.4–2.5 and the stopped-state portion of §2.9. Establish the clean format-9 baseline with all four December 16 dates, acknowledged R1 handoff, stopped reconciliation, locked release, empty-schedule R2 restart and second clean shutdown. |
| **18:30 supervised calibration** | **NO as delivered** | Complete the flat exercise successfully. Correct §§2.6–2.11, including effective deadline verification, execution attribution, FPX terms and retry chronology, late evidence, owner-only residual Close and unconditional abort completion. Confirm independent owner access before B2. |

Retain the planned long one-micro Simulation configuration, 40/80 ticks, ten-minute hold, `CostPerMicro=2` and both fee settings at −1. Preserve the commission-unverified HOLD and recovery marker through stopped reconciliation.

**Skip calibration if B3 has not passed by 18:20 CT.** An acknowledged abort HOLD protects against further strategy-authored activity while shutdown proceeds. The recurring row must still be verified OFF and the account reconciled.

The remaining false acceptances affect loaded-build qualification, shutdown history, actual trade attribution, competing liquidation requests and residual exposure. They prevent approval of the current package.

**RESULT: TOOLS NOT READY**