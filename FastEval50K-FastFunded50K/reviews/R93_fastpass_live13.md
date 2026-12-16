# R93 — FastPass50K v16 thirteenth live-mode review

**I would install v16 for the evaluation regressions and flat-account tests. I would make another narrow live-order correction before the first one-micro calibration trade.**

The most important new regression concerns protective orders receiving their first ID. V16 can discard contradictory account evidence and subsequently authorize an emergency FPX or clear a recovery marker prematurely.

The proposed DEMO reset is acceptable for an explicitly new simulation rehearsal, subject to the reconciliation checks in §5.

All strategy line numbers below refer to [FastPass50K_v16.cs](FastPass50K_v16.cs).

## 1. Verification

I worked read-only, offline and without other agents. I compiled and exercised the strategy in anonymous memory using the supplied simulated NinjaTrader services and memory-backed file operations.

| Evidence | Independent result |
|---|---|
| V16 source SHA-256 | `2460f0e33c53ba08cf907993ef086d78773d0637c0cca905c115f99afab53c5e` |
| `compile_SHA256SUMS` | **Exact match** |
| V15 source | Matches the R92-reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| Installed NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 28 retained |
| Durable record | Format 9, unchanged |

The `1B10BD7E…` digest in `compile_receipt.txt` is the installed DLL digest. The statements in `CHANGES.md` and `ANALYZER.md` that compilation against the installed assemblies remains outstanding are obsolete.

### Independent test results

| Test | Result |
|---|---:|
| Delivered-source callback suite | **855 groups, 8,856 checks, zero failures** |
| Instrumented suite | **893 groups, 9,023 checks, zero failures** |
| Comparison with supplied callback logs | Both identical |
| Existing bracket permutations | 360 passed |
| Additional R93 groups | 352 |
| Unmodified v16 with extended suite | 1,041 passed, 166 failed |
| Experimental corrections, extended ordinary suite | **1,207 groups, 9,798 checks, zero failures** |
| Experimental corrections, extended instrumented suite | **1,245 groups, 9,965 checks, zero failures** |
| V16 evaluation replays | Three exact matches |
| Experimental corrections, evaluation replays | Three exact matches |

The additional failures include permutations of the same underlying defects. They are not 166 independent defects.

The experimental corrections below compiled offline with C# 7.3 and warnings treated as errors. I did not modify the delivered files.

Actual NT callback ordering, Windows exclusive sharing, independent recovery and the installed Analyzer remain to be demonstrated.

## 2. Disposition of R92 §8 items 1–6

| Item | Disposition | Evidence and remaining work |
|---|---|---|
| **1. Prevent stale FPX authorization** | **Partly** | Lines 2492–2510, 2635–2648 and 2968–2977 fix the original waits, price changes and contention cases. A failed final check can still discard transient fill evidence and permit FPX on the next audit. |
| **2. Distinguish first protective ID assignment** | **Partly** | Lines 1411–1418 release all 32 supplied clean variants and preserve the supplied adverse cases. An intervening account observation can still block a valid first ID. More seriously, changed price or type evidence can disappear. |
| **3. Defer the missing-entry-handle alarm** | **Partly** | Lines 2745–2747 prevent the premature alarm. A transient account entry that disappears before a null or exceptional return can lose the specific intervention alarm entirely. |
| **4. Close the second drill authorization interval** | **Done for the specified interval** | Lines 999–1005 fix the second account wait. The added authorization and fee queries create another, narrower interval described in §3.4. |
| **5. Preserve synchronous observations and cancellation vetoes** | **Partly** | The four added callback paths work. The mutable entry object can still change during logging before its cancellation state is frozen. The no-callback return path also misses this evidence. |
| **6. Reject changed terminal entry identities and contradictory types** | **Partly** | Lines 1030–1035 correctly reject the supplied same-reference return changes and non-market returns. A silently changed callback handle can escape when the managed return is a separate valid copy or null. |

The implementer followed the six R92 corrections closely. The additional findings arise principally from combinations and observation timing.

