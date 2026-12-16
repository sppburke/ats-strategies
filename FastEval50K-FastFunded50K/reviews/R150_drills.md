**Do not run the kit as delivered.** I reproduced two failures that can leave the machine in the wrong state and several cases where the evaluators accept evidence that does not establish a successful drill.

I completed the review read-only, without network access or other agents. No workspace files were changed, and no box helpers were contacted.

## 1. Offline test results

I reran `bash drills/tests/run_all.sh` with the kit mounted read-only, temporary files in memory, and the real box helpers unavailable. I supplied the approved `log_grammar.py` from this review folder at the path expected by the evaluator.

| Suite | Result |
|---|---:|
| Static policy | PASS |
| Exit dialogs | 11/11 |
| Strategy state evaluation | 13/13 |
| Watch decisions | 17/17 |
| SQLite and account reconciliation | 9/9 |
| Watch end-to-end | 6/6 |
| Post-drill checks | 6/6 |
| Shell wrappers | 25/25 |
| **Total** | **8/8 suites, 87/87 cases** |

The supplied tests miss important failure paths. I exercised additional cases using their existing fixtures and stubs.

| Additional case | Actual result |
|---|---|
| Disconnect clicks successfully, then job times out | Exit 9, Simulation remains disconnected |
| Direct `nt_recover_drill.sh` invocation without consent, NT initially down | Exit 0, NT started |
| Safe exit sentence followed by unknown text | Yes pressed |
| Dangerous dialog text in the ninth text element | Yes pressed |
| Fault begins while watch is `ARMED`, without an entry | Accepted |
| Bracket interrupted, subsequently replaced, stop only `Accepted` | READY issued |
| Three failed state reads during D1 outage | No BLIND decision |
| D1 reconnect followed by another disconnect | PASS |
| D1 open past deadline, missing both the protection fault and deadline evidence | PASS |
| D1 failed HOLD request | `D1_OPEN_HELD` |
| D2 frozen heartbeat dated after its shutdown | PASS |
| D2 unexpected HOLD and `validated=False` heartbeat | PASS |
| POST with unrelated fourth cancelled order | RECONCILED |
| POST with inconsistent execution and order average prices | RECONCILED |
| POST with executions a day outside the recorded run | RECONCILED |
| POST with $55 reported commission and $1.88 inferred charges | RECONCILED |

These are offline reproductions. Actual NinjaTrader shutdown, provider-side bracket survival and Windows file-sharing behavior remain subjects of the drills.

## 2. Required fixes

The following are the changes I would require from this review. Keep the approved originals unchanged. Apply changes to the drill copies and update the corresponding fixtures.

### F1 — Isolate every test from the box

**`tests/test_wrappers.sh:178`**

The smallest exact fix is:

```diff
-DRILL_TEST_GUARD="$TD/guard_clear.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" \
+DRILL_TEST_T="$TD/T" DRILL_TEST_GUARD="$TD/guard_clear.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" \
```

I ran this substitution in memory with the inherited overrides removed. **All 25 wrapper cases passed.**

The present invalid-fee case exits during local validation, before dispatch. Its safety currently depends on that validation continuing to reject the input.

For protection against the same omission in future cases, my preferred equally small permanent change is to insert immediately after line 9:

```bash
export DRILL_TEST_T="$TD/T"
```

That covers the entire wrapper suite, including line 178. The watch and post suites already provide their temporary transport explicitly.

### F2 — Make D1 restoration part of the cut

**`drill_conn.sh:34–76`, runbook D1-6/D1-7**

The disconnect command currently finishes successfully with Simulation disconnected. Every failure after the click can also leave it disconnected. `CUT_DURATION_SEC` is never used by the script.

Replace the public `disconnect` operation with one `cut` operation. Retain `connect` as an independent recovery command.

