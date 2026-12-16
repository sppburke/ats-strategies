# R98 — FastPass50K v21 eighteenth live-mode review

**I would install v21 for the evaluation regressions and conditional flat-account tests. I would withhold the first one-micro calibration trade and ordinary supervised observations pending five corrections.**

All six R97 corrections were applied correctly. The independent FPX limit works. I reproduced the original repeated-request experiment and verified the numerical limit separately.

The remaining findings concern additional combinations of delayed or contradictory evidence. They require neither multiple entry executions nor multiple protective pairs nor collection contention.

All strategy line numbers below refer to [FastPass50K_v21.cs](FastPass50K_v21.cs).

## 1. Verification of the delivered source

I worked read-only, offline, without other agents. I compiled and exercised the source in anonymous memory using the supplied simulated NT services and memory-backed file operations.

### 1.1 Source identity and compilation

| Evidence | Independent result |
|---|---|
| V21 source SHA-256 | `75d229e72ceab6577b15d43b059a0218d876442104c4148a08787212a3ad4168` |
| `compile_SHA256SUMS` | **Exact match** |
| V20 source SHA-256 | Matches R97's reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| NT 8.1.9.1 compiler receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 29 unchanged |
| Durable record | Format 9, unchanged |
| Harness archive integrity | Passed |
| Inherited harness sources | Match the v20 archive |

The `1B10BD7E…` digest in `compile_receipt.txt` identifies the installed DLL. The separate compiler-input checksum identifies the source reviewed here.

The supplied receipt supersedes the outstanding NT compilation qualification in `CHANGES.md` and `ANALYZER.md`. Verification of the subsequently loaded build remains necessary.

### 1.2 Applied corrections

I reconstructed the v21 body from v20, the 23 fenced C# blocks in R97, the two inline instructions and the additional four-line FPX limit. Every byte after the six header lines matches.

| R97 correction | Disposition | V21 evidence |
|---|---|---|
| §2.1 Retain transient account executions | **Applied correctly** | 141–184, 2949, 3493 |
| §2.1 Detect blank, duplicate and contradictory execution identities | **Applied correctly** | 141–166 |
| §2.2 Retain independent entry references | **Applied correctly** | 110–111, 1044, 1152–1155, 1572–1575, 2951–2958 |
| §2.2 Retain independent FPX returns and require refresh after refusal | **Applied correctly** | 2984–2993, 3480–3483 |
| §2.3 Position and cash closing indications | **Applied correctly** | 100, 987–991, 1383–1389, 2484–2490, 3054–3055, 3445 |
| §2.4 Prevent cancellation of a completely executed or reported entry | **Applied correctly** | 1784–1795 |
| §2.5 Validate refused FPX orders | **Applied correctly** | 1628–1637, 3475–3478 |
| §2.5 Reject cross-order IDs and whitespace protective identity | **Applied correctly** | 1576–1579, 1646, 1694–1702 |
| §2.6 Require both intended protective dispositions | **Applied correctly** | 2637–2642 |
| §3.1 Independent FPX request ceiling | **Applied correctly** | 3408–3411, 3454–3458 |

R97 did not prescribe a numerical ceiling. One initial attempt plus one clean retry is a reasonable interpretation of the requirement.

### 1.3 Independent qualification results

| Test | Result |
|---|---:|
| Delivered-source ordinary suite | **4,535 groups, 31,252 checks, zero failures** |
| Delivered-source instrumented suite | **4,573 groups, 31,419 checks, zero failures** |
| Bracket permutations | 360 passed per build |
| Delivered-source evaluation replays | Four exact matches |
| Experimentally corrected ordinary suite | 4,535 groups passed |
| Experimentally corrected instrumented suite | 4,573 groups passed |
| Additional corrected-build qualification | 256 groups, 1,728 checks, zero failures |
| Experimentally corrected evaluation replays | Four exact matches |

Both delivered-source callback logs and both experimentally corrected logs matched the archived logs byte for byte.

The experimental corrections below compiled offline as C# 7.3 with warnings treated as errors. They have not been compiled against the installed NT assemblies.

## 2. Does the new FPX limit bound the reversal?

**Yes, it independently bounds strategy-authored FPX requests to two per live reservation.** The original R97 contradictory-return example now produces only one request.

