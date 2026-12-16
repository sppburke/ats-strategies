# R106 — FastPass50K evening tools review

**Flat-account tests — NO as delivered, acceptable after the installation and flat-state fixes below.**

**First supervised one-micro calibration — NO as delivered.** The stopped reconciliation and emergency confirmation still have blocking defects, independently of the v29 strategy review.

I worked read-only, without network access or other agents. I checked the operational copies as well as the supplied review files. I did not review the strategy implementation.

All 26 supplied Python files parse, and the shell scripts pass Bash syntax checking. I reproduced the 36 state-checker cases, both sets of Analyzer metadata cases and the reader tests using local, in-memory inputs. I additionally exercised the reconciliation and emergency predicates with controlled database rows, account views, logs and simulated controls.

## 1. R105 section 7 disposition

| R105 item | Disposition | Assessment |
|---|---|---|
| 7.1 Installation staging | **Corrected operationally** | The supplied `target.env` is v28. The actual installation directory selects v29, with the matching source digest. |
| 7.2 Row configuration | **Corrected** | Both templates retain the intended flat and calibration settings and pre-save readback. |
| 7.3 Installer and snapshot | **Partly corrected** | Step-5 checks, GUID validation, runner shutdown, capture requests and archival pipeline improved. Fresh output attribution and other acceptance pipelines remain incomplete. |
| 7.4 Analyzer metadata | **Partly corrected** | Required grid values and exact build-message comparison work. The runner can discard relevant log errors before inspection. |
| 7.5 State acceptance | **Partly corrected** | All supplied cases pass. Additional incorrect shutdown, settlement and execution-history combinations obtain PASS. |
| 7.6 Manual request and release | **Corrected** | The serialized request, exclusive instance lock and stationary-heartbeat release checks remain intact. |
| 7.7 Jobs and rows | **Corrected** | The documented interruption is enforced under optimized Python too. Acknowledgment and final inspection remain required. |
| 7.8 Complete account reader | **Partly corrected** | All four embedded blocks agree. The requested missing-value cases are covered, but contradictory zero-fill averages remain acceptable. |
| 7.9 FLAT reconciliation | **Partly corrected** | Frozen contract, timestamp, average and historical fee comparisons work for numeric evidence. Missing database fees still become zero. |
| 7.9 CAL reconciliation | **Partly corrected — BLOCKER** | Most R105 mutations are rejected. Incorrect schedule, closing attribution, FPX history and late faults can still reconcile. |
| 7.10 Cancellation | **Corrected for the original defect** | The initial terminal disposition is retained. The shared reader defect affects final acceptance. |
| 7.10 Residual Close | **Partly corrected — BLOCKER** | The documented dialog-count outcomes work. The confirmation helper still accepts inappropriate instructions. |
| 7.11 Runbook v6 | **Partly corrected** | Substantial improvement. Interrupted enable, missed-entry recovery and the independent emergency route still need tightening. |

### Staging and receipts

The operational `../../install_1215/target.env:2–4`, staged source and archived v29 candidate agree on SHA256:

`5fdb32ab7b989873014aba9575db603483c438317c058e0f793f757cab02921c`

Use that operational configuration. Do not copy the supplied v28 `target.env` back over it. The operational comment also records that calibration approval was withheld by the separate strategy review. My calibration decision below assumes the strategy eventually receives approval.

The 13:07 FLAT receipt has **104 checks and 15 failures**, all attributable to the old v3 record. The nine orders, five executions and $50,565.08 account baseline pass. Substituting the intended clean format-9 record in memory produced 104 successful checks.

The v3 capture rehearsal demonstrates the capture mechanism. Its 174 reported lines versus 348 downloaded lines are explained by doubled carriage returns in the downloaded file. It does not establish fresh v29 output attribution.

## 2. Remaining material defects

### 2.1 HIGH — An earlier Analyzer build message can qualify a later run

`runner.py:148–175`, `par_runner.py:797,1083–1092`, `check_meta.py:48–54`

The initial clipboard capture can return `None` or an empty string. The parallel runner also uses the entire final window when its initial contents are no longer a prefix.

I reproduced `META: OK` when the expected build message was left over from an earlier run and the current run contributed no build message.

Running capture jobs alone does not resolve this failure.

