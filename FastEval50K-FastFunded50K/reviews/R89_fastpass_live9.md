# R89 — FastPass50K v12 ninth live-mode review

**I would proceed with offline regression, flat-account drills and carefully supervised one-micro calibration. I would still postpone deliberate protection removal, interruption with exposure and an actual unresolved-position restart. Funded mode remains unqualified.**

V12 fixes the specific R88 examples. I independently reproduced those fixes and the historical results. I also found a remaining one-micro FPX retry defect, a race in the new recovery switch, new submission-time exposure windows and a funded execution-identity regression that can award an unearned payout.

The historical evaluation engine remains intact.

## 1. Verification

I worked read-only, offline and without other agents. I made no changes to the supplied files, installation, configuration or account.

| Evidence | Result |
|---|---|
| SHA-256 of `FastPass50K_v12.cs` | `66f6a96eda6fe6fd0f4b5050912b64b7c4870b79e41cbd3a5b833cefcbdcb536` |
| `compile_SHA256SUMS` | **Exact match** |
| Implementation, archived I89 and compiler staging copies | Exact matches |
| Installed NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| Supplied v11-to-v12 diff | Exact match to regenerated absolute-path diff |
| NinjaScript properties | All 28 retained, including attributes, declaration order and defaults |
| Durable account record | Format 9, same 17 keys |

The `1B10BD7E…` digest in the receipt belongs to the installed DLL. The supplied compilation evidence supersedes the statements in `CHANGES.md` and `ANALYZER.md` that compilation against the installed assemblies remains outstanding.

Compilation is established. Installation of this particular source and actual NinjaTrader execution remain separate checks.

### Independent tests

I compiled the delivered strategy in memory with Roslyn in C# 7.3 mode, using the supplied simulated NT services. I substituted memory-backed storage, added adversarial callback and timing cases, and replayed the local MNQ minute cache. I also freshly calculated the Python evaluation and funded references.

| Test | Independent result |
|---|---|
| Delivered-source callback suite | **234 groups, 6,038 checks, zero failures** |
| Instrumented commit suite | **240 groups, 6,068 checks, zero failures** |
| V11 negative control | 162 passed, 54 failed, as documented |
| Ordinary bracket permutations | 360 passed |
| Seed-42 synthetic v11/v12 comparison | Identical trade and payout outputs |
| Evaluation baseline and extreme settings | Exact 3,853-row CSV matches |
| Fresh Python evaluation | All 14 reference fields matched |
| Four funded diagnostic comparisons | Exact shared fields and payouts |
| Four strict full-range funded runs | All failed on 10 September 2020 |
| New late-alias FPX case | **Competing retry reproduced** |
| Recovery switch during final authorization | **Order calls after manual latch reproduced** |
| New funded execution-ID conflict | **Incorrect $500 payout reproduced** |
| Integrated proposed corrections | Original callback suite passed, historical results preserved |

The testing establishes software behavior under controlled observations. It cannot establish actual NT dispatcher ordering, Windows file-sharing behavior, provider response, native protection or execution finality.

All C# line references below refer to [FastPass50K_v12.cs](FastPass50K_v12.cs).

---

## 2. Disposition of R88

The blocking column concerns exposed failure drills. Funded-only findings do not prevent evaluation calibration.

### R88 section 9

| # | Requirement | V12 disposition | Blocks drills? |
|---|---|---|---|
| 1 | Preserve account-first managed FPX, aliases and duplicate contradictions | **Partly.** Original cases pass. A previously unproven alias can still lose its refresh requirement when subsequently proven. Managed-entry evidence can also be discharged prematurely. | **Yes** |
| 2 | Capture execution callback IDs and refuse unproven cancellation handles | **Done for the specified changes.** Lines 1008–1047, 1158–1191, 1218–1276, 1324–1342. Duplicate execution identity remains less rigorous. | No for original cases |
| 3 | Move commission inspection and close remaining cash-transition gaps | **Partly.** Original scan and cash cases pass. The new switch probe introduces another blocking operation after final observations. Some post-reservation cash evidence is still discarded. | **Yes** |
| 4 | Prevalidate static scheduled-drill restrictions | **Done.** Lines 395–401, 769–805, 1681–1686. Original invalid configurations leave no account artifacts. Other first-start failure paths remain. | No for original cases |
| 5 | Reconcile rehearsal account, verify one-micro settings and calibrate fees | **Partly.** Code gate and revised rehearsal settings exist. Actual reconciliation, applied settings and fee evidence are outstanding. | **Yes** on existing DEMO |
| 6 | Actual installed evaluation regressions | **Not completed.** Compilation and independent offline regression pass. No actual v12 NT Analyzer results supplied. | **Yes** |
| 7 | Independent, noncompeting operator recovery | **Partly.** Substantial switch and procedure implemented. The handoff is not serialized with authored order calls, and independent operational capability remains undemonstrated. | **Yes** |

### Individual findings

