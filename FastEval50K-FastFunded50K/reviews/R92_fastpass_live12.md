# R92 — FastPass50K v15 twelfth live-mode review

**I would install v15 for the evaluation regressions and flat-account tests. I would make another narrow live-order correction before the first one-micro calibration trade.**

The most important new regression is in the final FPX authorization. I reproduced a competing exit after an account-side protective fill in both directions. I also found a new way for an otherwise valid protective order to prevent a timed exit.

The overnight nine-micro execution changes the DEMO reconciliation prerequisite for this afternoon's installation.

All strategy line numbers below refer to [FastPass50K_v15.cs](FastPass50K_v15.cs).

## 1. Verification

I worked read-only, offline and without other agents. I compiled and exercised the strategy in anonymous memory, using the supplied simulated NinjaTrader services and memory-backed file operations.

| Evidence | Independent result |
|---|---|
| V15 source SHA-256 | `b91964f0bb16178e4e5aa5f3c1741dbef908355c3081073fc4f1bdbd917769d0` |
| `compile_SHA256SUMS` | **Exact match** |
| V14 source | Matches the R91-reviewed hash |
| Supplied diff | Byte-for-byte match with regenerated diff |
| Installed NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 28 retained |
| Durable record | Format 9, unchanged |

The `1B10BD7E…` digest in `compile_receipt.txt` is the installed DLL digest. The statements in `CHANGES.md` and `ANALYZER.md` that compilation against the installed assemblies remains outstanding are obsolete.

### Independent test results

| Test | Result |
|---|---:|
| Delivered-source callback suite | **637 groups, 7,734 checks, zero failures** |
| Instrumented suite | **675 groups, 7,901 checks, zero failures** |
| Untouched v14 negative control | 529 passed, 108 expected failures |
| Existing bracket permutations | 360 passed |
| Additional zero-fee calibration, reconciliation and restart cases | 16 passed |
| Experimental corrections, extended ordinary suite | **789 groups, 8,294 checks, zero failures** |
| Experimental corrections, extended instrumented suite | **827 groups, 8,461 checks, zero failures** |
| V15 evaluation replays | Three exact matches |
| Experimental corrections, evaluation replays | Three exact matches |

The experimental corrections used C# 7.3 with warnings treated as errors. I adjusted one R91 harness expectation concerning the number of market-price reads so the revised FPX check could obtain a fresh quote.

These are offline results. Actual NT callback scheduling, Simulation behavior, Windows exclusive sharing, independent recovery and the installed Analyzer remain to be demonstrated.

## 2. Disposition of R91 §6 items 1–4

| Item | Disposition | Evidence and remaining work |
|---|---|---|
| **1. Preserve synchronous observations while deferring decisions** | **Partly** | Lines 3056–3089 fix all the supplied R91 cases. Duplicate terminal callbacks and duplicate executions can still skip observation. Transient managed cancellation states can also disappear. The new observation path introduces a premature HOLD in §3.3. |
| **2. Validate managed entry returns after synchronous callbacks** | **Partly** | Lines 1021–1043 correctly reject the original separate-copy contradictions. A changed ID on the same returned reference can still pass through `KnownEntry()`. See §4.2. |
| **3. Retain pre-binding protective aliases with incomplete OCO** | **Done for the specified defect** | Lines 1384–1390. All 48 ordinary and emergency fixtures passed. The new condition also treats initial assignment of a previously blank ID as an ambiguous alias. See §3.2. |
| **4. Recheck entry and FPX authorization after blocking inspections** | **Partly** | Lines 990–1000 and 2921–2929. All 16 original adverse waits pass. The revised sequence creates another stale order inspection during FPX and leaves a second entry authorization interval exposed. |

The implementer followed the R91 proposals closely. The remaining findings come from additional combinations and timing intervals.

## 3. New v15 defects relevant to the planned steps

### 3.1 BLOCKER — FPX can compete with a protective fill during the final position inspection

**Lines 2455–2470 and 2922–2929. New regression.**

V15 changes the order of the last two inspections from exposure followed by closing orders to closing orders followed by exposure.

`ExposureAgrees()` acquires the `Account.Positions` monitor. While the strategy waits, the account's order evidence can change.

I used a worker holding that actual monitor in the stub. It changed the protective account row only after the strategy thread had entered its wait. The managed protective object remained Working, and position reporting had not yet caught up.

