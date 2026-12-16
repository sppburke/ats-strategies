# FastEval50K v36 — thirty-third live-mode review

**Prefer v36 to v35 for the next installation. Approve v36 for the evaluation regressions and supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary supervised one-micro observations.**

Every requested R128 correction was applied correctly. The namespace change is complete, the compiler-input hash matches, and the historical comparisons are preserved.

I found further gaps in account-history authorization, cash reconciliation, retired-order evidence and position supervision. I reproduced them using the supplied offline services and tested cumulative C# 7.3 corrections in memory.

All strategy line numbers below refer to `FastEval50K_v36.cs`.

## 1. Verification of the delivered corrections

### 1.1 Source and compilation

The reviewed source has SHA256

```text
110833028e287c9e2014dc1a245f3905d1dc1848cefa6f79a277b2068656d2ef
```

**This matches `compile_SHA256SUMS` exactly**, accounting for the original filename `FastEval50K.cs`.

The supplied compile receipt reports zero errors, zero warnings, exit 0 and a 166,400-byte output assembly.

The receipt's SHA256 beginning `991E5B78B37A536D` identifies the installed DLL. The loaded v36 module still requires verification after installation.

I independently checked the following.

| Check | Result |
|---|---|
| V35 source hash | Matches R128 |
| `v35_to_v36.diff` | Exact byte-for-byte match with a fresh unified diff |
| Reconstruction from R128's 27 C# blocks | Exact match below the six-line header |
| NinjaScript properties | All 29 retained |
| Durable account format | 9, unchanged |
| FPX ceiling and exhaustion notice | Unchanged |
| Startup connection handling | Unchanged |
| Harness archive | All 163 members passed integrity checking |

I found no additional strategy mechanism or unrelated logic change.

### 1.2 Correction-by-correction disposition

| R128 | Requested correction | V36 lines | Disposition |
|---|---|---:|---|
| §2.1 | Retain intervening idle cash disputes | 107–108, 1396, 2865–2866, 3138–3140, 3222–3225, 3269, 3559–3561 | **Applied correctly** |
| §2.2 A | Establish and inspect idle account history | 168–217, 2860–2864, 4680–4681 | **Applied correctly** |
| §2.2 B | Snapshot drill history before reservation writes and protective setup | 1352–1380, 1407–1415, 1460–1461 | **Applied correctly** |
| §2.3 A | Distinguish separate managed FPX returns from callback-established references | 529, 2280–2281, 4644–4650 | **Applied correctly** |
| §2.3 B | Retain detached terminal FPX disputes | 3964–3975 | **Applied correctly** |
| §2.4 | Detect terminal fill evidence after zero-fill retirement | 522–523, 1728–1735, 3449–3450 | **Applied correctly** |
| §2.5 | Recheck realtime, chain, drill and evaluation settings before entry | 1577–1586 | **Applied correctly** |
| §2.6 | Retain opposite signed position evidence following a closing fill | 1890–1893 | **Applied correctly** |
| §2.7 A | Omit the historical fee inspection from the intermediate closing check | 3107–3108 | **Applied correctly** |
| §2.7 B | Refresh historical execution evidence following the final service check | 3114–3127 | **Applied correctly** |
| §3.3 HIGH A | Retain conflicting zero-fill alias evidence at terminal callback time | 607, 1689–1693 | **Applied correctly** |
| §3.3 HIGH B | Check all zero-execution funded aliases at settlement | 1060–1073 | **Applied correctly** |
| Namespace | Replace `Strategies.FastPass` with `Strategies.FastEval` | 32 | **Applied correctly** |
| Identifier | Both identifying diagnostics read v36 | 761–763, 2847–2849 | **Applied correctly** |

There are no partially applied or missing R128 corrections.

The inherited funded synchronous-execution MEDIUM item was deliberately left unchanged as instructed.

### 1.3 Rename and log compatibility

The complete strategy type is now

```text
NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K
```

No `FastPass` occurrence remains in the source. Both identifying diagnostics produce

```text
FastEval50K v36, module <GUID>, Calculate=OnBarClose
```

The second remains immediately before the live startup message.

The literal audit agrees with `CHANGES.md`.

| Audit | Result |
|---|---:|
| V35 literal occurrences | 724 |
| Existing occurrences retained unchanged and in order | 721 |
| Identifier substitutions | 2 |
| Removed comparison operands | 1 |
| Added literal occurrences | 4 |
| V36 literal occurrences | 727 |

The removed `"FPX"` occurrence was a funded comparison operand.

The newly introduced reasons are exactly

```text
unexplained account history
late fill after retirement
unexpected exposure after close
```

The first occurs twice.

**Apart from the required identifier substitutions, no existing log message changed.**

I ran the supplied `evidence_1215/log_grammar.py` classifiers against the identifier, the three reasons, all six primary and secondary fault forms, the archived new fault receipts and the 93 existing connection diagnostics.

