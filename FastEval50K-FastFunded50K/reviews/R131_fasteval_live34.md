# FastEval50K v37 — thirty-fourth live-mode review

**Prefer v37 to v36 for the next installation. Approve v37 for the prescribed historical regressions and conditional supervised flat-account tests. Withhold approval for the first one-micro calibration and ordinary supervised one-micro observations.**

All requested R130 corrections were applied correctly. The historical results are preserved. I found additional defects involving account inventory continuity, protective closing callbacks, retired execution evidence and authorization before reservation.

I reproduced the principal defects and tested cumulative C# 7.3 corrections using the supplied offline services. I also found another funded-only settlement defect.

All strategy line numbers below refer to `FastEval50K_v37.cs`.

## 1. Verification of the delivered corrections

### 1.1 Source and compilation

The reviewed source has SHA256

```text
6f4700027bd0ca797aa4bd30de9cff7b52f13207210076855251670202249949
```

**This matches `compile_SHA256SUMS` exactly**, accounting for the original filename `FastEval50K.cs`.

The installed-assembly compile receipt reports zero errors, zero warnings, exit 0 and a 169,984-byte output assembly.

The receipt's SHA256 beginning `991E5B78B37A536D` identifies the installed DLL. The actual loaded successor module still requires verification after installation.

| Independent check | Result |
|---|---|
| V36 source hash | Matches R130 |
| `v36_to_v37.diff` | Exact byte-for-byte match with a fresh unified diff |
| Reconstruction from all 26 R130 C# blocks | Exact match below the six-line header |
| Namespace and class | `NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K` |
| NinjaScript properties | All 29 retained |
| Durable account format | 9, unchanged |
| FPX ceiling and exhaustion notice | Unchanged |
| Startup connection handling | Unchanged |
| Harness archive | All 172 members passed integrity checking |

I found no unrelated strategy logic change.

### 1.2 Correction-by-correction disposition

| R130 | Requested correction | V37 lines | Disposition |
|---|---|---:|---|
| §2.1 | Validate frozen reservation inventory before protective setup | 1508–1512 | **Applied correctly** |
| §2.2 A | Preserve execution terms and allow initial historical OCO availability | 177–208, 270–282 | **Applied correctly** |
| §2.2 B | Check idle execution membership, order identity and representation | 214–267 | **Applied correctly** |
| §2.2 C | Compare reservation inventory and verified historical fees with startup | 1410–1438 | **Applied correctly** |
| §2.2 D | Detect duplicate historical order IDs during closing inspection | 4263–4269 | **Applied correctly** |
| §2.3 | Reject invalid or disputed drill reconciliation cash immediately | 3666–3673 | **Applied correctly** |
| §2.4 A | Preserve retired terminal order observations after successful save | 3568–3585 | **Applied correctly** |
| §2.4 B | Validate retired terminal callback evidence | 1848–1854 | **Applied correctly** |
| §2.5 A | Retain nonflat idle position callbacks | 2001–2007 | **Applied correctly** |
| §2.5 B | Detect opposite exposure while an FPX is outstanding | 2017–2022 | **Applied correctly** |
| §2.5 C | Check closing account views and post-close callback exposure | 3759–3760, 3806–3813 | **Applied correctly** |
| §2.6 A | Capture configured drill account and reservation economics | 74–81, 1334, 1481–1486 | **Applied correctly** |
| §2.6 B | Recheck authorization before submission and commitment | 1680, 3520–3522 | **Applied correctly** |
| §2.6 C | Retain an active drill settings dispute | 4861–4865 | **Applied correctly** |
| §3.3 HIGH A | Retain historical fill indications and terminal conflicts | 661, 1787–1805 | **Applied correctly** |
| §3.3 HIGH B | Validate all retained funded aliases, including executed orders | 1114–1130 | **Applied correctly** |
| Identifier | Both build-identifying diagnostics read v37 | 815–817, 2976–2978 | **Applied correctly** |

There are no partially applied or missing R130 corrections.

The inherited funded synchronous-execution MEDIUM item remains unchanged as instructed.

### 1.3 Log compatibility

Both identifying diagnostics produce

```text
FastEval50K v37, module <GUID>, Calculate=OnBarClose
```

The live diagnostic remains immediately before the startup message.

| Literal audit | Count |
|---|---:|
| V36 literal occurrences | 727 |
| Original occurrences retained in order, accounting for the identifier replacements | 727 |
| Identifier substitutions | 2 |
| Additional literal occurrences | 11 |
| Additional empty strings used internally | 3 |
| V37 literal occurrences | 738 |

The six direct fault reasons used at added sites are exactly

```text
unexplained account history
unexplained cash difference, reconcile account history
unexpected exposure while idle
unexpected exposure during drill
unexpected exposure after close
drill settings changed
```

Three of those are newly introduced literal values. The others reuse existing reasons.

**Apart from the required identifier substitutions, no existing log message changed.**

I ran the supplied `evidence_1215/log_grammar.py` classifiers against the identifier, all six reasons, all twelve primary and secondary fault forms, both archived sets of actual R130 fault receipts and the 93 connection diagnostics.

| Check on newly introduced direct messages | Failures |
|---|---:|
| Malformed lines | 0 |
| Event candidates | 0 |
| Trading forms | 0 |
| Embedded second timestamps | 0 |
| New text beginning with `connection` | 0 |

