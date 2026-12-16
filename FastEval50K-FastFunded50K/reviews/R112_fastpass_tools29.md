# FastPass50K evening tools — fourth review

**Tuesday 15 December 2026 · Simulated DEMO · Installation and A1–A13 only**

| Activity | Decision |
|---|---|
| Installation, 16:00–16:50 CT | **NO as delivered.** Conditional approval after I1–I4 below. |
| Flat-account tests after 17:00 CT | **NO as delivered.** Conditional approval after installation qualification and F1–F6 below. |
| One-micro calibration | Deferred by the owner. Excluded from tonight's decision. |

I worked read-only, offline and without other agents. I checked the strategy's emitted messages and record-reading contract solely to establish compatibility with the tools.

## 1. R110 disposition

| R110 item | Disposition | Fourth-review assessment |
|---|---|---|
| 2.1 Analyzer output | **Partly** | The independent post-run read corrects the original wrong-tab reproduction. Selection can still change during the clipboard operation. |
| 2.2 NinjaTrader errors | **Partly** | Independent timestamp parsing works. Untimed evidence at a quiet interval boundary can still disappear. |
| 2.3 Forward repair | **Corrected** | All five job endings, pipelines, census and `done` are now required. Separate defects remain in what the chart scripts certify. |
| 2.4 Stopped settlement | **Partly** | Explicit routes, original HOLD mutations, predecessor submissions and ordinary malformed-record cases are corrected. Switch history, audit timing and record integrity remain incomplete. |
| 2.5 Identity fractions | **Partly** | The original incorrect fractions fail. The startup acceptance expression can still recognize a line excluded from both identity counts. |
| 2.9 Stopped-state portion | **Corrected** | Late evidence present in the stopped SR prevents PASS. Evidence arriving between that SR and restart remains an operational gap. |
| 2.11 Flat-route portion | **Partly** | A3 identifies the uncertain-enable shutdown route. Failed shutdown and unresolved settlement lack a complete flat-specific recovery procedure. |

### Verification evidence

- All **34 Python files** parse. All **nine shell scripts** pass Bash syntax checking.
- Reproduced all **67 state cases**, **24 metadata cases** and the reader results using in-memory adaptations. The metadata cases also passed their expected outcomes with v30.
- The ordinary simulated v30 sequence passed A4, A7, A8, A11 and A12.
- The supplied ACCOUNT receipt passes **100/100** checks. The supplied FLAT receipt's 15 failures concern the existing v3 record. The current reconciliation implementation passed **114 ACCOUNT checks** and **132 FLAT checks** against the appropriate synthetic baselines.
- Confirmed the nine historical orders, five executions, zero positions, zero non-terminal orders and **$50,565.08** baseline in the supplied receipts.
- Verified that the forward wrapper rejects each individually missing job ending, an unsuccessful pipeline, an explicit mode exit 8, missing census and missing `done`, including with a rollover warning.

PowerShell was unavailable locally. I replayed its relevant expressions and transitions against the actual Bash acceptance predicates. Desktop tests used simulated controls. I did not operate the box or its capture charts.

The staged source and both copies of `target.env` agree on **v30** and SHA256

`eca9d9710ddbb6f888e731515db49d04a68dbf45786ff64eaae7e9516c504973`

The archived v31 source also matches its staging script. Its use remains conditional on separate strategy approval.

## 2. Installation defects

### I1 — HIGH — Output can change during the verified copy

`outclear_output_read.py:24–29,35–46`  
`outclear_output_clear.py:23–28,38–55`  
`install_1215.sh:190–196`

The helper verifies the selected tab **before** clicking the editor and issuing the clipboard keystrokes. It does not verify the selection or focused editor afterward.

I exercised the actual helper with simulated controls and both metadata queues.

| Scenario | Baseline | Extreme |
|---|---|---|
| Correct fresh Output 1 message | OK | OK |
| Output 2 selected before helper starts, Output 1 empty | Rejected | Rejected |
| Selection changes during copy, stale matching message in Output 2 | **OK** | **OK** |

