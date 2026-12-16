# FastPass50K evening tools — second review

**Installation — NO as delivered.** The Analyzer output boundary, log aggregation and installation acceptance checks still have material gaps.

**Flat-account tests — NO as delivered.** The state checker can certify an abnormal shutdown as clean.

**First supervised one-micro calibration — NO as delivered.** I reproduced incorrect stopped reconciliation, including three FPX orders, and an unsafe residual Close invocation.

These decisions assume the separate strategy review accepts the candidate build.

I worked read-only, offline and without other agents. I checked the supplied tools against their operational copies, exercised the Python predicates with in-memory evidence and inspected the installation dependencies. I did not review the strategy implementation or perform any box operations.

## 1. R107 disposition

| R107 | Disposition | Assessment |
|---|---|---|
| 2.1 Analyzer output | **Partly** | Clearing is implemented before both attempts. Clipboard failure and editor identity remain insufficiently controlled. |
| 2.2 NinjaTrader errors | **Partly** | Full-file scanning implemented. The aggregation can discard relevant errors. |
| 2.3 Installer | **Partly** | Steps 4 and 7, fresh comparisons and ACCOUNT reconciliation improved. Forward repair and v3 identification remain incomplete. |
| 2.4 Shutdown and settlement | **Partly** | Original chronology and baseline mutations rejected. Abnormal HOLD histories and inconsistent heartbeat flags can still pass. |
| 2.5 Identity and complete logs | **Partly** | Wrong account numbers and dropped full-log lines detected. Exact switch-path verification remains incomplete. |
| 2.6 Account reader | **Partly** | Zero-fill averages, blank names and protective OCO corrected. Whitespace account and ID fields remain unsafe. |
| 2.7 Database commissions | **Corrected** | Explicit finite numeric commission and fee evidence required. |
| 2.8 Scheduled trade attribution | **Partly** | Schedule, substantive closing terms and order timestamps improved. Cutoff interpretation, execution attribution and booking chronology remain defective. |
| 2.9 FPX and fault history | **Partly** | Other-signal uncertainty, late faults and one-sided log inspection improved. Attempt counting and unidentified outcomes remain defective. |
| 2.10 Posting qualification | **Corrected** | Posting remains unverified, including offsetting commissions. |
| 2.11 Emergency confirmation | **Corrected for tonight's restricted route** | Uncertainty is established before invocation. Automated affirmative confirmation is excluded. A separate pre-press exposure defect remains below. |
| 2.12 Runbook | **Partly** | All four original instructions substantially improved. Abort timing, independent recovery availability and residual Close remain insufficiently controlled. |

### Verification evidence

- All 29 supplied Python files parse. All seven shell scripts pass Bash syntax checking.
- Reproduced all **47 state cases**, **18 reconciliation cases** with the supplied UI stub, **24 metadata cases**, and the reader test output.
- Verified the shared reader is identical in all four consumers and both populated Close variants.
- The 13:42 ACCOUNT receipt passes **100/100** checks. The 13:43 FLAT receipt has **118 checks and 15 failures**, all concerning the existing v3 record. The account baseline remains nine orders, five executions, flat and $50,565.08.
- The supplied and operational `target.env` currently select v29, matching the staged source digest. The operational `stage_v30.sh` exists. If the separate review accepts v30, stage that exact candidate and its corresponding expectations before installation.

The supplied receipts establish useful rehearsal evidence. Fresh installed qualification and a real non-flat recovery remain undemonstrated.

## 2. Remaining material defects

### 2.1 HIGH — An ambiguous clipboard capture can still establish OUTPUT CLEARED

`outclear_output_clear.py:10–15,20–25,38–43`  
`runner.py:148–175`, `par_runner.py:797,1083–1090`

The clear helper ignores clipboard-clearing exceptions and accepts an empty returned string as successful capture. The runner independently selects the first Output window and first syntax editor, without the clear helper's visibility and uniqueness checks.

I simulated an unsuccessful Clear and clipboard operations returning unrelated existing text. The helper printed `OUTPUT CLEARED`. A subsequent successful capture containing only the previous build line produced `META: OK`.