The inherited HOLD prefix remains intact.

The qualification from R130 §1.3 still applies. A scheduled skip can render a new reason through the existing message at 1212, for example

```text
drill skipped, reserved or unreconciled date, status HOLD: unexpected exposure while idle
```

That complete line correctly classifies as trading because of its existing prefix. The empty schedule cannot produce that scheduled-drill message.

### 1.4 Independent offline qualification

I compiled the strategy using the local Roslyn compiler, C# 7.3, warnings treated as errors, the supplied NinjaTrader substitutes and memory-backed file operations.

| Exercise | Delivered v37 |
|---|---:|
| Ordinary callbacks | 10,741 groups / 93,277 assertions |
| Instrumented callbacks | 10,779 / 93,444 |
| Callback permutations | 360 per build |
| Startup | 72 / 566 |
| R122, each build | 472 / 4,648 |
| R124, each build | 762 / 7,164 |
| R126, each build | 702 / 5,743 |
| R128, each build | 922 / 7,773 |
| R130, each build | **1,143 / 7,670** |
| Seven supplemental suites | 159 / 1,554 |
| Historical delivery | 4 / 16 |

The ordinary, instrumented and individual R122–R130 result logs matched their archived receipts byte-for-byte.

The R130 controls against v36 reproduced 840 adverse results and 303 shared passes.

The overnight 3 + 4 + 2 controls remain included in the successful ordinary and instrumented suites, covering 32 groups and 312 assertions per build.

I additionally exercised 672 live-mode diagnostic cases and 22 funded settlement cases for this review.

These tests establish decisions under the offline service model. Installed NinjaTrader sequencing, actual Simulation collection behavior, Windows file-sharing behavior and loaded-module identity remain machine qualification items.

## 2. Remaining live defects

The following cases use one reserved micro, at most one protective pair and available collection monitors.

I separate ordinary asynchronous visibility from contradictory provider evidence. An adverse harness injection demonstrates what the strategy does if that evidence occurs. It does not establish how frequently the installed Simulation connection produces it.

### 2.1 HIGH — The reservation snapshot silently discards some adverse evidence

**Lines 1440–1468 and 1506–1512.**

The new `PriorAllowed()` correctly validates the inventory passed to it. `SnapshotHistory()` can discard evidence before that validation.

Specifically:

- Nonterminal historical orders are omitted.
- Orders and executions with missing IDs can be omitted.
- Duplicate order and execution IDs overwrite dictionary entries.
- A contradictory row can consequently disappear before the later collection inspections.

I introduced these conditions during pre-reservation Simulation authorization. The disputed row disappeared during protective setup, before submission.

| Observation | V37 submitted |
|---|---:|
| Filled terminal row with blank ID | 16/16 |
| Additional order with missing ID | 16/16 |
| Working unrelated order | 16/16 |
| Contradictory duplicate historical order, original enumerated last | 16/16 |
| Contradictory duplicate execution, original enumerated last | 16/16 |
| Additional execution with blank ID | 16/16 |

The persistent blank-ID Filled control was correctly refused.

A briefly visible working order, incomplete initial identity or collection refresh can occur through ordinary asynchronous visibility, although the dedicated account would additionally need unexpected activity. Contradictory duplicate quantities or prices require inconsistent evidence.

**Correction.** Retain the invalid snapshot indication independently of the dictionaries.

Add a field.

```csharp
private bool invalidHistory;
```

Reset it after `priorTerms.Clear()` at 1443. Replace 1447–1452 with

```csharp
{
    if (old == null)
    {
        invalidHistory = true;
        continue;
    }

    var a = new OrderObservation(old);

    if (!Terminal(a.State) ||
        string.IsNullOrWhiteSpace(a.Id) ||
        !priorOrders.Add(a.Id))
        invalidHistory = true;
    else
        priorTerms.Add(a.Id, a);
}
```

At 1457, wrap the execution loop body and replace its opening condition with

```csharp
{
    if (type == 4 &&
        (string.IsNullOrWhiteSpace(e?.ExecutionId) ||
         beforeEntry.Contains(e.ExecutionId)))
        invalidHistory = true;
    else if (!string.IsNullOrEmpty(e.ExecutionId))
    {
        beforeEntry.Add(e.ExecutionId);
```

Keep the existing tuple assignment and close both scopes.

Change 1508 to

```csharp
if (type == 4 && (invalidHistory || !PriorAllowed()))
```

This preserves the recovery marker while refusing setup and entry.

There is a related duplicate-order gap in the callback capture at 4060–4075. Its filtering omits unchanged historical rows before counting them.

I supplied an identical duplicate only during a position callback, then removed it. All 16 variants subsequently dispatched an FPX. All eight verified variants retired.

Before 4062, add

```csharp
var oldRows = new HashSet<string>();
```

Enclose the existing `foreach` body at 4067–4072 and begin it with

```csharp
if (o != null && priorOrders.Contains(o.OrderId) &&
    !oldRows.Add(o.OrderId))
    drillPrices[""] = double.NaN;
```

Retain the existing filter and addition.

The experimental correction blocked every disputed snapshot case and retained the duplicate callback evidence.

### 2.2 HIGH — Historical inventory can disappear after validation, or reappear unchanged and disable the timed exit

**Lines 417–523, 1410–1438, 1669, 3520–3522, 4024–4030 and 4253–4277.**

This is the most important ordinary collection-visibility finding.

