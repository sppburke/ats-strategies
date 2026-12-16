## 1 Containment

**The watch and morning scripts are observation-only apart from the single manual HOLD request.** The broader runbook includes the deliberate creation and enablement of the calibration row.

| Command path | Effect |
|---|---|
| `box_ps.sh state_read.ps1` | Reads the record, heartbeat, file inventory and log. |
| `state_eval.py`, `runs_check.py`, `diag_conn.py` | Local evidence evaluation. No account action. |
| `job.sh tabs_full.py` | Reads the Simulation account and Control Center grids. Changes window position, focus and selected tab only. |
| `reconcile.sh FLAT/CAL` | Reads the grids, strategy files and SQLite database in read-only mode. |
| `fp_3_inspect_off.py` | Returns from `INSPECT_ONLY` before reaching the switch code. |
| `box_ps.sh manual_on.ps1` | Creates the verified account’s `.manual` switch under the exclusive gate. |
| `row_setup.sh cal`, `enable_row.sh cal` | Creates the disabled calibration row and enables it. See §7 concerning the existing enable helper. |

I found no path from either monitoring script to an order submission, cancellation, position close, row disable, dialog confirmation or switch release.

The HOLD itself has an important consequence. Per `RECOVERY.md` §§2–3 and v40 lines 3422–3475, it blocks subsequent authored risk-reducing actions, including the timed exit. It cannot recall an action already dispatched. An unnecessary HOLD while long can therefore leave the micro open beyond its intended ten minutes.

## 2 HOLD conditions

The basic design is appropriate for the owner's chosen arrangement. In particular, it avoids requiring simultaneous agreement between independently sampled grids and the heartbeat.

The actual v40 live-trade rules are as follows.

| Item | Source behavior |
|---|---|
| Entry | `FPL1_<32 lowercase hexadecimal characters>`, Buy 1 Market |
| Protection | `Stop loss`, Sell 1 Stop Market, entry minus 10.00 points |
| Target | `Profit target`, Sell 1 Limit, entry plus 20.00 points |
| Authored exit | `FPX1_<entry signal>`, potentially `FPX2_<entry signal>` after a settled refusal |
| Entry timing | Scheduled 18:30 bar, bar age permitted from −2 to 120 seconds |
| Exit timing | Ten minutes from dispatch, subject to the session safety deadline |
| Strategy alarms | Protection settlement 15 seconds, order acknowledgment 30 seconds, cash confirmation 60 seconds |
| Heartbeat | Five-second timer, with separate dispatch and completed-audit timestamps |

These follow from v40 lines 1829–1850, 1964–2015, 2248–2254, 5106–5108, 5261–5303, 5316–5345, 5501–5535 and 5609–5665.

The configured entry and exit windows provide reasonable tolerance. Keeping an outstanding FPX alongside the protective pair is also correct. A normal timed exit can temporarily have all three outstanding sell orders.

**I reproduced the following missed decisions using additional synthetic observations against the supplied evaluator.**

| Observation | Actual decision | Required decision |
|---|---|---|
| Two working stop orders | CONTINUE | ORDER |
| Additional working Buy after the entry filled | CONTINUE | ORDER |
| Sell order named `FPXjunk` | CONTINUE | ORDER |
| Stop remains `CancelPending` or `Submitted` | CONTINUE | NO_STOP |
| Stop Market at the wrong price, or Stop Limit | CONTINUE | NO_STOP or ORDER |
| Exit timestamp earlier than entry timestamp | CONTINUE | EXECUTIONS |
| Previously observed entry replaced by another execution ID | CONTINUE | EXECUTIONS |
| Twelve-second observation cycles, continuously missing stop for two minutes | CONTINUE | NO_STOP |
| Three reads with both heartbeats missing but valid box times | CONTINUE | BLIND |
| Advancing dispatch timestamps with a frozen completed audit | CONTINUE | STALE |
| First exit view flat with a surviving sell order, followed by successful `cal_done` | END NORMAL | Continue observing |

