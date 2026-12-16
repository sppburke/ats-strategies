# R107 — FastPass50K v30 twenty-seventh live-mode review

**Prefer v30 to v29 for tonight’s installation. Approve v30 for the evaluation regressions and flat-account tests. Withhold approval for the first calibration trade and subsequent supervised observations pending the corrections below.**

All eight R106 corrections were applied correctly. The evaluation regression remains intact. I reproduced five additional one-micro issues, including an early timed exit and premature removal of the recovery marker.

## 1. Verification of the delivered corrections

The SHA256 of `FastPass50K_v30.cs` is

```text
eca9d9710ddbb6f888e731515db49d04a68dbf45786ff64eaae7e9516c504973
```

It matches `compile_SHA256SUMS` exactly. The source also matches `../impl_v30/FastPass50K.cs` byte-for-byte.

I verified the reconstruction from v29 and all 26 R106 C# blocks, including the inline substitutions. Every byte below the six-line introductory comment matches. The supplied diff matches the actual source difference, and the harness ZIP passes its integrity check.

The installed compilation receipt reports zero errors, zero warnings, exit 0 and a 155,648-byte output assembly. The SHA256 beginning `1B10BD7E79F0C817` identifies the existing installed DLL. Loaded-build verification remains necessary.

All strategy line numbers below refer to `FastPass50K_v30.cs`.

| R106 | Correction | V30 lines | Disposition |
|---|---|---:|---|
| §2.1 | Current entry identity | 1948–1954, 2152, 3506–3518, 3708 | **Applied correctly** |
| §2.2 | Unattributed orders and new terminal fills | 134–135, 1245–1251, 3486–3487, 3544–3549, 3587–3591, 3621–3626, 3742 | **Applied correctly** |
| §2.3 | Early protective identity and settled terms | 3450–3458, 3628–3645 | **Applied correctly** |
| §2.4 | Full-quantity PartFilled execution attachments | 186–187 | **Applied correctly** |
| §2.5 | Shared Market/protective OCO | 232–234, 2060–2062 | **Applied correctly** |
| §2.6 | Entry dispatch clock, cutoff and timer | 1139–1140, 1158–1159, 1334–1335, 1367, 1858–1859 | **Applied correctly** |
| §2.7 | Duplicate execution times and FPX chronology | 388, 1795–1802, 1885–1889, 4147–4155, 4192, 4203–4206, 4217–4221 | **Applied correctly** |
| §2.8 | Unreadable callback commission | 1767–1776 | **Applied correctly** |
| Build ID | Identify v30, module and effective Calculate | 613–615, 2589–2592 | **Applied correctly** |

The expected diagnostic is

```text
FastPass50K v30, module <GUID>, Calculate=OnBarClose
```

There is exactly one DataLoaded `Print()` and one live `Note()` immediately before `startup`.

All 29 NinjaScript properties, persistent format 9, the FPX ceiling and exhaustion notice remain unchanged.

## 3. `BacktestChain=true` — evaluation regression

**No change capable of altering the evaluation regression was found.**

The changed DataLoaded diagnostic is reachable. The additional live order, execution, fee and timestamp handling is excluded from historical evaluation by the existing dispatch guards.

Relevant locations include 613–615, 640–655, 660–663, 726, 734, 783, 987, 1005, 1036, 1448–1476, 1632–1639, 1674–1731 and 4358.

### Independent historical replay

I regenerated the historical bars from the local MNQ archive and replayed all five evaluation configurations. I repeated all five with the cumulative experimental corrections in §2.

| Configuration | V30 versus installed-v3 archive | Experimental corrections |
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

All ten fresh CSVs match the LF-normalized installed-v3 archive at `../install_1214/nt_chain_2.csv`.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The inherited historical funded-mode limitations remain outside this evaluation decision.

## 4. Installation decisions — strategy code alone

| Activity | Unmodified v30 | Required strategy changes first |
|---|---|---|
| **Evaluation regressions** | **YES** | None |
| **Flat-account tests** | **YES** | None. Use empty DrillTimes and qualify the installed build |
| **First supervised one-micro calibration** | **NO** | Correct §§2.1–2.5, compile and qualify the successor |
| **Ordinary supervised one-micro observations** | **NO** | Complete the same corrections, then successfully calibrate and independently reconcile the fee model |

**V30 is preferable to v29.** It corrects all eight R106 findings, preserves the historical results and retains the FPX ceiling.

If today's installation choice is restricted to v29 and v30, select **v30** for regression and flat-account qualification.

