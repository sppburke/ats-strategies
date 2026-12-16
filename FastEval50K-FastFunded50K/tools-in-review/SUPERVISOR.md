# FastEval50K unattended DEMO supervisor

[Runbook and receipt formats](tools/RUNBOOK_cal.md) · [entry point](tools/cal_supervisor.sh) · [scheduler](tools/cal_service.py) · [state checks](tools/cal_check.py) · [switch checks](tools/cal_click.py) · [offline tests](tests_i118/offline.sh)

**Deployment remains closed.** The requested installation target remains v37 under R131 for comparisons and conditional supervised flat tests. R133 prefers v38 for those activities. No supplied strategy has calibration approval. Both real service entry points exclude v36, v37 and v38. The examples and mock receipts exercise the protocol offline. A separately approved successor needs its own pin, installation, comparisons, flat tests and representative unattended timing rehearsal.

## Authority

The foreground Bash entry point execs one Python scheduler. Use `bash tools/cal_supervisor.sh [--dry-run] DAY 18:30 50565.08 R2 r2 MVID BUILD`. Preview only parses arguments and prints the plan. DAY is the trading date. D is 18:30 on the preceding Chicago calendar date. R2 is the full accepted predecessor ID, MVID the loaded GUID, BUILD the candidate pinned at staging. No environment overrides on the deployed service.

The service can save one verified disabled editor, request one enable, create a gated manual switch, take read-only observations and request one guarded OFF. No person at the desktop, dialog answer, rollback, order submission by the supervisor, cancellation, Close, switch release or re-enable. A failed save can leave a live row. The service arms before even starting configuration.

**Treat OFF as capable of cancelling the working bracket.** The grid and strategy shutdown records do not establish survival of either child after a platform disable. R123 §5 and [RECOVERY §§2–5](v37/RECOVERY.md) require accounting for that possibility. The normal strategy owns its exits. Manual HOLD stops new authored actions including timed exits and retries. It cannot withdraw a submission in progress or guarantee a working native stop. During an abort, leave live protection untouched and observe only while exposed. A missing stop can stay missing. Neither elapsed time nor HOLD permits an exposed OFF.

## Admission and deadlines

A single lock covers admission through final disposition. First inspect any unfinished obligation. For a new run require the complete approved, session, rehearsed, qualified and flat receipts, exact staged source and first baseline Output provenance, usable transports, guard and finding destination. Each operational approval binds all arguments, source digest, A11 audit, A12 stop pin and the current tools revision. The measurement receipt binds the same build, loaded module, source and tools revision. Independently verify the external deployment manifest. Verify the current open session, exclusive queue, active contract, Chicago UTC−6 and both hosts' clocks. The service restricts trading dates to weekdays from 2026-12-15 through 2027-03-12 and requires independent holiday and contract attestation. No clock or date range alone establishes a trading session.

R2 must pass runs_check, stationary r2 SE with the same build, loaded module and A11 lower bound, and stopped FLAT on the accepted A12 digest. Repeat the predecessor and authorization checks immediately before arming and again before enable. Bind record, heartbeat, complete log and count across reads. The audit must fall between the session open at 17:00 CT and the present. No scheduled startup deferral.

All upper bounds are exclusive. Late admission shortens the budget. Phase boundaries, guard and clock checks take precedence over a ready result.

