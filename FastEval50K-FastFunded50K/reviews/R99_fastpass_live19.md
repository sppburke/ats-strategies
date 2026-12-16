# R99 — FastPass50K v22 nineteenth live-mode review

**I would install v22 for the evaluation regressions and conditional flat-account tests. I would withhold the first calibration trade pending five corrections, and ordinary supervised observations pending those five plus one final-commit correction.**

All R98 corrections were applied correctly, including the exhaustion notice. The independent two-request FPX ceiling remains effective.

I found additional one-micro paths involving delayed, inconsistent or disappearing evidence. Some require contradictory provider observations. Their frequency on the actual Simulation connection is unknown.

All strategy line numbers below refer to [FastPass50K_v22.cs](FastPass50K_v22.cs).

## 1. Verification of the delivered source

I worked read-only, offline and without other agents. I used anonymous memory for compilation, simulated file operations, additional callback experiments and historical replays. No workspace files were changed.

### 1.1 Source identity

| Evidence | Independent result |
|---|---|
| V22 source SHA-256 | `2d59aa0d01f98889fe6c46b7283f15a6f6429463d4441eb0601e4a6814d84090` |
| `compile_SHA256SUMS` | **Exact match** |
| V21 source SHA-256 | Matches R98's reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 29 unchanged |
| Durable record | Format 9, unchanged |
| Harness archive integrity | Passed |
| Inherited harness inputs | Match the v21 archive |

The `1B10BD7E…` digest in `compile_receipt.txt` identifies the installed DLL. The separate compiler-input digest matches the exact v22 source reviewed here.

The receipt supersedes the outstanding installed-compilation qualification in `CHANGES.md` and `ANALYZER.md`. Verification of the subsequently loaded build remains necessary.

### 1.2 Applied corrections

I reconstructed v22 from the untouched v21 source, the 22 fenced C# blocks in R98 §3 and the two inline instructions. Every byte after the six header lines matches.

| R98 correction | Disposition | V22 lines |
|---|---|---|
| §3.1 Capture protective fills at audit entry | **Applied correctly** | 3611 |
| §3.2 Inspect earlier entry handles | **Applied correctly** | 3030–3040, 3048–3049 |
| §3.2 Include independent account entry rows | **Applied correctly** | 3066–3067, 3075–3079 |
| §3.3 Preserve early position callbacks | **Applied correctly** | 102, 1023, 1424–1434 |
| §3.3 Preserve discrepancies following open alignment | **Applied correctly** | 2910–2917 |
| §3.3 Veto cancellation and zero-fill retirement on position evidence | **Applied correctly** | 1830, 2717–2718, 3153–3154 |
| §3.4 Share cash movement detection | **Applied correctly** | 100, 1024, 2520–2552, 2563 |
| §3.4 Inspect cached cash during supervision and FPX authorization | **Applied correctly** | 3558, 3563, 3632 |
| §3.5A Retain preliminary execution identity and check detached executions | **Applied correctly** | 135–146, 172–189, 203–214, 1078 |
| §3.5B Validate independent FPX and earlier protective references | **Applied correctly** | 3273–3289 |
| §3.6 Announce second-refusal exhaustion | **Applied correctly** | 1394–1400 |

I found no unauthorized strategy change.

### 1.3 Independent qualification

| Test | Result |
|---|---:|
| Delivered-source ordinary suite | **5,231 groups, 37,140 checks, zero failures** |
| Delivered-source instrumented suite | **5,269 groups, 37,307 checks, zero failures** |
| Bracket permutations | 360 per build |
| R98-only cases against v21 | 240 passed, 456 expected failures |
| R98-only cases against v22 | 696 passed, 5,888 checks |
| Delivered-source evaluation replays | Four exact matches |
| Experimentally corrected ordinary suite | 5,231 groups passed |
| Experimentally corrected instrumented suite | 5,269 groups passed |
| Additional adverse variants | 584 premature actions prevented |
| Additional recovery and clean controls | 240 groups, 1,552 checks, zero failures |
| Experimentally corrected evaluation replays | Four exact matches |

Both delivered-source callback logs and both experimentally corrected logs matched their archived receipts byte for byte.

