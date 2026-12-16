# R106 — FastPass50K v29 twenty-sixth live-mode review

**Prefer v29 to v28 for tonight’s installation. Approve v29 for the evaluation regressions and flat-account exercises. Withhold approval for the first calibration trade and subsequent supervised observations.**

All eight R105 corrections were applied correctly. The evaluation regression remains intact. I reproduced additional one-micro defects, including premature removal of the recovery marker and an immediate FPX despite the newly retained submission deadline.

I worked read-only, offline and without other agents. All experimental source changes and additional tests were performed in memory. This review excludes the evening tools.

## 1. Verification of the delivered corrections

### Source and compilation

The SHA256 of `FastPass50K_v29.cs` is

```text
5fdb32ab7b989873014aba9575db603483c438317c058e0f793f757cab02921c
```

It matches `compile_SHA256SUMS` and the adjacent `../impl_v29/FastPass50K.cs` byte-for-byte.

I independently reconstructed the implementation from v28 and all 23 C# blocks in R105 §§3.1–3.8. The result matches every byte below the six-line introductory comment, including the two version substitutions.

The supplied diff matches the actual source difference. The harness archive passes its integrity check. All 29 NinjaScript properties, persistent format 9, the FPX ceiling and its exhaustion notice remain unchanged.

The supplied NinjaTrader 8.1.9.1 compilation receipt reports zero errors, zero warnings, exit 0 and a 154,112-byte output assembly. Its SHA256 beginning `1B10BD7E79F0C817` identifies the existing installed DLL. Loaded-build qualification remains necessary.

### Applied corrections

All strategy line numbers below refer to `FastPass50K_v29.cs`.

| R105 | Correction | v29 lines | Disposition |
|---|---|---:|---|
| §3.1 | Retain an unproven working entry ID | 3445–3447 | **Applied correctly** |
| §3.2 | Retain incompletely attributed early protection | 3425–3426, 3509–3514, 3544–3548 | **Applied correctly** |
| §3.3 | Detect conflicting current managed closing identities | 3531–3536 | **Applied correctly** |
| §3.4 | Retain settled protective OCO contradictions | 3550–3559 | **Applied correctly** |
| §3.5 | Check independent FPX refusal terms and refresh evidence | 3473–3482, 3561–3562, 3769–3772 | **Applied correctly** |
| §3.6 | Reject full-quantity PartFilled observations | 215–220, 1487–1492 | **Applied correctly** |
| §3.7 | Preserve the submission deadline and block disputed execution-time settlement | 135–136, 1236–1237, 1254–1255, 1830–1853, 2952–2956, 3037 | **Applied correctly** |
| §3.8 | Preserve early verified commission amendments | 137–138, 296–309, 1238, 1749–1752, 2933 | **Applied correctly** |
| Build ID | Identify v29, module and effective Calculate | 605–607, 2536–2539 | **Applied correctly** |

The expected diagnostic is

```text
FastPass50K v29, module <GUID>, Calculate=OnBarClose
```

There is exactly one DataLoaded `Print()` and one live `Note()` immediately before `startup`.

The remaining defects concern additional paths outside the specific R105 corrections.

## 3. `BacktestChain=true` — evaluation regression

**No change capable of altering the evaluation regression was found.**

The changed DataLoaded diagnostic is reachable. The new live observation, fee, identity and execution-time handling is excluded by the historical dispatch guards.

Relevant locations include 605–607, 632–647, 652–655, 718, 726, 775, 979, 997, 1028, 1457, 1620, 1712 and 4264.

### Independent historical replay

I regenerated the historical bar input from the local MNQ archive and replayed all five evaluation configurations. I also repeated them with the combined experimental corrections in §2 below.

| Configuration | v29 versus installed-v3 archive | Experimental corrections |
|---|---|---|
| Evaluation baseline | Identical | Identical |
| Documented extreme | Identical | Identical |
| Archived queue | Identical | Identical |
| Maximum cash-only setting | Identical | Identical |
| Installation queue, both fee settings 1,000,000 | Identical | Identical |