**Smallest fix:** Require a successful initial capture, a successful final capture of the same editor, and an established boundary between them. Reject prefix loss or an ambiguous initial capture. A positively verified cleared Output window before each attempt is also suitable. Record the boundary success in metadata and require it in `check_meta.py`.

### 2.2 HIGH — Relevant NinjaTrader errors disappear before metadata acceptance

`par_runner.py:706–709,1097–1099,1139–1140`, `check_meta.py:72–75`

The runner filters strategy lines using a name followed by `/`, then retains only the first 30 candidate errors.

I reproduced both of these incorrect acceptances through the actual filtering predicates.

| Input | Result |
|---|---|
| The `Strategy 'FastPass50K': Error on calling ...` form used by `cm105_t.py` | Discarded by `own_lines`, followed by `META: OK` |
| Thirty unrelated warnings followed by a FastPass50K error | Error truncated, followed by `META: OK` |

Missing `ntlog_errors` also passes.

**Smallest fix:** Count relevant errors over the complete, unfiltered log interval before attribution filtering or truncation. Require successful log acquisition and zero relevant errors in metadata. Preserve counts without printing sensitive log contents.

### 2.3 HIGH — The installer still accepts failed producers and old rebaseline evidence

`install_1215.sh:62–63,104–117,162–168,185–189,205–221`

The corrected step-5 and runner-stop pipelines are satisfactory. Other acceptance paths still discard pipeline status. In particular, the comparison commands can fail while a matching receipt remains available to `grep`.

Step 12 accepts any matching `READY TO REBASELINE` line in an existing file. The operational `12_reconcile.txt:1–3,10,38–40` is the 08:34 reconciliation with **eight** orders, preceding the accepted ninth manual order.

**Smallest fixes:**

- Check each acceptance command's complete status before consuming its output, including both comparisons. Require fresh comparison receipts.
- Before archival, obtain a fresh account-only reconciliation against the nine-order, five-execution baseline, zero exposure, zero outstanding orders and $50,565.08.
- Require the expected successful job ending and exactly the intended same-account v3 record and log before moving them.

The old receipt remains useful historical evidence.

### 2.4 HIGH — Shutdown chronology and settlement are still insufficiently checked

`state_eval.py:68–87,103–142,184,226–230`

I reproduced the following results.

| Mutation | Actual verdict |
|---|---|
| Frozen dispatch before shutdown, completed audit ten minutes afterward | PASS |
| Frozen heartbeat preceding this run's startup | PASS |
| Stop timestamp later than the box samples | PASS |
| Clean stop with changed confirmed, modeled or daily profit | PASS |
| Clean stop containing a reservation and entry submission in its history | PASS |
| Marked stop carrying a marker from another trading date | PASS |
| Otherwise established shutdown with an incorrect record date | FAIL, exit 1 |

Only the dispatch time is compared with the stop line. The clean-stop branch checks four settlement fields instead of the complete baseline. The carried marker's date is captured but unused.

**Smallest fix:** Enforce chronological startup, watchdog, frozen dispatch, completed audit, shutdown and acquisition times. Require completed, internally consistent heartbeat evidence for ordinary settlement. Apply the full clean or marked baseline checks, validate the carried date and restrict reservations to the interval ending at shutdown.

For this exercise, any reservation or submission on a purported clean run requires separate resolution. Keep authority evidence separate from settlement failures so an established shutdown with a damaged record can correctly return exit 3.

### 2.5 HIGH — Masking can defeat account identity and incomplete logs can pass

`state_read.ps1:13–19,29–36`, `box_ps.sh:8`, `state_eval.py:103–116,188–193`, `demo_reconcile2.py:313–325`

I obtained `handoff_ack: PASS` after substituting another DEMO account's manual path and applying the normal receiving-side mask.

I also obtained `RECONCILED` with the CAL log belonging to another DEMO stem. The reconciliation checks the number of logs but does not match the filename and raw startup account to `ACCOUNT`.

Removing a safety-fault line while retaining the original `log.count` also produced `cal_done: PASS`.

**Smallest fix:** Establish raw account, switch-path and log identity on the box before masking. Export explicit match results. Require the CAL log stem and startup account to equal the selected account. For tonight's full-log SR reads, compare the delivered line count with `log.count` and reject incomplete evidence.

