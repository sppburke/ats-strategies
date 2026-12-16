# FastEval50K v35 — thirty-second live-mode review

**Prefer v35 to v34 for the next installation. Approve v35 for the historical regressions and supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary one-micro observations.**

Every requested R126 correction was applied correctly. The rename is complete, the source hash matches, and the historical comparisons are preserved.

I found additional defects involving intervening account activity, the timing of the historical inventory, superseded FPX references, late fill reports and verified settlement. Several require inconsistent provider evidence. I distinguish those from ordinary callback timing below.

All strategy line numbers refer to `FastEval50K_v35.cs`.

## 1. Verification of the delivered corrections

### 1.1 Source, compilation and differences

The reviewed source has SHA256

```text
46a905f235ab86adf3e6b88b29d2f78e0ae4ab62e76059a299a88f93ff8f3d7a
```

**This matches `compile_SHA256SUMS` exactly**, accounting for the original filename `FastEval50K.cs`.

The compile receipt reports zero errors, zero warnings, exit 0 and a 163,840-byte output assembly.

The receipt's SHA256 beginning `991E5B78B37A536D` identifies the installed DLL. It is also the installed DLL hash reported in R126. The loaded v35 module still needs verification after installation.

I independently verified the following.

| Check | Result |
|---|---|
| Original v34 source hash | Matches R126 |
| Rename-only source | Byte-for-byte substitution of all 17 `FastPass50K` occurrences |
| `v34_to_v35.diff` | Exactly matches a fresh unified diff |
| `v34_renamed_to_v35.diff` | Exactly matches a fresh unified diff |
| Reconstruction using R126's 17 C# blocks | Exact match below the six-line header |
| NinjaScript properties | All 29 retained |
| Durable account format | 9, unchanged |
| FPX ceiling and exhaustion notice | Unchanged |
| Harness archive | All 154 members passed integrity checking |

The logic diff contains the requested corrections, the two version substitutions and the header summary. **I found no additional strategy mechanism or unrelated logic change.**

### 1.2 Correction-by-correction disposition

| R126 | Requested correction | V35 lines | Disposition |
|---|---|---:|---|
| §2.1 A | Compare idle cached cash, event cash and reconciled cash | 3151–3158 | **Applied correctly** |
| §2.1 B | Perform the guarded idle cash audit | 4541–4547 | **Applied correctly** |
| §2.1 C | Check cash agreement before completing reservation | 1337–1340 | **Applied correctly** |
| §2.2 | Refresh entry evidence and time following Simulation authorization | 1470–1485 | **Applied correctly** |
| §2.3 | Check drill connectivity before final cancellation evidence | 2295–2299, 2337–2343 | **Applied correctly** |
| §2.4 | Inspect closing evidence after the last FPX service inspection | 4463–4469 | **Applied correctly** |
| §2.5 | Retain disputed older terminal entry identities after acknowledgment | 3715–3719 | **Applied correctly** |
| §2.6 | Require refresh of disputed FPX account snapshots | 4079–4085 | **Applied correctly** |
| §2.7 | Require independent protective evidence following contrary callback arguments | 1722–1728 | **Applied correctly** |
| §2.8 | Reinspect retained historical order references | 313–316 | **Applied correctly** |
| §2.9 A | Protect zero-fill commitment following the service inspection | 2989–3002 | **Applied correctly** |
| §2.9 B | Refresh verified settlement evidence following the final service inspection | 3003–3018 | **Applied correctly** |
| §3.3 HIGH A | Reject a nonzero average on a zero-fill terminal report | 983–987 | **Applied correctly** |
| §3.3 HIGH B | Reject contradictory zero-fill funded FPX aliases | 1003–1007 | **Applied correctly** |
| §4 | Unique successor identifier in both diagnostics | 704–706, 2746–2748 | **Applied correctly** |
| Owner rename | Class, identification, state paths, messages, description and comments | 1–34, 646–792, 2629, 2746–2748, 4952–4995 | **Applied correctly** |

There are no partially applied or missing R126 corrections.

The funded synchronous-execution MEDIUM item was deliberately left unchanged as instructed.

### 1.3 Rename and log compatibility

The complete class name is now

```text
NinjaTrader.NinjaScript.Strategies.FastPass.FastEval50K
```

The namespace remains `FastPass`. The class declaration and both `typeof` expressions use `FastEval50K`.

Both identifying diagnostics produce

```text
FastEval50K v35, module <GUID>, Calculate=OnBarClose
```

The second diagnostic remains immediately before the live startup line.

