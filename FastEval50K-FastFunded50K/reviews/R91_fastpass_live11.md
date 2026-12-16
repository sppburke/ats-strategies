# R91 — FastPass50K v14 eleventh live-mode review

**I would install v14 for the evaluation regressions and flat-account tests. I would correct four live order-handling issues before the first one-micro calibration trade.**

All six requested changes are present in the source. The supplied regression suites pass. Additional tests exposed two regressions in the synchronous entry path, a remaining protective-order evidence problem and a new timing problem in final authorization.

The historical evaluation regression remains intact.

All strategy line references below refer to [FastPass50K_v14.cs](FastPass50K_v14.cs).

## 1. Verification

I worked read-only, offline and without other agents. I compiled and exercised the strategy using anonymous memory and simulated NT services. No supplied files were changed.

| Evidence | Independent result |
|---|---|
| V14 SHA-256 | `3acd07814d1828a19e658088a8385036cdc7261b41fd24e283a79d4cc4aba775` |
| `compile_SHA256SUMS` | **Exact match** |
| Implementation and compiler staging copies | Exact matches |
| V13 source | Matches the R90-reviewed hash |
| Supplied diff | Matches the regenerated changes |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 28 retained |
| Durable record | Format 9, unchanged |

The `1B10BD7E…` digest in `compile_receipt.txt` belongs to the installed DLL. The statements in `CHANGES.md` and `ANALYZER.md` that compilation against the installed assemblies remains outstanding are obsolete.

### Independent tests

I compiled in C# 7.3 mode with warnings treated as errors. The callback tests used memory-backed file operations, including simulated exclusive sharing. The historical replay used the delivered strategy and the local MNQ minute cache.

| Test | Result |
|---|---:|
| Delivered-source callback suite | **479 groups, 7,112 checks, zero failures** |
| Instrumented suite | **517 groups, 7,279 checks, zero failures** |
| V13 negative control | 353 passed, 126 failed as documented |
| Existing bracket permutations | 360 passed |
| Additional ordinary calibration and verified-fee controls | 24 passed |
| Additional adverse and positive cases combined | 64 of 110 failed on v14 |
| Experimental live corrections, extended ordinary suite | **589 groups, 7,494 checks, zero failures** |
| Experimental live corrections, extended instrumented suite | **631 groups, 7,669 checks, zero failures** |
| Baseline evaluation replay | Exact match |
| Documented extreme evaluation replay | Exact match |
| Installation queue's actual extreme settings | Exact match |
| Evaluation replay with experimental live corrections | Both exact matches |

The 64 failures are scenario variants of the issues below, including both directions. They represent considerably fewer independent defects.

Actual NT callback scheduling, Windows file sharing, installed Analyzer behavior and provider operation remain unverified.

## 2. Disposition of R90 §6.2

| Item | Disposition | Evidence and remaining work |
|---|---|---|
| **1. Prevent entry self-contention** | **Done for the specified defect** | Lines 1012–1015, 1028–1034 and 3033–3037. Synchronous cancellation, timeout, late fill and exceptional-return cases pass. Deferring the entire audit introduces a separate evidence-loss problem in §3.1. |
| **2. Freeze duplicate execution attribution** | **Done** | Lines 117–125, 1242–1269 and 1317–1321. Object ID, callback ID, name, action, signal and OCO are compared against the immutable observation. Conflicting copies retained the marker. Valid copies passed. |
| **3. Preserve ambiguous FPX and protective aliases** | **Partly** | Lines 2651–2659 fix the original null-return FPX and protective cases. Protective aliases observed before managed binding can still escape the refresh requirement when OCO evidence is incomplete. See §3.3. |
| **4. Strengthen final authorization checks** | **Partly** | The specified R90 cash, commission, Simulation, cancellation and FPX tests pass. The additional account inspections can invalidate the preceding time, connection and protection decisions. Synchronous observations can also bypass the new cancellation veto. See §§3.1 and 3.4. |
| **5. Freeze drill duration** | **Done** | Lines 74, 832–844, 1002–1005 and 1037–1042. Setup mutation withheld submission, and subsequent mutation did not extend the authorized deadline. |
| **Small §4.5 floor validation** | **Done** | Lines 1918–1919 reject impossible known-baseline floors before creating account files. The separately documented switch-during-first-start limitation remains operationally manageable. |

