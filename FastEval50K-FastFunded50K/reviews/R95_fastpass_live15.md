# R95 — FastPass50K v18 fifteenth live-mode review

**I would install v18 for the evaluation regressions and conditional flat-account tests. I would make another narrow live-order correction before exposing the first micro.**

The cash-only adaptation is implemented correctly against R94's specification. The remaining concerns are order evidence and dispatch authorization.

Two new defects reproduced with **one entry execution, one micro and one OCO pair, without collection contention**. They therefore affect the proposed calibration itself.

All strategy line numbers below refer to [FastPass50K_v18.cs](FastPass50K_v18.cs).

## 1. Verification

I worked read-only, offline and without other agents. I compiled and exercised the delivered source in anonymous memory using the supplied simulated NinjaTrader services and memory-backed file operations.

| Evidence | Independent result |
|---|---|
| V18 source SHA-256 | `85f8312117772de38c8941333920f3153d52ce48a2f2cb00044f19d0b155ef9d` |
| `compile_SHA256SUMS` | **Exact match** |
| V17 source | Matches R94's reviewed digest |
| Supplied diff | Byte-for-byte match with regenerated diff |
| NT 8.1.9.1 compilation receipt | 1 file, 0 errors, 0 warnings, exit 0 |
| NinjaScript properties | 28 retained, one added |
| Durable record | Format 9, unchanged |

The `1B10BD7E…` hash in `compile_receipt.txt` identifies the installed DLL. The supplied receipt supersedes the outstanding compilation qualification in the implementer's notes.

### Independent test results

| Test | Result |
|---|---:|
| Delivered-source callback suite | **2,811 groups, 19,478 checks, zero failures** |
| Instrumented callback suite | **2,849 groups, 19,645 checks, zero failures** |
| Existing bracket permutations | 360 passed |
| V18 evaluation replays | Four exact matches |
| Experimental corrections, ordinary suite | 2,811 groups passed¹ |
| Experimental corrections, instrumented suite | 2,849 groups passed¹ |
| Experimentally corrected evaluation replays | Four exact matches |

¹ The stricter protective-type correction required correcting four inherited R90 fixtures that constructed both protective orders as Market orders. I explain this in §3.2.

I additionally exercised adverse callback combinations, logging reversions, first-terminal observations, entry-return discrepancies and changes during the new final platform queries. I used v17 controls to distinguish regressions from inherited behavior.

The experimental corrections compiled offline with C# 7.3 and warnings treated as errors. They have not been compiled against the installed NT assemblies. No delivered files were modified.

## 2. Disposition of R94

| R94 requirement | Disposition | V18 evidence and remaining work |
|---|---|---|
| **§8.1 Preserve protective callback contradictions, mutable fills and post-binding changes** | **Partly** | 1222–1231, 1496–1500, 2862–2886 and 3022–3033 fix the specified individual cases. A new retention log can erase an independent fill before it is inspected. Same-ID pre-binding quantity contradictions also remain unresolved. |
| **§8.2 Construct terminal evidence from callback terms and require proven identity** | **Partly** | 173–180 and 1246–1250 correctly freeze callback arguments. The separate managed comparison can be bypassed when the first managed callback is terminal. Managed OCO discrepancies also escape. |
| **§8.3 Inspect settled closing handles despite contention** | **Done for the specified contention cases** | 3018–3035 and 3134–3136 address R94's settled protective and refused-FPX reproductions. The independent logging defect in §3.1 also affects settled orders. |
| **§8.4 Close the demonstrated authorization and prior-commission intervals** | **Done for the specified intervals** | 1028–1046 close the R94 intervals. The additional final queries introduce further intervals described in §3.3. |
| **§8.5 Freeze both entry handles and validate the terminal callback handle independently** | **Partly** | 1071–1102 freeze both references, and the specified identity checks work. A terminal callback handle that temporarily returns to a nonterminal state can still escape. A separate Working handle can also change type without detection. |
| **§4.4 Explicit cash-only adaptation** | **Done** | 350, 2073–2077, 2349–2379, 2478–2481 and 3656–3660 implement the requested design. Both fee comparisons use `FeesAgree()`. The overlap test uses the measured entry debit. |

