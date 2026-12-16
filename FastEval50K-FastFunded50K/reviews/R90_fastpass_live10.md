# R90 — FastPass50K v13 tenth live-mode review

**I would install v13 for the Analyzer regressions and flat-account tests. I would correct the live order-handling defects below before the first one-micro calibration trade. I would postpone the exposed variants of drills 11, 14 and 15.**

V13 fixes the specific R89 handoff race and most of its other examples. The exclusive gate introduces a new reentrancy problem that can disable a necessary cancellation or liquidation. I also reproduced remaining closing-order evidence failures, a live duplicate-execution regression and additional funded Analyzer accounting problems.

The historical evaluation regression remains intact.

All strategy line references below refer to [FastPass50K_v13.cs](FastPass50K_v13.cs).

## 1. Verification

I worked read-only, offline and without other agents. I made no changes to the supplied files, installation, configuration or account.

| Evidence | Independent result |
|---|---|
| SHA-256 of v13 | `af1163406b633a169e90bde503b9cac3bf1a3f687c800ebfd240a99411dcc61c` |
| `compile_SHA256SUMS` | **Exact match** |
| Implementation and compiler staging copies | Exact matches |
| V12 source | Matches the R89-reviewed hash |
| Supplied v12-to-v13 diff | Exact match to regenerated diff |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | All 28 retained, including attributes, order and defaults |
| Durable account record | Format 9, same 17 keys |

The `1B10BD7E…` digest in `compile_receipt.txt` belongs to the installed DLL. The supplied receipt establishes compilation of v13 against the installed assemblies. The statements in `CHANGES.md` and `ANALYZER.md` that this compilation remains outstanding are obsolete.

### Independent testing

I compiled the strategy with Roslyn in C# 7.3 mode using the archived simulated NT services. I used memory-backed storage for the callback tests and anonymous memory for the historical replay, added adversarial callback sequences, and independently compared the historical outputs with the archived references.

| Test | Result |
|---|---:|
| Delivered-source callback suite | **312 groups, 6,415 checks, zero failures** |
| Instrumented suite | **345 groups, 6,567 checks, zero failures** |
| V12 negative control | 238 passed, 74 failed as documented |
| Ordinary bracket permutations | 360 passed |
| Baseline evaluation replay | Exact 3,853-row match |
| Extreme evaluation replay | Exact 3,853-row match |
| Funded diagnostic comparisons | All four matched |
| Strict full-range funded comparisons | All four failed on 10 September 2020 |
| New synchronous entry cases | **Gate self-contention reproduced** |
| Additional FPX and protective alias cases | **Premature liquidation reproduced** |
| Additional duplicate-execution cases | **Incorrect retirement reproduced** |
| Additional funded cases | **Incorrect completion and payout reproduced** |
| Integrated experimental corrections | **420 groups, 6,893 checks, zero failures** |
| Historical replay with experimental corrections | Evaluation and funded diagnostic results preserved |

The last two rows concern experimental changes made entirely in memory. I adjusted six funded fixtures to supply the missing terminal FPX evidence discussed below. I also retained separate adverse tests for the missing evidence.

These tests establish software behavior under controlled observations. Actual Windows file sharing, NT callback scheduling, installed Analyzer behavior, adapter behavior and independent account control remain unverified.

---

## 2. Disposition of R89

### Section 10

| # | R89 requirement | V13 disposition | What remains blocked |
|---|---|---|---|
| 1 | Serialize manual handoff with authored actions and final marker retirement, update and demonstrate recovery | **Partly.** The shared gate and revised procedure are implemented. A synchronous entry callback can contend with the strategy's own gate. Actual handoff remains undemonstrated. | Calibration until the reentrancy correction. Exposed drills until demonstrated. |
| 2 | Retain late-proven FPX aliases and contradictory managed evidence | **Partly.** The original cases pass. A null-return FPX and previously unproven protective aliases can still lose contrary evidence. | Exposed order-failure drills, especially 11. |
| 3 | Repeat final account, fee, cash and authorization checks after blocking switch operations | **Partly.** All specified switch-delay cases pass. Further changes during the subsequent NT observations can invalidate the authorization. | Repeated live observations and exposed drills pending the corrections below. |
| 4 | Capture cash before reservation, strengthen duplicate identity and first-start handling | **Partly.** Reservation cash is corrected. Duplicate identity has a new regression. Some first-enable failures still strand a fresh account. | Live reconciliation and affected fresh-account starts. |
| 5 | Install the exact correction, verify dedicated DEMO settings and calibrate | **Not completed.** Compilation is established. The installer source still differs from v13. | All account exposure. |
| 6 | Complete both installed evaluation regressions | **Not completed.** Independently reproduced offline. | Installed qualification and subsequent exposed drills. |
| 7 | Demonstrate independent recovery under each failure condition | **Not completed.** The procedure is substantially improved. No installed demonstration supplied. | Exposed drills 11, 14 and 15. |

### Individual findings