The first-start procedure in `RECOVERY.md` is appropriate. Establish and verify the reconciled baseline before demonstrating manual handoff.

## 3. Live defects relevant to the planned steps

### 3.1 BLOCKER — Deferring the watchdog loses transient order evidence

**Lines 1012–1015, 1154, 1324 and 3033–3037. New regression.**

The new `submittingEntry` flag prevents the strategy from opening its own exclusive gate twice.

It also suppresses every call to `ClosingReady()` during the entry method. Consequently, an account or managed-order observation available at a synchronous callback can disappear before the first audit.

I reproduced this using the scheduled one-micro path, including `VerifiedRoundTurn=-1`.

| Evidence during `EnterLong` or `EnterShort` | V13 | V14 |
|---|---|---|
| Account entry reports Filled 1 during a Working callback, disappears, then callback reports Cancelled 0 | Marker retained | **Marker cleared** |
| Managed entry object reports Filled 1 during a Working callback, then Cancelled 0 | Marker retained | **Marker cleared** |
| Account entry reports Cancelled, disappears while managed handle remains Working, timeout expires | Cancellation withheld | **Cancellation sent** |
| Account entry reports CancelPending during the callback and disappears | Cancellation sent | **Cancellation still sent** |
| Account-only Filled target appears during a protective callback, disappears, then both legs report cancellation | FPX withheld | **Emergency FPX sent** |

The first, second, third and fifth rows are regressions. The fourth demonstrates a reachability gap in the new cancellation correction.

The watchdog's eventual observation cannot recover the discarded evidence.

#### Small C# 7.3 correction

Continue deferring order decisions. Preserve the order observations during the synchronous callback.

At 3036 restore the ordinary nesting guard.

```csharp
if (watching) { watchAgain = true; return false; }
```

Inside the existing `try`, before `FlushHold()` at 3040, add:

```csharp
if (submittingEntry)
{
    watchAgain = true;
    bool inspect, accounted;

    if (entryActive && validated)
        ClosingReady(filledQty - exitQty,
                     out inspect, out accounted);

    return false;
}
```

Make an unsuccessful observation fail conservatively in the existing catch.

```csharp
catch (Exception e)
{
    if (submittingEntry)
        LoseOwnership("entry observation failed: " + e.Message);
    else
        Hold("watchdog error: " + e.Message);

    return false;
}
```

Keep the existing `finally`, post-return `SafeWatch()` and exceptional-return handling.

This preserved the original self-contention corrections and prevented the premature actions in my additional cases.

### 3.2 HIGH — A synchronous callback can hide a contradictory managed entry return

**Lines 1016–1028. Existing validation gap exposed by the v14 change.**

The managed return is validated only when the entry callback has not already established `entryOrder` and a terminal quantity.

Consider this sequence:

1. Submit the scheduled micro.
2. Receive a synchronous Cancelled 0 callback on order A.
3. The managed method returns a different Working order B.
4. The account collection does not yet show B.

V14 skips validation of B, observes the cancellation of A and clears the durable marker.

I reproduced the same premature retirement with a returned order having the wrong action or a conflicting Filled 1 state.

| Synchronous cancellation followed by | V14 | Experimental correction |
|---|---|---|
| Correct cancelled return | Clean retirement | Clean retirement |
| Different returned ID | **Clean retirement** | HOLD, marked |
| Wrong returned action | **Clean retirement** | HOLD, marked |
| Returned Filled 1 | **Clean retirement** | HOLD, marked |

V13's self-contention happened to prevent retirement in these cases. The validation omission itself predates v14.

I also reproduced a Working callback on a separate copy followed by a returned Filled, CancelPending, Cancelled or Unknown order. Both versions could subsequently cancel the stale Working handle.

#### Small C# 7.3 correction

Replace the guarded validation and binding at 1016–1026 with:

```csharp
if (entryActive && placed != null &&
    (placed.Name != entryName ||
     placed.Instrument != Instrument ||
     placed.Quantity != qty ||
     !ExpectedAction(placed, true) ||
     (entryOrder != null &&
      !KnownEntry(placed, placed.OrderId)) ||
     (entryTerminalState.HasValue &&
      (placed.OrderState != entryTerminalState.Value ||
       placed.Filled != entryTerminalFilled))))
{
    LoseOwnership("conflicting managed entry return " + entryName);
}
else if (entryActive && entryOrder == null &&
         entryTerminalFilled < 0)
{
    BindEntry(placed, placed?.OrderId);
    if (placed == null)
        Hold("entry " + entryName +
             " returned no order, reservation retained");
}
else if (entryActive && placed != null &&
         !entryTerminalState.HasValue)
{
    var obs = new OrderObservation(placed);
    bool veto = obs.State == OrderState.CancelPending ||
                obs.State == OrderState.CancelSubmitted ||
                obs.State == OrderState.Unknown;

    if (veto || Terminal(obs.State) || obs.Filled > filledQty)
        ObserveUnbound(obs, veto);
}
```

Retain the subsequent logging and watchdog call.

The terminal comparison deliberately compares the reported quantities. Requiring the execution ledger to have caught up at this point would incorrectly reject a legitimate Filled callback followed by a delayed execution.

I tested both execution/report orderings, both directions, separate copies and exceptional returns.

### 3.3 HIGH — Pre-binding protective aliases with incomplete OCO evidence still escape

**Lines 1369–1380, 2545–2565, 2651–2659 and 2719–2720. Residual R90 §4.2 defect.**

The new condition handles missing OCO when a corresponding managed protective leg already exists.

Before that leg exists, the peer test requires a nonempty matching OCO. It also fails to retrospectively upgrade an earlier Working observation when the first managed callback establishes a different identity.

I combined the supplied harness's `before binding` and `no OCO` scenarios.

1. Open the scheduled micro.
2. Observe account-only Cancelled stop A, before the stop callback.
3. Remove A.
4. Observe Working stop B with missing OCO.
5. Remove B.
6. Receive cancellation callbacks on the managed reference establishing A and then B, with the correct OCO.

The conflicting Working evidence can now be discarded without a terminal account refresh.

I tested both emergency liquidation and ordinary completed trades.

| Scenario | V14 | Experimental correction |
|---|---|---|
| Both account observations have matching OCO | Correct veto | Correct veto |
| Missing OCO on A | **Premature release** | Wait |
| Missing OCO on B | **Premature release** | Wait |
| Missing OCO on both | **Premature release** | Wait |
| Only Working B observed before managed A | **Premature release** | Wait |
| Subsequently supplied matching terminal account row | Released | Released |

**This matters for ordinary supervised observations.**

With a verified $1 round turn, correct execution fees and matching cash, I reproduced premature marker retirement for both stop and target variants, long and short. Twenty of the 24 ordinary alias variants released prematurely.

For the corresponding emergency-liquidation sequences, v14 could send FPX after the shortage interval.

#### Small C# 7.3 correction

At the beginning of `Remember()` at 1369, retrospectively mark potentially identical earlier protective evidence.

```csharp
if (c.Bracket)
    foreach (OrderObservation a in unbound)
        if (a.Name == c.Name && a.Id != id &&
            (string.IsNullOrEmpty(a.Oco) ||
             string.IsNullOrEmpty(o.Oco) ||
             a.Oco == o.Oco))
            a.RequireRefresh = true;
```

Retain the existing ID, reference, OCO, terminal, settlement and visibility checks.

This correction passed the 360 existing bracket permutations and all 24 additional ordinary retirement variants.

An adapter that permanently removes the required terminal row may require independent reconciliation. Preserve that conservative behavior.

### 3.4 HIGH — Final account inspections can outlive authorization

**Lines 990–1013 and 2901–2922. New timing regression.**

V14 moves the entry authorization before the final commission and account inspections. It also adds another exposure and order inspection after the FPX platform-window check.

Both account inspections can block.

I used a separate harness worker holding the actual `Account.Orders` monitor. After the strategy thread entered its wait, the worker advanced simulated time or changed the account evidence, then released the monitor.

The strategy source was unchanged for these tests.

| Change during the wait | V14 result |
|---|---|
| Entry clock advances from 15:29:59 to 15:30:00 | **Entry sent at cutoff** |
| Entry bar ages to 121 seconds | **Entry sent** |
| Order connection becomes unavailable before its callback | **Entry sent** |
| Simulation authorization changes | **Entry sent** |
| FPX clock advances from 15:59:29 to 15:59:30 | **FPX sent inside platform window** |
| Connection becomes unavailable during final FPX order inspection | **FPX sent** |
| Exposure becomes flat during that inspection | **FPX sent** |
| Managed and account stop price change together to an unsafe price | **FPX sent** |