The final case retained the same window handle. Output 1 contained only the two cleared characters. The simulated runner reported zero output lines.

**Smallest fix:** Verify the unique selected Output 1 tab, editor identity and keyboard focus immediately around each copy, including after clipboard retrieval. Reject any change. Require successful extraction at installer line 193 and agreement between the helper's reported build-line count and extracted evidence.

### I2 — HIGH — Untimed errors escape the 120-second boundary

`ntlog_count.ps1:8,15–27`  
`install_1215.sh:180–184`

The supplied malformed timestamped case now fails correctly. The remaining problem is the arbitrary limit on untimed evidence.

With `SINCE=16:29:00`, I replayed an untimed `Strategy 'FastPass50K': Error on calling OnBarUpdate` followed by a valid 16:30:06 record.

| Previous timestamp | Unparsed | Boundary | Relevant errors | Installer |
|---|---:|---:|---:|---|
| 16:28:52 | 0 | 1 | 0 | Reject |
| 16:27:00 | 0 | 1 | 0 | Reject |
| 16:26:59 | 0 | 0 | 0 | **Accept** |
| No preceding timestamp | 0 | 0 | 0 | **Accept** |

A quiet period exceeding two minutes is credible given the supplied log census.

**Smallest fix:** Retain untimed lines pending the next timestamp. Reject them when the surrounding timestamps cannot establish that they precede the window, including unresolved leading and trailing groups. Remove the 120-second assumption. Preserve the independent file maxima.

### I3 — HIGH — Forward chart restoration can certify an unknown or incomplete state

`fwd_chart_close.py:36–43,52–61,74–76`  
`fwd_chart_up.py:148–152`  
`fwd_chart_mode.py:92–102,110–114`  
`fwd_repair_checked.sh:26`  
`install_1215.sh:39–43,115–120`

The corrected wrapper establishes job completion. Three remaining acceptance cases affect the actual charts.

| Simulated condition | Result |
|---|---|
| Indicators dialog unavailable during initial close | `closed: []`, chart kept, successful ending |
| `TestCaptures` unreadable, returning `None` | Both roots reported `already Live` |
| NQ disappears after inspection, before final census | Repair accepted |
| Final one-minute census empty | Repair accepted |

The operational `sa.py:576–582` explicitly returns `None` for an unsuccessful checkbox read. `bool(None)` then satisfies the Live comparison.

**Smallest fix:** Reject unreadable capture-chart configurations during closure. Require an explicit Boolean checkbox value in both setup and mode verification. Retain the verified ES and NQ handles and require both corresponding March 2027 one-minute charts in the final census before printing `done`.

Keep the five-job wrapper and its rollover handling.

### I4 — HIGH — An unreadable DEMO strategy can disappear from the row census

`fp_5_remove_old.py:166–175,318–322,480–487`  
`fp_3_enable.py:166–175,265–271`  
`fp_3_inspect_on.py:167–176,266–271,369–378`  
Corresponding OFF, disable and removal variants.

A successful account read followed by a failed strategy or instrument read leaves a DEMO row with empty identity fields. The exception is swallowed. The subsequent completeness check tests whether the account is missing.

I reproduced:

- Installation preflight reporting zero FastPass50K rows despite an unreadable DEMO strategy row.
- Both `INSPECTION OK` outcomes with the second DEMO row's strategy unreadable.

This can conceal an old or duplicate FastPass50K row and incorrectly establish the intended grid.

**Smallest fix:** Require a readable strategy and contract for every DEMO row before matching, enabling, inspecting or removing. Require the expected DEMO row inventory, including VORB switched off. Apply the correction to every populated variant.

## 3. Flat-account defects

### F1 — HIGH — Startup identity can still bypass the raw account check

`state_read.ps1:32–38`  
`state_eval.py:82–86,125–134,253–255`