| R89 | Disposition and code evidence | Blocks |
|---|---|---|
| 3.2 | **Done for the original race.** Lines 896–907, 957–982, 1384–1421 and 2833–2872 hold an exclusive gate across each live call. Final worker-latch tests pass. New self-contention discussed in §3.1. | New reentrancy defect |
| 3.3 | **Done.** Lines 2043–2061 retain the exclusive gate through the locked final check and replacement. Operator-first contention preserves the marker. | Windows verification |
| 3.4 | **Done for the proposed protocol.** Lines 1753–1769 and `RECOVERY.md` 20–49 use the shared exclusive file. No cash or HOLD lock spans a managed order call. | Actual operator demonstration |
| 3.5 | **Done in code and documentation for the prescribed cases.** Run IDs, `stateOk`, `validated`, switched startup and operator sequencing are present. A switch arriving during first startup remains an edge case. | Operational evidence |
| 4.1 | **Partly.** Lines 2589–2593 fix the known-order examples. Unbound sequential FPX observations with no managed return remain vulnerable. | Exposed drills |
| 4.2 | **Partly.** Lines 2616–2654 fix the original managed entry, stop and target examples. Unproven protective aliases remain vulnerable. | Exposed drills |
| 4.3 | **Partly.** Exact schedule comparison, post-gate inspection and final lifecycle checks are present. The hold duration is still mutable, and later NT observations can invalidate earlier checks. | Live authorization |
| 4.4 | **Done.** `preSequence` is captured at 887 before the pending record. Both bracket setup cash injections correctly preserve the marker. | None for this finding |
| 4.5 | **Partly.** Lines 1205–1215 detect conflicting explicit IDs, but the replacement check can accept inconsistent order objects that v12 refused. | Live identity and reconciliation |
| 4.6 | **Partly.** General `Validate()` now precedes `PreparePaths()`. A statically impossible floor override with a known baseline still creates prior-use artifacts. | Affected first starts |
| 5.3 | **Done for the original conflict.** Lines 1141–1143 reject conflicting nonempty callback and order IDs. The erroneous R89 fifth-day payment is withheld. | None for this specific finding |
| 5.4 | **Partly.** Lines 580–605 and 1013–1028 retain aliases and quantities. The reported quantity is not consistently cross-checked against the order object, and returned historical exits are not registered. | Funded qualification |
| 5.5 | **Partly.** Execution IDs, finite prices, weighted basis and instruction checks are implemented. Valid delayed partial FPX executions can now fail. Contradictory economic evidence can still pay. | Funded qualification |

The implementer's descriptions accurately report the supplied test cases. Several conclusions in `CHANGES.md` and `SCENARIOS.md` are broader than the behavior those cases establish.

---

## 3. New defects introduced by v13

### 3.1 BLOCKER — The strategy can contend with its own manual gate

**Lines 957–995, 1109, 1269, 1753–1769, 2043–2061 and 2966–2985.**

This is my principal installation concern.

`SubmitLive()` now holds `.manual.gate` while calling `EnterLong` or `EnterShort`.

Both `OnOrderUpdate()` and `OnExecutionUpdate()` can call `SafeWatch()` synchronously during that order method.

`SafeWatch()` prevents nested decisions when `watching` is already true. Entry submission occurs outside that protection.

Consequently, a callback can attempt another exclusive open of the gate already held by the same strategy. `OrderGate()` catches the sharing failure and permanently latches `manualHold`.

There need not be an operator request or a `.manual` file.

I extended the driver to deliver callbacks on the actual returned order reference before the entry method returned.

| One-micro sequence | V12 | V13 | Experimental correction |
|---|---|---|---|
| Synchronous Cancelled 0 | Clean retirement | **Manual HOLD, invalid state, marked** | Clean retirement |
| Working callback after entry timeout | 1 cancellation | **0 cancellations** | 1 cancellation |
| Late fill with established protection | 1 FPX | **0 FPX** | 1 FPX |
| Late fill followed by uncertain submission return | 1 FPX | **0 FPX** | 1 FPX |
| Ordinary synchronous fill | Normal | Normal | Normal |

For the late-fill test I used the scheduled one-micro path, a 15:29 Chicago drill, authorization at 15:29:59, and execution at the 15:30 cutoff.

The supplied synchronous cancellation test in `More.cs` exercises cancellation from within an existing watchdog pass. That path already has `watching=true`. It does not exercise this new entry-call problem.

**Small C# 7.3 correction**

Add a separate entry-submission flag.

```csharp
private bool submittingEntry;
```

Replace line 981 inside the existing gate scope.

```csharp
submittingEntry = true;
try
{
    placed = side > 0
        ? EnterLong(0, qty, entryName)
        : EnterShort(0, qty, entryName);
}
finally
{
    submittingEntry = false;
}
```

At 2969:

```csharp
if (watching || submittingEntry)
{
    watchAgain = true;
    return false;
}
```

Retain the existing `SafeWatch()` after the managed return and gate disposal. Cover the exceptional return as well at 997.

```csharp
catch (Exception e)
{
    Hold("entry submission uncertain, recovery required: "
         + e.Message);

    if (watchAgain)
        SafeWatch();
}
```

The callbacks must continue updating the ledger immediately. Defer the decisions that might initiate another gated action until the outer call releases the gate.

Do not make the operator gate permissive or remove exclusive sharing to solve this.