The experimental corrections below compiled together as C# 7.3 with warnings treated as errors against the simulated services. They have not been compiled against the installed NT assemblies.

## 2. FPX limit and additional experiments

The limit at 3525–3528 remains sound.

- Each authored FPX has positive `Requested`.
- The record is added at 3573–3574 before managed submission.
- `pex` is established before the managed call.
- Null and throwing submissions consume an attempt.
- Successful retirement clears the collection at 2767.
- No alternative live FPX submission bypasses this guard.

The inherited refusal, exhaustion, synchronous throw and reservation-reset controls passed.

The additional experiments used scheduled drills, one reserved micro, at most one managed entry execution, one intended protective pair and no collection contention. Where the entry execution was delayed, some experiments stopped at the premature decision before delivering it.

| Additional finding | V22 premature FPXs | V22 unnecessary cancellations | V22 premature retirements | Corrected |
|---|---:|---:|---:|---:|
| §3.1 Entry evidence and older identity | 16 | 80 | 48 | 0 |
| §3.2 Position evidence before full alignment | 64 | 0 | 0 | 0 |
| §3.3 Cash evidence | 88 | 0 | 0 | 0 |
| §3.4 Protective observations and references | 128 | 0 | 16 | 0 |
| §3.5 Execution identity | 128 | 0 | 0 | 0 |
| §3.6 Final commit | 0 | 0 | 16 | 0 |
| **Total** | **424** | **80** | **80** | **0** |

These are deliberately adverse parameter combinations across 39 scenarios. They are not estimates of incident frequency.

## 3. Remaining one-micro defects and corrections

The following patches are cumulative. I tested them together.

### 3.1 BLOCKER — Protective activity and independent entry identities can still permit false zero-fill decisions

**Lines 1614–1643, 1774–1795, 1814–1833, 2717–2724, 3030–3040 and 3153–3154.**

`drillPositionSeen` now correctly prevents cancellation and retirement after observed exposure. Other evidence can independently establish that the zero-fill assumption is unsafe.

I reproduced the following.

| Observation | V22 | Corrected |
|---|---:|---:|
| Working entry, both attached protective orders already reported | 16/16 cancellations | 0/16 |
| Protective execution queued ahead of the entry execution | 16/16 cancellations | 0/16 |
| Entry-side cached cash debit before entry execution | 16/16 cancellations | 0/16 |
| Both protective orders subsequently cancelled, entry reports Cancelled 0 | 16/16 retirements | 0/16 |
| Cached entry debit disappears before a later zero-fill confirmation | 16/16 retirements | 0/16 |
| Earlier entry handle acquires an unproven ID | 16/16 retirements | 0/16 |
| Earlier entry handle acquires an unproven ID or different name | 32/32 cancellations | 0/32 |
| Superseded entry reference acquires an unproven ID during an open trade | 16/16 timed FPXs | 0/16 |

The queued execution case is particularly significant. An actual closing execution has reached the strategy, but `ApplyExecutions()` cannot yet apply it against an absent entry execution. `RequestEntryCancellation()` can proceed while that execution remains queued.

The earlier-ID defect arises because `BadDrillEntry()` validates terms without validating the order ID, and cancellation searches retained evidence by its potentially changed name.

**C# 7.3 correction**

Replace line 102 with the following shared fields for §§3.1–3.3.

```csharp
private bool drillPositionSeen, drillCacheMoved;
private volatile bool drillMoneySeen;
private int openViews;
```

Replace line 1023 inside the existing lock.

```csharp
drillPositionSeen = drillCacheMoved = drillMoneySeen = false;
openViews = 0;
```

Add before `FreezeEntry()` at 3030.

```csharp
private bool EntryEvidencePending()
{
    if (pType != 4 || filledQty != 0) return false;

    if (drillPositionSeen || pending.Count != 0 ||
        closes.Exists(c => c.Bracket) ||
        unbound.Exists(a => a.Signal == entryName &&
            (a.Name == "Stop loss" || a.Name == "Profit target")))
        return true;

    return drillMoneySeen;
}

private bool BadOlderEntry()
{
    return pType == 4 && drillEntries.Exists(o =>
        !object.ReferenceEquals(o, entryOrder) &&
        (BadDrillEntry(new OrderObservation(o)) ||
         ((entryIds.Count != 0 || !string.IsNullOrEmpty(o.OrderId)) &&
          !entryIds.Contains(o.OrderId))));
}
```