## 3. Live defects relevant to the planned steps

### 3.1 HIGH — First-ID handling can release contradictory protective evidence

**Lines 1411–1418, 2584–2599 and 2607–2626. New v16 regression.**

`Remember()` now makes an exception for an unchanged protective object acquiring its first ID.

However, `ObserveUnbound()` considers two observations duplicates without comparing their order type, stop price or limit price.

I reproduced the following sequence on a scheduled micro.

1. Observe a Working protective order with a blank ID and the correct price.
2. Observe that same object again with a changed price, still with a blank ID.
3. Restore the original price and establish its first ID and managed callback.
4. Remove the account row and receive its managed cancellation.
5. Either cancel the other leg and allow the shortage interval to expire, or fill the other leg and supply matching cash and commissions.

The second observation is discarded. V16 consequently treats the first-ID assignment as unchanged.

| Outcome before a matching terminal account refresh | V15 | V16 |
|---|---:|---:|
| Emergency FPX, $1 fee fixtures | 0/8 | **8/8** |
| Premature marker retirement, $1 fee fixtures | 0/8 | **8/8** |
| Emergency FPX, zero-fee fixtures | 0/8 | **8/8** |
| Premature marker retirement, zero-fee fixtures | 0/8 | **8/8** |

Both directions, both protective legs and synchronous and asynchronous entry delivery reproduced the regression.

I also reproduced 48 timed exits after an intervening contradictory type or price observation.

#### C# 7.3 correction

At 2594–2595, extend the duplicate condition.

```csharp
if (prior.Id == item.Id && prior.Oco == item.Oco &&
    prior.State == item.State &&
    prior.Filled == item.Filled &&
    prior.Quantity == item.Quantity &&
    prior.Type == item.Type &&
    prior.Stop == item.Stop &&
    prior.Limit == item.Limit)
```

Retain the existing `RequireRefresh` merge.

Use the shared first-ID test in §3.2 as well.

The experimental correction withheld all 32 emergency and retirement cases until the matching terminal refresh. All then released correctly.

### 3.2 HIGH — A valid first protective ID can still prevent timed liquidation

**Lines 1411–1418 and 2720–2725. Residual R92 §3.2 defect.**

The supplied clean first-ID fixtures deliver the managed callback immediately after assigning the ID.

I inserted just one additional observation between assignment and that callback.

1. Observe the Working protective object with blank ID and matching OCO.
2. Assign its first ID without changing anything else.
3. Observe the account through another callback or watchdog audit.
4. Deliver the managed Working callback.
5. Reach the ten-minute deadline.

The peer test at 2722 considers the earlier blank ID an ambiguous alias. It sets `RequireRefresh` before `Remember()` has an opportunity to apply the new exception.

All eight combinations of direction, protective leg and synchronous or asynchronous delivery withheld the timed FPX.

The exposure remains protected, but the ordinary timed liquidation is unavailable.

#### C# 7.3 correction

Use one definition of an unchanged initial assignment in both locations.

```csharp
private static bool FirstId(OrderObservation a,
    OrderObservation b)
{
    return a.Name == b.Name && a.Signal == b.Signal &&
        a.Action == b.Action && a.Instrument == b.Instrument &&
        string.IsNullOrEmpty(a.Id) &&
        !string.IsNullOrEmpty(b.Id) &&
        object.ReferenceEquals(a.Order, b.Order) &&
        !string.IsNullOrEmpty(b.Oco) &&
        (string.IsNullOrEmpty(a.Oco) || a.Oco == b.Oco) &&
        a.Type == b.Type && a.Stop == b.Stop &&
        a.Limit == b.Limit && a.State == b.State &&
        a.Filled == 0 && b.Filled == 0 &&
        a.Quantity == b.Quantity &&
        (a.State == OrderState.Working ||
         a.State == OrderState.Accepted);
}
```

Replace the exception at 1412–1416 with:

```csharp
!(id == o.OrderId &&
  FirstId(a, new OrderObservation(o))) &&
```