I would require this correction before calibration.

### 3.2 HIGH — Duplicate execution identity is weaker in one direction

**Lines 116–124, 1192–1215 and 1263–1266.**

V13 correctly freezes the explicit callback order ID.

However, it replaces the previous `SameOrder()` check with an explicit-ID-only comparison whenever the original callback ID is nonempty.

I used an ordinary scheduled one-micro long with execution ID E and callback order ID A. I replayed E with identical price, quantity, commission and explicit callback ID A, but supplied a separate order object identifying B.

| Result | V12 | V13 |
|---|---|---|
| Conflicting order object recognized | Yes | **No** |
| Ownership lost | Yes | **No** |
| Recovery marker after otherwise clean close and cash | Retained | **Cleared** |

V13 also accepted replayed executions with different order names, actions and entry signals. Those additional weaknesses partly predate v13.

The duplicate branch returns before the later action and attribution checks.

**Correction**

Extend `ExecutionStamp`.

```csharp
public string ObjectId, Name, Signal, Oco;
public OrderAction Action;
```

Capture these values before commission inspection and logging.

```csharp
string objectId = o?.OrderId;
string name = o?.Name;
string signal = o?.FromEntrySignal;
string oco = o?.Oco;
OrderAction action = o == null
    ? default(OrderAction)
    : o.OrderAction;
```

Store those snapshots in the initializer at 1263 alongside `CallbackOrderId`.

After computing `same` at 1209–1211, add:

```csharp
same &= prior.ObjectId == objectId &&
        prior.Name == name &&
        prior.Signal == signal &&
        prior.Oco == oco &&
        prior.Action == action;
```

Retain the quantity, price and commission checks.

This is deliberately conservative about amendments. An adapter-specific amendment policy would need evidence before treating an identity change as a harmless duplicate.

The modified test retained the marker in every conflicting case. The supplied valid-copy and previously mutated-original controls continued to pass.

### 3.3 HIGH, funded only — A legitimate partial FPX can fail because cancellation arrives first

**Lines 764–769, 1032–1033 and 1155–1156.**

The new historical instruction check uses `pex` to determine whether an FPX was requested.

An FPX cancellation callback clears `pex` immediately, including a cancellation with reported fills whose executions have not arrived.

I reproduced this using the fifth-day payout fixture.

1. Enter two contracts.
2. Request an FPX for two.
3. Receive Cancelled with cumulative filled quantity one.
4. Receive the genuine execution for one.
5. Close the verified remaining contract.

| Callback order | V12 | V13 |
|---|---|---|
| Execution before cancellation | COMPLETE, $500 payout | COMPLETE, $500 payout |
| Cancellation before execution | COMPLETE, $500 payout | **FAILED, no matching funded exit instruction** |

This is a new callback-order dependency in the funded Analyzer.

**Correction**

Track the actual requested historical FPX identity. Keep `pex` as the pending-exit flag and release a cancelled partial attempt only after its reported fills have been accounted for.

For example, add:

```csharp
private FundedOrder fundedFpx;
```

Inside the historical funded branch of `ExitPosition()`, retain the returned order.

```csharp
int q = filledQty - exitQty;
fundedFpx = null;

Order sent = pos > 0
    ? ExitLong(0, q, "FPX", entryName)
    : ExitShort(0, q, "FPX", entryName);

if (sent == null || sent.Quantity != q ||
    sent.Name != "FPX" ||
    sent.FromEntrySignal != entryName ||
    sent.Instrument != Instrument ||
    !ExpectedAction(sent, false))
    FailFundedRun("Unconfirmed funded FPX");

fundedFpx = FundedOrderFor(sent, sent.OrderId, q);
if (fundedFpx.Settled)
    pex = false;

return;
```

Keep the existing evaluation branch unchanged.

In funded `OnOrderUpdate()`, replace the unconditional cancellation release with:

```csharp
if (item == fundedFpx && item.Settled)
    pex = false;
```

After resolving the funded execution identity and before crediting it:

```csharp
if (o.Name == "FPX" && item != fundedFpx)
    FailFundedRun("Unbound funded FPX");
```

After increasing `item.Executed`, repeat the settlement-based release.

This conservative version requires a confirmed returned identity. If actual historical NT execution callbacks precede the managed return, the implementation needs provisional binding followed by mandatory return reconciliation. That behavior still needs installed validation.

Both partial-fill orderings passed in the experimental implementation.

---

## 4. Remaining live defects

These are residual weaknesses exposed by additional tests. I distinguish them from the new regressions above.

### 4.1 BLOCKER — A null-return FPX can still lose late alias evidence

**Lines 2488–2507, 2581–2594, 2653–2654 and 2856–2861.**

V13's `ambiguousFpx` condition requires either an existing managed order or multiple same-name rows in the current snapshot.

That misses sequential observations when an FPX returned null and the managed callback has yet to arrive.

I reproduced the following sequence:

1. Establish a protected scheduled micro.
2. Request FPX. The managed method returns null.
3. Observe an account-only Cancelled 0 row under ID A.
4. Remove A.
5. Observe Working 0 under ID B.
6. Remove B.
7. Receive a cancellation callback establishing A, followed by a cancellation on the same managed reference establishing B.
8. Expire the refusal interval.