#### A. Missing inventory following reservation

`CheckDrillExecutions()` validates the rows it encounters and the retained original objects. It does not require all previously visible execution IDs to remain represented in the current account collection.

The corresponding order inspection detects changed rows and duplicates, but does not establish continued representation of every required historical order.

I removed historical evidence during stop or target setup.

| Change after the frozen snapshot | V37 entries |
|---|---:|
| Historical execution disappears | 16/16 |
| Historical manual cancellation disappears | 16/16 |
| Original filled entry order and its three executions disappear | 16/16 |
| Order disappears while its unchanged execution attachments remain | 16/16, appropriate control |

I also removed a historical execution while the micro was open, immediately before verified confirmation, and separately removed the historical manual cancellation.

All eight verified variants of each case replaced their recovery markers. The subsequent idle audit established HOLD, after the durable commitment.

The first calibration retains its marker through unverified economics, but it still enters against incomplete historical evidence.

These cases require no contradictory quantities, prices or order states. Collection refresh or retention behavior is sufficient.

#### B. Reappearance of an unchanged order can disable an authorized exit

R130 deliberately allows an unchanged execution attachment to represent an absent historical order.

`PriorAllowed()` accepts that representation. The order is nevertheless absent from `priorOrders` and `priorTerms`.

When the identical original order subsequently reappears, `NewDrillRow()` treats it as new activity.

I removed the original `FPL1` order while keeping its three original executions attached, submitted the scheduled micro, then restored the unchanged order while the micro was open.

**All 16 variants lost ownership and submitted zero timed FPXs.**

The diagnostic was the existing unidentified account order fault.

The corresponding clean controls dispatched their timed exits. Reappearance of an actually changed order correctly remained a veto.

This can strand an otherwise authorized micro under its protective bracket when the operator expects the ten-minute exit.

#### C. Correction

Preserve the authorized represented identities and record the IDs from the latest complete inspections.

```csharp
private HashSet<string> lastOrderRows =
    new HashSet<string>();

private HashSet<string> lastExecRows =
    new HashSet<string>();

private bool HistoryComplete()
{
    if (!beforeEntry.IsSubsetOf(lastExecRows))
        return false;

    var represented = new HashSet<string>(lastOrderRows);

    foreach (var e in priorExec.Values)
        if (e.Item3 != null)
            represented.Add(e.Item3.Id);

    return priorOrders.IsSubsetOf(represented);
}
```

Replace the return at 1437 with

```csharp
if (!seedOrders.IsSubsetOf(represented))
    return false;

priorOrders.UnionWith(seedOrders);
return true;
```

Replace `NewDrillRow()` with

```csharp
private bool NewDrillRow(Order o)
{
    return pType == 4 &&
        (!priorOrders.Contains(o.OrderId) ||
         (priorTerms.TryGetValue(o.OrderId, out var old)
            ? !SameExecutionOrder(old, new OrderObservation(o))
            : !IdleOrder(new OrderObservation(o))));
}
```

After the execution enumeration at 521, still inside the monitor's `try`, add

```csharp
lastExecRows = ids;
```

At 4266–4268, count all current order IDs while retaining the duplicate historical veto.

```csharp
if (pType == 4 && !priorIds.Add(o.OrderId) &&
    priorOrders.Contains(o.OrderId))
    drillPrices[""] = double.NaN;
```

After the loop at 4275, still inside the `try`, add

```csharp
lastOrderRows = priorIds;
```

Change 1669 to

```csharp
if (type == 4 && (earlyFee || !HistoryComplete()))
    changed = true;
```

Change 3520–3522 to

```csharp
if (pType == 4 &&
    (!HistoryComplete() || drillTimeConflict ||
     earlyFee || !SameDrillSetup()))
    return false;
```

The distinction between a missing historical row and contradictory terms is useful here. An intact temporary disappearance can recover before the next authorization or commitment. A missing historical row alone should not disable continued supervision of an already established micro.

The correction preserved the inherited R124 and R126 temporary-removal controls.

It blocked all demonstrated incomplete-history submissions and verified commitments. All 16 unchanged reappearances dispatched the timed FPX. All 16 changed reappearances retained the ownership veto.

### 2.3 MEDIUM, with HIGH entry consequences — Idle inventory comparisons have three remaining gaps

**Lines 185–208, 214–267, 270–282 and 4847–4857.**

#### A. Initial OCO availability remains an unlimited exception

`SameExecutionOrder(..., true)` accepts any OCO while the original observation has an empty OCO.

The first nonempty value is never retained.

I exercised an initially empty historical execution attachment that acquired OCO `A`, passed an idle audit, then changed to `B`.

All 16 scheduled variants entered. The empty-schedule variants also remained unheld.

I separately assigned an existing historical protective OCO to a previously empty historical market-entry attachment while its order row was absent. The flat audits accepted that collision.

The first availability can be ordinary delayed enrichment. A subsequent incompatible identity or collision requires inconsistent evidence.

Add beside the inventory fields