| R88 | V12 disposition and evidence | Blocks drills? |
|---|---|---|
| 3.1 | **Done.** Lines 2495–2506. Account Cancelled 1 followed by managed PartFilled 1 retained the veto. A clean refresh allowed one residual exit. | No |
| 3.2 | **Partly.** Lines 2337–2342, 2469–2483 and 2524–2531 fix the supplied aliases and both duplicate enumeration orders. Late proof of an alias and simultaneous contrary entry evidence remain defective. | **Yes** |
| 3.3 | **Done for R88's prescribed cases.** Callback IDs are captured correctly, the silently changed cancellation handle is refused, and the manual-remainder alarm occurs when ownership is lost. Duplicate execution IDs still need strengthening. | No for original cases |
| 3.4 | **Partly.** Lines 933–951 correctly move the scan. All nine supplied injection cases pass. The subsequent filesystem probe can invalidate earlier position, fee and cash observations. | **Yes** |
| 3.5 | **Partly.** Lines 1965–1971 and 2113–2119 fix both original examples. The reservation-to-baseline interval at 870–894 remains uncovered. | **Yes** for cash qualification |
| 3.6 | **Done for the static drill restrictions.** Invalid maximum, side, mode, connection, account, schedule, distances and bars all passed corrected first-enable tests. | No |
| 4.3 | **Done for tracked orders.** Lines 600–605, 985–996 and 1120 require settlement in both modes, including complete endpoints. Incorrect identity merging can still make a tracked order appear settled. | Funded only |
| 4.4 | **Partly.** Original OCO, action, instrument, 17:00 and declared-end cases pass. A contradictory execution callback ID can now merge two different orders. Additional identity gaps remain. | Funded only |
| 4.5 | **Partly.** Original wrong-action, foreign-signal and invalid-quantity cases pass. Duplicate executions, invalid prices and unrequested exits can still enter funded accounting. | Funded only |

I would retain the evaluation sizing, existing funded economics, persistent recovery marker and conservative reconnect policy.

---

## 3. Recovery switch and `RECOVERY.md`

**The switch is useful, but it does not yet meet R88 §7's strict noncompetition condition.**

### 3.1 What works

The main implementation is at lines 1620–1669, 1716–1734, 2087–2095, 2741–2756 and 2854–2883.

I confirmed the following behaviors.

| Condition | Observed behavior |
|---|---|
| Switch present before entry | No entry |
| Switch detected between stop and target setup | No target or entry |
| Established protected long or short | No authored exit after ordinary detection |
| Working or partially filled entry | No cancellation after ordinary detection |
| Pending FPX | Timeout monitoring continues, no replacement after detection |
| Closing executions and matching cash after detection | Original recovery marker retained |
| Switch removed | HOLD persists, no automatic reactivation |
| Switch inaccessible | Manual restriction latched |
| Timer dispatch delayed | Timer can detect transitions before dispatch |
| Marked restart with switch present and valid connection | Observation-only startup, no adoption or new orders |

The distinction in `RECOVERY.md` between ordinary HOLD and manual HOLD is correct and important.

The procedure also correctly warns that previously submitted orders, broker activity, OCO handling, platform session liquidation and `StopCancelClose` can still execute.

### 3.2 BLOCKER — Detection and order submission are separate operations

**New in v12. Lines 879–884, 936–951, 1324–1342, 1633–1668 and 2704–2722.**

`manualLock` serializes probes. It does not serialize a probe with the managed order call that follows.

There are two separate problems.

#### File creation after the last probe

An operator can create the file after `ExistsChecked()` has sampled absence and before the strategy calls an order method.

I reproduced this for both bracket-setup calls and cancellation.

| Injection | Calls before creation | Calls after |
|---|---:|---:|
| Before `SetStopLoss` | 0 | 1 |
| Before `SetProfitTarget` | 1 | 2 |
| Before `CancelOrder` | 3 | 4 |

The file existed when the subsequent call occurred.

#### An already latched manual restriction can also be missed

At line 950, `manualHold` is evaluated **before** `DrillAllowed()`. At 2705–2706, the switch is evaluated before the final connectivity and platform-window checks.

I injected a real worker-thread timer observation during those later checks, with custom-event dispatch delayed.

| Case | `manualHold` before order call | Actual result |
|---|---|---|
| Scheduled one-micro entry | True | **Entry submitted** |
| Exit of one protected micro | True | **FPX submitted** |

I also exercised an adversarial reentrant-dispatch variant of the entry case. The harness produced `MANUAL ON` and a completed, held heartbeat before the entry call.

Whether NT permits that particular reentrant dispatch requires platform verification. The separate worker-latch case already establishes the software race.

The supplied switch tests intervene before the final probes. They do not cover these intervals.

### 3.3 HIGH — Automatic retirement can race switch creation

**New in v12. Lines 1925–1943.**

The final state replacement checks the switch, acquires the worker locks and replaces the marked record.

I created the switch just after the final absence observation. With otherwise matching evidence, the strategy replaced the outstanding marker with a clean record.

The existing locking correctly prevents published cash or disconnect events from passing through the final check. File creation is outside those locks.

### 3.4 Proposed C# 7.3 correction

Move all potential blocking switch I/O ahead of the final account checks, and establish a shared exclusive interlock between the order caller and the operator's switch creator.

One small implementation uses an additional persistent sibling file, `DEMO123.manual.gate`.

```csharp
private FileStream OrderGate()
{
    FileStream gate = null;

    try
    {
        gate = new FileStream(
            manualPath + ".gate",
            FileMode.OpenOrCreate,
            FileAccess.ReadWrite,
            FileShare.None);

        if (!CheckManualSwitch())
            return gate;
    }
    catch (Exception e)
    {
        lock (holdLock) manualHold = true;
        Hold("manual gate unavailable, reconcile before restart: "
             + e.Message);
    }

    if (gate != null) gate.Dispose();
    return null;
}
```

Use a separate `using` scope around each live order action. For example, replace lines 879–880 with:

```csharp
using (var gate = OrderGate())
{
    if (gate == null || manualHold || terminating) return;
    SetStopLoss(entryName, CalculationMode.Ticks, st, false);
}
```

Apply the same protection to the target, entry, cancellation, FPX including retries, and final marker replacement.