| Chicago or event time | Required evidence or action |
|---|---|
| 17:40, D−50 minutes | Earliest B1. Consume authority once. Save and inspect disabled row, verify an empty account and recheck R2. |
| 18:15 | B2 enable confirmed and independent full-grid ON inspection complete. On a pending action initiate C now. |
| 18:25 | B3 capture the first distinct startup, require matching advancing heartbeats, first-timer checks, loaded module, active MNQ, exact session, scheduled clean restart from r2 and independent FLAT. Require two further audits dispatched after reconciliation plus two seconds. |
| 18:28 | Warn if recovery is pending without confirmed authority. Earlier unresolved failures already have findings. |
| 18:29:55 | Expire pre-drill recovery OFF, including queued dispatch. Expiry proves no disposition. |
| 18:30 | Single DrillOnly long one micro, 40-tick stop, 80-tick target. Reject premature or extra activity. |
| 18:31, D+60 seconds | Require an actual identified entry return matched to the reservation. A marker or submitting Note cannot retire this deadline. |
| Reservation +30 seconds | Require attributed entry execution and receipt of the entry return. An earlier D+60 still applies to submission. |
| Entry fill +15 seconds | First verified protection with both active callbacks, matching IDs, prices, quantities and OCO. A later cancellation or contradiction invalidates protection. |
| Entry fill +600 seconds | Effective scheduled exit based on actual execution. The strategy logs whole seconds in its deadline text. Compare requests to the fractional effective time. |
| Entry fill +640 seconds | Require confirmed closing execution. Reject a late close even if observed only after booking. |
| 18:43 | B5 cal_done and fresh terminal account evidence. Require two attributed executions before booking, commissioned amounts reconciled individually, commission HOLD alone and retained marker. |
| Earlier of 18:45 and booking +50 seconds | Complete one OFF and independent inspection. Continue state monitoring through this point including any pending account view and dispatch. |
| Booking +60 seconds | Require the actual shutdown Note before the strategy's cash-check fault boundary. Check the recorded time even if shutdown is observed later. |
| 18:52 | B6 complete stationary r3 SE, runs_check and stopped CAL with matching digest through both account and database observations. Cash posting remains unverified. |
| 18:54 | Latest C OFF expiry. Apply the earlier booking or pre-drill limit where applicable. |
| 18:55 | End desktop recovery. Preserve any incomplete obligation, supervise a final protective attempt within its own bound and report residuals. |

Booking time comes from the first and only cash expected Note. Exact event timestamps are checked even when multiple transitions occur between samples. The absence of a later phase cannot cancel an earlier deadline. Any SE failure including exit 3, malformed evidence, clock fault, guard failure, unverified job, missed deadline, unexplained cash, inventory, authority, connection or exposure change initiates C once armed.

## Workers and feasibility

Absolute Chicago deadlines also run against elapsed monotonic time. A difference of two seconds or more between clock progress and monotonic progress aborts. Worker expiry uses elapsed, wall and local monotonic bounds and is checked before reading results. Full producer, redaction and masking pipelines run in process groups under timeout. Ending a Linux worker cannot retract a Windows job. Setup, enable and disable also carry Windows expiries. The queued job must recheck the exact control at dispatch.

| Lane | Maximum seconds |
|---|---|
| Guard | 3 plus 1 kill grace, only exit 1 clears. Independent check every 5 under a 5-second worker and immediately before remote work. |
| SR or protective request | 23 including transport, with transport limit 20. SR takes two samples at least 7 apart. |
| Monitoring outage | 30 since last accepted active SR. A 23-second lane timeout fails independently. Only B4–B5 can retry an empty status 75 after successful filtering. Preserve the outage timer. Guard rejection (7), timeout, nonempty failure, bad evidence and every other error start C immediately. A subsequent clear guard cannot cure a dispute. |
| SE or runs_check | 6 each |
| Setup | 1,200 total, editor dispatch expires within 1,190 and before B2 |
| Grid inspections | 90 each for initial setup, ON and recovery ON, 10 for post-enable OFF |
| Complete tabs | 50 in preflight, 12 in normal monitoring, 45 in recovery |
| Switch jobs | 55 ON, 15 OFF, also limited by phase, state freshness and booking |
| Reconciliation | 315 including a 300-second desktop job |
| No-start exclusive check | 33 including a 20-second still interval |

From earliest admission, sequential B1 through B2 budgets total 1,905 seconds of 2,100. They include three 35-second predecessor checks, 315 FLAT, 1,200 setup, two 90-second inspections, 50 tabs and 55 enable. B3 has 600 seconds. Allow 23 for initial SR, 6 for SE, 315 FLAT and 6 for repeat SE, plus the wait for two new post-FLAT audits. For example, allowing three more 23-second read workers totals 419 seconds. The wait is bounded by B3 and ongoing SR health, with no guaranteed number of reads. OFF with inspection totals 25 seconds of the 120 between the last two ordinary phase boundaries. B6 needs 350 seconds of 420 for SR, runs_check, stopped SE and CAL, plus up to 23 to drain an outstanding monitor and up to 5 to collect an outstanding guard before finalization. These are worker budgets excluding scheduling and local overhead.