### 2.6 HIGH — Contradictory zero-fill orders can be certified terminal

`tabs_lib_block.py:97–112`, `order_cancel_any.py:208–228`, `demo_reconcile2.py:264–265,359–364`

A cancelled protective order with zero cumulative fills and a positive average is accepted.

I reproduced:

- `RESULT: TERMINAL` with a cancelled zero-fill stop displaying a positive average.
- `RESULT: RECONCILED` and `POSTING CONSISTENT` when the database contained the same contradictory average.

That is material evidence of a possible unresolved fill before residual Close.

Whitespace-only names and protective OCO values also survive the shared reader.

**Smallest fix:** Reject a nonzero average with zero fills on these drill orders, including cancelled siblings and FPXs. Strip and validate required attribution fields. Apply the same rule to database evidence and regenerate every embedded reader and populated Close variant.

### 2.7 HIGH — Missing database fees can certify the frozen baseline

`demo_reconcile2.py:208–210,239–242,387–393`

Replacing an archived database commission of zero with SQL `NULL` still produced **104 successful FLAT checks**. The `or 0` conversions erase the distinction between recorded zero and unavailable evidence.

**Smallest fix:** Require explicit, finite numeric commission and fee values before comparing them with the frozen archive, UI commission or posting model. Preserve missing evidence as unresolved.

### 2.8 BLOCKER — CAL is not bound tightly enough to the scheduled trade

`demo_reconcile2.py:282–306,313–337,345–364`, `state_eval.py:216–224`

The ordinary target, stop and FPX controls reconciled successfully. The following mutations also reconciled.

| Mutation | Actual result |
|---|---|
| Reservation, submission, entry and exit shifted to 18:15 while authorization remains 18:30 | RECONCILED |
| Protective terminal timestamps before the entry | RECONCILED |
| Entry order timestamp 58 seconds after its fill | RECONCILED |
| Log reports Stop loss at a different exit price, database and UI show Profit target | RECONCILED |
| Run log lacks the closing and commission-HOLD messages | RECONCILED |

The 60-second comparison is relative to a submission whose scheduled time is never established. The closing log and actual closing execution are checked independently.

**Smallest fix:** Require the exact scheduled authorization and bind reservation, cutoff, submission and execution chronology to the 18:30 CT exercise. Apply an explicit clock tolerance consistent with the independently approved provider timing. Check protective and closing chronology, and match the booked closing name, entry price, exit price, gross and modeled result to the actual executions.

Recheck the expected commission HOLD over the complete stopped interval.

### 2.9 BLOCKER — FPX and fault history can escape final reconciliation

`demo_reconcile2.py:282,313–344`, `state_eval.py:118–142,210–224`

The corrected null and uncertain checks work for the expected signal. They search only for that signal.

An additional uncertain FPX carrying another reservation signal was ignored and the trade reconciled.

I also reproduced the complete following sequence:

1. B5 `cal_done` passes.
2. An `additional safety fault` is logged.
3. B6 `stopped` passes.
4. CAL returns `RECONCILED` and `POSTING CONSISTENT`.

The normal execution-count branch also contains the entire log inspection. With one open entry and no exit, the emergency evidence collector skips the run log and FPX accounting altogether.

**Smallest fix:** Parse the complete startup-through-stop interval independently of execution count. Extract every actual FPX outcome first, then validate signal, identity, attempt count, terminal disposition and executions. Reject unidentified attempts and any additional safety fault from ordinary acceptance. Retain this evidence for one-sided emergency reconciliation.

### 2.10 MEDIUM — Posting consistency can still be overstated

`demo_reconcile2.py:381–394`, `RUNBOOK_1215_evening.md:41–43`

The corrected $8 commission example now returns `POSTING UNVERIFIED`, as intended.

However, I obtained `POSTING CONSISTENT` with offsetting positive and negative execution commissions, and separately with missing commission evidence. A typed entry cash value and stable final cash also cannot establish the intermediate posting sequence.

**Smallest fix:** Require each individual fee component to be explicitly zero for this cash-only classification. Require preserved entry and closing posting evidence, including their chronology, before issuing `POSTING CONSISTENT`. Otherwise retain `POSTING UNVERIFIED`.