The operator's switch creator must participate in the same protocol.

```csharp
using (var gate = new FileStream(
    path + ".gate", FileMode.OpenOrCreate,
    FileAccess.ReadWrite, FileShare.None))
using (var request = new FileStream(
    path, FileMode.CreateNew,
    FileAccess.Write, FileShare.None))
{
    request.Flush(true);
}
```

Here `path` is the full `.manual` filename.

If the operator cannot acquire the gate, the handoff has not completed. The operator must establish the outcome of the outstanding request and retry the handoff. An independent emergency channel remains essential.

Do not hold `cashLock` or `holdLock` across NT order calls. Those calls can produce synchronous callbacks.

I tested this approach with simulated exclusive file access. All seven additional handoff cases passed, including operator contention, both bracket calls, entry, cancellation, FPX and marker replacement. Actual Windows exclusive-sharing behavior and reentrant NT callbacks still require testing.

**Simply adding another `File.Exists()` or volatile check cannot guarantee exclusion throughout the check-to-call interval.** An ordinary Explorer-created file bypasses the proposed shared interlock.

### 3.5 Required changes to `RECOVERY.md`

I would retain the document and amend these sections.

| Lines | Required amendment |
|---|---|
| 3–5, 15–28 | Replace direct file creation with the serialized switch-creation procedure. Distinguish a request, detection, successful handoff and independently confirmed order status. |
| 20–28 | Require a fresh acknowledgment from the correct running instance. Include a run identifier in acknowledgment and heartbeat messages. An old session's output must not satisfy the check. |
| 28–37 | If confirmation is absent, explicitly establish that the old strategy cannot still submit before assuming sole liquidation authority. Access to a second account view alone does not establish that. |
| 34–36 | Specify the recovery sequence for a remaining working sibling, unresolved FPX and late entry fill. Recalculate signed exposure after each terminal event and identify who owns the next close. |
| 37–39 | Explain the limited monitoring available after restart. The restarted strategy has no previous execution ledger or bracket ownership. |
| 52–68 | Keep the switch installed through shutdown and durable-record reconciliation. Remove it only when the previous instance is stopped, the account is safe and the replacement configuration is ready. |

Two additional operational defects deserve explicit mention.

**Fresh manual startup.** Lines 1686–1733 create lock, log and heartbeat evidence before normal reconciliation. Starting a previously unused account with the switch already present can leave no state file. I reproduced a subsequent corrected restart failing the missing-state check. Establish a clean, reconciled record before testing manual startup, or explicitly reconcile this case. Preserve the prior-use safeguard.

**Misleading restart evidence.** A monitoring restart with invalid state can still produce a `recovery required=False` shutdown message because the record never loaded successfully. That message cannot certify a clean record. Include `stateOk` and `validated` in the shutdown and heartbeat diagnostics.

A scheduled-drill restart while disconnected can also fail `ConfigureDrills()` before the switch is sampled. In that case there is no watchdog and no `MANUAL ON` acknowledgment.

---

## 4. Remaining live defects and corrections

### 4.1 BLOCKER — A late-proven FPX alias can release contradictory Working evidence

**Inherited defect, incompletely corrected. Lines 1047–1057, 1240–1277, 2369–2389, 2462–2473 and 2530–2531.**

This is the most important remaining order-evidence problem.

I reproduced it with a scheduled one-micro drill.

1. Establish a protected micro.
2. Request an FPX with known ID A.
3. Receive the strategy's Cancelled 0 callback for A.
4. Observe an account-only Working 0 row for the same unique FPX name under ID B. B is not yet proven.
5. Remove the account row.
6. Receive another Cancelled 0 callback on the original managed reference, now identifying B.
7. Allow the 30-second refusal interval to expire.

| Version | FPX calls without terminal account refresh |
|---|---:|
| V11 | 2 |
| V12 | **2** |
| Corrected v12 | 1 |
| Corrected v12 after matching terminal refresh | 2 |

Ownership remained intact throughout the failing v12 sequence.

At line 2472, the unbound Working B observation has no refresh requirement. Later, `Remember()` proves B and `ObservationResolved()` discards the Working observation without a subsequent terminal account refresh.

V12 also fails an account-first variation involving contrary A and B rows before B becomes proven.

**Patch** the unmatched closing-order branch at 2470–2472.

```csharp
bool ambiguousFpx = closes.Exists(c =>
    c.Name == item.Name && c.Requested > 0 &&
    (c.Order != null ||
     orders.Exists(a => a != item && a.Name == item.Name)));

ObserveUnbound(item,
    repeated || ambiguousFpx ||
    (!Terminal(item.State) && SawTerminal(item)));
```

Keep the existing requirement for a matching, settled, visible order before releasing refresh-required evidence.

This patch preserved the original retry, partial-fill and bracket-permutation controls.

### 4.2 HIGH — Managed entry evidence can clear against the same contradictory snapshot

**Residual defect in the new evidence handling. Lines 2407–2412 and 2524–2531.**

I delivered a Cancelled 0 entry callback while the managed object still showed Working. A separate account row already showed Cancelled 0.

V12 detected the contrary managed state and immediately discharged that evidence using the account row from the same inspection.

After the row disappeared and the managed object changed to Cancelled, v12 retired the reservation without a fresh account observation.

I also confirmed that a managed PartFilled 1 observation without an account row can be forgotten if the subsequent callback says Cancelled 0.

Require agreement of both current views before releasing the entry refresh.

