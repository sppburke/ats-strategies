# FastFunded50K v3 recovery for simulated instances

**Keep the manual switch in place through shutdown and reconciliation.** Ordinary HOLD blocks entries but can still allow an entry cancellation or an emergency FPX. Manual HOLD disables new order actions authored by this instance and prevents automatic retirement of an outstanding marker. Removing the switch cannot rearm that instance. A submitted request, protective orders, late fills, OCO activity, StopCancelClose, session liquidation and other instances can still change simulated exposure.

This is the [FastEval50K v41](base_v41/RECOVERY.md) handoff procedure adapted for the funded simulation. It does not qualify a live deployment; RFF2 §§4–5 ordinary funded live protection is out of scope for v3 and **live funded use remains withheld** (see [CHANGES.md](CHANGES.md#out-of-scope-live-handling-rff2-45)). Scheduled type 4 drills and cash-only calibration require evaluation mode and are unavailable. An empty `DrillOnly=true` schedule suppresses ordinary entries for flat observation and exercises the inherited v40/v41 idle-history and reconciliation checks described below. Keep `DrillTimes` empty.

## 1. Identify the instance and preserve evidence

- Locate the actual user data path from the watchdog line. The default directory is `Documents\NinjaTrader 8\FastFunded50K\`. Match the exact account, contract, strategy row and current run ID to the startup log, record and advancing heartbeat. The namespace and class are `NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K`. Require `FastFunded50K v3, module <GUID>, Calculate=OnBarClose` in DataLoaded and immediately before `startup` in the account log. Match the installed module. Generic Output and chart text still use `FastEval50K`.
- V1, v2 and v3 share this state root and format-9 records. `FastEval50K` and legacy `FastPass50K` each have independent switches, gates and locks. A handoff here affects only the funded instance. Verify every other instance's status independently. Preserve previous records and outstanding markers. No automatic migration from an evaluation account is supported.
- The filename stem replaces every non-letter and non-digit with an underscore. Resolve collisions using the exact `account=` value. For `DEMO-1` the files are `DEMO_1.txt`, `DEMO_1.log`, `DEMO_1.txt.heartbeat`, `DEMO_1.lock`, `DEMO_1.manual` and `DEMO_1.manual.gate`. Keep the lock and gate. Their existence alone proves no ownership.
- Preserve read-only snapshots of all evidence, including any temporary record or `.v8` backup. Assign one recovery operator. Establish an independent view of the entire simulated account and its order controls before relying on a handoff. Continue monitoring during the procedure. A 30-second poll can miss a 15-second protection alarm.

**First startup.** With no saved state, automatic initialization needs a positive configured baseline, cash within $0.005 of that baseline and `FloorOverride=0`. The diagnostic `funded startup requires reconciled balance, floor and daily history` means the strategy cannot infer today's P&L and the prior floor. A $300 gain may already exhaust the day cap. A $350 room balance may already require STUCK on rollover. Never adopt current cash as a shortcut. A matching balance alone cannot establish that an instance is unused. For previously used fixtures verify the complete history while stopped and supply reconciled state before a restart.

**Inherited v40/v41 `DrillOnly=true` flat-observation checks.** When observing a flat simulated fixture with `DrillOnly=true` and empty `DrillTimes`:
- On initial reconciliation, restart with an existing record, and trading-date rollover, v3 repeats `IdleHistory(false)` after `ReadCash()`, rechecks `Connected()`, `AccountFlat()` and `ExposureAgrees()` (`cannot reconcile until connected and flat` on failure), and compares the latest USD cash event against cached cash before advancing or saving the record.
- Initial history validation checks aggregate execution totals by order ID, terminal attachment states, MNQ quarter-point ticks, weighted averages (`1e-6` multi-micro tolerance, exact for 1 micro), learned Market OCO collisions across order rows and execution attachments, and unexplained aggregate fill deficits.
- While validated, clear of HOLD/recovery and idle with valid state and no cash wait, an `OnPositionUpdate` for the instrument also performs a nonblocking `IdleHistory(false, true)` scan; collection lock contention, read errors or inventory disputes latch `unexplained account history`.
- Idle history rechecks retained original initial executions (including ID, quantity, price, attachment and verified historical fees) even when a matching replacement appears in `Account.Executions`. A clean later snapshot cannot clear HOLD.

A failed start can leave a lock or log without a record. Missing state with prior lock, log or heartbeat evidence causes HOLD. Preserve it all and reconcile. A fresh folder with a pre-existing manual request can be refused before creating a record or starting a watchdog. An existing instance started under manual HOLD observes only and does not adopt prior orders. For a clean first-start rehearsal, wait for a successful `session` line, a valid baseline record and the actual `watchdog started` line before requesting the switch.

## 2. Request the handoff under the exclusive gate

Use the verified funded `.manual` filename on the strategy host. Run the whole PowerShell block together for a simulated rehearsal. It uses exclusive access to the sibling `.manual.gate`, the same gate the strategy holds through stop and target instructions, entry, cancellation, FPX and final record replacement. An action already holding the gate can finish first. Do not create a request with an editor or a command that skips the gate.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $path = Read-Host 'Full path to the verified account .manual file'
    if (-not [System.IO.Path]::IsPathRooted($path) -or
        [System.IO.Path]::GetExtension($path) -cne '.manual') {
        throw 'Expected an absolute .manual path'
    }
    $gate = [System.IO.FileStream]::new(
        $path + '.gate', [System.IO.FileMode]::OpenOrCreate,
        [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    try {
        Write-Output ("Request starting at {0:o} UTC for {1}" -f [DateTime]::UtcNow, $path)
        $request = [System.IO.FileStream]::new(
            $path, [System.IO.FileMode]::CreateNew,
            [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        try { $request.Flush($true) }
        finally { $request.Dispose() }
    }
    finally { $gate.Dispose() }
    Write-Output ("Request creation completed at {0:o} UTC for {1}" -f [DateTime]::UtcNow, $path)
}
```

If the gate is busy, establish what the outstanding action did before retrying. If creation, flush or close fails, inspect the existing switch and run ID. Never overwrite an existing switch for a new timestamp. A strategy-side `manual gate unavailable` or `manual switch unavailable` latches manual HOLD. Either message alone leaves acknowledgment unresolved.

## 3. Verify detection and authority

Require the switch to exist and find a fresh matching line for its full path and the previously recorded run.

```text
MANUAL ON UTC <timestamp> <full path>\DEMO_1.manual, run=<id>, HOLD, no authored orders until reconciliation and restart
```

Compare the embedded UTC time to request start. Detection can precede completion of the helper. An already held instance can also log an additional safety fault. Look for two successive fresh heartbeats for that run with advancing `dispatchUtc` and `lastCompletedAuditUtc` after detection. The watchdog interval is about five seconds. Require all nine keys, no duplicates, and `completed=True`, `held=True`, `manualHold=True` in both samples.

| Running, validated rehearsal | Required in both acknowledgments | Record |
| --- | --- | --- |
| Clean flat | `stateOk=True`, `validated=True`, `recoveryRequired=False` | Clean and reconciled |
| Outstanding reservation | `stateOk=True`, `validated=True`, `recoveryRequired=True` | `status=RECOVERY`, `recoveryRequired=1`, exact pending signal and trading date |

A stale, stopped, unvalidated or faulted instance may never produce these acknowledgments. A heartbeat proves only that a strategy audit ran. If handoff evidence is incomplete, keep authority unresolved until independent evidence establishes that the old instance has definitively stopped or lost submission authority. Confirm no other instance can compete. Allow for changes caused by disable or shutdown.

## 4. Reconstruct orders and exposure

Use the complete simulated Orders, Executions and Positions views across instruments. Check connection, account, instrument, unique IDs, signed quantities, side, order type and prices, cumulative fills, OCO groups, execution prices, commissions and cash. Repeat any incomplete, changing or unreadable scan. Recompute signed exposure after every event and compare strategy position, PositionAccount, direct positions and execution history. A flat display can precede a late fill.

1. For a working entry, establish the outstanding remainder and any pending cancellation. Confirm its terminal state against all cumulative executions. Recheck attached protection after every late fill.
2. Locate every FPX and platform request, even a timed-out, null or uncertain submission. The strategy permits at most two authored FPX requests for a reservation. A first refusal normally waits 30 seconds before retry. On `refused, FPX exhausted, verify remaining exposure now`, reconcile immediately. A pending request can still execute. Avoid competing closes.
3. For each protective pair verify both legs, OCO identity, actual prices, residual quantity and terminal evidence. Check for triggered stops and surviving siblings. Multiple fills can have distinct pairs. A partial FPX may leave ambiguous lot attribution. Reconcile each protective cancellation independently.
4. Once exclusive responsibility and the remaining signed quantity are established, the designated operator coordinates any residual simulated close. Check account, contract, signed position and matching confirmation before acting. An uncertain dialog or missing terminal result leaves the request outstanding. Reinspect after each change until every instrument is flat and no working or unresolved order remains.

Connection loss stays latched even if services recover and all visible rows agree. Preserve the initial loss, subsequent reconnect observations and missing or delayed callbacks. An ordinary trade-enabled startup cannot defer a Connecting / Connecting event. Only an empty DrillOnly start with both bound services still reporting Connected can defer until the first timer sample. Require `connection confirmed, deferred update cleared` for an actual deferral. A failed sample or service getter requires stopped review.

## 5. Stop and reconcile with the switch present

Preserve the Output, TraceOrders, strategy log, heartbeat, record, simulated service history and Control Center evidence. Once exposure is resolved, stop the instance, verify loss of authority and repeat the position and outstanding-order checks. Match the exact run ID in the last shutdown line and exclude intervening startups.

```text
watchdog stopped, recovery required=<bool> <signal>, stateOk=<bool>, validated=<bool>, run=<id>
```

`validated` reflects the pre-shutdown state. Check the recorded pending signal against the heartbeat and final log. A false recovery flag alone cannot prove a clean stop. Never edit an in-use record.

While stopped, reconstruct every Chicago trading date from the original baseline, executions, modeled cost, posted fees and final cash. Reconcile late fills and amendments. Unknown or inconsistent round-turn fees, interim gross cash, an unexplained external adjustment or a write failure require independent review. Payouts in the historical chain are simulated rows. A reminder about buffer and reserve in the realtime path does not post a payment.

Verify all 17 distinct format-9 keys. A valid pending format-8 record can be fenced as format 9 with its original bytes retained at `<stem>.txt.<guid>.v8`. Preserve the backup. Never roll back to bypass a reservation.

| Fields | Required evidence |
| --- | --- |
| `format`, `account`, `mode`, `FundedVersion` | Exactly 9, the original identity, `funded` and 11 |
| `start`, `floor` | Original positive baseline and relative ratcheted floor. At the defaults the permitted floor is −$2,000 through +$100. |
| `confirmedProfit`, `modelProfit`, `dayPnl` | Reconciled cash less baseline, modeled profit, and that day's modeled result. The cap uses the saved day value. |
| `lastEod`, `confirmedDate`, `modelDate`, `dayPnlDate` | One reconciled Chicago trading date in `yyyy-MM-dd` form. On a valid new date the prior confirmed close ratchets the floor and the daily result resets. |
| `status`, `recoveryRequired`, `pendingSignal`, `pendingDate` | While reserved, RECOVERY, 1, the actual signal and its date. Once independently reconciled, 0 for the flag, empty pending fields and the reconciled status (empty, FAILED or STUCK). |

Preserve the historic baseline and prior-day floor. Verify the $300 daily cutoff and the below-$400 rollover rule independently. Install a reconciled replacement only while stopped and with all values supported. Clearing flags or discarding files alone destroys evidence. If the history cannot be reconciled, leave the instance disabled.

## 6. Release and restart rehearsal

Verify the exact row is disabled, shutdown is recorded, the switch and gate still exist and the matching state, log, heartbeat and lock belong to the same stem. Acquire the existing `.lock` exclusively. While holding it, require the stopped run's heartbeat to remain stationary for 20 seconds. Only after all checks and reconciliation succeed, remove **only** the verified `.manual` file under that lock. Preserve the gate and lock files. If any check fails, leave the switch in place. Normal stopped removal has no OFF acknowledgment. Premature `MANUAL OFF UTC` leaves manual HOLD latched. Re-establish the switch under the gate while recovery continues.

For a flat simulation rehearsal use an empty schedule with `DrillOnly=true`. Require a different run ID, verified v3 module and account, matching contract and dates, connected services, flat views, correct baseline, floor, daily value and status, no pending marker and a new `watchdog started` line. Require two advancing successful audits showing `stateOk=True`, `validated=True`, `recoveryRequired=False`, `held=False` and `manualHold=False`. Verify switch absence, then disable and confirm a clean shutdown. Any new HOLD, STUCK, FAILED or marker needs review. The [offline fixtures](SCENARIOS.md) cannot verify Windows host sharing, installed callback sequencing or independent operator controls.
