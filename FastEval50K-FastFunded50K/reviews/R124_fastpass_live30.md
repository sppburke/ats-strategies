# FastPass50K v33 — thirtieth live-mode review

**Prefer v33 to v32 for Wednesday’s installation. Approve v33 for historical regressions and supervised flat-account tests with an empty schedule. Withhold approval for the 18:30 calibration and ordinary one-micro observations.**

All R122 corrections were applied correctly. The historical evaluation and funded v10 replay results remain unchanged.

I found additional one-micro defects, including authorization following an observed connection failure, an FPX despite newly available closing cash, and premature recovery-marker retirement. Some require only ordinary asynchronous timing. Others require incomplete or contradictory provider evidence.

All strategy line numbers below refer to [FastPass50K_v33.cs](FastPass50K_v33.cs).

## 1. Verification of the delivered corrections

The SHA256 of the reviewed source is

```text
f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd
```

It matches `compile_SHA256SUMS` exactly, accounting for the original filename `FastPass50K.cs`.

The installed compilation receipt reports **zero errors, zero warnings, exit 0**, with a 161,280-byte output assembly. The SHA256 beginning `991E5B78B37A536D` identifies the installed DLL. Loaded-module verification remains necessary.

I reconstructed the complete v33 body from the v32 source and R122’s 26 C# blocks, including the specified field and tuple changes. The reconstruction matched byte-for-byte. The supplied unified diff also matches the actual source difference, and the harness archive passes its integrity check.

| R122 | Correction | V33 lines | Disposition |
|---|---|---:|---|
| §2.7 A | Require completed first check at all nine authorization gates | 786, 1224, 1233, 1239, 1266, 1274, 1446, 2268, 4350 | **Applied correctly** |
| §2.7 B | Close deferral eligibility before sampling, preserve saved loss, handle failed samples | 81–85, 4542–4585 | **Applied correctly** |
| §2.7 C | Restrict eligible event, tolerate getter failures, check bindings and reconnect eligibility | 4621–4674 | **Applied correctly** |
| §2.7 D | Resolve abandoned deferral and flush diagnostics without account lock | 734–739, 755–756 | **Applied correctly** |
| §3.1 | Refresh protective quote, exposure and closing evidence | 4339–4344 | **Applied correctly** |
| §3.2 | Repeat entry and liquidation clock checks | 1420–1423, 4345–4346 | **Applied correctly** |
| §3.3 | Compare complete contradictory entry observations | 3549 | **Applied correctly** |
| §3.4 | Exclude all previously managed entry references from disputed refresh | 4093–4101 | **Applied correctly** |
| §3.5 | Remember managed FPX ID loss before terminal acknowledgment | 3740–3745 | **Applied correctly** |
| §3.6 A | Record protective disputes requiring independent evidence | 441, 3729–3738, 3747–3754 | **Applied correctly** |
| §3.6 B | Veto absent or managed protective refresh | 3995–4000 | **Applied correctly** |
| §3.7 | Check historical OCO reuse | 235–239 | **Applied correctly** |
| §3.8 A | Freeze historical commission and handle unreadable fees | 145–148, 288–293, 1338–1341 | **Applied correctly** |
| §3.8 B | Detect amendments and inhibit entry and commitment | 329–332, 1430, 3172–3173 | **Applied correctly** |
| Identifier | Identify v33, module and effective Calculate | 663–665, 2671–2673 | **Applied correctly** |

The expected identifying message is

```text
FastPass50K v33, module <GUID>, Calculate=OnBarClose
```

There is one DataLoaded `Print()` and one live `Note()` immediately before `startup`.

All 29 NinjaScript properties, persistent format 9, FPX ceiling and exhaustion notice remain unchanged.

### 1.1 Log compatibility

**No existing message changed except the two intended candidate substitutions.**

I accounted for all 708 v32 string literals among the 714 v33 literals, including the relocation of the saved connection-loss fragments.

The six additions comprise two `?` fallback values, an empty dictionary key and repeated uses of existing diagnostic fragments.