### 2.1 Independent experiment

I ran the repeated-attempt experiment on four source combinations. Each cell gives cumulative request counts at dispatch and after three successive 31-second intervals.

All 16 variants per cell produced the stated sequence.

| Build | Contradictory independent return | Clean Cancelled 0 | Outstanding Working | Null return |
|---|---|---|---|---|
| Untouched v20 | 1,2,3,4 | 1,2,3,4 | 1,1,1,1 | 1,1,1,1 |
| V20 with only the numerical limit | **1,2,2,2** | **1,2,2,2** | 1,1,1,1 | 1,1,1,1 |
| V21 with the numerical limit removed | 1,1,1,1 | 1,2,3,4 | 1,1,1,1 | 1,1,1,1 |
| Delivered v21 | **1,1,1,1** | **1,2,2,2** | **1,1,1,1** | **1,1,1,1** |

This separates the effect of R97 §2.2 from the effect of the numerical limit.

### 2.2 Why the limit holds

At 3408–3411:

```csharp
int requests = 0;
foreach (CloseState c in closes)
    if (c.Requested > 0 && (++requests >= 2 || !c.Settled))
        return;
```

The relevant invariants hold.

- A positive `Requested` identifies a strategy FPX.
- The FPX record is inserted at 3455–3456 before the managed submission.
- `pex` is established before the managed call.
- Null and throwing submissions consume an attempt.
- The collection is cleared at successful retirement, line 2691.
- The live dispatch path contains no alternative FPX submission that bypasses this check.

The inherited reservation-reset tests passed. I also exercised throwing submissions, including a synchronous terminal callback followed by a throw.

### 2.3 Maximum reversal arithmetic

For one original long micro, assuming each closing request executes at most its requested quantity:

| Executed closing orders | Final signed position |
|---|---:|
| One FPX | 0 |
| Two FPXs | −1 |
| One protective execution and one FPX | −1 |
| One protective execution and two FPXs | **−2** |
| Both protective legs and two FPXs, if OCO also fails | **−3** |

Short entries are symmetric.

Under functioning OCO, the conservative arithmetic ceiling for the original reservation is therefore **two reversed micros**, including the possibility that an apparently refused FPX also executes.

With reliable zero-fill refusal reports, only one FPX can actually execute, reducing that competing-exit ceiling to one reversed micro.

The previous unlimited repeated-FPX mechanism is closed. An absolute one-micro account-exposure guarantee remains unavailable. Platform liquidation, independent intervention, failed OCO enforcement and subsequent reservations fall outside the FPX counter.

These are conditional fill calculations. The harness demonstrates requests and simulated observations. It cannot establish which competing orders the actual Simulation service will accept or fill.

## 3. Remaining one-micro defects

The following experiments use scheduled drills, one micro, one entry execution where delivered, one intended protective pair and no collection contention.

Some require contradictory provider observations. Their frequency on the actual Simulation connection is unknown.

### 3.1 BLOCKER — An observed protective fill can disappear before the first order inspection

**Lines 2945–3004, 3491–3495, 3519–3525 and 3541–3543.**

R97 correctly added execution collection inspection at the beginning of `LiveWatch()`.

The corresponding order inspection still occurs after the commission getters.

I reproduced:

1. Establish one correctly protected micro.
2. Make the managed protective order show Filled 1.
3. Begin an ordinary watchdog audit.
4. During the entry execution's commission getter, restore the protective object to Working 0.
5. Leave the closing execution and position updates outstanding.
6. Reach the drill deadline.

V21 submits FPX. The same failure occurs with the independent account-order row.

| Observation | V21 premature FPX | Corrected |
|---|---:|---:|
| Managed protective fill disappears during fee read | 16/16 | 0/16 |
| Account protective fill disappears during fee read | 16/16 | 0/16 |
| Unchanged protected control | 16/16 valid exits | 16/16 valid exits |

The additional capture also protects observations that disappear during earlier audit logging.

**C# 7.3 correction**

Replace line 3493 with:

```csharp
FreezeCloseFills();
```

The existing default argument causes this method to call `ExecutionsAgree()` at 2949, preserving R97's correction.