Each replay produced:

| Measure | Result |
|---|---:|
| Primary bars | 2,670,437 |
| Trading dates | 1,965 |
| Trades | 3,853 |
| Trade fields | 53,942 |
| Evaluation accounts | 2,368 |
| Passes | 958 |
| Session-end cancellations | 10 |

All five fresh v29 CSV hashes and all five experimental CSV hashes match the LF-normalized installed-v3 archive at `../install_1214/nt_chain_2.csv`.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The inherited historical funded-mode limitations remain outside this evaluation decision.

## 4. Installation decisions — strategy code alone

| Activity | Unmodified v29 | Required strategy changes first |
|---|---|---|
| **Evaluation regressions** | **YES** | None |
| **Flat-account tests** | **YES** | None. Use empty DrillTimes and qualify the installed build first |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.6 and §2.8, compile and qualify the successor |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding requirements and §2.7, then successfully calibrate and reconcile the actual fee model |

**V29 is preferable to v28.** It preserves the historical results and corrects the R105 cases while retaining the same FPX ceiling.

If the choice at 13:45 CT is restricted to those two builds, select v29 for the regressions and flat exercises.

If a successor can be prepared before installation, I recommend incorporating all eight corrections below together, assigning a unique `FastPass50K v30` identifier in both locations and qualifying that build once.

The evening installation deadline does not justify enabling exposure on an uncorrected candidate.

## 2. Remaining one-micro defects

### Independent qualification

I compiled v29 and the combined experimental corrections separately against the simulated API under C# 7.3 with warnings treated as errors.

| Test | V29 | Combined corrections |
|---|---:|---:|
| Ordinary harness | 9,013 groups, 73,885 assertions | Same |
| Instrumented harness | 9,051 groups, 74,052 assertions | Same |
| Callback permutations | 360 per suite | Same |
| Four supplemental suites | 65 groups, 708 assertions | Same |
| Complete archived callback logs | Byte-identical | Byte-identical |
| Additional variants | 800 | 800 |
| Disputed decisions in additional variants | **648** | **0** |

The additional cases used one micro, one entry execution, at most one protective pair and available collection locks. I varied direction, synchronous and asynchronous entry delivery, protective report order and fee configuration. The applicable cases included the simulated historical account records.

| Finding | Disputed v29 outcomes |
|---|---:|
| §2.1 Current entry identity | 112 |
| §2.2 Unattributed account evidence | 128 |
| §2.3 Protective attribution and settled terms | 232 |
| §2.4 PartFilled execution attachments | 48 |
| §2.5 Market orders sharing the protective OCO | 40 |
| §2.6 Entry clock and cutoff | 48 |
| §2.7 Duplicate and FPX execution timestamps | 24 |
| §2.8 Unreadable callback commission | 16 |
| **Total** | **648** |

These counts measure decisions under injected conditions. Several require inconsistent provider evidence. They do not establish the frequency of such reports on the installed Simulation connection or the number of competing orders that would execute.

**All 160 additional zero-fill cancellation variants retired the v29 recovery marker before a delayed actual entry execution.** The experimental corrections retained it in every case.

The following C# 7.3 patches are cumulative. I tested them together.

### 2.1 HIGH — The current entry handle can conceal an unproven identity

**Lines 1900–1915, 2098–2101, 3441–3463, 3620–3625.**

`KnownEntry()` accepts reference equality independently of the observed ID. The new §3.1 check therefore misses a working entry whose managed object temporarily acquires an unproven ID, including when the account collection contains that same object.

I also reproduced temporary changes to its quantity, action, name and Market type. Restoration before the timeout permitted cancellation, zero-fill retirement and subsequent loss of ownership of the delayed micro.

After a genuine fill, temporarily assigning the stop's established ID to the current entry handle also permitted a timed FPX.

**Correction.** Add after `KnownEntry()`.