The literal audit agrees with `CHANGES.md`.

| Audit | Result |
|---|---:|
| Original v34 literal occurrences | 719 |
| Existing literal occurrences retained in order after rename and version changes | 719 |
| Literals affected by the rename | 12 |
| Additional literal occurrences | 5 |
| Total v35 literal occurrences | 724 |
| Additional unique literal values | 0 |

The five insertions are exactly the following.

| V35 line | Literal | Use |
|---:|---|---|
| 316 | `""` | Invalid historical-order evidence key |
| 1004 | `"FPX"` | Historical funded predicate |
| 2991 | `"drill changed on final fee read"` | Existing exception reason |
| 3007 | `"drill changed on final fee read"` | Existing exception reason |
| 4546 | `"unexplained cash difference, reconcile account history"` | Existing HOLD reason |

**No other existing log message changed.**

I checked the identifier and the actual and possible additional fault messages against `evidence_1215/log_grammar.py`, including these complete bodies.

```text
HOLD: unexplained cash difference, reconcile account history (no new entries until restart)
additional safety fault: unexplained cash difference, reconcile account history
HOLD: state write failed: drill changed on final fee read (no new entries until restart)
additional safety fault: state write failed: drill changed on final fee read
```

| Grammar check | Result |
|---|---:|
| Identifier and fault-message forms tested | 5 |
| Existing connection updates and clearances tested | 93 |
| Malformed lines | 0 |
| Event candidates | 0 |
| Trading forms | 0 |
| Embedded second timestamps | 0 |
| New messages beginning with `connection` | 0 |

Two distinctions matter.

- The additional `"FPX"` literal is a historical comparison operand. It never enters the logger.
- The inherited 86 connection updates and seven clearance messages begin with `connection`. They are unchanged and pass the supplied classifiers. The prohibition on **new** connection-prefixed messages is satisfied.

The renamed historical refusal Print retains its existing `orders` wording. It does not introduce a new live account-log message.

**The strategy's logging changes are compatible with the supplied grammar.**

### 1.4 Consequences of the new state folder

The default chain directory at line 736 and live state directory at line 2629 now resolve to

```text
Documents\NinjaTrader 8\FastEval50K
```

A first live start in a genuinely fresh folder will find neither the old account record nor evidence of prior use.

In particular, the old strategy's following files have no authority over v35.

- Account record and recovery marker.
- Instance lock.
- Manual switch and exclusive gate.
- Heartbeat and account log.

I reproduced the separate-folder control with all five legacy evidence files present. The new class established its own baseline and default chain output, leaving the old files unchanged.

There is an important operational consequence. **Both classes can independently acquire their own instance locks for the same account.** The rename does not prevent simultaneous enablement.

Before the first v35 start, independently establish that every old strategy instance is stopped and any old recovery obligation has been resolved. Preserve the old evidence. Use the new folder for all manual handoffs, checks and restarts.

For the reconciled DEMO account, the expected fresh baseline remains $50,565.08, subject to rechecking actual settled cash and account history. The December 15 receipt establishes the original eight historical orders and five executions. The subsequent manual cancellation demonstration accounts for the ninth historical order.

The first successful baseline should have format 9, zero confirmed and modeled profit, floor −2,000, empty status and pending fields, and `recoveryRequired=0`.

### 1.5 Independent offline qualification

I compiled the delivered strategy using the local Roslyn C# 7.3 compiler, warnings treated as errors, the supplied service substitutes and memory-backed file operations.

I also compiled and exercised cumulative experimental corrections described in §2 and the funded guard in §3.

| Exercise | Delivered v35 | Experimental corrections |
|---|---:|---:|
| Ordinary callbacks | 10,741 groups / 93,277 assertions | Same |
| Instrumented callbacks | 10,779 / 93,444 | Same |
| Callback permutations | 360 per build | Same |
| Startup | 72 / 566 | Same |
| R122 ordinary | 472 / 4,648 | Same |
| R122 instrumented | 472 / 4,648 | Same |
| R124 ordinary | 762 / 7,164 | Same |
| R124 instrumented | 762 / 7,164 | Same |
| R126 ordinary | 702 / 5,743 | Same |
| R126 instrumented | 702 / 5,743 | Same |
| Seven supplemental suites | 159 / 1,554 | Same |
| Historical delivery controls | 4 / 16 | Same |

The ordinary, instrumented, R122, R124 and R126 result logs matched their archived receipts byte-for-byte. The inherited 32 overnight 3 + 4 + 2 cases passed in both callback builds.

The experimental corrections preserve the historical replay results reported below.