The implementer followed R94 closely. The new problems arise chiefly from combining observations that the supplied additional fixtures test separately.

## 3. Defects relevant to the planned steps

### 3.1 BLOCKER — A new retention log can erase a competing closing fill

**Lines 1230–1231, 2730–2731, 2862–2886 and 3022–3033. New v18 regression.**

This is the most important finding.

`ObserveUnbound()` immediately calls `Note()`. That call performs `Print()` and potentially filesystem I/O. V18 introduces several new calls to `ObserveUnbound()` before all independent managed closing handles have been frozen.

I reproduced the following sequence.

1. Fill one scheduled micro in one execution. Establish one stop and one target.
2. Maintain correctly identified independent account copies.
3. One protective handle temporarily changes price by a tick.
4. The other managed handle temporarily shows Filled 1, with the execution and position updates outstanding.
5. The first leg's new retention message is printed. Both mutable objects revert during that message.
6. Receive or retain Cancelled 0 evidence for both legs, and allow the shortage interval to expire.

V18 retains the price discrepancy, subsequently reconciles it against the terminal rows and sends FPX. It never retains the other leg's Filled 1 observation.

The same failure occurs when the first discrepancy is on an account copy or during the fourth quote inspection.

| Scenario | V17 FPX | V18 FPX | Experimental correction |
|---|---:|---:|---:|
| Managed discrepancy, active legs | 0/8 | **8/8** | 0/8 |
| Managed discrepancy, settled legs | 0/8 | **8/8** | 0/8 |
| Account-copy discrepancy, active legs | 0/8 | **8/8** | 0/8 |
| Account-copy discrepancy, settled legs | 0/8 | **8/8** | 0/8 |
| Fourth-quote discrepancy, active legs | 0/8 | **8/8** | 0/8 |
| Fourth-quote discrepancy, settled legs | 0/8 | **8/8** | 0/8 |
| Clean controls | 16/16 | 16/16 | 16/16 |

These cover both directions, either protective leg first, and synchronous and asynchronous entry delivery.

I repeated the adverse cases using the illustrative cash-only configuration. The result was the same.

**No second entry fill, second OCO pair, collection contention or actual second closing execution is required.** The failure concerns evidence of a potential competing execution.

The logging reversion is simulated. I have established the code's behavior under that interleaving, without establishing its frequency on the actual connection.

#### C# 7.3 correction

Defer these retention messages until after the independent account and managed observations have been collected.

Add beside `unbound` at 182.

```csharp
private readonly Queue<string> evidenceNotes =
    new Queue<string>();
```

Replace 2731.

```csharp
evidenceNotes.Enqueue(
    "retaining account evidence " + item.Name +
    " " + item.Id + " " + item.State +
    " filled " + item.Filled);
```

Immediately before 2929, after the managed closing and entry inspections:

```csharp
while (evidenceNotes.Count != 0)
    Note(evidenceNotes.Dequeue());
```

Also replace 1238 in the repeated-terminal branch.

```csharp
if (submittingEntry || contrary ||
    atCallback.Filled > filled ||
    atCallback.State != orderState)
    SafeWatch();
```

Keep the evidence insertion and `RequireRefresh` merge synchronous.

This correction preserved the earlier two-entry-handle retention tests. It blocked all the adverse cases above while retaining the clean dispatch controls.

### 3.2 HIGH — A first-terminal protective callback can release contradictory managed evidence

**Lines 1223–1229, 1246–1250, 1496–1500 and 2878–2903. New v18 regression with additional inherited gaps.**

`DrillTerms` is initialized exclusively by Working or Accepted callbacks.

A protective order can instead be observed through the account before its first managed callback, with the first managed report being a cancellation.

In that case:

- Line 1225 takes the type from the mutable object.
- Line 1249 leaves `DrillTerms` null.
- `DrillLegConflict()` consequently returns false.
- The terminal refresh comparison at 2897–2902 validates the account row against the callback terms.
- The separate managed handle is checked for terminal state and fills, but its quantity and prices escape the new comparison.

I reproduced this with an earlier contradictory account observation, a correctly identified cancellation callback and a separate account copy matching the callback's actual terms.

