# FastPass50K v32 — twenty-ninth live-mode review

**Prefer v32 to v31 for the next installation. Approve v32 for the evaluation regressions and supervised flat-account tests with an empty drill schedule. Withhold approval for calibration and subsequent one-micro observations pending the corrections below.**

All five R111 corrections were applied correctly. The historical evaluation remains identical.

The startup correction addresses the presumed explanation of both v31 failures. However, its exception is broader than the observed problem, and the first watchdog check has several failure paths that require correction before exposure.

All strategy line numbers below refer to `FastPass50K_v32.cs`.

## 1. Verification of the delivered corrections

The SHA256 of the reviewed source is

```text
f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81
```

It matches `compile_SHA256SUMS` exactly, accounting for the original filename `FastPass50K.cs`. The source also matches `../impl_v32/FastPass50K.cs` byte-for-byte.

The compilation receipt reports **zero errors, zero warnings, exit 0**, with a 158,720-byte output assembly. The SHA256 beginning `991E5B78B37A536D` identifies the installed DLL. Loaded-module verification remains necessary.

I reconstructed the cumulative R111 corrections from the ten original C# blocks. The remaining source changes match the separately supplied connection delta. The complete supplied v31-to-v32 diff matches the actual source difference, and the harness archive passes its integrity check.

| R111 | Correction | V32 lines | Disposition |
|---|---|---:|---|
| §2.1 | Refresh final protective quote and repeat authorization inspections | 4281–4288 | **Applied correctly** |
| §2.2 | Retain contradictory terminal entry evidence before its callback | 3571–3574 | **Applied correctly** |
| §2.3 A | Compare complete historical order terms | 3603–3608 | **Applied correctly** |
| §2.3 B | Detect current use of historical order IDs | 225–229 | **Applied correctly** |
| §2.4 A | Freeze historical execution quantities, prices and attached orders | 141–144, 1291, 1304–1313 | **Applied correctly** |
| §2.4 B | Validate subsequently observed historical executions | 300–313 | **Applied correctly** |
| §2.5 A | Prevent disputed current entry handle from refreshing itself | 4044–4057 | **Applied correctly** |
| §2.5 B | Prevent disputed managed FPX references from refreshing themselves | 3782–3787 | **Applied correctly** |
| Build identifier | Identify v32, module and effective Calculate | 642–644, 2639–2641 | **Applied correctly** |

The expected diagnostic is

```text
FastPass50K v32, module <GUID>, Calculate=OnBarClose
```

There is one DataLoaded `Print()` and one live `Note()` immediately before `startup`.

**No other existing log message changed.** I compared the 696 v31 string literals against the 708 v32 literals in source order. After accounting for the two intended identifier substitutions, every original literal remains unchanged. The additions consist of the new diagnostics, the repeated existing connection-loss reason and two empty dictionary keys.

All 29 NinjaScript properties, persistent format 9, the FPX ceiling and exhaustion notice remain unchanged.

### Independent qualification

I compiled and exercised the supplied source using Roslyn C# 7.3 with warnings treated as errors, the supplied simulated NinjaTrader services and an in-memory filesystem.

| Exercise | Unmodified v32 | Combined experimental corrections |
|---|---:|---:|
| Ordinary callback suite | 10,741 groups, 93,277 assertions | Same |
| Instrumented callback suite | 10,779 groups, 93,444 assertions | Same |
| Callback permutations | 360 per suite | Same |
| Supplied startup suite | 24 groups, 167 assertions | Replaced by stricter startup exercises |
| Additional startup exercises | See §2 | 40 groups, 290 assertions |
| Historical evaluation configurations | 5 identical | 5 identical |

Both unmodified callback output logs matched their archived receipts byte-for-byte.

For the experimental corrections, I initialized the first timer check before ordinary callback exercises, preserved the stale-timer assertion against its initial heartbeat, and adjusted the five successful quote-count expectations from five reads to six. All underlying order-action assertions remained in place.

The experimental changes also produced byte-identical callback result logs.

These exercises establish the strategy's decisions under simulated inputs. They cannot establish callback frequency on the actual Simulation connection, Windows file-locking behavior or actual competing fills.