| Grammar check on the new identifier and fault messages | Result |
|---|---:|
| Malformed lines | 0 |
| Event candidates | 0 |
| Trading forms | 0 |
| Embedded second timestamps | 0 |
| New messages beginning with `connection` | 0 |

The inherited HOLD prefix is preserved.

There is one distinction concerning complete rendered messages. I reproduced the following on a scheduled bar after an idle inventory fault.

```text
drill skipped, reserved or unreconciled date, status HOLD: unexplained account history
```

The grammar correctly classifies that line as trading. Its `drill skipped` prefix comes from the existing message at line 1155, with `LiveStatus()` supplying the new reason at 5107.

Thus the new literals and directly introduced fault messages satisfy the grammar requirement. A broader assertion that every possible line containing a new reason is free of trading forms would be incorrect. The existing scheduled-skip classification is appropriate and should remain intact.

The empty schedule cannot reach that scheduled drill message.

### 1.4 Independent offline qualification

I used the local Roslyn compiler with C# 7.3, warnings treated as errors, the supplied NinjaTrader substitutes and memory-backed file operations.

| Exercise | Delivered v36 |
|---|---:|
| Ordinary callbacks | 10,741 groups / 93,277 assertions |
| Instrumented callbacks | 10,779 / 93,444 |
| Callback permutations | 360 per build |
| Startup | 72 / 566 |
| R122, each build | 472 / 4,648 |
| R124, each build | 762 / 7,164 |
| R126, each build | 702 / 5,743 |
| R128, each build | **922 / 7,773** |
| Seven supplemental suites | 159 / 1,554 |
| Historical delivery, each build | 4 / 16 |

The delivered ordinary, instrumented, R122, R124, R126 and R128 result logs matched their corresponding archived receipts byte-for-byte.

The R128 controls against v35 reproduced the expected 602 adverse results and 320 shared passes.

The overnight 3 + 4 + 2 cases passed all 32 groups and 312 assertions in both callback builds.

These results establish the decisions made under the offline service model. Installed NinjaTrader callback sequencing, actual Simulation collection behavior, Windows file sharing and loaded-module identity still require machine qualification.

## 2. Remaining live defects

The following defects were exercised with a single reserved micro, at most one protective pair and available collection monitors.

### 2.1 HIGH — New activity between the idle audit and reservation snapshot can become authorized history

**Lines 915, 1347–1349, 1352–1380, 1384–1413 and 4672–4688.**

R128 §2.2 correctly moved the reservation snapshot ahead of protective setup.

A separate interval remains between the preceding idle audit and that snapshot.

The sequence is currently:

1. `SafeWatch()` verifies the existing account history.
2. `LiveReady()` checks exposure and calls `Reconcile()`.
3. Reconciliation reads cash and saves the account record.
4. `SubmitLive()` performs another Simulation authorization.
5. `SnapshotHistory()` accepts the history then present.

The reservation snapshot is never compared with the authorized idle inventory.

I introduced additional evidence during those intervening operations.

| Observation | V36 entries | Experimental correction |
|---|---:|---:|
| New execution during reconciliation cash read | 16/16 | 0 |
| New Filled order and execution during reconciliation logging | 16/16 | 0 |
| New execution during pre-reservation Simulation authorization | 16/16 | 0 |
| New Filled terminal order during that authorization | 16/16 | 0 |
| New Filled order and execution during that authorization | 16/16 | 0 |
| Previously cancelled manual order acquires a cumulative fill | 16/16 | 0 |

The new execution can become visible ahead of position and cash callbacks through ordinary asynchronous delivery. An unexpected execution or delayed history is additionally required. The changed previously cancelled order requires contradictory evidence.

This is the most important additional entry-authorization defect.

**Correction.** Validate the frozen reservation inventory against the authorized history before protective setup. The shared implementation is in §2.2 below.

Immediately after `markerInstalled = true` at 1413, add

```csharp
if (type == 4 && !PriorAllowed())
{
    Hold("unexplained account history");
    return;
}
```

This preserves the recovery marker on a disputed reservation and prevents both protective setup and entry.

Checking the frozen inventory matters. Merely repeating a collection read would allow a briefly visible row already captured by `SnapshotHistory()` to disappear before validation.

### 2.2 MEDIUM, with HIGH entry consequences — Idle execution corrections and disappearing inventory go unnoticed

**Lines 168–217 and 1352–1380.**

`initialExec` stores only execution IDs. `IdleHistory(false)` accepts a recognized ID without checking its quantity, price or attached order.

It also iterates the currently visible rows without establishing whether previously observed history is still represented.

I reproduced the following.

| Idle observation | Empty schedule | Scheduled entry |
|---|---|---:|
| Historical execution price changes by one tick | Successful unheld audits | 16/16 |
| Historical execution quantity changes | Successful unheld audits | 16/16 |
| Execution is attached to another historical order | Successful unheld audits | 16/16 |
| Attached order changes action under the same ID | — | 16/16 |
| Previously visible execution and order disappear | Successful unheld audits | 16/16 |
| Historical manual cancellation disappears | Successful unheld audits | — |
| Verified historical commission changes before reservation | — | 8/8 verified |

