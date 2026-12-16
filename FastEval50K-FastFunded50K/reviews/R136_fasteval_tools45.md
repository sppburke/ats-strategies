# Decision A confirmation review — I120

**Decision A remains unapproved for both v39 and v38, even assuming the machine-only prerequisites are satisfied.** Prefer v39 once the remaining tool defects are corrected, consistent with R135.

The corrections substantially improve the installation and flat-test route. The original R134 adverse cases are now rejected on the corrected A route. Additional adverse cases still permit an unintended switch, an incorrectly scoped editor action and acceptance of inconsistent qualification evidence.

This review was offline and read-only, without other agents or trading-machine contact. I used in-memory fixtures and mocked desktop providers to execute the relevant production predicates and generated jobs. I did not modify the workspace.

## 1. R134 Decision A disposition

| R134 §7 item | Disposition | Confirmation |
|---|---|---|
| 1 — §3.1 final OFF authorization | **Corrected for owner mode** | A8 and A12 make no automated OFF invocation. The previous exposure-fault injection is refused. The owner procedure still has the evidence limitations below. |
| 2 — §3.8 stopped evidence | **Partly corrected** | Accepted session, cash, log history, gate, switch and stopped inventory receive substantially stronger checks. Heartbeat continuity remains incomplete before the stopped evidence is sealed. |
| 3 — §3.9 installation UI | **Partly corrected** | The Analyzer close and New Strategy popup cases are corrected. Editor identity and switch authorization remain incomplete. |
| 3 — §3.10 installer evidence | **Partly corrected** | Conflicting DLL hashes and genuinely empty log windows are rejected. Ambiguous interval, runner and module evidence can still pass. |
| 4 — negative retesting | **Partly corrected** | The new tests execute the generated OFF invocation. Several consequential desktop operations and the interactive owner response remain substituted. |
| 5 — independent build staging | **Corrected** | Both reviewed pins match, explicit fresh selection works, and changed or reused staging is rejected. |
| 6 — machine-only prerequisites | **Corrected in the runbook, operationally outstanding** | All four prerequisite categories are explicit. The predecessor continuity defect below remains relevant even with an accepted historical receipt. |

## 2. Reproduction results

I obtained the following results against the corrected code.

| Adverse case | Result |
|---|---|
| A12 exposure HOLD inserted during the first foreground query after authorization | Refused |
| A8 and A12 owner controls, both builds | Zero automated Toggles |
| Fault, position and expiry mutations across the generated interlocked provider sequence | All 210 vetoed |
| Corresponding owner-mode provider mutations across both builds | All 408 vetoed |
| Remove accepted R2 session or change confirmed cash to 51565.08 | Stopped SE refused |
| Missing persistent gate on the new flat routes | Refused |
| Introduce manual file and invalid heartbeat during second stopped FLAT observation | Refused |
| Change stopped record, remove gate or add unexpected DEMO inventory | Refused |
| Replace switch or gate, or change heartbeat or record during A10 | Release refused |
| Modal `Strategy Analyzer - Confirmation` | No Close invoked |
| Foreign, stale or ambiguous New Strategy popup | No command invoked |
| Conflicting DLL hashes | Refused |
| Empty, pre-existing-only, malformed, reversed or uncovered log interval | Refused |
| Reused stage, changed staged source or cross-build selection | Refused |

`runs_check` still accepts the missing-session and altered-cash examples when watchdog chronology remains valid. That is consistent with its narrower purpose. The separate stopped SE is essential.

I also confirmed syntax for 94 Python and 26 Bash files and the executable section A examples. I checked the supplied test results and change records. I did not run the complete file-writing offline driver under this read-only review.

## 3. Remaining defects

Paths below are relative to `tools/` unless otherwise indicated.

### 3.1 HIGH — An enable attempt can dispatch OFF or accept an uncertain invocation

`fp_3_enable.py:293–359,391–410`  
`enable_row.sh:18–28,42–53`  
`flat_steps.sh:87–90,110–116`

A3 and A11 use a bidirectional checkbox Toggle. They perform their final OFF-state checks before resolving the Toggle interface.

I reproduced four cases through the actual enable switch logic.