## 2. Item 5 — startup connection HOLD

### 2.1 What the two machine observations establish

I confirmed both supplied records.

| Chicago time | Startup connectivity | First reported fault |
|---|---|---|
| 17:25:25.774 | True | 17:25:30.846, Connecting / Connecting |
| 20:36:55.750 | True | 20:37:00.762, Connecting / Connecting |

Both starts also showed flat exposure, valid account state, successful reconciliation and a started watchdog.

V31's worker queue explains why the HOLD first appears approximately five seconds later. The evidence establishes the reported connection-status pair. It does **not** establish the connection object's two values at callback time, the previous event values or whether a brief genuine interruption occurred.

I independently reproduced both successful v32 startup cases under the implementation's assumed callback conditions.

Consequently, **v32 should remove the observed HOLD if that assumption is correct**. Machine confirmation remains necessary.

### 2.2 Compliance with rules (a)–(e)

| Rule | Finding | Disposition |
|---|---|---|
| **(a)** Defer an early conflicting update | 4541–4555 checks the bound connection, both object statuses and the first-check state. It retains the most recent qualifying pair. | **Applied correctly for serialized callbacks** |
| **(b)** Disable authored actions during deferral | 757, 1195, 1204, 1210, 1237, 1245, 1414, 2236 and 4292 cover the live authorization paths. Earlier actions can already have established exposure. | **Partly** |
| **(c)** Settle before other first-tick work | 4491–4504 precedes the manual probe, queue guard and strategy dispatch. Exceptions, termination and the sample/transition interval leave gaps. | **Partly** |
| **(d)** Preserve immediate loss handling elsewhere | 4556–4557 retains the v31 loss call. The independent watchdog check at 4351–4352 is unchanged. New status getter failures can prevent the callback loss call. | **Partly** |
| **(e)** Diagnose matching Realtime updates | 4558–4560 contains all six status fields and the decision. Getter failures and certain unsuccessful startup paths can lose the diagnostic. | **Partly** |

### 2.3 Startup flatness and order authority

Startup enforcement is present.

- `AccountFlat()` at 3424–3443 rejects nonflat positions and nonterminal account orders.
- `ReadExposure()` at 3371–3422 compares strategy, PositionAccount, direct account and ledger quantities.
- `StartLive()` at 2637–2659 requires connected services and agreeing flat exposure for ordinary validation.
- `LiveReady()` at 1193–1204 repeats the checks before entry.

The difficulty is that **flatness at startup does not guarantee flatness until the first timer check**.

`ConnectionCheck.Waiting` currently permits trading. Only `Deferred` inhibits it.

### 2.4 HIGH — A genuine early loss can be discarded

**Lines 4491–4504 and 4543–4557.**

The exception accepts every non-Connected report, including an explicit Disconnected report affecting only one service.

I reproduced all of the following with both object properties reading Connected when the event arrived.

| Event sequence | V32 result |
|---|---|
| Disconnected / Connected, then Connected / Connected | Clearance, no HOLD |
| Connected / Disconnected, then a healthy first tick | Clearance, no HOLD |
| Explicit disconnection after a scheduled micro had opened before the first tick | Clearance, no HOLD |
| Early adverse report while sampling the first timer connection values, followed by recovery before dispatcher audit | Clearance, no HOLD |

A real disconnect followed by recovery before callback processing can produce precisely those observations. No inconsistent provider evidence is required.

The timer also samples `Connected()` at 4493 **before** acquiring `holdLock`. An update can therefore become deferred after the observation that subsequently clears it.

There is a fundamental limitation here. A genuine short interruption and a stale initialization notification can present identical event values and current object values. Those observations alone cannot prove which occurred.

**Correction.** Narrow automatic clearance to the observed Connecting / Connecting pair during genuinely observation-only starts. Preserve immediate loss handling for trade-enabled starts unless independent evidence establishes a reliable initialization notification.

This means a scheduled successor could still HOLD on startup. That is the conservative outcome until the new machine diagnostics establish whether a safe, narrower exemption is available.