These experiments establish decisions under the offline service model. Actual NinjaTrader callback sequencing, Windows file-sharing behavior, installed-module identity and competing executions still require machine qualification.

## 2. Remaining live defects

The following cases use one reserved micro, at most one protective pair and available account collection monitors.

### 2.1 MEDIUM — A matching idle cash event can erase an earlier dispute

**Lines 1297–1305, 3103–3125, 3151–3158 and 4541–4547.**

R126 §2.1 correctly handles an outstanding event/cache disagreement. The comparison retains only the latest event value.

I delivered two USD CashValue events between audits while cached cash remained $50,565.08.

| Event sequence | V35 |
|---|---|
| $50,564.14 followed by $50,565.08 | Successful unheld idle audit |
| NaN followed by $50,565.08 | Successful unheld idle audit |
| Either sequence followed by the scheduled bar | Entry submitted |

All 16 scheduled variants entered. The experimental correction withheld all 16.

`CashUpdate()` records the earlier event, but the second event overwrites `eventCash` and the reservation resets the earlier money observations.

This requires unexplained cash activity, an invalid event or delayed and inconsistent cash evidence. The event ordering itself is ordinary asynchronous delivery.

**Correction.** Retain the idle discrepancy until restart. Add alongside the cash fields at 106.

```csharp
private double idleExpected;
private bool idleDisputed;
```

Before subscribing at 2759, establish the expected idle balance.

```csharp
if (DrillOnly)
    idleExpected = startBalance + confirmedProfit;
```

Inside the existing `cashLock` at 3111, before replacing the event value, add

```csharp
if (ValidCash(idleExpected) &&
    (!ValidCash(value) ||
     Math.Abs(value - idleExpected) > 0.005))
    idleDisputed = true;
```

Begin the existing return at 3154 with

```csharp
return !idleDisputed && ValidCash(value) &&
```

Disarm idle comparison at 1300 inside the existing cash lock.

```csharp
idleExpected = 0;
```

Rearm it immediately after successful replacement at 3029, inside the existing locks.

```csharp
if (DrillOnly)
    idleExpected = expectedNetCash;
```

Also rearm it following successful reconciliation at 3441.

```csharp
if (DrillOnly)
    lock (cashLock)
        idleExpected = cash;
```

Do not clear `idleDisputed` on a matching event.

The existing HOLD reason is sufficient.

### 2.2 HIGH — Activity after startup or during reservation can become accepted historical evidence

**Lines 1286–1395, 3561–3580 and 4536–4550.**

This is the most important additional account-authorization defect I found.

`AccountFlat()` checks exposure and nonterminal orders. The strategy establishes its historical order and execution inventories only after writing the reservation and calling both protective setup methods.

Consequently, a newly visible execution can be accepted as part of the historical baseline.

I exercised the following cases with the nine-order, five-execution evening fixture.

| Additional observation | V35 entries |
|---|---:|
| New external execution between idle audits | 16/16 |
| New Filled external order and its execution between idle audits | 16/16 |
| Previously cancelled manual order acquires an unexplained cumulative fill | 16/16 |
| New execution becomes visible during `SetStopLoss()` | 16/16 |
| New terminal Filled order becomes visible during `SetStopLoss()` | 16/16 |

The experimental changes withheld all these submissions.

A new account execution becoming visible ahead of the position and cash callbacks is ordinary provider timing. It additionally requires unexpected account activity or late account history. The altered previously cancelled order is inconsistent provider evidence.

This is relevant to the rename because the new class deliberately has independent ownership files.

#### A. Preserve an idle account inventory

Add alongside the historical inventory fields.

```csharp
private readonly HashSet<string> initialExec =
    new HashSet<string>();

private readonly Dictionary<string, OrderObservation>
    initialOrders =
        new Dictionary<string, OrderObservation>();

private bool IdleHistory(bool seed)
{
    var ids = new HashSet<string>();

    lock (Account.Executions)
        foreach (Execution e in Account.Executions)
        {
            string id = e?.ExecutionId;
            if (string.IsNullOrWhiteSpace(id) ||
                !ids.Add(id))
                return false;

            if (seed)
                initialExec.Add(id);
            else if (!initialExec.Contains(id) &&
                     !seenExecutions.ContainsKey(id))
                return false;
        }

    ids.Clear();

    lock (Account.Orders)
        foreach (Order o in Account.Orders)
        {
            var a = new OrderObservation(o);

            if (!Terminal(a.State) ||
                string.IsNullOrWhiteSpace(a.Id) ||
                !ids.Add(a.Id))
                return false;

            if (seed)
                initialOrders.Add(a.Id, a);
            else if (initialOrders.TryGetValue(
                         a.Id, out var old)
                ? !SameExecutionOrder(old, a)
                : !retired.Contains(a.Name) &&
                  !retired.Contains(a.Signal))
                return false;
        }

    return true;
}
```