Replace line 2723 with:

```csharp
ambiguous |= unbound.Exists(
    a => peer(a) && !FirstId(a, item)) ||
    orders.Exists(peer);
```

Keep the existing simultaneous-duplicate, OCO-conflict, identity and settlement requirements.

Together with §3.1, this released all eight additional clean cases and preserved the inherited alias and bracket tests.

### 3.3 BLOCKER — A withheld FPX can lose fill evidence before its next attempt

**Lines 2874–2883, 2905–2914 and 2972–2974. Residual evidence problem affecting the new final inspection.**

The original R92 tests establish that adverse conditions prevent the current FPX submission. They do not establish what happens if the adverse evidence disappears before the next audit.

I reproduced a competing exit with this sequence.

1. Reach the scheduled one-micro deadline.
2. During the fresh fourth quote read, expose an additional account-only Filled target.
3. Simultaneously move the quote to the target.
4. `ProtectionSafe()` returns false, so the following `ClosingReady()` is skipped.
5. Remove the temporary account row and restore the market inside the bracket, with the execution and position updates still outstanding.
6. Run the next audit.

**V16 submits FPX.**

The adverse first audit correctly withheld the exit but retained no evidence of the Filled target.

I reproduced related cases involving a transient managed Filled stop or target, position disagreement, position-monitor contention and a busy order collection. A temporary target fill combined with a market touch also escaped at earlier market reads.

This extends an inherited weakness. The fourth quote and immediate collection paths are new in v16.

#### C# 7.3 correction

Preserve managed terminal or higher-fill evidence inside `ProtectionSafe()`, immediately after line 2875.

```csharp
var leg = new OrderObservation(o);
if (Terminal(leg.State) || leg.Filled > c.Executed)
{
    ObserveUnbound(leg);
    dangerous = true;
    continue;
}
```

After line 2905, perform a nonblocking observation when protection itself vetoes dispatch.

```csharp
if (dangerous)
    ClosingReady(remaining, out _, out _, true);
```

At line 2973, evaluate both immediate inspections even when the first fails.

```csharp
(!ExposureAgrees(true) |
 !ClosingReady(remaining, out inspect,
               out accounted, true)) ||
```

The single Boolean `|` is deliberate. It ensures that position contention does not suppress an available order observation.

Retain the subsequent protection, connection, session and lifecycle checks.

The experimental correction prevented the competing retries while retaining successful dispatch after ordinary contention cleared.

No local inspection sequence guarantees that the external account remains unchanged after the last observation.

### 3.4 HIGH — Drill authorization can change during the new final queries

**Lines 999–1018 and 2282–2312. New inspection interval.**

The R92 second-wait defect is fixed.

I then changed the cash or drill settings during the final Simulation option query. For a subsequent ordinary observation, I also changed them during the new immediate commission inspection.

| Change | V16 |
|---|---|
| Cached cash changes without a corresponding event | **Entry submitted** |
| `DrillOnly` becomes false | **Entry submitted** |
| `MaxMicros` becomes 2 | **Entry submitted** |
| `DrillAccount` changes | **Entry submitted** |
| `Funded` becomes true | **Entry submitted** |
| Simulation option changes during the prior-fee read | **Entry submitted** |

Both directions reproduced the applicable cases.

The cash event sequence remains effective when an event actually arrives. The parameter-mutation cases demonstrate software behavior under simulated changes. Their availability on a running NT instance remains unverified.

#### C# 7.3 correction

After the existing `CheckCommissions(true)` at 1003, before the immediate exposure and order inspections:

```csharp
allowed = allowed && DrillAllowed();
double dispatchCash = ReadCash();

allowed = allowed && ValidCash(dispatchCash) &&
    Math.Abs(dispatchCash - preCash) <= 0.005;

CheckCommissions(true);
```

After line 1007, retain a final scalar authorization check.

```csharp
if (allowed && type == 4)
    allowed = !BacktestChain &&
        DrillSettingsValid() &&
        DrillAccount == liveAccount.Name;
```