If a successor can be prepared, incorporate the five corrections together and assign the unique identifier `FastPass50K v31` in both diagnostic locations. Qualify that exact build before exposure.

The observations covered here are explicitly scheduled, supervised Simulation drills with `DrillOnly=true`. Ordinary strategy-generated entries outside drill mode do not receive all the safeguards reviewed here.

## 2. Remaining one-micro defects

### Independent qualification

I compiled v30 and the combined experimental corrections separately under C# 7.3 with warnings treated as errors against separately compiled simulated services.

| Test | V30 | Combined corrections |
|---|---:|---:|
| Ordinary callback suite | 9,973 groups, 84,149 assertions | Same |
| Instrumented callback suite | 10,011 groups, 84,316 assertions | Same |
| Callback permutations | 360 per suite | Same |
| Five supplemental suites | 79 groups, 868 assertions | Same |
| Complete ordinary and instrumented logs | Byte-identical to archive | Byte-identical to archive |
| Additional decision cases | 296 | 296 |
| Disputed decisions in additional cases | **272** | **0** |

The additional cases used one micro, one entry execution where filled, at most one protective pair, the simulated historical account records and available collection locks.

| Finding | Disputed v30 decisions | Evidence required |
|---|---:|---|
| §2.1 Premature scheduled exit | 8 | Consistent callbacks with unusually delayed execution delivery |
| §2.2 Previously proven entry ID disappears | 32 | Incomplete provider identity |
| §2.3 Unattributed terminal orders and historical ID reuse | 88* | Incomplete or contradictory account evidence |
| §2.4 Current managed FPX terms | 104 | Contradictory mutable order evidence |
| §2.5 Market orders sharing OCO | 32 | Unexpected nonempty OCO assignments |

\*The primary §2.3 scenarios generated 96 disputed decisions. The totals across the five findings are 272 when counting those 96 and the other findings as 8, 32, 104 and 32 respectively.

The additional 24 controls covered clean FPX refusals and already-expired disputed entry timestamps.

**In all 80 additional zero-fill cancellation cases, v30 had removed its recovery marker before delivery of the delayed actual entry execution.** The experimental corrections retained it in every case.

These are injected strategy decisions. I have no evidence that the installed Simulation connection routinely produces the contradictory reports in §§2.2–2.5.

The following C# 7.3 corrections are cumulative.

### 2.1 MEDIUM — A provisional deadline can permanently request an early exit

**Lines 1865–1875, 2201–2207, 4301 and 4344–4351.**

This case requires no contradictory provider evidence.

I reproduced the following sequence.

| Chicago time | Observation |
|---|---|
| 18:30:00 | Submit the entry. Provisional deadline 18:40:00 |
| 18:30:15 | Entry order reports Filled 1 |
| 18:30:31 | Unresolved execution alarm and ordinary HOLD |
| 18:40:00 | Watchdog calls `WantExit()` |
| 18:40:01 | Delayed genuine execution arrives, stamped 18:30:15 |
| 18:40:01 | Correct deadline becomes 18:40:15, but FPX is submitted immediately |

The 18:30:20 fill variant behaves similarly.

R106 corrected the cutoff clock and submission deadline. A separate problem remains because `WantExit()` permanently latches the provisional deadline before the execution has established the actual holding period.

This requires an exceptional delivery delay for tonight's ten-minute hold. It is reachable through ordinary callback semantics.

**Correction.** Replace line 4301 with

```csharp
if ((pType != 4 || filledQty > 0) &&
    ChicagoNow() >= liveExitDeadline)
    WantExit("scheduled CT deadline " +
        liveExitDeadline.ToString("s", Inv));
```

Keep the existing entry alarm, cancellation, cutoff, connection-loss and protection-shortage paths.

The corrected cases waited until the genuine fill-based deadline. All eight disputed-timestamp controls still exited immediately when their fallback deadline had already expired.

### 2.2 HIGH consequence, provider-dependent — Loss of an established working entry ID can disappear

**Lines 1948–1953, 2151–2154 and 3502–3534.**

`ProvenEntryView()` explicitly accepts a blank ID. This supports initial identity assignment.

However, v30 also accepts a previously proven Working entry whose current managed ID temporarily becomes empty or whitespace during a position callback.

After restoration, the strategy can cancel at 31 seconds, accept Cancelled 0 and remove the marker. A delayed actual execution then arrives without an active reservation.

I reproduced this with the managed object both present and absent from `Account.Orders`.