At 2759, before the cash subscription, add

```csharp
if (DrillOnly && !manualHold && !IdleHistory(true))
{
    Hold("unexplained account history");
    return;
}
```

Inside the guarded idle audit at 4544, add

```csharp
if (!IdleHistory(false))
    Hold("unexplained account history");
```

This detects newly arrived executions and changes to visible historical orders during an idle audit. It deliberately allows the strategy's own previously reconciled executions.

The original account inventory must still be independently reconciled. The strategy cannot establish from these collections alone whether initially presented historical rows are complete.

#### B. Capture reservation history before setup

Extract the existing contents of lines 1359–1372 and 1382–1393, unchanged and in that order, into

```csharp
private void SnapshotHistory(int type)
{
    // Existing 1359–1372.
    // Existing 1382–1393.
}
```

Move the opening of the existing `try` at 1312 ahead of the marker write. Begin that block with

```csharp
try
{
    if (type == 4)
        SnapshotHistory(type);

    if (!SaveState()) return;
    markerInstalled = true;

    // Existing stop and target setup.
```

At the original line 1359, retain ordinary-entry behavior through

```csharp
if (type != 4)
    SnapshotHistory(type);
```

Keep the other initialization at 1373–1381 and the existing exception handler.

This moves the drill's historical cutoff ahead of potentially delayed filesystem and protective setup operations. New evidence appearing during setup is then subject to the existing drill checks.

The correction does not make the observations atomic. Independent account isolation remains essential.

### 2.3 HIGH consequence — A detached earlier FPX callback reference can lose its identity or change terminal terms

**Lines 2179–2221, 3844–3851, 3878–3890, 4123–4129 and 4511–4514.**

R126 §2.6 correctly handles the older reference when it is present in the account snapshot.

An earlier managed callback reference can also be absent from that snapshot. The current `FreezeCloseFills()` conditions do not retain all disputes on that detached reference.

I used the following sequence.

1. Establish one protected micro and request the timed FPX.
2. Establish two managed FPX callback references with the same proven ID.
3. Acknowledge Cancelled 0 on the newer reference.
4. Alter the earlier, detached terminal reference during a position callback.
5. Restore its original terms and use it as the account row.
6. Reach the retry interval.

| Temporary discrepancy | V35 retries | Experimental retries |
|---|---:|---:|
| Missing or changed ID | 16 | 0 |
| Market becomes Limit | 16 | 0 |
| Quantity becomes two | 16 | 0 |
| Cancelled becomes Rejected | 16 | 0 |
| Filled 1 | 0 | 0 |
| Clean detached reference | 16 | 16 |

A separate matching Cancelled 0 account row released the corrected ID-dispute controls.

These discrepancies require inconsistent provider evidence.

**Correction.** Distinguish a callback-established reference from the separate return object covered by the inherited R98 controls.

Add to `CloseState` at 474.

```csharp
public Order ReturnOnly;
```

At the beginning of `Remember()` at 2181, add

```csharp
if (object.ReferenceEquals(o, c.ReturnOnly))
    c.ReturnOnly = null;
```

Replace the single statement at 4514 with

```csharp
{
    sent.ReturnOnly = placed;
    sent.References.Add(placed);
}
```

Immediately before 3844, add

```csharp
foreach (var c in closes)
    if (c.Requested > 0 && Terminal(a.State) &&
        !object.ReferenceEquals(c.ReturnOnly, a.Order) &&
        c.References.Exists(r =>
            object.ReferenceEquals(r, a.Order)) &&
        (a.Name != c.Name || BadFpxRow(a) ||
         (c.Ids.Count != 0 &&
          !c.Ids.Contains(a.Id)) ||
         (c.Settled &&
          (c.State != a.State ||
           c.Executed != a.Filled))))
        ObserveUnbound(a, true);
```

The distinction concerning the independent return matters. My first experimental version applied this to every detached return and broke 56 inherited R98 cases. The narrower version above preserved every inherited callback case.

### 2.4 HIGH consequence — A late fill report following zero-fill retirement is ignored

**Lines 1639–1643 and 3330–3344.**

`OnOrderUpdate()` returns immediately for a terminal report whose order name or signal is already retired.