```csharp
private readonly Dictionary<string, string> learnedOco =
    new Dictionary<string, string>();

private bool LinkAgrees(OrderObservation old,
    OrderObservation link)
{
    if (link == null)
        return old == null || seedOrders.Contains(old.Id);

    if (old == null || !SameExecutionOrder(old, link, true) ||
        string.IsNullOrWhiteSpace(link.Id))
        return false;

    if (string.IsNullOrEmpty(link.Oco))
        return true;

    if (learnedOco.TryGetValue(link.Id, out var oco))
        return oco == link.Oco;

    if (string.IsNullOrEmpty(old.Oco) &&
        (!initialOrders.TryGetValue(link.Id, out var row) ||
         row.Oco != link.Oco))
        foreach (var other in initialOrders.Values)
            if (other.Id != link.Id && other.Oco == link.Oco)
                return false;

    learnedOco[link.Id] = link.Oco;
    return true;
}
```

Replace 190–194 with

```csharp
LinkAgrees(e.Item3, link);
```

The clean first-OCO and permitted detached-attachment controls remain available.

#### B. A verified historical commission amendment can disappear during idle operation

The initial fee is captured at 234–235. `PriorAllowed()` compares it at reservation. `IdleHistory(false)` never compares it.

I amended a historical commission, delivered an idle watchdog audit, restored the original commission and then delivered the scheduled bar.

All eight verified variants entered.

This requires a fee amendment or transient inconsistent fee evidence. The unverified calibration intentionally avoids querying historical commissions.

Extend the test at 236.

```csharp
else if (!IdleFill(id, e.Quantity, e.Price, link) ||
    (initialExec.TryGetValue(id, out var seedFill) &&
     seedFill.Item4 != PriorFee(e)))
    return false;
```

The experimental version retained the verified dispute at the idle audit and preserved all eight unverified controls.

#### C. The first rollover audit skips inventory validation

At 4848, the history check requires `botDate == lastEodDate`.

A primary bar establishing the next trading date therefore skips that check, then calls `Reconcile()` and saves the new date.

With the historical manual cancellation missing, all eight rollover variants advanced the durable date without HOLD. The unchanged controls also advanced.

A subsequent audit will detect persistent missing history. A temporary omission can disappear before then.

This is reachable through ordinary collection timing during a flat-account test.

Replace 4847–4848 with

```csharp
if (DrillOnly && validated && stateOk && !held &&
    !awaitingCash && !recoveryRequired)
```

Keep the existing checks and reconciliation call.

All eight disputed rollover controls then retained the prior date and established HOLD. All eight clean controls advanced normally.

### 2.4 HIGH consequence — Retired execution inventory is incompletely protected

**Lines 196–202, 240–267, 1414–1437, 1848–1854 and 3584–3585.**

R130 correctly stopped granting blanket authority to a retired signal.

However, retirement adds orders to `initialOrders` without adding their observed identities to the required inventory. Retired executions remain in `seenExecutions`, but the startup membership test covers only `initialExec`.

The fallback in `IdleFill()` also checks fewer terms than the saved terminal order observation.

I used a verified first micro followed by a second scheduled reservation.

| Dispute following retirement | V37 second entries |
|---|---:|
| Previously visible entry execution disappears | 8/8 |
| Previously visible cancelled stop disappears | 8/8 |
| Zero-fill retired entry row disappears | 8/8 |
| Retired execution attachment changes quantity | 8/8 |
| Attachment changes terminal state | 8/8 |
| Attachment changes OCO | 8/8 |
| Attachment changes average | 8/8 |
| Retired protective callback reports changed quantity and stop price | 8/8 |
| Clean second reservation | 8/8 |
| Retired commission amendment | 0/8, appropriate control |

The missing-row cases can arise from ordinary collection refresh. The amended terms and contradictory callback arguments require inconsistent evidence.

This especially affects ordinary repeated observations. Zero-fill retirement makes part of it relevant before successful calibration as well.

**Correction.** Extend the required inventory only with rows actually observed, preserving the existing allowance for callback-only evidence.

Add

```csharp
private readonly HashSet<string> retiredExecRows =
    new HashSet<string>();
```

At 198, require the retired attachment to agree with its saved terminal order.

```csharp
link != null && IdleOrder(link) && link.Name == f.Name &&
```

Following the execution validation at 237, add

```csharp
else if (seenExecutions.ContainsKey(id))
    retiredExecRows.Add(id);
```

After 242, add

```csharp
if (!retiredExecRows.IsSubsetOf(ids))
    return false;
```

After the order validation at 264, add

```csharp
else
    seedOrders.Add(a.Id);
```

After 1416, add

```csharp
if (!retiredExecRows.IsSubsetOf(beforeEntry))
    return false;
```

Replace 3584–3585 with

```csharp
foreach (var a in done)
{
    initialOrders[a.Id] = a;

    if (lastOrderRows.Contains(a.Id))
        seedOrders.Add(a.Id);
}

if (pType == 4)
    foreach (string id in lastExecRows)
        if (!beforeEntry.Contains(id))
            retiredExecRows.Add(id);
```

This uses the inspection sets introduced in §2.2.

Finally, following `!IdleOrder(atCallback) ||` at 1849, add

```csharp
quantity != atCallback.Quantity ||
stopPrice != atCallback.Stop ||
limitPrice != atCallback.Limit ||
```

The experimental correction withheld every disputed second reservation above and preserved all eight clean second reservations.

As in R130, a late dispute discovered after retirement can establish HOLD and prevent further entry. It cannot automatically reconstruct the previous recovery marker.

### 2.5 HIGH consequence — Idle account views and protective closing exposure can still be forgotten

**Lines 1824–1826, 2001–2035, 2110–2140 and 3785–3831.**

