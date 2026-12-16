# FastFunded50K v4 recovery and live operating guide

**Keep the manual switch in place through shutdown and reconciliation.** Ordinary HOLD blocks new entries but can still allow an entry cancellation or an emergency FPX. Manual HOLD disables every new order action authored by this instance and prevents automatic retirement of an outstanding marker. Removing the switch cannot rearm that instance. A submitted request, protective orders, late fills, OCO activity, StopCancelClose, session liquidation and other instances can still change account exposure.

FastFunded50K v4 inherits the full ordinary multi-micro live protection engine from [FastEval50K v43](base_v43/RECOVERY.md) (RFF2 §§4–5, [R143](reviews/R143_code_review_v42.md) §3.1–3.7, go-live C2, C3 and C5) together with funded preset 11, RFF1b §5.7 first-startup rules and C8 `FastFunded50K` prefixes. Scheduled type 4 drills require evaluation mode (`!Funded`) and remain unavailable; keep `DrillTimes` empty. An empty `DrillOnly=true` schedule suppresses ordinary entries for flat observation. Installed NinjaTrader 8.1.9.1 compilation, the installed Analyzer run, supervised provider observation and fee verification (`VerifiedRoundTurn = -1` default) remain required before real-money deployment.

## Ordinary live trades in v4 (changes from v3)

1. **Plain numeric account refusal (C3):** `StartLive` refuses any `Account.Name` consisting solely of ASCII digits (`\A[0-9]+\z`, including leading zeros) with `HOLD: plain numeric account refused (no new entries until restart)` before binding, lock/log/heartbeat creation or trading. Check NinjaScript Output (`FastFunded50K ...`) if the row holds immediately without creating files. Passing this check does not verify that the intended funded account was chosen in Control Center.
2. **Unavailable reconciliation cash wait (C5):** During ordinary (`DrillOnly=false`) reconciliation, if cached USD `CashValue` is unavailable (`<= 0` or `NaN`), v4 logs `waiting for account cash` and waits up to 60 seconds without saving state or trading. Valid matching cash releases reconciliation; expiry latches `HOLD: account cash unavailable for 60 seconds` (or `cash unavailable for 60 seconds`). Finite cash discrepancies and invalid cash during `DrillOnly=true` still hold immediately with `unexplained cash difference, reconcile account history`.
3. **Prior activity and first-startup checks (v42/v43 + RFF1b §5.7):**
   - On an ordinary first start (`DrillOnly=false`, no saved record), any visible prior order or execution in `Account.Orders` / `Account.Executions` latches `prior activity requires reconciliation` even at the exact starting balance.
   - On any first start (ordinary or `DrillOnly=true`), automatic initialization additionally requires a positive `AccountStartBalance`, observed cash within $0.005 of `AccountStartBalance` and `FloorOverride=0`; otherwise v4 latches `funded startup requires reconciled balance, floor and daily history`. Never adopt current cash as a shortcut.
   - First-day funded status evaluates `STUCK` immediately (`DecideStatus(newDay || Funded)`).
4. **Ordinary multi-micro protection and cash-only fees (v42/v43 + C2):**
   - Active funded signals are type 2 (open VORB) and type 3 (midday VBreak2), sized up to `MaxMicros` (default 40). Every ordinary live reservation retains callback and account order/execution evidence, per-lot OCO protective pairs, cumulative weighted fill averages, increasing entry-fill prefixes, repeated protective reductions, first ID/OCO binding on unchanged objects, callback-only cancellation evidence, early stop-quote touches and previously visible terminal IDs.
   - On `incomplete account evidence` or `inconsistent trade evidence`, verify actual protection, entry remainders and closing fills immediately; neither a later flat snapshot nor a reconnect clears the latch.
   - A proven partial close whose settled closing fills, basis, fees and post-execution cash event match the cache can authorize cancelling an unfilled entry remainder or exiting a protected residual quantity (`partialCash`); confirm sibling cancellation and exposure independently before intervening.
   - **Cash-only ordinary fees (C2):** `VerifiedRoundTurn` defaults to `-1` (first fill holds with `commission unverified, reconcile calibration trade and cash manually`). Once actual round-turn fees are verified on the target broker feed, if commissions are debited only from `CashValue` (`Execution.Commission == 0`), ordinary funded trades (`DrillOnly=false`, `DrillTimes=""`) accept `CashOnlyEntryPerMicro >= 0` with `VerifiedRoundTurn > 0 && CashOnlyEntryPerMicro <= VerifiedRoundTurn`. Keep `CashOnlyEntryPerMicro = -1` when `Execution.Commission` reports actual fees.