| Version | FPX calls before a fresh terminal account observation |
|---|---:|
| V12 | 2 |
| V13 | **2** |
| Experimental correction | 1 |
| Experimental correction after clean refresh | 2 |

The first null return had already caused HOLD. Ordinary HOLD still permits exits, so it does not prevent this retry.

The missing evidence is particularly important because a null return is one of the circumstances in which the strategy has the least certainty about outstanding requests.

### 4.2 BLOCKER — The same problem remains for protective aliases

**Lines 2581–2594 and 2616–2631.**

The new managed-state correction protects an already recognized stop or target.

An unmatched account-only protective alias follows a different path.

I reproduced these sequences with both legs separately:

- Stop A reports Cancelled.
- A separate account row for the same stop, signal and OCO reports Working under B.
- The B row disappears.
- A subsequent cancellation callback on the original reference establishes B.
- The other protective leg is confirmed Cancelled.
- The shortage interval expires.

V13 submitted an emergency FPX without a fresh terminal account observation for the conflicting evidence.

I also reproduced account-first and simultaneous-row variants.

| Scenario | V13 FPX before refresh | Corrected before refresh | Corrected after refresh |
|---|---:|---:|---:|
| Cancelled stop, late Working alias | **1** | 0 | 1 |
| Cancelled target, late Working alias | **1** | 0 | 1 |
| Account-first protective cancellation | **1** | 0 | 1 |
| Simultaneous protective aliases | **1** | 0 | 1 |

Ownership remained intact in the failing cases.

**Combined correction for §§4.1–4.2**

Replace the `ambiguousFpx` calculation at 2591–2593 with a conservative check covering any unmatched authored FPX and potentially identical protective legs.

```csharp
bool ambiguous = closes.Exists(c =>
    c.Name == item.Name &&
    (c.Requested > 0 ||
     (c.Bracket && c.Order != null &&
      (string.IsNullOrEmpty(item.Oco) ||
       string.IsNullOrEmpty(c.Oco) ||
       c.Oco == item.Oco))));

if (!string.IsNullOrEmpty(item.Oco))
{
    Predicate<OrderObservation> peer = a =>
        a.Name == item.Name &&
        a.Id != item.Id &&
        a.Oco == item.Oco;

    ambiguous |= unbound.Exists(peer) ||
                 orders.Exists(peer);
}

ObserveUnbound(item,
    repeated || ambiguous ||
    (!Terminal(item.State) && SawTerminal(item)));
```

Retain the existing matching, settlement and visibility requirements in `ObservationResolved()`.

This correction preserved the original 360 bracket permutations. All eight additional late-identity cases required a refresh before releasing the affected action.

An ambiguous identity may now require manual reconciliation on an adapter that permanently removes terminal rows. That is preferable to an unsupported competing exit.

### 4.3 HIGH — Final authorization can still use stale observations

**Lines 961–981, 1387–1420 and 2835–2855.**

The R89 switch-delay examples are fixed. I independently reproduced the successful results of the supplied hooks.

There are additional intervals after the switch probe.

| Additional injection | V13 result | Experimental correction |
|---|---|---|
| Earlier execution commission changes during final entry cash read | **Second entry submitted** | Withheld |
| Account gains exposure during final Simulation authorization | **Entry submitted** | Withheld |
| Position becomes flat during final FPX market-price read | **FPX submitted** | Withheld |
| Additional Filled target row appears during final FPX price read | **FPX submitted** | Withheld |
| Account entry already CancelPending while managed handle remains Working | **Cancellation requested** | Withheld |

For the commission case I also exercised a subsequent scheduled trading date with ordinary completed prior-day accounting. Both long and short cases entered again.

The commission correction was detected by the following audit, after submission.

These are adverse simulated observation timings. They do not establish the frequency or ordering of actual NT events.

**Corrections**

For entry, perform the authorization and any potentially delayed account reads before the final commission and flatness inspection.

```csharp
CheckCommissions();
double finalCash = ReadCash();

bool allowed = Connected() &&
    EntryWindow(type, date) &&
    (type != 4 || DrillAllowed());

CheckCommissions();
bool flat = AccountFlat() && ExposureAgrees();

lock (cashLock)
    changed = preSequence != cashSequence;
```

Retain the existing cash, validity, lifecycle, parameter and manual checks.

For FPX, inside the gate repeat the exposure and closing-order inspection after the final market and platform-window queries.

```csharp
!ProtectionSafe(remaining) ||
!Connected() ||
PlatformWindow() ||
!ExposureAgrees() ||
!ClosingReady(remaining, out inspect, out accounted) ||
```

Retain the subsequent lifecycle and ledger checks.

For entry cancellation, retain the account observation of `CancelPending`, `CancelSubmitted` or `Unknown` as a cancellation veto, even when it has no higher cumulative fill. The current `unbound` filtering misses that condition.

No ordering of local queries can guarantee an unchanged external account immediately after the last observation. These changes close demonstrated avoidable intervals.

### 4.4 MEDIUM — Drill duration is still mutable