**Correction.** Extend the beginning of the `veto` expression at 3520.

```csharp
bool veto = VetoCancel(a.State) ||
    (!entryTerminalState.HasValue &&
     !Terminal(a.State) &&
     object.ReferenceEquals(a.Order, entryOrder) &&
     entryIds.Count != 0 &&
     string.IsNullOrWhiteSpace(a.Id)) ||
```

Retain the existing continuation.

This requires a terminal refresh after loss of an established identity. The inherited legitimate initial blank-ID and subsequent binding cases still pass.

### 2.3 HIGH — New zero-fill terminal orders and changed historical rows can escape both scans

**Lines 1245–1251, 3544–3549, 3586–3591, 3621–3626 and 3741–3748.**

`NewFillRow()` deliberately selects new Filled orders and positive cumulative quantities. Two gaps remain.

- A newly encountered protective Cancelled 0 or Rejected 0 row has no entry signal and no established ID. It can disappear before the next audit. This includes a Cancelled 0 row carrying a nonzero fill average.
- A newly encountered Filled protective row carries the ID of a historical zero-fill order. Membership in `priorOrders` excludes it despite a changed terminal disposition and cumulative quantity.

I reproduced premature entry cancellation and retirement, emergency FPX against incomplete protective evidence, and timed FPX despite the contradictory historical ID.

An unreported sibling can still be live when the first observable protective evidence is a cancellation. The historical-ID case requires inconsistent provider evidence.

**Correction A.** Preserve the historical terminal terms alongside the existing ID inventory.

Add near 135.

```csharp
private readonly Dictionary<string, OrderObservation> priorTerms =
    new Dictionary<string, OrderObservation>();
```

After `priorOrders.Clear()` add

```csharp
priorTerms.Clear();
```

Replace the body of the existing terminal-ID condition at 1251 with

```csharp
{
    priorOrders.Add(old.OrderId);
    priorTerms[old.OrderId] = new OrderObservation(old);
}
```

**Correction B.** Replace `NewFillRow()` with

```csharp
private bool NewDrillRow(Order o)
{
    return pType == 4 &&
        (!priorOrders.Contains(o.OrderId) ||
         !priorTerms.TryGetValue(o.OrderId, out var old) ||
         old.State != o.OrderState ||
         old.Filled != o.Filled ||
         old.Quantity != o.Quantity ||
         !old.Average.Equals(o.AverageFillPrice));
}
```

Use `NewDrillRow(o)` at 3589 and 3742.

**Correction C.** Replace the observation condition at 3621–3626 with

```csharp
if (i >= accountStart &&
    !closes.Exists(c => c.Name == a.Name &&
        c.Acknowledged && Proven(c, a.Order, a.Id)))
    ObserveUnbound(a);
```

The preceding selection now excludes unchanged historical orders and retains new terminal evidence.

All inherited historical-account and legitimate zero-fill retirement controls passed.

### 2.4 HIGH — A transient contradiction on the current managed FPX can permit a retry

**Lines 1993–2004, 3551–3560, 3608–3613, 3647–3648 and 3885–3898.**

After the first FPX reports Cancelled 0, I temporarily changed its current managed handle during a position callback.

The six tested changes were:

- Quantity increased to two.
- Market type changed to Limit.
- Wrong closing action.
- Wrong contract.
- Wrong entry signal.
- A different unproven order ID.

The account refusal row was absent. Restoring the managed handle before the next audit allowed the second FPX.

R105 correctly checks independent FPX account rows. The current managed reference is still excluded from that particular retention check. `BadLeg()` can detect a persistent discrepancy during the subsequent audit, but the temporary observation has already disappeared.

I also reproduced verified retirement after a filled FPX temporarily changed quantity with its independent account row absent.

**Correction.** Replace 3647–3648 with

```csharp
if ((i >= accountStart && BadFpxRow(a)) ||
    closes.Exists(c => c.Requested > 0 &&
        object.ReferenceEquals(c.Order, a.Order) &&
        (BadLeg(c, a) || BadFpxRow(a))))
    ObserveUnbound(a, true);
```

The corrected build blocked all 96 disputed retries. A subsequent matching independent Cancelled 0 refresh released all 96 legitimate retries.

It also withheld the eight disputed verified retirements while preserving the inherited separate-return restoration controls.

### 2.5 HIGH consequence, provider-dependent — Different Market orders can reuse the same OCO

**Lines 226–240 and 2056–2063.**

R106 correctly detects a Market order sharing the protective pair's OCO.