```csharp
if (entryOrder != null &&
    !Terminal(entryOrder.OrderState))
{
    var managed = new OrderObservation(entryOrder);
    bool stale = entryTerminalState.HasValue ||
                 SawTerminal(managed);

    if (stale || managed.Filled > filledQty)
        ObserveUnbound(managed, stale);
}

bool entryRefreshed =
    entryVisible &&
    EntrySettled(entrySeen.State, entrySeen.Filled) &&
    EntrySettled(entryOrder.OrderState, entryOrder.Filled);
```

At 2498, also extend the managed contradiction check to protective orders by removing `c.Requested > 0`.

I reproduced a managed stop appearing Working after an account cancellation, followed by disappearance of the account row. Once both cancellation callbacks subsequently arrived, v12 could send FPX without refreshed evidence. The amended check retained the veto.

### 4.3 HIGH — The new filesystem probe creates another submission race

**New in v12. Lines 933–951, 1928–1942 and 2704–2722.**

R88's original final commission-scan cases are fixed.

The problem has moved to the switch probe.

`File.GetAttributes()` can stall. The strategy performs that operation after its final cash and exposure observations, and after its final closing-order inspection for FPX.

I injected changes during the final switch probe while it still reported absence.

| Change during probe | V12 | Corrected integration |
|---|---|---|
| Entry account becomes exposed | **Entered** | Withheld |
| Previously recorded commission changes | **Entered again** | Withheld |
| Position becomes flat before FPX | **Submitted FPX** | Withheld |
| Protective target becomes Filled before FPX | **Submitted FPX** | Withheld |
| Cached final cash changes during retirement | **Cleared marker** | Retained marker |

Move the final checks inside the shared gate.

For the entry, retain the existing early commission inspection, then perform the following inside the gate before calling `EnterLong` or `EnterShort`.

```csharp
CheckCommissions();
double finalCash = ReadCash();
bool flat = AccountFlat() && ExposureAgrees();

lock (cashLock)
    changed = preSequence != cashSequence;

if (changed || feeConflict || !ValidCash(finalCash) ||
    Math.Abs(finalCash - preCash) > 0.005 ||
    !flat || !Connected() || !EntryWindow(type, date) ||
    held || terminating || !liveStarted || !validated)
{
    Hold("entry aborted, recovery marker retained");
    return;
}
```

Retain the quantity and schedule checks. Finish with the authorization call **before** rereading the lifecycle flags.

```csharp
if ((type == 4 && !DrillAllowed()) ||
    manualHold || held || terminating ||
    !liveStarted || !validated)
    return;
```

For FPX, repeat `ExposureAgrees()`, `ClosingReady()` and `ProtectionSafe()` after acquiring the gate. Check `manualHold`, `terminating` and `watchAgain` again after `PlatformWindow()`, before reserving the attempt.

For final marker retirement, acquire the gate before the last commission, cash, order and position observations. Retain the existing locked sequence check and atomic replacement.

No local strategy can eliminate an external account change immediately following its final authorization. These changes close the demonstrated avoidable I/O intervals.

#### Schedule mutation

Line 944 tests whether `DrillTimes` is nonempty. It does not verify that it still equals the authorized schedule.

Changing `"10:00"` to `"15:12"` during final authorization still permitted the 10:00 submission in my adversarial settings test.

Capture the validated schedule in `ConfigureDrills()` and compare it at the final gate.

```csharp
private string authorizedDrillTimes;

// ConfigureDrills
authorizedDrillTimes = DrillTimes;

// Additional final type-4 refusal
if (DrillTimes != authorizedDrillTimes)
{
    Hold("drill schedule changed, restart required");
    return;
}
```

I regard this as secondary to the account and order races. Actual running-instance property mutation remains to be established.

### 4.4 HIGH — Cash evidence between reservation and bracket setup is lost

**Residual defect. Lines 870–894, 1965–1971 and 2113–2119.**

V12 correctly fixes the R88 zero-net and invalid-zero-fill examples.

Its claim that invalid cash since reservation always prevents an unfilled cancellation from retiring is too broad.

I injected NaN followed by a valid baseline during target setup, after the recovery marker was installed. The entry subsequently cancelled unfilled.

V12 cleared the marker.

The reason is that `preSequence` is captured at line 887, after bracket setup.

Move that capture before installing the reservation.

```csharp
// Before pendingSignal = entryName
lock (cashLock)
    preSequence = cashSequence;
```

Remove the later assignment at line 887. Retain the sequence comparison after `ReadCash()`.

My corrected test withheld submission and retained the marker. The original clean cancellation and zero-net controls still passed.

### 4.5 MEDIUM — Duplicate executions still use mutable order identity

**Inherited. Lines 116–123, 1141–1148 and 1230–1233.**

I replayed an execution ID with identical price, quantity and commission, on the same managed reference, but with a conflicting explicit callback order ID.

V12 classified it as an ordinary duplicate and eventually cleared the marker.

Store the original explicit order ID in `ExecutionStamp`.

```csharp
public string CallbackOrderId;
```

Set it at 1196–1198. Add this condition to the duplicate-conflict check.

```csharp
(!string.IsNullOrEmpty(prior.CallbackOrderId) &&
 !string.IsNullOrEmpty(orderId) &&
 prior.CallbackOrderId != orderId)
```

A conflicting duplicate should require reconciliation. A verified adapter-specific amendment policy could subsequently relax that rule.

### 4.6 MEDIUM — General startup validation can still strand a fresh account

**Inherited. Lines 1686–1706 and 1736–1765.**

The scheduled-drill restrictions are now checked early enough.

General static validation still occurs after account artifacts are created. I reproduced the missing-state refusal on the next enable after initially disabling platform session liquidation.