R128 §2.7 correctly handles the last historical fee inspection during commitment. It cannot detect a fee amendment that has already become the reservation's starting value.

A disappearing account row can result from ordinary collection refresh or history retention behavior. Changed quantities, prices and contradictory attachments require amended or inconsistent provider evidence.

An additional duplicate-order case exists at 4098–4105. Two identical historical terminal rows with the same ID can both be filtered out as unchanged.

I reproduced 16 entries following duplication during pre-reservation authorization and another 16 following duplication during stop setup. The corresponding duplicate-execution controls were already blocked.

#### A. Preserve execution terms

Replace the `initialExec` declaration at 168–169 with the following fields and helpers.

```csharp
private readonly Dictionary<string,
    Tuple<int, double, OrderObservation, double>> initialExec =
    new Dictionary<string,
        Tuple<int, double, OrderObservation, double>>();

private readonly HashSet<string> seedOrders =
    new HashSet<string>();

private bool IdleFill(string id, int qty, double price,
    OrderObservation link)
{
    if (initialExec.TryGetValue(id, out var e))
        return qty == e.Item1 && price == e.Item2 &&
            (link == null
                ? e.Item3 == null ||
                  seedOrders.Contains(e.Item3.Id)
                : e.Item3 != null &&
                  SameExecutionOrder(e.Item3, link, true));

    return seenExecutions.TryGetValue(id, out var f) &&
        qty == f.Quantity && price == f.Price &&
        link != null && link.Name == f.Name &&
        link.Signal == f.Signal && link.Action == f.Action &&
        link.Instrument == Instrument &&
        (link.Id == f.ObjectId ||
         link.Id == f.CallbackOrderId);
}

private bool IdleOrder(OrderObservation a) =>
    !string.IsNullOrWhiteSpace(a.Id) &&
    initialOrders.TryGetValue(a.Id, out var old) &&
    SameExecutionOrder(old, a);
```

Allow an initially absent OCO to become available on a historical execution attachment. Change the signature and beginning of the return at 219–222 to

```csharp
private static bool SameExecutionOrder(
    OrderObservation a, OrderObservation b,
    bool firstOco = false)
{
    return a.Id == b.Id &&
        (a.Oco == b.Oco ||
         (firstOco && string.IsNullOrEmpty(a.Oco))) &&
```

Keep the remaining comparisons unchanged. Existing callers continue using strict OCO equality.

#### B. Extend `IdleHistory()`

Beside `ids` at 177, create

```csharp
var represented = new HashSet<string>();
```

Replace lines 187–191 with

```csharp
var link = e.Order == null
    ? null : new OrderObservation(e.Order);

if (link != null)
    represented.Add(link.Id);

if (seed)
    initialExec.Add(id, Tuple.Create(
        e.Quantity, e.Price, link, PriorFee(e)));
else if (!IdleFill(id, e.Quantity, e.Price, link))
    return false;
```

Before `ids.Clear()` at 194, add

```csharp
foreach (string id in initialExec.Keys)
    if (!ids.Contains(id))
        return false;
```

Replace 206–213 with

```csharp
represented.Add(a.Id);

if (seed)
{
    seedOrders.Add(a.Id);
    initialOrders.Add(a.Id, a);
}
else if (!IdleOrder(a))
    return false;
```

Return the following at 216.

```csharp
return seedOrders.IsSubsetOf(represented);
```

The distinction between a missing order row and a missing order identity is deliberate. An unchanged execution attachment can still represent an order absent from the orders collection.

The allowance for an absent attachment also preserves the earlier R111 control where the corresponding historical order remains represented independently.

#### C. Validate the frozen reservation

Add the helper called by §2.1.

```csharp
private bool PriorAllowed()
{
    var represented = new HashSet<string>(priorOrders);

    foreach (string id in initialExec.Keys)
        if (!priorExec.ContainsKey(id))
            return false;

    foreach (var a in priorTerms.Values)
        if (!IdleOrder(a))
            return false;

    foreach (var p in priorExec)
    {
        var e = p.Value;

        if (e.Item3 != null)
            represented.Add(e.Item3.Id);

        if (!IdleFill(p.Key, e.Item1, e.Item2, e.Item3))
            return false;

        if (initialExec.TryGetValue(p.Key, out var old) &&
            old.Item4 != e.Item4)
            earlyFee = true;
    }

    return seedOrders.IsSubsetOf(represented);
}
```

`PriorFee()` already avoids querying historical commissions during the unverified calibration. The fee comparison is consequently effective for verified observations.

#### D. Detect duplicate historical order IDs during a reservation

Inside the existing account-order monitor at 4097, begin the loop with

```csharp
var priorIds = new HashSet<string>();

foreach (Order o in rows)
    if (pType == 4 && priorOrders.Contains(o.OrderId) &&
        !priorIds.Add(o.OrderId))
        drillPrices[""] = double.NaN;
    else if (!Terminal(o.OrderState) || NewDrillRow(o) ||
```