That includes a contradictory Filled 1 report following a successfully committed Cancelled 0 reservation.

I retired a clean unfilled entry, then supplied Filled 1 on that same managed entry without yet delivering its execution or changing the cached position.

All 16 variants remained unheld with the recovery marker already cleared.

A later execution would ordinarily cause an ownership fault. The earlier contradictory order callback is itself sufficient reason to prevent continued trading.

This requires disagreement with the previously established terminal cancellation.

**Correction.** Record zero-fill retirements separately.

At 469 add

```csharp
private readonly HashSet<string> retiredEmpty =
    new HashSet<string>();
```

Immediately after 3333, before resetting quantities, add

```csharp
if (pType == 4 && filledQty == 0)
    retiredEmpty.Add(entryName);
```

Inside the retired terminal branch at 1641, before its existing return, add

```csharp
if ((retiredEmpty.Contains(atCallback.Name) ||
     retiredEmpty.Contains(atCallback.Signal)) &&
    (filled != 0 || atCallback.Filled != 0 ||
     orderState == OrderState.Filled ||
     atCallback.State == OrderState.Filled ||
     averageFillPrice != 0 ||
     atCallback.Average != 0))
    LoseOwnership("late fill after retirement");
```

The experimental correction established HOLD and ownership loss in every disputed case.

It cannot retroactively prevent the previous clean replacement. A late contradiction following retirement requires independent stopped reconciliation, including checking actual exposure before any restart.

### 2.5 HIGH consequence — Entry authorization can survive a change of mode during the final checks

**Lines 1195–1205 and 1470–1513.**

The R126 correction calls `DrillAllowed()` before the final cached cash, exposure, closing and clock observations.

The later settings condition checks quantity, schedule, side, stop, target and hold. It omits the final drill-only and evaluation-mode requirements.

I changed `DrillOnly` to false or `Funded` to true during the tenth active-reservation cash read. V35 submitted all 16 entries.

This requires a runtime settings change. It is outside ordinary fixed-configuration Simulation callback behavior.

It is nevertheless an inexpensive authorization correction.

At 1501 begin the drill branch with

```csharp
? (BacktestChain ||
   State != State.Realtime ||
   !DrillSettingsValid() ||
   qty != 1 ||
   drills.Count == 0 ||
```

Retain the existing continuation.

The experimental correction withheld all 16 submissions.

I would include this in the successor while keeping the rehearsal requirement that settings remain fixed.

### 2.6 HIGH consequence — Opposite exposure reported after closing can be forgotten before verified retirement

**Lines 1787–1808, 3474–3493 and 3274–3294.**

After `exitQty` becomes positive, `OnPositionUpdate()` no longer evaluates the signed callback quantity and supplied position object for a possible exposure contradiction.

I completed a timed FPX, established the two terminal protective dispositions and left final cash outstanding.

I then supplied either:

- An opposite-side position callback using a separate position object.
- Opposite signed exposure in the position views, followed by restoration to flat.

After the matching cash event, all eight verified variants of each scenario retired.

The unverified calibration controls retained their markers as intended.

An ordinary lagging observation can still show the original side immediately after closing. An **opposite** position has a materially different interpretation. It requires an additional execution, an exposure error or inconsistent provider evidence.

**Correction.** Immediately after `CaptureBoundary("position update")` at 1794, add

```csharp
if (exitQty > 0 &&
    ((q != 0 && q != pSide) ||
     (current != 0 && current != pSide)))
    LoseOwnership("unexpected exposure after close");
```

This preserves the earlier-side lag controls and prevents automatic retirement after the demonstrated opposite-side observation.

All corrected disputed cases retained their markers.

I would include this before calibration because an opposite position requires immediate intervention even when calibration economics already prevent automatic retirement.

### 2.7 MEDIUM — The final verified service check can still conceal an amended historical commission

**Lines 318–374, 2993–3018 and 3236–3267.**

R126 §2.9 B correctly moves the final service inspection before the last current-execution commission and cash checks.

However, the earlier `ClosingReady()` at 2999 performs the last historical fee inspection. The subsequent `InspectClosing()` at 3013 explicitly omits historical fees.

Consequently, an old execution's fee can change during the last service read without being inspected again.

| Change during third commitment service inspection | V35 retirements | Experimental retirements |
|---|---:|---:|
| Original historical commission changes from zero to $0.25 | 8 | 0 |
| Same historical execution replaced with changed commission | 8 | 0 |
| Verified zero-fill cancellation with amended historical commission | 8 | 0 |

This requires amended or inconsistent historical fee evidence.