**Lines 804–820, 972–978, 1000–1005 and 1250–1253.**

V13 compares the authorized schedule, side and bracket distances. It does not freeze `DrillHoldMinutes`.

I changed the duration from 10 to 450 during target setup.

V13 submitted the 10:00 entry and calculated a 15:30 deadline instead of 10:10.

Capture the duration in `ConfigureDrills()`.

```csharp
private int authorizedHold;

// ConfigureDrills
authorizedHold = DrillHoldMinutes;
```

Include `DrillHoldMinutes != authorizedHold` in the final scheduled-drill refusal and use `authorizedHold` in `SetDrillDeadline()`.

The corrected case withheld the changed submission.

Actual running-instance property mutation remains unestablished. This is a small, worthwhile correction to the rehearsal authorization.

### 4.5 MEDIUM — First-start artifacts are still possible

**Lines 1783–1836, 1922–1927 and 2332–2336.**

The supplied invalid session-close, fee, tick, hours and order-handling cases are fixed.

I reproduced two additional cases that created prior-use evidence without a baseline record.

| First enable | Subsequent corrected enable |
|---|---|
| Known $50,000 baseline and impossible absolute floor override of $100 | Missing-state HOLD |
| Properly gated switch request after fresh-start preflight but before reconciliation | Missing-state HOLD |

The first has a simple static correction in `Validate()`.

```csharp
if (FloorOverride > 0 &&
    AccountStartBalance > 0 &&
    !ValidFloor(FloorOverride - AccountStartBalance))
    Hold("invalid floor override");
```

The second is best handled operationally for this rehearsal. Establish and verify the clean account record before demonstrating the switch. Avoid intervention during the initial baseline creation.

Preserve the existing refusal to recreate missing records on used accounts.

Neither example independently blocks an already reconciled DEMO account using the specified zero floor override.

---

## 5. `BacktestChain=true`

### 5.1 Historical evaluation

**I found no material v13 change to the supported historical evaluation path.**

The following regions match v12, apart from the expressly funded-only execution-ID reset:

- Properties, attributes, defaults, Configure and DataLoaded.
- Clock, trading eligibility, bar processing, daily rollover and evaluation account creation.
- Evaluation sizing and historical order submission.
- `BacktestExecution()`.
- Strategy 6, VORB, VBreak2 and their underlying calculations.
- Funded preset selection and settlement formulas.

The new callback validation is guarded by `Funded && State == State.Historical`. The manual gate, cash, recovery and drill changes are outside historical evaluation.

I replayed **2,670,437 observed minute bars over 1,965 trading dates** using the supplied historical driver and local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Archived installed evaluation | 3,853 | 2,368 | 958 | Reference |
| V13 baseline | 3,853 | 2,368 | 958 | 0 |
| V13 extreme settings | 3,853 | 2,368 | 958 | 0 |
| Experimental correction, baseline | 3,853 | 2,368 | 958 | 0 |
| Experimental correction, extreme | 3,853 | 2,368 | 958 | 0 |

All four replay outputs matched the complete archived CSV after line-ending normalization.

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

The last row was:

```csv
2026-12-08 09:48:00,2026-12-08 11:16:00,1,3,26538.25,26602.75,2,2368,-618.00,3,400,1200,-2000.00,508.6250
```

The ten simulated session-end entry cancellations also matched.

The results support retaining the evaluation engine unchanged.

### 5.2 Funded historical comparisons

| Preset | Strict prefix trades through 9 Sep 2020 | Diagnostic full-range trades | Payouts | Accounts | Shared-field differences |
|---|---:|---:|---:|---:|---:|
| 0 | 315 | 3,109 | 31 | 2 | 0 |
| 1 | 315 | 3,109 | 31 | 2 | 0 |
| 5 | 318 | 1,972 | 38 | 1 | 0 |
| 10 | 431 | 3,163 | 45 | 1 | 0 |

All four strict prefix runs completed.

**All four strict full-range runs failed at rollover from 10 September 2020**, after 466,963 observed primary bars.

All four diagnostic runs completed using the documented exception list:

```text
2020-09-10,2020-09-11,2020-10-23,2025-08-29
```

The diagnostic trades, payouts and exception comments matched the archived references. The experimental corrections preserved those results.

I independently confirmed that 23 January 2026 contains only 62 observed minutes despite having a normal session endpoint.

The strict historical data problem remains open. Endpoint validation cannot establish data completeness.

### 5.3 HIGH — A returned historical FPX can disappear from settlement evidence

**Lines 615–632, 764–769, 1021–1033 and 1480.**

The strategy tracks historical orders when an order or execution callback arrives. It discards the order returned by `ExitLong` or `ExitShort`.

A competing protective fill can therefore reset `pex` without the requested FPX ever being registered or settled.

I reproduced this with the four completed $520 days from the fifth-day fixture.

| Fifth-day event | V13 result |
|---|---|
| FPX cancellation confirmed, target closes | COMPLETE, $500 payout |
| FPX returned an order, no callback, target closes | **COMPLETE, $500 payout** |
| FPX returned null, no callback, target closes | **COMPLETE, $500 payout** |
| Different FPX identity fills instead of the returned order | **COMPLETE, $500 payout** |
| Original FPX explicitly CancelPending | FAILED, payment withheld |