This need not prevent an independently identified calibration trade from being reconciled. It prevents promotion of an unverified fee model.

### 2.11 BLOCKER — The confirmation helper can authorize an unrelated order

`dialog_confirm.py:33–59,61–74`, `pos_close.py:237–275`

The improvements to missing and multiple dialogs work. Simulated Close tests returned exit 2, 3 and 2 for zero, one and two dialogs respectively. DRYRUN rejected open orders.

The confirmation helper, however, does not independently establish that the proposed action is a Close of the selected account.

With matching simulated handles and expected text, it pressed Yes and returned `CONFIRMED` for:

- A prompt containing no account.
- A Buy instruction for two MNQ contracts.
- A prompt naming another literal account.
- The actual Buy Limit wording recorded in the morning's manual-order receipt.

It checks the supplied owner against the current owner without establishing that this is the originating Basic Entry window. A temporarily hidden original dialog can also reappear and still obtain `CONFIRMED`.

Additionally, an exception during invocation or initial dialog inspection can enter the `finally` block with `pending=False` and close the Basic Entry window after an uncertain press.

**Smallest safe fix tonight:** Exclude automated affirmative confirmation from the recovery route. Establish the independently supervised manual route before enabling calibration.

For subsequent helper qualification, require a demonstrated exact Close-message format, the raw selected account, correct action and residual quantity, originating Basic Entry owner and continued absence of competing orders. Mark the operation uncertain before invoking, preserve windows on ambiguous outcomes and verify disappearance again in the final window enumeration.

The flat DRYRUN receipt does not qualify a non-flat Close.

### 2.12 HIGH — The runbook still permits incomplete recovery decisions

`RUNBOOK_1215_evening.md:22,39–48,52–78`

Four operational changes remain necessary.

1. **Uncertain enable.** Require a successful full ON inspection before continuing with any possibly enabled row. A failed OFF inspection that prints an enabled row does not establish every other row's disposition. If qualification cannot be completed, secure and verify shutdown.
2. **18:25 abort.** Preserve the request timestamp and establish acknowledged HOLD or definitive shutdown. An outstanding UI job or blocked confirmation can prevent timely disable. Do not treat request creation as protection.
3. **Missed entry.** Require fresh independent order, execution and position checks after shutdown. A clean-looking heartbeat cannot exclude a submitted or late-filled entry. Any reservation, submission or uncertainty invokes C.
4. **Emergency completion.** Require inspected ROW OFF and verified shutdown before final stopped reconciliation and release, including when cancellations alone restored flatness. Explicitly provide for independent reconciliation if emergency manual orders have blank attribution or ordinary CAL assumptions fail.

Use unique evidence filenames for repeated emergency reconciliations. `reconcile.sh:16` currently overwrites attempts made within the same minute.

## 3. Decision for tonight

| Activity | Decision | Required first |
|---|---|---|
| Installation qualification | **Conditional** | Use the staged v29 digest. Correct §§2.1–2.3. Obtain fresh installed compilation, disk and runtime MVID agreement, both metadata passes, both identical comparisons and verified v3 archival. |
| Flat-account tests | **NO as delivered** | Complete installation qualification and §§2.4–2.7, plus the applicable enable and shutdown instructions in §2.12. Start the flat exercise after the 17:00 CT reopen. |
| First supervised calibration | **NO as delivered** | Complete the flat exercise successfully, correct §§2.8–2.12, and establish dependable independent recovery before enabling the scheduled row. |

For the flat exercise, retain the $50,565.08 baseline, all nine historical orders and five executions, the four December 16 record dates, acknowledged manual handoff, stopped reconciliation, exclusive-lock release, empty-schedule restart and second clean shutdown.

For calibration, retain the planned long one-micro configuration with both fee settings at −1. Require the expected commission-unverified HOLD and recovery marker through stopped reconciliation. Fee qualification can remain unresolved.

**Skip the 18:30 calibration if these prerequisites cannot be completed and the actual scheduled run positively qualified by 18:25 CT.**

The outstanding false acceptances in loaded-build qualification, stopped reconciliation and emergency confirmation prevent approval of the current tools.

**RESULT: TOOLS NOT READY**