**Smallest fix:** Require successful clipboard initialization and positive evidence that each copy replaced its contents. Select and verify the same unique visible Output 1 editor in both helpers. Reject an ambiguous capture or lost boundary. Exercise the correction with an existing FastPass50K build line present before clearing.

The supplied clear receipt begins with zero build lines, so it does not exercise stale-build removal.

### 2.2 HIGH — One log file can erase another file's error

`ntlog_count.ps1:13–26`, `install_1215.sh:175–178`

Line 19 replaces `$best` whenever either the window count or relevant-error count increases.

| File processed | Window lines | Relevant errors |
|---|---:|---:|
| First | 10 | 1 |
| Second | 20 | 0 |

The final receipt reports zero relevant errors. The installer accepts it.

Unparsed records also do not prevent `log acquired: True`.

**Smallest fix:** Accumulate the relevant-error count independently across every file, or retain the maximum relevant count independently if the files are duplicate copies. Require successful acquisition and parsing of the relevant interval across all files. Reject unresolved malformed records.

The receipt confirms two files on the box, making this aggregation defect directly relevant tonight.

### 2.3 HIGH — Forward repair can return success after a failed job

`install_1215.sh:112–119,167–170`  
Operational `fwd/upkeep/fwd_env.sh:30–40`, `fwd/win/fwd_chart_mode.py:96–111`

The installer now checks the return from `repair`, but the function returns its rollover-warning variable irrespective of the underlying job results.

The mode checker can print both required Live messages and subsequently exit 8 because it found duplicate capture charts. The installer accepts those messages and the wrapper's zero or three.

The heartbeat preflight and Analyzer progress acquisition also consume output without requiring successful command completion.

**Smallest fix:** Check each forward job's pipeline and actual `[exit 0]` ending, including the final mode check and its completed chart census. Preserve exit 3 solely for successfully handled rollover warnings. Require successful heartbeat preflight and progress acquisition before using their output.

### 2.4 HIGH — Step 12 does not positively identify the v3 files

`12_state_aside.py:21–34`

The same-account filename restriction is correct. The content check only rejects a line beginning `format=`.

Using simulated files, I obtained successful archival of an empty record and empty log. A BOM-prefixed format-9 record also passed. A pre-existing second destination left the pair partially moved.

**Smallest fix:** Require the exact four-field v3 record documented in operational `12_v3_log_tail.txt:1–9`, including `start=50000`, `floor=-2000`, empty status and `lastEod=2026-12-15`. Verify the corresponding old log contains the accepted entry and closing history. Check both destinations before either move.

Retain the fresh ACCOUNT reconciliation and existing job-ending checks.

### 2.5 HIGH — A safety HOLD can become a clean flat rehearsal

`state_eval.py:57–69,89–107,137–171,204–233`

I reproduced these outcomes.

| Evidence | Actual verdict |
|---|---|
| Ordinary watchdog HOLD followed by manual recovery and acknowledgment | `handoff_ack: PASS` |
| Same run stopped with the safety HOLD retained in its history | `stopped: PASS` |
| Subsequent empty-schedule restart | `clean_restart: PASS` |
| Frozen `manualHold=True`, `held=False` | `stopped: PASS` |
| Commission-HOLD calibration stopped with `held=False` | `stopped: PASS` |
| Proven shutdown with changed record floor | `FAIL`, exit 1 |

The clean-stop branch checks reservations and submissions, but ignores abnormal HOLD and safety-fault history. Frozen settlement does not enforce the relationship between the HOLD flags.

**Smallest fix:**

- Require the expected manual-recovery HOLD alone for R1, no HOLD for R2, and the expected commission HOLD alone for ordinary R3.
- Reject additional safety faults from ordinary settlement.
- Require matching frozen `held` and `manualHold` values for each route.
- Bind active samples to the current startup and watchdog times.
- Classify damaged settlement fields as exit 3 when independent stopping authority has been established. Retain exit 1 for insufficient authority evidence.

A manual handoff can still establish exclusive intervention during a genuine fault. That fault must survive into stopped reconciliation.

### 2.6 HIGH — Exact manual-path identity remains incomplete

`state_read.ps1:11–16,26–39`, `state_eval.py:70–79,215–223`

The on-box expression accepts any path ending in `\FastPass50K\<stem>.manual`.

