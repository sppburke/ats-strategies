# FastPass50K v31 — twenty-eighth live-mode review

**Prefer v31 to v30 for tonight’s installation. Approve v31 for the evaluation regressions and flat-account tests. Withhold approval for the first calibration trade and subsequent supervised observations pending the five corrections below.**

All five R108 corrections were applied correctly. The evaluation regression remains intact. I reproduced one further timing problem that requires no contradictory provider evidence, plus four problems involving incomplete or inconsistent evidence.

## 1. Verification of the delivered corrections

The SHA256 of `FastPass50K_v31.cs` is

```text
dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f
```

It matches `compile_SHA256SUMS` exactly. The source also matches `../impl_v31/FastPass50K.cs` byte-for-byte.

I verified the reconstruction from v30 using all nine R108 C# blocks, both scan substitutions and both build identifiers. Every byte below the introductory six-line comment matches. The supplied diff matches the actual source difference, and the harness archive passes its integrity check.

The installed compilation receipt reports **zero errors, zero warnings, exit 0**, and a 156,160-byte output assembly. The SHA256 beginning `1B10BD7E79F0C817` identifies the installed DLL. Loaded-build verification remains necessary.

All strategy line numbers below refer to `FastPass50K_v31.cs`.

| R108 | Correction | V31 lines | Disposition |
|---|---|---:|---|
| §2.1 | Wait for execution before scheduled drill exit | 4319–4322 | **Applied correctly** |
| §2.2 | Retain loss of a proven Working entry ID | 3528–3542 | **Applied correctly** |
| §2.3 | Historical terminal terms and new terminal evidence | 136–137, 1249–1259, 3557–3566, 3606, 3638–3641, 3760 | **Applied correctly** |
| §2.4 | Retain current managed FPX contradictions | 3662–3666 | **Applied correctly** |
| §2.5 | Detect shared OCO across distinct Market orders | 234–238 | **Applied correctly** |
| Build ID | Identify v31, module and effective Calculate | 617–619, 2597–2600 | **Applied correctly** |

The expected diagnostic is

```text
FastPass50K v31, module <GUID>, Calculate=OnBarClose
```

There is exactly one DataLoaded `Print()` and one live `Note()` immediately before `startup`.

**No other existing log message changed.** I compared all 696 string literals in order. The only differences were the two build identifiers.

All 29 NinjaScript properties, persistent format 9, the FPX ceiling and exhaustion notice remain unchanged.

### Correction to my previous review

R108's statement that the original callback logs remained byte-identical after the experimental corrections was incorrect. I independently reproduced the discrepancy documented in `SCENARIOS.md`.

| Original v30 expectation | Failures per v31 build | Assessment |
|---|---:|---|
| R97 managed refusal identity | 80 | Stronger retained veto is appropriate |
| R100 whitespace entry ID | 32 | Different diagnostic, cancellation and retirement still blocked |
| R105 purported clean history | 16 | Both terminal rows actually appeared after reservation |
| **Total** | **128** | **Explained** |

The maintained expectations are justified. None of these differences warrants reverting an R108 correction.

## 3. `BacktestChain=true` — evaluation regression

**No change capable of altering the evaluation regression was found.**

The DataLoaded diagnostic is reachable. The additional order inventory is populated during live submission. The remaining corrections are behind the existing live dispatch and callback guards.

Relevant locations include 617–619, 644–659, 664–667, 730, 738, 787, 991, 1009, 1040, 1452–1484, 1640–1647, 1680–1739 and 4379.

I independently regenerated the historical bars from the local MNQ archive and replayed all five configurations. I repeated them with the cumulative experimental corrections in §2.

| Configuration | V31 versus installed-v3 archive | Experimental corrections |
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

All ten fresh CSVs matched the LF-normalized installed-v3 archive at `../install_1214/nt_chain_2.csv`.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The inherited historical funded-mode limitations remain outside this evaluation decision.

## 4. Installation decisions — strategy code alone

| Activity | Unmodified v31 | Required strategy changes first |
|---|---|---|
| **Evaluation regressions** | **YES** | None |
| **Flat-account tests** | **YES** | None. Use empty DrillTimes and qualify the installed build |
| **First supervised one-micro calibration** | **NO** | Apply §§2.1–2.5 together, compile and qualify the successor |
| **Ordinary supervised one-micro observations** | **NO** | Same corrections, followed by successful calibration and independent fee reconciliation |

**Select v31 over v30** if those are the available installation candidates. V31 corrects the five R108 findings and preserves the historical results.