The last case demonstrates the inconsistency. An observed pending order blocks settlement. An entirely unobserved returned order can disappear.

The supplied harness also contains six affected positive fixtures in `Funds.cs` 407–420. `s.Last()` processes the final bar while the position is open and requests an FPX. The stop, target and session-close variants then supply their alternative closing fill without resolving that FPX.

The correction in §3.3 registers the returned order and requires its settlement. I added explicit FPX cancellations to those six positive fixtures and kept separate tests requiring the silent cases to fail.

All those corrected controls passed.

### 5.4 HIGH — Contradictory funded economic evidence can still earn a payout

**Lines 1021–1028 and 1137–1185.**

V13 correctly rejects the original R89 conflicting IDs, duplicate execution IDs, invalid prices, missing instructions and mutable nonzero average examples.

Additional cases still passed:

| Contradiction | V13 result |
|---|---|
| Execution object price 20,000, callback close price 20,261 | **COMPLETE, $500 payout** |
| Execution object quantity two, callback quantity one | **COMPLETE, $500 payout** |
| Terminal order object quantity nine, callback quantity one | **COMPLETE, $500 payout** |
| Terminal close average 20,000, credited execution price 20,261 | **COMPLETE, $500 payout** |
| Entry terminal average 20,000, execution copy average zero, execution price 19,739, close 20,000 | **COMPLETE, $500 payout** |

The final example escapes the new average check because it reads the execution's mutable order copy. It does not retain the previously reported terminal average.

For historical funded mode, add at least:

```csharp
if (order.Quantity != quantity)
    FailFundedRun("Conflicting funded order quantity");
```

In the execution branch:

```csharp
if (execution.Quantity != quantity ||
    execution.Price != price)
    FailFundedRun("Conflicting funded execution values");
```

Extend the funded order tracker.

```csharp
public double TerminalAverage, Value;
```

Retain the nonzero terminal `averageFillPrice` from `OnOrderUpdate()`, reject inconsistent amendments, and accumulate:

```csharp
item.Value += price * quantity;
```

Require consistency before settlement.

```csharp
if (!Finite(item.Value) ||
    !Finite(item.TerminalAverage) ||
    item.TerminalAverage < 0 ||
    (item.Executed > 0 &&
     item.TerminalAverage != 0 &&
     Math.Abs(item.Value / item.Executed -
              item.TerminalAverage) > 1e-6))
    FailFundedRun("Conflicting funded fill average");
```

Apply the check to entries and exits.

My experimental implementation withheld the affected payouts. The positive historical comparisons remained exact.

Actual NT order resizing, execution identities, numerical rounding and returned-order semantics still require installed testing. The strict policy may expose additional legitimate callback sequences that the harness does not model.

**Funded mode remains unqualified.** These funded-only corrections need not delay evaluation-mode DEMO testing.

---

## 6. Installation decision for Tuesday 15 December

### 6.1 What I would permit

| Activity | Unmodified v13 |
|---|---|
| Stage, compile and inspect the exact strategy | **Proceed**, subject to correct source staging |
| Installed baseline and extreme evaluation regressions | **Proceed** |
| Flat-account lifecycle, ownership, storage and manual handoff tests | **Proceed** on reconciled or disposable accounts |
| Flat price/order interruption and reconnect | **Proceed** |
| First one-micro calibration | **Correct live order handling first** |
| Ordinary supervised one-micro observations | **After corrections and calibration** |
| Exposed drills 11, 14 and 15 | **Postpone** |
| Funded or full-size live operation | **Do not proceed** |

### 6.2 Required source corrections

For a single installation intended to cover the whole proposed rehearsal, I would make these changes first:

1. **Prevent self-contention during entry callbacks**, including exceptional submission returns.
2. **Freeze and verify duplicate execution identity**, including the order-object identity and attribution.
3. **Preserve ambiguous null-return FPX and protective alias observations** until a matching terminal refresh.
4. **Strengthen the remaining entry, cancellation and FPX final checks** described in §4.3.
5. **Freeze the authorized drill duration.**

The impossible-floor prevalidation is small and should be included while making the revision. The first-start switch timing issue can be managed by establishing a clean baseline before requesting a handoff.

I would require a new source hash, compilation receipt and callback regression for the corrected source. The experimental corrections in this review have not been compiled against the installed NT assemblies.

### 6.3 The installation workflow still needs attention

I inspected the adjacent installation material.

| Item | Current status |
|---|---|
| `../install_1215/target.env` | Present. Correct tentative v13 hash and identifying text |
| `../src/FastPass50K.cs` | **Wrong source**, SHA-256 starts `715f7b5c…` |
| Installer line 23 | Correctly refuses the current source mismatch |
| Step 10 | Only the baseline evaluation queue |
| Step 11 | Only funded presets 10 and 0, without explicit `FundedEndDate` |
| CSV selection, line 124 | Selects the newest apparent strategy CSV by time |
| Comparison scripts | Truncate to the earlier maximum entry time |
| Step 12 | Moves legacy DEMO records aside |
| Supplied rehearsal settings | Still specify 40 micros and omit drill authorization |