Retain the existing continuation and `orders.Add()`.

The experimental version blocked all the disputed inventory and duplication cases above.

Independent initial reconciliation remains necessary. No inventory comparison can prove the completeness of history that was already absent at startup.

### 2.3 MEDIUM — Reconciliation can emit healthy heartbeats while cash is disputed

**Lines 2873–2878, 3518–3549, 4677–4688 and 4863–4869.**

The new sticky idle cash event guard works.

A cached discrepancy observed by `Reconcile()` follows a different path. Reconciliation sets `awaitingCash` and may wait 60 seconds. During that interval the guarded idle audit is skipped.

The heartbeat still reports successful completion, validation and an unheld state.

I restarted from an existing reconciled record and supplied either a cached $50,564.14 balance or NaN.

Both produced two heartbeat samples with

```text
completed=True
held=False
validated=True
stateOk=True
```

Internally, `awaitingCash` remained true.

I also changed cached cash during the scheduled bar's `LiveReady()` reconciliation. The first entry was correctly withheld. Restoring the cache permitted a subsequent scheduled entry in all four two-time controls without a HOLD.

This is reachable with ordinary cache and event timing. It does not require a contradictory order.

**Correction.** Immediately following `double cash = ReadCash()` at 3518, add

```csharp
if (DrillOnly &&
    (!ValidCash(cash) ||
     (lastEodDate != DateTime.MinValue &&
      !IdleCashMatches(cash))))
{
    Hold("unexplained cash difference, reconcile account history");
    return false;
}
```

Keep the existing initial-baseline and floor validation.

This is intentionally conservative for the dedicated drills. A temporarily unavailable cache may require a fresh start.

The corrected startup controls latched HOLD before watchdog startup. All four disputed subsequent reservations were withheld.

### 2.4 HIGH consequence — Retired signals can conceal contradictory account rows and protective fills

**Lines 208–213, 1726–1738 and 3438–3453.**

R128 §2.4 correctly catches a contradictory terminal callback after zero-fill retirement.

Two related paths remain.

**Account collection only.** After retiring a Cancelled 0 entry, I changed its account row to Filled 1 without delivering another strategy callback. I separately supplied a newly visible Filled protective order carrying the retired signal.

All 16 variants of each remained unheld.

In the two-time schedule, the strategy submitted a second entry in all four variants of each discrepancy.

**Previously filled reservation.** After a verified FPX close and retirement, I supplied a Filled 1 report for the previously cancelled stop. The reservation was absent from `retiredEmpty`. All eight verified variants remained unheld.

The account-row-only version also remained unheld.

A newly visible account row ahead of a strategy callback is ordinary asynchronous ordering. A genuine additional fill following a confirmed terminal cancellation requires contradictory evidence or a competing execution.

**Correction.** Extend the §2.2 inventory with the actual terminal observations of the strategy's own successfully retired orders.

Replace the single save statement at 3438 with

```csharp
var done = new List<OrderObservation>();

if (pType == 4)
{
    done.Add(new OrderObservation(entryOrder));

    foreach (var c in closes)
        done.Add(new OrderObservation(c.Order));

    if (done.Exists(a => string.IsNullOrWhiteSpace(a.Id)))
        return;
}

if (!SaveState(sequence, profit, result))
    return;

foreach (var a in done)
    initialOrders[a.Id] = a;
```

The `IdleOrder()` comparison in §2.2 then admits matching retired observations without granting blanket authority to a retired signal.

Keep the existing zero-fill check at 1728–1735. Immediately after its `LoseOwnership()` statement, add

```csharp
else if (DrillOnly &&
    (!IdleOrder(atCallback) ||
     orderState != atCallback.State ||
     filled != atCallback.Filled ||
     (averageFillPrice != 0 &&
      averageFillPrice != atCallback.Average)))
    LoseOwnership("unexplained account history");
```

The experimental correction caught both account-only cases, both contradictory protective callback forms and the contradictory retired protective account row.

A clean second reservation remained available in all four controls.

The original marker has already been replaced when these late observations arrive. The correction establishes HOLD and prevents subsequent entry. It cannot reconstruct the earlier marker automatically.

### 2.5 HIGH consequence — Idle and closing position contradictions can still be forgotten

**Lines 1882–1911, 3594–3613 and 3628–3678.**

The new R128 position check covers the signed arguments and supplied position object after `exitQty > 0`.

It leaves three gaps.

1. A nonflat position callback while idle is ignored if the cached position views remain flat.
2. An opposite position callback while the FPX is outstanding can precede application of the closing execution.
3. Following a closing execution, an opposite `PositionAccount` or direct account position can appear without an opposite strategy-position callback.

The third case can produce an ordinary temporary exposure discrepancy. The mismatch timer allows recovery to flat without an ownership fault.