For a successor, use the unique identifier `FastPass50K v32` in both diagnostic locations. Repeat the installed evaluation comparisons and flat-account qualification on that exact build before exposure.

These decisions cover scheduled, supervised one-micro Simulation drills with `DrillOnly=true`. They do not extend to unrestricted strategy-generated trading.

## 2. Remaining one-micro defects

### Independent qualification

I compiled the strategy and experimental corrections under C# 7.3 with warnings treated as errors against separately compiled simulated services. I ran the callback and historical exercises entirely in memory.

| Test | V31 | Combined experimental corrections |
|---|---:|---:|
| Maintained ordinary suite | 10,349 groups, 89,173 assertions | Same |
| Maintained instrumented suite | 10,387 groups, 89,340 assertions | Same |
| Callback permutations | 360 per suite | Same |
| Six supplemental suites | 113 groups, 1,190 assertions | Same |
| Additional disputed decisions below | 256 | **0** |

Both unmodified v31 maintained callback output hashes matched their archived receipts.

The experimental quote correction requires updating the expected number of price reads in the R91–R94 fixtures. I changed those expectations in memory, retaining the underlying order-action assertions.

The additional exercises used the scheduled 18:30 Chicago reservation, one micro, at most one protective pair, the simulated historical account inventory and available collection monitors.

| Finding | Disputed v31 decisions | Evidence required |
|---|---:|---|
| §2.1 Stale final protective quote | 48 | Ordinary market movement and callback lag |
| §2.2 Early terminal entry contradiction | 48 | Inconsistent managed order evidence |
| §2.3 Historical order identity reuse | 96 | Inconsistent order history or reused ID |
| §2.4 Historical execution changes | 24 | Amended or reused historical execution |
| §2.5 Mutable reference acting as its own refresh | 40 | Earlier contradiction followed by restoration |
| **Total** | **256** | |

In 80 separate delayed-entry exercises covering the disputed zero-fill releases, v31 had already removed its recovery marker before delivery of the actual micro. The experimental corrections retained it in all 80.

The provider-dependent exercises establish strategy decisions under those inputs. They do not establish their frequency on the installed Simulation connection.

The following C# 7.3 corrections are cumulative.

### 2.1 HIGH — The final FPX authorization can reuse a stale protective quote

**Lines 4091–4142 and 4218–4225.**

This case requires no contradictory provider evidence.

The final quote is obtained at 4218. The strategy subsequently reads cached cash, queries the clock, reads cached cash again and checks exposure and closing evidence. The final `ProtectionSafe()` call reuses the earlier quote.

I reproduced the following ordinary sequence with both directions and both fee modes.

1. The scheduled deadline arrives with one genuinely protected micro.
2. The fourth quote is one tick inside the stop or target.
3. During a subsequent cash read, the market advances that one tick to the protective price.
4. Both protective orders still report Working and all position views still show one micro.
5. V31 submits FPX despite the now-marketable protective leg.

| Market movement | V31 FPX submissions | Experimental correction |
|---|---:|---:|
| During first cash read following the quote | 16/16 | 0/16 |
| During second cash read | 16/16 | 0/16 |
| During retry authorization | 16/16 | 0/16 |

The timing window is short. Its consequence is a possible competing close.

**Correction.** Immediately after the existing `!Connected() ||` at 4224, insert

```csharp
(pType == 4 &&
 closes.Exists(c => c.Bracket && !c.Settled) &&
 (!ProtectionSafe(remaining, false,
      quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk()) |
  PlatformWindow(sentAt = ChicagoNow()) | DrillCashVeto() |
  !ExposureAgrees(true) |
  !ClosingReady(remaining, out inspect, out accounted, true) |
  !ProtectionSafe(remaining, false, quote))) || !Connected() ||
```

Retain the existing continuation beginning with the `closeHint` check.

The non-short-circuit inspections preserve the checks for changes during the additional quote read. I separately tested a newly visible closing balance, flat position, protective fill and platform liquidation window during that read. Each withheld FPX.

Clean inside-bracket quotes still allowed dispatch. Clean target-touch recovery also remained available.

This reduces the observed timing window. Independent provider observations cannot guarantee an atomic dispatch decision.

### 2.2 HIGH consequence, provider-dependent — A terminal entry contradiction can disappear before its callback

**Lines 1956–1962, 3510–3547 and 3724–3729.**

R108 correctly addressed disappearance of a proven Working ID.

There is a separate interval when the managed entry has already become terminal but the corresponding strategy terminal callback has not arrived.