The managed object remained wrong throughout the release.

| Managed discrepancy | V17 premature releases | V18 premature releases | Corrected |
|---|---:|---:|---:|
| Wrong protective price | 0/16 | **16/16** | 0/16 |
| Wrong quantity | 0/16 | **16/16** | 0/16 |
| Silently changed ID | 16/16 | 16/16 | 0/16 |
| Different managed OCO | 16/16 | 16/16 | 0/16 |

Each row includes eight emergency FPX cases and eight marker-retirement cases.

The price and quantity cases are genuine v18 regressions. The ID and OCO cases also occurred on v17.

I repeated the retirement cases with `CashOnlyEntryPerMicro=.94`, `VerifiedRoundTurn=1.88` and the matching post-execution cash. V18 cleared the recovery marker despite the managed disagreement.

There is a converse failure for type. A wrong mutable type at the first terminal callback can become the frozen reference type, preventing release even after both the managed order and account row correct themselves.

**One micro, one execution and one OCO pair suffice.**

#### C# 7.3 correction

At 1225, determine the scheduled protective type independently of whether a Working report preceded the cancellation.

```csharp
OrderType type = !drill ? atCallback.Type :
    (c.Name == "Stop loss"
        ? OrderType.StopMarket
        : OrderType.Limit);
```

At 1249, establish the terminal terms even when this is the first managed report.

```csharp
if (drill)
    c.DrillTerms = c.TerminalLeg;
```

After 2893, include the managed OCO in the settled comparison.

```csharp
if (pType == 4 && c.Bracket && managed != null &&
    !string.IsNullOrEmpty(c.Oco) &&
    managed.Oco != c.Oco)
    wait = "different managed OCO " + c.Name;
```

Retain the existing terminal row, proven-ID, quantity, visibility and execution requirements.

The corrected cases withheld release during the discrepancy and released after the managed and account evidence agreed again.

#### Related inherited quantity gap

At 1526–1528, `Remember()` compares prices and types for the same ID but omits quantity.

An account copy showing Working quantity 2 can disappear before the managed quantity-1 callback with the same ID. Both v17 and v18 subsequently dispatched timed FPX in all eight variants.

Add the scheduled quantity test to that comparison.

```csharp
else if ((!string.IsNullOrEmpty(id) ||
          object.ReferenceEquals(a.Order, o)) &&
         ((pType == 4 && a.Quantity != 1) ||
          !SameTerms(a, binding) ||
          (atCallback != null &&
           !SameTerms(a, atCallback))))
    a.RequireRefresh = true;
```

This blocked the eight contradictory cases and preserved the eight clean controls.

#### Harness qualification

The strict protective-type correction exposed four inherited `R90.cs` §4.2 `before binding` fixtures. At lines 180–182 those fixtures construct both protective orders with the stub's default Market type.

With the unchanged fixtures, the corrected strategy passed 2,807 groups and failed those four.

I supplied the missing fixture types in memory.

```csharp
leg.OrderType = stop
    ? OrderType.StopMarket : OrderType.Limit;
other.OrderType = stop
    ? OrderType.Limit : OrderType.StopMarket;
```

All 2,811 ordinary groups and all 2,849 instrumented groups then passed. No assertion was removed or weakened.

### 3.3 HIGH — The additional final entry reads leave new authorization intervals

**Lines 1028–1046 and 2412–2443. New v18 inspection intervals.**

R94's original fifth-option, cash and clock cases are fixed.

The new seventh Simulation-name query occurs after the last cached-cash read. The final commission inspection occurs after the last Simulation-name and clock checks.

I moved the changes to these new queries.

| Simulated change | V18 behavior | Applies to |
|---|---|---|
| Cached cash changes silently during seventh Simulation-name query | Entry submitted | First calibration |
| Clock advances beyond the 120-second bar limit during the new final cash or option query | Entry submitted | First calibration |
| Simulation changes during final prior-execution commission inspection | Entry submitted | Subsequent entry |
| Cached cash changes during final commission inspection | Entry submitted | Subsequent entry |
| Earlier execution's commission changes during the last execution's final fee read | Entry submitted, subsequent HOLD | Subsequent entry |