Replace line 1830.

```csharp
(EntryEvidencePending() || BadOlderEntry() || filledQty >= pN ||
```

Replace lines 2717–2718.

```csharp
if (EntryEvidencePending() || BadOlderEntry())
    return false;
```

Replace lines 3153–3154.

```csharp
if (EntryEvidencePending())
    wait = drillPositionSeen ? "position before entry execution" :
        "possible fill before entry execution";

if (BadOlderEntry())
    wait = "earlier entry identity unresolved";
```

The cash evidence is supplied by §3.3. The account-only protective capture is supplied by §3.4.

I subsequently delivered the delayed genuine entry execution in the bracket and queued-close cases. The corrected strategy applied the fills without cancellation and completed the expected calibration HOLD or verified retirement.

A clean Working zero-fill entry remained cancellable. Restoring a genuinely valid earlier identity also permitted cancellation and retirement.

### 3.2 HIGH — Position evidence can regress before complete ledger alignment

**Lines 1424–1434 and 2908–2917.**

The R98 correction establishes `drillAligned` only when the complete ledger and all position views agree with the open micro.

That leaves an earlier interval uncovered.

I reproduced this sequence.

1. The entry reports Filled 1.
2. The execution callback is delayed.
3. All three position properties show the expected open micro during an audit.
4. They subsequently show flat during another audit.
5. The original open properties return.
6. The delayed entry execution arrives.
7. The deadline is reached with no closing execution yet delivered.

V22 submits FPX.

| Observation | V22 timed FPX | Corrected |
|---|---:|---:|
| All three views open, flat, then open before ledger alignment | 16/16 | 0/16 |
| Only some views established before regression | 16/16 | 0/16 |
| Opposite signed position appears before alignment | 16/16 | 0/16 |
| Open callback with matching strategy property, then flat properties | 16/16 | 0/16 |
| Ordinary initial position-delivery lag | 16/16 valid exits | 16/16 valid exits |

The distinction is whether a particular view has already demonstrated open exposure.

**C# 7.3 correction**

Use the `openViews` field and reset in §3.1.

Before 1431, inside the existing callback condition, add:

```csharp
if (q == pSide &&
    SignedQuantity(Position.MarketPosition, Position.Quantity) == q)
    openViews |= 1;
```

Replace 2915–2916.

```csharp
int nowOpen = (strategy != 0 ? 1 : 0) |
    (account != 0 ? 2 : 0) | (direct != 0 ? 4 : 0);

if ((openViews & ~nowOpen) != 0 || foreign ||
    (strategy != 0 && strategy != pSide) ||
    (account != 0 && account != pSide) ||
    (direct != 0 && direct != pSide))
    closeHint = true;

openViews |= nowOpen;
```

This preserves ordinary initial delivery lag. A previously established view disappearing, or an incompatible nonzero observation, prevents an automatic competing exit.

The delayed protective execution release controls passed.

### 3.3 HIGH — Cached cash can still lose closing evidence, and invalid cash can authorize FPX

**Lines 2520–2552, 2602–2605, 2732, 3558–3563 and 3632.**

There are four related gaps.

- The cache is inspected during supervision only when `remaining > 0`. A completed posting can precede the delayed entry execution.
- A cache return to `preCash` is discarded at 2548, even after the cache itself previously established an entry debit.
- `ReadCash()` returning zero or NaN bypasses the intended unavailable-cash behavior. Only a throwing getter produces the explicit HOLD and veto.
- The final cash check precedes the final market-price getter. A newly available closing posting during that getter escapes the decision.

I additionally tested a positive verified execution-commission model. Its first cached debit could exceed the entire verified round-turn charge without setting `closeHint`.