The protection and asynchronous-exit findings are directly relevant to R134 §§3.4–3.5.

## 3 Implementation

All supplied offline tests passed.

| Suite | Result |
|---|---:|
| `python3 tests/test_cal_eval.py` | 28/28 |
| `bash tests/test_watch_e2e.sh` | 2/2 |
| `bash tests/test_morning.sh` | 3/3 |

Both shell scripts also passed `bash -n`. I repeated the watch end-to-end tests explicitly using the evaluator in the review copy.

The tests establish the intended basic workflow. They leave several important transitions uncovered.

- **PRE can arm incorrectly.** A baseline accepted before startup qualification is retained indefinitely. I reproduced arming with a later two-micro account view. A late clean restart and reconciliation can also arm after 18:24:30.
- **PRE intercepts a HOLD already requested.** A failed FLAT reconciliation followed by HOLD START remained in PRE through 18:56, with zero acknowledgment attempts and no END decision.
- **EXITED is sticky without rechecking flatness.** I reproduced END NORMAL after an intervening account observation showed an open position.
- **The acknowledgment predicate is insufficient.** `id.manualOn` covers the whole log, including the earlier flat rehearsal. A failed `handoff_ack` verdict still produces `ack=True`.
- **The hard stop is checked only between cycles.** A running external command can extend the watch beyond the stated hard stop.

The ordinary one-request mechanism works. The persisted HOLD prevents a second evaluator request, and the evaluator-failure branch checks for a previous request file. The evaluator-failure branch correctly makes no attempt to disable the strategy.

There is also a deterministic incompatibility between overnight operation and the existing verdict predicates, detailed in §4.

## 4 Morning

The normal switch-off detection is sound. The poll requires a stationary heartbeat for the recorded run and a successful complete-log `runs_check.py`. The subsequent inspection independently checks the disabled row and the other rows.

The normal stopped route `r3 --expect-recovery True` and the emergency route after a watch HOLD are appropriate. Exit 3 correctly goes to the owner. The complete account view requires both zero positions and zero nonterminal orders.

**A normal overnight calibration will nevertheless fail the current stopped and CAL checks.**

The reason is specific to this configuration.

1. With `VerifiedRoundTurn=-1`, `BookTrade()` sets `expectedNetCash` to NaN and issues the expected commission HOLD (v40 lines 3977–3997).
2. `ConfirmTrade()` cannot commit that trade because `ValidCash(NaN)` is false (3943–3946, 4109).
3. The watchdog continues running. After 60 seconds it records an additional safety fault with reason `trade cash or cleanup unconfirmed for 60 seconds` (5529–5535, 5837–5848).
4. `state_eval.py` and `demo_reconcile2.py` reject that additional fault.

I replayed this using the real supplied verdict logic and a synthetic completed timed-exit history.

| Check | Before that timeout | With only that timeout added |
|---|---|---|
| `cal_done` | PASS | FAIL, exit 1 |
| `runs_check.py` | ALL RUNS STOPPED | ALL RUNS STOPPED |
| `stopped --route r3` | PASS | RECOVERY UNRESOLVED, exit 3 |
| CAL with synthetic matching database and grid observations | 213 checks passed | Exactly one failed check |

This is an **E defect on the normal path**. The former immediate-OFF arrangement avoided this particular incompatibility.

B8 correctly requires an independent evidence review before using any calibration figure. Retain that requirement and `POSTING UNVERIFIED`.

## 5 Runbook

The configuration matches R135 §4.3 and the supplied row-configuration tools. The scheduled clean restart, loaded module ID, predecessor route, flat qualification and startup connection checks are appropriate.

The principal procedural gap is B2. The watch is launched only after the enable wrapper returns. That wrapper permits successive waits of 650, 200 and 650 seconds. A delayed enable or inspection can therefore leave the enabled strategy without its watch through the entry window.