1. Read and validate `CUT_DURATION_SEC` from that run's environment before any action.
2. After confirming the initial connected state, arm an EXIT cleanup **before dispatching the disconnect job**. Convert HUP, INT and TERM into exits through that cleanup.
3. Run the existing disconnect and verification block, then sleep the specified duration starting from confirmed disconnection.
4. In cleanup, poll status and reconnect Simulation when confirmed disconnected. Retry verification within a bounded recovery interval. Preserve the original failure status even when recovery succeeds.
5. Write `fault_ended.txt` only after successful verification. Record a separate failure marker if the cut or its intended duration was unsuccessful. A standalone recovery `connect` must not manufacture a successful drill.

The cleanup must account for a timed-out UI job still running remotely. An outer shell timeout alone does not establish that the click cannot arrive later.

Before allowing the cut, arm a separate bounded recovery job using the same Simulation-only reconnect routine, or require the owner to supervise an independent recovery route throughout. An EXIT trap cannot guarantee restoration after a killed controller or lost box access.

In `conn_state_drill.py`, remove `[:6]`, require exactly one Simulation menu item and identify its actual disconnect **Button**. Refuse ambiguous results. In `conn_disconnect_sim_drill.py`, require one visible, enabled button and remove the unconditional Escape after clicking.

**Regression tests:** timeout after the click, failed status reads, interrupted sleep, failed first reconnect and recovery after a delayed disconnect. Each must attempt restoration and must withhold a successful drill verdict when the intended outage was not established.

### F3 — Enforce D2 consent and recover on interrupted shutdown

**`nt_restart_drill.sh:34–38,63–117`, `nt_recover_drill.sh:20–101`, P2 and D2-0**

The existence test accepts an empty, stale or unrelated consent marker. The recovery script independently starts NinjaTrader without checking consent.

Use the same consent check in **both** wrappers, before any box action. Standardize on D2-0's timestamped marker and remove P2's `touch` instruction.

```bash
consent="$OUT/owner_restart_consent.ok"
today="$(TZ=America/Chicago date +%F)"
[ -f "$OUT/drill.env" ] || exit 3
[ "$(sed -n 's/^DRILL_KIND=//p' "$OUT/drill.env")" = D2 ] || exit 3
[ "$(sed -n 's/^EVENING=//p' "$OUT/drill.env")" = "$today" ] || exit 3
[ -f "$consent" ] && [ ! -L "$consent" ] || exit 3
[ "$(wc -l < "$consent")" -eq 1 ] || exit 3
grep -qxE "consented_ct=$today ([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]" \
    "$consent" || exit 3
```

Reject a future timestamp. Use `mkdir "$R"` for the fresh evening directory, failing if it exists. Create the marker exclusively after that evening's explicit consent. Make the standalone exit Python job refuse an unarmed invocation, with its authorization placeholder filled only by the checked wrapper.

Additional small changes:

- Make `restart` the runbook command. Remove the public `exit` path that intentionally leaves NT down.
- Acquire the existing shared recovery lock under `$W/results`, covering the complete restart. Require the controller service idle, active desktop, runner count zero, stop flag present, and a valid 64-hex DLL digest before exit.
- Arm cleanup before `nt_exit_drill.py`. On any ambiguous exit result, reprobe the process count. With verified zero processes, perform the consented recovery even if the exit job or offline state read failed. With unknown process count, alert immediately and do not launch a duplicate.
- Require successful transport and `job_ok` for start, stage and mode jobs. Never interpret a missing process-count field as zero.
- Require explicit evidence of NT reaching zero, a new process start time, unchanged nonempty DLL digest, runner still stopped, connected Simulation and successful offline state evidence for a **passing** restart. Recovery must continue when one of these evidence checks fails.

Remove `LOGIN`, the credential upload, `nt_login.py` and `secret_check.ps1` from the drill path. Have the owner complete login locally if prompted, then continue bounded stage polling. The present `put.sh` path transfers the credential file and cannot establish cleanup on every failure.

**Regression tests:** missing, empty, stale and wrong-evening consent on both entry points, exit timeout after NT disappears, offline read failure, missing DLL, already-running NT without exit evidence and failed stage jobs.