**Correction.** Move the second historical fee inspection across the last service check without increasing the historical commission-read count.

Replace the `ClosingReady()` expression at 2999 with

```csharp
!InspectClosing(0, out inspect, out accounted,
    false, false) ||
```

At 3005 use

```csharp
if (!Connected() || !ExecutionsAgree())
    throw new InvalidOperationException(
        "drill changed on final fee read");
```

Keep the existing `CheckCommissions()`, cash read and final inspection following this condition.

The corrected sequence preserved the R124 final historical fee timing tests and the R126 current commission-read counts.

This is required before ordinary verified observations. The planned calibration has both fee settings at −1 and cannot automatically confirm a filled trade.

### 2.8 Remaining non-atomic timing limitations

I separately exercised loss of the price service during the last cached cash query.

| Operation | Status changed without delivery of the connection callback | Same change with the connection callback delivered |
|---|---:|---:|
| Entry | 16 submissions | 0 |
| Entry cancellation | 16 requests | 0 |
| Timed FPX | 16 requests | 0 |
| Verified retirement | 8 retirements | 0 |

Similarly, amending a current or historical commission during the final cached balance getter can permit a verified replacement after the last fee observation.

These are remaining sampling intervals. The service-loss case can arise with ordinary asynchronous notification timing. The fee case requires changing provider evidence.

The experimental corrections above do not eliminate these intervals.

I would **not** put another unconditional service read after all the account checks. That would recreate the R126 failure window. Likewise, I would retain the seven protective quotes and existing target-touch recovery behavior.

The strategy already latches a delivered loss notification. No finite sequence of these independent getters establishes an atomic connection, order, execution, price and account snapshot.

Continuous supervision and immediate independent recovery remain necessary conditions of the proposed drills.

### 2.9 Later qualification

Keep the following separate from the present single-micro review.

| Later case | Remaining concern |
|---|---|
| Multiple entry fills | Weighted entry lots, partial acknowledgments and remaining cancellation authority |
| Multiple protective pairs | Independent identities, sibling attribution and surviving coverage |
| Partial FPX across different entry prices | Allocation of remaining protective coverage |
| Account collection contention | Evidence missed during nonblocking capture |
| Worker lock contention | Mutable order-property reads through `CommitReady()` and `BadOlderEntry()` |
| Concurrent strategy callbacks | Evidence changing during authorization or managed dispatch |
| Provider reconnect | Completeness of replay cannot be established from portable callbacks |
| Competing actual executions | Protective fills, platform liquidation, managed exit cancellation and OCO enforcement |

The overnight 3 + 4 + 2 cases continue to provide useful regression evidence.

The earlier limitation concerning incorrect verified-zero commission settings also remains. The historical nine-micro receipt establishes $16.92 in total charges despite zero reported execution commissions. It does not independently prove the actual single-micro posting pattern.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v35 change capable of altering the specified evaluation regression.**

The identifying Print and default output directory change are reachable in chain mode. The live inventory, cash, cancellation, FPX and commitment corrections remain outside historical evaluation trading.

I regenerated the replay input from the local MNQ archive and repeated all five configurations.

| Configuration | Delivered v35 | Experimental corrections |
|---|---|---|
| Baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only setting | Identical | Identical |
| Installation queue, both fees 1,000,000 | Identical | Identical |

Every configuration produced

| Measure | Result |
|---|---:|
| Primary bars | 2,670,437 |
| Trading dates | 1,965 |
| Trades | **3,853** |
| Trade fields | 53,942 |
| Evaluation accounts | 2,368 |
| Passes | 958 |
| Session-end cancellations | 10 |
| Changed trade fields | **0** |

The common LF-normalized SHA256 is

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

This matches the installed-v3 archive and all corresponding v34 receipts.

The inherited exactly-once execution assumption remains at 2378–2405. I reproduced the separate duplicate-delivery controls. A duplicate one-micro historical entry execution can double the ledger quantity and suppress the trade row.

That delivery pattern was absent from the verified historical replay. I would leave the evaluation routine unchanged for this installation.

### 3.2 Funded v10 reference

All six funded v10 trade and payout files matched the corresponding v34 receipts. The cumulative experimental changes also preserved all six files.

| Run | Result |
|---|---|
| Strict through September 9, 2020 | 431 trades, zero payouts, matching prefix |
| Strict through December 8, 2026 | Failed after 466,963 bars at the incomplete September 10, 2020 session |
| Diagnostic full range | **3,163 trades, 45 payouts, zero shared-field differences** |