All delayed protective executions in the additional release tests subsequently completed their expected calibration HOLD or verified retirement.

### 3.2 BLOCKER — Independent entry evidence can still permit false zero-fill retirement or cancellation

**Lines 1252–1257, 1288–1301, 1769–1813, 2951–2958 and 2974–2977.**

`FreezeCloseFills()` inspects earlier entry handles for fills. Its account-order filter includes orders whose `FromEntrySignal` matches, excluding the entry itself, which normally has an empty `FromEntrySignal`.

I supplied an independent account copy showing Filled 1 while the managed entry reported Cancelled 0. I removed the account copy during the initial order log, before `SafeWatch()`.

V21 retired the reservation with zero fills.

This is especially important for calibration. The unverified commission HOLD applies only after a recognized execution. False zero-fill retirement bypasses it.

Earlier independent entry handles can also acquire CancelPending, Unknown or Cancelled while the latest handle remains Working.

| Adverse observation | V21 | Corrected |
|---|---:|---:|
| Account entry Filled 1 disappears during Cancelled 0 logging | 16/16 early retirements | 0/16 |
| Same account fill disappears during Working logging | 16/16 cancellations | 0/16 |
| Earlier handle becomes CancelPending or Unknown | 16/16 cancellations | 0/16 |
| Earlier handle becomes Cancelled | 16/16 cancellations | 0/16 |
| Earlier handle acquires conflicting entry signal | 16/16 early retirements | 0/16 |

**C# 7.3 correction**

Add immediately before `FreezeCloseFills()`:

```csharp
private void FreezeEntry(OrderObservation a)
{
    bool veto = VetoCancel(a.State) ||
        (!object.ReferenceEquals(a.Order, entryOrder) &&
         BadDrillEntry(a));

    if (veto || a.Filled > filledQty ||
        (Terminal(a.State) &&
         !EntrySettled(a.State, a.Filled)))
        ObserveUnbound(a, veto);
}
```

Replace lines 2951–2958 with:

```csharp
foreach (var o in drillEntries)
    FreezeEntry(new OrderObservation(o));
```

Replace the filter at 2975–2976 with:

```csharp
if (o != null && (o.Name == entryName ||
    o.FromEntrySignal == entryName))
```

At the beginning of the observation loop, before 2984:

```csharp
if (a.Name == entryName)
{
    FreezeEntry(a);
    continue;
}
```

This keeps the account collection lock confined to snapshot acquisition.

The existing valid zero-fill cancellation tests and additional delayed genuine entry executions passed with this change.

### 3.3 HIGH — Position evidence is discarded before entry execution and after a transient discrepancy

**Lines 1383–1389, 1772–1788, 2635–2650, 2807–2844 and 3051–3056.**

The new `OnPositionUpdate()` check requires `filledQty > exitQty`.

That excludes a possible sequence in which the position stream advances before the entry execution stream.

I tested an entry order reporting Filled 1, an open position report, then a Flat 0 callback, followed by the delayed entry execution while the inspected position properties still showed one open micro.

V21 submitted FPX at the deadline.

There is a second route. Once all three position views agree with the open ledger, all three can become flat during an audit and subsequently revert without a corresponding callback. `ExposureAgrees()` resets the discrepancy timer when agreement returns. The earlier discrepancy leaves no veto.

| Observation | V21 | Corrected |
|---|---:|---:|
| Flat callback before entry execution | 16/16 timed FPX | 0/16 |
| Previously established open views become flat and revert | 16/16 timed FPX | 0/16 |
| Open position precedes the entry execution timeout | 16/16 cancellations | 0/16 |
| Open then flat position before Cancelled 0 | 16/16 early retirements | 0/16 |

**C# 7.3 correction**

Beside line 100:

```csharp
private bool drillPositionSeen, drillAligned;
```

Reset both alongside `closeHint = false` at 990:

```csharp
drillPositionSeen = drillAligned = false;
```

Replace 1383–1389:

```csharp
if (State == State.Realtime && entryActive && pType == 4 &&
    position != null && position.Instrument == Instrument &&
    exitQty == 0)
{
    int q = SignedQuantity(marketPosition, quantity);
    if (q != 0) drillPositionSeen = true;

    if (q != pSide &&
        (drillPositionSeen || filledQty > 0 || entryReported > 0))
        closeHint = true;
}
```