The only newly possible ordinary diagnostic values occur in the existing connection-update message.

```text
connection update Status=<status>, PriceStatus=<status>, PreviousStatus=<status>, PreviousPriceStatus=<status>, live Status=<status-or-?>, live PriceStatus=<status-or-?>, deferred=<True|False>
```

I evaluated the archived v33 connection diagnostics directly against [the supplied grammar](evidence_1215/log_grammar.py).

| Check | Result |
|---|---:|
| Update messages | 86 |
| Clearance messages | 7 |
| Getter-failure messages containing `?` | 4 |
| Malformed lines | 0 |
| Event candidates | 0 |
| Trading forms | 0 |
| Forbidden normalized keywords | 0 |
| Embedded timestamps | 0 |

The v33 identifier also passed. Existing connection-loss and HOLD diagnostics retain their original wording and classification.

### 1.2 Independent qualification

I compiled the supplied strategy using Roslyn C# 7.3 with warnings treated as errors, the supplied simulated NinjaTrader services and memory-backed file operations.

I repeated the exercises with the cumulative experimental live corrections in §2 below.

| Exercise | Delivered v33 | Experimental corrections |
|---|---:|---:|
| Ordinary callback suite | 10,741 groups, 93,277 assertions | Same |
| Instrumented callback suite | 10,779 groups, 93,444 assertions | Same |
| Callback permutations | 360 per suite | Same |
| Startup suite | 72 groups, 566 assertions | Same |
| R122 ordinary | 472 groups, 4,648 assertions | Same |
| R122 instrumented | 472 groups, 4,648 assertions | Same |
| Seven supplemental suites | 159 groups, 1,554 assertions | Same |
| Historical evaluation configurations | 5 identical | 5 identical |
| Funded v10 trade and payout files | 6 identical to v32 | Same |

Both delivered callback logs and both R122 result logs matched their archived receipts byte-for-byte.

For the experimental corrections, I changed only the successful protective quote-count expectations from six to seven. The callback and R122 result logs again matched the archived receipts.

I also exercised 690 additional scenario runs per build, including diagnostic variants, adverse cases, independent refreshes and clean controls. These included simulations with the scheduled evening moved to **December 16 and the trading date to December 17**.

These exercises establish strategy decisions under the supplied service model. Actual Simulation callback ordering, Windows locking, competing executions and installed-module behavior remain machine qualification matters.

## 2. Remaining live defects

The following findings concern a scheduled one-micro drill, at most one protective pair, no split entry fill and available collection monitors.

### 2.1 HIGH — A failed connection observation can be forgotten after startup

**Lines 2267–2269, 3165–3168, 4345–4347 and 4614–4619. Ordinary timing, with a separate exceptional getter case.**

The first-check correction is effective. Subsequent authorization checks still call a Boolean `Connected()` that can return false without establishing `disconnected`.

The surrounding code sometimes merely abandons the current decision.

I reproduced these sequences.

| Sequence | V33 | Experimental correction |
|---|---:|---:|
| Price service unavailable at final FPX check, restored before next audit | 16 subsequent FPXs | 0 |
| Price service unavailable during zero-fill commitment, restored before next audit | 16 retirements | 0 |
| Final FPX connection getter throws, subsequent observation succeeds | 16 subsequent FPXs | 0 |

In the throwing case, ordinary HOLD was established. That HOLD deliberately permits supervision of existing exposure and therefore did not prevent the later FPX.

The first two cases require a transient service change with delayed connection-event delivery. They do not require a fabricated order or execution report. The third requires an exceptional adapter or platform condition.

The same getter exception during a later flat audit can leave a generic watchdog HOLD without the connection-loss latch.

**Correction.** Rename the existing `Connected()` method at 4614 to `BoundServicesUp()`, retaining its body. Insert this wrapper immediately above it.