The tests used the scheduled one-micro path with `VerifiedRoundTurn=-1`.

| Change during the final position wait | V14 | V15 |
|---|---|---|
| Account target becomes Filled 1 | FPX withheld | **FPX submitted** |
| Account stop becomes Filled 1 | FPX withheld | **FPX submitted** |
| Additional Filled target appears | FPX withheld | **FPX submitted** |
| Unrelated working account order appears | FPX withheld | **FPX submitted** |
| No change | One FPX | One FPX |

All four adverse cases reproduced long and short.

This matters even with a single micro. If the protective fill already closed the position, a competing market exit risks reversing it.

There is also a residual price problem. During an order-collection wait, I moved the market to the stop or target while the managed and account orders remained Working. Both versions submitted FPX. V15's second `ProtectionSafe()` call reuses the earlier quote and cannot detect that change.

#### C# 7.3 correction

Make the final collection inspections capable of refusing contention immediately. Keep the ordinary blocking behavior elsewhere.

Change the signatures at 2455 and 2593.

```csharp
private bool ExposureAgrees(bool immediate = false)

private bool ClosingReady(int remaining, out bool inspect,
    out bool accounted, bool immediate = false)
```

Replace the position collection lock at 2461 with this pattern, retaining the existing loop body.

```csharp
var positions = Account.Positions;
if (!System.Threading.Monitor.TryEnter(
        positions, immediate ? 0 : -1))
    return false;

try
{
    foreach (Position p in positions)
    {
        // Existing lines 2464–2467.
    }
}
finally
{
    System.Threading.Monitor.Exit(positions);
}
```

Apply the same pattern to `Account.Orders` at 2597–2601, retaining the existing snapshot selection and `OrderObservation` construction.

Inside the final FPX gate, replace lines 2921–2926 with the following beginning of the condition.

```csharp
double quote;
if (gate == null || !ExposureAgrees() ||
    !ClosingReady(remaining, out inspect, out accounted) ||
    !ProtectionSafe(remaining) ||
    !Connected() || PlatformWindow() ||
    !ClosingReady(remaining, out inspect, out accounted) ||
    !ExposureAgrees() ||
    !Connected() || PlatformWindow() ||
    !ProtectionSafe(remaining, false,
        quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk()) ||
    !ExposureAgrees(true) ||
    !ClosingReady(remaining, out inspect, out accounted, true) ||
    !ProtectionSafe(remaining, false, quote) ||
    !Connected() || PlatformWindow() ||
```

Continue with the existing condition beginning `remaining != filledQty - exitQty`.

This provided a fresh price after the potentially blocking inspections, followed by immediate position and order checks. I also tested changes during that additional price read, contention on either final collection and successful subsequent dispatch after contention cleared.

No sequence of local observations can guarantee an unchanged external account after the final check.

### 3.2 HIGH — Initial assignment of a protective order ID can disable timed liquidation

**Lines 1384–1390, 2582–2584 and 2739–2749. New regression.**

The retrospective alias correction treats an empty previous identifier as a different identifier even when the identical managed object subsequently receives its first ID.

I reproduced this sequence.

1. Enter the scheduled micro.
2. Observe the correct Working stop object in `Account.Orders` before its first managed callback. Its ID is still empty.
3. Assign its ID and deliver the Working callback on that same object.
4. Establish the correct visible stop and target, with matching OCO, quantities and prices.
5. Reach the ten-minute deadline.

| Test | V14 | V15 |
|---|---|---|
| Earlier Working stop has OCO | One timed FPX | **No FPX** |
| Earlier Working stop lacks OCO | One timed FPX | **No FPX** |

All eight combinations of direction, synchronous or asynchronous entry and initial OCO availability reproduced the v15 failure.

`Remember()` sets `RequireRefresh`. `ObservationResolved()` subsequently requires a settled protective order. A healthy Working stop cannot satisfy that condition. The strategy remains exposed with its bracket but cannot execute its ordinary timed exit.

Whether the Simulation adapter exposes this particular identifier sequence needs installed observation.

#### C# 7.3 correction

At 1388, exempt only the initial assignment of an ID to the same unchanged, unfilled protective object.