I reproduced acceptance of a different data directory with the same account filename. The PowerShell predicate matches that path, and `handoff_ack` passes.

The synthetic fixtures also manufacture successful identity counts without evaluating the actual PowerShell path predicate.

**Smallest fix:** Construct the expected absolute switch path from `$d` and `$stem` and compare the extracted raw path directly. Require matching identity counts for the lines actually delivered. Require full-log reads for tonight's acceptance stages.

### 2.7 HIGH — Unreadable account rows can disappear from the exposure check

`tabs_lib_block.py:54–65,86–102` and all embedded copies  
`demo_reconcile2.py:198–204,242–245,355–370`

The whitespace correction occurs after account filtering. An account containing spaces survives the initial readability check and is classified as another account.

With simulated grid rows, a Working order and a Long 1 position containing whitespace account fields each produced zero selected-account rows.

I also obtained `RECONCILED` with a whitespace-only entry order ID shared by its execution, and separately with a whitespace-only closing execution ID.

**Smallest fix:** Reject blank-after-trimming account fields before filtering any row. Require usable order IDs, execution IDs and execution order IDs in both the database and grid. Reject missing database averages for zero-fill orders instead of converting `NULL` to zero. Regenerate every embedded reader and Close variant.

### 2.8 BLOCKER — CAL confuses the entry cutoff with the holding deadline

`demo_reconcile2.py:311–325,371–378`  
`rc107_harness.py:51–52`, `se105_gen.py:25–26`

The checker requires the logged entry cutoff to occur within ten minutes of 18:30. Both synthetic generators supply an invented 18:31 cutoff.

The entry cutoff and the ten-minute holding deadline are separate times. Existing offline drill logs demonstrate a 10:00 drill with a 15:30 session cutoff and a 10:10 holding deadline.

I reproduced both failures of interpretation.

- A valid-looking evening trade with a December 16 15:30 session cutoff was rejected.
- An 18:31 cutoff with the entry filling at 18:31:26 was reconciled.

The latter passes because only submission is tested against the cutoff.

**Smallest fix:** Use the approved candidate's actual scheduled-session cutoff contract. Retain the independent 18:30 reservation and submission window. Require submission and entry execution before the applicable cutoff, and separately verify the ten-minute drill deadline. Add an evening fixture using the actual emitted cutoff format and value.

### 2.9 BLOCKER — The booked trade can contradict the execution history

`demo_reconcile2.py:313–340,351–378,392–398`  
`state_eval.py:240–254`

I exercised the B5 state checker, B6 stopped checker and CAL reconciliation together with these mutations.

| Mutation | B5 | B6 stopped | CAL |
|---|---|---|---|
| Close booked at 18:30:02, actual exit at 18:34 | PASS | PASS | **RECONCILED** |
| Logged cash gross −$10, actual gross +$40 | PASS | PASS | **RECONCILED** |

CAL also accepted an extra execution log line with an unrelated order ID and a contradictory entry-return ID.

The booked closing prices and modeled result are now compared correctly. The checker still ignores actual execution log identities, booking time and cash-line contents.

**Smallest fix:** Match the logged entry return and execution observations to the database and tabs by execution ID, order ID, signal, direction, quantity, price and provider timestamp. Require the booked close and commission HOLD to follow the relevant executions within the approved clock tolerance. Compare the logged gross, modeled net and starting cash against the reconstructed trade.

### 2.10 BLOCKER — Three FPX orders can reconcile as one attempt

`demo_reconcile2.py:326–343,371–377,399–404`

Line 330 counts distinct FPX **names**. Line 342 compares returned name/ID pairs without requiring a unique attempt name.

I supplied three distinct Sell 1 Market FPX orders carrying the same `FPX1_<signal>` name, three matching returned-order messages, two cancellations and one fill.

| Gate | Result |
|---|---|
| B5 `cal_done` | PASS |
| B6 `stopped` | PASS |
| CAL | **197 checks, zero failures, RECONCILED** |

An FPX outcome missing its returned ID also escaped the extraction expression. An FPX return timestamped before reservation reconciled.

**Smallest fix:** Parse every outcome-like line first and reject malformed outcomes. Require at most two actual submission outcomes, unique attempt names and distinct returned IDs, with one-to-one terminal order accounting. Check attempt chronology against entry, execution and preceding refusal evidence.