```csharp
private bool Connected()
{
    bool up;
    try { up = BoundServicesUp(); }
    catch (Exception) { up = false; }

    if (!up && liveStarted && !terminating && !BacktestChain &&
        connectionCheck == ConnectionCheck.Complete &&
        !disconnected)
        ConnectionLost("order or price connection unavailable");

    return up;
}
```

Leave the special first-check settlement and connection-event handling intact.

The experimental correction latched all three adverse sequences and retained the original startup-suite behavior.

### 2.2 HIGH — The sixth quote can invalidate the preceding cash observation

**Lines 4331–4351. Ordinary asynchronous cash and market observations.**

R122 §3.1 corrected the demonstrated fifth-quote timing case.

The new sixth quote is followed by exposure and closing-order inspections, but no additional cached cash check. A cache change preceding its corresponding account event can escape the authorization.

I established one protected micro with the entry debit already observed, then changed the cached balance to the completed stop balance during the sixth quote getter. Position and order views were still open.

| Circumstance | V33 disputed requests | Experimental correction |
|---|---:|---:|
| Initial timed exit | 16/16 | 0/16 |
| Retry following a clean refusal | 16/16 | 0/16 |

I also reproduced two verified-mode variants during the historical commission getter following the sixth quote.

- The market reaches the stop or target.
- The independent protective account row becomes Filled after the order snapshots have already been collected.

V33 submitted the FPX in all eight variants of each.

These are independent observation timings. The account cache, quote and order collection can advance before all corresponding callbacks arrive.

**Correction.** Use the final inspection helper in §2.8. Replace line 4346, preserving the continuation beginning with `closeHint`.

```csharp
!Connected() ||
DrillCashVeto() ||
(closes.Exists(c => c.Bracket && !c.Settled) &&
 !ProtectionSafe(remaining)) ||
(DrillCashVeto() | !ExposureAgrees(true) |
 !InspectClosing(remaining, out inspect,
     out accounted, true, false)) ||
!Connected() ||
PlatformWindow(sentAt = ChicagoNow()))) ||
```

This obtains another protective quote after the preceding historical inspection, then rechecks cash, exposure, closing evidence, connectivity and liquidation time. The extra inspection omits redundant historical commission getter calls.

I separately exercised a cash change and an independent protective fill during the added seventh quote. Both withheld dispatch. Successful inside-bracket dispatch and the inherited clean target-touch recovery remained available.

**Residual limitation.** The observations remain non-atomic. A price can still move after its final sample, including during the following cash or exposure checks. Further repetition alone cannot eliminate competing-fill risk. The correction closes the demonstrated windows while retaining supervised operation.

### 2.3 HIGH — Entry cancellation can escape newly available fill evidence

**Lines 2223–2269. Ordinary callback timing.**

The cancellation decision checks cash and exposure before the subsequent execution and closing inspections.

A newly available entry debit can arrive after those checks. A CashValue callback during the final connection getter can also set `drillMoneySeen` after `EntryEvidencePending()` has already been evaluated.

I reproduced the following.

| Sequence | V33 cancellation requests | Experimental correction |
|---|---:|---:|
| Entry debit event during final connection inspection | 16/16 | 0/16 |
| Cached entry debit during later historical fee inspection | 8/8 | 0/8 |

The managed entry still showed Working with zero cumulative fill.

A cancellation request does not itself establish a second entry. The problem is that the strategy acts after receiving evidence that the intended one-micro remainder may already have executed.

**Correction A.** Immediately after 2229 add

```csharp
if (pType == 4 &&
    (DrillCashVeto() || !ExposureAgrees(true) ||
     !InspectClosing(filledQty - exitQty,
         out inspect, out accounted, true, false)))
    return;
```

**Correction B.** Immediately before 2269 add

```csharp
if (pType == 4 &&
    (drillInvalidEvent || EntryEvidencePending()))
    return;
```

Retain the existing managed-handle, action, quantity, ID, terminal and connection checks.

### 2.4 HIGH consequence — An older entry object can forget its disputed terminal identity

**Lines 3584–3625 and 4093–4107. Incomplete or inconsistent provider identity.**