### 2.5 HIGH — Waiting permits exposure, and deferred reservations can retire

**Lines 757, 1195–1204, 1209–1247, 1315, 1414–1418, 3138–3157 and 3193–3207.**

I independently reproduced the following sequences.

| Sequence | V32 outcome |
|---|---|
| Deferral during stop setup | Marker remains, no entry, no immediate HOLD |
| Deferral during target setup | `entryActive=true`, marker remains, no entry submitted |
| Working entry submitted before first tick, adverse update, Cancelled 0 callback | Marker removed while still `Deferred` |
| Adverse update during final zero-fill commitment | Marker removed while still `Deferred` |
| Filled micro before first tick, subsequent adverse update | Open exposure exists during deferral |

In the two zero-fill cases, I subsequently made a service unavailable at the first tick. V32 latched the loss after the reservation had already been retired.

A clean zero-fill cancellation does not itself leave exposure. The defect becomes consequential when later evidence establishes that the disconnected reservation was incomplete.

I found no unguarded secondary authored order route in the ordinary serialized callback exercises. Once `Deferred` is established, the tested setup, entry, cancellation and FPX decisions remain blocked.

There is still no atomic exclusion between a final volatile guard and the actual managed call if callback delivery occurs concurrently. That belongs in the later concurrency qualification.

**Correction.** Require completion of the first connection check before any reservation or authored order action. This also removes the startup-specific premature commitment path because no reservation can yet exist.

### 2.6 HIGH — First-check failures and early termination

**Lines 707–736, 4484–4529 and 4543–4561.**

| Path | V32 behavior |
|---|---|
| Manual switch present at first tick | Correct settlement before manual probe |
| Manual switch present and connection down | Correct connection-loss reason wins |
| Stale timer token | Correctly ignored |
| Scheduled bar during established deferral | Correctly skipped |
| Dispatcher throws after settlement | Connection state already complete, dispatch HOLD latched |
| `Connected()` throws during the first check | Generic dispatch HOLD, state remains `Deferred` |
| Later tick succeeds after that exception | Clearance note, original generic HOLD remains |
| Stop before the first tick | Outstanding deferral survives internally, no loss or clearance |
| First timer observes disconnected services with no pending event, recovery precedes dispatcher audit | No loss latched |
| Connection-object getter throws during a subsequent adverse update | Exception escapes, no loss latch and no diagnostic |

The getter failures require an exceptional platform or adapter condition. Early termination, queued dispatch and short-lived changes in service availability require ordinary lifecycle timing.

The first-check exception currently fails closed for entries through the generic HOLD. It still fails to establish the required disconnect latch and saved reason.

### 2.7 Cumulative C# 7.3 startup correction

The following is the conservative variant I exercised. It deliberately narrows the brief's automatic exemption for the reasons in §2.4.

**A. Gate the entire startup interval.**

At lines 757 and 1204, replace

```csharp
connectionCheck != ConnectionCheck.Deferred
```

with

```csharp
connectionCheck == ConnectionCheck.Complete
```

At 1195, 1210, 1237, 1245, 1414, 2236 and 4292 replace

```csharp
connectionCheck == ConnectionCheck.Deferred
```

with

```csharp
connectionCheck != ConnectionCheck.Complete
```

The historical early return at 755 remains unchanged.

**B. Close eligibility before sampling the timer connection.**

Replace the `WatchRun` declaration at 81.

```csharp
private sealed class WatchRun
{
    public int Queued;
    public bool Checking;
}
```

Add immediately before `WatchTick()`.

```csharp
private string SavedLoss()
{
    return "connection lost, orders " + deferredStatus +
        ", prices " + deferredPriceStatus;
}
```

Replace the contents of the first-check block at 4493–4503.

```csharp
lock (holdLock)
{
    if (terminating || run != current || current.Checking)
        return;

    current.Checking = true;
}

bool up;
try { up = Connected(); }
catch (Exception) { up = false; }

lock (holdLock)
{
    if (terminating || run != current) return;

    bool pendingUpdate =
        connectionCheck == ConnectionCheck.Deferred;

    if (!up)
        ConnectionLost(pendingUpdate
            ? SavedLoss()
            : "order or price connection unavailable");
    else if (pendingUpdate && !disconnected)
        faultLog.Enqueue(
            "connection confirmed, deferred update cleared");

    connectionCheck = ConnectionCheck.Complete;
}
```