| Observation | V22 timed FPX | Corrected |
|---|---:|---:|
| Completed cached posting before delayed entry execution | 16/16 | 0/16 |
| Established cached debit followed by return to baseline | 16/16 | 0/16 |
| Cached cash zero | 16/16 | 0/16 |
| Cached cash NaN | 16/16 | 0/16 |
| Closing posting during final quote read | 16/16 | 0/16 |
| First debit exceeds positive verified round-turn charge | 8/8 | 0/8 |

**C# 7.3 correction**

Inside `ObserveDrillCash()`, immediately before 2524, add:

```csharp
if (Math.Abs(value - preCash) > 0.005)
    drillMoneySeen = true;

double maxDebit = CashOnly
    ? CashOnlyEntryPerMicro : VerifiedRoundTurn;
```

Replace 2527–2528.

```csharp
((CashOnly || maxDebit > 0) &&
 value < preCash - maxDebit - 0.005))
```

Add before `DrillCashVeto()`.

```csharp
private void DrillCache(double value)
{
    if (pType != 4 || !ValidCash(value)) return;

    lock (cashLock)
    {
        drillCacheMoved |= Math.Abs(value - preCash) > 0.005;
        if (drillCacheMoved) ObserveDrillCash(value);
    }
}
```

Replace 2548–2549.

```csharp
if (!ValidCash(cached))
{
    Hold("drill cash unavailable, verify exposure");
    return true;
}

DrillCache(cached);
```

Immediately after 2732, add:

```csharp
if (filledQty == 0) DrillCache(cash);
```

Replace 3632.

```csharp
if (remaining > 0 || filledQty == 0) DrillCashVeto();
```

Move the following existing condition from 3558 to immediately after the quote-dependent `ProtectionSafe()` call at 3559, before the remaining checks at 3561.

```csharp
DrillCashVeto() ||
```

Keep the final volatile `closeHint` comparison.

The corrected tests preserved the valid case where the entry cash event precedes a lagging cache. They also allowed a valid exit after an invalid cache recovered, with ordinary HOLD remaining latched.

**Qualification boundary.** I retained the inherited deliberate negative controls for incorrectly configured zero charges. The positive verified-fee bound above does not address that misconfiguration. An unknown first calibration debit can also remain ambiguous. Neither zero execution commissions nor the previous $8.46 entry debit establishes the round-turn charge.

Moving the cash read closes the demonstrated quote-read sequence. The final platform observations remain non-atomic.

### 3.4 HIGH — Protective cancellation evidence and independent protective terms remain incompletely checked

**Lines 1671–1698, 3081–3099, 3243–3248 and 3273–3308.**

The R98 correction checks earlier protective handles for terminal or uncertain states while the close remains unsettled.

It leaves several additional cases.

- An independent account row can show CancelPending or Unknown, then return to Working without verified terminal resolution.
- Cancelled 0 can disappear during a commission getter before the later inspection.
- An earlier protective reference can retain inconsistent price, order type, OCO or ID while the current handle and account row remain correct.
- Once the protective state is settled, conflicting earlier terminal references can escape retirement checks.

| Observation | V22 adverse result | Corrected |
|---|---:|---:|
| Earlier protective price, type, ID or OCO conflict | 64/64 timed FPXs | 0/64 |
| Earlier protective cancellation disappears during fee read | 16/16 timed FPXs | 0/16 |
| Account CancelPending or Unknown returns to Working | 32/32 timed FPXs | 0/32 |
| Account Cancelled 0 disappears during fee read | 16/16 timed FPXs | 0/16 |
| Earlier protective terminal state or ID conflicts through verified closure | 16/16 retirements | 0/16 |

**C# 7.3 correction**

In `FreezeCloseFills()`, immediately before 3081, add:

```csharp
if ((a.Name == "Stop loss" || a.Name == "Profit target") &&
    (filledQty == 0 || VetoCancel(a.State) || Terminal(a.State)) &&
    !closes.Exists(c =>
        c.Name == a.Name && c.Settled &&
        c.State == a.State && c.Executed == a.Filled &&
        Proven(c, a.Order, a.Id)))
    ObserveUnbound(a, VetoCancel(a.State));
```

Extend the `refresh` expression at 3243, before its existing final condition.

```csharp
(pType == 4 && match.Bracket && VetoCancel(item.State)) ||
```

Inside the existing reference loop, immediately before 3286, add:

```csharp
if (c.Bracket &&
    !object.ReferenceEquals(refOrder, c.Order) &&
    (BadLeg(c, view) || DrillLegConflict(c, view) ||
     (c.Settled && Terminal(view.State) &&
      (view.State != c.State || view.Filled != c.Executed))))
    wait = "inconsistent protective reference " + c.Name;
```

Retain the R98 FPX reference checks and the existing `ObserveUnbound()` handling.

The corrected release controls accepted a restored valid protective identity. They also completed the appropriate closure after matching terminal evidence resolved the cancellation observations.

This correction deliberately allows unresolved protective evidence to require independent intervention.

### 3.5 HIGH — Preliminary execution aliases and callback-only execution objects can escape validation

**Lines 138–146, 157–216, 1508–1555 and 1585–1592.**

R98 §3.5A correctly retains the first preliminary order observed for an execution ID.

The following additional cases remain.

1. A second preliminary row has the same execution ID, price, quantity, name, signal and action, but a different order ID. It disappears before the callback. Only the first identity is retained.
2. An execution callback arrives without an account execution row. The mutable execution object is never entered into `drillPrices`, so the later detached-object checks do not run for it.
3. A callback supplies an independently conflicting order ID. Reference equality permits `BindEntry()` to promote that ID to a proven alias.
4. A replacement execution can carry inconsistent entry terms, and a retained execution can acquire a different attached order.
5. A previously existing execution ID can be reused after its account row disappears, without the earlier `beforeEntry` check seeing the new assignment.
6. A whitespace entry order ID can be treated as an established ID.

| Observation | V22 timed FPX | Corrected |
|---|---:|---:|
| Second preliminary order ID conflicts | 16/16 | 0/16 |
| Callback-only execution already disagrees on price | 16/16 | 0/16 |
| Callback-only execution temporarily changes price | 16/16 | 0/16 |
| Explicit callback order ID conflicts with object ID | 16/16 | 0/16 |
| Independent execution entry changes to Limit | 16/16 | 0/16 |
| Detached execution becomes attached to a protective order | 16/16 | 0/16 |
| Earlier account-history execution ID reused | 16/16 | 0/16 |
| Whitespace entry order ID | 16/16 | 0/16 |

**C# 7.3 correction**

Add before `RowMatches()` at 138.

```csharp
private readonly List<Tuple<string, OrderObservation>> earlyAliases =
    new List<Tuple<string, OrderObservation>>();
```

Clear the collection beside `drillRows.Clear()` at 1078.

```csharp
earlyAliases.Clear();
```

In `RowMatches()`, add these conditions before 142.

```csharp
!string.IsNullOrWhiteSpace(a.Id) &&
(a.Name != entryName || !BadDrillEntry(a)) &&
```

After the existing `if (first == null)` block at 188–189, add:

```csharp
else if (first.Id != o.OrderId &&
    !seenExecutions.ContainsKey(id) &&
    !earlyAliases.Exists(x =>
        x.Item1 == id && x.Item2.Id == o.OrderId))
    earlyAliases.Add(Tuple.Create(id, new OrderObservation(o)));
```

Add to the failure condition immediately before 205.

```csharp
earlyAliases.Exists(x =>
    x.Item1 == p.Key && !RowMatches(x.Item2, s)) ||
```

Before 208, add:

```csharp
var attached = s.Execution.Order;
if (attached == null ||
    !RowMatches(new OrderObservation(attached), s))
    return false;
```

Immediately after 1510, before reading commission or logging, add:

```csharp
if (entryActive && pType == 4 && o != null &&
    !string.IsNullOrWhiteSpace(executionId) &&
    !seenExecutions.ContainsKey(executionId))
{
    if (!drillRows.ContainsKey(executionId))
        drillRows.Add(executionId, new OrderObservation(o));

    if (!drillPrices.ContainsKey(executionId))
        drillPrices.Add(executionId, price);

    if (beforeEntry.Contains(executionId) ||
        execution.ExecutionId != executionId ||
        execution.Quantity != quantity ||
        execution.Price != price)
        drillPrices[executionId] = double.NaN;
}
```