```csharp
private bool ProvenEntryView(OrderObservation a)
{
    return KnownEntry(a.Order, a.Id) &&
        (pType != 4 || Terminal(a.State) ||
         string.IsNullOrWhiteSpace(a.Id) ||
         entryIds.Contains(a.Id));
}
```

Replace 3445–3447 with

```csharp
if (object.ReferenceEquals(a.Order, entryOrder) &&
    DrillId(a.Id) && !entryIds.Contains(a.Id))
    drillPrices[""] = double.NaN;

if (!entryTerminalState.HasValue &&
    (accountRow || object.ReferenceEquals(a.Order, entryOrder)) &&
    !ProvenEntryView(a))
    ObserveUnbound(a);

if (!entryTerminalState.HasValue && !Terminal(a.State) &&
    object.ReferenceEquals(a.Order, entryOrder) &&
    BadDrillEntry(a))
    LoseOwnership("entry identity changed before cancellation");
```

At 2099 replace `!KnownEntry(a.Order, a.Id)` with `!ProvenEntryView(a)`. At 3622 use `!ProvenEntryView(item)`.

The terminal-state exception preserves the inherited legitimate terminal refresh cases. Applying the stronger ID requirement indiscriminately broke 26 inherited checks during my first experiment.

### 2.2 HIGH — Entirely unattributed working orders and new terminal fills can disappear

**Lines 1234–1247, 3423–3427, 3509–3514, 3544–3548, 3655–3662.**

R105 correctly covers a missing name or missing signal. The following cases remain reachable during a current-instrument position callback.

- A Working, CancelPending or Unknown protective row has neither name nor signal.
- A new Filled protective row has no signal and an ID whose managed report has not arrived.
- Following Cancelled 0 on an FPX, a separate terminal Filled or Rejected row has that exact unique FPX name, an unproven ID and no signal.

After disappearance, v29 can cancel and retire the entry, dispatch a shortage FPX or issue the second FPX.

**Correction.** Retain the pre-reservation terminal order IDs separately from the execution IDs, allowing the accepted v3 history to remain excluded.

Add a field near 133.

```csharp
private readonly HashSet<string> priorOrders =
    new HashSet<string>();
```

Before 1234:

```csharp
priorOrders.Clear();
if (type == 4)
    lock (Account.Orders)
        foreach (Order old in Account.Orders)
            if (Terminal(old.OrderState) &&
                !string.IsNullOrWhiteSpace(old.OrderId))
                priorOrders.Add(old.OrderId);
```

Add before `BadFpxRow()`.

```csharp
private bool NewFillRow(Order o)
{
    return pType == 4 &&
        (o.Filled > 0 || o.OrderState == OrderState.Filled) &&
        !priorOrders.Contains(o.OrderId);
}
```

Replace 3509–3514 with

```csharp
if (o != null && (o.Name == entryName ||
    o.FromEntrySignal == entryName || DrillId(o.OrderId) ||
    !Terminal(o.OrderState) || NewFillRow(o) ||
    closes.Exists(c => c.Requested > 0 && c.Name == o.Name)))
    list.Add(new OrderObservation(o));
```

Replace the `unbound.Exists` condition at 3425–3426 with

```csharp
unbound.Exists(a => a.Signal == entryName ||
    a.Name != entryName))
```

At 3545 extend the account observation condition to

```csharp
(a.Signal == entryName || !Terminal(a.State) ||
 a.Filled > 0 || a.State == OrderState.Filled) &&
```

At 3656 begin the selection with

```csharp
if (!Terminal(o.OrderState) || NewFillRow(o) ||
```

Retain the existing continuation.

This deliberately treats unexplained nonterminal activity on the dedicated account as contrary evidence.

### 2.3 HIGH — Early protective identity and settled protective terms can be forgotten

**Lines 1983–2005, 3395–3412, 3550–3578, 3618–3638, 3826–3857.**

Two related cases remain.

1. Before the first managed protective report, an independent Working row shows the wrong closing action, another instrument or a different nonempty entry signal. Genuine reports then arrive for the same ID and correct terms. The earlier contradiction disappears and the timed FPX proceeds.
2. After both protective cancellations, a current managed handle or independent account row temporarily contradicts its settled identity, quantity, price or OCO completeness. Restoration or disappearance before the next audit permits an emergency FPX or verified retirement.