The emergency instructions also overstate the protection provided by HOLD. Outstanding orders can execute, protective orders can be absent or cancelled, and competing closing executions can reverse the position. The owner’s morning switch-off must account for residual exposure.

The two owner decisions can remain unchanged.

## 6 Required fixes

### S1 — Start the watch before waiting for enablement

`RUNBOOK_cal_fe.md` B0–B3 and `cal_watch.sh` lines 56–65.

Replace B2 with the following procedure.

> Verify the completed environment and fresh run folder. Start the watch and morning timer using absolute paths. Require the watch START finding before invoking `enable_row.sh cal`. The watch waits for the enable result without starting a desktop job. Publish `R/enable.ok` only after `ROW ON: cal`. Publish `R/enable.failed` on any other result. A failed result or absence of `enable.ok` at START_BY requests HOLD START once.

Use a one-second wait loop before the first observation, bounded by START_BY. The existing offline tests can create `enable.ok` in their stub run folders.

Before enablement, require successful environment parsing, the intended production tools directory, today’s EVENING, the correct following trading date and a fresh writable evidence folder. A watch startup failure means no enablement.

Bound each PRE external command by the remaining seconds to START_BY. Bound every subsequent command by the remaining seconds to `endsec`, using GNU `timeout` with a short kill grace. Never pass zero as a timeout duration. Call `decide tick` when a deadline is reached, before starting another observation.

This closes the interval in which a slow desktop job can prevent the independent HOLD request.

### S2 — Enforce PRE qualification and its deadline

`cal_eval.py` lines 145–149 and 185–214.

Change the PRE branch to:

```python
if st["phase"] == "PRE" and not st["hold"]:
```

At the beginning of that branch, before calling `stage` or accepting evidence, add:

```python
if now >= at(env, env["START_BY"]):
    return hold("START", "qualification deadline reached")
```

Apply the same deadline check on the `recon` result before accepting it.

Change line 197 to `if tf is not None:`. Check every PRE view against the baseline. Set `baseline_ok` and `base_exec_ids` only when both `start_ok` and `recon_ok` are already true.

After arming, continue checking positions, execution inventory and cash on complete views finished before WINDOW_OPEN. Keep the existing early-order and early-execution checks.

A prior HOLD must always reach the acknowledgment branch, including START and PRE_STATE.

### S3 — Recognize only the actual order inventory and protection

`cal_eval.py` lines 22–24, 274–295 and 331–339.

Use the actual first-drill signal and FPX forms:

```python
ENTRY_RE = re.compile(r"FPL1_[0-9a-f]{32}")
FPX_RE = re.compile(r"FPX[12]_(FPL1_[0-9a-f]{32})")
```

Use `fullmatch`. Save the entry execution’s `Name` and `Order ID` with its ID. Require an FPX suffix matching that entry signal when available. Compare the entry signal with the current reservation when the latter becomes available.

For each nonterminal order, require the following action and type, with quantity one.

| Role | Action | Type |
|---|---|---|
| Entry | Buy | Market |
| Stop loss | Sell | Stop Market |
| Profit target | Sell | Limit |
| FPX | Sell | Market |

Reject multiple simultaneous orders of any one role. Allow one FPX together with both protective legs. Reject an additional Buy after an already observed entry, while allowing the same entry order to appear in the scan that first discovers its execution.

For protection, replace the substring test at line 332 with a predicate requiring:

```python
o["Name"] == "Stop loss"
and o["Action"] == "Sell"
and o["Type"] == "Stop Market"
and o["State"] in ("Accepted", "Working")
and o["Quantity"] == "1"
and o["Filled"] == "0"
and float(o["Stop"].replace(",", "")) == (
    float(st["entry"]["price"].replace(",", "")) - 10.0
)
```

Require the protective OCO to match the entry execution ID and the target limit to equal entry plus 20.00 when those rows and the entry are available. Preserve the existing protection grace period. A pending cancellation must never count as coverage.

### S4 — Enforce execution chronology, identity and entry deadlines

`cal_eval.py` lines 283–328.