```csharp
if (a.Name == c.Name && a.Id != id &&
    !(string.IsNullOrEmpty(a.Id) &&
      !string.IsNullOrEmpty(id) && id == o.OrderId &&
      object.ReferenceEquals(a.Order, o) &&
      !string.IsNullOrEmpty(o.Oco) &&
      a.Type == o.OrderType &&
      a.Stop == o.StopPrice && a.Limit == o.LimitPrice &&
      a.State == o.OrderState &&
      a.Filled == 0 && o.Filled == 0 &&
      a.Quantity == o.Quantity &&
      (a.State == OrderState.Working ||
       a.State == OrderState.Accepted)) &&
    (string.IsNullOrEmpty(a.Oco) ||
     string.IsNullOrEmpty(o.Oco) || a.Oco == o.Oco))
    a.RequireRefresh = true;
```

Keep the existing OCO conflict, identity, visibility and settlement requirements.

This released all eight clean cases and preserved all 48 R91 alias cases and 360 existing bracket permutations.

### 3.3 MEDIUM — A synchronous protective callback can cause an unnecessary permanent HOLD

**Lines 2699–2701 and 3063–3069. New regression.**

A protective callback can arrive while the entry method is still running and the account already displays the entry fill, but before a managed entry callback has established `entryOrder`.

`ClosingReady()` now immediately reports that the account-visible entry lacks a managed handle and instructs the operator to verify and cancel manually.

I reproduced a completely consistent subsequent entry report, execution, bracket, target fill, zero commissions and matching cash.

V14 retired normally. V15 retired the marker but remained permanently held.

This also produces a misleading intervention message during an otherwise successful calibration.

#### C# 7.3 correction

At 2699:

```csharp
if (!submittingEntry && entrySeen != null && !entryVisible)
    Hold("account-visible entry " + entryName +
        " ID " + entrySeen.Id +
        " lacks a managed handle, verify fills and cancel " +
        "any working remainder manually now");
```

Continue recording the observation. The existing post-return watchdog will issue the alarm if the handle is genuinely missing.

### 3.4 HIGH — Drill authorization can expire during the newly added second account inspection

**Lines 993–1016. Residual R91 defect in a new inspection interval.**

The supplied R91 entry cases delay the first final account inspection. V15 performs another inspection at 997 after the last `DrillAllowed()` call.

I delayed that second inspection instead.

| Change during the second wait | V15 |
|---|---|
| Connection option changes away from Simulation | **Entry submitted** |
| `DrillOnly` becomes false | **Entry submitted** |
| `MaxMicros` becomes 2 | **Entry submitted** |
| `DrillAccount` changes | **Entry submitted** |
| Cached account cash changes without a corresponding event yet | **Entry submitted** |
| No change | One entry |

Both directions reproduced these results. The property-mutation cases establish software behavior under simulated changes. Their actual availability on a running NT instance remains unverified.

#### C# 7.3 correction

Using the immediate inspection capability from §3.1, add this after line 997 inside the existing drill block.

```csharp
if (allowed && flat)
{
    double cashNow = ReadCash();
    allowed = ValidCash(cashNow) &&
        Math.Abs(cashNow - preCash) <= 0.005 &&
        DrillAllowed();

    CheckCommissions(true);
    flat = ExposureAgrees(true) &&
        ClosingReady(0, out _, out _, true);
}
```

Retain all subsequent clock, connection, sequence, parameter and lifecycle checks.

Extend `CheckCommissions()` at 2254 with `bool immediate = false`. Use the same monitor pattern for `Account.Executions` at 2264, with this failure branch.

```csharp
if (!System.Threading.Monitor.TryEnter(
        rows, immediate ? 0 : -1))
{
    Hold("execution review busy");
    return;
}
```

The existing final `held` check prevents submission.

I tested account changes during the additional authorization query, final collection contention and amended fees from a previously completed trade.

## 4. Remaining R91 gaps

These are extensions of earlier defects. They also reproduced on v14.

### 4.1 HIGH — Some synchronous callbacks still bypass observation

**Lines 1111, 1145–1149, 1174–1188, 1272–1284 and 2731–2736.**

I presented a transient account-only Filled target during each of the following synchronous callbacks and removed it before the next ordinary audit.

- Duplicate terminal stop callback.
- Duplicate entry execution.
- Position update.

After both protective cancellations and expiration of the shortage interval, v15 submitted an emergency FPX in all six direction/sequence combinations.

The ordinary callback control correctly withheld FPX.

I also reproduced cancellation of a stale Working entry after a transient managed `CancelPending`, `CancelSubmitted` or `Unknown` observation. The account-only variants from R91 remain fixed.