| Injected condition | Observed outcome |
|---|---|
| Checkbox becomes ON during interface resolution | **OFF invoked**, subsequently failed |
| New dialog during interface resolution | ON invoked before failure |
| Unreadable modality on an unexpected WPF window | ON accepted |
| Toggle changes the checkbox and raises an exception | Success reported |

The first case is a simulated state change during a provider operation. I have not established that NinjaTrader spontaneously produces that transition on the exclusive desktop.

The exception case is independently significant. The switch prints that the invocation may have landed, then permits subsequent observations to establish success.

The same unreadable-modality fallback exists in `fp_4_disable.py:294–308`. I obtained owner preflight permission with an unexpected confirmation window whose modal property could not be read.

**Smallest fix.** Resolve the invocation before the final target, state, foreground, dialog and expiry checks. Reject unreadable modality and uncertain invocation. Preserve the subsequent inspection for recovery evidence. If enable-only behavior cannot be assured, use a supervised owner ON or a cooperating direction-specific safeguard. Never retry an uncertain switch.

### 3.2 HIGH — The saved flat configuration is insufficiently verified before enable

`fp_2_press_ok_v18.py:233–251,290–300,315–335`  
`fp_3_enable.py:168–189,379–388`  
`state_eval.py:336–360`  
`../v39/FastEval50K.cs:993,1495–1496,1613–1623,3321–3322,3401–3409`

The configuration and save jobs verify the editor properties. The saved-row inspection and subsequent enables identify the account, strategy, contract and checkbox state without independently establishing the persisted flat-test settings.

This matters because `DrillOnly` defaults to false. With an empty schedule, the strategy emits no scheduled-drill message in either mode. The current settings log therefore cannot independently distinguish those configurations.

A failed property persistence or substitution of an identically labelled row could enable ordinary entry authority while satisfying the visible-row checks.

R135's conditional approval explicitly depends on fixed `DrillOnly=true`.

**Smallest fix.** Independently read back the exact saved disabled row before each enable, including `DrillOnly=true`, empty `DrillTimes` and the remaining approved settings. Preserve that evidence. Refuse an unavailable, ambiguous or changed configuration. A supervised readback is sufficient if the desktop cannot expose a reliable automated one.

### 3.3 HIGH — Editor ownership can change before OK is invoked

`fp_1_configure_v18.py:93–121,243–259,426–427`  
`row_setup.sh:35–39`  
`fp_2_press_ok_v18.py:99–127,303–337`

The initial editor discovery verifies the Control Center owner. The handoff to the save job preserves only PID and HWND.

The subsequent scope checks exclude the editor itself from modal checking and do not re-establish its ownership or runtime identity.

With otherwise valid editor contents and mocked property verification, I obtained `btnOk` invocation after both an owner change and a change to modal status.

**Smallest fix.** Carry the editor and Control Center runtime identities, owner and window role through the handoff. Recheck them during editing and immediately before the resolved OK invocation. Reject any discrepancy or unknown modality.

### 3.4 HIGH — A replacement or malformed heartbeat can become accepted stopped evidence

`state_read.ps1:18–25`  
`cal_check.py:31–39`  
`cal_click.py:221–242`  
`flat_state.py:47–65`  
`flat_proof.py:27–52,84–111`

The new evidence binding protects the stopped heartbeat after acceptance. The transition into that accepted state remains incomplete.

I reproduced the following on both v39 flat runs, with the stop inside the proposed authorization window.

| Mutation before stopped acceptance | Stopped SE | Seal | Bound FLAT |
|---|---|---|---|
| Same heartbeat bytes and audit, replacement file identity | PASS | Accepted | RECONCILED |
| Newer audit with replacement file identity | PASS | Accepted | RECONCILED |
| Newer heartbeat with an additional malformed line lacking `=` | PASS | Accepted | RECONCILED |
| Newer heartbeat missing its final LF | PASS | Accepted | RECONCILED |

The SR parser ignores lines without `=`. The file observer hashes the bytes without validating their complete grammar. The transition excludes heartbeat identity when allowing legitimate audit advancement.

The reviewed strategy writes a complete nine-field, LF-terminated heartbeat in place at `../v39/FastEval50K.cs:5453–5457`.