I compared the full diagnostic output directly with the supplied funded reference, covering 37,956 shared trade values and 180 payout values.

The four diagnostic exceptions remain September 10–11 and October 23, 2020, and August 29, 2025.

The diagnostic match does not establish strict historical completion.

### 3.3 Additional funded-only HIGH defect — Temporary contradictory aliases can still permit payout

**Lines 544–553, 951–975, 999–1007 and 1598–1613.**

The new R126 guard works for both required cases.

A further problem remains. The guard examines the mutable alias at day settlement without retaining contradictory alias evidence observed at terminal callback time. It also restricts the alias condition to FPX.

I repeated the funded v10 boundary with $4,370 pre-trade profit, a $230 final trade and a potential $500 payout.

| Evidence | V35 |
|---|---|
| Clean Cancelled 0 retry | COMPLETE, $500 payout |
| Cancelled 0 with persistent Filled 1 alias | FAILED, payment withheld |
| Filled 1 alias at Cancelled 0 callback, subsequently restored | **COMPLETE, $500 payout** |
| Alias returns to Working | **COMPLETE, $500 payout** |
| Alias changes ID, name or quantity | **COMPLETE, $500 payout** |
| Cancelled 0 protective callback with Filled 1 alias | **COMPLETE, $500 payout** |

Both directions reproduced the results.

These require inconsistent historical order evidence.

For the funded successor, add to `FundedOrder` at 551.

```csharp
public bool ZeroConflict;
```

Inside the terminal block at 1607 add

```csharp
if (filled == 0 &&
    (order.Filled != 0 ||
     order.OrderState == OrderState.Filled ||
     order.AverageFillPrice != 0))
    item.ZeroConflict = true;
```

Replace the final `fundedOrders.Exists()` expression at 1003–1007 with

```csharp
fundedOrders.Exists(o =>
    !o.Settled || o.ZeroConflict ||
    (o.Executed == 0 &&
     o.Aliases.Exists(a =>
         a.Filled != 0 ||
         a.OrderState == OrderState.Filled ||
         a.AverageFillPrice != 0 ||
         a.Quantity != o.Quantity ||
         a.Name != o.Name ||
         a.FromEntrySignal != o.Signal ||
         a.OrderAction != o.Action ||
         a.Instrument != Instrument ||
         a.OrderId != o.Id ||
         a.OrderState != o.TerminalState)))
```

The experimental guard withheld every disputed payment above and preserved the clean $500 payment in both directions.

It also preserved all six reference replay files.

This guard is deliberately conservative about changed historical alias identity. Confirm its assumptions against actual Analyzer delivery before unrestricted funded qualification.

### 3.4 Inherited funded MEDIUM defect

**Lines 1157–1169 and 1849–1850.**

A synchronous historical execution delivered inside the managed exit call can precede the binding of `fundedFpx`.

Both directions still reproduce `Unbound funded FPX` and withhold completion.

This is the intentionally unchanged R126 MEDIUM item. It remains a conservative failure. A funded successor should support provisional binding with mandatory managed-return reconciliation if that ordering occurs on the installed Analyzer.

Neither funded-only finding blocks the prescribed evaluation-mode DEMO regression or flat-account installation.

## 4. Installation decisions

These decisions concern strategy code alone.

| Activity | Unmodified v35 | Required first |
|---|---|---|
| **Historical regressions** | **YES** | No strategy correction required for the prescribed comparisons. Preserve the strict funded failure and diagnostic distinction. |
| **Supervised flat-account tests** | **YES** | Empty `DrillTimes`, `DrillOnly=true`, independent cash and complete account-history checks, exclusive ownership and verification of the new folder. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.6, including both parts of §2.2. Compile an identified successor and complete its own installation, regressions and flat-account tests. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the calibration corrections and §2.7. Successfully calibrate and independently reconcile the actual fee and posting pattern. |

**V35 is preferable to v34 for the next installation.**

It implements all requested R126 corrections, closes the demonstrated v34 failure paths, preserves the historical comparisons and establishes the owner's new strategy identity.

The flat-account approval is conditional because §2.1 can conceal an intervening discrepancy and §2.2 can overlook additional historical activity. Independent examination of cash events, orders and executions is required even with two successful, unheld heartbeats. The empty schedule has no authored entry authority.

### 4.1 Startup connection handling

Keep the Wednesday v33 installation and diagnostic observations separate from v35 qualification.

The two December 15 starts establish that Connecting / Connecting notifications arrived approximately five seconds after startup. They do not establish the live connection-object values at callback time.