R105 §3.4 covers the conflicting nonempty OCO case specifically.

**Correction A.** Immediately before 3397:

```csharp
if (pType == 4 &&
    (item.Name == "Stop loss" ||
     item.Name == "Profit target") &&
    (item.Instrument != Instrument ||
     item.Action != RequiredAction(false) ||
     (!string.IsNullOrEmpty(item.Signal) &&
      item.Signal != entryName)))
    requireRefresh = true;
```

**Correction B.** Immediately after 3559:

```csharp
foreach (var c in closes)
    if (c.Bracket && c.Settled &&
        (object.ReferenceEquals(c.Order, a.Order) ||
         (i >= accountStart && c.Name == a.Name &&
          Proven(c, a.Order, a.Id))) &&
        (BadLeg(c, a) || DrillLegConflict(c, a)))
        ObserveUnbound(c.TerminalLeg, true);
```

Keep the existing R105 nonempty-OCO contradiction check.

The original clean protective acknowledgment, delayed attribution and legitimate identity restoration controls continue to pass.

### 2.4 HIGH consequence, provider-dependent — PartFilled one of one survives on execution attachments

**Lines 176–204, 282–295, 320–357, 1721–1729.**

I reproduced `PartFilled`, quantity one, filled one on:

- An independent execution attachment observed before the managed callback.
- An independent duplicate execution callback's attached order.
- A replacement account execution's attached order.

The ordinary order reports subsequently agreed. V29 submitted the timed FPX and permitted verified cleanup.

`RowMatches()` lacks the new full-quantity PartFilled check.

**Correction.** Insert into its rejection expression immediately after 183.

```csharp
(a.State == OrderState.PartFilled &&
 a.Filled == a.Quantity) ||
```

This preserves the inherited delayed nonterminal observations with possible cumulative quantities.

### 2.5 HIGH — Entry or FPX can share the protective OCO

**Lines 222–234, 2006–2010, 3344–3378.**

The Market-order OCO checks compare each order with its own previous observations. They permit a stable nonempty OCO that is also used by both protective legs.

I reproduced this on an entry, a filled FPX and a refused FPX followed by a retry.

A stable identifier shared across those different order roles undermines the assumed independence of the emergency close and protective pair.

**Correction.** After 227 in `DrillOrder()`:

```csharp
if (oco.Length != 0 &&
    closes.Exists(c => c.Bracket && c.Oco == oco))
    drillPrices[""] = double.NaN;
```

After 2009 in `Remember()`:

```csharp
if (pType == 4 && c.Bracket &&
    drillOco.ContainsValue(c.Oco))
    drillPrices[""] = double.NaN;
```

Both directions of discovery matter. The inherited consistent, distinct Market-order OCO controls still pass.

### 2.6 HIGH — A disputed timestamp can trigger an immediate exit, and submission time is recorded too early

**Lines 1131–1149, 1254–1257, 1315–1317, 1348–1350, 1822–1838.**

The first case is particularly important for tonight.

| Observation | V29 result |
|---|---|
| Entry submitted 15 December at 18:30, execution stamped 16 December at 15:36 | Immediate FPX, although the stored deadline remains 18:40 |
| Ninety-second delay before entry dispatch, invalid earlier fill timestamp | Fallback exit at 18:40 instead of 18:41:30 |
| Same delay, fill stamped 18:30 before actual dispatch | Timestamp accepted without the time-conflict HOLD |

The 15:36 timestamp belongs to the same trading date. Line 1826 calls `WantExit()` before the new timestamp dispute check. Retaining `liveExitDeadline` alone cannot withdraw that exit intent.

The second issue arises because `drillSent` precedes submission logging and the final gate checks. The existing entry window permits a bar age of up to 120 seconds.

**Correction A.** Replace the condition at 1822.