Retain all original cash-sequence, parameter, connection and lifecycle checks.

This withheld all 22 additional adverse cases. The unchanged controls dispatched normally.

The correction closes the demonstrated intervals. It cannot make independent platform getters an atomic transaction. Keep the applied settings fixed during each rehearsal.

### 3.5 HIGH — Managed cancellation evidence can disappear during logging

**Lines 1039–1052, 1109–1112 and 1139–1141. Residual R92 §4.1 defect.**

The new veto detects `CancelPending`, `CancelSubmitted` and `Unknown` when those states survive until the observation at 1140.

However, the strategy logs the callback first. The mutable order can change during `Print()` or log-file I/O.

I supplied a Working callback value while the actual order object showed one of the adverse states. During logging, the object returned to Working.

I also supplied the adverse state on a managed entry return without any synchronous callback and changed it during the entry-return log.

After 31 seconds, v16 cancelled the stale Working handle.

All 16 cases covering the three veto states and an unreported Filled state, both directions and both paths reproduced the cancellation.

#### C# 7.3 correction

Freeze the object before logging at 1109.

```csharp
var atCallback = new OrderObservation(order);
string callbackId = atCallback.Id;
```

Replace lines 1140–1141 with:

```csharp
bool veto = VetoCancel(orderState) ||
    VetoCancel(atCallback.State);

if (veto ||
    (Terminal(atCallback.State) &&
     atCallback.State != orderState) ||
    atCallback.Filled > filled)
    ObserveUnbound(atCallback, veto);

if (VetoCancel(order.OrderState))
    ObserveUnbound(new OrderObservation(order), true);
```

At 1044, make the return observation an independent condition so it also runs immediately after first binding.

```csharp
if (entryActive && !ownershipLost &&
    placed != null && !entryTerminalState.HasValue)
```

Keep its existing body.

This preserved the cancellation vetoes and unreported fills before logging could erase them.

### 3.6 HIGH — A changed terminal callback handle can escape return validation

**Lines 1029–1043, 1379–1389 and 2652–2655. Residual R92 §4.2 defect.**

V16 checks the returned object's ID. The callback-established `entryOrder` can be a different object.

I reproduced the following.

1. A synchronous Cancelled 0 callback establishes managed handle A.
2. That handle silently changes to B or loses its ID.
3. The entry method returns a separate, correctly cancelled copy bearing A, or returns null.
4. The account displays the changed callback handle.

V16 retired the recovery marker without HOLD.

The same-reference check in `KnownEntry()` permits the changed handle through the account inspection.

All ten additional adverse cases retired, including variants with previously observed cancellation evidence.

#### C# 7.3 correction

Immediately before the existing condition at 1029:

```csharp
if (entryActive && entryTerminalState.HasValue &&
    entryOrder != null && entryIds.Count != 0 &&
    !entryIds.Contains(entryOrder.OrderId))
    LoseOwnership("conflicting managed entry return " +
        entryName);
else if (entryActive && placed != null &&
```

Continue with the existing returned-order condition.

This checks the callback-established handle independently of the return.

I tested the correction at submission return specifically. A broader permanent ownership-loss check inside every `ClosingReady()` inspection broke the inherited test allowing a subsequently proven alias. The narrower correction preserves that case.

### 3.7 MEDIUM — A disappearing account entry loses the deferred intervention alarm

**Lines 2745–2747. New diagnostic regression.**

An entry can be visible during a synchronous protective callback, then disappear before a null or exceptional managed return.

V16 correctly avoids issuing the alarm inside submission. Afterwards, `entrySeen` is null even though `unbound` contains the earlier observation.

All four null-return and exceptional-return cases lost the specific missing-handle alarm. The generic HOLD and recovery marker remained effective.

#### C# 7.3 correction

Replace the beginning of the alarm at 2745–2746.