Split the static checks from the startup logging and execute those checks before `PreparePaths()`.

Preserve the missing-record refusal for genuinely used accounts.

---

## 5. `BacktestChain=true` and funded Analyzer

### 5.1 Evaluation regression

**I found no material v12 change to the historical evaluation path.**

Direct source comparison established that the following regions are identical to v11.

- All 28 properties, attributes and defaults.
- Configure and DataLoaded.
- `Clock`, `TradingAllowed`, `OnBarUpdate`, `NewBotDay` and `NewAccount`.
- Evaluation sizing and historical order submission.
- `BacktestExecution`.
- Strategy 6, VORB, VBreak2 and the underlying calculations.
- Funded preset selection, sizing and economic settlement formulas.

The changed order and execution callback validation runs only in historical funded mode. The switch, cash reconciliation, live startup and protection changes are outside the supported historical evaluation path.

My replay processed **2,670,437 observed primary bars across 1,965 trading dates**.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| Fresh Python twin | 3,853 | 2,368 | 958 | 0 |
| V12 baseline C# | 3,853 | 2,368 | 958 | 0 |
| V12 extreme settings | 3,853 | 2,368 | 958 | 0 |
| Integrated corrected C#, both configurations | 3,853 | 2,368 | 958 | 0 |

The normalized CSV digest was identical.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The final row was:

```csv
2026-12-08 09:48:00,2026-12-08 11:16:00,1,3,26538.25,26602.75,2,2368,-618.00,3,400,1200,-2000.00,508.6250
```

The ten simulated session-end entry cancellations also matched the implementer's result.

Actual NT regression remains mandatory. Use the baseline and extreme configurations in [ANALYZER.md](ANALYZER.md), including complete ordered comparisons of all 14 fields and the entire tail.

### 5.2 Funded historical comparisons

I independently calculated the Python reference using the explicit C# preset parameters. `funded.py` still contains an empty `VERSIONS` dictionary.

| Preset | Strict prefix trades through 9 Sep 2020 | Full diagnostic trades | Payouts | Accounts | Shared-field differences |
|---|---:|---:|---:|---:|---:|
| 0 | 315 | 3,109 | 31 | 2 | 0 |
| 1 | 315 | 3,109 | 31 | 2 | 0 |
| 5 | 318 | 1,972 | 38 | 1 | 0 |
| 10 | 431 | 3,163 | 45 | 1 | 0 |

All four strict prefix runs completed. **All four full-range strict runs failed at rollover from 10 September 2020.**

The diagnostic exception list is:

```text
2020-09-10,2020-09-11,2020-10-23,2025-08-29
```

Each diagnostic run produced the four expected exception messages in the correct order.

The corrected historical accounting also preserved the four diagnostic results.

I independently confirmed the additional history-quality problem on 23 January 2026. That trading date contains only **62 observed minutes**, despite having a normal 16:00 endpoint.

Endpoint completeness alone cannot certify this history.

### 5.3 HIGH — Contradictory historical execution IDs can produce an incorrect payout

**New regression. Lines 573–589 and 1105–1122.**

V12 passes the explicit execution callback ID into `FundedOrderFor()` while ignoring a conflicting nonempty ID on `execution.Order`.

I constructed a fifth-day payout fixture with a listed incomplete rollover.

1. Four completed days have produced $2,080.
2. The fifth trade would earn $520.
3. The closing order reports Filled under ID A.
4. Its execution arrives on a separate order object identifying B, with explicit callback `orderId=A`.
5. The historical position reports flat.
6. The next trading date arrives.

| Result | V11 diagnostic | V12 diagnostic | Corrected |
|---|---|---|---|
| Conflicting execution identity | FAILED | **Accepted** | FAILED |
| Payout | $0 | **$500** | $0 |
| Balance after attempted settlement | $2,600 | $2,100 | $2,600 before validation |

The old diagnostic tracker retained two unresolved identities. V12 merges them.

Add this inside the historical funded execution branch before line 1120.

```csharp
string observedId = o.OrderId;

if (!string.IsNullOrEmpty(observedId) &&
    !string.IsNullOrEmpty(orderId) &&
    observedId != orderId)
    FailFundedRun("Contradictory funded execution order ID");
```

Keep this stricter historical validation separate from the live callback-ID policy.

### 5.4 HIGH — Funded order identity remains incomplete

**Lines 187–196, 573–589 and 977–996.**

Additional adverse fixtures produced COMPLETE and a $500 payout.

| Fixture | Remaining weakness |
|---|---|
| Working quantity 1, distinct same-ID Cancelled quantity 2 | The tracker does not retain submitted quantity |
| A callback copy initially matches by ID and later changes its ID | Only the first reference is remembered |
| An order reference belonging to a second tracked identity acquires the first ID | First-match resolution can conceal the collision |
| Null historical order update | The early return at 982 bypasses funded validation |

Extend `FundedOrder` with:

```csharp
public int Quantity;
public readonly List<Order> Aliases = new List<Order>();
```

At 990, reject nonpositive or contradictory quantities.

```csharp
if (quantity <= 0 ||
    (item.Quantity != 0 && item.Quantity != quantity))
    FailFundedRun("Conflicting funded order quantity");

item.Quantity = quantity;
```

At 575–584, match against all saved references and IDs. Fail if more than one tracked identity matches. Retain each accepted callback reference.

Before the null return at 982:

```csharp
if (order == null && BacktestChain && Funded &&
    State == State.Historical)
    FailFundedRun("Missing funded order");
```

My corrected tests rejected the contradictory quantity, changing-reference and multiple-identity cases.