Immediately after `agree` is computed at 2833:

```csharp
if (entryActive && pType == 4 && exitQty == 0)
{
    drillPositionSeen |=
        strategy != 0 || account != 0 || direct != 0;

    if (drillAligned && !agree) closeHint = true;
    drillAligned |= ledger == pSide && agree;
}
```

Add `drillPositionSeen ||` before `filledQty >= pN` at 1785.

Before 3056:

```csharp
if (pType == 4 && filledQty == 0 && drillPositionSeen)
    wait = "position before entry execution";
```

Before 2644 in `CommitReady()`:

```csharp
if (pType == 4 && filledQty == 0 && drillPositionSeen)
    return false;
```

The alignment condition avoids treating ordinary initial position-delivery lag as evidence of a subsequent close.

An unexplained discrepancy after established open exposure can now require independent intervention.

### 3.4 HIGH — A completed cash posting can be visible only through the cached balance

**Lines 2475–2505, 2529–2532, 3054–3055, 3437–3448 and 3513–3528.**

R97 correctly captures an event delivered through `CashUpdate()`.

During an open trade, the exit decision does not inspect the cached `Account.Get()` balance.

I established the illustrative entry debit of $0.94 and then changed only the cached balance to the completed target or stop balance. Order, execution, event and position observations remained at their open-trade values.

| Cached observation | V21 timed FPX | Corrected |
|---|---:|---:|
| Completed protective posting | 16/16 | 0/16 |
| Completed posting observed during audit, then cache reverts | 16/16 | 0/16 |
| Unchanged entry debit | 16/16 | 16/16 |

**C# 7.3 correction**

Add beside the cash fields:

```csharp
private double lastDrillMove;
```

Reset it inside the existing lock at 990:

```csharp
lastDrillMove = 0;
```

Add before `CashUpdate()`:

```csharp
private void ObserveDrillCash(double value)
{
    if (!ValidCash(value)) return;

    if (value > preCash + 0.005 ||
        (ValidCash(lastDrillMove) &&
         Math.Abs(value - lastDrillMove) > 0.005) ||
        (CashOnly &&
         value < preCash - CashOnlyEntryPerMicro - 0.005))
        closeHint = true;

    if (Math.Abs(value - preCash) > 0.005)
        lastDrillMove = value;
}

private bool DrillCashVeto()
{
    if (pType != 4) return false;

    double cached;
    try { cached = ReadCash(); }
    catch (Exception e)
    {
        Hold("drill cash unavailable, verify exposure: " +
             e.Message);
        return true;
    }

    if (Math.Abs(cached - preCash) > 0.005)
        lock (cashLock) ObserveDrillCash(cached);

    return closeHint;
}
```

Replace 2484–2490, inside the existing lock:

```csharp
ObserveDrillCash(value);
```

Immediately after 3513:

```csharp
if (remaining > 0) DrillCashVeto();
```

Add to the final FPX veto condition, before 3441:

```csharp
DrillCashVeto() ||
```

Retain the final `closeHint` comparison at 3445.

The cached balance supplies additional veto evidence. Only account events advance the cash sequence used for retirement.

The corrected tests also covered an entry event preceding a lagging cache, a throwing cash getter and subsequent recovery.

**Remaining qualification:** An unknown first debit during calibration can still be indistinguishable from an entry fee. An ambiguous posting can require manual intervention.

### 3.5 HIGH — Independent execution and closing-order identities remain incompletely checked

There are two related gaps.

#### A. Account execution observed before its callback

**Lines 133–184 and 1463–1544.**

`ExecutionsAgree()` compares name, signal and action against `seenExecutions` only when the callback is already known.

Before the callback, `drillPrices` retains the execution ID, quantity and price. It does not retain the order identity.

I supplied an account execution attached to a protective order, removed it, then delivered an entry execution with the same execution ID, price and quantity.

V21 permitted the timed exit. An unattributable initial row with a null order also escaped after removal.

A replacement execution carrying the established entry execution ID and price, but an independently conflicting order ID, also passed.