Keep the current rejection of null, uncertain, other-signal and additional safety-fault cases.

### 2.11 BLOCKER — Close can be invoked after a late execution changes exposure

`pos_close.py:206–212,237–247`, both populated variants  
`RUNBOOK_1215_evening.md:63–80`

I reproduced the following using simulated controls and account rows.

| Observation | First view | Immediate pre-press view |
|---|---:|---:|
| Positions | Long 1 | Long 1 |
| Basic Entry | Long 1 | Long 1 |
| Open orders | 0 | 0 |
| Signed execution balance | +1 | **0** |

The second view contained a newly filled Sell execution. The helper still invoked Close and returned `CONFIRMATION PENDING`.

The new uncertainty handling worked correctly. An invocation exception left the Basic Entry window open.

**Smallest safe fix tonight:** Before invocation, require unchanged order and execution evidence since stopped reconciliation and an independently recomputed signed execution balance equal to both position displays. Any change requires renewed reconciliation.

Alternatively, exclude automated Close invocation tonight and use the confirmed independent owner-operated route with those same exposure checks. Keep `dialog_confirm.py` excluded.

### 2.12 HIGH — The abort and independent recovery route remain incomplete

`RUNBOOK_1215_evening.md:20–23,38–40,52–80`  
`enable_row.sh:12,39–48`, `disable_row.sh:10–15`, `fp_4_disable.py:307–316`

The desktop job agent executes jobs serially. An inspection can occupy it for 570 seconds. Starting another disable job at 18:25 does not establish that the disable will execute before 18:30. An outstanding confirmation can independently block the switch.

B3 correctly distinguishes a request from acknowledged protection. It still lacks an enforceable fallback if neither acknowledgment nor disable succeeds in time.

The runbook also places the 17:00 restriction at A4, after the enabling step, and introduces owner-operated Close recovery only when exposure already exists.

**Smallest fixes:**

1. Explicitly prohibit A3 before the 17:00 reopen.
2. Before B2, establish the designated operator's immediate independent access, including the ability to resolve a blocked UI and inspect actual exposure.
3. Start abort early enough to establish acknowledged HOLD or verified shutdown before the entry window. Do not rely on another queued desktop job. Retain the original request timestamp and switch.
4. Require independent intervention immediately if protection cannot be established. Continue until the recurring row is inspected OFF, the actual instance has stopped and outstanding activity is reconciled.

The revised missed-entry instructions, unique reconciliation filenames and final stopped-reconciliation requirement are satisfactory.

## 3. Decisions for Tuesday evening

| Activity | Decision | Required first |
|---|---|---|
| **16:00 installation** | **NO as delivered** | Correct findings §§2.1–2.4 and the shared account-reader issue in §2.7. Stage the separately accepted build. Complete fresh compilation, snapshot, MVID agreement, both Analyzer qualifications, identical comparisons, fresh ACCOUNT reconciliation and verified v3 archival. |
| **Flat-account tests after 17:00** | **NO as delivered** | Complete installation qualification. Correct §§2.5–2.7 and the A3 timing instruction in §2.12. Require the clean format-9 baseline, all four December 16 dates, acknowledged manual handoff, stopped reconciliation, locked release, empty-schedule restart and second clean shutdown. |
| **18:30 supervised calibration** | **NO as delivered** | Complete the flat exercise successfully. Correct §§2.8–2.12, including actual cutoff compatibility, execution and FPX reconciliation, pre-press exposure checks and independent abort capability. Establish every prerequisite before enabling the scheduled row. |

Retain the intended long one-micro configuration, 40/80 ticks, ten-minute hold, `CostPerMicro=2`, and both fee settings at −1. Preserve the commission-unverified HOLD and recovery marker through stopped reconciliation. Fee qualification may remain unresolved.

**Skip the calibration if the actual scheduled run has not been positively qualified by 18:25 CT.** The existing manual-order demonstration remains useful. The flat DRYRUN receipt does not qualify a non-flat Close.

The remaining false acceptances affect installation evidence, clean shutdown, actual trade attribution and emergency exposure control. They prevent approval of the current package.

**RESULT: TOOLS NOT READY**