**Correction before calibration.** Invoke the observation-only branch before the duplicate early returns, and at the end of the live position callback.

```csharp
if (submittingEntry) SafeWatch();
```

Cover the retired terminal callback at 1111 as well.

For managed cancellation evidence, add:

```csharp
private static bool VetoCancel(OrderState st)
{
    return st == OrderState.CancelPending ||
           st == OrderState.CancelSubmitted ||
           st == OrderState.Unknown;
}
```

After `BindEntry(order, callbackId)` at 1126:

```csharp
if (VetoCancel(orderState) || VetoCancel(order.OrderState))
    ObserveUnbound(new OrderObservation(order), true);
```

At 2734:

```csharp
bool stale = entryTerminalState.HasValue ||
    SawTerminal(managed) || VetoCancel(managed.State);
```

This preserves the cancellation veto until the existing matching terminal refresh.

### 4.2 HIGH — Same-reference entry ID mutation bypasses return validation

**Lines 1021–1025 and 1362–1365.**

A synchronous Cancelled 0 callback establishes ID A. The same order object silently changes its ID to B before the managed method returns, still showing Cancelled 0.

`KnownEntry()` accepts reference equality. The marker retires without any callback establishing B.

I reproduced this in both directions. A callback explicitly establishing B before return is a valid positive control and should remain permitted.

Add these clauses to the existing return-conflict condition at 1022.

```csharp
placed.OrderType != OrderType.Market ||
(entryTerminalState.HasValue &&
 entryIds.Count != 0 &&
 !entryIds.Contains(placed.OrderId)) ||
```

The market-order check also rejects a returned Limit order contradicting the authored market entry.

The experimental correction retained the marker for the silent mutation and allowed the explicitly established alias.

## 5. `BacktestChain=true`

### Evaluation regression

**I found no v15 change reachable in the supported historical evaluation path that could alter the regression.**

| Changed region | Historical evaluation effect |
|---|---|
| `SubmitLive()`, 990–1043 | Excluded by the branch at 767 |
| `Remember()`, 1384–1390 | Live closing-order tracker only |
| `ProtectionSafe()`, 2789–2879 | Live protection supervision only |
| `TrySubmitExit()`, 2919–2929 | Live FPX only |
| `SafeWatch()`, 3056–3089 | Explicit `BacktestChain` return |

The historical evaluation and funded engines are byte-identical to v14. The historical order and execution branches return before reaching live tracking. The strategy continues to refuse chain mode in realtime.

I independently replayed **2,670,437 observed primary bars over 1,965 trading dates** using the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V15 baseline | 3,853 | 2,368 | 958 | 0 |
| V15 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V15 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all three runs | 3,853 each | 2,368 | 958 | 0 |

All ten modeled session-end entry cancellations matched. All complete CSVs matched the archive after line-ending normalization, including all 14 columns and the final row.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

```csv
2026-12-08 09:48:00,2026-12-08 11:16:00,1,3,26538.25,26602.75,2,2368,-618.00,3,400,1200,-2000.00,508.6250
```

I also independently compared the three CSVs inside the supplied harness archive with the installed-v3 reference.

### Later — Funded historical mode

The R91 §4.2 limitations remain unchanged.

- Reuse of an earlier cancelled FPX identity can incorrectly settle a retry and permit a payout.
- Synchronous historical FPX execution can precede managed return confirmation and fail the run.
- Strict full-range historical coverage still fails on 10 September 2020.

These remain separate from evaluation acceptance.

## 6. The overnight nine-micro trade

The observed **3 + 4 + 2** execution split confirms that the multiple-bracket path deserves actual qualification before increasing size.

V15 records execution lots independently at 1308–1312, tracks distinct closing identities at 1402–1420 and allocates protective quantities independently at 2777–2858.

I simulated the overnight quantity pattern with three distinct OCO pairs, both directions, equal and differing entry prices, and synchronous and asynchronous delivery.

All eight ordinary cases reached correct 9/9 stop coverage and permitted exactly one requested nine-micro FPX.

**Later, before multi-micro operation:** a temporarily missing OCO on the second fill's account-visible stop can leave an unresolved observation even after all three complete brackets become visible. I reproduced this conservative blockage. Distinguishing genuine independent brackets from protective aliases remains important.

### The installation prerequisite has changed

I inspected the adjacent installation material.

