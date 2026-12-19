# FastFunded50K v6 | Supervised DEMO qualification

**Planned, unexecuted.** Owner decision of 16 Dec 2026, “DEMO, after FastEval's”. Use the [deployed ordinary kit](../ord_ff/RUNBOOK_ord_ff.md) on the test desktop, NinjaTrader Simulation only. This is a separate funded-preset qualification. Only the owner switches a row off. The owner supervises the switch-ons, watches actual protection and can intervene. The operator runs the checks and reports to the session. The checks alone can miss an intratrade problem. No scheduled drills, no night strategy, no forced signals, no change to the strategy.

## 1. Reserve the first full sessions

All times are America/Chicago. A trading date begins at the preceding 17:00 CT reopen. The dates below are the earliest opportunities. Advance only on evidence.

| Calendar time CT | Trading date and action |
|---|---|
| Wed 23 Dec, before 16:00 and 16:00–16:50 | Require the scoped v6 review, session pin and completed FastEval shutdown first. Verify the v45 predecessor. Complete [B1–B10](FUNDED_READINESS.md) including the installed v6 diagnostic and its loaded module. The installer requires **all rows off**. Defer if any prerequisite is missing. No funded row during installation. |
| By Wed 23 Dec, before 17:00 | Complete FastEval one and several, D1 connection and D2 restart drills, all reconciliations and owner switch-off. Retire competing evaluation checks. Run through §2 on paper and reconcile the used fixture while stopped. If outstanding, finish FastEval first and slide this plan. |
| Wed 23 Dec 17:00 through Sun 27 Dec before reopen | No entries. Thu 24 is shortened (12:15 close in the local plan), Fri 25 closed, Sat 26 and Sun 27 closed as trading dates. Do not start on the 23rd evening or the 24th. |
| Sun 27 Dec 15:30–16:50 | Recheck §2, set up the disabled cap-1 row, install the checked first calendar, inspect schedule and waiter (§3). |
| Sun 27 Dec 17:02 or later | **Mon 28** session. After the first completed new-date minute bar and while still flat with zero activity for that date, supervised one-time enable and START checks. No evening entries. |
| Mon 28 Dec 08:31, 11:20, 14:35 | **One micro**. Complete §4, verify final ORD and review actual fills. If the gate in §5 passes, allow roughly 14:45–16:50 for the owner stop, verification and new setup. Wait for check completion. |
| Mon 28 Dec 17:02 or later | **Tue 29** session. Earliest cap-40 enable after §5. If cap 1 lacked a completed trade, keep it running with the original timer and defer the change. |
| Tue 29 Dec 08:31, 11:20, 14:35 | First several-micro opportunity. Log every observed case separately (§6). Stay enabled for the next full session if clean. |
| Tue 29 Dec 17:00 onward and Wed 30 Dec 08:31, 11:20, 14:35 | Observe actual in-run date change and repeat both slots. Verify the ratchet, model, daily reset, morning history and second daily ORD. If still on one micro, apply §5 only after it qualifies. |
| Wed 30 Dec after final ORD and subsequent full dates | Review recovery and remaining coverage under §7. Continue through verified full sessions. If 31 Dec is shortened, stop **before 17:00 on 30 Dec**. Recheck New Year holiday and Sunday evening reopen before planning Mon 4 Jan 2027. |

**Calendar inputs for the two earliest starts.** Have the operator independently check all seven dates of each block against the installed CME US Index Futures ETH template and applicable holiday notice before saving it as a private plain-text file. Dec 31 normal hours, Jan 1 closed and the Jan 4 reopen below are planning assumptions, unverified here. Never schedule a guessed close. A shortened session takes its actual close in the calendar, even when the owner will stop before it. Never label an open date closed to suppress a poll.

One-micro week beginning Mon 28 Dec

```text
2026-12-28 16:00
2026-12-29 16:00
2026-12-30 16:00
2026-12-31 16:00
2027-01-01 closed
2027-01-02 closed
2027-01-03 closed
```

Earliest several-micro week beginning Tue 29 Dec

```text
2026-12-29 16:00
2026-12-30 16:00
2026-12-31 16:00
2027-01-01 closed
2027-01-02 closed
2027-01-03 closed
2027-01-04 16:00
```