Require the execution `E/X` field to be `Entry` for the Buy and `Exit` for the Sell. For two executions add:

```python
et = tab_time(entries[0].get("Time"))
xt = tab_time(exits[0].get("Time"))
if et is None or xt is None or xt < et:
    return hold("EXECUTIONS", "invalid execution chronology")
```

Allow equality at displayed one-second precision.

An already recorded entry or exit with a different execution ID, order ID or signal is EXECUTIONS. Treat disappearance of established execution evidence as an unusable view for BLIND counting.

At ENTRY_LATEST, test for a remaining Buy independently of `phase`. Test MISSED whenever no entry was observed and the complete view has no position or working entry. A transient position that previously moved the state to IN_TRADE must not suppress these checks.

### S5 — Correct all four elapsed-time confirmations

`cal_eval.py` lines 312, 336, 342 and 347.

In each elapsed-time expression replace the penultimate observation `[-2]` with the first observation `[0]`.

For example:

```python
(at(env, pe[-1]) - at(env, pe[0])).total_seconds() >= 20
```

Reset each sequence when its adverse condition clears. In particular, clear `nostop` and `late` when the position is absent. Record entry `seen` using the completed observation time `now_s`.

Otherwise any sequence of cycles shorter than 20 seconds can indefinitely evade EXPOSURE, NO_STOP, LATE_EXIT and ORPHAN.

### S6 — Detect unusable heartbeats and stalled audits

`cal_eval.py` lines 86–95 and 243–252.

Require both heartbeat samples to contain a run, parseable dispatch and audit timestamps, and the six Boolean flags used by `state_eval.py`. Reject missing samples and invalid box timestamps as unusable state reads.

Check both observed run IDs against the accepted run. A different nonempty run is RUN.

Extend the stale predicate with:

```python
c1 = utc(sr.get("hb1.lastCompletedAuditUtc"))
c2 = utc(sr.get("hb2.lastCompletedAuditUtc"))
stale = (
    stale or c2 <= c1
    or sr.get("hb2.completed") != "True"
    or (n2 - c2).total_seconds() > 60
)
```

Count consecutive stale observations while exposure is possible. Preserve the two-read threshold. This catches unsuccessful watchdog audits even when dispatch timestamps continue advancing.

### S7 — Require current flatness before END

`cal_eval.py` lines 253–265 and 320–324.

Enter EXITED only on a complete observation satisfying:

```python
flat_done = (
    not tf["pos"] and not tf["nonterm"]
    and len(entries) == 1 and len(exits) == 1
)
```

If an ensuing complete observation no longer meets that condition, return to IN_TRADE and resume the exposure and protection checks. Invalidate eligibility for END on an unusable account view until another complete qualifying view arrives.

Run `cal_done` only with that current flat evidence. This permits an ordinary outstanding sibling cancellation to settle and allows ORPHAN to reach its second observation.

Remove the early END at lines 263–265. At END_BY request HOLD if no accepted normal end or earlier HOLD exists, including EXITED with three failed verdicts.

### S8 — Correct the emergency and morning switch-off instructions

Replace automatic-action lines 25–28 and Emergency step 3 with:

> Manual HOLD blocks subsequent strategy-authored order actions, including timed and emergency exits. Earlier requests, attached orders, OCO handling and platform actions can still affect exposure. Protection, flatness and exclusive authority remain unverified until independently established. Keep the switch installed.

Add to B6:

> Before clearing Enabled, check the current DEMO positions and nonterminal orders. If exposure, working orders or uncertainty remain, follow RECOVERY.md §§3–5 for that condition. Do not assume disabling preserves protection or resolves exposure.

This preserves the owner's manual morning procedure.

### E1 — Avoid false early-order and instrument HOLDs

`cal_eval.py` lines 23, 272, 277, 292 and 306.

Accept the two display forms already recognized by the approved tools:

```python
CONTRACTS = {"MNQ MAR27", "MNQ 03-27"}
```