Both directions reproduced all eight conditions. The corresponding v13 entry tests withheld submission.

The FPX cases arise in the newly added final inspection interval. They demonstrate why comparing the account order to its managed object cannot establish that the revised order still provides valid protection.

#### Entry correction

After line 994, before the cash-sequence comparison, add:

```csharp
if (allowed && flat && type == 4)
{
    allowed = DrillAllowed();
    CheckCommissions();
    flat = AccountFlat() && ExposureAgrees();
}

allowed = allowed && EntryWindow(type, date) && Connected();
```

Keep the existing parameter, cash, lifecycle and manual-HOLD checks.

The repeated commission and flatness checks preserve the R90 cases involving changes during Simulation authorization.

#### FPX correction

Allow `ProtectionSafe()` at 2769 to reuse a recently observed market price.

```csharp
private bool ProtectionSafe(int remaining,
    bool observeOnly = false, double? quote = null)
```

Replace line 2804 with:

```csharp
double market = quote ??
    (pSide > 0 ? GetCurrentBid() : GetCurrentAsk());
```

Inside the final gate, replace the initial condition at 2901–2903 with:

```csharp
double quote;

if (gate == null ||
    !ExposureAgrees() ||
    !ClosingReady(remaining, out inspect, out accounted) ||
    !ProtectionSafe(remaining, false,
        quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk()) ||
    !Connected() || PlatformWindow() ||
    !ClosingReady(remaining, out inspect, out accounted) ||
    !ExposureAgrees() ||
    !ProtectionSafe(remaining, false, quote) ||
    !Connected() || PlatformWindow() ||
```

Continue with the existing condition beginning `remaining != filledQty - exitQty` at 2904.

This version re-evaluates the actual protection after the order refresh without introducing another market-price query during that evaluation.

All 16 long/short lock-delay cases withheld dispatch with the experimental corrections.

No sequence of local checks can guarantee an unchanged external account after the last observation. These patches address the demonstrated avoidable intervals.

## 4. `BacktestChain=true`

### 4.1 Evaluation

**I found no material v14 change reachable in the supported historical evaluation configuration.**

The relevant changes are isolated as follows.

| Region | Evaluation effect |
|---|---|
| Funded order tracker and settlement checks, 584–621 | Funded only |
| `ExitPosition()`, 780–798 | Original evaluation dispatch retained at 796–797 |
| Historical order updates, 1048–1080 | Original evaluation FPX cancellation release retained |
| Historical execution updates, 1178–1237 | New validation guarded by `Funded && State == State.Historical` |
| Live entry, cancellation, protection and watchdog changes | Outside historical evaluation |
| Floor prevalidation, 1918–1919 | Live startup only |
| Drill-duration capture | Live configuration only |

The protected source comparisons confirmed unchanged evaluation setup, clock, yardstick, signals, sizing, `BacktestExecution()`, CSV generation and properties.

I independently replayed **2,670,437 observed primary bars over 1,965 trading dates**.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V14 baseline | 3,853 | 2,368 | 958 | 0 |
| V14 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V14 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental live corrections, baseline | 3,853 | 2,368 | 958 | 0 |
| Experimental live corrections, extreme | 3,853 | 2,368 | 958 | 0 |

All outputs matched the complete archived CSV after line-ending normalization, including all 14 fields and the final row.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

```csv
2026-12-08 09:48:00,2026-12-08 11:16:00,1,3,26538.25,26602.75,2,2368,-618.00,3,400,1200,-2000.00,508.6250
```

All ten modeled session-end entry cancellations matched.

The actual extreme installation queue uses `VerifiedRoundTurn=1000000` and different malformed strings from `ANALYZER.md`. I separately exercised those settings successfully.

### 4.2 Funded historical mode — later

V14 fixes the specific R90 partial-cancellation ordering, silent FPX return and contradictory economic-evidence fixtures. The implementation also encompasses funded changes beyond the five live corrections.

Two funded limitations remain relevant to eventual qualification.

**HIGH, funded only — A retry can inherit an earlier FPX cancellation.**

Lines 584–608, 620 and 784–793.