R122 §3.4 correctly excludes previously managed references when a qualifying dispute has already been recorded.

The earlier `FreezeEntry()` decision can still fail to classify the observation as requiring a refresh.

I exercised this sequence.

1. Establish a Working entry.
2. Bind a second managed object with the same ID.
3. Make the earlier managed object display Cancelled 0 with a missing or changed ID, outside the account collection.
4. Deliver a position observation.
5. Restore the earlier ID and use that object for the terminal account and managed reports.

V33 retired all 16 reservations. A related sequence involving an older shared Working object with a blank ID also permitted retirement.

The experimental correction retained the disputed reservations. The terminal cases released on independent matching terminal rows.

**Correction A.** Remove line 3604 from the terminal veto, leaving

```csharp
(!entryTerminalState.HasValue && Terminal(a.State) &&
 (BadDrillEntry(a) ||
  (entryIds.Count != 0 && !entryIds.Contains(a.Id)))) ||
```

`FreezeEntry()` already receives managed references and relevant account observations.

**Correction B.** Replace the reference test at 3609 with

```csharp
(accountRow || object.ReferenceEquals(a.Order, entryOrder)) &&
```

Preserve the following established-ID and blank-ID tests.

The confirmed ID and legitimate alias controls continued to pass.

### 2.5 HIGH consequence — A disputed older FPX shared with the account can authorize retry

**Lines 3740–3745 and 3827–3835. Inconsistent provider evidence.**

R122 §3.5 checks the current managed FPX. A previously managed FPX may remain the account-side object after another same-ID callback replaces `c.Order`.

I supplied the earlier object as the actual account row, temporarily removed or replaced its proven ID while it displayed Cancelled 0, and restored the ID before retry.

| Sequence | V33 retries | Experimental retries |
|---|---:|---:|
| Dispute before terminal acknowledgment | 16/16 | 0/16 |
| Dispute after terminal acknowledgment | 16/16 | 0/16 |
| Disputed account object subsequently disappears | 16/16 | 0/16 |

Independent matching terminal rows subsequently released one retry. Clean shared references also remained usable.

**Correction.** Replace line 3742 with

```csharp
(object.ReferenceEquals(c.Order, a.Order) ||
 (i >= accountStart && c.References.Exists(r =>
     object.ReferenceEquals(r, a.Order)))) &&
```

Keep the existing `BadLeg`, `BadFpxRow` and ID conditions.

This deliberately preserves the older standalone-return recovery behavior exercised by R98. The additional veto applies when that older reference also supplies account evidence.

### 2.6 HIGH — Independent protective corroboration remains incomplete

**Lines 3729–3770 and 3995–4002. Inconsistent provider evidence.**

R122 §3.6 correctly handles the specified current Working ID/OCO contradictions and settled current-handle contradictions.

The following additional transitions still permit the managed evidence to confirm itself.

| Sequence | V33 disputed FPXs | Experimental correction |
|---|---:|---:|
| Earlier managed protective reference loses its OCO while shared with the account | 16 | 0 |
| Working shared leg temporarily changes quantity, restores, then both legs cancel | 16 | 0 |
| Same sequence with changed order price | 16 | 0 |
| Earlier settled protective reference changes quantity while absent, then returns as the account row | 16 | 0 |

In the quantity and price cases the disputed action was an emergency FPX after the shortage interval.

**Correction.** Replace the loop at 3747–3754.

```csharp
foreach (var c in closes)
    if (c.Bracket && c.DrillTerms != null &&
        (c.Settled || (c.Ids.Count > 0 &&
         !string.IsNullOrWhiteSpace(c.Oco))) &&
        c.References.Exists(r =>
            object.ReferenceEquals(r, a.Order)) &&
        (BadLeg(c, a) || DrillLegConflict(c, a)))
        c.NeedsIndependentRow = true;
```

Retain the existing settled-observation machinery and the independent-row gate at 3997.

The independent terminal shortage controls released correctly. The earlier-reference restoration controls from R99 also remained intact.