```csharp
if ((pType == 4 ? ChicagoNow() : ct) >= liveEntryCutoff ||
    date != pendingTradingDate)
```

Retain the existing body, trading-date check and R105 timestamp dispute handling.

**Correction B.** Change the signature at 1131.

```csharp
private bool EntryWindow(int type, DateTime date,
    bool dispatch = false)
```

Immediately before its successful return at 1149:

```csharp
if (dispatch)
    SetDrillDeadline(drillSent = now);
```

At 1316 use

```csharp
EntryWindow(type, date, true) && DrillAllowed();
```

Before 1349:

```csharp
if (type == 4) entryAge.Restart();
```

This reuses the final successful entry-window clock observation without introducing another clock query after the final exposure and cash checks.

The original 18:00 and 23:30 R105 disputes still use the submission deadline. The new 15:36 case also waits until that deadline. A legitimate fill following the simulated 90-second preparation delay receives its full ten-minute hold.

### 2.7 HIGH for verified observations — Repeated execution timestamps and FPX chronology remain unchecked

**Lines 373–385, 1764–1779, 1843–1854, 4061–4066, 4102–4128.**

With matching final cash and otherwise complete terminal evidence, v29 retired verified reservations in all three cases:

- A duplicate entry execution carried a timestamp four hours later.
- A duplicate closing execution carried a timestamp before entry.
- An FPX submitted at 18:40 executed according to its report at 18:31.

The third case passes the existing entry-before-exit test.

**Correction A.** Inside the duplicate execution branch at 1766, before the commission comparison:

```csharp
if (entryActive && pType == 4 &&
    drillRows.ContainsKey(executionId) &&
    ToChicago(time) != (prior.Name == entryName
        ? drillEntryTime : drillCloseTime))
{
    drillTimeConflict = true;
    Hold("changed execution time " + executionId);
}
```

**Correction B.** Add to `CloseState`:

```csharp
public DateTime Sent;
```

Allow `PlatformWindow()` to reuse a supplied clock reading.

```csharp
private bool PlatformWindow(DateTime? at = null)
{
    if (IsExitOnSessionCloseStrategy &&
        ExitOnSessionCloseSeconds > 0 &&
        (at ?? ChicagoNow()) >=
            liveSessionEnd.AddSeconds(-ExitOnSessionCloseSeconds))
        sessionHandedOff = true;
    return sessionHandedOff;
}
```

After `CloseState sent;` at 4102 declare `DateTime sentAt;`.

Replace the beginning of 4113 with

```csharp
(PlatformWindow(sentAt = ChicagoNow()) | DrillCashVeto() |
```

Preserve the existing non-short-circuit checks. Change 4127 to

```csharp
sent = new CloseState {
    Name = exitName,
    Requested = remaining,
    Sent = sentAt
};
```

After 1847:

```csharp
if (c.Requested > 0 && ct < c.Sent.AddSeconds(-2))
{
    drillTimeConflict = true;
    Hold("execution predates FPX request");
}
```

The inherited two-second tolerance remains in force for submission chronology.

The first unverified calibration already retains its marker after a fill. This additional settlement correction is mandatory before ordinary verified observations.

### 2.8 HIGH — An unreadable execution commission can disable supervision of the actual fill

**Lines 1747–1756, 1803–1816, 1866, 2989–2993, 4240–4257.**

The early account commission read is protected. The direct `execution.Commission` read inside `OnExecutionUpdate()` is still outside a local exception handler.

I supplied a genuine one-micro execution whose callback commission getter threw once. The execution subsequently became fully readable.

In all 16 variants v29 lost ownership before recording the entry quantity and did not submit the timed FPX. This occurred in calibration as well as verified mode.

**Correction.** Replace 1748.

```csharp
double commission = double.NaN;
try
{
    if (execution != null)
        commission = execution.Commission;
}
catch (Exception) when (entryActive && pType == 4)
{
    CommissionChanged(executionId);
}
```

Continue through the existing identity, quantity, execution and fee checks.