The first two require no previous trade. The last three require a previously reconciled trade in the same instance. Each trade can be a single micro filled at once.

Ordinary cash events, position changes and the commission amendments observed by the existing checks were correctly withheld.

These tests use simulated changes inside getters, including the playback-clock hook. They establish inspection ordering. They do not establish that every settings mutation is possible on the connected DEMO instance.

#### C# 7.3 correction

The following bounded recheck after 1040, before the existing final exposure and order inspection, closed these demonstrated intervals.

```csharp
last = ReadCash();

allowed = allowed && ValidCash(last) &&
    Math.Abs(last - preCash) <= 0.005 &&
    DrillAllowed() && EntryWindow(type, date);

CheckCommissions(true);
```

Retain the existing nonblocking collection, cash sequence, lifecycle, settings and ownership checks.

This withheld the adverse entries above and preserved the clean controls, including subsequent cash-only entries.

There is an important limit to this recommendation. Rearranging independent platform getters cannot produce an atomic account snapshot. The correction closes the reproduced intervals, with a remaining last-observation race. I would keep settings immutable throughout the rehearsal and use one explicitly scheduled calibration time.

### 3.4 HIGH — A terminal callback handle can regress silently during entry return

**Lines 1076–1101 and 1617–1635. Residual R94 §8.5 defect.**

V18 correctly freezes both references before logging. The remaining issue is how it evaluates the frozen callback reference.

Line 1079 effectively requires a matching terminal state only if the callback handle is still terminal.

I reproduced:

1. A synchronous Cancelled 0 callback establishes handle A.
2. The entry method returns a separate valid Cancelled 0 copy or null.
3. Immediately before return, A shows Working, CancelPending or Unknown.
4. The entry-return log restores A to Cancelled 0.

V18 retired the recovery marker without HOLD in all 12 combinations of direction, return path and adverse state.

A separate Working callback handle that silently becomes a Limit order can also receive a cancellation request after 31 seconds. The returned Market copy does not establish the type of that independent handle.

Both behaviors are inherited. The new frozen observations now make their correction straightforward.

These are single-entry failure paths. They require no partial fill or multiple bracket.

#### C# 7.3 correction

Replace the callback-handle test at 1076–1081.

```csharp
if (entryActive && handle != null &&
    (handle.Name != entryName ||
     handle.Instrument != Instrument ||
     handle.Quantity != qty ||
     handle.Action != RequiredAction(true) ||
     handle.Type != OrderType.Market ||
     (entryTerminalState.HasValue &&
      !EntryTerminalMatches(handle)) ||
     ((entryIds.Count != 0 ||
       (entryTerminalState.HasValue &&
        !string.IsNullOrEmpty(handle.Id))) &&
      !entryIds.Contains(handle.Id))))
    LoseOwnership("conflicting managed entry return " +
        entryName);
```

Keep the separate returned-order validation and both frozen cancellation observations.

At 1617 add the Market-type requirement.

```csharp
if (entryOrder.OrderType != OrderType.Market ||
    entryOrder.Instrument != Instrument ||
    entryOrder.Name != entryName ||
    entryOrder.Quantity != pN ||
    !ExpectedAction(entryOrder, true))
```

The experimental correction blocked the adverse retirements and cancellations while preserving valid copies, proven aliases and normal Working cancellation.

## 4. Cash-only adaptation

**R94 §4.4 is complete. I found no additional fee-code correction required for the specified posting model.**

The implementation correctly separates three quantities.

| Quantity | Purpose |
|---|---|
| `CostPerMicro` | Modeled economics and sizing |
| `VerifiedRoundTurn` | Independently measured total cash charge |
| `CashOnlyEntryPerMicro` | Independently measured entry debit used for ambiguity protection |

The default remains disabled at −1.

Lines 2073–2077 restrict its application to scheduled, one-micro, nonfunded drills with a positive verified round turn. Existing Simulation and exact-account checks still apply.

In cash-only mode, both booking and confirmation require finite, zero reported execution commissions. Negative or invalid commissions contaminate the accumulated fee and prevent confirmation. Amendment detection remains active.

The independent callback reruns passed the supplied 480 calibration, fee and cash-posting scenarios.