The connection query remains outside the worker lock. An update arriving during the query can no longer enter the deferral that the query is about to settle.

**C. Make adverse updates survive diagnostic read failures.**

Replace 4543 with

```csharp
ConnectionStatus? status = null, priceStatus = null;
bool up = false;

try
{
    status = liveConnection.Status;
    priceStatus = liveConnection.PriceStatus;

    up = status == ConnectionStatus.Connected &&
        priceStatus == ConnectionStatus.Connected &&
        object.ReferenceEquals(Account, liveAccount) &&
        object.ReferenceEquals(
            Account.Connection, liveConnection);
}
catch (Exception) { }
```

Retain the existing `lost` calculation. Replace 4548–4549.

```csharp
bool defer = up && !disconnected &&
    connectionCheck != ConnectionCheck.Complete &&
    (run == null || !run.Checking) &&
    update.Status == ConnectionStatus.Connecting &&
    update.PriceStatus == ConnectionStatus.Connecting &&
    DrillOnly && string.IsNullOrEmpty(DrillTimes);
```

Immediately after 4557 add

```csharp
else if (!up)
    ConnectionLost("order or price connection unavailable");
```

Replace 4560–4561.

```csharp
    ", live Status=" + (status?.ToString() ?? "?") +
    ", live PriceStatus=" + (priceStatus?.ToString() ?? "?") +
    ", deferred=" + defer);

if (!up || lost || !disconnected) return;
```

A failed diagnostic read now reports unavailable values with `?`. The ordinary update text remains identical.

**D. Resolve abandoned deferrals at shutdown.**

Inside the existing termination lock, immediately before 713, add

```csharp
if (!BacktestChain &&
    connectionCheck == ConnectionCheck.Deferred)
    ConnectionLost(SavedLoss());

if (!BacktestChain)
    connectionCheck = ConnectionCheck.Complete;
```

Before the existing instance-lock test at 728, add

```csharp
if (!BacktestChain && instanceLock == null)
    FlushHold();
```

The normal shutdown flush handles the account-log case. Without an acquired account lock, Output is the available diagnostic destination.

All 40 additional startup groups passed with these changes, including both empty and scheduled configurations, termination, service and account changes, getter exceptions, manual switching, stale observations and a scheduled bar before the first check.

### 2.8 Evening log grammar

**Both new v32 message forms meet the supplied grammar.**

```text
connection update Status=<Status>, PriceStatus=<PriceStatus>, PreviousStatus=<PreviousStatus>, PreviousPriceStatus=<PreviousPriceStatus>, live Status=<Status>, live PriceStatus=<PriceStatus>, deferred=<True|False>
connection confirmed, deferred update cleared
```

I evaluated all 44 archived timestamped notes against the actual `evidence_1215/log_grammar.py`.

| Check | Result |
|---|---:|
| Update diagnostics | 33 |
| Clearance diagnostics | 11 |
| Malformed lines | 0 |
| Event candidates | 0 |
| Trading forms | 0 |
| Forbidden normalized keywords | 0 |
| Embedded timestamps | 0 |

Both begin with lower-case `connection`.

The timestamp is the existing `Note()` flush time. It does not establish the exact callback arrival time.

## 3. Remaining one-micro defects

The following findings concern scheduled one-micro Simulation drills with one entry execution where filled, at most one protective pair and available collection monitors.

### 3.1 HIGH — The fifth quote still precedes a potentially stale cash read

**Lines 4281–4288. Ordinary market movement and callback lag.**

R111 §2.1 correctly fixes the reported fourth-quote cases. Its additional inspection creates a shorter instance of the same timing problem.

I supplied an inside-bracket fifth quote, then advanced the market one tick to the protective price during the immediately following `DrillCashVeto()` cash read.