The identity counter requires exactly one space before `startup`. The actual startup selector searches for `\bstartup DEMO` anywhere in the line.

I supplied a startup containing another DEMO account with two spaces before `startup`, then applied the normal account mask.

| Evidence | Result |
|---|---|
| Raw and delivered startup counts | `0/0` |
| A4 `flat_start` | **PASS** |
| A8 `stopped --route r1` | **PASS** |

**Smallest fix:** Use one anchored startup grammar for raw identity verification and subsequent run selection. Reject startup-like lines that fail that grammar. Require the selected startup to belong to the verified startup set. Apply the same principle to drill and manual transition recognition.

### F2 — HIGH — A malformed record can pass settlement and reconciliation but prevent restart

`state_read.ps1:13–17`  
`state_eval.py:45–53,71–76`  
`demo_reconcile2.py:236–242`

An interior blank line in an otherwise correct format-9 record is discarded by the PowerShell reader. FLAT reconciliation independently ignores it when counting nonempty lines.

I obtained **132 successful FLAT checks** with this malformed record.

Both candidate loaders reject it under their actual `File.ReadAllLines` contract, at v30 lines 2711–2716 and v31 lines 2719–2724. Consequently A8 and A9 can certify settlement, A10 can release the switch and A11 can fail to restart.

There is also an identity-classification defect. Duplicate account results of `False` followed by `True` return exit 3, while reversing their order returns exit 1.

**Smallest fix:** Read physical record lines using `ReadAllLines`, enforce exactly 17 well-formed lines with one separator each, and use the same physical-line requirement in FLAT reconciliation. Treat conflicting account identity as exit 1 regardless of ordering. Preserve exit 3 for independently proven shutdown with record-only damage.

### F3 — HIGH — R1 and R2 manual history remains incompletely enforced

`state_eval.py:67–70,163–186,224–230,264–285`  
`state_read.ps1:4–12`

The following additional mutations produced PASS.

| Evidence | Stage |
|---|---|
| R1 manual OFF logged before shutdown, switch subsequently present again | A8 |
| R1 frozen completed audit one second before the handoff | A8 |
| R2 contains a MANUAL ON attributed to R1 | A12 |
| `files.manual=0` with `stem.manual=True` | A4, A11 and A12 |
| R1 predecessor has no manual handoff | A11 |
| R1 predecessor has duplicate MANUAL ON evidence | A11 |

The premature OFF matters because stopped release is explicitly supposed to produce no OFF acknowledgment. The frozen-audit test also uses the outer log timestamp with a two-second allowance instead of enforcing the embedded detection time.

**Smallest fix:**

- Identify all manual transitions in the interval before filtering by run.
- Require exactly one matching ON and zero OFF transitions for ordinary R1, and no transitions for R2.
- Require consistent switch count and same-stem existence, including affirmative absence for R2.
- Compare the frozen audit against the embedded MANUAL ON UTC timestamp and the previously accepted acknowledgment evidence.
- Require the expected R1 predecessor history specifically for tonight's A11 restart.

### F4 — HIGH — Flat stages can certify contradictory trading evidence

`state_eval.py:135–144,158–160,190–196,231–245,264–285`

I obtained these additional acceptances.

| Evidence | Verdict |
|---|---|
| Reservation and entry submission during the purported clean startup | `flat_start: PASS` |
| Submission without a delivered reservation during manual acknowledgment | `handoff_ack: PASS` |
| Simulation drill authorization after the current startup line | `flat_start: PASS` |
| Execution observation during R2 without a reservation or submission line | `stopped: PASS` |

The ordinary stopped check catches the canonical reservation and submission pair. Other contradictory evidence can survive, particularly in R2.

**Smallest fix:** Establish a shared flat-run predicate covering the complete current interval. Reject any drill authorization, reservation, submission, entry return, order, execution, closing-request or booking evidence inconsistent with the empty-schedule exercise. Apply it at A4, A7, A8, A11 and A12, with settlement damage returning exit 3 after proven shutdown.