5. **Identity prefixes (C8):** All Output messages, build lines and chart status text now use `FastFunded50K` (`FastFunded50K v4, module <GUID>, Calculate=OnBarClose`, `FastFunded50K <timestamp> ...`, `FastFunded50K live log unavailable: ...`, `FastFunded50K: funded range ...`, chart text `FastFunded50K  <status>  profit ...`).

## 1. Identify the instance and preserve evidence

- Locate the actual user data path from the watchdog line. The default directory is `Documents\NinjaTrader 8\FastFunded50K\`. Match the exact account, contract, strategy row and current run ID to the startup log, record and advancing heartbeat. The namespace and class are `NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K`. Require `FastFunded50K v4, module <GUID>, Calculate=OnBarClose` in `DataLoaded` and immediately before `startup` in the account log.
- V1, v2, v3 and v4 share this state root and format-9 records. `FastEval50K` and legacy `FastPass50K` each have independent switches, gates and locks. A handoff here affects only the funded instance. Preserve previous records and outstanding markers. No automatic migration from an evaluation account is supported.
- The filename stem replaces every non-letter and non-digit with an underscore (`DEMO-1` -> `DEMO_1.txt`, `DEMO_1.log`, `DEMO_1.txt.heartbeat`, `DEMO_1.lock`, `DEMO_1.manual`, `DEMO_1.manual.gate`). Keep the lock and gate files; their existence alone proves no ownership.
- Preserve read-only snapshots of all evidence, including any temporary record or `.v8` backup. Assign one recovery operator and maintain an independent order-control route. A 30-second poll can miss a 15-second protection alarm.
- A failed start can leave a lock or log without a record. Missing state with prior lock, log or heartbeat evidence causes HOLD (`missing state with prior lock, log or heartbeat, reconcile account history`). Preserve all files and reconcile while stopped.

## 2. Request the handoff under the exclusive gate

Use the verified funded `.manual` filename on the strategy host. Run the entire PowerShell block together. It acquires exclusive access to `.manual.gate` — the same gate the strategy holds through stop/target setup, entry, cancellation, FPX and final record replacement. An action already holding the gate can finish first. Do not create `.manual` with an editor or command that skips `.manual.gate`.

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

If the gate is busy, establish what the outstanding action did before retrying. Never overwrite an existing `.manual` switch. A strategy-side `manual gate unavailable` or `manual switch unavailable` latches manual HOLD without alone confirming handoff.

## 3. Verify detection and authority

Require the switch to exist and find a fresh matching line for its full path and the previously recorded run:

```text
MANUAL ON UTC <timestamp> <full path>\<stem>.manual, run=<id>, HOLD, no authored orders until reconciliation and restart
```

Compare the embedded UTC time to request start. An already held instance can also log an additional safety fault. Require two successive fresh heartbeats (~5 s apart) for that run with advancing `dispatchUtc` and `lastCompletedAuditUtc`, all nine keys, no duplicates, and `completed=True`, `held=True`, `manualHold=True`:

| Running, validated instance | Required in both acknowledgments | Record |
| --- | --- | --- |
| Clean flat | `stateOk=True`, `validated=True`, `recoveryRequired=False` | Clean and reconciled |
| Outstanding reservation | `stateOk=True`, `validated=True`, `recoveryRequired=True` | `status=RECOVERY`, `recoveryRequired=1`, exact pending signal and trading date |

If handoff evidence is incomplete or stale, keep submission authority unresolved until independent evidence establishes that the strategy has stopped or lost authority.

## 4. Reconstruct orders and exposure

Inspect the complete Orders, Executions and Positions views across instruments. Check connection, account, instrument, unique IDs, signed quantities, side, order type and prices, cumulative fills, OCO groups, execution prices, commissions and cash. Repeat any incomplete, changing or unreadable scan. Recompute signed exposure after every event and compare strategy position, `PositionAccount`, direct positions and execution history.

1. **Working entry or late fill:** Confirm any remaining entry quantity, pending cancellation and terminal state against cumulative executions. Recheck attached protection after every late fill.
2. **FPX and platform requests:** Locate every FPX (`FPX<attempt>_<pendingSignal>`) and platform session-liquidation request, including timed-out, null or uncertain submissions. The strategy permits at most two authored FPX requests per reservation (30-second refusal interval; on `refused, FPX exhausted, verify remaining exposure now`, reconcile immediately). Avoid competing closes.
3. **Protective pairs and lots:** Match every entry execution and price to the working and terminal quantities of its stop and target, verify shared distinct OCOs and compatible leg settlement states, and check for touched stops, surviving siblings, partial reductions and ambiguous lot allocation across distinct entry prices.
4. **Verified residual:** Once competing requests are resolved and authority is exclusive, only the designated operator closes the verified residual and reinspects until every instrument is flat with no live or unresolved orders.

Connection loss stays latched even if services recover. Ordinary trade-enabled starts cannot defer a `Connecting / Connecting` event; only an empty `DrillOnly=true` start with both bound services still reporting `Connected` can defer until the first timer sample (`connection confirmed, deferred update cleared`).

## 5. Stop and reconcile with the switch present

Preserve Output, TraceOrders, strategy log, heartbeat, record, service history and Control Center evidence. Once exposure is flat and orders are terminal, disable the instance and verify the matching shutdown line for the exact run ID:

```text
watchdog stopped, recovery required=<bool> <signal>, stateOk=<bool>, validated=<bool>, run=<id>
```

Never edit an in-use record. While stopped, reconstruct every Chicago trading date from baseline, executions, modeled cost (`CostPerMicro`), posted fees and final cash. Payouts in the Analyzer chain are simulated; a live reminder (`funded: <amt> above buffer and reserve...`) does not post a payment, and a real payout deduction from account cash will trigger `unexplained cash difference, reconcile account history` until reconciled in `<stem>.txt` while stopped.

Verify all 17 distinct format-9 keys (preserve any `<stem>.txt.<guid>.v8` backup):

| Fields | Required evidence |
| --- | --- |
| `format`, `account`, `mode`, `FundedVersion` | Exactly `9`, the original identity, `funded` and `11` |
| `start`, `floor` | Original positive baseline and relative ratcheted floor (`-$2,000` through `+$100` at defaults) |
| `confirmedProfit`, `modelProfit`, `dayPnl` | Reconciled cash less baseline, modeled profit, and that day's modeled result ($300 daily entry cutoff uses saved `dayPnl`) |
| `lastEod`, `confirmedDate`, `modelDate`, `dayPnlDate` | One reconciled Chicago trading date (`yyyy-MM-dd`); valid rollover ratchets floor and resets `dayPnl` |
| `status`, `recoveryRequired`, `pendingSignal`, `pendingDate` | While reserved: `RECOVERY`, `1`, actual signal and date. Once reconciled: `0`, empty pending fields, and empty / `FAILED` / `STUCK` |

Verify the $300 daily cutoff and below-$400 rollover `STUCK` rule independently. Install a reconciled replacement only while stopped and with all values supported.

## 6. Release and restart

Verify the exact row is disabled, shutdown is recorded, the switch and gate exist and all six files belong to the same stem. Acquire the existing `.lock` exclusively and require the stopped run's heartbeat to remain stationary for 20 seconds. Only after all checks and reconciliation succeed, remove **only** the verified `.manual` file under that lock (keep `.manual.gate` and `.lock`). Premature `MANUAL OFF UTC` while running leaves manual HOLD latched.

For a flat observation restart, use an empty `DrillTimes` with `DrillOnly=true`. Require a new run ID, verified `FastFunded50K v4, module <GUID>, Calculate=OnBarClose` build line, exact account and contract, connected services, flat views, reconciled baseline/floor/daily P&L/status, no pending marker, a new `watchdog started` line and two advancing successful heartbeats (`stateOk=True`, `validated=True`, `recoveryRequired=False`, `held=False`, `manualHold=False`). Any unexpected HOLD, `STUCK`, `FAILED` or marker requires stopped review.