| Scenario | V32 disputed FPXs | Experimental correction |
|---|---:|---:|
| Stop reached | 16/16 | 0/16 |
| Target reached | 16/16 | 0/16 |
| Retry authorization | 16/16 | 0/16 |

Both protective legs still reported Working, and all position views still showed the micro.

This does not require an inconsistent provider report. The market and protection callbacks can advance independently.

**Correction.** Combine this with §3.2's final clock check. Immediately before 4289 insert

```csharp
(pType == 4 &&
 ((closes.Exists(c => c.Bracket && !c.Settled) &&
   (!ProtectionSafe(remaining) |
    !ExposureAgrees(true) |
    !ClosingReady(remaining, out inspect,
        out accounted, true))) ||
  PlatformWindow(sentAt = ChicagoNow()) ||
  !Connected())) ||
```

Keep the existing `closeHint`, ownership and authorization continuation.

Clean inside-bracket dispatch remained available.

This correction addresses the demonstrated transition. No finite sequence of independent quote, account and order queries can make a managed exit atomic with a protective execution. The residual competing-fill risk remains part of supervised operation.

### 3.2 HIGH — Final cash reads can cross the entry or liquidation boundary

**Lines 1383–1392 and 4285–4293. Ordinary clock advancement.**

I reproduced two further timing sequences.

| Scenario | V32 | Experimental correction |
|---|---:|---:|
| Entry reaches age 120 seconds, last cash read advances age to 120.01 seconds | 16 entries | 0 |
| Timed FPX reaches one millisecond before platform liquidation, last cash read advances into liquidation | 16 FPXs | 0 |

The second case requires an exit still outstanding near session liquidation. It does not require a contradictory callback.

For the entry, change the beginning of 1391 to

```csharp
allowed = EntryWindow(type, date, true) &&
    Connected() && !BacktestChain &&
    State == State.Realtime &&
```

Retain the rest of the expression.

The §3.1 insertion supplies the corresponding final platform-window check and refreshes `sentAt`.

### 3.3 HIGH consequence — Distinct contradictory entry observations can merge

**Lines 3498–3523 and 4044–4057. Inconsistent provider evidence.**

`ObserveUnbound()` currently merges observations using identity, OCO, state, quantities and order terms. That comparison omits action, entry signal and instrument.

I exposed a matching early Cancelled 0 observation, then changed only the action or signal during another position callback. I restored the original terms before the genuine terminal callback.

The earlier apparently clean observation retained the refresh flag. The material contradictory observation disappeared.

| Scenario | V32 premature retirements | Experimental correction |
|---|---:|---:|
| Changed action or signal after clean terminal observation | 16/16 | 0/16 |
| Changed instrument after clean terminal observation | 16/16 | 0/16 |

**Correction.** Replace the condition at 3516–3517 with

```csharp
if (SameExecutionOrder(prior, item))
```

The existing helper compares all relevant identity and economic fields.

### 3.4 HIGH consequence — A previously managed entry can refresh itself after rebinding

**Lines 1977–1989, 3543–3549 and 4044–4057. Inconsistent managed evidence.**

R111 §2.5 correctly excludes a disputed object when it is still `entryOrder`.

A subsequent validated callback can replace `entryOrder` with a distinct same-ID object. The previously disputed object remains in `drillEntries` and can also remain the account-side object.

I reproduced premature zero-fill retirement after restoring the older object's erroneous type or signal.

**Correction.** Replace line 4046 with

```csharp
drillEntries.Exists(r =>
    object.ReferenceEquals(entrySeen.Order, r)) &&
```

Retain the following `unbound.Exists` condition.

Across §§3.3–3.4, I also delivered an actual late micro in 32 separate exercises. V32 had removed the marker in all 32. The combined corrections retained it in all 32, with ownership lost on the unexpected execution.

Separate controls supplied a matching independent terminal account row. All 32 disputed reservations then released correctly.

### 3.5 HIGH — A managed FPX can lose its proven ID before terminal acknowledgment

**Lines 2042–2053 and 3705–3709. Incomplete or inconsistent provider identity.**