**The booking window is tighter.** Detection, two held heartbeats, completion of any prior account scan, SE, a fresh terminal view, guard waits, OFF and inspection all consume the same 50 seconds. Their maxima can exceed it. Ten seconds of nominal margin to the strategy timer does not guarantee termination. Recovery dispatched near 18:54 may have insufficient time for proof. Neither window can be extended. A missed bound yields a finding and leaves any unfinished obligation open.

Use the [independently authorized first rehearsal](tools/REHEARSAL.md) on the isolated replica. It has its own lab admission and baseline restoration. Before operational approval require repeated representative end-to-end rehearsal on the identified loaded build and installation, with the actual full grid, affected account history, guard, masks, queue, independent PowerShell transport and clock behavior. Exercise normal and timed settlement, slow reads, alarms and recovery without any confirmation response. Measure worst observed milliseconds for B1 to inspected ON, B3, booking to inspected OFF, booking to stop Note and inspected OFF through B6. Admission requires measured positive integer milliseconds at most 1890000, 540000, 45000, 54000 and 378000 respectively. This reserves at least 10% for each window. Require all individual lane limits, no hidden backlog and additional margin where variability warrants it. Retain the event traces and module/source identity. If this cannot be demonstrated, keep B closed. Offline mocks do not establish latency or approval.

## Evidence and the OFF decision

1. Verify complete format-9 record, account stem, dates, both heartbeat schemas, increasing successful audits and append-only log continuity. Preserve first post-enable startup before qualification. Require the current session Note with the right date, cash 50565.08, zero model and daily result, floor −2000.00, room 2000.00 and trading status. B3 and supervised A require both advancing audits after the independent FLAT completion boundary. Repeat qualification after rollover. Reject reused R2, multiple successors, a changed prefix or a heartbeat naming a different startup.
2. Replay the whole current strategy history. Bind each order to its immutable terms, leg, signal and identifier. Validate state progression, exchange and Note times, signed exposure, execution attribution, coverage, managed returns, timed outcomes and cash-event history. Bind the exact timed checking decision to the requested deadline, next attempt, quantity and sign. Resolve transient closing waits explicitly. Allow synchronous callbacks before a return. Require protection through the closing execution even if the entire interval occurs between samples. Earlier child cancellation is a veto. Require exactly one attributed closing application before cash booking, supported cash sequence, matching realized amount and the commission HOLD at booking. No managed-call timestamp is inferred. Refusal or retry is outside the ordinary unattended clearance.
3. Track account order and execution identities and material terms across views, including both children. Pair every view with its advancing timed SQLite observation and retain every disagreement. Record observed long cash for stopped CAL. Compare inventory with the strategy history and the frozen nine orders and five executions. Missing, truncated, unexpected, duplicate or conflicting evidence fails closed.
4. One shared `clearance` function runs during preparation with the timed database snapshot, then inside the generated Windows job with a newly scanned double-read view and a fresh read-only SQLite transaction. Require unchanged strategy log bytes and segment, record, run, heartbeat flags, switch, terminal IDs, action, quantities, prices, OCO, times, execution fees and fill totals. Require zero net signed exposure, no live orders, no pending execution and no missing return. A completed trade requires an explicit agreeing zero after the final execution. A cancelled entry must show no fills in all sources. The unchanged grid, modal state, control, expiry and current checkbox are checked before a scoped toggle.
5. After OFF, verify the independent 271-row census. Require this run's own final stop, frozen heartbeat and proof of all stopped runs. Require the frozen completed audit to cover the latest accepted active and Windows dispatch audits plus applicable handoff and booking. Require accepted count and raw digest on both observations of stopped FLAT or CAL. CAL independently verifies all callbacks, booking, economics, individual commissions and aggregate fees. The service binds the stopped record and heartbeat hashes, complete file inventory, manual switch and gate, run, log pin, observed entry cash and B5 material account fields into the generated CAL job. Require intact bytes and identity through both observations, matching cash events, and no unexplained debit or credit. A missing observation or any change leaves settlement unresolved. Neither arithmetic nor recovered cash proves the posting sequence.

### Permitted authority at OFF

| Route | Complete permitted history |
|---|---|
| A8 r1 | Accepted A7 after A5, sole manual-recovery HOLD followed by one matching current-request ON. Switch present, both audits held and manual. |
| A12 r2 | Accepted A11, no HOLD or manual transition. Switch absent. Both A routes require no scheduled activity or orders. |
| B r3 | Completed, covered long and signed flat, commission-unverified HOLD alone at booking, no switch or manual transition. |
| C emergency | One new manual-recovery reason immediately preceding the only ON, for this run and request. Commission-unverified reason required exactly once if booked. Whichever reason comes second must be the corresponding additional safety fault. Retain switch. No OFF transition, repeated ON or foreign run. |