```csharp
var seen = entrySeen ??
    unbound.Find(a => a.Name == entryName);

if (!submittingEntry && entryOrder == null &&
    seen != null)
    Hold("account-visible entry " + entryName +
        " ID " + seen.Id +
        " lacks a managed handle, verify fills and cancel " +
        "any working remainder manually now");
```

This preserves the successful early-protection cases and restores the operator warning when the previously observed order disappears.

## 4. `BacktestChain=true`

### Evaluation regression

**I found no v16 change reachable in the supported historical evaluation path that could alter the regression.**

| Changed region | Evaluation effect |
|---|---|
| `SubmitLive()`, 999–1052 | Excluded by the branch at 768 |
| Live order updates, 1120–1164 | Historical branch returns at 1104 |
| Position update, 1204 | Historical branch returns at 1199 |
| Execution update, 1301 | Historical branch returns at 1269 |
| `VetoCancel()` and `Remember()` | Live order handling only |
| Commission, exposure and closing inspections | Live supervision only |
| `TrySubmitExit()`, 2968–2977 | Live FPX only |

The historical evaluation and funded engines are unchanged. The strategy continues to refuse chain mode in realtime.

I independently replayed **2,670,437 observed primary bars across 1,965 trading dates** from the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V16 baseline | 3,853 | 2,368 | 958 | 0 |
| V16 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V16 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all three runs | 3,853 each | 2,368 | 958 | 0 |

All ten modeled session-end entry cancellations matched.

The complete CSVs, including their headers, all 14 columns and final rows, matched after line-ending normalization.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared all three supplied harness CSVs with the installed-v3 archive.

### Later

The inherited funded-historical limitations remain separate from evaluation acceptance.

- Reuse of an earlier cancelled FPX identity can incorrectly settle a retry and permit a payout.
- Synchronous historical FPX execution before managed return confirmation can fail the run.
- Strict full-range coverage still fails on 10 September 2020.

Before increasing live size, retain the R92 qualification requirement for the nine-micro 3 + 4 + 2 execution split. The inherited temporary-missing-OCO limitation remains.

## 5. Proposed DEMO procedure

**Yes. I accept the proposed new rehearsal evaluation on the same simulation account.**

The clarification that this is a disposable rehearsal evaluation with an explicitly new baseline resolves the earlier concern about preserving an existing evaluation's floor history.

The strategy supports this procedure.

- Lines 1894–1905 detect prior-use artifacts.
- Lines 2027–2032 permit genuinely fresh state initialization.
- Lines 2444–2456 check the configured baseline against current cash.
- Lines 2408–2419 initialize confirmed profit, model profit, daily results and dates.

I independently tested a non-default starting cash balance with the old terminal orders and execution history still present in the simulated account.

The new rehearsal started with zero confirmed profit, zero modeled profit, zero daily result and a relative floor of −$2,000. A subsequent scheduled one-micro entry and timed exit worked.

The one-cent cash mismatch, surviving working order, nonflat position, legacy record and prior lock, log or heartbeat controls all held correctly.

### Required operational details

Complete the proposed procedure with the following checks.

1. **Establish actual closure.** Confirm all nine entry micros and all nine exit micros, the terminal disposition of every order in all three OCO groups and any platform or FPX orders. Confirm no pending submissions, changes or cancellations. Verify flatness across the entire account.

2. **Disable v3 and check again.** Prevent additional morning or midday entries. Capture all activity through confirmed disable, including any effects of disabling the strategy.

3. **Reconcile the cash arithmetic independently.** Preserve the execution IDs, sides, quantities, prices, commissions, opening cash and final USD CashValue. Verify that the change agrees with the complete round trip and any other documented postings. Resolve unexplained differences before the reset.

4. **Document the evaluation boundary.** Preserve the original v3 source, state and log unchanged. Record the account, timestamp, final cash and explicit decision to begin a new simulation rehearsal. Confirm no active account-specific artifacts remain.

5. **Verify the first format-9 record before handoff testing.** Require the recorded cash as `AccountStartBalance`, `FloorOverride=0`, `TrailingDrawdown=2000`, relative `floor=-2000`, empty status, zero profits and daily result, `recoveryRequired=0` and empty pending fields.