| Observation | V36 |
|---|---|
| Nonflat idle callback followed by scheduled entry | 16/16 entered |
| Opposite callback after zero-fill retirement | 16/16 remained unheld |
| Opposite callback while FPX outstanding | 8/8 verified retirements |
| Opposite `PositionAccount` during post-close audit | 8/8 verified retirements |
| Opposite account views during post-close audit | 8/8 verified retirements |
| Opposite `PositionAccount` during a separate flat position callback | 8/8 verified retirements |

The calibration variants retained their recovery markers through unverified economics. They failed to establish immediate ownership loss on the demonstrated contradictions.

A delayed callback is ordinary timing. A genuine opposite position requires another execution, an exposure error or inconsistent provider evidence.

#### A. Idle callbacks

Before 1882, add

```csharp
if (State == State.Realtime && liveStarted && validated &&
    !terminating && DrillOnly && !entryActive &&
    position != null && position.Instrument == Instrument &&
    (SignedQuantity(marketPosition, quantity) != 0 ||
     SignedQuantity(position.MarketPosition,
         position.Quantity) != 0))
    LoseOwnership("unexpected exposure while idle");
```

#### B. Closing callbacks

Replace 1890–1893 with

```csharp
if ((pex || exitQty > 0) &&
    ((q != 0 && q != pSide) ||
     (current != 0 && current != pSide)))
    LoseOwnership(exitQty > 0
        ? "unexpected exposure after close"
        : "unexpected exposure during drill");
```

#### C. Account views

Add an `else` to the block ending at 3603.

```csharp
else
    ReadExposure(true, true);
```

After calculating agreement at 3648, add

```csharp
if (entryActive && pType == 4 && (pex || exitQty > 0) &&
    ((strategy != 0 && strategy != pSide) ||
     (account != 0 && account != pSide) ||
     (direct != 0 && direct != pSide) ||
     (exitQty > 0 && foreign)))
    LoseOwnership(exitQty > 0
        ? "unexpected exposure after close"
        : "unexpected exposure during drill");
```

All corrected disputed cases established ownership loss immediately. The verified reservations retained their markers.

The `(pex || exitQty > 0)` restriction is important. A broader experimental guard changed inherited R99 and R100 controls involving provisional opposite views before closing. Those controls already retain a possible-close indication and withhold an FPX. I preserved that behavior.

Original-side lag following closing remains permissible.

### 2.6 MEDIUM, with HIGH consequences if settings are mutable — Remaining authorization and fee-setting changes

**Lines 1254–1271, 1274–1279, 1392–1402, 1554–1595, 3295–3319 and 3389–3409.**

R128 §2.5 correctly rechecks the drill and evaluation mode.

The final comparison still omits the authorized drill account and fee economics.

I reproduced the following runtime changes.

| Change | V36 |
|---|---|
| `DrillAccount` changes during the final cached balance getter | 16/16 entries |
| `CostPerMicro` changes from 2 to 0 during final authorization | Entry submitted and model cost changed |
| Calibration fee settings change to 1.88 and 0.94 before booking | 8/8 filled calibrations retired automatically |
| `CostPerMicro` changes after entry and before verified booking | 8/8 verified retirements with incorrect model cost |

The calibration fee case is particularly undesirable. It removes the expected `commission unverified` HOLD.

These cases require mutable runtime configuration. I found no ordinary fixed-settings Simulation callback that performs these mutations.

I would include the following inexpensive defense in the successor.

Add alongside the authorization fields

```csharp
private string authorizedAccount;
private double authorizedFee, authorizedDebit, authorizedCost;

private bool SameDrillSetup() =>
    DrillAccount == authorizedAccount &&
    VerifiedRoundTurn == authorizedFee &&
    CashOnlyEntryPerMicro == authorizedDebit &&
    CostPerMicro == authorizedCost;
```

At 1277, capture the configured account.

```csharp
authorizedAccount = DrillAccount;
```

Immediately before the reservation cash lock at 1393, capture the economics for this reservation.

```csharp
if (type == 4)
{
    authorizedFee = VerifiedRoundTurn;
    authorizedDebit = CashOnlyEntryPerMicro;
    authorizedCost = CostPerMicro;
}
```

Following `!DrillSettingsValid() ||` at 1580, add

```csharp
!SameDrillSetup() ||
```

Expand the initial commitment condition at 3391.

```csharp
if (pType == 4 &&
    (drillTimeConflict || earlyFee || !SameDrillSetup()))
    return false;
```

Immediately before `PlatformWindow()` at 4691, add

```csharp
if (pType == 4 && !SameDrillSetup())
{
    feeConflict = true;
    Hold("drill settings changed");
}
```

This retains supervision of established exposure while preventing automatic commitment with changed economics.

The experimental correction withheld every changed-account and changed-cost submission. The filled calibrations with amended fee settings retained their markers.

Capturing the economics at reservation preserves the earlier R93 fee controls. It still requires the operator to verify the intended fee settings before the reservation and keep them fixed throughout the run.

### 2.7 Remaining timing limitations

I reproduced the inherited R128 §2.8 controls on v36.

| Operation | Service changes without delivery of callback | Loss callback delivered |
|---|---:|---:|
| Entry | 16 submissions | 0 |
| Entry cancellation | 16 requests | 0 |
| Timed FPX | 16 requests | 0 |
| Verified retirement | 8 retirements | 0 |