Do not bypass the source hash check. Stage the subsequently approved file and update the expected hash and identifying build text accordingly.

For this installation:

- Add the extreme evaluation run from `ANALYZER.md`.
- Give both evaluation runs unique, positively identified output paths.
- Verify all applied settings and compare every ordered field through the complete tail.
- Separate funded diagnostic work from the evaluation acceptance decision.
- Preserve and reconcile the existing DEMO history before any record migration. Moving files aside cannot establish a fresh, reconciled account.

The separate `../rehearsal/fp_1_configure_v11.py` and matching confirmation script have the intended one-micro restrictions. They still require the selected schedule and side to be applied and checked.

---

## 7. Evidence required from the installed steps

I would require the following evidence before considering an exposed failure drill.

### 7.1 Build and evaluation

- Exact installed source SHA-256 matching the approved revision.
- Successful NT compilation, rewritten DLL hash, identifying build text and confirmation that the fresh Analyzer loaded it.
- Both baseline and extreme applied parameter sets.
- Both complete CSVs, with all 3,853 trades, 14 fields, 2,368 accounts, 958 passes and exact final row.
- NinjaScript Output and Analyzer logs showing no hidden execution or range failure.

### 7.2 Dedicated DEMO configuration

Retain the R89 §7 configuration.

| Setting | Required evidence |
|---|---|
| Connection and account | Actual Simulation connection, dedicated exact ASCII DEMO plus digits, matching `DrillAccount` |
| Instrument | Active MNQ 03-27, one-minute Last, matching instrument ETH templates, 300 days |
| Modes | `BacktestChain=false`, `Funded=false`, `DrillOnly=true` |
| Quantity | **`MaxMicros=1`** |
| Schedule | One chosen Chicago time, explicit side `1` or `-1` |
| Bracket | 40 stop ticks, 80 target ticks, 10-minute hold |
| Fees | `VerifiedRoundTurn=-1` initially |
| Economics | Established baseline, reconciled floor, target 3000, drawdown 2000, floor lock 100, modeled cost 2 |
| Platform | OnBarClose, WaitUntilFlat, GTC, Strategy quantity, PerEntryExecution, StopCancelClose, session liquidation enabled at 30 seconds |

For flat tests require **empty `DrillTimes` and `DrillOnly=true`**.

Require actual readback of the applied settings, matching startup diagnostics, account identity, active contract, clean record, advancing heartbeat and no pre-existing exposure or orders.

An old enabled strategy row or a screenshot of a property template is insufficient.

### 7.3 Calibration and ordinary observations

For the first filled calibration trade:

1. Capture the pre-entry marked format-9 record and unique signal.
2. Capture every order and execution, including actual stop and target prices, quantities, IDs and OCO group.
3. Confirm the actual stop state, including whether the adapter leaves it Accepted or Working.
4. Capture both commission postings, actual gross result and final USD cash.
5. Verify the modeled result independently using the configured $2 cost.
6. Require the unknown-commission HOLD and retained recovery marker.
7. Demonstrate independent reconciliation, stopped record replacement and correct restart using the measured fee.

Changing `VerifiedRoundTurn` alone cannot reconcile a marked calibration trade.

Subsequently require ordinary supervised long and short observations, including stop, target and timed FPX exits. Each should demonstrate:

- One entry and one micro of signed exposure.
- Matching strategy, `PositionAccount`, account-row and execution-ledger quantities.
- Effective protection and correct deadline.
- Terminal closing-order evidence and no surviving dangerous sibling.
- Correct commission-inclusive cash confirmation.
- Correct marker retirement and persisted dated balances.

Retain NinjaScript Output, TraceOrders, Control Center logs, Orders, Executions, Positions, cash-event history, strategy logs, heartbeat and before/after durable records.

### 7.4 Manual recovery demonstration

The revised [RECOVERY.md](RECOVERY.md) is a substantial improvement. I would retain its exclusive protocol.

On the actual host demonstrate:

- The documented PowerShell `FileShare.None` gate and `CreateNew` request.
- Contention in both directions, including what happens when the operator cannot acquire the gate.
- Fresh `MANUAL ON` for the correct path and running ID.
- A subsequent advancing heartbeat with `completed=True`, `held=True`, `manualHold=True`.
- No subsequent authored stop setup, target setup, entry, cancellation, FPX or retry.
- Survival of an outstanding recovery marker.
- Persistent HOLD after premature switch removal.
- Confirmation of all pre-existing requests and separate platform-generated actions.
- Independent order control and a single authorized recovery operator.
- Shutdown, signed exposure reconciliation, execution and cash reconstruction, record reconciliation, switch removal and clean restart with a different run ID.

A gate error alone does not establish successful operator handoff.

Independent control must remain available throughout the particular failure being tested.

---

## 8. Exposed R83 drills 11, 14 and 15

### Drill 11 — Deliberate protection removal

**Postpone on v13.**

I independently exercised the scheduled one-micro route for both directions, including watchdog-only observations.