**Smallest fix.** Validate the complete raw heartbeat before interpreting it. Require nine unique expected fields, complete termination and no malformed or additional lines. Preserve the volume and file identity throughout each run. For a tied audit require the accepted complete observation. Permit a genuinely advancing in-place heartbeat.

### 3.5 MEDIUM — The owner acknowledgment does not establish timely OFF

`disable_row.sh:25–45`  
`cal_check.py:282,326`  
`flat_proof.py:102–111,131–143`  
`state_eval.py:179–204`

The wrapper limits terminal input, but the accepted receipt does not preserve or enforce the authorization deadline against the observed transition.

Using a local pseudo-terminal, I supplied `OFF` before the prompt appeared. The current terminal-read expression accepted it.

The supplied timing fixtures also produced these accepted outcomes.

| Checkpoint | Preflight expiry CT | Frozen audit CT | Stop CT |
|---|---|---|---|
| A8 | 17:15:00 | 17:19:40 | 17:20:00 |
| A12 | 17:36:10 | 17:39:50 | 17:40:00 |

Both stopped records sealed and reconciled. A delayed stop does not establish when the owner clicked. These outcomes demonstrate that the evidence cannot distinguish a timely action from a substantially later one.

**Smallest fix.** Require a fresh, run-specific acknowledgment issued after a successful prompt. Validate the audit and heartbeat receipts before prompting. Preserve the prompt, deadline, acknowledgment and observed OFF time. Require timely independent confirmation of the transition and an explicit bounded shutdown allowance. Leave uncertain cases unresolved.

### 3.6 HIGH — Contradictory loaded-module evidence can qualify

`install_next/install_next.sh:252–275`  
`install_next/check_meta.py:50–58`  
`install_next/pins.py:79–98`

The installer downloads the runner's `eval_output.txt`, then checks the independently captured `eval_output_verified.txt`. It never compares their reported build identities.

For both regression roles on both builds, I obtained `META: OK` with:

- A different valid loaded MVID in the runner capture.
- An empty runner capture and metadata reporting zero output lines.

A wrong MVID in the independent capture correctly failed.

The established distinction between the DLL file MVID and loaded MVID remains appropriate. This finding concerns contradictory observations of the **loaded** module.

**Smallest fix.** Keep the independent Output read as the seed authority. Require the runner capture and its metadata to be complete and consistent with that exact build, loaded MVID and Calculate setting before accepting either regression or qualifying the installation. Stop for independent resolution of contradictory captures.

### 3.7 MEDIUM — Analyzer interval and runner completion evidence remain ambiguous

`install_next/ntlog_count.ps1:67–93`  
`install_next/coverage.py:26–33`  
`install_next/check_meta.py:24–28,76–79`  
`install_next/install_next.sh:230–247`

The daily log reader discards milliseconds when emitting its window observations. Coverage accepts either endpoint and permits identical start and finish times.

I obtained successful coverage for a run ending at `16:02:00` whose only candidate entry was `16:02:00:999`. I also obtained acceptance with identical start and finish timestamps.

A separate independent log containing an unnamed level-three `Error on calling OnBarUpdate` passed when runner metadata omitted the error.

The runner predicates additionally accept `done=1 of 10` as completion of one job and accept contradictory `alive after wait: 0` and `alive after wait: 1` lines together.

**Smallest fix.** Preserve timestamp precision, require positive duration and affirmative evidence unambiguously inside the actual run. Apply consistent relevant-error classification. Parse unique, exact runner progress and shutdown records and reject contradictory or timeout evidence.

### 3.8 HIGH — The v33 migration can accept lost predecessor evidence

`install_next/install_next.sh:33–41`  
`install_next/pins.py:101–108,141–155`  
`install_next/place.ps1:13–29`  
`state_eval.py:416–425`  
`demo_reconcile2.py:634–646`

The historical receipt pins the old log and A11 audit. The record and heartbeat hashes are taken from the current migration observation. The legacy evaluator exempts v33 from the new gate requirement, and the placement inventory allows the gate without requiring it.

Using the same independently pinned synthetic v33 log, I reproduced:

- Missing persistent gate accepted by stopped SE, `runs_check` and migration binding.
- A different frozen heartbeat after the accepted A11 audit accepted by those checks.
- Legacy stopped FLAT returning `RECONCILED` with a missing gate and even when the gate and heartbeat were lost during its second observation.

The old lock and source-hash checks remain useful.

**Smallest fix.** Bind the independently accepted predecessor record, frozen heartbeat and persistent gate evidence to the migration. Require their presence and continuity during both legacy FLAT observations, under the old lock at placement and again before A3. If historical evidence cannot establish those facts, require independent predecessor reconciliation before migration.

## 4. Supervised OFF at A8 and A12

**The division of responsibility is appropriate for conditional supervised flat testing.** The corrected implementation does not establish atomic exclusion, and the runbook acknowledges that limitation.

| Stage | Required responsibility |
|---|---|
| Before permission | Tools verify the selected installation, accepted active run and audit, complete history, record, account inventory, database, heartbeat, switch disposition and UI target. |
| A8 specifically | Require the acknowledged A6 manual HOLD, original persistent gate and original manual switch. |
| A12 specifically | Require the clean R2 history, original persistent gate, no manual switch and no HOLD. |
| At the console | The owner independently confirms the exact connected account, empty queue, unchanged inventory and cash, zero signed exposure, no working orders or new fills, exact enabled row, current log and audit. |
| Physical OFF | Only the owner switches the identified row OFF once, while authorization remains valid, then acknowledges it. |
| After OFF | Tools independently inspect all 271 rows, establish stationary stopped SE, verify watchdog shutdown, bind the accepted evidence and reconcile the stopped account twice. |
| Subsequent steps | A10 alone releases the verified R1 switch under the exclusive lock. A12b and A13 repeat stopped reconciliation, including after disabled-row removal. |

Relevant implementation is in `RUNBOOK_cal.md:30–34,83–95`, `FLAT_1216_checklist.md:25–29`, `fp_4_disable.py:333–380,443–444` and `flat_steps.sh:93–139`.

Retain owner mode for these builds. The optional simulated interlock establishes no operational authority.

The owner must withhold OFF on any exposure, fault, changed evidence, unexpected window, uncertainty or expired authorization. Preserve the existing prohibition on automated rollback and repeated switch attempts.

The remaining deficiencies in §§3.1–3.5 prevent approval of the complete procedure as delivered.

## 5. Build selection and machine-only evidence

The independently verified source hashes are:

| Build | SHA256 |
|---|---|
| v38 | `550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf` |
| v39 | `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a` |

Both agree with their respective code reviews and the installation pins. I verified fresh staging in memory. No production stage was created or certified.

`RUNBOOK_cal.md:13–28,36–68` now explicitly requires:

1. Independently accepted Wednesday v33 installation, loaded identity and stopped flat-test evidence.
2. The independently retained installed v3 archive, its pinned normalized digest, 3,853 ordered rows and byte equality.
3. Reviewed production dependencies, Windows capabilities, guard, queue, clocks and evidence transport.
4. Independent continuous Simulation account and cash recording, including the frozen nine orders, five executions, zero exposure and USD 50,565.08.

These remain day-of requirements. The supplied fixtures cannot satisfy them.

## 6. Required changes before Decision A

1. Correct enable direction, modality handling and uncertain invocation.
2. Verify the persisted flat-only configuration before both enables.
3. Preserve editor identity and ownership through save.
4. Validate and preserve complete heartbeat evidence through stopped acceptance.
5. Make owner OFF authorization and timely confirmation independently verifiable.
6. Reject contradictory loaded-module captures.
7. Correct Analyzer coverage, error and runner-completion predicates.
8. Preserve independently accepted v33 state through migration and exclusion.
9. Retest these cases through the generated jobs and affected wrappers, including genuine interactive owner-response tests and the enable and save paths.

The current tests provide useful regression evidence. Their owner control substitutes terminal input at `tests_i120/test_flat.py:43–49`, and the installation fixtures substitute important desktop operations. Those limitations explain several missed cases.

After these corrections, repeat fresh v39 selection, both evaluation comparisons and the supervised empty-schedule qualification with the independently accepted machine evidence.

R135's conditional strategy approval remains intact. No calibration decision is included in this review.

**RESULT: NOT READY**