`BadLeg()` performs the requested FPX identity check only after `c.Settled` is true.

The managed FPX can already display Cancelled 0 with a missing or replacement ID before its terminal callback. Restoration followed by the real callback allows a retry without independent corroboration.

I reproduced 16 retries after this sequence, including separate runs with no terminal FPX account row.

**Correction.** Extend the managed FPX condition at 3706–3708.

```csharp
closes.Exists(c => c.Requested > 0 &&
    object.ReferenceEquals(c.Order, a.Order) &&
    (BadLeg(c, a) || BadFpxRow(a) ||
     (c.Ids.Count > 0 && !c.Ids.Contains(a.Id)))))
```

With the correction, all 16 retries remained blocked until an independent matching Cancelled 0 account row arrived. All 16 then released exactly one retry.

### 3.6 HIGH — A disputed protective reference can supply its own corroboration

**Lines 3697–3725, 3782–3790 and 3950–3953. Inconsistent provider evidence.**

The R111 independent-reference correction covers entries and requested FPXs. Protective references remain a separate case.

I reproduced three outcomes using a shared managed and account object.

| Scenario | V32 disputed decisions | Experimental correction |
|---|---:|---:|
| Working protective OCO disappears and returns | 16 timed FPXs | 0 |
| Settled cancelled protective quantity changes to two and returns | 16 shortage FPXs | 0 |
| Same settled contradiction before verified cash | 8 retirements | 0 |

Restoration of correctly attributed Working protection with an independent account row remains a useful recovery path. I preserved that behavior.

**Correction A.** Add `NeedsIndependentRow` to the Boolean fields of `CloseState` at 420.

Replace the body at 3703 with

```csharp
{
    c.NeedsIndependentRow = true;
    ObserveUnbound(c.TerminalLeg, true);
}
```

Before 3711 add

```csharp
foreach (var c in closes)
    if (c.Bracket && c.DrillTerms != null &&
        !c.Settled && c.Ids.Count > 0 &&
        !string.IsNullOrWhiteSpace(c.Oco) &&
        object.ReferenceEquals(c.Order, a.Order) &&
        (!c.Ids.Contains(a.Id) ||
         string.IsNullOrWhiteSpace(a.Oco)))
        c.NeedsIndependentRow = true;
```

**Correction B.** Immediately after 3951 add

```csharp
if (c.NeedsIndependentRow &&
    (!present || c.References.Exists(r =>
        object.ReferenceEquals(r, row.Order))))
    wait = "unproven protective identity " + c.Name;
```

The 32 additional Working and shortage release controls remained blocked on the shared object and released on an independent matching row.

If the adapter never provides such a row after an actual dispute, the reservation remains subject to stopped reconciliation.

### 3.7 HIGH consequence — Historical OCO reuse remains unchecked

**Lines 222–257, 1281–1289 and 2105–2111. Provider-dependent.**

The current OCO inventory checks relationships among the present instruction and protective orders. Historical OCO values are available in `priorTerms` but are not compared against the new group.

I assigned the original historical protective OCO `old-pair-0` to the new pair. V32 authorized all 16 timed exits.

The historical legs were terminal. This establishes an identity ambiguity against the required independent OCO audit. It does not demonstrate that the historical orders could execute again.

**Correction.** Before 231 add

```csharp
if (!string.IsNullOrEmpty(a.Oco))
    foreach (var historic in priorTerms.Values)
        if (historic.Oco == a.Oco &&
            historic.Id != a.Id)
            drillPrices[""] = double.NaN;
```

The experimental correction withheld all 16 authorizations. Unchanged historical controls continued to pass.

### 3.8 MEDIUM — Historical commission amendments can escape verified retirement

**Lines 141–144, 300–313, 1304–1313 and 3100–3130. Amended historical provider evidence.**

R111 §2.4 froze the specified historical execution fields correctly. Its frozen tuple excludes commission.

`CheckCommissions()` checks executions already recorded in this instance's `seenExecutions`. It does not establish the original commissions of all five pre-existing v3 executions.

I changed a historical execution commission while the new verified trade was awaiting settlement. V32 retired the reservation with the expected new-trade cash, including cases where the amendment remained visible.