If delayed, prepare seven consecutive ascending dates with the first **open** date equal to the new start date. Use a new run folder on every enable. For a continuing run, append exactly seven contiguous dates starting the day after the last one, with the same `schedule.sh` and run folder before expiry. Check the resulting schedule again. A timer cannot keep an enabled row out of shortened markets. Before a shortened date follow §5 to stop flat after the last full day's checks, retire the timer and resume under a new run on a verified full date.

## 2. Preconditions before any funded observation

1. Confirm the reviewed V6 pin in [readiness](FUNDED_READINESS.md) matches both `install_ff/pins_ff.env` and `target.env` (`BUILD=v6`) and the installed source. Require the 3,173 / 45 / $110,612.00 / zero differences receipt, four diagnostic markers and the fresh loaded MVID. Revalidate if the installation changed. Use deployed `bot/ord_ff` with R151 and R155 fixes.
2. Require the owner-approved FastEval calibration B8 hand check against database and posted cash, the reconciled ordinary results and both completed FastEval drills. Confirm no current evaluation order authority, no competing timers or desktop tasks, zero positions across instruments and no working, pending or uncertain orders. Keep the selected Simulation fixture dedicated throughout. A separate live evaluation on a separate host does not qualify these sessions.
3. Owner selects privately. `ACCT` is the literal selector `DEMO` only for a unique match, otherwise the kit's precomputed `sha256:<64 lowercase hex digits>` selector. No raw identity, private selector value or login material in notes or reports. Set `HISTORY=dec15` for the original archive fixture, even if the archive disappears. Require the five frozen executions and nine orders **plus** all later activity. Use `HISTORY=other` only for a known different fixture. Any old archive match triggers the full check. Unknown history blocks startup.
4. **Used fixture, including the one following FastEval.** An ordinary first start can HOLD on prior activity. An empty `DrillOnly=true` first start can silently create a misleading record even at matching cash (R145 §6). Neither is a reconciliation method. Before any start, the owner reconstructs the original positive baseline, all dated orders and fills including prior manual actions, actual fees, cash events, daily modeled results and each prior closing high using §6. Resolve any pending marker and any difference independently. Check for prior funded logs, locks, heartbeats and stem collisions. With the row stopped, NT closed and evidence backed up, validate or establish **independent** funded state under [RECOVERY §§5–6](../impl_ff4/RECOVERY.md) and the [17-field checklist](PAYOUT_PROCEDURE.md#4-reconcile-the-stopped-record). Use actual prior reconciled trading date and balances. Do not import evaluation state, apply a fictitious payout, zero the day, or set the baseline to today's cash. Record only the verification result here. If the history cannot be reconstructed, stop for owner resolution.
5. **Proven unused fixture only.** Require independently verified no prior activity or prior-use files, empty orders and executions, matching positive `AccountStartBalance` and cash within $0.005 and zero override. Allow ordinary initial creation. Verify relative floor −2,000, confirmed, model and daily zero, four dates equal to the trading date and no pending work. Otherwise use step 4.
6. Set `START_BALANCE` to that verified original baseline. Supply the reviewed **Simulation** `RT` (VerifiedRoundTurn ≥ 0), `ENTRY` (CashOnlyEntryPerMicro) and `COST` (CostPerMicro ≥ 0). ENTRY is −1 for verified execution-reported fees. For cash-only, require independently established entry debit, zero execution fees and 0 ≤ ENTRY ≤ RT with RT positive. Zero in a commission column proves neither timing nor total. R149 measured `RT=1.88`, `ENTRY=0.94`, `COST=2` for this feed. No guessed values, evaluation trade defaults or negative RT in the ordinary kit.
7. Confirm clock sync, both Simulation services connected, current MNQ 03-27 (MAR27), complete flat control views and matching database. Require the persistent systemd user manager, the existing `box/watch/wait_finding.sh` waiter armed and owner reachable with independent controls. Use only the kit's guarded, masked desktop transport. Stay clear of inclusive weekday guards 06:25–06:45, 07:25–07:45, 08:10–08:30 and Saturday 09:55–10:20. Allow the whole bounded job to fit.

## 3. Set up, schedule and enable

These are **future supervised commands** on the approved DEMO controller. Run each block separately and check the result before proceeding. The operator sets the variables from §2 privately and sets `WEEK` to the absolute path of the verified seven-line file. Do not create the run directory yourself. For the first date use

```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_ff"
R="$O/run_20261228_one"
MVID=$(cat "$B/install_ff/10_loaded_mvid.txt")
ORD_FF_HISTORY="${HISTORY:?}" bash "$O/row_setup.sh" "$R" "${ACCT:?}" "${START_BALANCE:?}" 1 "${RT:?}" "${ENTRY:?}" "${COST:?}"
```

1. Require `ROW READY (disabled) DEMO`. Preflight found no existing funded row and no other enabled row on this fixture. Check `preflight.json` for the history flag and prior count, saved grid count +1, `settings.json` and `disabled.json` equal, both editor readbacks clean, top row disabled. On a failure inspect actual dialogs and inventory. Never blindly repeat setup.
2. Verify 44 editors, 21 platform plus 23 strategy. Require Minute 1 Last, internal 59 Last, instrument ETH, break at EOD, 300 days, OnBarClose, WaitUntilFlat, Strategy quantity, per-entry-execution brackets, GTC and session exit 30 s. Check `BacktestChain=False`, `DrillOnly=False`, times and drill account blank, side 0, override 0, drawdown 2,000, lock 100, approved baseline, cap and fees. The four omitted Analyzer properties are irrelevant here. Preset 11 is fixed.
3. Before switch-on install the run timer and inspect the calendar.

```bash
bash "$O/schedule.sh" "$R" "${WEEK:?}"
systemctl --user list-timers 'ats-ord-*'
```

4. Save the exact printed `ats-ord-ff-*.timer` name as `TIMER` privately. Check `calendar.json`, first open date and three checks in §4 on each full date, none on closed dates. No night check. If the timer, waiter or schedule is wrong, stop before enable.
5. Wait for the intended reopen and new minute bar. Reconfirm flat, no earlier orders **or executions** on this trading date, still before 08:31, no guard, conflicting task or unresolved finding. Require a single loaded GUID from step 10. The owner supervises **one** switch-on.

```bash
bash "$O/enable_row.sh" "$R" "${MVID:?}"
```

6. Only the exact approved Order Confirmation notice is handled. Require other enabled identities and indices unchanged on both inspections, `ROW ON DEMO, running state verified`, `attempt.json`, `switch.json`, clean START `evidence.json` and `pin.json` binding date, run, prefix, history, cash and floor. An uncertain click, different dialog, incomplete startup or missing pin means **possibly on**. Notify the owner immediately, inspect exposure and stop advancement. Do not repeat enable or assume rollback.
7. Check the unique current-run v6 build line and loaded MVID immediately before startup, OnBarClose, actual cap and fees, ETH warmup (120 full cash sessions, ≥20 ranges), positive yardstick, active contract, funded 11, status trading, fresh watchdog and §2 record. Verify two nine-field samples ≥7 s apart, advancing dispatch and completed audit, ≤60 s old, same run, completed, state and validation true, held, manual and recovery false. No faults, manual, drill, extra build line, prior loss after watchdog or adverse updates. v6 permits only startup Connecting/Connecting with both bound live services Connected. Repeats share one first-timer clearance before activity. Require `connection confirmed, deferred update cleared` once if deferred. No reservation or managed action while waiting. Renewed deferral, failed sampling or disconnect means HOLD even after reconnection.

## 4. Every full trading date

| Time CT | Operator and owner check |
|---|---|
| 08:31 · morning CHECK | Verify rollover, pinned history, continued exclusivity, current date, cash, model, floor and flat status. No night submission or execution. |
| 09:00–10:15 · VORB | Watch ordinary type 2 on 15-minute signal bars, at most one signal per date, allowing the documented 1–2 minute lag. Entry cutoff 10:30, flat deadline 11:15. |
| 11:20 · open CHECK | Review VORB callbacks, brackets and cleanup. Investigate any remaining exposure immediately, without waiting for this poll. |
| 11:30–14:00 · VBreak2 | Watch ordinary type 3 on each completed 30-minute bar, at most one per eligible bar. Entry cutoff 14:15, flat deadline 14:30. |
| 14:35 · midday ORD | Verify midday plus independent signed-execution daily reconciliation, including zero-trade dates. Require confirmed flat, no working orders and `reconciled=true`. |

For each slot check `$R/YYYY-MM-DD_slot/{due.json,summary.txt,evidence.json,sent}` and matching `FINDING_ats-ord-ff-*` under `box/watch/findings`. Expect `ORD OK morning`, `ORD OK open`, `ORD OK midday`. Require complete, running, paired, zero differences, positions and working orders, empty issues and advancing audits. Match database, Control Center and full run history. Save a masked count of entries, micros, protective pairs, exits and payout reminders, plus final daily executions and micros. Report results, move handled findings to `handled/` and re-arm the waiter after each batch.

The last check owns the single daily ORD claim. Only if due and still unclaimed, the manual equivalent is `bash "$O/reconcile.sh" ORD "$R" YYYY-MM-DD` with that trading date. Do not double-run or remove claims. At ≥3 minutes late the kit reports a missed check without reading the desktop. Missing, interrupted, incomplete, stale or ATTENTION evidence goes to §7. A later OK cannot clear it.

## 5. From cap 1 to cap 40

1. Require one clean **traded** date, at least one completed one-micro VORB or VBreak2, each scheduled OK, independent daily ORD, verified cleanup and no unresolved findings. A quiet day or cancelled unfilled entry earns no size increase. Leave cap 1 running for the next verified full day. Never try to force an execution.
2. After the final check, report and agree the change with the owner. Verify flat and all orders terminal. Owner disables the exact row. Check the matching watchdog stop, clean marker and state, heartbeat unchanged on two reads ≥7 s apart, no remaining authority and still flat. If uncertain follow §7. Preserve state and history.
3. Verify `TIMER` against the recorded name for this run. Retire only that timer with `systemctl --user disable --now "${TIMER:?}"`. Confirm inactive with no in-flight job. Owner removes the disabled funded row under supervision. Never run two funded monitors over one desktop.
4. Repeat §2. Keep the same selector, history class, original baseline, state and approved fee inputs. For the earliest date select the second checked WEEK file and create the new disabled row.

```bash
R="$O/run_20261229_multi"
ORD_FF_HISTORY="${HISTORY:?}" bash "$O/row_setup.sh" "$R" "${ACCT:?}" "${START_BALANCE:?}" 40 "${RT:?}" "${ENTRY:?}" "${COST:?}"
```

5. Repeat §3 steps 1–7 including schedule and **one** supervised enable at the next clean date, then §4. Use actual dates in folder names if delayed. Forty is the ceiling. Require observed several-micro fills.

## 6. Evidence worksheet

Mark each row **observed**, **open** or **failed**, with CT date, phase and private evidence reference. Keep exact event detail only on the protected system. Review with [RFF2 §§4–5](../../../2026-12-08-per-future/reports/RFF2_fastfunded50k_v2.md), [R145 §6](../../../2026-12-08-per-future/reports/R145_ff4_tools.md), [v6](../impl_ff6/FastFunded50K.cs) and the [deployed evaluator](../ord_ff/state_eval.py). Slot success alone cannot fill this sheet.

| Case | What to verify under supervision | Result / date / reference |
|---|---|---|
| One-micro trade | Reservation marker before one submission, actual callback and terminal match, protection and retirement, one modeled result, exact cash and no residue. Track cancellation and timed exit separately. | Open |
| Ordinary cash and order evidence | Check ordered 0.35, 0.19, 0.01 and 0.39 cash debits per side for one micro with zero reported fees. When observed, verify the one-way temporary to provider bracket ID transition, isolated PositionAccount recovery and any target touch against the subsequent execution and single booking. Keep missing observations open. | Open |
| Several · VORB | Type 2 with live sizing and timing. Stop ≤400 ticks, target ≤2× stop and within native limit. | Open |
| Several · VBreak2 | Type 3 with live sizing and timing. Long / short stop ≤177 / 390 ticks, target min(2× stop, 457 / 130 respectively). | Open |
| Sizing | Fresh session reconciliation within two minutes before reservation, allowing two seconds of clock tolerance. Room = min(modelProfit, confirmedProfit) − floor. For stop risk S = ticks × $0.50, quantity = min(cap, max(1, floor(rate × room / S)), floor((room − 100) / (S + COST))). Skip below one. Rate 7.5% below relative floor +100, 10% at lock. | Open |
| Multiple prices and groups | Separate entry executions at different prices. Per fill match side, quantity, price, time, ID and distinct OCO pair. Verify stop-market and limit target from that fill at 0.25 tick, cumulative averages, protection covering exposure through reductions, valid sibling cancellation, no orphan. A single block fill leaves this open. | Open |
| Partial cancellation | Match unfilled entry remainder to terminal cancellation. Include late fills and protect actual filled quantity. Require independent terminal IDs and order evidence for any initially blank return. | Open |
| Residual exit | Sum filled entries less applied closing fills at each event. Verify signed exposure in all three views, no competing close, FPX request and return for the actual remainder only, terminal fills and sibling cleanup. Check partial FPX allocation and any retry independently, maximum two authored requests per reservation. | Open |
| Same date | For each flat round trip, gross = $2 × (sum of sale prices × quantities − sum of purchase prices × quantities). Add gross − RT × filled micros to cash, gross − COST × filled micros to model and daily. Confirm ledger, fees, posting sequence, state and realized date. No reset or floor change on re-reconciliation. At daily ≥$300 no new entry. Capture multiple reservations and cap evidence separately. | Open |
| Rollover | Across 17:00, one matching prior confirmed close. New relative floor = max(old floor, min(prior confirmed profit − 2,000, 100)). Model starts at confirmed, daily zero and four dates advance together. Confirmed ≤ floor means FAILED. Room below 400 at first start or rollover means STUCK. Neither permits continuation. | Open |
| Recovery | Independent stopped proof, reconciliation and new run. Record same-day preservation, next-date checks and uncertain-request evidence separately. | Open |

A reminder when min(modelProfit, confirmedProfit) ≥4,600 changes no balance or floor. Any unexplained cash movement remains an exception. No deduction in DEMO.

## 7. Recovery and completion

1. **On any fault** preserve the folder, finding and evidence. Notify the owner promptly with time, reason and available position and order counts. Missing evidence means unknown exposure. Stop progression. Check actual positions, pending requests, protection and service status immediately. No monitor switches off, requests a HOLD, cancels or flattens.
2. **For intervention** follow the funded [RECOVERY §§1–6](../impl_ff4/RECOVERY.md) with v6 identity and §3 C4. Ordinary HOLD can still allow protective actions. One operator obtains the funded manual handoff under the exclusive gate, verifies fresh matching acknowledgment and two advancing held/manual audits and keeps the switch present. Manual HOLD suppresses authored exits too. Reconstruct outstanding entries, late fills, FPX, OCO and platform activity with independent controls. If evidence stalls, use the independent emergency route without waiting on a heartbeat. Reconnection never clears the latch. No evaluation-only or live-host scripts on this fixture.
3. **Once independently flat and terminal** owner disables, confirms stop and stationary heartbeat, retires the run timer and preserves logs, database evidence, record and outstanding marker. Rebuild every date and posting. Close NT before durable replacement. Never erase a marker to obtain a pass. If handed off, release only the verified switch after reconciliation and 20 seconds of heartbeat stillness under exclusive instance lock, preserving gate and lock. No restart on unresolved facts, STUCK or FAILED.
4. **Planned demonstration** after a clean multi day and in-run rollover, use the clean stop in §5 and verify same-date record preservation. If the owner authorizes a flat-only restart check, first reconcile used history. While still in the same active session after final ORD, use a separate observation with `DrillOnly=true`, empty times and drill account, cap 1 and both fee inputs −1. [Validate](../impl_ff6/FastFunded50K.cs#L4862) refuses a cash-only entry setting in this observation. Verify unchanged same-day values and stop flat again. Keep this outside the ordinary kit and its timer. Do not squeeze it into the maintenance break. For ordinary recovery repeat §§2–4 with a fresh folder and calendar on a fresh date, restored reviewed Simulation fees and approved cap, new run and advancing audits. Verify prior-close carry, history, exact balance and no marker. A clean restart proves only that case. Keep unresolved-order recovery separate. Never induce connection cuts, restarts in exposure or type 4 drills in funded mode.
5. **Closeout** continue full dates for open cases and label any separately controlled evidence for reviewer disposition. Never claim an unobserved branch passed. After final ORD, owner stops flat and retires monitoring as in §5. Submit the masked dated worksheet, B/D/E gate references and remaining exceptions for the funded decision. No DEMO result authorizes real-money use.