V35 retains the empty-schedule-only deferral at 4788–4794. The first timer settlement remains at 4685–4715.

**I recommend no scheduled-start exemption on the current evidence.**

A scheduled calibration requires a clean startup, the intended account and contract, both services connected, the completed initial timer check, advancing successful audits and no intervening HOLD or ownership fault.

### 4.2 Calibration configuration

The planned configuration remains appropriate for a corrected, qualified build.

| Setting | Value |
|---|---:|
| Reconciled baseline | $50,565.08, subject to fresh verification |
| Chicago scheduled bar | 18:30 |
| Direction | Long |
| MaxMicros | 1 |
| DrillOnly | True |
| Stop | 40 ticks |
| Target | 80 ticks |
| Hold | 10 minutes |
| CostPerMicro | 2 |
| VerifiedRoundTurn | −1 |
| CashOnlyEntryPerMicro | −1 |

A normally completed filled calibration must produce the `commission unverified` HOLD and preserve its recovery marker through stopped reconciliation.

For the corrected evaluation successor, I recommend **`FastEval50K v36`** in both identifying diagnostics.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at **4405–4408**. The strategy records an attempt at **4480–4491** before entering the managed API at **4494–4495**.

A null or throwing submission consumes an attempt. The exhaustion notice remains unchanged at **1761–1763**.

| Defect or limitation | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Intervening idle cash dispute | Misleading successful flat qualification or scheduled entry against unreconciled activity | Additional reservation before the earlier activity is understood |
| §2.2 A Idle historical activity | Unrecognized external fill accepted as prior history | One additional authored micro alongside unrelated exposure |
| §2.2 B Reservation inventory timing | Entry submitted despite an execution or terminal order appearing during setup | Overlapping exposure, incorrect ownership and delayed independent recovery |
| §2.3 Detached FPX dispute | Retry following unreliable refusal evidence | Two reversed micros if both FPXs and one protective leg execute |
| §2.4 Late retired fill | An actual delayed entry can remain outside automatic supervision with a cleared marker | One unrecognized micro and a possible subsequent reservation |
| §2.5 Changed authorization | One entry after drill-only or evaluation permission changes | Unintended exposure under the wrong operating configuration |
| §2.6 Opposite post-close position | Verified marker cleared after evidence of reversal | An unrecognized reversed micro, surviving closing orders or further exposure |
| §2.7 Historical fee amendment | Incorrect verified settlement despite disputed historical economics | Subsequent operation using an unreliable account reconciliation |
| §2.8 Service loss after sampling | Entry, cancellation, FPX or retirement proceeds before loss delivery | Open exposure, uncertain cancellation or a competing exit |
| §2.8 Competing protective execution | Timed FPX competes with an actual protective fill | One reversed micro with functioning OCO and reliable refusal evidence |

The following arithmetic assumes one original long micro, one micro per closing execution, no other platform liquidation and no subsequent reservation.

| Actual closing executions | Final signed position |
|---|---:|
| No closing execution | +1 |
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals and functioning protective OCO, at most one FPX executes. A competing protective execution can still reverse the original position by one micro.

The two-request ceiling applies to the current reservation. It does not constrain unrelated account activity, independent platform liquidation or a subsequent reservation after premature retirement.

The planned 40-tick MNQ stop represents $20 of gross movement on the original micro. **The FPX limit provides no dollar-loss ceiling for an unprotected reversal or surviving exposure.**

## Conclusion

V35 is a correctly implemented improvement over v34. The rename and requested corrections pass the source audit. Its evaluation and funded reference results are preserved.

I worked read-only, offline and without other agents. All experimental compilation, callback simulations and historical replays used anonymous memory. No workspace files were changed. The proposed corrections have not been compiled against the installed NinjaTrader assemblies.

**Required before calibration**

- §2.1 — Retain intervening idle cash disputes.
- §2.2 A — Detect unexpected account history during idle audits.
- §2.2 B — Establish drill history before reservation writes and protective setup.
- §2.3 — Retain disputes on detached earlier FPX callback references.
- §2.4 — Latch contradictory fill reports following zero-fill retirement.
- §2.5 — Recheck drill and evaluation authorization immediately before entry.
- §2.6 — Retain opposite exposure reported after closing.

**Additionally required before ordinary verified observations**

- §2.7 — Refresh historical fee evidence after the final service inspection.
- Successful supervised calibration and independent fee reconciliation.

The funded-only HIGH guard in §3.3 should be applied before relying on the funded successor for unrestricted historical qualification.

**RESULT: READY FOR DRILLS AFTER FIXES**