A current or historical commission amendment during the final cached balance getter can also escape the preceding fee observation.

The service-loss interval can occur with ordinary asynchronous notification timing. The commission cases require changing provider evidence.

I would retain the existing final account inspections, seven protective quotes, connection-loss latch and continuous-supervision requirement.

Another unconditional service query at the very end would reintroduce the previously demonstrated opportunity for evidence to change during that query. Independent platform getters cannot establish an atomic snapshot.

The earlier incorrect-verified-zero limitation remains as well. The December 15 receipt establishes $16.92 of total charges over nine micros despite zero execution commissions. It does not establish the actual single-micro posting sequence.

### 2.8 Experimental correction qualification

I compiled the cumulative corrections described above, together with the funded correction discussed in §3.3.

The final experimental version passed:

- All R122, R124, R126 and R128 cases in both callback builds.
- All 72 startup groups and 566 assertions.
- All 159 supplemental groups and 1,554 assertions.
- The historical delivery controls.
- Both complete callback suites after the historical fixture adjustment described below.

**One intentional compatibility change affects 48 inherited cases.**

R97 §2.1-id and R99 §3.5 insert a purported historical execution *after* startup and immediately invoke the drill directly, bypassing the normal primary-bar idle audit.

The new §2.1 correction refuses those entries. The original harness then attempts to operate on an entry that was never created.

| Experimental callback run | Groups passed | Failures |
|---|---:|---:|
| Original ordinary fixtures | 10,693 | 48 |
| Historical rows seeded before startup | 10,741 | 0 |
| Instrumented fixtures with the same adjustment | 10,779 | 0 |

I moved only those test history insertions into their startup fixtures, preserving the subsequent execution-ID reuse and replacement tests. I also retained separate tests requiring refusal when new activity appears after startup.

The original late-insertion cases should become explicit refusal controls in the successor harness.

### 2.9 Later qualification

Keep these cases separate from the current one-micro decision.

| Later case | Remaining concern |
|---|---|
| Multiple entry executions | Weighted lots, terminal quantities and cancellation authority |
| Multiple protective pairs | Independent identities, sibling attribution and surviving coverage |
| Partial FPX across different entry prices | Allocation of remaining protection |
| Account collection contention | Evidence missed during nonblocking capture |
| Worker lock contention | Mutable provider properties accessed through commitment checks |
| Concurrent strategy callbacks | Evidence changing during authorization and dispatch |
| Provider reconnect | Completeness of replay cannot be established |
| Competing actual executions | Protective, platform-liquidation and FPX interaction |

The overnight 3 + 4 + 2 controls remain useful regression evidence. They do not qualify unrestricted multi-fill operation.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v36 change capable of altering the specified evaluation regression.**

The namespace and identifying Print are reachable. The new live inventory, cash, retirement and FPX checks do not participate in historical evaluation trading.

I regenerated the replay input from the local MNQ archive and exercised all five configurations.

| Configuration | Delivered v36 | Experimental successor |
|---|---|---|
| Baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only | Identical | Identical |
| Installation queue, both fee settings 1,000,000 | Identical | Identical |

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

This matches the archived v35 receipts and installed-v3 reference.

The inherited exactly-once historical execution assumption remains at 2479–2507. I reproduced the duplicate-delivery controls. A repeated one-micro entry execution can double the historical ledger quantity and suppress the trade row.

That delivery pattern was absent from the verified replay. I would leave the evaluation execution routine unchanged for this installation.

### 3.2 Funded v10 historical reference

All six funded v10 trade and payout files matched their corresponding v35 receipts byte-for-byte.

| Run | Bars | Trades | Payouts | Result |
|---|---:|---:|---:|---|
| Strict through September 9, 2020 | 465,835 | 431 | 0 | COMPLETE |
| Strict through December 8, 2026 | 466,963 | 432 | 0 | FAILED at the September 10, 2020 incomplete session |
| Diagnostic full range | 2,670,437 | **3,163** | **45** | COMPLETE with exceptions |

I compared the diagnostic output directly with the supplied funded v10 references. All 37,956 shared trade values and 180 shared payout values agreed.

The four documented exceptions remain:

- September 10, 2020
- September 11, 2020
- October 23, 2020
- August 29, 2025

The strict full range remains incomplete.

The experimental corrections also preserved all six historical files.

### 3.3 Additional funded-only HIGH defect — Contradictory executed aliases can still permit settlement

**Lines 603–609, 1008–1046, 1060–1073 and 1680–1700.**

The R128 funded correction functions as specified. Its new settlement predicate is explicitly restricted to orders with `Executed == 0`.

The following evidence can still escape that predicate:

- A zero-fill alias displayed as Filled during an earlier callback, restored before terminal cancellation.
- A different retained alias displaying a fill during the final cancellation callback.
- A contradictory terminal state temporarily visible on the order object.
- An amended funded OCO identity.
- A previously executed order whose retained alias later changes quantity filled, terminal state, ID, action or average.