The remaining comparisons permit the following distinct Market orders to share their own stable nonempty OCO.

- Entry and first FPX.
- First refused FPX and second FPX.

I reproduced a retry after an entry/FPX collision and verified retirement with either kind of collision.

Such assignments are unexpected for this strategy's independent Market instructions. I have no evidence that normal Simulation submissions create them.

**Correction.** Replace 232–234 with

```csharp
if (oco.Length != 0 &&
    (closes.Exists(c => c.Bracket && c.Oco == oco) ||
     (drillOco.ContainsValue(oco) &&
      !drillOco.ContainsKey(a.Name))))
    drillPrices[""] = double.NaN;
```

Keep the existing per-name comparison immediately afterward.

This preserves consistent, distinct nonempty Market OCOs and the normal empty-OCO cases. A collision first observable after dispatch can block further action or settlement. It cannot recall that submission.

### Qualification limits and later cases

I tested the combined corrections entirely in memory. Both complete callback logs matched the original archived passing logs, and the five supplemental suites passed.

The experimental corrections have **not** been compiled against the installed NinjaTrader assemblies. The simulated filesystem and callback driver cannot establish actual Windows locking behavior or provider execution outcomes.

Keep these cases outside the one-micro approval.

| Later case | Remaining qualification |
|---|---|
| Multiple entry executions | Partial fills, cancellation of remainders and weighted-price attribution |
| Multiple protective pairs | Independent OCO histories, quantities and terminal refreshes |
| Partial FPX across distinct lots | Residual protective allocation |
| Collection contention | Transient observations missed during unavailable account monitors |
| Worker-lock contention | Platform property access through `BadOlderEntry()` during final commit |
| Reconnection | Replay completeness, amendments and independent settlement |
| Actual competing fills | Provider OCO enforcement, reversal detection and recovery |

I would also preserve the existing conservative behavior for unresolved protective IDs, clean target-touch recovery and legitimately restored older standalone references. Those cases have explicit inherited controls.

## 5. Worst simulated DEMO outcomes with the FPX limit

The two-request ceiling remains effective at **4166–4169**. Lines **4216–4231** charge an attempt before invoking NinjaTrader. Null and thrown submissions consume the attempt.

| Defect | Worst immediate simulated outcome | Conditional larger consequence |
|---|---|---|
| §2.1 Premature scheduled exit | Original micro liquidated before its intended holding period | One reversed micro if a protective order also executes |
| §2.2 Blank established entry ID | One actual open micro after recovery-marker removal | Continued exposure outside automatic supervision, potentially into another reservation |
| §2.3 Missing terminal evidence | Unrecognized entry exposure or emergency FPX against surviving protection | Reversal by one micro, or two if both FPXs execute against a protective fill |
| §2.4 Managed FPX contradiction | Second FPX despite unreliable refusal evidence, or incorrect verified retirement | Both FPXs and one protective execution can leave two reversed micros |
| §2.5 Market OCO reuse | Unexpected cancellation or refusal of an intended emergency close, or unreliable settlement | Original micro remains open, potentially unprotected, or competing liquidation reverses exposure |

For one original long micro, the signed arithmetic remains:

| Closing executions | Final position |
|---|---:|
| One FPX | 0 |
| Both FPXs | −1 |
| One protective leg and one FPX | −1 |
| One protective leg and both FPXs | **−2** |
| Both protective legs and both FPXs, requiring an additional OCO failure | **−3** |

Short entries are symmetric.

With reliable zero-fill refusals and functioning protective OCO, at most one authored FPX executes. A competing protective execution can still reverse the original position by one micro.

The planned 40-tick MNQ stop represents $20 gross movement on the original micro. It provides no dollar ceiling on an unprotected reversal. Independent platform liquidation and subsequent reservations are outside the FPX request ceiling.

## Conclusion

Install **v30 over v29** if proceeding with today's regression and flat-account qualification.

Before exposure, correct §§2.1–2.5, identify the successor as `FastPass50K v31`, compile it against the installed assemblies, verify its loaded module, repeat both installed evaluation comparisons and complete the flat-account tests.

Retain the $50,565.08 calibration baseline, one supervised micro, 40-tick stop, 80-tick target, ten-minute hold and both fee settings at −1. A normally completed filled calibration must still produce `commission unverified` HOLD and retain its recovery marker through stopped reconciliation.

I worked read-only, without network access or other agents. This review covers the strategy code exclusively.

**RESULT: READY FOR DRILLS AFTER FIXES — §§2.1–2.5**