| Adverse observation | V21 premature FPX | Corrected |
|---|---:|---:|
| Earlier execution row attached to different order | 16/16 | 0/16 |
| Earlier execution row has no order | 16/16 | 0/16 |
| Replacement execution has conflicting order ID | 16/16 | 0/16 |
| Detached original execution temporarily changes price | 16/16 | 0/16 |

**C# 7.3 correction**

Before 133:

```csharp
private readonly Dictionary<string, OrderObservation> drillRows =
    new Dictionary<string, OrderObservation>();

private bool RowMatches(OrderObservation a, ExecutionStamp s)
{
    return a.Instrument == Instrument && a.Name == s.Name &&
        a.Signal == s.Signal && a.Action == s.Action &&
        (a.Id == s.ObjectId || a.Id == s.CallbackOrderId ||
         (a.Name == entryName ? entryIds.Contains(a.Id) :
          closes.Exists(c =>
              c.Name == a.Name && c.Ids.Contains(a.Id))));
}
```

Clear `drillRows` alongside `drillPrices.Clear()` at 1043.

Replace 157–166:

```csharp
ExecutionStamp known;
OrderObservation first;

if (!ids.Add(id) || o == null || o.Instrument != Instrument ||
    (drillRows.TryGetValue(id, out first) &&
     (first.Name != o.Name ||
      first.Signal != o.FromEntrySignal ||
      first.Action != o.OrderAction)) ||
    (seenExecutions.TryGetValue(id, out known) &&
     !object.ReferenceEquals(o, known.Order) &&
     !RowMatches(new OrderObservation(o), known)))
{
    drillPrices[id] = double.NaN;
    continue;
}

if (first == null)
    drillRows.Add(id, new OrderObservation(o));
```

Replace 180–182:

```csharp
if (!seenExecutions.TryGetValue(p.Key, out s) ||
    s.Quantity != 1 || s.Price != p.Value ||
    !RowMatches(drillRows[p.Key], s))
    return false;

if (s.Execution.Quantity != 1 ||
    s.Execution.Price != s.Price ||
    s.Execution.ExecutionId != p.Key)
{
    drillPrices[p.Key] = double.NaN;
    return false;
}
```

The existing valid alias and delayed-execution controls passed.

#### B. Earlier managed closing references

**Lines 1626–1648, 2960–3003 and 3158–3206.**

V21 retains independent FPX return objects. Its `BadLeg()` checks in `ClosingReady()` cover the primary managed reference and visible account row.

An independent returned object can subsequently acquire conflicting terms while reporting zero fills.

I also tested an earlier protective handle becoming Cancelled or Unknown while its replacement and account row remained Working.

| Adverse observation | V21 | Corrected |
|---|---:|---:|
| Separate refused FPX return changes to Limit | 16/16 retries | 0/16 |
| Separate return acquires protective order's ID | 16/16 retries | 0/16 |
| Separate return changes to conflicting terminal state | 16/16 retries | 0/16 |
| Earlier protective reference becomes Cancelled or Unknown | 32/32 timed FPX | 0/32 |
| Conflicting independent FPX ID persists through verified protective close | 8/8 early retirements | 0/8 |

**C# 7.3 correction**

Immediately before 3174, inside the existing closing-order loop:

```csharp
if (pType == 4)
    foreach (Order refOrder in c.References)
    {
        var view = new OrderObservation(refOrder);

        if (c.Requested > 0 && c.Settled &&
            !object.ReferenceEquals(refOrder, c.Order) &&
            (BadLeg(c, view) ||
             (Terminal(view.State) &&
              (view.State != c.State ||
               view.Filled != c.Executed))))
            wait = "inconsistent FPX reference " + c.Name;

        if (c.Bracket && !c.Settled &&
            (Terminal(view.State) || VetoCancel(view.State)))
            ObserveUnbound(view, VetoCancel(view.State));
    }
```

I deliberately preserved the inherited R96 behavior in which a matching terminal account refresh can resolve a stale same-ID Working or CancelPending return.

The additional corrected controls permitted a clean retry after restoration of valid identity and permitted verified retirement after the conflicting independent FPX ID was resolved.

### 3.6 MEDIUM — FPX exhaustion has no distinct operator alarm

**Lines 1356–1360 and 3408–3411.**