Immediately after `bool entering` at 1539, add:

```csharp
if (pType == 4 &&
    !string.IsNullOrEmpty(orderId) &&
    !string.IsNullOrEmpty(objectId) &&
    orderId != objectId &&
    !(entering
        ? entryIds.Contains(orderId) &&
          entryIds.Contains(objectId)
        : closes.Exists(c =>
            c.Name == name && c.Ids.Contains(orderId) &&
            c.Ids.Contains(objectId))))
{
    LoseOwnership("unproven execution alias " + executionId);
    return;
}
```

The genuine delayed preliminary alias controls passed when the second ID subsequently received independent callback proof. A clean execution without an account collection row also permitted the valid timed exit.

I preserved the earlier R96 recovery behavior for a mutable managed entry ID that is restored after a discrepancy.

### 3.6 HIGH for verified observations — Final commission inspection can invalidate the completed settlement check

**Lines 2485–2506, 2670–2701 and 2750–2755.**

`InstallState()` revalidates cash, closing orders, executions, exposure and flatness after flushing the temporary record.

It subsequently performs another `CheckCommissions()` at 2497.

That final call invokes execution commission getters. The remaining checks inside the worker locks inspect the cash sequence and internal readiness, without another account execution or order inspection.

I tested an otherwise complete verified protective closure with final cash and both terminal protective dispositions.

| Change during final fee inspection | V22 | Corrected |
|---|---:|---:|
| Retained entry execution price changes by one tick | 8/8 premature retirements | 0/8 |
| New conflicting account execution row appears | 8/8 premature retirements | 0/8 |

The second experiment introduces contradictory account evidence without delivering another strategy execution callback.

**C# 7.3 correction**

Immediately after 2497, before acquiring the worker locks, add:

```csharp
if (pType == 4)
{
    current = ReadCash();

    if (!ValidCash(current) ||
        Math.Abs(current - expectedNetCash) > 0.005 ||
        !ClosingReady(0, out inspect, out accounted) ||
        !ExposureAgrees() || !AccountFlat() || !CanCommit())
        throw new InvalidOperationException(
            "drill changed on final fee read");
}
```

Keep the existing sequence comparison and `CommitReady()` inside the locks.

The corrected experiments retained the marker and reported the state-write failure.

The planned unverified filled calibration cannot reach successful cash confirmation, so this particular filled-trade retirement correction becomes mandatory before verified observations.

As with FPX authorization, these rechecks reduce the observable race window. They cannot establish an atomic provider snapshot.

## 4. Worst outcomes on the simulated DEMO account

The following assumes one original micro, a single intended protective pair, the independent FPX request ceiling, and no unrelated liquidation activity.

| Defect | Immediate worst credible outcome | Conditional larger consequence |
|---|---|---|
| **3.1 Entry evidence and older identity** | A reservation retires as zero-fill with an unrecognized micro still open, potentially without confirmed protection. A redundant cancellation can interrupt recovery. An identity conflict can also permit a competing FPX. | A future reservation could add exposure if the earlier exposure remains invisible. Competing exits under the original reservation can reverse two micros. |
| **3.2 Position regression** | An already completed protective close is followed by an FPX, leaving one reversed micro. | Two reversed micros if both apparently permissible FPXs execute alongside the protective exit. |
| **3.3 Cash evidence** | A missed completed posting or invalid balance allows a competing exit, leaving one reversed micro and invalidating calibration evidence. | Two reversed micros under the same competing-fill assumptions. |
| **3.4 Protective observations** | FPX competes with an unresolved protective order, or verified retirement clears the marker with a protective disposition still disputed. | Two reversed micros with functioning OCO and two executed FPXs. A surviving order after retirement creates additional cross-reservation risk. |
| **3.5 Execution identity** | The ledger attributes a fill incorrectly or authorizes a close against unreliable evidence. The original micro can remain open or the account can reverse. | Two reversed micros if both FPXs and one protective execution compete. |
| **3.6 Final commit** | A clean durable record is installed despite an amended execution or additional unresolved execution evidence. The account can be misbooked or appear flat while a reversal remains unrecognized. | Subsequent reservations can act on incorrect history. The FPX counter cannot bound future reservations. |