### 2.7 HIGH consequence — Exposure and historical identity evidence can escape retention

These three cases concern account evidence beyond the normal dedicated-account sequence.

#### A. Foreign exposure observed only during capture

**Lines 3414–3439 and 3562–3573. Requires unrelated account activity or inconsistent position evidence.**

A nonzero position in another instrument sets `foreign` and `closeHint`. An observation made through `CaptureDrillViews()` can return before the ownership-loss decision. `drillPositionSeen` currently ignores that foreign position.

If the position disappears before ordinary inspection, zero-fill commitment can proceed.

I reproduced 16 retirements. The experimental correction retained all 16.

Replace 3428 with

```csharp
foreign || strategy != 0 || account != 0 || direct != 0;
```

This is a dedicated-account integrity correction. A normally isolated MNQ rehearsal does not independently produce foreign exposure.

#### B. Historical order identity present only on an execution

**Lines 226–239 and 1310–1341. Incomplete historical inventory combined with ID reuse.**

The historical inventory derives order IDs and OCO groups from `Account.Orders`. Historical execution attachments can independently retain those identities.

I removed the historical entry order from that collection while preserving its original three executions and attached order. A new Cancelled 0 entry reused the historical order ID.

All 16 disputed reservations retired.

Immediately before 229 add

```csharp
foreach (var prior in priorExec.Values)
{
    var pastOrder = prior.Item3;
    if (pastOrder == null) continue;

    if ((!string.IsNullOrEmpty(a.Id) &&
         pastOrder.Id == a.Id) ||
        (!string.IsNullOrEmpty(a.Oco) &&
         pastOrder.Oco == a.Oco))
        drillPrices[""] = double.NaN;
}
```

Keep the existing historical order and OCO checks.

#### C. Amended historical executions outside the collection

**Lines 145–148, 295–374 and 1331–1341. Amended or inconsistent provider evidence.**

`priorExec` freezes the original values but does not retain the original execution reference.

I removed a historical execution, amended its price during a position callback, restored its price and returned it to the account collection. All 16 variants permitted the timed FPX.

Separately, amending the historical commission and removing that execution before settlement allowed all eight verified retirements.

The correction is included in §2.8 below.

For the supplied DEMO history, a missing execution or order remains independently significant even when its current cash consequence cannot be determined.

### 2.8 HIGH for dispatch, MEDIUM for verified settlement — Historical fee getters follow important final observations

**Lines 295–333, 1414–1423, 2914–2925 and 3863–3869.**

The new historical commission getter can execute after cash and position checks. It can also run after the order snapshots have been collected.

Besides the exit and cancellation cases already described, I obtained these results.

| Scenario | V33 | Experimental correction |
|---|---:|---:|
| Cached balance changes during the final entry historical fee inspection | 8 entries | 0 |
| Current execution commission changes during final historical inspection | 8 retirements | 0 |
| Cached balance changes during that final inspection | 8 retirements | 0 |

The commission amendment requires changed provider evidence. A late cache observation can arise independently of its CashValue event.

The entry case requires an unexplained balance movement before submission. The verified settlement cases require verified fee mode. Calibration with both fee settings at −1 does not invoke historical commission getters.

#### Correction A — Retain historical execution references

Extend both tuple declarations at 146 and 148 to

```csharp
Tuple<int, double, OrderObservation, double, Execution>
```

Append `e` as the fifth argument at 1341.

```csharp
new OrderObservation(e.Order), PriorFee(e), e);
```

Replace the `ExecutionsAgree()` declaration at 295 with

```csharp
private bool ExecutionsAgree() =>
    CheckDrillExecutions(true);

private bool CheckDrillExecutions(bool priorFees)
```

Immediately after the existing early return at 297, add