### F5 — HIGH — Late evidence can escape between shutdown, release and restart

`state_eval.py:158–171,217–245`  
`demo_reconcile2.py:289–295`  
`manual_release.ps1:22–29`  
`RUNBOOK_1215_evening.md:30–35`

R110 §2.9 is corrected for the stopped snapshot itself. The remaining sequence is:

1. A8 obtains a genuine clean stop and passes.
2. A delayed execution observation reaches the account log afterward.
3. A9 checks the record and account views, which have not yet reflected that observation.
4. A10 checks the lock and heartbeat without checking whether the accepted log changed.
5. A11 examines selected predecessor evidence but ignores the intervening execution.

The simulated A11 and A12 checks both passed with that additional execution. FLAT reconciliation also passed with the unchanged database and tabs.

A12 is additionally the last independent stop check before removal. There is no fresh stopped account reconciliation after R2.

**Smallest fix:** Bind release to the accepted R1 stop and unchanged log, rechecking under the exclusive lock. Reject unexpected intervening evidence before the next legitimate startup preamble. Require a fresh successful `reconcile.sh FLAT 2026-12-16` after A12 and before A13.

### F6 — HIGH — The flat abort route does not guarantee completed shutdown

`RUNBOOK_1215_evening.md:13–17,25–35,55–86`  
`disable_row.sh:10–16`

A3's uncertain-enable rule correctly requires a full ON inspection or shutdown. However:

- A failed disable can terminate the script before OFF inspection.
- An unsuccessful A4, A5 or A7 can leave a potentially enabled instance without an explicit shutdown obligation.
- Exit 3 directs the operator to C, whose reconciliation and intervention instructions depend on R3 and calibration evidence that do not exist tonight.

The general sequential-step rule does not resolve these branches.

**Smallest fix:** Add one flat-only abort procedure covering every unsuccessful or uncertain A3–A12 branch.

Require immediate owner intervention when automation cannot complete shutdown, inspection of the actual row OFF, fresh SR identifying the actual instance, verified loss of submission authority and independent stopped ACCOUNT/FLAT reconciliation. Preserve any manual switch and damaged record until resolved. A failed or absent startup requires independent confirmation that no instance remains active. Do not invoke calibration or automated Close procedures through this route.

## 4. Deferred calibration findings

The following remain for the later review and have **no bearing on tonight's decisions**.

| R110 | Later qualification |
|---|---|
| 2.6 | Effective fill-based deadline and FPX chronology |
| 2.7 | Execution attribution, booking chronology and commission evidence |
| 2.8 | FPX order terms, outcome recognition and retry eligibility |
| 2.9, CAL portion | Late evidence in CAL reconciliation |
| 2.10 | Residual Close and competing execution evidence |
| 2.11, calibration portion | Independent abort timing and unconditional shutdown completion |

Section B remains excluded.

## 5. Decisions for tonight

### Installation — NO as delivered

Correct **I1–I4** before proceeding. Repeat the negative acceptance cases offline. The live forward-chart repair can remain inside the authorized installation window.

Use v30 unless the separate review accepts v31 and its corresponding source and target are staged together. Require fresh compilation, snapshot and MVID agreement, both loaded-build qualifications, complete log checks, both identical comparisons, fresh ACCOUNT reconciliation and confirmed v3 archival.

### Flat-account tests — NO as delivered

Complete successful installation qualification and correct **F1–F6** before enabling the row.

Retain the 17:00 CT earliest enable, empty schedule, Simulation-only account, $50,565.08 baseline, all four December 16 dates, acknowledged R1 handoff, verified shutdown, stopped reconciliation, locked release, healthy R2 restart, second clean shutdown, final independent FLAT reconciliation and inspected removal.

The original R110 reproductions are substantially corrected. The additional false acceptances still permit incorrect installation qualification and clean-settlement certification.

**Required fixes: I1–I4 for installation, followed by F1–F6 for flat tests.**

RESULT: READY AFTER FIXES