| Item | Finding |
|---|---|
| `../install_1215/target.env` | Correct tentative v15 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`, so the installation guard correctly refuses it |
| Evaluation queues | Separate baseline and extreme settings with explicit output paths |
| Installer step 12 | Requires a no-trade DEMO reconciliation |
| `../rehearsal/demo_reconcile.py`, lines 29, 41–46 | Rejects DEMO executions and bot trade lines |

**The current step 12 reconciliation procedure cannot legitimately certify this used DEMO account.**

Before enabling v15 or its replacement on that account:

1. Establish the final disposition of all nine micros, all three OCO groups, every exit and any surviving orders.
2. Verify flatness independently and obtain complete execution, commission and final USD cash evidence.
3. Preserve the v3 files and reconstruct the actual baseline, confirmed profit, modeled result, trading date, floor and status.
4. Use a reconciliation procedure that supports completed trades and install the reconciled format-9 record while stopped, or use a genuinely separate disposable DEMO account.

Do not bypass the existing guard or establish a fresh baseline solely by moving the old files aside.

The three $0 entry commissions are useful evidence. Confirmation of the entire round turn still requires the exit-side evidence and final cash.

## 7. Installation decision for Tuesday 15 December

| Planned activity | Unmodified v15 | Requirements |
|---|---|---|
| **Installed evaluation regressions** | **YES** | Stage the reviewed hash, compile, confirm the loaded build and complete both installed full-file comparisons. |
| **Flat-account tests** | **YES, conditional** | Reconciled or disposable account, empty `DrillTimes`, `DrillOnly=true`, no existing exposure or outstanding orders. Resolve the changed DEMO history prerequisite. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.4 and §§4.1–4.2, compile and qualify the corrected source, complete installed regressions and flat-account prerequisites, and demonstrate independent recovery. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the same corrections and prerequisites, then successfully calibrate, reconcile while stopped and restart with the measured fee. |

### Calibration with zero commissions

The proposed fee workflow is sound.

I exercised 16 additional end-to-end cases covering long and short, synchronous and asynchronous entries, stop, target, profitable timed exit and unchanged-price timed exit.

Each included unknown-fee calibration, refusal to restart normally with the outstanding marker, simulated stopped reconciliation and restart with `VerifiedRoundTurn=0`.

| One-micro result | Actual net with confirmed zero fees | Modeled net with `CostPerMicro=2` |
|---|---:|---:|
| 40-tick stop | −$20 | −$22 |
| 80-tick target | +$40 | +$38 |
| Favorable one-point timed exit | +$2 | $0 |
| Unchanged-price timed exit | $0 | −$2 |

All calibration trades correctly retained the marker and entered HOLD.

All subsequent verified-zero nonzero-cash cases retired correctly with matching evidence.

**A scratch trade with no actual cash movement remains an intentional exception.** Lines 2307–2315 require observed movement and a post-execution return for a zero-net round trip. With $0 commissions and unchanged cash, the trade remains marked and reaches HOLD after 60 seconds. I reproduced that behavior. Retain stopped reconciliation for that case.

Keep `CostPerMicro=2` when setting `VerifiedRoundTurn=0`.

For the first exposed observation retain the R91 configuration and evidence requirements, including the exact Simulation DEMO identity, active MNQ 03-27, one-minute Last, matching ETH templates, `BacktestChain=false`, `Funded=false`, `DrillOnly=true`, `MaxMicros=1`, one explicitly chosen Chicago time and side, 40/80 ticks and ten minutes.

The original supplied rehearsal settings still specify 40 micros. Use the separate restricted rehearsal configuration and verify the applied settings.

## 8. Required fixes and final assessment

The next revision can remain confined to live order handling.

1. **Prevent FPX authorization from surviving stale order or market evidence during final inspections.**
2. **Distinguish initial protective ID assignment from genuinely conflicting aliases.**
3. **Defer the missing-entry-handle alarm until managed submission returns.**
4. **Close the second drill authorization interval.**
5. **Preserve synchronous duplicate-callback observations and managed cancellation vetoes.**
6. **Reject silently changed terminal entry identities and contradictory returned order types.**
7. **Hash, compile and qualify the corrected source, complete the installed regressions and flat prerequisites, and reconcile the now-used DEMO account.**

The experimental corrections passed the extended offline suites and preserved the complete evaluation outputs. They have not been compiled against the installed NT assemblies or exercised on the test machine.

**RESULT: READY FOR DRILLS AFTER FIXES**