I exercised the same historical v10 settlement boundary used in R128, with $4,370 of prior simulated profit, a $230 final trade and a possible $500 payout.

| Evidence | V36 | Experimental guard |
|---|---|---|
| Clean settlement | COMPLETE, $500 | COMPLETE, $500 |
| Zero-fill order changes OCO | COMPLETE, $500 | FAILED |
| Cancelled callback temporarily displays Rejected | COMPLETE, $500 | FAILED |
| Earlier callback object displays Filled 1, later restored | COMPLETE, $500 | FAILED |
| Separate retained alias displays Filled 1 during cancellation | COMPLETE, $500 | FAILED |
| Executed alias changes fill count or state | COMPLETE, $500 | FAILED |
| Executed alias changes ID, action or average | COMPLETE, $500 | FAILED |
| Full cumulative fill reported as Cancelled | COMPLETE, $500 | FAILED |
| Filled callback temporarily displays Cancelled 0 | COMPLETE, $500 | FAILED |

Both directions reproduced every result.

These are inconsistent historical provider-evidence cases. They were absent from the reference replay.

For a funded successor, replace `ZeroConflict` at 607 with

```csharp
public bool SawFill, EvidenceConflict;
```

After `item.Reported = filled` at 1686, replace the opening of the terminal block and existing zero-conflict assignment with

```csharp
if (order.Filled != 0 ||
    order.OrderState == OrderState.Filled ||
    order.AverageFillPrice != 0 ||
    averageFillPrice != 0)
    item.SawFill = true;

if (Terminal(orderState))
{
    item.EvidenceConflict |=
        (filled == 0 &&
         (item.SawFill || item.Aliases.Exists(a =>
             a.Filled != 0 ||
             a.OrderState == OrderState.Filled ||
             a.AverageFillPrice != 0))) ||
        (orderState != OrderState.Filled &&
         filled == quantity) ||
        (Terminal(order.OrderState) &&
         (order.OrderState != orderState ||
          order.Filled != filled));
```

Retain the terminal assignment and remaining average checks.

Replace the settlement `fundedOrders.Exists()` expression at 1060–1073 with

```csharp
fundedOrders.Exists(o =>
    !o.Settled || o.EvidenceConflict ||
    o.Aliases.Exists(a =>
        a.Filled != o.Executed ||
        a.OrderState != o.TerminalState ||
        a.Quantity != o.Quantity ||
        a.Name != o.Name ||
        a.FromEntrySignal != o.Signal ||
        a.OrderAction != o.Action ||
        a.Instrument != Instrument ||
        a.OrderId != o.Id ||
        (a.Oco ?? "") != (o.Oco ?? "") ||
        (a.AverageFillPrice != 0 &&
         (o.Executed == 0 ||
          !Finite(a.AverageFillPrice) ||
          Math.Abs(a.AverageFillPrice -
              o.Value / o.Executed) > 1e-6))))
```

The experimental guard withheld all 22 disputed payments and preserved both clean payments.

It is conservative about historical alias convergence. Confirm those assumptions against installed Analyzer behavior before unrestricted funded qualification.

### 3.4 Inherited funded MEDIUM defect

**Lines 1223–1235 and 1948–1949.**

A synchronous historical execution delivered during the managed exit call can precede binding of `fundedFpx`.

The inherited `Unbound funded FPX` scenario still fails conservatively in both directions.

This was intentionally excluded from v36. A future funded correction should support provisional binding with mandatory managed-return reconciliation if this delivery sequence occurs on the installed Analyzer.

Neither funded finding blocks the prescribed evaluation-mode DEMO tests.

## 4. Installation decisions

These decisions concern the strategy code alone.

| Activity | Unmodified v36 | Required first |
|---|---|---|
| **Historical regressions** | **YES** | No strategy correction required for the prescribed comparisons. Preserve the strict funded failure and diagnostic distinction. |
| **Supervised flat-account tests** | **YES, conditional** | Empty `DrillTimes`, `DrillOnly=true`, independent cash, account-history and position verification. Require successful session reconciliation in addition to healthy heartbeats. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.6, including the shared inventory and retired-order changes. Compile an identified successor and complete its own installation, regressions and flat-account tests. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the calibration corrections, including the verified historical fee comparison, then successfully calibrate and independently reconcile actual fees and posting behavior. |

**V36 is preferable to v35 for the next installation.**

It closes every demonstrated R128 failure, preserves the evaluation results, improves funded historical evidence checks and completes the owner's rename.

The remaining defects do not justify reverting to v35.

### 4.1 Flat-account qualification

The authorization for flat tests is conditional because the empty schedule has no authored entry authority, while §§2.2, 2.3 and 2.5 can still produce misleading qualification evidence.

For the reviewed DEMO account, independently verify:

- The reconciled $50,565.08 baseline, subject to fresh confirmation.
- All nine historical orders and five executions, including their material terms.
- No unexplained cash changes or missing historical rows.
- Flat positions, no working orders and exclusive strategy ownership.
- The successful session reconciliation and two advancing successful audits.
- The correct new account folder and loaded module.