Use membership in this set for positions, orders and executions.

At line 306, use `now < at(env, env["WINDOW_OPEN"])` for an entirely pre-window observation. For a scan straddling WINDOW_OPEN, use the actual order timestamp to establish an early order.

I reproduced a false ENTRY_TIME on a scan beginning at 18:29:28 and discovering an ordinary order at 18:30:01.

### E2 — Accommodate the expected overnight cash timeout

Apply this narrowly to the calibration copies of the verdict predicates. Preserve all raw logs.

Use a shared predicate equivalent to the following:

```python
def cal_faults(lines):
    faults = [l for l in lines if re.match(
        r"\S+ \S+ additional safety fault: ", l)]
    expected = (
        "additional safety fault: trade cash or cleanup "
        "unconfirmed for 60 seconds"
    )
    if len(faults) != 1 or faults[0][24:] != expected:
        return faults
    cash = [l for l in lines if l[24:].startswith(
        "cash expected NaN from 50565.08,")]
    if len(cash) != 1:
        return faults
    span = lines[lines.index(cash[0])+1:lines.index(faults[0])]
    if not any(l[24:].startswith(
            "HOLD: commission unverified,") for l in span):
        return faults
    if not any(l[24:].startswith("closed long 1 micros,")
               for l in span):
        return faults
    from datetime import datetime
    def stamp(l):
        return datetime.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f")
    age = (stamp(faults[0]) - stamp(cash[0])).total_seconds()
    return faults if age < 58 else []
```

The 58-second lower bound uses the existing two-second timing tolerance.

Make these substitutions:

- `state_eval.py:191,244` — use `not cal_faults(upto)` for route `r3` only. Leave all other routes unchanged.
- `state_eval.py:364` — use `extra = cal_faults(after)`.
- `demo_reconcile2.py:361` — use `not cal_faults(seg)` in the existing CAL check.

Keep every other settlement, marker, commission HOLD and reconciliation requirement unchanged.

I tested this predicate in memory. The normal overnight history passed the active, stopped and 213-check CAL predicates. An unrelated exposure fault, premature timeout, duplicate timeout and finite expected cash remained disqualifying.

Update the offline fixtures to carry the real FPX name, execution roles, matching OCO and correct bracket prices, and complete heartbeat flags. Add the adverse observations in §2, late PRE qualification, PRE HOLD acknowledgment and the overnight timeout as regression cases.

## 7 Notes

1. **E** — `handoff_ack` needs `--drill 18:30` for an unmarked scheduled handoff. I verified the real verdict fails without it. Set `ack=True` only after its exit 0, and exclude PREV_RUN from `run_seen`.
2. **E** — `entry_cash` currently captures pre-entry cash. Capture the first attributable post-entry, pre-exit cash observation instead. Pass `-` if unavailable. The current value produces a false zero debit while CAL still returns RECONCILED.
3. **E** — `morning_done` prevents the documented manual B7 rerun. Change line 24 to `[ "$MODE" = poll ] && [ -e "$DONE" ] && exit 0`.
4. **E** — `diag_conn.py` can report no Connecting on an empty input. Require a matching startup and successful SR evidence for each P3 run.
5. **S boundary** — The approved `fp_3_enable.py:399–413` contains a rollback disable attempt. For literal no-OFF behavior, reject `desired=False` immediately after the existing blockers check in the calibration enable copy.
6. **E** — The existing enable wrapper acknowledges the specific startup notice through `conf_ok.py`. The runbook’s blanket description of dialog behavior is consequently broader than the actual command chain.
7. **E** — Treat failed or unacknowledged HOLD requests as unresolved authority in findings. Three unsuccessful acknowledgment reads cannot establish handoff.
8. **E** — The supplied end-to-end watch test uses the production absolute evaluator path. I independently repeated it against the review copy.
9. **E** — The reviewed copy was left unchanged. Windows execution, the separately reviewed rename and the external transport wrappers were outside this offline verification.

RESULT: READY AFTER FIXES