### F4 — Restrict dialog actions and private output

**`nt_exit_drill.py:21–34,44–49,67–78`**

Delete the preliminary automatic acknowledgment of any window containing `restart NinjaTrader`. Remove `[:8]` from the text enumeration.

Replace substring matching and the Yes/OK/Exit loop with:

```python
body = " ".join(str(t or "").strip() for t in texts if str(t or "").strip())
allowed = {
    ("Warning", SAFE_EXIT_TEXTS[0]),
    ("NinjaTrader", SAFE_EXIT_TEXTS[1]),
}
if (title, body) not in allowed:
    return "refuse", "unrecognized exit dialog"
if sorted(buttons) not in (["No", "Yes"], ["Close", "No", "Yes"]):
    return "refuse", "unexpected exit buttons"
return "press", "Yes"
```

Keep the existing forbidden-term check. Require a single new dialog and a unique enabled affirmative button. Replace dialog text, button lists and exception messages in output with a count and fixed verdict.

Also make these substitutions:

- **`close_announcement_drill.py`** — delete the last-button fallback and unconditional `w.close()`. Leave an unrecognized announcement for the owner. Require zero remaining announcements before reporting success.
- **`enable_drill.sh:46–52`** — invoke a drill copy of `conf_ok.py` only in the documented notice branch. Change `NOTE in t` to `[x.strip() for x in t if x and x.strip()] == [NOTE]`. Delete its four-tab preview. A clean enable proceeds directly to inspection.
- **D1-9/D2-10** — replace `fp_5_remove_old_remove.py` with owner removal followed by read-only `fp_5_remove_old_check.py`. The removal helper answers dialogs containing the substring `remov` and sends Escape to unknown dialogs.
- Remove arbitrary window titles, message contents, menu children and exception strings from the connection, announcement and chart jobs. In the drill row helper, replace the `Playback` exemption in `account_label()` with a generic other-account label.
- Remove direct unmasked `job.sh` examples from the runbook. Apply both required masks, check the transport result and final job status, and expose only allowlisted result fields. Keep masked strategy state reads as private evaluator inputs. Suppress `runs_check.py`'s malformed-line excerpt in reports and findings.

The existing DEMO-digit replacement does not ensure that arbitrary dialog text or other account names are safe.

### F5 — Make guards and job limits fail closed

**All box wrappers, including the reused PowerShell wrapper**

The current `if bash "$GUARD"` permits dispatch when the guard fails with an unexpected error. Replace it with:

```bash
bash "$GUARD"
guard_rc=$?
[ "$guard_rc" -eq 1 ] || exit 7
```

Apply immediately before each dispatch in multi-job operations. Refuse a new job if its full allowed runtime would enter a guard window. Bound `run.sh` locally as well as with `A7_TIMEOUT`.

Use a drill copy of `approved/rehearsal_fe/box_ps.sh`. Replace its obsolete scratch-directory assignment with:

```bash
T="${DRILL_TEST_T:-/mnt/data/orderflox-research/box/a7}"
```

Use the drill guard and mask overrides there too. Point the watch, restart and post wrappers to that copy.

I verified the ten delivered Python box jobs have valid first-line timeout headers. The available PowerShell payloads fit the limit, including the rendered state read at approximately **7,920** encoded characters and the new box state at **4,976**. The external restore and forwarding jobs were unavailable for independent verification. Check the first line of every staged job and the encoded length of every rendered PowerShell payload before dispatch.

### F6 — Preserve the actual chart and timer state

**`charts_drill.sh:27–42,69–161`, P4/P5 and both restoration steps**

`ATS_UPKEEP_QUIET=1` suppresses notifications. It does not pause any timer. The restart wrapper can additionally stop `ats-boxctl.timer` without restoring it.

Make the following changes:

1. Before closing anything, save the currently active `ats-paper-*.timer` and `ats-fwd-*.timer` unit names in `R/timers.before`. Stop only those units and verify their services are idle. Require the controller timer already inactive under P4 and remove the ad hoc stop in `nt_restart_drill.sh`.
2. On normal completion and every abort, restore the originally active timers with `systemctl --user start` and verify each. Preserve units that were originally inactive. Use a stubbed `systemctl` in tests.
3. Require the configured contract to resolve successfully. Delete the silent MAR27 fallback. Save the resolved paper and forward contracts in `R` and use those saved values for restoration.
4. Before closing, require exactly the expected paper indicator chart and the two expected Live capture charts, with their original contracts, intervals and indicator settings. Refuse unexpected duplicates. Save the workspace first if there are unsaved changes. In `chart_close_paper_drill.py`, refuse zero or multiple candidate windows and verify indicator identity before closing.
5. Do not use `fwd_chart_close.py KEEP=""` for status or verification until its read-only behavior is established. Use a read-only inventory instead.
6. Make the initial label digest mandatory, valid and write-once. A repeated close must not overwrite it. Attempt both chart restorations independently even if one verification fails.
7. Require the paper check's `INDICATOR=1` and `still open: False`, as in the 11 December recovery. Treat rollover warnings as unresolved. Require successful heartbeat command status and fresh, post-restoration ES and NQ evidence using the health checks in `ref/upkeep/fwd/fwd_morning.sh`. The present prefix match accepts stale or failed heartbeat output.
8. Write and verify `verified_nt_start.txt` atomically after successful D2 restoration, before printing success.

The chart tests presently accept `last_bar_ct=x`. Replace that fixture with actual timestamps and add missing digest, stale heartbeat, partial restoration and initially inactive timer cases.

### F7 — Qualify the correct trading-day baseline

**Runbook environment template, `drill_watch.sh:27–41`, `drill_reconcile.sh:75–80`**

Remove inline comments from the environment template. Both the shell reader and Python reader retain them as part of the values.

The runbook currently supplies the previous record's model and daily P&L to `clean_restart` before accounting for v43's `BeginDay()` at lines 5234–5246.

For an existing record with `lastEod < DAY`, calculate the expected startup values as follows:

```python
pre_floor = max(old_floor, min(old_confirmed - 2000.0, 100.0))
pre_confirmed = pre_cash - start_balance
pre_model = pre_confirmed
pre_day_pnl = 0.0
```

For the same trading date, retain the existing floor, model and daily P&L. Reject a future date.

Save the first `PRE ... -` snapshot separately and immutably. On the second PRE, compare the account history, IDs, terms, cash and expected rolled record before accepting the new baseline. Reinstate the original five-execution/nine-order history checks already present at `drill_reconcile.py:292–308` for PRE and verify subsequent reconciled history against its archive.

In P3 use the saved complete startup read for the relevant prior run with its run prefix. `diag_conn.py` scans the whole supplied interval. A complete post-D1 history can otherwise count the planned reconnect as a startup defect.

Validate all timing and numeric settings before publishing START, including `START_BY` still being in the future. Reject an enable operation without the current evening's active watch and START finding.

### F8 — Require a genuinely open, protected trade at injection

**`drill_eval.py:238–250,472–553`, `drill_watch.sh:108–117`, both fault wrappers**

The fault wrappers currently do not require READY. The evaluator accepts out-of-sequence markers after merely printing a note.

Change `fault_begin` to reject unless:

```python
st["phase"] == "IN_TRADE" and st["fault_ready"] \
    and st["entry"] and not st["exit"] \
    and not st["hold"] and not st["end"] \
    and not st["fault_started"]
```

Require the matching evening, drill kind and run ID in the wrapper immediately before dispatch. Have the watch acknowledge the pause after completing its current account job, avoiding simultaneous UI automation.

For fault qualification:

- Require **Working** on both legs, exact prices, quantities, actions, types, nonempty OCO equal to the entry execution ID, zero fills and no competing request.
- Save both protective order IDs at first qualification. Require the same IDs and terms through injection and afterwards, including a terminal bracket fill.
- Reset `bracket_seen`, `fault_ready` and the READY file whenever qualification is lost or a read is unusable.
- Require the current run's healthy advancing heartbeat and marked record matching the entry.
- Compare all new orders with baseline IDs. Reject any new FPX, including a terminal FPX absent from `nonterm`.
- Withdraw fault authorization at the actual strategy exit deadline. Reinstate R139's `LATE_EXIT` condition while still `IN_TRADE` if injection never occurred.

Require a genuine begin before accepting an end. Delete the synthesized `fault_begin` in `fault_sync`. Calculate elapsed time from the recorded UTC markers and enforce `FAULT_MAX_SEC` on `fault_end` as well as on ticks.

A fill before actual disconnection or NT shutdown makes the drill **not exercised**. Record and reconcile it separately.

### F9 — Prevent stale evidence and unintended HOLD requests

**`drill_eval.py:255–305,339–400,551–586`**

At the start of every account observation, clear:

```python
st["post_tf_ok"] = False
st["post_open_protected"] = False
st["flat_done"] = False
```

Clear `check_ok` and `check_rc` on an unusable state read and before evaluating a replacement verdict. Require a fresh state/account observation pair for completion. For D1 open handoff require the account view itself to have started at or after `EXIT_LATEST`.

I reproduced an open handoff at 18:45 using an 18:33 account view, despite an intervening failed read.

Additional changes:

- Move the D1 three-failed-state-read BLIND check before the `FAULT_ACTIVE` return.
- Require at least one complete advancing D1 heartbeat pair acquired inside the verified outage. Validate both samples' run, completion, held, manual, state, validation and recovery flags.
- At line 296, allow `D1_OPEN_HELD` only when `st["ack"]` is true. A failed request or exhausted acknowledgment attempts must end `HANDOFF_UNRESOLVED`.
- Delete the automatic `D2_UNRESOLVED_HANDOFF` request at lines 583–585. It currently operates even when the account is flat.
- Replace the phase-based `d2_stopped_hold` assumption with verified shutdown evidence. A refused exit dialog leaves a potentially running instance.
- In the watch's evaluator-error branch, permit the one fallback HOLD only after an enable attempt, record it as unresolved, and document that condition in the HOLD table.

Keep the single-request limit. Never automatically retry an uncertain manual request.

### F10 — Enforce the actual v43 observations

**`drill_state_eval.py:72–93,488–544`, matching checks in `drill_reconcile.py`**

The runbook's two primary D1 HOLD texts, marked format-9 record and ordinary graceful D2 shutdown text agree with v43. Tighten their acceptance predicates.

**D1**

- Require the adverse connection event during the intended fault, after entry. Accept adverse order or price status and the timer-first HOLD variant.
- Require the final reported and live order and price statuses all Connected with `deferred=False`. Invalidate an earlier reconnect on subsequent loss.
- Replace `.*manual reconciliation required` with the exact `AuditReconnect()` alternatives at v43 lines 6875–6913. Reconnect generation can exceed one. Require the diagnostic after the corresponding reconnect.
- If open exposure persisted through the protection timer, require the 15-second fault. If still open past the actual `drill deadline CT`, require the corresponding `exit wanted` and waiting-for-ownership evidence.
- Require zero authored FPX submissions, including null and uncertain returns, and no unauthorized cancellations.
- Make the 60-second cash fault conditional on booking and elapsed time. A server fill can be missing from callback replay.

**D2**

Reuse the existing `stopped --route d2 --expect-recovery True` chronology and heartbeat predicates for the offline shutdown snapshot. Compare that snapshot with the post-start record and heartbeat. Require no unexpected pre-exit HOLD or safety fault.

The ordinary successful route requires the same marked reservation, valid completed frozen heartbeat, graceful stop and verified disabled row. `d2_check` currently does not inspect the row.