### Reversal arithmetic

For an original long micro, assuming each closing request executes at most its requested quantity:

| Executed closing orders | Final signed position |
|---|---:|
| One FPX | 0 |
| Two FPXs | −1 |
| One protective execution and one FPX | −1 |
| One protective execution and both FPXs | **−2** |
| Both protective legs and both FPXs, if OCO also fails | **−3** |

Short entries are symmetric.

With reliable zero-fill refusal reporting, only one of the two FPXs can actually execute. That reduces the competing-exit outcome with functioning OCO to one reversed micro.

The configured 40-tick stop represents $20 gross movement on the original MNQ micro. It provides no guaranteed loss ceiling for a subsequently reversed, unprotected position.

The experiments establish strategy requests and observed settlement decisions. I did not demonstrate competing fills on the actual Simulation service.

Under the specified dedicated Simulation DEMO configuration, the consequences are simulated exposure, invalid measurements, disrupted observations and reconciliation work. I found no demonstrated route from these defects to a real-money account.

## 5. `BacktestChain=true`

**I found no v22 change reachable in the supported historical evaluation path that changes the evaluation regression.**

| Changed region | Historical evaluation effect |
|---|---|
| Additional position, cash and execution fields | Default initialization only |
| Entry preparation and evidence reset | Live branch selected at 872 |
| Second-refusal notice | Historical order branch returns at 1282 |
| Position observations | Historical position branch returns at 1422 |
| Execution identity checks | Historical execution branch returns at 1503 |
| Cash and durable-record changes | Live-only services |
| Protective observations and FPX authorization | Live watchdog and submission path only |
| Historical `ExitPosition()` | Unchanged |
| Historical execution accounting | Unchanged |

Realtime chain mode remains refused at 496–499.

### Independent full evaluation replay

I replayed **2,670,437 primary bars across 1,965 trading dates** from the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V22 baseline | 3,853 | 2,368 | 958 | 0 |
| V22 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V22 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V22 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

Every run reproduced all ten session-end entry cancellations.

The normalized complete CSV SHA-256 remained:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared all four archived v22 CSVs against the installed-v3 archive.

**No evaluation-engine correction is required.**

The inherited funded Analyzer limitations remain separate, including cancelled FPX identity reuse, synchronous execution before managed-return confirmation and the strict coverage failure on 10 September 2020.

## 6. Later qualification

The following cases remain separate from the one-micro corrections above.

| Case | Remaining work |
|---|---|
| Multiple entry executions | Partial-fill reporting, cancellation of actual remainders, per-fill evidence |
| Multiple protective pairs | OCO identity, legitimate replacement orders, ambiguous aliases and overlapping quantities |
| Partial FPX across different entry prices | Residual lot attribution |
| Overnight 3 + 4 + 2 pattern | Actual DEMO reconciliation and partial-exit qualification |
| Collection contention | Additional execution, order, position and cash observation tests under contention |
| Provider reconnect | Actual replay completeness, amendments and independent recovery |
| Competing fills | Provider acceptance, OCO enforcement and reversal recovery |

The inherited 32 overnight groups passed in both delivered-source builds.

I would preserve the existing clean target-touch recovery behavior. A temporary quote touch without other contradictory evidence does not independently establish execution.

I would also retain the existing FPX ceiling and exhaustion notice. Exhaustion can leave the original micro exposed indefinitely pending protective execution or independent recovery, but it cannot itself increase position size.

## 7. Installation prerequisites

I inspected the adjacent installation and rehearsal material read-only.

| File | Current finding |
|---|---|
| `../install_1215/target.env` | Correct v22 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. Installer line 23 will refuse it |
| `FastPass50K_v3_installed.cs` | Matches the installer's expected previous digest |
| `../rehearsal/fp_1_configure_v18.py` | Appropriate one-micro settings, placeholders outstanding |
| `../rehearsal/fp_2_press_ok_v18.py` | Corresponding settings and placeholders |
| `../install_1215/12_reconcile.txt` | Absent at review time |
| Supplied original rehearsal configuration | Still specifies 40 micros and automatic starting balance |

The installation window can proceed for regression qualification after staging the exact reviewed source.