This stricter quantity policy needs actual NT historical testing for legitimate protective-order resizing. Unsupported historical partial-fill sequences should fail explicitly.

### 5.5 HIGH — Funded execution economics still accept invalid evidence

**Inherited accounting defects. Lines 1105–1122 and 1370–1403.**

The current action and signal checks are worthwhile. They do not completely validate economic credit.

I reproduced these cases.

| Event | V12 outcome |
|---|---|
| Duplicate execution ID counted twice against a reported two-contract close | COMPLETE and payout |
| Closing execution with NaN price | COMPLETE with NaN balance |
| Entry execution at 20,000 while mutable entry average reads 19,739, followed by a flat-price close | Incorrect $520 credit and $500 payout |
| FPX execution without a corresponding exit request | Accepted |
| Target execution with no target instruction | Accepted |

For historical funded runs, retain a per-trading-date execution-ID set and a weighted entry value.

```csharp
private readonly HashSet<string> fundedExecIds =
    new HashSet<string>(StringComparer.Ordinal);

private double fundedEntryValue;
```

Clear the set only after successful prior-day settlement.

Before accounting:

```csharp
if (string.IsNullOrWhiteSpace(executionId) ||
    !fundedExecIds.Add(executionId) ||
    !Finite(price) || price <= 0)
    FailFundedRun("Invalid or duplicate funded execution");

if ((o.Name == "FPX" && !pex) ||
    (o.Name == "Profit target" && pTg <= 0))
    FailFundedRun("No matching funded exit instruction");

if (o.Name == entryName)
{
    if (filledQty == 0) fundedEntryValue = 0;

    fundedEntryValue += price * quantity;

    if (filledQty + quantity == pN &&
        o.AverageFillPrice != 0 &&
        (!Finite(o.AverageFillPrice) ||
         Math.Abs(fundedEntryValue / pN -
                  o.AverageFillPrice) > 1e-6))
        FailFundedRun("Inconsistent funded entry average");
}
```

At 1377:

```csharp
epx = Funded
    ? fundedEntryValue / filledQty
    : o.AverageFillPrice;
```

The evaluation average-price calculation remains unchanged.

The direct exit-request guard requires corresponding improvements to the synthetic fixtures. Several `Funds.cs` tests fabricate an FPX without calling `ExitPosition()`. I corrected those fixtures in memory and reran them. The stricter controls passed, and all four full diagnostic historical comparisons remained exact.

### 5.6 Installation workflow

I checked the local installation material as well.

- `../src/FastPass50K.cs` currently hashes to `715f7b5c…`, **different from the reviewed v12**.
- The implementation, compiler staging and I89 archived copies do match v12.
- `../install_1215/install_1215.sh` still expects a separate `target.env`, which was absent during inspection.
- Step 10 provides only the baseline evaluation run.
- Step 11 covers only funded presets 0 and 10.
- Both funded queues omit `FundedEndDate`.
- The comparison scripts truncate to the earlier maximum entry time and do not enforce complete ordered equality.
- The installation workflow selects the newest apparent strategy CSV by time of day, which is insufficient to establish run identity.
- Step 12 archives legacy demo records. That operation cannot substitute for account reconciliation.

Before installation, stage and verify the exact subsequently approved source hash. Require unique output paths, applied parameters, complete CSV comparisons and explicit funded completion messages.

The existing installation workflow cannot establish v12 qualification as written.

---

## 6. All nineteen R83 drills

These verdicts apply to **unmodified v12**, within the indicated limits.

| # | R83 drill | Verdict | Exact permitted scope |
|---|---|---|---|
| 1 | Compile and reproduce evaluation | **Proceed** | Accept the compilation receipt. Run installed baseline and extreme regressions, verifying all 3,853 ordered rows. |
| 2 | Mode barrier and normal startup | **Proceed** | Empty disposable Simulation account. Verify realtime chain refusal, live startup, invalid settings, legacy-state refusal and manual startup. |
| 3 | Timer lifecycle | **Proceed** | Flat account. Enable/disable, missing bars, obsolete callbacks, dispatcher failure, heartbeat, switch transitions and probe failure. |
| 4 | Ownership and lock | **Proceed** | Flat account, simultaneous instances, different expiries, retained lock and restart. Test proposed shared handoff gate separately. |
| 5 | State-file integrity | **Proceed** | Disposable records only. All 17 keys, malformed state, marked v8 conversion, missing state, storage failure and fresh manual startup. |
| 6 | Pre-existing positions and orders | **Proceed** | No scheduled or ordinary entry. Independently controlled protected micro, working order, pending cancellation and preceding expiry. Verify refusal without intervention. |
| 7 | Normal execution and protection | **Proceed** | Supervised one-micro long and short observations following calibration. Ordinary stop, target and timed close. No deliberate protection fault. Natural-slot tests require a separate controlled configuration. |
| 8 | Cash and commissions | **Proceed** | First exposed trade is calibration. Verify actual fees and cash. Keep delayed, frozen, contradictory and amended cash tests in the harness. |
| 9 | Partial entries and cancellation | **Harness only** | All ten-contract sequences, delayed executions, silent handle changes, terminal contradictions, immediate manual alarms and $120 modeled-loss fixture. |
| 10 | Partial exits and OCO | **Harness only** | Partial stop, target and FPX, both duplicate enumeration orders, late alias proof, managed discrepancies and surviving protection. |
| 11 | Deliberate protection removal | **Postpone** | Exposed cancellation remains blocked by the switch race, remaining order-evidence defect and operational prerequisites. |
| 12 | Ignored orders and rejections | **Harness only** | Entry, stop, target, FPX and unknown-state faults. Actual `StopCancelClose` behavior still requires suitable provider testing. |
| 13 | Entry and exit timeouts | **Harness only** | Exercise 30-second entry alarm, 15-second ownership discrepancy, late executions, unresolved cancellation and delayed FPX. |
| 14 | Connection interruption | **Proceed** | Flat-account interruption only. Test prices, orders and both where supported. Verify persistent HOLD through reconnect. |
| 15 | Restart during unresolved trade | **Harness only** | Open and flat marked restarts, switched observation-only startup, unavailable services, preserving markers and recovery histories. |
| 16 | Balance boundaries and overnight recovery | **Harness only** | Floors, room, pass thresholds, restart equivalence, commission corrections, early reservation cash and final commit races. |
| 17 | Timed exits, shortened sessions and rollover | **Proceed** | Ordinary supervised one-micro deadlines, contract and session checks. Use harness for stalled probes, clock reversal, failed liquidation, malformed timestamps and abnormal rollover. |
| 18 | Funded regression and restart | **Proceed** | Historical analysis and disposable funded-state fixtures. No funded account exposure. Include the adverse funded identity and execution cases. |
| 19 | Full-settings endurance | **Postpone** | Requires earlier drills, actual Analyzer regression, corrected order handling, demonstrated recovery and intended-provider qualification. |