A subsequent refused startup or observation-only startup is separate evidence requiring its own run, marker, shutdown and authority checks. It cannot inherit the ordinary D2 pass.

In both drills, GTC is the configured time in force. Whether NinjaTrader or Simulation preserves, cancels or fills the brackets is an observation to establish independently. v43's own `State.Terminated` does not issue a closing or cancellation instruction.

### F11 — Correct stopped reconciliation and arithmetic

**`drill_reconcile.py:185–188,433–524`**

Make these local changes:

| Location | Required predicate or replacement |
|---|---|
| 185–188 | Restore the named-order and named-execution requirements. Exempt only independently identified manual closing IDs, plus the existing accepted historical exception. |
| 433–434 | Require marker, submission and entry execution chronology on the scheduled trading date. Bound the entry by the actual dispatch and fault times. |
| 455–458 | Permit a fourth order only when it is the independently recorded owner/emergency closer, with its corresponding execution and authorized handoff time. Reject an unused fourth order. |
| 468–488 | Require `x[7] == xo[1]`, matching execution/order identities, closing quantity, action, Market type for the documented manual route, and no manual OCO. |
| 475–483 | Match the original protective IDs. For a target fill require `side_int * (x[4] - to[8]) >= 0`. |
| 489–494 | For each one-fill order require its database average `o[12]` to equal that execution's price. |
| 515 | Replace with `new_day = round(float(pre_snap["dayPnl"]) + gross - 2.0, 2)`. |
| 518–523 | Reject negative charges, missing posting evidence and disagreement with verified fees. Use a half-cent tolerance. Pass `CASH_ONLY` into POST and actually use `ENTRY_CASH`. |

For verified execution-reported fees, reconcile both executions' commissions and fees to the verified total. For cash-only fees require zero execution charges and the measured entry debit. Unverified posting must remain unresolved until independently established.

The manual-name exception must also be implemented consistently in a drill-only copy of `tabs_full.py`. The approved reader currently rejects a newly blank manual execution name. The SQLite fixture bypasses the real UI field validator.

Retain rolled floor, fixed start and correct dates. Derive the resulting status using v43 `NextStatus(profit, false)` at lines 5221–5232. Do not unconditionally write empty status.

Re-read and compare the complete installed 17-key replacement record before release.

### F12 — Separate recovery from a successful drill

**`drill_post.sh:65–124`, `drill_state_eval.py:567`, D1-8/D1-9 and D2-9/D2-10**

Before allowing `ALL CHECKS PASSED`, add a gate requiring an actual entry, valid fault evidence, successful drill-specific verdict and one of the accepted outcomes:

```bash
case "$KIND/$END" in
  D1/D1_FLAT|D1/D1_OPEN_HELD|D1/D1_OPEN_UNHELD|\
  D2/D2_FLAT_BRACKET|D2/D2_OPEN_PROTECTED) ;;
  *) ok=0 ;;
esac
```

Additionally require verified handoff for the open route, including independent evidence when automatic handoff is disabled. Reject unexpected HOLD, emergency, failed acknowledgment, missing fault, pre-fault closure and unresolved shutdown as normal drill passes.

Print the release argument only after a successful stopped verdict and all reconciliation checks. Return nonzero on unresolved post checks. Preserve recovery evidence on every route.

**Delete D2-10's instruction permitting manual deletion of `.manual` after abrupt shutdown.** It directly contradicts `RECOVERY.md` §6. A stationary heartbeat does not establish shutdown. Missing stop evidence, a different unresolved instance or failed release verification requires keeping the switch and marker, leaving the row disabled and withholding restart or record replacement.

Correct both emergency procedures to follow `RECOVERY.md` §4 in order:

1. Establish exclusive authority and inspect all orders, executions and signed positions independently.
2. Resolve outstanding entry, platform, FPX and protective requests. A pending cancellation remains live.
3. Only on explicit owner request for the emergency path, substitute the verified order ID into `order_cancel_any.py`, invoke once and verify the same ID's terminal disposition, fills and sibling.
4. Recompute residual exposure. Only with no competing orders may the dry run and explicitly requested Close proceed. A pending confirmation or uncertain outcome must never be retried automatically.
5. Verify flatness and absence of surviving orders again after owner switch-off.

The current close-first wording conflicts with `pos_close_close.py:232–234,247`, which expressly refuses outstanding orders.

## 3. Scope and reuse findings

**`DELTA_drills.md` is incomplete.** The basic row parameterization, dynamic post-ordinary baseline, short-side handling, planned-fault watch phases and removal of automatic rollback are justified.

I could compare fourteen of the nineteen listed copies against supplied source files. The original three connection helpers, announcement helper and paper-chart close helper are absent. Several external restore, transport and forward-chart dependencies are also absent. Their unchanged behavior cannot be certified from this folder.

The material undocumented or overstated changes are:

- Removal of R139's late-exit condition, including where the fault never occurs.
- Relaxation of blank-name validation across all PRE/POST orders and executions.
- Loss of the original baseline checks and trade-interval restrictions in the new reconciliation routes.
- Weaker posting and average-price verification.
- Replacement of the shared restart recovery lock and removal of the previous pending-recovery and controller-restoration handling.
- The assertion that the complete account reader remains unchanged.
- The assertion that the static suite verifies every privacy and box rule. It checks selected source patterns and cannot establish runtime behavior.

Record the actual changes and F1–F12 in DELTA. Generalized future dates, retained legacy calibration modes and cosmetic differences can remain notes. The fixed UTC−6 conversion and MAR27 assumptions should be documented as limiting the applicable dates.

I found **no direct automatic row-disable, order-cancel, position-close, manual-release or forced-kill path** in the delivered watch and post scripts. The drill enable helper's `desired=False` guard prevents its inherited rollback click. The additional HOLD and dialog paths identified above require correction.

## 4. Owner questions

`QUESTIONS_drills.md` covers most scheduling choices but is not complete or correctly framed.

| Question | Correction |
|---|---|
| Q1–Q5 | Keep the recommended two evenings, 18:30 entry, 90-second delay, 60-second cut and 30-second restart delay. Derive all dependent deadlines when entry time changes. |
| Q6 | Side is an owner choice. Verified fee settings are established facts from reconciliation. Remove the option to disregard an established posting model. |
| Q7 | Remove overnight unattended exposure as a normal completion route. Emergency tools require a genuine §4 need and a specific owner request. |
| Q8 | Automatic handoff is optional. Exclusive authority and §2–4 verification remain mandatory. |
| Q9 | Recommend deferring the optional observation-only startup. It changes the run and heartbeat evidence required for normal D2 reconciliation. |
| Q10 | Keep explicit same-evening consent. On an unexpected exit dialog, stop and report a fixed verdict. Any owner-directed departure from the planned shutdown becomes an exceptional observation. |

Add two owner decisions:

- **Availability and recovery access.** Recommend continuous owner presence through exposure resolution, with an independently usable emergency route during disconnection or NT downtime and local login capability.
- **Interrupted or unexercised drill.** Recommend restoring the workspace, reconciling the actual outcome and repeating on another eligible evening if the bracket closes before injection or the fault cannot be established.

Confirm workspace preservation before permitting the unsaved-workspace exit warning.

The owner's purchase decision remains separate. Passing these two drills establishes the observed fault and recovery behavior in the requested scope. Other R143 §5 item 4 observations, including callback overlap and collection contention, remain separate qualification evidence.

## 5. Completion criterion

Apply the required fixes, add the adverse cases above to the existing offline suites, and rerun them with isolated transports. No second kit review is necessary. The session can confirm the corrections from those tests and the specified evidence requirements.

The current kit has independently reproduced restoration, consent and false-pass defects. Those are sufficient to withhold readiness despite the green supplied suites.

RESULT: NOT READY