### Illustrative outcomes

With the test inputs of a $0.94 entry debit and $1.88 total round turn:

| One-micro result | Cash net | Model net | V18 behavior |
|---|---:|---:|---|
| 40-tick stop | −$21.88 | −$22.00 | Confirm |
| 80-tick target | +$38.12 | +$38.00 | Confirm |
| Four favorable ticks | +$0.12 | $0.00 | Confirm |
| Unchanged price | −$1.88 | −$2.00 | Confirm with matching event |
| Two favorable ticks | −$0.88 | −$1.00 | Overlap HOLD |

Missing post-execution events, cached-only changes, unexpected commissions and unresolved OCO or exposure evidence continue to prevent confirmation.

The order-evidence defect in §3.2 can still allow premature retirement independently of correct fee arithmetic.

### Calibration remains necessary

The earlier $8.46 debit across nine entry micros implies an apparent $0.94 per micro at entry. The supplied evidence does not establish the completed round-turn charge.

For the first calibration retain:

```text
VerifiedRoundTurn     = -1
CashOnlyEntryPerMicro = -1
CostPerMicro          = 2
```

The expected successful calibration outcome is a completed flat trade, an immediate `commission unverified` HOLD and a retained recovery marker.

Reconcile while stopped. Never configure verified zero merely because execution commissions are zero.

## 5. `BacktestChain=true`

**I found no v18 change reachable in the supported historical evaluation path that changes the evaluation regression.**

| Changed region | Historical evaluation effect |
|---|---|
| New property and default, 350 and 3656–3660 | Property exists, with no evaluation calculation using it |
| Live submission, 996–1103 | Excluded by line 779 |
| Order callback changes, 1160–1250 | Historical branch returns at 1155 |
| Closing identity and observation changes | Live supervision only |
| Fee validation, 2073–2077 | `StartLive()` only |
| Booking and confirmation, 2349–2481 | Live cash reconciliation only |
| Protection and FPX changes | Live supervision only |

Realtime chain mode remains refused at 403–407.

I independently replayed **2,670,437 observed primary bars across 1,965 trading dates** from the local MNQ cache.

| Run | Trades | Accounts | Passes | Differing fields |
|---|---:|---:|---:|---:|
| Installed-v3 archive | 3,853 | 2,368 | 958 | Reference |
| V18 baseline | 3,853 | 2,368 | 958 | 0 |
| V18 documented extreme | 3,853 | 2,368 | 958 | 0 |
| V18 installation-queue extreme | 3,853 | 2,368 | 958 | 0 |
| V18 maximum cash-only extreme | 3,853 | 2,368 | 958 | 0 |
| Experimental corrections, all four runs | 3,853 each | 2,368 | 958 | 0 |

All ten modeled session-end entry cancellations matched in each run.

The complete normalized CSV SHA-256, including the header and final newline, was:

```text
43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937
```

I also independently compared all four archived harness CSVs against the installed-v3 reference.

### Later

The following remain outside the proposed single-micro installation qualification.

| Issue | Additional conditions |
|---|---|
| Temporary missing OCO evidence across multiple brackets | Several protective pairs |
| Ambiguous residual lot attribution after partial FPX executions | Multiple entry lots with differing prices |
| Full nine-micro 3 + 4 + 2 closing, fee posting and cleanup qualification | Several fills and OCO groups |
| Generalizing fixed protective terms beyond scheduled drills | Mutable or resized multi-contract brackets |
| Actual provider contention, out-of-order updates and independent control qualification beyond the simulated fixtures | Platform-specific qualification |
| Historical funded reuse of an earlier cancelled FPX identity | Funded Analyzer |
| Synchronous funded historical exit before return confirmation | Funded Analyzer |
| Strict funded coverage failure on 10 September 2020 | Funded historical data qualification |

The newly reproduced closing-fill and terminal-refresh failures in §§3.1–3.2 belong **before calibration**.

## 6. Installation and DEMO prerequisites

I inspected the adjacent installation and rehearsal material read-only.