This behavior is accurately disclosed in `RECOVERY.md`.

After two clean zero-fill refusals, the strategy can remain exposed, with `exitWanted=true`, `pex=false`, no further automatic FPX available and no new HOLD specifically identifying exhaustion.

I reproduced this in all 16 variants.

The second refusal still prints `no retry for 30 seconds`, even though the retry budget is exhausted.

**Recommended C# 7.3 improvement**

Replace line 1359:

```csharp
int used = 0;
foreach (var prior in closes)
    if (prior.Requested > 0) ++used;

Note(c.Name + (used >= 2
    ? " refused, FPX exhausted, verify remaining exposure now"
    : " refused, no retry for 30 seconds"));
```

This passed the inherited reset controls and produced the exhaustion notice in all 16 additional cases.

I would **recommend** this change before calibration. I would accept the documented operator counting procedure instead for this continuously supervised DEMO exercise.

## 4. Worst outcomes on the simulated DEMO account

The following assumes one original micro, one intended protective pair, the two-request limit and no independent liquidation activity.

| Finding | Immediate worst credible outcome | Conditional larger consequence |
|---|---|---|
| **3.1 Lost protective fill during audit** | Protection has already flattened the account. A competing FPX leaves one reversed simulated micro. | Two reversed micros if both FPXs execute despite an intervening apparent refusal. |
| **3.2 Lost entry evidence** | False zero-fill retirement leaves one original micro unrecognized, potentially without confirmed protection. An unnecessary cancellation can interrupt recovery. | A later reservation could add another micro if the outstanding exposure remains invisible. The per-reservation FPX ceiling does not govern future entries. |
| **3.3 Lost position evidence** | One reversed micro following an already completed close, or an unrecognized original micro following false retirement. | Two reversed micros through competing FPXs and one protective fill. |
| **3.4 Missed cached cash posting** | One reversed micro and potentially invalid calibration evidence. | Two reversed micros if both FPXs execute alongside the protective close. |
| **3.5A Conflicting execution identity** | An exit is authorized against an unreliable ledger. Exposure can remain open or reverse by one micro. | Two reversed micros under the same competing-fill assumptions. |
| **3.5B Independent closing identity** | A retry competes with an earlier executable order, or the marker clears while a closing order remains unresolved. | Two reversed micros including one protective execution. |
| **3.6 Exhaustion without distinct alarm** | The original one micro remains exposed beyond the deadline, possibly without confirmed protection. | The exhaustion itself cannot increase position size. Continued adverse price movement remains possible until recovery. |

If both protective legs also execute, the arithmetic ceiling within this single reservation becomes three reversed micros.

I have not demonstrated these competing fills on the actual Simulation connection. Their conditional possibility is the reason to retain the independent recovery procedure.

For this dedicated DEMO account, the consequences are simulated exposure, invalid measurements, disrupted observations and reconciliation work. I found no demonstrated path from these defects to a real-money account under the specified configuration.

The configured 40-tick stop represents $20 gross movement for the original MNQ micro. It does not establish a loss ceiling for an unprotected reversed position.

## 5. `BacktestChain=true`

**I found no v21 change reachable in the supported historical evaluation path that changes the evaluation regression.**

| Changed region | Historical evaluation effect |
|---|---|
| New entry-reference list and close indication | Empty or default initialization |
| Live entry preparation and return handling | Excluded at 840 |
| Order callback changes | Historical branch returns at 1247 |
| Position callback change | Historical branch returns at 1381 |
| Execution callback changes | Historical branch returns at 1458 |
| Cash observation and commitment | Live-only services |
| FPX numerical limit | Live `TrySubmitExit()` only |
| Historical `ExitPosition()` | Unchanged |

Realtime chain mode remains refused at 464–467.

### Independent full evaluation replay

I replayed **2,670,437 primary bars across 1,965 trading dates** using the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V21 baseline | 3,853 | 2,368 | 958 | 0 |
| V21 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V21 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V21 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

All ten session-end entry cancellations matched in every run.

The normalized complete CSV SHA-256 remained:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared the four archived v21 CSVs against the installed-v3 archive.

**No evaluation-engine correction is required.**

## 6. Later qualification

These issues remain separate from the one-micro findings.