There is no need to carry the old rehearsal's modeled profit or floor into the explicitly new evaluation.

### Installation workflow still needs updating

I inspected the adjacent installation material.

| File | Finding |
|---|---|
| `../install_1215/target.env` | Correct tentative v16 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. The installation guard correctly refuses it |
| `../install_1215/install_1215.sh`, 141–161 | Step 12 still requires the old reconciliation receipt |
| `../rehearsal/demo_reconcile.py`, 29 and 41–46 | Rejects prior DEMO executions and bot trade lines |
| `../rehearsal/fp_1_configure_v11.py`, 52 | Sets `AccountStartBalance` to zero |
| Supplied original rehearsal configuration, 57 | Still specifies 40 micros |

Replace the no-trade reconciliation procedure with one that verifies the completed history and documents the new rehearsal boundary. Have step 12 consume that evidence.

Configure the restricted one-micro row with the **explicit recorded balance**, replacing the template's zero value. Verify the applied value through the property readback and startup record.

Do not fabricate a successful old-style reconciliation receipt.

## 6. Installation decision for Tuesday 15 December

| Planned activity | Unmodified v16 | Requirements |
|---|---|---|
| **Installed evaluation regressions** | **YES** | Stage the reviewed hash, compile, confirm the loaded build and complete both installed full-file comparisons. |
| **Flat-account tests** | **YES, conditional** | Complete §5, use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode and no existing exposure or outstanding orders. Establish the clean baseline before testing manual handoff. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.7, hash and compile the corrected build, repeat callback qualification and installed regressions, complete flat-account tests and demonstrate independent recovery. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding requirements, successfully calibrate, reconcile the marked trade while stopped and restart with the measured fee. |

For the installed evaluation comparisons, retain the actual applied-parameter evidence. Identical output alone cannot prove that the extreme live-only settings were applied.

### Calibration configuration

Retain the R92 restrictions.

| Setting | Required value |
|---|---|
| Connection | Simulation |
| Account | Exact dedicated DEMO identity |
| Instrument | Active MNQ 03-27 |
| Series | One-minute Last, matching ETH templates |
| `BacktestChain` | `false` |
| `Funded` | `false` |
| `DrillOnly` | `true` |
| `MaxMicros` | `1` |
| `DrillTimes` | One explicitly chosen Chicago time |
| `DrillSide` | Explicitly chosen `1` or `-1` |
| Stop / target / hold | 40 ticks / 80 ticks / 10 minutes |
| `VerifiedRoundTurn` | `-1` initially |
| `CostPerMicro` | `2` |

Require an advancing successful heartbeat and demonstrated independent recovery authority before exposure.

The supplied 16 calibration and verified-zero restart cases passed independently. The first unknown-fee round trip correctly retains its marker and enters HOLD.

If the measured round turn is genuinely zero, restart after stopped reconciliation with `VerifiedRoundTurn=0` and retain `CostPerMicro=2`.

An unchanged-price, zero-commission scratch trade still intentionally requires manual reconciliation when there is no observed cash movement and subsequent return.

## 7. Required fixes and final assessment

The next revision can remain confined to live order handling.

1. Preserve contradictory protective prices and order types during observation deduplication.
2. Apply the unchanged first-ID exception consistently during account observation and managed binding.
3. Preserve transient closing fills across unsuccessful FPX inspections and retries.
4. Revalidate drill authorization and cash across the added final queries.
5. Freeze managed cancellation evidence before logging and immediately after first return binding.
6. Validate the terminal callback handle independently of the returned order.
7. Restore the deferred missing-handle alarm for disappearing account rows.

The combined experimental corrections passed the extended offline suites and preserved all three complete evaluation outputs. They have not been compiled against the installed NT assemblies or exercised on the test machine.

The DEMO reconciliation and configuration changes in §5 are separate installation prerequisites.

**RESULT: READY FOR DRILLS AFTER FIXES**