#### A. Flat idle callbacks can conceal nonflat account views

The new idle callback guard checks its signed arguments and supplied position object.

It does not sample `PositionAccount` or `Account.Positions`.

I delivered a flat position callback while one of those account views temporarily displayed exposure. I restored the account view before the next audit.

The empty-schedule tests remained unheld. All 16 scheduled account-view variants entered.

Position-view lag can occur through ordinary asynchronous delivery. Genuine unexplained exposure requires additional activity.

Add

```csharp
private bool IdleViewsAgree()
{
    try { return ReadExposure(true, true); }
    catch { return false; }
}
```

Extend the idle callback condition at 2004–2006.

```csharp
(SignedQuantity(marketPosition, quantity) != 0 ||
 SignedQuantity(position.MarketPosition,
     position.Quantity) != 0 ||
 !IdleViewsAgree()))
```

The existing `LoseOwnership("unexpected exposure while idle")` remains the response.

This is deliberately conservative if the position collection is temporarily unavailable.

#### B. A protective fill can precede application of its closing execution

The R130 correction uses `(pex || exitQty > 0)`.

A stop or target can already have reported Filled while both conditions remain false. The corresponding strategy execution has not yet been applied.

During that interval, opposite exposure sets `closeHint` but need not establish ownership loss. Later flat views and a genuine closing execution permit verified commitment.

I reproduced three variants on a protective stop.

| Opposite evidence | V37 verified retirements |
|---|---:|
| Separate signed position callback after protective Filled | 8/8 |
| Opposite `PositionAccount` during a pre-execution audit | 8/8 |
| Opposite `PositionAccount` during the protective order callback | 8/8 |

The calibration variants retained their markers through unverified economics. None established immediate ownership loss on these contradictions.

The ordering of the protective order report and execution is ordinary. A genuine opposite position requires another execution, erroneous exposure or inconsistent provider evidence.

**Correction.** Retain actual protective fill indications before sampling the position views.

```csharp
private bool protectiveFill;

private bool ClosingDrill =>
    pex || exitQty > 0 || protectiveFill;
```

Reset `protectiveFill` alongside `invalidHistory` in `SnapshotHistory()`.

After the guard at 335, add

```csharp
if (a.Signal == entryName &&
    (a.Filled > 0 || a.State == OrderState.Filled))
    protectiveFill = true;
```

Immediately after freezing `atCallback` at 1824, add

```csharp
if (pType == 4 && atCallback.Signal == entryName &&
    (filled > 0 || orderState == OrderState.Filled ||
     atCallback.Filled > 0 ||
     atCallback.State == OrderState.Filled))
    protectiveFill = true;
```

Before `FreezeCloseFills()` at 2112, add

```csharp
if (pType == 4 && signal == entryName && quantity > 0)
    protectiveFill = true;
```

Replace `(pex || exitQty > 0)` at 2017 and 3806 with `ClosingDrill`.

At 3810, use `foreign` directly within that closing guard.

The experimental correction established immediate ownership loss in all 48 disputed closing variants, including the unverified cases. All verified disputed reservations retained their markers.

The existing original-side lag controls still passed. The inherited provisional opposite-view controls before identifiable closing activity also retained their established behavior.

### 2.6 MEDIUM, with HIGH consequences if settings are mutable — Authorization can change before reservation

**Lines 77–81, 1218, 1234–1237, 1331–1337, 1472–1486 and 1676–1686.**

The R130 economics check correctly protects the values captured at reservation.

It does not establish that those are the values with which the scheduled run was enabled. `DrillSide`, stop and target similarly lack a startup comparison.

I changed individual settings after a successful startup and before the scheduled primary bar.

| Change | V37 outcome |
|---|---|
| Scheduled direction reversed | 8/8 entered in the changed direction |
| Stop changed from 40 to 400 ticks | 8/8 entered with the changed stop |
| Calibration settings changed to 1.88 and 0.94 | 8/8 entered and subsequently retired automatically |
| Empty schedule, `DrillOnly` switched off, ordinary entry decision supplied | 8/8 ordinary submissions |

The last probe supplied the ordinary entry decision directly. It demonstrates loss of suppression if such a signal exists.

**These require runtime property mutation.** I found no evidence that ordinary installed Simulation callbacks themselves change NinjaScript properties.

This is a qualification hardening requirement. It is distinct from the collection-refresh defects.

**Correction.** Establish the full run configuration in `ConfigureDrills()`.

Add

```csharp
private bool authorizedOnly;
private int authorizedSide, authorizedStop, authorizedTarget;
```

Immediately following 1334, add

```csharp
authorizedOnly = DrillOnly;
authorizedSide = DrillSide;
authorizedStop = DrillStopTicks;
authorizedTarget = DrillTargetTicks;
authorizedFee = VerifiedRoundTurn;
authorizedDebit = CashOnlyEntryPerMicro;
authorizedCost = CostPerMicro;
```

Remove the corresponding reservation-time recapture at 1481–1486.

Extend `SameDrillSetup()` after the account comparison.

```csharp
authorizedOnly && DrillOnly && !Funded && MaxMicros == 1 &&
DrillSide == authorizedSide &&
DrillStopTicks == authorizedStop &&
DrillTargetTicks == authorizedTarget &&
DrillTimes == authorizedDrillTimes &&
DrillHoldMinutes == authorizedHold &&
```

Keep the three existing economics comparisons.