| Condition | V13 behavior |
|---|---|
| Stop Cancelled, target Working | HOLD, zero FPX |
| Stop disappears without terminal evidence | HOLD, zero FPX |
| Both protective legs confirmed Cancelled, established OCO | One emergency FPX following shortage interval |
| FPX already pending when both legs cancel | No second FPX |
| Manual handoff before sibling cancellation | No authored FPX |
| Cancelled protective leg followed by disappearing late-proven Working alias | **Premature FPX** |
| Null-return FPX followed by conflicting sequential aliases | **Competing retry** |

The working-sibling veto at 2430–2452 remains correct.

R83's expectation of one emergency liquidation must be conditional on resolving outstanding competing orders. Cancelling only the stop can leave a working target that must continue to veto independent authored liquidation.

**Code blockers:** §§3.1, 3.2 and 4.1–4.3.

After correction and the common installed evidence, I would separate:

- **Automatic recovery.** Observe the strategy without concurrent manual liquidation. Require the 15-second discrepancy, HOLD, correct remaining quantity, appropriate sibling veto and at most one authorized emergency exit.
- **Manual recovery.** Establish exclusive manual authority, independently resolve the surviving protection and all outstanding requests, confirm the signed residual, then reconcile the result. Require zero new authored calls after handoff.

Repeat the automatic case without incoming primary bars using the watchdog.

Keep missing per-execution protection and multi-contract partial-fill faults in the deterministic harness initially.

### Drill 14 — Connection interruption with a protected micro

**Proceed while flat. Postpone exposed interruption.**

Lines 3028–3106 retain the conservative disconnect policy.

My scheduled long and short tests covered price-only, order-only and combined interruption. All six cases remained held after apparent reconnection and matching closing evidence. The marker survived and no authored FPX was issued.

This is the intended containment behavior.

**Code blockers:** The common live authorization, identity and self-contention corrections. I found no additional defect requiring relaxation or redesign of the persistent disconnect latch.

Before the first exposed interruption, require:

1. Passing flat-account interruption and reconnect logs.
2. Independently confirmed working protection for the actual open micro.
3. Evidence of where the protective order resides and what happens to it during the proposed interruption.
4. A demonstrated recovery channel unaffected by that interruption.
5. Evidence that the strategy cannot send a delayed entry, cancellation or competing liquidation following reconnect.
6. Complete reconciliation before normal restart.

I would consider price-only interruption first, provided independent order service remains available.

Order-only and combined interruption require their own independent-control demonstration. A native stop executing during an outage and a pending-entry interruption remain separate qualifications.

Simulation results cannot establish the behavior of the eventual Tradovate/CQG or Rithmic adapter.

### Drill 15 — Restart during an unresolved one-micro trade

**Postpone the open-position variant.**

I independently reproduced these cases:

| Restart condition | V13 behavior |
|---|---|
| Marked record, open protected position, switch present | Observation-only, watchdog active, no adoption or orders |
| Marked record, flat account, switch present | Observation-only, marker retained |
| Marked record, open position, no switch | HOLD, no new orders, no watchdog |
| Scheduled configuration with disconnected services | Can refuse before switch acknowledgment |

The observation-only restart at 1827–1844 deliberately leaves `validated=false`.

The order and execution callbacks at 1044 and 1197 cannot reconstruct the previous execution ledger. The restarted instance cannot establish ownership of the old bracket or provide continuing coverage supervision for it.

**Code blockers:** The common live corrections, especially reliable marker retention and order evidence. The observation-only design itself is acceptable for a supervised recovery drill whose operator retains independent control.

Before accepting an exposed restart, require evidence that:

- The chosen disable or interruption mechanism preserves the intended protection, or its actual effects are independently controlled.
- The old instance has definitively lost submission authority.
- The account and any surviving protection remain independently controllable.
- The original marker and signal survive the interruption.
- A switched replacement instance has a different run ID, `validated=False`, no adopted orders and no authored actions.
- Every intervening fill, cancellation, commission, cash amendment and trading date is reconstructable.
- Normal trading remains impossible until complete stopped reconciliation and a subsequent clean startup.

An orderly disable and a process crash require separate evidence. A successful switched restart cannot establish either mechanism's treatment of working protection.

---

## 9. Final assessment

V13 is a meaningful improvement. The exclusive operator protocol, run-specific diagnostics, earlier reservation cash capture and corrected original R89 fixtures are worth keeping.

The evaluation engine remains independently reproducible.

**Required before the complete planned rehearsal:**

1. Correct synchronous entry self-contention.
2. Restore immutable duplicate-order attribution.
3. Preserve ambiguous null-return FPX and protective alias evidence.
4. Strengthen final account, fee, cancellation and exposure checks.
5. Freeze the drill duration.
6. Compile and stage the exact corrected source, then complete both installed evaluation regressions.
7. Verify the dedicated DEMO configuration, complete calibration and ordinary observations, and demonstrate independent recovery before exposed failure drills.

Funded qualification additionally requires the historical FPX tracking, callback-order and economic-evidence corrections, verified historical data and actual installed strict Analyzer runs.

The proposed corrections were tested in memory. No revised source was installed, no actual NT strategy was executed, and no exposed drill was performed during this review.

**RESULT: READY FOR DRILLS AFTER FIXES**