A later ownership or exposure fault permanently bars automated OFF, even after the account appears flat. Protection gaps, guard disputes and contradictory database samples have the same effect. Match the accepted run, build, module, switch, record, log, schedule and successful audits again at preparation and dispatch. A newer audit before enqueue may replace an **unsent** job only. Observe and retain the last concurrent read during recovery and before stop verification. No repeated OFF after an uncertain result.

## C and durable recovery

The first protective action is an independent guarded `manual_on.ps1` request. Preserve the pre-request evidence and require fresh CreateNew completion plus the actual UTC start recorded under the gate. Require exactly one new ON for this run at or after that start and before both heartbeat samples, a held switch and scheduled handoff_ack including the marked option when reserved. Failed transport, existing authority and an earlier acknowledgment remain distinct from a verified current request. Never remove the switch in B or C.

A suspected queued action bars further switches. After a verified handoff with clear queue, continue SR during recovery inspection, account reads and any OFF. If exposure remains, report it and wait only for independently observed terminal flatness within the bounds. If prior OFF or inspection was uncertain, establish independent status where possible and yield without a second OFF. A marked attempt requires its own emergency shutdown and stopped CAL. An unmarked miss requires the scheduled flat-history exclusion, its own emergency stop and pinned FLAT. Exit 3 from SE never completes recovery.

The only no-start route requires affirmative evidence that enable was never issued, all queued work completed, independent OFF, the new protective switch, unchanged accepted R2 files and two checks under the exclusive instance lock, followed by stopped FLAT. Once enable may have been dispatched, an old R2 stop is insufficient. No-start after a service interruption or disputed account observation is unresolved.

Before setup the service publishes and flushes `tools/cal_evidence/obligation.json` and consumes `spent_DAY` once. It checkpoints queue ownership, attempted switches, first startup and protective evidence. Each invocation retains a private dated directory with masked worker captures, actions.log and findings. A missing job end means uncertain disposition. A verified disposition archives the journal as closed.json. INT, TERM, HUP, process loss or an unfinished journal prevents a fresh attempt. Restart with an uncommitted obligation is protective-only with no enable, OFF, release or completion verdict. An already committed disposition can only be relayed. Use the runbook's 100-minute stop supervision and abnormal-restart settings. A stopped manager, dead host, unavailable storage or blocked transport can defeat automatic protection. Independent owner monitoring is required.

Finalization first records an unresolved checkpoint. Complete the clock, signal, guard, dispute and queue checks before committing the disposition and exact pending END message together by durable journal replacement. No successful END precedes this commit. If interrupted before commit, the attempt remains unresolved. If interrupted during delivery, a restart replays the identical recorded message and disposition. After verified delivery only codes 0 and 1 archive the journal. Code 3 remains open for independent owner resolution.

The service spools findings locally before publishing to `/mnt/data/orderflox-research/box/watch/findings/FINDING_cal_*`. It verifies destination bytes before marking a delivery complete. Pending items survive restart. Failed delivery retries locally, then returns 4 for service-manager retry. A published file proves delivery to the watcher directory only. The supervising Claude session only relays information to the owner.

| Exit | Disposition |
|---|---|
| 0 | Verified normal OFF, r3 shutdown and stopped CAL. Keep marker and review postings. |
| 1 | Verified abort with own shutdown and stopped reconciliation, or the independent no-start proof. Retain the switch. |
| 2 | Rejected invocation, lock contention or failed admission before setup. Check any existing supervisor. |
| 3 | Unresolved. Automation yields. The owner must complete the outstanding obligation. |
| 4 | Delivery or local service failure. Inspect the durable journal, spool and manager. Relay a committed decision unchanged. Otherwise apply recovery-only rules for an armed attempt. |

The owner alone resolves exposure, pending jobs, authority, failed delivery, missed protection, dialogs and unresolved shutdown after automation yields. Preserve protection, switches and evidence. Check for future scheduled authority and confirm complete OFF, shutdown and stopped accounting before documenting resolution as specified in the [runbook](tools/RUNBOOK_cal.md). No service exit alone authorizes another session.