```csharp
foreach (var pair in priorExec)
{
    var frozen = pair.Value;
    var original = frozen.Item5;
    var priorOrder = original.Order;

    if (original.ExecutionId != pair.Key ||
        original.Quantity != frozen.Item1 ||
        !original.Price.Equals(frozen.Item2) ||
        (priorOrder == null ? frozen.Item3 != null :
         frozen.Item3 == null ||
         !SameExecutionOrder(frozen.Item3,
             new OrderObservation(priorOrder))))
        drillPrices[""] = double.NaN;

    if (priorFees && (!Finite(frozen.Item4) ||
        frozen.Item4 != PriorFee(original)))
        earlyFee = true;
}
```

Replace 329–332 with

```csharp
if (priorFees &&
    priorExec.TryGetValue(id, out var previous) &&
    !object.ReferenceEquals(e, previous.Item5) &&
    previous.Item4 != PriorFee(e))
    earlyFee = true;
```

This checks the retained original and separately checks replacement account objects. It avoids reading the same original commission twice per inspection.

#### Correction B — Separate the additional final inspection

Replace the method declaration at 3844 with

```csharp
private bool ClosingReady(int remaining, out bool inspect,
    out bool accounted, bool immediate = false)
    => InspectClosing(remaining, out inspect,
        out accounted, immediate, true);

private bool InspectClosing(int remaining, out bool inspect,
    out bool accounted, bool immediate, bool priorFees)
```

At 3868 use

```csharp
if (!CheckDrillExecutions(priorFees))
```

Keep the remainder of the existing body.

The existing callers retain historical fee checks. The additional final inspections can now revisit order and execution evidence without repeating those historical commission queries.

#### Correction C — Refresh entry authorization

Replace 1419–1423 with

```csharp
if (allowed && type == 4)
{
    double finalBalance = ReadCash();
    allowed = ValidCash(finalBalance) &&
        Math.Abs(finalBalance - preCash) <= 0.005 &&
        ExposureAgrees(true) &&
        InspectClosing(0, out _, out _, true, false) &&
        EntryWindow(type, date, true) &&
        Connected() && !BacktestChain &&
        State == State.Realtime &&
        DrillSettingsValid() &&
        DrillAccount == liveAccount.Name;
}
```

Keep the cash-sequence, early-fee, settings and managed-submission checks that follow.

#### Correction D — Refresh verified commitment

Immediately after 2924, inside the existing drill block, add

```csharp
if (VerifiedRoundTurn >= 0 && priorExec.Count != 0)
{
    CheckCommissions();
    current = ReadCash();

    if (!ValidCash(current) ||
        Math.Abs(current - expectedNetCash) > 0.005 ||
        !InspectClosing(0, out inspect,
            out accounted, false, false) ||
        !ExposureAgrees() || !AccountFlat() ||
        !CanCommit())
        throw new InvalidOperationException(
            "drill changed on final fee read");
}
```

Leave the final worker-lock sequence comparison and durable replacement unchanged.

All additional timing controls described above passed with the combined corrections.

### 2.9 Later qualification

Keep the following separate from Wednesday’s single-micro decision.

| Later case | Remaining concern |
|---|---|
| Multiple entry executions | Partial-fill sequencing, remainder cancellation and execution-weighted lots |
| Multiple protective pairs | Per-leg quantity, identity, OCO and attribution |
| Partial FPX across distinct fills | Identification of surviving protection |
| Account collection contention | Observations unavailable during nonblocking inspection |
| Worker contention | Platform-property access around final commitment and shutdown |
| Concurrent callbacks | The authorization decision and actual managed API call remain separate operations |
| Reconnection | Completeness of provider replay and independent reconciliation |
| Actual competing executions | Protective OCO, platform recovery and cancellation enforcement |

I would preserve the inherited clean target-touch recovery behavior. A temporary marketable target quote without additional contrary evidence does not prove execution.

I would also preserve the established behavior for legitimate ID aliases and restored standalone references where independent managed evidence exists.

## 3. `BacktestChain=true`

### 3.1 Evaluation regression

**I found no v33 change capable of altering the evaluation regression.**

The changed DataLoaded identifier at 663 is reachable. The historical branch at 784 returns before the live connection gate. The shutdown changes are guarded by `!BacktestChain`.