During cancellation, I exposed a managed `Cancelled 0` snapshot with each of the following changes during a position callback.

- An empty previously proven ID.
- An unproven replacement ID.
- Market type changed to Limit.

I restored the original terms and then delivered the genuine Cancelled 0 callback without an independent terminal account row.

V31 retired the reservation in all 48 exercises. `ProvenEntryView()` accepts the terminal reference, and the retained observation lacks the refresh requirement.

**Correction.** Insert the following continuation immediately after line 3528.

```csharp
(!entryTerminalState.HasValue && Terminal(a.State) &&
 (accountRow || object.ReferenceEquals(a.Order, entryOrder)) &&
 (BadDrillEntry(a) ||
  (entryIds.Count != 0 && !entryIds.Contains(a.Id)))) ||
```

Keep the existing continuation.

The corrected cases retained the marker until a matching independent terminal observation arrived.

### 2.3 HIGH, provider-dependent — Historical order identity can be reused without changing the four compared fields

**Lines 215–245, 1251–1259, 3557–3566, 3603–3608 and 3760–3766.**

The new historical inventory correctly checks terminal state, cumulative fill, quantity and average.

Consider this specific substitution involving the ninth historical order.

| Field | Historical manual order | Newly observed protective order |
|---|---|---|
| ID | Same | Same |
| State | Cancelled | Cancelled |
| Quantity | 1 | 1 |
| Filled | 0 | 0 |
| Average | 0 | 0 |
| Name | Manual | Stop loss or Profit target |
| Type | Limit | StopMarket or Limit |
| Signal | Empty | Empty |

`NewDrillRow()` excludes the replacement despite materially different identity and terms.

I also reproduced acceptance of a current entry, protective leg or FPX reusing that historical ID after the original row disappeared.

The 96 disputed decisions included zero-fill retirement, shortage and timed exits, and retries.

**Correction A.** Replace lines 3562–3565 inside `NewDrillRow()` with

```csharp
!SameExecutionOrder(old, new OrderObservation(o)));
```

The existing comparison helper already checks identity, instrument, signal, action, OCO, type, order prices and quantities.

**Correction B.** Immediately after the initial guard at 217, add

```csharp
if (priorOrders.Contains(a.Id) &&
    (a.Name == entryName || a.Signal == entryName ||
     DrillId(a.Id) || closes.Exists(c =>
         c.Requested > 0 && c.Name == a.Name)))
    drillPrices[""] = double.NaN;
```

The unchanged historical-order controls still passed.

### 2.4 HIGH, provider-dependent — Historical execution IDs exclude subsequently changed evidence

**Lines 266–298 and 1260–1273.**

`beforeEntry` stores historical execution IDs without freezing their economic or attached-order evidence.

A historical execution with the same ID and no current entry signal generally bypasses further inspection at 288.

I replaced a historical execution with a one-micro protective fill carrying the historical execution ID and an empty entry signal. The replacement was visible during a position callback, then disappeared.

All 16 variants submitted the timed FPX.

Separately, changing an existing historical execution price allowed verified retirement in all eight variants.

**Correction A.** Add beside the historical inventory

```csharp
private readonly Dictionary<string,
    Tuple<int, double, OrderObservation>> priorExec =
    new Dictionary<string,
        Tuple<int, double, OrderObservation>>();
```

After `beforeEntry.Clear()` add

```csharp
priorExec.Clear();
```

Replace line 1273 with

```csharp
if (!string.IsNullOrEmpty(e.ExecutionId))
{
    beforeEntry.Add(e.ExecutionId);

    if (type == 4)
        priorExec[e.ExecutionId] =
            Tuple.Create(e.Quantity, e.Price,
                e.Order == null ? null :
                    new OrderObservation(e.Order));
}
```

**Correction B.** Replace line 288 with

```csharp
if (beforeEntry.Contains(id))
{
    if (!ids.Add(id) ||
        !priorExec.TryGetValue(id, out var b) ||
        e.Quantity != b.Item1 ||
        !e.Price.Equals(b.Item2) ||
        (o == null ? b.Item3 != null :
         b.Item3 == null ||
         !SameExecutionOrder(b.Item3,
             new OrderObservation(o))))
        drillPrices[""] = double.NaN;

    continue;
}
```

The original five historical executions remained acceptable throughout the clean controls.

### 2.5 HIGH consequence, provider-dependent — A disputed managed object can supply its own terminal refresh