“Proceed” does not authorize a failure that is assigned to harness-only or postponed scope elsewhere in the table.

## 7. Exact DEMO configuration

The [supplied rehearsal settings](rehearsal_settings_fp_1_configure.py) still specify 40 micros and lack the scheduled-drill restrictions.

The separate `../rehearsal/fp_1_configure_v11.py` and matching `fp_2_press_ok_v11.py` contain the appropriate revised configuration. Both retain time and side placeholders. Their applied values must be verified.

| Setting | Required value |
|---|---|
| Connection | Independently verified `Simulation` |
| Account | Dedicated exact ASCII `DEMO` plus digits, identical to `DrillAccount` |
| Contract | Active MNQ contract, MNQ 03-27 in this rehearsal |
| Data | One-minute Last, instrument trading hours, matching ETH templates |
| History | 300 days |
| `BacktestChain` | `false` |
| `Funded` | `false` |
| `MaxMicros` | **1** |
| `DrillOnly` | **`true`** |
| `DrillTimes` | One deliberately chosen Chicago `HH:mm` |
| `DrillSide` | Explicit `1` or `-1` |
| `DrillStopTicks` | 40 |
| `DrillTargetTicks` | 80 |
| `DrillHoldMinutes` | 10 |
| `VerifiedRoundTurn` | **−1 initially** |
| `AccountStartBalance` | Preserve the established baseline. Zero only for a reconciled fresh demo baseline |
| `FloorOverride` | 0 unless independently reconciled |
| `ProfitTarget` | 3000 |
| `TrailingDrawdown` | 2000 |
| `FloorLock` | 100 |
| `CostPerMicro` | 2.00 |
| Execution | OnBarClose, WaitUntilFlat, GTC, Strategy quantity, PerEntryExecution, StopCancelClose |
| Platform liquidation | Enabled, 30 seconds |
| `TraceOrders` | Enabled automatically in live Configure |

For flat-account tests, use **empty `DrillTimes` and `DrillOnly=true`**. An empty schedule alone does not suppress natural entries.

The scheduled time repeats on subsequent eligible dates. Disable the rehearsal after the intended observation once the account is safe.

The existing rehearsal inspection establishes that a demo row was enabled when inspected. It does not establish present flatness or an applied v12 configuration.

### Calibration

I would permit one ordinary supervised calibration round trip after verifying the account, installed source, settings, available order control and independent means of stopping the strategy safely.

Do not rely exclusively on the current switch for intervention during that trade.

Keep `VerifiedRoundTurn=-1`. An actual fill should require manual reconciliation and retain the recovery marker.

Before another entry:

1. Confirm all executions and both sides' actual commission postings.
2. Reconcile gross proceeds, final USD cash and modeled profit.
3. Confirm terminal orders and flatness across every position view.
4. Preserve the original record and reconstruct the correct dated balances, floor, daily result and status.
5. Configure the measured per-micro round-turn fee.

Changing the fee property alone is insufficient to clear a marked trade.

Retain NinjaScript Output, TraceOrders, live logs, heartbeat, Control Center logs, Orders, Executions, Positions and cash-event history.

---

## 8. Specific decisions on exposed drills 11, 14 and 15

### Drill 11 — Remove the stop with one micro open

**Postpone on unmodified v12.**

I repeated the relevant cases using the actual scheduled-drill entry path.

| Condition | V12 result |
|---|---|
| Stop Cancelled, target Working | HOLD, exit intent, zero FPX |
| Stop disappears without terminal evidence | HOLD, zero FPX |
| Both legs confirmed Cancelled, established OCO | One emergency FPX after the shortage interval |
| Existing pending FPX, both legs cancelled | No second FPX |
| Switch acknowledged during ordinary sibling HOLD, then target cancelled | Zero authored FPX |
| Cancelled FPX followed by disappearing, subsequently proven Working alias | **Second FPX** |

A working sibling still vetoes authored liquidation through `SiblingsResolved()` at 2311–2334. This is a deliberate safety decision.

The original R83 expectation of one emergency liquidation after simply cancelling the stop cannot be required when its sibling remains unresolved.

Before accepting the exposed variant, require:

- The switch handoff and final-authorization corrections in §§3–4.
- The late-alias and managed-evidence corrections.
- Actual installed evaluation regression and completed calibration.
- Ordinary one-micro stop, target and timed-exit observations.
- Demonstrated independent account control and a tested, exclusive handoff.

Then separate two tests.

**Automatic recovery test.** Observe the strategy's response to the cancellation without concurrent manual liquidation. A confirmed surviving sibling should continue to veto FPX. Both confirmed cancellations can permit one emergency exit.

**Manual recovery test.** Establish exclusive manual control, verify outstanding requests, then coordinate actual position and order cleanup independently. Verify zero new authored calls throughout.

The missing per-execution stop variant remains harness-only initially.

### Drill 14 — Interrupt connectivity with a protected micro open

**Proceed while flat. Postpone every exposed variant for now.**

Lines 2892–2970 retain the conservative disconnect policy.

I independently tested price-only, order-only and combined interruption after a scheduled one-micro fill. In all three cases, apparent reconnection and matching closing evidence left the strategy held, the marker intact and the authored FPX count at zero.

That is the intended behavior.

The outstanding problem is operational. During a genuine interruption, the strategy might have no usable means of liquidating the position. A local switch cannot restore order-service access.

Before accepting an exposed interruption, require:

1. The common live corrections and calibration.
2. Independently confirmed protection for the open micro.
3. A demonstrated observation and liquidation route unaffected by the particular interruption being tested.
4. Evidence of what the simulator or provider actually does with working protection during that interruption.
5. Persistent HOLD through reconnect and complete reconciliation before restart.

A price-only interruption with demonstrably unaffected order access is the first exposed variant I would consider.

A switched, observation-only interruption is useful for testing containment. A separate test is needed to establish the strategy's own disconnect response.

Order-only interruption, combined interruption, pending-entry interruption and native-stop execution during an outage require additional provider-specific evidence.

The current Simulation connection cannot establish intended Tradovate/CQG or Rithmic behavior.

### Drill 15 — Restart with an unresolved one-micro trade

**Harness only on the present evidence.**

The new switched-startup branch improves observability.

| Restart condition | Independent v12 result |
|---|---|
| Marked record, protected position open, switch present | HOLD, timer active, no adoption, no orders, marker unchanged |
| Marked record, account flat, switch present | HOLD, timer active, no orders, marker unchanged |
| Marked record, no switch | HOLD, no watchdog, no new orders |
| Scheduled configuration, switch present, price service disconnected | Startup refused before switch acknowledgment, no watchdog |

The observation-only restart at 1716–1734 deliberately leaves `validated=false`.

At 1012 and 1134, received callbacks are logged but cannot rebuild the former instance's execution ledger. At 2749–2756, the idle branch cannot supervise the old bracket as an owned trade.

In the open restart fixture, the new instance detected existing exposure and an outstanding order. It did not produce ongoing stop-coverage supervision for the former position.

Before accepting an exposed restart, independently establish:

- The exact behavior of the chosen disable, termination or crash mechanism toward existing protection.
- That the previous instance has definitively lost submission authority.
- That the account and surviving protection remain controllable outside that instance.
- That every intervening fill, commission and trading date can be reconstructed.
- That the marker survives until actual flatness, order cleanup, cash and durable balances are reconciled.

A crash test and an orderly strategy disable are separate qualifications.

A switched restart is a useful observation mechanism. It cannot provide autonomous recovery of the interrupted position.

---

## 9. Funded qualification

**Funded mode remains NOT QUALIFIED.**

The numerical parity evidence is strong. I would retain the owner-selected preset 10 economics pending an explicit decision to change them.

Before funded exposure, require all of the following.

- Correct historical order identity, quantity, execution price, duplicate and instruction validation.
- Verified historical data and installed session calendar, including the four known missing endpoints and interior gaps.
- Actual full-range strict NT runs for presets 0, 1, 5 and 10 with `FundedDataExceptions` empty.
- Separate diagnostic runs using the four documented exceptions.
- `FundedEndDate="2026-12-08"` explicitly applied and verified.
- Complete ordered trade, payout, account-transition and final-range comparisons.
- Passing five-day $520 settlement, $399.50/$400 room, floor-breach and multiple-payout-cycle fixtures.
- Verified funded daily profit and loss cap persistence across restart and manually reconciled interruptions.
- Intended-provider evidence for fills, commissions, cash, native protection, connection loss and independent recovery.

The historical comparisons support the economic implementation. The incomplete reference data and unresolved accounting weaknesses still prevent funded qualification.

---

## 10. Final assessment

V12 is a meaningful improvement over v11. Its original callback suite is reproducible, its evaluation regression remains exact, and the switch provides valuable containment once ordinary detection has occurred.

**Required before exposed order-failure drills:**

1. Serialize manual handoff with every authored order action and final marker retirement. Update and demonstrate `RECOVERY.md` accordingly.
2. Retain late-proven FPX aliases and contradictory managed entry and protective-order evidence until valid refresh.
3. Repeat final account, fee, cash and authorization checks after potentially blocking switch operations.
4. Capture cash sequence before installing the reservation. Strengthen duplicate execution identity and first-start handling.
5. Install the exact reviewed correction, verify the dedicated DEMO configuration and complete one-micro calibration.
6. Complete both actual installed evaluation regressions.
7. Demonstrate independent recovery under the specific protection-removal, interruption and restart conditions.

Funded qualification additionally requires the corrections and evidence in §§5 and 9.

The proposed corrections were tested in memory. They have not been installed or compiled as a revised strategy against the actual NT assemblies. No exposed drill was performed.

**RESULT: READY FOR DRILLS AFTER FIXES**