The live reservation, execution inventory, protective evidence and connection changes remain outside the historical trading engines.

I regenerated the primary input from the local MNQ archive and replayed all five evaluation configurations.

| Configuration | V33 versus installed-v3 reference | Experimental live corrections |
|---|---|---|
| Baseline | Identical | Identical |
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

### 3.2 Funded v10 reference

**The v33 changes also preserve the funded v10 chain.**

I independently reproduced all six trade and payout CSV hashes and compared the shared fields with the supplied funded references.

| Run | Result |
|---|---|
| Strict through September 9, 2020 | 431 trades, zero payouts, exact prefix |
| Strict through December 8, 2026 | Stopped after 466,963 bars at the incomplete September 10, 2020 session |
| Diagnostic full range | **3,163 trades, 45 payouts, zero shared-field differences** |

The full diagnostic comparison covered 37,956 trade values and 180 payout values.

The four required historical data exceptions remain September 10–11 and October 23, 2020, and August 29, 2025.

A full diagnostic match does not establish strict historical completion.

### 3.3 Inherited funded defects

The two funded issues from R91 §4.2 remain. I reproduced both with **FundedVersion=10 specifically**, including its $2,000 reserve.

**HIGH — Reused FPX identity can permit an unearned payout.** Lines 910–946, 957–961 and 1112–1119.

I constructed a funded account with $4,370 accumulated profit before a final $230 profitable trade. The first FPX was cancelled. A separate returned retry reused its ID without subsequent acknowledgment. The protective target then filled.

| Final evidence | V10 result |
|---|---|
| Retry reused cancelled FPX ID | COMPLETE, **$500 payout** |
| Retry had distinct ID without acknowledgment | FAILED, payout withheld |
| Distinct retry actually filled | COMPLETE, $500 payout |

Both directions reproduced the result.

For a funded successor, capture immediately before the managed FPX call

```csharp
int countBefore = fundedOrders.Count;
```

Immediately after assigning `fundedFpx` at 1118 add

```csharp
if (fundedOrders.IndexOf(fundedFpx) < countBefore)
    FailFundedRun("Reused funded FPX");
```

I tested this guard separately. It withheld the disputed payout while preserving the valid filled-retry control.

**MEDIUM — Synchronous historical FPX execution fails conservatively.** Lines 1113–1119 and 1784–1785.

An execution delivered inside the managed exit call can precede binding of `fundedFpx`. Both directions failed with `Unbound funded FPX`.

The funded successor needs provisional identity followed by mandatory return reconciliation if installed historical callbacks exhibit this ordering.

Neither inherited issue blocks the evaluation-mode DEMO installation. I would correct them before relying on a funded successor for unrestricted historical qualification.

## 4. Installation decisions for Wednesday

These decisions cover strategy code alone.

| Activity | Unmodified v33 | Required changes first |
|---|---|---|
| **Historical regressions** | **YES** | None for the evaluation comparisons and documented funded regression exercises. Preserve the strict funded failure and diagnostic distinction. |
| **Supervised flat-account tests** | **YES** | None with `DrillOnly=true` and empty `DrillTimes`. Require healthy services, successful audits, correct state rollover, manual handoff, shutdown and clean restart. |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.7, including the inspection and retained-reference support in §2.8 A–B. Compile and qualify the identified successor. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the calibration corrections and §§2.8 C–D, followed by successful calibration and independent fee reconciliation. |

**Install v33 over v32 at 16:00 CT if these are the available candidates.**

V33 removes v32’s broad startup exception, blocks live actions until the initial connection check completes, preserves the historical results and implements every previously requested correction.

The two December 15 starts still establish only that startup reported connected services and that a Connecting / Connecting loss was recorded approximately five seconds later. They do not establish the connection-object values when the original callbacks occurred.

For Wednesday’s flat tests, v33 can clear that exact early conflicting pair under its restricted conditions. A scheduled start remains deliberately ineligible for this exemption. If the same notification prevents scheduled startup, retain the immediate loss response.