This finding affects verified observations. A completed calibration with unknown fees already retains its marker.

**Correction A.** Extend both `priorExec` tuple type declarations with a fourth `double` and add

```csharp
private double PriorFee(Execution e)
{
    if (VerifiedRoundTurn < 0) return 0;
    try { return e.Commission; }
    catch { return double.NaN; }
}
```

Add `PriorFee(e)` as the fourth argument to the existing `Tuple.Create()` at 1310–1312.

**Correction B.** Before the historical execution `continue` at 312 add

```csharp
if (priorExec.TryGetValue(id, out var previous) &&
    (!Finite(previous.Item4) ||
     previous.Item4 != PriorFee(e)))
    earlyFee = true;
```

Before 1399 add

```csharp
if (type == 4 && earlyFee) changed = true;
```

Replace 3140 with

```csharp
if (pType == 4 && (drillTimeConflict || earlyFee))
    return false;
```

The correction prevented all eight tested verified retirements following historical fee amendments. The unknown-fee calibration behavior remained available.

### 3.9 Later qualification

Keep the following separate from the immediate one-micro decision.

| Later case | Remaining concern |
|---|---|
| Multiple entry executions | Partial fills, remainder cancellation and weighted lots |
| Multiple protective pairs | Individual identities, OCO attribution and quantity allocation |
| Partial FPX across distinct lots | Remaining protection attribution |
| Collection contention | Material observations missed while a collection monitor is unavailable |
| Worker contention | Platform-property access during final commitment |
| Concurrent connection callbacks | Final authorization guard versus entry into the managed API |
| Reconnection | Replay completeness and independent settlement |
| Actual competing executions | Provider cancellation and OCO enforcement |

I also examined restoration of older, distinct FPX returns. A restored older return with a separate, consistent terminal managed callback can still permit retry. This is the recovery behavior deliberately exercised by R98. I retained it. Qualification of that behavior against the installed adapter remains advisable before expanding beyond supervised observations.

## 4. `BacktestChain=true` — evaluation regression

**I found no change capable of altering the evaluation regression.**

The DataLoaded diagnostic at 642–644 is reachable. The historical branch of `TradingAllowed()` returns at 755, before the new connection gate. The remaining live changes are excluded by the existing historical dispatch and callback guards.

Relevant locations include 669–696, 752–764, 788, 813, 1008–1028, 1066–1074, 1493–1527, 1679–1690, 1721–1782 and 4539–4542.

I independently regenerated the historical input from the local MNQ archive and replayed all five configurations on both the delivered strategy and the cumulative experimental corrections.

| Configuration | V32 vs installed-v3 archive | Experimental corrections |
|---|---|---|
| Evaluation baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only setting | Identical | Identical |
| Installation queue, both fees 1,000,000 | Identical | Identical |

Every replay produced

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

It also matches both supplied December 15 installed-v31 evaluation exports.

The inherited historical funded-mode limitations remain outside this evaluation decision.

## 5. Installation decisions — strategy code alone

| Activity | Unmodified v32 | Required changes first |
|---|---|---|
| **Evaluation regressions** | **YES** | None |
| **Flat-account tests** | **YES, supervised** | None for observation-only testing with `DrillOnly=true` and empty `DrillTimes`. Do not certify genuine-loss handling from a successful clearance alone. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.4–2.7 and §§3.1–3.7. Compile, identify and qualify the successor. Require a clean scheduled startup without an unexplained connection exception. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the calibration requirements and §3.8, followed by successful calibration and independent fee reconciliation. |

**Select v32 over v31** if these are the available installation candidates.

V31 has already failed to progress through two actual flat starts. V32 corrects all five R111 issues, adds useful connection diagnostics and preserves the historical evaluation. Empty-schedule observation-only operation provides an appropriate opportunity to obtain the missing callback evidence.

For the successor, use **`FastPass50K v33`** in both diagnostic locations. Repeat the installed evaluation comparisons and flat-account qualification on that exact build.