**Lines 3662–3666, 3722–3741 and 3995–4005.**

The R108 refresh corrections work when the subsequent account observation is independent.

However, `Account.Orders` can contain the identical mutable object used as the managed handle. Restoring that object can satisfy both sides of the refresh check.

I reproduced three cases.

| Sequence | V31 outcome |
|---|---|
| Proven Working entry ID disappears, returns, then Cancelled 0 on the same account object | 16 premature retirements |
| Refused FPX temporarily changes quantity to two, then returns to one on the same object | 16 retries |
| Filled FPX temporarily changes quantity, then returns to one before final cash | 8 verified retirements |

The concern is the earlier contradiction. Ordinary shared references without a contradiction remain acceptable.

**Correction A.** Insert immediately after line 3995 in the `entryRefreshed` expression.

```csharp
!(pType == 4 &&
  object.ReferenceEquals(entrySeen.Order, entryOrder) &&
  unbound.Exists(a =>
      a.Name == entryName && a.RequireRefresh &&
      (BadDrillEntry(a) ||
       (entryIds.Count != 0 &&
        !entryIds.Contains(a.Id))))) &&
```

**Correction B.** Immediately before the return at 3739, add

```csharp
if (found != null && item.RequireRefresh &&
    found.Requested > 0 && BadLeg(found, item) &&
    visible.TryGetValue(found, out var refresh) &&
    found.References.Exists(r =>
        object.ReferenceEquals(r, refresh.Order)))
    return false;
```

The corrected exercises subsequently released on independent matching terminal rows. The existing clean refusal and separate-return restoration controls passed.

This deliberately leaves a disputed reservation blocked if the adapter never supplies independent corroboration. Stopped reconciliation remains available.

### Qualification limits and later cases

The experimental corrections passed the simulated C# 7.3 compilation and callback exercises. They have **not** been compiled against the installed NinjaTrader assemblies.

Retain these separate qualifications for later.

| Later case | Remaining concern |
|---|---|
| Multiple entry executions | Partial fills, remainder cancellation and weighted prices |
| Multiple protective pairs | Individual OCO histories and quantity allocation |
| Partial FPX across distinct lots | Residual protection attribution |
| Collection contention | Observations missed while account monitors are unavailable |
| Worker-lock contention | Platform property access through `BadOlderEntry()` during final commit |
| Reconnection | Replay completeness and independent settlement |
| Actual competing fills | Provider OCO enforcement and reversal recovery |

The in-memory filesystem cannot establish actual Windows locking behavior.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at **4184–4187**. Lines **4234–4249** charge the attempt before invoking NinjaTrader. Null and thrown submissions consume an attempt. The exhaustion notice remains at **1623–1625**.

| Defect | Worst immediate outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Stale protective quote | FPX competes with an executing protective leg | One reversed micro with reliable refusals and functioning protective OCO |
| §2.2 Early terminal contradiction | Actual open micro after marker removal | Exposure outside automatic supervision, potentially surviving into another reservation |
| §2.3 Historical order identity reuse | Unrecognized entry exposure or FPX against surviving protection | Two reversed micros if both FPXs and a protective leg execute |
| §2.4 Historical execution changes | FPX despite an earlier protective execution, or incorrect account settlement | Reversed exposure or subsequent operation from disputed account economics |
| §2.5 Self-corroborating refresh | Premature retirement or second FPX following unreliable refusal evidence | Two reversed micros if both FPXs and one protective leg execute |

For one original long micro, assuming each authored close actually executes for one micro:

| Closing executions | Final signed position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring an additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals and functioning protective OCO, at most one authored FPX executes. A competing protective execution can still reverse the original position by one micro.

The planned 40-tick MNQ stop represents $20 gross movement on the original micro. There is no corresponding dollar ceiling on an unprotected reversal. Independent liquidation and later reservations are outside the FPX request ceiling.

## Conclusion

Install **v31 over v30** for regression and flat-account qualification.

Before tonight's first exposed drill, incorporate the five corrections above, identify the successor as `FastPass50K v32`, compile against the installed assemblies and qualify the loaded build.

Retain the $50,565.08 calibration baseline, one micro, 40-tick stop, 80-tick target, ten-minute hold and both fee settings at −1. A normally completed filled calibration must still produce `commission unverified` HOLD and retain its recovery marker through stopped reconciliation.

I worked read-only, offline, without other agents. No workspace files were changed. This review covers the strategy code exclusively.

**RESULT: READY FOR DRILLS AFTER FIXES — §§2.1–2.5**