| Case | Remaining qualification |
|---|---|
| Multiple entry executions | Partial-fill reporting, residual cancellation and allocation |
| Multiple protective pairs | OCO identity, replacement orders and ambiguous aliases |
| Partial FPX across different entry prices | Residual lot attribution |
| Overnight 3 + 4 + 2 pattern | Actual DEMO reconciliation and partial-exit behavior |
| Collection contention | Additional execution, order and cash observations under contention |
| Provider reconnect | Delayed replay, execution amendments and actual recovery behavior |
| Repeated competing fills | Actual provider acceptance, cancellation enforcement and overfill recovery |

The additional 16 overnight full-exit cases are useful progress. They passed within the independently reproduced callback suites.

The inherited funded Analyzer limitations also remain separate, including cancelled FPX identity reuse, synchronous execution before return confirmation and strict historical coverage failure on 10 September 2020.

I would retain the existing clean target-touch recovery behavior. A temporary quote touching the target without execution, order or other contradictory evidence does not independently establish a completed fill.

## 7. Installation prerequisites

I checked the adjacent installation and rehearsal material read-only.

| File | Current finding |
|---|---|
| `../install_1215/target.env` | Correct v21 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. Installer line 23 will refuse it |
| `FastPass50K_v3_installed.cs` | Matches the installer's expected previous digest |
| `../rehearsal/fp_1_configure_v18.py` | Appropriate one-micro settings, placeholders outstanding |
| `../rehearsal/fp_2_press_ok_v18.py` | Corresponding settings and placeholders |
| `../install_1215/12_reconcile.txt` | Absent at review time |
| Supplied original rehearsal configuration | Still specifies 40 micros |

For installation, stage the exact reviewed file. Preserve the original v3 source, records, execution history and logs before rebaselining.

For the used DEMO account, independently establish all nine previous entry micros and nine exits, all three OCO dispositions, account-wide flatness, absence of outstanding orders, actual charges and settled USD cash.

Use that cash consistently as the explicit `AccountStartBalance` in both rehearsal copies. Establish the clean format-9 record before testing manual handoff.

For a corrected build, update the source digest, compiler receipt and distinguishing build text.

## 8. Installation decisions for Tuesday 15 December, 16:00 CT

| Activity | Unmodified v21 | Exactly what must happen first |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed source, verify the installed build and run the baseline and extreme installed comparisons with applied-settings evidence. |
| **Flat-account tests** | **YES, conditional** | Complete §7. Use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode, explicit starting cash and both fee settings at −1. Establish the clean baseline before manual handoff testing. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.5, including both parts of §3.5. Compile and hash the corrected source, repeat callback qualification and installed regressions, complete flat-account tests and demonstrate independent recovery authority. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding requirements, successfully calibrate and reconcile while stopped, then configure independently established fees consistent with the observed posting model. |

For calibration retain the existing restrictions.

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

The expected completed calibration remains flat exposure, reconciled closing orders, `commission unverified` HOLD and a retained marker.

The earlier $8.46 debit across nine micros suggests an entry-side debit of $0.94 per micro. It still does not establish the complete round-turn charge.

This qualification applies to scheduled Simulation drills. Ordinary strategy-generated signals outside `DrillOnly` do not receive all the `pType == 4` checks examined here.

## 9. Required fixes and final assessment

**R97 is fully implemented. The independent FPX ceiling is effective.** The remaining corrections address additional reachable behavior.

Before the first calibration:

1. Freeze protective order evidence at audit entry.
2. Retain independent account-entry observations and superseded entry-handle contradictions.
3. Preserve early and transient position evidence through cancellation, exit authorization and retirement.
4. Inspect cached cash for evidence of a possible completed close.
5. Retain preliminary execution identity and validate independent FPX and protective references.

I additionally recommend the explicit second-refusal exhaustion notice.

The combined experimental correction passed all inherited callback groups, 256 additional qualification groups and all four evaluation replays. The additional adverse cases and clean release controls should be incorporated into the maintained harness.

The 16:00 installation window can proceed for regression and flat-account qualification once the staging and account prerequisites are satisfied. Exposure should remain disabled until the five corrections are incorporated and qualified.

RESULT: READY FOR DRILLS AFTER FIXES