Two procedural details deserve attention.

- Installer lines 124–125 retrieve and print Analyzer metadata. They do not enforce successful application of every requested parameter. Independently check the applied baseline and extreme settings, including `DrillOnly`, `DrillTimes`, `VerifiedRoundTurn` and `Funded=false`, before accepting the comparisons.
- `demo_reconcile.py` prints database order states and checks selected Control Center working states. Independently verify every terminal order disposition, including pending changes or cancellations. Its completion message alone cannot establish that history.

For the previously used DEMO account:

1. Preserve the v3 source, state, log, execution history and order history.
2. Reconcile all nine entry micros, nine exits and all three OCO groups.
3. Establish account-wide flatness, absence of outstanding orders, actual charges and final settled USD cash.
4. Use that cash consistently as the explicit `AccountStartBalance` in both rehearsal copies.
5. Establish a clean format-9 record before testing manual handoff.

For a corrected build, update the source digest, compiler receipt and distinguishing build text.

## 8. Installation decisions for Tuesday 15 December, 16:00 CT

| Activity | Unmodified v22 | Exactly what must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed source, verify the installed and loaded build, then perform the baseline and extreme installed comparisons with applied-settings evidence. |
| **Flat-account tests** | **YES, conditional** | Complete §7. Use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode, explicit starting cash and both fee settings at −1. Establish the clean baseline before manual handoff testing. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.5. Compile and hash the corrected source, repeat callback qualification and installed regressions, complete flat-account tests and demonstrate independent recovery authority. |
| **Ordinary supervised one-micro observations** | **NO** | Complete all preceding requirements and §3.6. Successfully calibrate, reconcile while stopped and configure independently established charges consistent with the observed posting model. |

I recommend incorporating all six corrections into the same next build. The combined experimental build passed the inherited qualification.

### Calibration settings

Retain the existing restrictions.

| Setting | Required value |
|---|---|
| Connection and account | Simulation, exact dedicated DEMO identity |
| Instrument | Active MNQ 03-27 |
| Series | One-minute Last, matching ETH templates |
| `BacktestChain` / `Funded` | `false` / `false` |
| `DrillOnly` / `MaxMicros` | `true` / `1` |
| `DrillTimes` | One explicitly selected Chicago time |
| `DrillSide` | Explicit `1` or `-1` |
| Stop / target / hold | 40 ticks / 80 ticks / 10 minutes |
| `VerifiedRoundTurn` | `-1` |
| `CashOnlyEntryPerMicro` | `-1` |
| `CostPerMicro` | `2` |

Require continuous supervision, an advancing successful heartbeat, demonstrated manual handoff and independently verified order control.

A completed filled calibration should result in flat exposure, reconciled closing orders, `commission unverified` HOLD and a retained recovery marker.

For subsequent observations, use the measured positive round-turn charge and entry debit if the cash-only model is independently established. Retain stopped reconciliation for ambiguous postings or commission amendments.

This assessment covers scheduled Simulation drills. Ordinary strategy-generated signals outside `DrillOnly` do not receive all of the `pType == 4` checks examined here.

## 9. Required fixes and final assessment

**R98 is fully implemented. The FPX limit and exhaustion notice work. The evaluation regression remains intact.**

Before calibration:

1. Treat observed protective activity, pending closing executions, cash movement and conflicting older entry identities as evidence against unsafe entry decisions.
2. Retain position regressions before complete ledger alignment.
3. Capture early and returning cached cash, reject unavailable cash and recheck after the final quote.
4. Preserve protective cancellation evidence and validate independent protective references through settlement.
5. Retain additional preliminary execution identities and validate callback-only executions and unproven aliases.

Before ordinary verified observations, additionally:

6. Revalidate settlement after the final commission inspection.

The proposed combined correction prevented all 584 additional adverse decisions, passed 240 additional recovery and clean controls, reproduced both complete inherited callback logs and preserved all four evaluation replays.

The 16:00 installation can proceed for regression and flat-account qualification once the staging and account prerequisites are satisfied. Keep exposure disabled until the relevant corrections are incorporated and qualified.

RESULT: READY FOR DRILLS AFTER FIXES