After Wednesday’s 17:00 reopen, the expected trading date is **December 17, 2026**. My date-adjusted offline controls completed the rollover, manual handoff, shutdown, empty restart and scheduled trade sequences.

For a single successor incorporating all live corrections, I recommend **`FastPass50K v34`** in both identifying diagnostics.

Retain the following calibration configuration once the strategy is qualified.

| Setting | Value |
|---|---:|
| Reconciled baseline | $50,565.08 |
| Scheduled Chicago bar | 18:30 |
| Direction | Long |
| MaxMicros | 1 |
| DrillOnly | True |
| Stop | 40 ticks |
| Target | 80 ticks |
| Hold | 10 minutes |
| CostPerMicro | 2 |
| VerifiedRoundTurn | −1 |
| CashOnlyEntryPerMicro | −1 |

A normally completed filled calibration must still produce the `commission unverified` HOLD and retain its recovery marker through stopped reconciliation.

**Passing Wednesday’s flat tests alone does not authorize the v33 calibration trade.**

## 5. Worst simulated DEMO outcomes with the FPX limit

The independent two-request ceiling remains effective at **4290–4293**. Lines **4357–4372** charge the request before entering the managed API. Null and thrown submissions consume an attempt. The exhaustion notice remains at **1696–1698**.

| Defect | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Forgotten connection failure | Authored exit or zero-fill retirement after observed service loss | Unrecognized exposure or competing closes following incomplete provider history |
| §2.2 Stale cash, quote or protective evidence | FPX competes with an existing protective execution | One reversed micro with functioning OCO and reliable refusal evidence |
| §2.3 Cancellation despite fill evidence | Cancellation races an actual entry fill | One unexpectedly open micro requiring independent recovery |
| §2.4 Older disputed entry | Recovery marker cleared before a delayed actual execution | One unrecognized micro, potentially followed by another reservation |
| §2.5 Older shared FPX | Retry following unreliable evidence of refusal | Two reversed micros if both FPXs and one protective leg execute |
| §2.6 Protective self-corroboration | FPX despite disputed protection | Reversed exposure, an unresolved surviving order or premature verified settlement |
| §2.7 A Foreign exposure | Zero-fill reservation retired despite unrelated account activity | Account exposure outside the strategy’s ledger |
| §2.7 B Historical order reuse | Ambiguous current order accepted against incomplete history | Unrecognized entry or competing protection if identity is genuinely confused |
| §2.7 C Detached historical execution | Timed FPX or verified retirement despite amended history | Exposure or account economics accepted against disputed evidence |
| §2.8 Entry and commitment timing | Entry after an unexplained cash change, or retirement after an amendment | Incorrect account baseline, fee attribution or subsequent sizing |

The following arithmetic assumes an original long micro, one micro per closing execution, no independent platform liquidation and no later reservation.

| Actual closing executions | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals and functioning protective OCO, at most one FPX executes. A competing protective execution can still reverse the position by one micro.

The planned 40-tick MNQ stop represents $20 of gross movement on the original micro. The request ceiling provides **no dollar-loss ceiling** for an unprotected reversal or surviving exposure.

A correctly configured empty-schedule flat test has no authored entry authority. Its remaining connection issues can invalidate qualification or leave incomplete diagnostics without independently establishing a position.

## Conclusion

V33 is the preferred Wednesday installation for regression and supervised flat-account qualification.

I would incorporate the remaining connection, authorization, identity and historical-evidence corrections into one successor before allowing the first exposed drill. Include the verified cash and commission corrections in that same build.

I worked read-only, offline and without other agents. All experimental compilation, simulated file operations and historical replays used anonymous memory. No workspace files were changed. The experimental corrections have not been compiled against the installed NinjaTrader assemblies. This review covers strategy code exclusively.

**Required fixes before calibration:** §§2.1–2.7 and §2.8 A–B.

**Additional fixes before ordinary verified observations:** §2.8 C–D.

**RESULT: READY FOR DRILLS AFTER FIXES**