At 1218, use

```csharp
if ((authorizedOnly || DrillOnly) && type != 4)
    return;
```

Use `(authorizedOnly || DrillOnly)` in place of the ordinary-entry `DrillOnly` operand at 1474 and include `authorizedOnly ||` before `DrillOnly` at 1686.

The experimental correction withheld all four changed-authorization scenarios.

The ordinary flat-account tests remain acceptable with the instructed fixed configuration and external verification that the row remains unchanged.

### 2.7 Remaining timing and economics limitations

The inherited R128 service interval controls still pass their expected outcomes.

| Operation | Service changes without callback delivery | Loss callback delivered |
|---|---:|---:|
| Entry | 16 submissions | 0 |
| Entry cancellation | 16 requests | 0 |
| Timed FPX | 16 requests | 0 |
| Verified retirement | 8 retirements | 0 |

A historical or current commission amendment during the last cached balance getter can also escape the preceding fee inspection.

These remain timing boundaries involving independently sampled platform services. Adding another unconditional service getter after the final account inspection simply moves the interval in which the account evidence can change.

I recommend retaining the existing service guards, seven protective quotes, connection-loss latch and continuous-supervision requirement.

The incorrect verified-zero limitation remains independently reproducible. A gross balance can be accepted before a later fee posting when the configuration incorrectly declares zero charges.

The December 15 receipt establishes $16.92 total charges over nine micros despite zero execution commissions. It does not prove the single-micro posting sequence.

### 2.8 Experimental correction qualification

I compiled the cumulative live corrections above, together with the funded correction in §3.3, in memory.

The corrected experimental version passed:

- Both complete callback suites, including all 360 permutations per build.
- R122, R124, R126, R128 and R130 in both callback builds.
- All 72 startup groups and 566 assertions.
- All seven supplemental suites, totaling 159 groups and 1,554 assertions.
- The historical delivery controls.
- All five evaluation comparisons and all six funded v10 file comparisons.

**Three inherited fixture adjustments were necessary.**

| Fixture | Adjustment |
|---|---|
| R93 §3.1 | Establish the intended verification fee before startup instead of changing it on an enabled run |
| R122 §3.8 | Accept refusal during the idle audit for unreadable or nonfinite historical fees |
| R130 §§2.2 C–D | Accept earlier refusal of verified historical fee changes and duplicate IDs captured before protective setup |

The R122 adjustment affects 16 cases and the R130 adjustment affects 40 cases. The original assertions expected the later reservation or setup stage to have been reached.

I preserved the intended adverse decisions and clean controls.

I also tested an initially more restrictive inventory correction that latched every temporary disappearance. It unnecessarily changed the R124 and R126 intact-removal controls. The §2.2 correction presented here permits recovery of unchanged history while requiring completeness at authorization and commitment.

### 2.9 Later qualification

Keep these separate from the current one-micro decision.

| Later case | Remaining concern |
|---|---|
| Multiple entry executions | Weighted lots, cancellation authority and cumulative terminal evidence |
| Multiple protective pairs | Independent identities, sibling attribution and actual surviving coverage |
| Partial FPX across distinct entry prices | Allocation of remaining protection |
| Account collection contention | Evidence missed during nonblocking capture |
| Worker lock contention | Mutable provider evidence during commitment checks |
| Concurrent callbacks | Evidence changing between authorization and dispatch |
| Provider reconnect | Completeness of replay remains unprovable |
| Competing actual closing executions | Protective, FPX and platform liquidation interaction |

The overnight 3 + 4 + 2 regression remains useful evidence for the earlier failure sequence. It does not qualify unrestricted multi-fill operation.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v37 change capable of altering the specified evaluation regression.**

The identifier is reachable. The new inventory, retirement, position and authorization routines do not participate in historical evaluation trading.

I regenerated the replay input from the local MNQ archive and exercised both v36 and v37.

| Configuration | V37 versus v36 | Experimental correction |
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

The inherited exactly-once historical execution assumption remains at 2607–2636. The duplicate-delivery controls reproduced the earlier behavior. Repeating a one-micro entry execution can double the ledger quantity and suppress the resulting trade row.

That pattern was absent from the verified historical replay. I would leave the evaluation accounting routine unchanged for this installation.

### 3.2 Funded v10 historical reference

All six v37 trade and payout files matched the corresponding fresh v36 outputs and archived receipts byte-for-byte.

| Run | Bars | Trades | Payouts | Result |
|---|---:|---:|---:|---|
| Strict through September 9, 2020 | 465,835 | 431 | 0 | COMPLETE |
| Strict through December 8, 2026 | 466,963 | 432 | 0 | FAILED at September 10, 2020 |
| Diagnostic full range | 2,670,437 | **3,163** | **45** | COMPLETE with exceptions |

I compared the diagnostic output directly with the supplied reference CSVs. All 37,956 shared trade values and 180 shared payout values agreed.

The four historical exceptions remain:

- September 10, 2020
- September 11, 2020
- October 23, 2020
- August 29, 2025

The strict full range remains incomplete.

### 3.3 Additional funded-only HIGH defect — Transient terminal contradictions can disappear before settlement

**Lines 1062–1099, 1110–1130, 1776–1818 and 2077–2095.**

The new R130 predicate correctly rejects all 22 disputed cases from that review.