The old `FastPass50K` class and its evidence should remain intact. The new class has a separate lock and state folder. The namespace change does not provide cross-class exclusion.

### 4.2 Startup connection handling

The December 15 evidence still establishes two Connecting / Connecting notifications approximately five seconds after startup. It does not establish the live connection-object values at notification time.

V36 retains the empty-schedule-only condition at 4926–4931 and first-timer verification at 4823–4853.

**I recommend no scheduled-start exemption on the supplied evidence.**

Keep Wednesday's installed v33 diagnostic observations separate from successor qualification. A scheduled calibration requires a clean startup, completion of the timer check, connected services, advancing successful audits and no intervening HOLD or ownership fault.

### 4.3 Calibration configuration

The proposed settings remain appropriate for a corrected and qualified successor.

| Setting | Value |
|---|---:|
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

A normally completed filled calibration must establish the `commission unverified` HOLD and retain the recovery marker through stopped reconciliation.

I recommend **`FastEval50K v37`** in both identifying diagnostics for the corrected successor.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at 4538–4541. Attempts are recorded at 4613–4624 before entering the managed API at 4627–4628.

A null or throwing submission consumes an attempt. The exhaustion notice remains unchanged at 1856–1858.

| Remaining defect or limitation | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Activity before reservation snapshot | Entry alongside an unexplained execution or terminal fill | One additional authored micro alongside unrelated exposure |
| §2.2 Changed historical evidence | Successful flat qualification or entry against unreliable account history | Incorrect exposure attribution, subsequent reservation or incorrect verified economics |
| §2.2 Missing or duplicate inventory | Apparently clean account with incomplete or ambiguous history | Unrecognized prior activity and delayed intervention |
| §2.3 Reconciliation cash discrepancy | Apparently healthy heartbeat despite unresolved cash | Later entry before the intervening discrepancy has been reconciled |
| §2.4 Retired zero-fill account row | A late entry remains outside automatic supervision with a cleared marker | Two same-direction micros if the late entry and a subsequent reservation both fill |
| §2.4 Retired protective fill | Previously flat account becomes reversed after retirement | Unrecognized reversed micro, surviving orders and potentially another reservation |
| §2.5 Idle position callback | Exposure is ignored until independently visible again | New reservation added to an unexplained existing position |
| §2.5 Opposite closing exposure | Verified marker clears after evidence of reversal | Unrecognized reversed exposure and further competing closes |
| §2.6 Changed drill account authorization | One submission after configured authorization changes | Unintended exposure under the wrong configuration |
| §2.6 Changed fees or cost | Calibration retires automatically or model accounting is incorrect | Subsequent operation from unreliable reconciliation |
| §2.7 Service loss after sampling | Entry, cancellation, FPX or retirement proceeds ahead of notification | Open exposure, uncertain cancellation or a competing exit |
| §2.7 Late commission amendment | Incorrect verified settlement | Subsequent operation using an unreliable balance |
| §2.7 Competing protective execution | Protective fill and FPX both execute | Reversal by one micro with functioning OCO and reliable refusal evidence |

For one original long micro, one micro per closing execution, no additional platform liquidation and no subsequent reservation, the arithmetic remains:

| Closing executions | Final signed position |
|---|---:|
| None | +1 |
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals and functioning protective OCO, at most one FPX executes. A competing protective execution can still reverse the original micro.

The request ceiling is reservation-specific. It does not constrain an independent platform liquidation, unrelated account activity or a subsequent reservation after premature retirement.

The 40-tick MNQ stop represents $20 of gross movement on the original micro. **The FPX ceiling provides no dollar-loss bound for surviving exposure or an unprotected reversal.**

## Conclusion

V36 is a correctly implemented improvement over v35. Its source, namespace, version identification and historical comparisons pass review.

I worked read-only, offline and without other agents. All experimental compilation, callback exercises, fixture adjustments and historical replays used anonymous memory. No workspace files were changed. The proposed corrections have not been compiled against the installed NinjaTrader assemblies.

**Required before calibration**

- §2.1 — Compare frozen reservation history with authorized idle history.
- §2.2 — Retain execution terms, detect missing and duplicate inventory, and preserve the historical fee baseline for verified operation.
- §2.3 — Reject disputed drill cash during reconciliation.
- §2.4 — Validate retired terminal order identities and dispositions in callbacks and account collections.
- §2.5 — Retain idle and closing exposure contradictions across callback and account views.
- §2.6 — Bind drill-account authorization and reservation economics through submission and settlement.

**Additionally required before ordinary observations**

- Successful supervised calibration and independent fee reconciliation.
- Confirmation of the actual single-micro posting sequence and appropriate verified settings.

The funded-only HIGH correction in §3.3 should precede unrestricted reliance on funded historical settlement. The inherited funded MEDIUM case remains separate.

**RESULT: READY FOR DRILLS AFTER FIXES**