The conservative connection patch deliberately preserves immediate loss handling on scheduled starts. If the same initialization notification prevents a scheduled start, the newly captured values must establish a safe basis for any broader exception. I would not authorize exposure merely because a second instantaneous connectivity observation subsequently succeeds.

Retain the following configuration for the first calibration once the strategy is qualified.

| Setting | Value |
|---|---:|
| Reconciled baseline | $50,565.08 |
| MaxMicros | 1 |
| DrillOnly | True |
| Stop | 40 ticks |
| Target | 80 ticks |
| Hold | 10 minutes |
| CostPerMicro | 2 |
| VerifiedRoundTurn | −1 |
| CashOnlyEntryPerMicro | −1 |

A normally completed filled calibration must still generate the `commission unverified` HOLD and retain its recovery marker through stopped reconciliation.

## 6. Worst simulated DEMO outcomes with the FPX limit

The independent two-request ceiling remains effective at **4240–4243**. Lines **4299–4314** charge the request before invoking NinjaTrader. Null and thrown submissions consume an attempt. The exhaustion notice remains at **1664–1666**.

| Defect | Worst immediate outcome | Conditional larger consequence |
|---|---|---|
| §2.4 Genuine startup loss discarded | Trading resumes following an unrecognized interruption | One exposed micro with incomplete provider history, potentially followed by competing closes |
| §2.5 Exposure or retirement during deferral | Outstanding micro loses automatic reservation protection, or an unused marker requires manual recovery | Unrecognized exposure surviving into a later reservation |
| §2.6 Failed first check or status getter | Missing loss evidence, delayed recognition or invalid qualification | Continued authority with incomplete connection evidence if the callback loss escapes |
| §3.1 Stale protective quote | FPX competes with a protective execution | One reversed micro with functioning OCO and reliable refusals |
| §3.2 Entry or liquidation boundary | Entry outside its authorized window, or FPX competing with platform liquidation | Reversed exposure from independent platform and authored closes |
| §3.3 Merged contradictory entry observations | Zero-fill retirement before the actual entry arrives | One unrecognized micro, potentially followed by another reservation |
| §3.4 Older entry self-corroboration | Same premature retirement risk | Exposure outside automatic supervision |
| §3.5 Early FPX identity loss | Retry after unreliable refusal evidence | Two reversed micros if both FPXs and one protective leg execute |
| §3.6 Protective self-corroboration | FPX against disputed protection, or premature verified settlement | Reversed exposure or an unresolved surviving order |
| §3.7 Historical OCO reuse | Ambiguous protective attribution and invalid qualification | Competing protection or cancellation if the provider also mishandles group identity |
| §3.8 Historical fee amendment | Incorrectly accepted account economics | Later operation from disputed cash, fee or sizing records |

For one original long micro, assuming each actual closing execution is one micro and excluding independent platform liquidation and later reservations:

| Closing executions | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reports and functioning protective OCO, at most one authored FPX executes. A competing protective fill can still reverse the original position by one micro.

The planned 40-tick MNQ stop represents $20 gross movement on the original micro. The FPX request counter supplies no corresponding dollar-loss ceiling on an unprotected reversal.

An empty-schedule, drill-only flat test begins without authored exposure. Its connection defects can invalidate the qualification or leave a misleading diagnostic without independently creating a position.

## Conclusion

Install **v32 over v31 for regression and observation-only flat testing**.

The startup exception has demonstrated diagnostic value. It has not established that genuine interruptions remain reliably latched. The new machine logs are particularly important because the two existing v31 records cannot distinguish the suspected initialization notification from a transient genuine loss.

Before the first exposed drill, incorporate the cumulative startup, timing, entry-evidence, FPX and protective-identity corrections. Include the historical commission correction before verified observations.

I worked read-only, offline and without other agents. All experimental compilation, simulated file operations and historical comparisons used anonymous memory. No workspace files were changed. The experimental corrections have not been compiled against the installed NinjaTrader assemblies. This review covers strategy code exclusively.

**RESULT: READY FOR DRILLS AFTER FIXES — §§2.4–2.7 and §§3.1–3.7 before calibration, plus §3.8 before verified observations.**