I reproduced a cancelled FPX followed by a distinct returned retry object carrying the previous order ID. `FundedOrderFor()` reused the already-settled tracker. `CheckFundedSettlement()` immediately cleared `pex` for the retry.

A subsequent target fill permitted completion and a **$500 fifth-day payout** without any terminal evidence for the new request. The distinct-ID control correctly withheld settlement.

A conservative correction is to capture the tracker count immediately before the managed exit:

```csharp
int countBefore = fundedOrders.Count;
```

After assigning `fundedFpx`, before calling `CheckFundedSettlement()`:

```csharp
if (fundedOrders.IndexOf(fundedFpx) < countBefore)
    FailFundedRun("Reused funded FPX");
```

This passed the existing suite and withheld the reproduced payment. Actual historical identity behavior still needs verification.

**MEDIUM, funded only — Synchronous FPX execution fails conservatively.**

Lines 787–793 and 1210. A genuine historical execution delivered inside the managed exit call precedes confirmation of `fundedFpx`. I reproduced v13 completion and v14 failure for that ordering.

The implementer correctly documents this limitation. Eventual qualification requires a provisional identity followed by mandatory return reconciliation if installed NT produces this sequence.

The documented strict full-range historical data failure also remains open.

**Neither funded issue blocks the evaluation-mode DEMO installation.**

## 5. Installation decision for Tuesday 15 December

| Planned activity | Unmodified v14 | Conditions |
|---|---|---|
| **Installed evaluation regressions** | **YES** | Stage the exact reviewed hash, compile, confirm the loaded build and complete both full comparisons. |
| **Flat-account tests** | **YES** | Reconciled or disposable account, `DrillOnly=true`, empty `DrillTimes`, flat account and no outstanding orders. Establish the baseline before handoff testing. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.4, compile the corrected hash, repeat callback qualification and installed evaluation regressions, and complete the flat-account prerequisites. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the same corrections and prerequisites, then successfully calibrate, reconcile the marked trade while stopped and restart with the measured fee. |

### Installation workflow

The revised workflow addresses the material R90 §6.3 concerns. I confirmed the separate evaluation queues, explicit paths, full comparisons, reconciliation prerequisite and separate one-micro configuration.

The tentative `target.env` contains the correct v14 digest. At inspection, `../src/FastPass50K.cs` still had the `715f7b5c…` digest. The installation guard correctly prevents that source from proceeding. Complete the planned staging before installation.

For a corrected revision, update both the source digest and identifying build text.

Retain the actual applied-parameter evidence. A matching evaluation output cannot independently establish that the extreme properties were applied because those properties deliberately have no effect on evaluation.

### Calibration and observation acceptance

The positive one-micro tests covered both directions, synchronous and asynchronous entry, stop, target and timed exits, and both unknown and verified commissioning.

The expected calibration HOLD and retained marker were observed in every positive unknown-fee case. Verified-fee controls retired correctly with matching cash and modeled results.

On the installed machine retain the R90 requirements:

- Dedicated exact DEMO identity on Simulation, active MNQ 03-27, one-minute Last and matching ETH templates.
- `BacktestChain=false`, `Funded=false`, `DrillOnly=true`, `MaxMicros=1`.
- One explicitly authorized Chicago time and side, 40/80 ticks, ten minutes.
- Initial `VerifiedRoundTurn=-1`.
- Confirmed independent recovery control, advancing watchdog and clean durable record.
- Actual execution, protection, OCO, commission and cash evidence.
- Stopped reconciliation of the calibration marker and clean restart before ordinary observations.

Continue to postpone the exposed variants of drills 11, 14 and 15 pending the corrected source and installed independent-recovery evidence.

## 6. Required fixes and final assessment

The next revision can remain narrow.

1. **Preserve synchronous order observations while deferring watchdog actions.**
2. **Validate managed entry returns even when a synchronous callback has established an order.**
3. **Retain pre-binding protective alias evidence with incomplete OCO information.**
4. **Recheck entry and FPX authorization after potentially blocking account inspections.**
5. **Hash, compile and qualify the corrected source, then complete the installed regressions and flat-account prerequisites.**

The experimental corrections passed the extended offline suites and preserved the full evaluation results. They have not been compiled against the installed NT assemblies or exercised on the test machine.

**RESULT: READY FOR DRILLS AFTER FIXES**