The experimental correction retained supervision of the actual micro, dispatched the appropriate timed close and withheld durable retirement.

### Qualification of these corrections

The combined experimental source passed standalone C# 7.3 compilation against separately compiled simulated services, both complete inherited suites, all four supplemental suites, the additional decision checks and all five historical replays.

I preserved the inherited recovery controls for legitimate aliases and restored standalone managed references, including clean FPX refusals.

**The experimental corrections have not been compiled against the installed NinjaTrader assemblies.** The simulated filesystem and callback driver cannot establish actual Windows locking semantics, NinjaTrader provider behavior or competing-fill outcomes.

### Later qualification

Keep these outside the one-micro approval.

| Case | Remaining qualification |
|---|---|
| Multiple entry executions | Partial fills, cancellation of the remainder, cumulative and weighted-price attribution |
| Multiple protective pairs | Separate OCO histories, quantities and terminal refreshes for each pair |
| Partial FPX across distinct lots | Residual protection and allocation |
| Collection contention | Missed transient observations when account monitors are unavailable |
| Worker-lock contention | Platform property access through `BadOlderEntry()` during final commit |
| Reconnection | Execution replay, amendments and independently confirmed settlement |
| Actual competing fills | Provider OCO behavior, reversal detection and recovery |

The overnight 3 + 4 + 2 harness results do not extend this approval to those cases.

## 5. Worst simulated DEMO outcomes with the FPX limit

The FPX ceiling remains effective. Lines 4077–4080 prevent a third request per reservation. Lines 4126–4137 charge an attempt before calling NinjaTrader. Null and thrown submissions consume the attempt.

The following assumes one original micro and one protective pair.

| Defect | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Entry identity | One unrecognized open micro after marker removal, or FPX against disputed identity | Exposure can survive into a later reservation or a competing close can reverse the position |
| §2.2 Unattributed evidence | Premature marker removal, shortage FPX against surviving protection, or disputed second FPX | Two reversed micros if both FPXs and one protective leg execute |
| §2.3 Protective attribution and terms | Emergency or timed close based on unreliable protective evidence, or incorrect verified retirement | Reversal or loss of the recovery record |
| §2.4 PartFilled attachment | FPX based on an inconsistent execution history | Competing liquidation and possible reversal if provider evidence is materially wrong |
| §2.5 Shared protective OCO | Unexpected cancellation of protection or an authored close | One unprotected original micro, disputed retry or reversal |
| §2.6 Entry clock | Immediate premature liquidation or an incorrectly shortened holding period | Competing close and reversal if protection also executes |
| §2.7 Execution chronology | Verified marker clears despite impossible execution timing | Incorrect reconciliation and subsequent trading against unreliable records. No additional order directly results |
| §2.8 Callback commission exception | One actual micro remains outside automatic exit supervision | Continued exposure past the intended deadline, potentially without effective protection |

For an original long micro, the signed arithmetic is unchanged.

| Closing fills | Final position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring an additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reports and functioning protective OCO, at most one FPX actually executes. Under those assumptions, a competing protective fill can reverse the original position by one micro.

The planned 40-tick MNQ stop corresponds to $20 gross movement on the original micro. It establishes no dollar ceiling on an unprotected reversal. The FPX request ceiling cannot constrain independent platform liquidation or exposure across subsequent reservations.

## Conclusion

Install v29 in preference to v28 if proceeding with installation qualification tonight. Keep the schedule empty through the flat-account exercises.

Before the first exposed calibration, apply §§2.1–2.6 and §2.8. Include §2.7 in the same uniquely identified successor if possible. Compile and qualify that successor against the installed assemblies, repeat both installed evaluation comparisons and complete the flat-account exercises.

Retain the $50,565.08 calibration baseline, one supervised micro and both fee settings at −1. A normally completed filled calibration must still produce `commission unverified` HOLD and retain its recovery marker through stopped reconciliation.

The strategy-code decision does not certify the separately reviewed operational prerequisites.

**RESULT: READY FOR DRILLS AFTER FIXES**