| File | Current finding |
|---|---|
| `../install_1215/target.env` | Correct tentative v18 digest and identifying text |
| `../src/FastPass50K.cs` | Still `715f7b5c…`. The installation guard at line 23 correctly refuses it |
| `../rehearsal/fp_1_configure_v18.py` | Correct one-micro settings, explicit starting-cash placeholder and both fee settings at −1 |
| `../rehearsal/fp_2_press_ok_v18.py` | Corresponding settings and placeholders |
| `../install_1215/12_reconcile.txt` | Absent at review time |
| Original supplied rehearsal settings | Still specify 40 micros |

The v18 rehearsal copies address the earlier configuration concern. Both copies still require the reconciled starting balance, chosen side and appropriate schedule to be supplied consistently.

The completed DEMO financial reconciliation remains outstanding in the supplied evidence.

Before establishing the new simulation evaluation:

1. Verify the nine entry micros, nine exits, all three OCO dispositions, account-wide flatness and absence of outstanding orders.
2. Confirm v3 has stopped and preserve its source, record, logs and account evidence.
3. Reconstruct execution-derived gross proceeds, entry debit, closing charges and final USD cash.
4. Use that recorded final cash as the explicit `AccountStartBalance`.
5. Verify the initial format-9 record has zero confirmed profit, zero model profit, zero daily result, relative floor −$2,000, empty status and no recovery marker.

The reconciliation script's `READY TO REBASELINE` result alone cannot establish the financial reconciliation. It also depends on independently verifying the recorded terminal order dispositions.

## 7. Installation decisions for Tuesday 15 December, 16:00 CT

| Planned activity | Unmodified v18 | Requirements |
|---|---|---|
| **Evaluation regressions** | **YES** | Stage the reviewed source digest, verify the loaded build and run installed baseline and extreme full-file comparisons with applied settings evidence. |
| **Flat-account tests** | **YES, conditional** | Complete §6. Use empty `DrillTimes`, `DrillOnly=true`, `MaxMicros=1`, evaluation mode, explicit starting cash and both fee settings at −1. Establish the clean baseline before manual handoff tests. |
| **First one-micro calibration trade** | **NO** | Correct §§3.1–3.4. Hash and compile the corrected source, repeat callback qualification and installed regressions, complete flat-account and independent recovery tests. Retain both fee settings at −1. |
| **Ordinary supervised one-micro observations** | **NO** | Complete the preceding corrections and qualifications. Complete calibration and stopped reconciliation. Configure independently measured fees, using cash-only mode if the actual posting evidence confirms it. |

### First exposed calibration configuration

| Setting | Required value |
|---|---|
| Connection and account | Simulation, exact dedicated DEMO identity |
| Instrument and series | Active MNQ 03-27, one-minute Last, matching ETH templates |
| `BacktestChain` / `Funded` | `false` / `false` |
| `DrillOnly` / `MaxMicros` | `true` / `1` |
| `DrillTimes` | One explicitly selected Chicago time |
| `DrillSide` | Explicit `1` or `-1` |
| Stop / target / hold | 40 ticks / 80 ticks / 10 minutes |
| `VerifiedRoundTurn` | `-1` |
| `CashOnlyEntryPerMicro` | `-1` |
| `CostPerMicro` | `2` |

Require an advancing successful heartbeat, demonstrated manual handoff, independently verified recovery authority and a designated recovery operator before exposure.

## 8. Required fixes and final assessment

Before calibration:

1. **Defer retention logging** until independent closing evidence has been captured, including repeated terminal callbacks.
2. **Complete protective terminal validation** when no Working or Accepted callback preceded cancellation. Check managed OCO and retain same-ID pre-binding quantity contradictions.
3. **Close the demonstrated late authorization intervals** involving cash, Simulation permission, clock expiry and earlier execution amendments.
4. **Validate the frozen callback entry handle consistently**, including regression from a terminal state and Market type before cancellation.

Correct the four inherited protective-type fixtures and retain their existing assertions.

The cash-only adaptation needs no further change arising from this review. Its use still depends on independent calibration of the actual DEMO charging model.

The evaluation engine needs no correction. V18 can proceed to regression and flat-account qualification once the staging and account prerequisites are satisfied.

**RESULT: READY FOR DRILLS AFTER FIXES**