A remaining distinction is that `item.SawFill` primarily protects zero-fill settlement. The comprehensive alias comparison runs at day settlement. Some conflicting evidence can appear during an earlier order or execution callback and disappear before that final comparison.

I exercised the same funded v10 boundary used in R130, with $4,370 of prior simulated profit, a $230 final simulated trade and a possible $500 simulated payout.

| Historical evidence | V37 | Experimental guard |
|---|---|---|
| Clean settlement | COMPLETE, $500 | COMPLETE, $500 |
| Terminal callback object temporarily displays a different average | COMPLETE, $500 | FAILED |
| Executed order's retained alias temporarily displays Cancelled | COMPLETE, $500 | FAILED |
| Retained terminal alias temporarily displays a different average | COMPLETE, $500 | FAILED |
| Cancelled order's alias temporarily displays Rejected | COMPLETE, $500 | FAILED |
| PartFilled report with zero cumulative fill | COMPLETE, $500 | FAILED |
| Retained alias temporarily changes quantity | COMPLETE, $500 | FAILED |
| Execution object temporarily displays Cancelled 0 | COMPLETE, $500 | FAILED |
| Closing execution timestamp precedes entry | COMPLETE, $500 | FAILED |
| Earlier cancelled order displays a fill during another terminal callback | COMPLETE, $500 | FAILED |
| Profit target executes through its supplied limit | COMPLETE, $500 | FAILED |

Both directions reproduced every result.

These require inconsistent historical provider evidence. None occurred in the reference replay.

For a funded successor, add after `FundedOrderFor()` at 1087

```csharp
private void RememberFundedConflicts()
{
    foreach (var o in fundedOrders)
    {
        if (!o.TerminalState.HasValue)
            continue;

        foreach (var a in o.Aliases)
            if (a.Quantity != o.Quantity ||
                (Terminal(a.OrderState) &&
                 (a.OrderState != o.TerminalState ||
                  a.Filled != o.Reported ||
                  a.OrderAction != o.Action ||
                  a.Name != o.Name ||
                  a.FromEntrySignal != o.Signal ||
                  a.Instrument != Instrument ||
                  a.OrderId != o.Id ||
                  (a.Oco ?? "") != (o.Oco ?? "") ||
                  (a.AverageFillPrice != 0 &&
                   (!Finite(a.AverageFillPrice) ||
                    o.Reported == 0 ||
                    (o.TerminalAverage != 0 &&
                     Math.Abs(o.TerminalAverage -
                         a.AverageFillPrice) > 1e-6) ||
                    (o.Settled &&
                     Math.Abs(o.Value / o.Executed -
                         a.AverageFillPrice) > 1e-6))))))
                o.EvidenceConflict = true;
    }
}
```

After `item.Reported = filled` at 1786, add

```csharp
if (orderState == OrderState.PartFilled &&
    (filled == 0 || filled == quantity))
    item.EvidenceConflict = true;
```

Call `RememberFundedConflicts()` immediately following the terminal block at 1812, inside the historical funded branch.

After `CheckFundedSettlement(item)` at 2084, add

```csharp
if (o.Name != entryName &&
    (time < entryTime ||
     (o.Name == "Profit target" &&
      o.OrderType == OrderType.Limit &&
      o.LimitPrice > 0 &&
      pSide * (price - o.LimitPrice) < 0)))
    item.EvidenceConflict = true;

RememberFundedConflicts();
```

The existing settlement predicate already rejects `EvidenceConflict`.

The experimental guard withheld all 20 disputed simulated payments and preserved both clean payments. All six funded v10 reference comparison files remained identical.

The guard is conservative about historical terminal alias convergence. Verify that assumption against installed Analyzer behavior before unrestricted funded qualification.

### 3.4 Inherited funded MEDIUM defect

**Lines 1282–1292 and 2077–2078.**

A synchronous historical execution delivered during the managed exit call can precede binding of `fundedFpx`.

I reproduced the `Unbound funded FPX` refusal in both directions.

This deliberately inherited limitation fails conservatively. A future correction should support provisional binding with mandatory managed-return reconciliation if the installed Analyzer exhibits this delivery sequence.

Neither funded finding blocks the evaluation-mode DEMO exercises.

## 4. Installation decisions

These decisions concern the strategy code alone.

| Activity | Unmodified v37 | Required first |
|---|---|---|
| **Historical regressions** | **YES** | No strategy correction for the prescribed comparisons. Preserve the strict funded failure and diagnostic distinction. |
| **Supervised flat-account tests** | **YES, conditional** | Empty schedule, fixed `DrillOnly=true`, independent exposure, cash and history checks. Apply the additional qualification restrictions below. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.6, compile an identified successor and complete its own installation, regressions and flat-account tests. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the live corrections, including verified historical fee and retired-inventory comparisons, then successfully calibrate and independently reconcile the actual fee postings. |

**V37 is preferable to v36 for the next installation.**

It closes every demonstrated R130 failure, preserves the evaluation results and improves historical funded settlement checks. The additional findings do not justify reverting to v36.

### 4.1 Flat-account qualification

An empty schedule with fixed `DrillOnly=true` provides no authored entry authority. That supports proceeding with supervised flat tests despite the remaining inventory and position-observation defects.

For the reviewed DEMO account, require:

- Independent confirmation of the $50,565.08 baseline.
- Independent verification of all nine historical orders, five executions and material terms.
- Flat positions, no working orders and exclusive strategy ownership.
- No unexplained historical OCO, attachment, cash or inventory change.
- Successful reconciliation for the current trading date.
- Two advancing successful audits after reconciliation, including after any rollover.
- The correct loaded module and new `FastEval50K` state folder.

Do not treat advancing heartbeats alone as proof of account-history continuity.

Keep the old `FastPass50K` class and its files intact as evidence. The separate class and folder do not establish cross-class exclusion.

### 4.2 Startup connection handling

The two December 15 records establish Connecting / Connecting notifications approximately 5.052 and 5.003 seconds after watchdog startup.

They do not establish the live connection-object values at notification time.

V37 retains first-timer verification at 4992–5031 and the empty-schedule-only deferral restriction at 5102–5107.

**I recommend no scheduled-start exemption on the supplied evidence.**

Keep Wednesday's installed v33 diagnostic observations separate from the successor's qualification. A scheduled calibration still requires a clean startup, completion of the first timer check, connected services, advancing successful audits and no intervening HOLD or ownership fault.

### 4.3 Calibration configuration

The planned configuration remains appropriate for a corrected and qualified successor.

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

I recommend `FastEval50K v38` in both identifying diagnostics for the corrected successor.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at 4708–4711. Attempts are recorded at 4783–4794 before entering the managed API at 4797–4798.

A null or throwing submission consumes an attempt. The exhaustion notice remains unchanged at 1975–1977.

| Remaining defect or limitation | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Discarded reservation evidence | Entry alongside unexplained activity | One additional authored micro alongside unrelated exposure |
| §2.1 Duplicate missed during callback capture | FPX dispatched despite disputed history | Competing closing execution and possible reversal |
| §2.2 Missing historical inventory | Entry or verified commitment with incomplete evidence | Unrecognized activity or a cleared recovery marker before reconciliation |
| §2.2 Unchanged historical order reappears | Ownership loss disables the timed FPX | Original micro remains open, potentially without effective protection |
| §2.3 A Historical OCO changes | Apparently healthy qualification against conflicting identity | Incorrect attribution of historical or subsequent activity |
| §2.3 B Transient historical fee amendment | Verified entry against disputed economics | Incorrect reconciliation and subsequent operation |
| §2.3 C Rollover inventory omission | Durable date advances against incomplete history | Misleading qualification and later authorization |
| §2.4 Missing retired entry evidence | Second reservation permitted despite an incomplete prior inventory | Two same-direction micros if a previously cancelled entry actually fills late and the new entry fills |
| §2.4 Changed retired protective or execution terms | Second reservation against disputed terminal evidence | Unrecognized reversal, surviving protection or another competing close |
| §2.5 A Idle account-view exposure | Temporary exposure ignored until independently observed again | New micro added to unexplained existing exposure |
| §2.5 B Protective closing interval | Verified marker clears after evidence of opposite exposure | Unrecognized reversed micro and potentially another reservation |
| §2.6 Changed direction or stop | Entry on unintended terms | A 400-tick stop represents $200 gross movement on one MNQ micro |
| §2.6 Changed fees or DrillOnly | Calibration automatically retires or an ordinary entry becomes possible | Further operation before charge reconciliation or an unintended trade during a nominally flat exercise |
| §2.7 Service loss after sampling | Entry, cancellation, FPX or retirement precedes loss notification | Surviving exposure, uncertain cancellation or competing exit |
| §2.7 Late commission amendment or incorrect verified zero | Incorrect verified settlement | Subsequent operation using an unreliable balance |
| §2.7 Competing protective execution | Protective fill and FPX both execute | Reversal by one micro with functioning OCO and reliable refusal evidence |

For one original long micro, one micro per closing execution, no independent platform liquidation and no subsequent reservation, the arithmetic remains:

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

The request ceiling is reservation-specific. It does not constrain unrelated account activity, independent platform liquidation or a subsequent reservation after premature retirement.

The planned 40-tick MNQ stop represents $20 of gross movement on the original micro. **The FPX ceiling provides no dollar-loss bound for surviving exposure or an unprotected reversal.**

## Conclusion

V37 is a correctly implemented improvement over v36. Its source, version identification, supplied compiler-input hash, direct log grammar and historical comparisons pass review.

I worked read-only, offline and without other agents. Experimental compilation, callback exercises, fixture adjustments and historical replays used anonymous memory. No workspace files were changed. The proposed corrections have not been compiled against the installed NinjaTrader assemblies.

**Required before calibration**

- §2.1 — Preserve malformed, duplicate and nonterminal reservation evidence.
- §2.2 — Require historical inventory continuity at authorization and commitment, and recognize unchanged returning historical orders.
- §2.3 — Retain historical OCO and verified fee disputes and audit inventory through rollover.
- §2.4 — Protect retired inventory, execution attachments and terminal callback terms.
- §2.5 — Inspect idle account views and retain opposite exposure during protective closing.
- §2.6 — Bind drill-only authority, direction, protective settings and economics at startup.

**Additionally required before ordinary observations**

- Successful supervised calibration and stopped reconciliation.
- Independent confirmation of actual single-micro charges and posting behavior.
- Appropriate verified fee settings established before enabling the observation run.

The additional funded-only HIGH correction in §3.3 should precede unrestricted reliance on funded historical settlement. The inherited funded MEDIUM item remains separate.

**RESULT: READY FOR DRILLS AFTER FIXES**