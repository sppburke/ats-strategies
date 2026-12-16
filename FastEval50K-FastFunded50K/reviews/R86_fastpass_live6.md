# FastPass50K v9 — Sixth live-mode review

**I would allow a supervised, one-micro execution and commission-calibration rehearsal on the independently verified Simulation DEMO account. I would still postpone deliberate exposed order failures, interrupted trades and full-size operation. Funded mode remains unqualified.**

V9 resolves several of the most important R85 defects. The outstanding issues concern contradictory order evidence, recovery after disconnection, final cash confirmation and funded historical settlement.

There is also a significant new finding about the selection of funded preset 10.

## 1. Verification and evidence

I worked read-only, offline, without starting other agents. I made no changes to the strategy or its supporting files.

### Compilation

| Evidence | Result |
|---|---|
| SHA-256 of `FastPass50K_v9.cs` | `d9d3e250af537ae0aae17353b4425758c6dd9d46ba393add5cacf25cfcbe5266` |
| SHA-256 recorded in `compile_SHA256SUMS` | **Exact match** |
| Implementation copy in `../impl_v9/` | Exact match |
| Archived v9 copy in `../install_1214/` | Exact match |
| NT 8.1.9.1 compilation receipt | 0 errors, 0 warnings, exit 0 |
| Supplied v8-to-v9 diff | Matches a freshly generated source diff, excluding filename headers |

The `1B10BD7E…` digest in the receipt is the installed DLL. It also agrees with the archived installed-build evidence. The compilation discrepancy raised in R85 is resolved.

### Independent regression work

The parent project contains the original minute data, installed-v3 Analyzer output, Python reference CSVs and funded selection records. I used those additional local materials to extend this review.

I reran the Python signal, evaluation and funded-chain calculations in memory, without enabling their disk caches. I also compared source blocks, checked the state schema, reproduced the cash predicates and exercised simplified order-event permutations.

**The fresh evaluation reference reproduced all 3,853 installed-v3 trades with zero differences across all 14 CSV fields**, including the independently recalculated yardstick.

The actual v9 NinjaTrader Analyzer run remains outstanding. The implementer's temporary C# harness is unavailable here, so I cannot independently certify its reported 2,069 assertions. The `SCENARIOS.md` results are useful evidence of the tested sequences.

All unqualified C# line numbers below refer to `FastPass50K_v9.cs`. The patches are proposed C# 7.3 integration changes and have not been compiled against NT.

---

## 2. Disposition of every R85 item

The blocking column concerns the affected **exposed evaluation failure drills**. A blocker for interrupted-trade recovery need not prevent a supervised ordinary calibration trade.

### R85 section 8

| Item | Requirement | V9 disposition | Blocks drills? |
|---|---|---|---|
| 1 | Establish simulation eligibility at submission | **Partly.** Exact account, ASCII digits, bound connection, Simulation name, one micro and final check implemented at 660–697, 732–749, 812–818 and 2442–2447. Independent simulation identity remains an installation check. | No for the independently verified named DEMO. Yes elsewhere. |
| 2 | Remove artificial FPX settlement | **Done.** Lines 129, 1095–1100 and 2297–2302 require acknowledgement and execution reconciliation. | No for the original case |
| 3 | Resolve ambiguous OCO cancellation | **Done for the original race.** Lines 1965–1988 impose an indefinite sibling veto. Separate identity defects remain. | Yes for conflicting identities and exposed removal |
| 4 | Independent protection supervision and residual allocation | **Done for the specified cases.** Lines 2156–2247 and 2369–2386 supervise an outstanding FPX and reject ambiguous residual lots. | No for the original cases |
| 5 | Remove another mandatory state write before emergency liquidation | **Done.** Lines 755–759 and 2255–2313 use the previously installed marker. | No |
| 6 | Reset refusal clocks and retain Strategy 6 exit intention | **Done.** Lines 783–786, 1216–1220 and 1796–1799. | No |
| 7 | Commission-aware final cash and safe retirement | **Partly.** Exact expected cash and execution fees are substantial improvements. Corrected commissions, transaction finality and the last commit interval remain concerns. | **Yes** for automatic retirement and boundary tests |
| 8 | Missing state, legacy state, connection and platform recovery | **Partly.** Recovery format and prior-use detection are improved. Provider synchronization and conflicting terminal evidence remain unresolved. | **Yes** for interruption and recovery |
| 9 | Session handoff, entry cutoffs and failure evidence | **Partly.** Configuration checks, cutoff tracking and fault logging work. An account-visible entry without a strategy handle can escape cancellation. Platform handoff still requires observation. | **Yes** for affected failure drills |
| 10 | Exact compile evidence and actual evaluation regression | **Partly.** Exact source binding established. Fresh Python/v3 comparison passed. Actual v9 NT regression outstanding. | **Yes**, before exposed failure qualification |

### R85 individual findings

| R85 | V9 disposition and remaining work | Blocks drills? |
|---|---|---|
| 2.2 | **Done.** No elapsed-time inference of absence. A silent null FPX remains reserved. New contradictory-evidence case discussed below. | No for original sequence |
| 2.3 | **Done.** Retry clock resets at retirement and independent reservation. Synchronous callbacks govern a null return. | No |
| 2.4 | **Done.** Pending FPX is excluded from bracket allocation. Independent shortage/unverified-protection and exit alarms remain active. | No |
| 2.5 | **Done.** No `SaveState()` inside the supervised exit path. Existing marker and ownership remain mandatory. | No |
| 2.6 | **Partly.** A, pending Strategy 6 reversal, is fixed. B, restored supervision, has a new implementation but insufficient evidence of completed synchronization. | **Yes**, drill 14 |
| 3.2 | **Done for the specified cancellation race.** A working sibling cannot become permission to send FPX merely by waiting. Independent cancellation remains deliberately unresolved without stronger evidence. | Exposed drill 11 remains restricted |
| 3.3 | **Partly.** Callback references, ID history, separate observations and terminal-state checks are present. Some observations can still be forgotten or incorrectly associated. | **Yes** |
| 3.4 | **Done for the specified examples.** Interchangeable lots can be allocated. Different surviving risk prices block automatic residual liquidation. Active partial targets and stops are vetoes. | No for original cases |
| 4.1 | **Partly.** The gross-balance and entry-commission examples are fixed for verified stable fees. Unknown fees fail closed. Corrected execution fees and provider finality remain open. | **Yes** for automatic operation |
| 4.3 | **Partly.** `CanCommit()` and post-flush checks substantially improve retirement. A worker-event race and reconnect shortcomings remain. | **Yes** |
| 4.4 | **Partly.** Prior lock, log and heartbeat prevent ordinary silent reinitialization. Failed first startup and chain-mode logging can also strand genuinely new accounts. | Recovery and startup sequencing |
| 4.5 | **Done for valid v8/v9 records.** Format 9, backward-visible `RECOVERY`, marked-v8 backup and legacy refusal are implemented. Older software can still rewrite the schema. | No following verified migration |
| 5.1 | **Partly.** The specific operator-selected Simulation DEMO arrangement is implemented. A connection display name alone does not establish every possible account's simulation classification. | No for verified intended DEMO |
| 5.2 | **Partly.** Required strategy settings, session advance, actual-time cutoffs, late-fill policy and Playback clock selection are implemented. Some cancellation and platform-handoff cases remain. | **Yes** for affected tests |
| 5.3 | **Done.** Live execution dates use the 17:00 boundary. Both entry and closing dates must agree with the reservation. | No |
| 5.4 | **Done.** Distinct subsequent HOLD reasons are queued. Heartbeat distinguishes dispatch and successful audit completion. | No |
| 6.1 | **Done at source level.** Funded preset validation and saved-preset equality are conditional on funded mode. Actual NT comparison remains required under item 10. | Regression evidence only |
| 6.2 | **Partly.** Final-date declaration, session-end timestamp, historical flatness and failed rollover handling are present. Incomplete intermediate sessions, range overrun and late position notification remain concerns. | Funded only |

---

## 3. Order management and new v9 defects

### 3.1 BLOCKER — An observed FPX can disappear from the evidence

**Lines 1990–2020, 2063–2095, 1095–1100. New in v9.**

Removing the artificial absence timeout was correct. There is a separate problem in the replacement account-observation logic.

The following exclusion prevents the strategy recording an account observation when an FPX has no bound order yet.

```csharp
if (!(pex && o.Name == attempt.Name && attempt.Order == null))
{
    ObserveUnbound(o);
    wait = "awaiting strategy identity for " + o.Name + " " + o.OrderId;
}
```

A matched pending FPX also bypasses the subsequent snapshot comparison at line 2086.

Consider the more adversarial sequence.

| Step | Observation |
|---|---|
| 1 | Own one long micro. FPX1 returns null. |
| 2 | Account orders expose FPX1 as Filled, quantity one. Its execution and position update are delayed. |
| 3 | The account row disappears during an order-list refresh. |
| 4 | A contradictory strategy callback reports FPX1 Cancelled, zero filled, under another identifier. |
| 5 | The callback binds the otherwise unidentified attempt. |
| 6 | Its terminal, reported and executed quantities all equal zero. |
| 7 | The displayed position remains long. The cancellation refusal interval expires. |

The account's earlier Filled observation has left no durable veto in the strategy's ledger.

The ordinary exposure checks can still block a second liquidation if the account position has updated. They cannot recover the forgotten observation.

This sequence requires inconsistent or delayed provider evidence. That is precisely the condition the failure drills should test.

The claim in `SCENARIOS.md` that disappearance alone cannot eliminate an observation needs this qualification.

**Patch**

Record all unidentified FPX observations, including terminal ones. Keep them separate from permission to liquidate so they do not suppress the independent stop audit.

```csharp
// In the match == null branch, after validating the name.
ObserveUnbound(o);

if (!(pex && o.Name == attempt.Name))
    wait = "awaiting strategy identity for " + o.Name;

continue;
```

For a matching pending attempt, also preserve evidence ahead of the callback ledger.

```csharp
if (match == attempt && pex)
{
    if (Terminal(o.OrderState) || o.Filled > match.Executed)
        ObserveUnbound(o);

    continue;
}
```

After resolving observations, retain a separate submission veto.

```csharp
bool evidencePending = unbound.Count != 0;

accounted = inspect && !evidencePending &&
            entryVisible && visible.Count == closes.Count;

return inspect && !pex && siblings && !evidencePending;
```

Adjust the existing unconditional `unbound.Count` wait at line 2095 to allow observation-only protection inspection for an outstanding FPX.

Require authoritative resolution before clearing a contradictory terminal observation.

### 3.2 HIGH — OCO membership can incorrectly establish order identity

**Lines 2005–2020 and 2094. New in v9.**

`ObservationResolved()` accepts a single acknowledged order of the same name and OCO group as the explanation for an otherwise unidentified order.

The condition does not require a proven identifier transition. For a nonterminal observation, it does not require corresponding state, quantity or price agreement either.

For example:

1. The strategy knows a Working stop under ID A.
2. The account exposes a second stop under ID B, with the same entry signal and OCO.
3. B is in a cancellation or amendment transition.
4. The strategy has received no callback establishing that B replaces A.
5. The acknowledged stop A immediately satisfies the OCO fallback.
6. B disappears at the next audit.

V9 can discard B's observation while A remains the visible acknowledged order.

An OCO group identifies a relationship between orders. It does not by itself prove that two identifiers represent one amended order.

The current audit waits for the pass in which B appears. The following audit can lose that protection.

**Patch**

Restrict resolution to established references and aliases.

```csharp
bool sameIdentity =
    c.References.Exists(r => object.ReferenceEquals(r, item.Order)) ||
    (!string.IsNullOrEmpty(item.Id) && c.Ids.Contains(item.Id));

if (!sameIdentity)
    continue;

if (!string.IsNullOrEmpty(item.Oco) &&
    !string.IsNullOrEmpty(c.Oco) &&
    item.Oco != c.Oco)
    continue;
```

Keep the existing terminal-state and quantity comparisons.

A verified provider amendment relationship could subsequently add an alias. Until that relationship is established, an unidentified replacement should remain a veto, with an explicit reconciliation message.

This change will produce some conservative HOLDs on adapters that replace both the object and identifier. That behavior should be measured during the ordinary rehearsal.

### 3.3 HIGH — A null-return entry visible in the account can escape cancellation

**Lines 819–828, 1103–1122, 2044–2055 and 2353–2357. Regression from v8.**

V8 line 1710 assigned a verified matching account entry to `entryOrder`. V9 removed that assignment.

If the managed entry returns null, the strategy receives no order callback, and the account subsequently shows the unique working entry, v9 does this:

```csharp
entryVisible = entryOrder != null;
```

`entryVisible` is false. `entryOrder` remains null.

At the thirty-second entry alarm, and again at the entry cutoff, `RequestEntryCancellation()` returns immediately because `entryOrder == null`.

The strategy holds and preserves the reservation. The actual entry may remain capable of filling.

This contradicts the unconditional interpretation of the cancellation claim in `SCENARIOS.md`.

There is a second error in this branch. `entryVisible` doubles as the duplicate detector. When the first observed entry has no bound handle, a second matching entry can evade that detector too.

**Patch**

Separate uniqueness from possession of a managed handle.

```csharp
bool entrySeen = false;
Order entryCandidate = null;
```

Inside the matching entry branch:

```csharp
if (entrySeen || o.Quantity != pN ||
    (entryOrder != null && !SameOrder(entryOrder, o)))
{
    LoseOwnership("conflicting account entry " + entryName);
    return false;
}

entrySeen = true;
entryCandidate = o;
entryVisible = entryOrder != null;
```

After the entire account snapshot has been checked:

```csharp
if (entryOrder == null && entryCandidate != null)
{
    Hold("account-visible entry lacks managed handle: " +
         entryCandidate.OrderId + ", verify cancellation");
}
```

Where NT confirms that the unique account object is a valid strategy-owned cancellation handle, bind it after that verification.

```csharp
entryOrder = entryCandidate;
```

Do not issue `CancelOrder()` through an unverified foreign reference. Until the installed connection demonstrates the handle relationship, retain an explicit manual cancellation requirement for this case.

### 3.4 BLOCKER for interruption drills — Reconnect freshness is insufficient

**Lines 922, 1016, 1682, 2330–2356 and 2442–2515. New recovery implementation.**

The positive improvements are substantial.

- A connection event is filtered by the bound connection.
- HOLD survives reconnection.
- The strategy compares live executions against its ledger in both directions.
- Signed positions and visible orders must agree.
- Rejection-driven platform recovery remains latched.

The remaining problem is what constitutes a fresh provider observation.

`CashUpdate()` calls `ObserveProviderUpdate()`. Any USD cash notification received while the connection reports Connected can satisfy the new generation's freshness requirement.

Consider this sequence.

1. A protected position is open.
2. Connectivity is interrupted.
3. The target fills during the interruption.
4. On reconnect, the cached order list, executions and positions still show the old protected position.
5. An unchanged CashValue update arrives.
6. All locally visible evidence agrees with the old ledger.
7. `TryRestoreSupervision()` clears `disconnected`.
8. The scheduled deadline arrives before the recovered target execution.

The execution comparison cannot detect an execution missing from both local lists. Its bidirectional comparison validates consistency of the available evidence.

It cannot establish the completeness of the provider's replay.

There is a converse problem too. If the adapter removes settled entry orders from `Account.Orders`, the `accounted` requirement can prevent restoration indefinitely.

**Patch**

Keep the recovery generation, but require independent provider synchronization evidence before restoring authored liquidation.

```csharp
private int synchronizedGeneration = -1;
```

In `TryRestoreSupervision()`:

```csharp
lock (holdLock)
{
    generation = lossGeneration;

    if (generation == 0 ||
        generation != refreshedGeneration ||
        generation != synchronizedGeneration)
        return;
}
```

Populate `synchronizedGeneration` only following verified completion of the relevant provider's order, position and execution synchronization.

Remove the ability of an ordinary cash notification to establish that completion.

I cannot establish a suitable provider-specific completion API from the local material. Until one is verified, interrupted exposure requires supervised reconciliation. A time delay would leave the underlying ambiguity intact.

#### Pending-entry interruption can also lose its exit intention

At line 2330, `ApplyExecutions()` recomputes `pen` before line 2333 tests whether a pending entry was interrupted.

If the first audit following the interruption completes the entry ledger, the interruption condition can be lost.

Preserve the earlier intention.

```csharp
bool interruptedEntry = disconnected && pen;

ApplyExecutions();

if (interruptedEntry || (disconnected && pen))
    WantExit("entry interrupted by connection loss");
```

The strongest implementation records the interrupted reservation at connection loss, with appropriate synchronization, and preserves that information through callback ordering.

### 3.5 What now works in the ordinary OCO and protection cases

**Lines 1965–1988, 2096–2136 and 2156–2247.**

I reproduced the documented stable-bracket, one-contract permutation exercise in a simplified in-memory model.

Across the 360 permutations beginning with a target execution, target report or sibling cancellation, the model produced no competing FPX.

The initial observations matter. If a deadline arrives before any evidence of an existing close, v9 may legitimately initiate its scheduled exit. The permutation result cannot establish that the provider will serialize all simultaneous fills safely.

The following outcomes agree with the source.

| Scenario | V9 behavior |
|---|---|
| Null FPX, silent for 31 seconds | Reservation remains. No replacement |
| FPX pending and stop removed | Independent protection alarm can run. No second FPX |
| Stop Cancelled, target Working in the same OCO | HOLD after the interval. FPX withheld |
| Target Filled, execution delayed | FPX withheld |
| Both bracket legs confirmed Cancelled in the same OCO | Emergency FPX becomes possible after verified stop shortage |
| Missing OCO evidence after cancellation | Indefinite veto |
| Active partially filled target | Closing transition blocks FPX |
| Partial FPX, identical risk prices | Remaining interchangeable quantities can be reconciled |
| Partial FPX, multiple possible surviving risk prices | HOLD and no residual authored exit |

**An important consequence for drill 11:** cancelling the stop alone does not guarantee automatic liquidation. A still-working target, missing OCO link or unresolved replacement can leave the position open under HOLD.

That conservative choice resolves the original competing-exit defect. It also means the operator must be prepared to intervene during a protection-removal experiment.

---

## 4. Cash confirmation, retirement and state

### 4.1 HIGH — Corrected execution commissions are silently ignored

**Lines 108–113, 958–965, 983, 1013–1015 and 1712–1777. New v9 defect.**

V9 records execution commissions for the first occurrence of each execution ID.

Its duplicate-execution check compares:

- Order identity.
- Quantity.
- Price.

It omits the commission.

The duplicate branch returns before updating `reportedFees` or classifying the changed commission as contradictory evidence.

Consider a ten-micro trade.

| Item | Amount |
|---|---:|
| Starting cash | $50,000 |
| Gain | 602 ticks |
| Gross | $3,010 |
| Initially reported fees | $10 |
| Expected cash at `VerifiedRoundTurn=1` | $53,000 |
| Corrected aggregate execution fees | $11 |
| Final cash | $52,999 |

Suppose the corrected commission arrives on the existing execution ID before the intermediate $53,000 cash event.

The duplicate callback is ignored. V9 still considers the fees to be $10. The intermediate cash satisfies its exact confirmation predicates and can produce PASSED.

I reproduced those confirmation decisions in the in-memory cash calculation. With $10 recorded, the $53,000 observation qualifies. With $11 recorded, it fails.

This scenario depends on whether the provider emits execution amendments in this form. The code should handle contradictory fee evidence whenever it is received.

**Patch**

Extend the execution stamp.

```csharp
public double Commission;
```

Capture the value once and store it on the first occurrence.

```csharp
double commission = execution.Commission;

seenExecutions.Add(executionId, new ExecutionStamp
{
    Order = o,
    Quantity = quantity,
    Price = price,
    Commission = commission
});
```

Add a fee conflict latch to the duplicate branch.

```csharp
if (!prior.Commission.Equals(commission))
{
    feeConflict = true;
    Hold("execution commission changed: " + executionId);
    return;
}
```

Declare `feeConflict`, reset it for a genuinely new reservation, and make `CanCommit()` reject it.

Keep exposure supervision enabled. A fee discrepancy alone does not invalidate an otherwise established position.

### 4.2 Exact cash confirmation is substantially better, with a remaining evidence limitation

**Lines 1712–1731 and 1764–1787.**

The original R85 examples now produce the appropriate decisions with verified stable fees.

| Trade and observation | Expected final cash | V9 decision |
|---|---:|---|
| Ten micros, +600 ticks, gross posted | $52,990 | Reject $53,000 |
| Same trade, final commission posted | $52,990 | Confirm $52,990 |
| Ten micros, +601 ticks, only entry fees posted | $52,995 | Reject $53,000 |
| One micro, +2 ticks, only entry commission posted | $50,000 | Reject $49,999.50 |
| One micro, zero net, no newer event | $50,000 | Wait, then HOLD |
| One micro, zero net, fresh matching event | $50,000 | Can confirm |
| Unknown round-turn fees | Unknown | Manual reconciliation |

The `ambiguousCash` rule will also deliberately refuse some genuine small losses. A one-tick gain under a $1 round turn, for example, produces a 50-cent net loss identical to the entry commission.

That is reasonable during calibration.

The remaining limitation is that the cash sequence establishes event ordering. It cannot establish the transaction represented by a particular cash event.

For example, a zero-net transaction can receive an unchanged cash refresh after the final execution but before its component postings. That observation satisfies the existing amount and freshness tests.

Consequently:

- Keep `VerifiedRoundTurn=-1` for the initial calibration.
- Verify actual execution commission behavior and cash posting order.
- Verify whether execution objects can acquire corrected commission values.
- Exercise a zero-net trade and a small ambiguous loss.
- Enable automatic retirement only after establishing the provider's final-balance semantics.

The default unknown-fee behavior is appropriate for an initial supervised observation.

### 4.3 HIGH — The final recovery-marker replacement still has a worker-event race

**Lines 1649–1663, 1672–1683 and 2457–2465. Residual defect in the new commit implementation.**

The staged-file flush and revalidation are worthwhile improvements.

The final cash sequence check is currently:

```csharp
lock (cashLock)
    if (cashSequence != finalSequence.Value)
        throw new InvalidOperationException(...);

if (stateExists) File.Replace(tmp, statePath, backup);
```

The lock is released before replacement.

A worker can publish a contradictory cash update in that interval. Connection loss can also be published after `CanCommit()` and before the marker is cleared.

The documented harness injection at the final account read exercises an earlier point in the operation. It does not cover this last interval.

**Patch**

Following all platform reads, serialize the local final decision and durable replacement against the existing worker publishers.

```csharp
if (finalSequence.HasValue)
{
    // Retain the existing post-flush platform checks first.

    lock (holdLock)
    lock (cashLock)
    {
        if (cashSequence != finalSequence.Value ||
            disconnected || platformRecovery ||
            ownershipLost || terminating ||
            !stateExists || !markerInstalled ||
            !recoveryRequired || feeConflict)
            throw new InvalidOperationException(
                "recovery changed during commit");

        File.Replace(tmp, statePath, backup);
    }

    return;
}
```

Keep NinjaTrader account queries outside these locks. Ensure the termination path participates in the same commit synchronization.

The small locked filesystem operation can delay worker publication. Measure it during the filesystem-failure rehearsal. This patch establishes a local commit point. Provider-level finality still requires the evidence described above.

### 4.4 HIGH — Conflicting terminal entry states are treated as equivalent

**Lines 865–890, 2033–2055 and 2358–2366. Inherited weakness, still relevant to v9 retirement.**

Closing orders now compare the actual terminal state. Entries only retain `entryTerminalFilled`.

A Cancelled strategy callback with zero fills and an account entry snapshot reporting Rejected with zero fills satisfy the current terminal quantity checks.

If the strategy's rejection callback arrives after retirement, the early retired-order return at line 865 can bypass the platform-recovery latch.

**Patch**

Remember the terminal entry state.

```csharp
private OrderState? entryTerminalState;
```

Reset it before each reservation. In `OnOrderUpdate()`:

```csharp
if (Terminal(orderState))
{
    if (entryTerminalState.HasValue &&
        entryTerminalState.Value != orderState)
    {
        LoseOwnership("conflicting terminal entry states");
        return;
    }

    entryTerminalState = orderState;
    entryTerminalFilled = filled;
}
```

Require agreement in both entry snapshot checks.

```csharp
if (!pen && (!entryTerminalState.HasValue ||
             o.OrderState != entryTerminalState.Value ||
             o.Filled != filledQty))
    wait = "terminal entry state mismatch";
```

Process a rejection requiring platform recovery before discarding a retired terminal callback.

### 4.5 State-file assessment

The reader and writer use exactly the same 17 keys. I verified the sets independently.

The following behaviors are correct.

- A valid marked v9 account remains held on restart.
- A clean v8 record is recognized.
- A valid marked v8 record is backed up and fenced with `status=RECOVERY`.
- The installed v3 reader at lines 651–671 sees that nonempty status and sets `alive=false`.
- A missing previously established main record cannot be silently recreated by an ordinary subsequent `File.Replace()`.
- True overnight execution conflicts preserve recovery evidence.
- A delayed Tuesday cancellation following a Monday closing execution can still be accounted for on Monday.

There are two operational qualifications.

#### A. Chain-mode logging can poison initial live startup

**Lines 348–357, 1394–1425 and 1532–1536. New interaction.**

A realtime chain-mode refusal with populated drill times calls `PreparePaths()` and `Note()`.

On an otherwise unused account, this creates the live account log. The next correct live enable sees prior use but no state record and enters HOLD.

This can occur simply by performing R83 drill 2 in the specified order.

**Patch**

Use NinjaScript Output for the mode refusal without creating the live account's persistence artifacts.

```csharp
if (BacktestChain)
{
    Print("FastPass50K: chain mode refused in realtime. " +
          "No live orders or drills.");
    return;
}
```

Apply this inside the realtime branch before any call to `PreparePaths()`.

Failed initial live enables can similarly leave a lock or log. The conservative refusal is preferable to silently resetting a used account, but an explicit initialization record would distinguish these cases more accurately.

#### B. The existing rehearsal state requires migration

The installed v3 writes only `floor`, `lastEod`, `status` and `start`.

V9 correctly refuses this schema. Therefore, applying the new strategy directly to the existing rehearsal account may prevent even the first calibration order.

Preserve and reconcile the existing state before migration. Do not obtain a fresh baseline by discarding the old account's history.

---

## 5. Drill authorization, clocks and operational behavior

### 5.1 Drill account binding

The new gate at lines 660–670 checks all of the following:

- Realtime operation.
- `BacktestChain=false`.
- Reference equality of the bound account and connection.
- Connected order and price services.
- Exact ordinal equality between `Account.Name` and `DrillAccount`.
- The complete ASCII pattern `DEMO[0-9]+`.
- Exact connection options name `Simulation`.

The final submission at lines 812–818 also requires one micro and repeats `DrillAllowed()`.

I confirmed that the configured connection-name API is present in the compiled source.

For the particular environment described in `NOTES.md`, with its independently established Simulation connection and uniquely selected DEMO account, I consider this adequate for supervised demo rehearsal.

I would retain the independent account check before enabling. The source does not establish that the string `Simulation` is an immutable provider classification on every possible NinjaTrader installation.

`DrillOnly` is effective for both primary and secondary ordinary entries. The final submission method checks it again.

### 5.2 Session-close supervision

Lines 1460–1489 now enforce the important execution configuration.

- OnBarClose.
- Last market data on both series.
- WaitUntilFlat.
- GTC.
- StopCancelClose.
- PerEntryExecution.
- Strategy-controlled quantities.
- Enabled platform session liquidation with an advance of 1–59 seconds.

The earlier of the ordinary entry cutoff and session end minus thirty minutes is captured. The live exit deadline is capped at one minute before session end.

The first drill fill recalculates its own holding deadline.

These changes satisfy the principal configuration and cutoff corrections from R85.

Two remaining points require observation.

1. `PlatformWindow()` at lines 2249–2253 remains true after the original session has ended. If the platform fails to close a position, later authored exits remain withheld, including after the next session opens. An explicit overdue-position alarm and manual recovery are needed.
2. A pending FPX or another unresolved close can prevent the strategy from reaching the platform-window diagnostic inside `TrySubmitExit()`. The ordinary order alarms still apply.

Add a separate overdue-session check in `LiveWatch()`.

```csharp
if (remaining > 0 && ChicagoNow() >= liveSessionEnd)
{
    Hold("position survived platform session close: " +
         remaining + " micros, reconcile immediately");
}
```

Do not infer that a second liquidation is safe from the elapsed session deadline alone.

The Playback-specific clock selection is now present. A Playback connection will not satisfy the Simulation drill-account gate, however. Recorded-time drill entries therefore need a separate controlled harness or a separately authorized playback configuration.

### 5.3 Failure logging

The original first HOLD reason remains stable. Subsequent distinct faults are retained and flushed. The heartbeat now reports separate dispatch and completed-audit timestamps.

These are meaningful improvements.

An audit that returns successfully can still find an unresolved position, enter HOLD or await callbacks. A healthy heartbeat establishes dispatcher activity and completed control flow. The position and coverage records establish what was observed.

---

## 6. BacktestChain and funded qualification

### 6.1 Evaluation regression

**I found no material historical evaluation trading-path change for the supported baseline configuration.**

The following comparisons support that conclusion.

| Component | Finding |
|---|---|
| Double stochastic implementation | Identical to installed v3 |
| Historical clock | Identical |
| Strategy 6 calculations | Identical after excluding the live reservation branch and equivalent exit routing |
| VORB and VBreak2 | Identical |
| Yardstick | Equivalent |
| Evaluation sizing, stop and target | Equivalent |
| Historical FPX | Same literal name and quantity calculation |
| Historical entry average and exit classification | Equivalent to installed v3 |
| `BacktestExecution()` | Identical to v8 |
| Historical account replacement and pass calculation | Equivalent to v3 |
| Existing 23 v8 NinjaScript property declarations | Identical |
| Existing defaults | Preserved |
| Four appended properties | Inert for historical evaluation decisions |

The old unconditional funded-preset validation has been corrected at line 310. Evaluation with preset 2 is again permitted.

The live-only drill, order-supervision, cash and recovery logic is excluded from historical evaluation processing.

The remaining chain-mode differences are diagnostic or lifecycle related. The chain-to-realtime warning can currently create the live account log, as discussed in §4.5.

### Independent 3,853-trade check

I used the archived `nt_chain_2.csv`, `twin_chain.csv`, original local minute data and supplied Python calculations.

| Comparison | Result |
|---|---:|
| Archived NT v3 trades | 3,853 |
| Archived twin trades | 3,853 |
| Fresh Python evaluation trades | 3,853 |
| Fresh simulated accounts | 2,368 |
| Fresh passes | 958 |
| Differing trade fields against NT v3 | **0** |

The comparison covered both timestamps, side, quantity, both prices, strategy type, account, balance, exit reason, stop ticks, target ticks, floor and yardstick.

I used the requested history through 8 December 2026. The local raw data also contains part of the following trading date, which I excluded.

**Still required:** execute v9 itself in NinjaTrader using the original settings, then repeat with populated extreme drill settings. Compare the entire ordered CSV, including the row count and tail.

The parent project's `compare.py` and `compare_funded.py` truncate to the earlier final entry timestamp. That can conceal a missing tail. For this qualification, require the complete files to agree before applying any common-period filtering.

### 6.2 HIGH — Funded settlement can bypass the declared end-date guard

**Lines 438–454, 498–511 and 1227–1236. Residual defect in the new funded implementation.**

The final termination guard is substantially improved.

A declared final date, matching last primary bar, matching actual session end and observed historical flatness are all required.

`NewBotDay()` still calls `TrySettleFundedDay()` without requiring evidence that the preceding session reached its actual end.

Consider this sequence.

1. Day five has accumulated $2,600 under the fixed-one preset.
2. Its available primary history stops at noon, despite a 16:00 session end.
3. The data contains a bar from the following trading date.
4. `NewBotDay()` runs.
5. The position and reservation are flat.
6. `TrySettleFundedDay()` authorizes the $500 payout.

This bypasses the protection against incomplete final-session data. It also applies to a truncated intermediate session.

Additionally, `FundedEndDate` is used to authorize final settlement, but it never prevents historical processing of a later trading date.

That distinction matters for a calendar-date range that includes some subsequent evening bars.

**Patch**

Record session-end evidence independently of whether the current bar is the last available primary bar.

```csharp
private bool fundedAtSessionEnd;
```

After updating the session iterator:

```csharp
if (BacktestChain && Funded)
{
    fundedAtSessionEnd =
        sessionEnd.Date == date &&
        ToChicago(Time[0]) == sessionEnd;

    fundedLastBar = fundedAtSessionEnd &&
        CurrentBar == BarsArray[0].Count - 1 &&
        date == requestedFundedEnd;

    ObserveFundedCompletion();
}
```

Before settling or advancing a funded account day:

```csharp
if (BacktestChain && Funded)
{
    if (requestedFundedEnd != DateTime.MinValue &&
        date > requestedFundedEnd)
        FailFundedRun("Data beyond declared funded end");

    if (botDate >= ChainStart.Date &&
        !fundedAtSessionEnd)
        FailFundedRun("Incomplete preceding funded session");

    if (!TrySettleFundedDay())
        FailFundedRun("Unsettled funded Analyzer day");
}
```

Place this in the existing prior-day block and reset `fundedAtSessionEnd` when moving to the new date.

Use the session iterator's actual shortened-session end. Do not hard-code 16:00.

This is deliberately strict for qualification runs. It will identify incomplete sessions requiring historical-data investigation.

### 6.3 HIGH — A final position update can arrive after the last completion observation

**Lines 498–502, 856 and 942. New completion logic.**

The implementation refreshes completion after order and execution callbacks.

There is no `OnPositionUpdate()` override.

If the final closing execution clears the strategy's internal ledger while `Position` still reports the preceding exposure, `ObserveFundedCompletion()` remains false. A subsequent flat position notification has no completion handler.

The supplied `src_ref/OpenVORB.cs`, lines 407–417, explicitly distinguishes execution processing from the subsequent position update.

The installed historical callback ordering still needs verification. This is a credible false-negative final-payout case.

**Patch**

```csharp
protected override void OnPositionUpdate(
    Position position, double averagePrice,
    int quantity, MarketPosition marketPosition)
{
    if (BacktestChain && Funded &&
        State == State.Historical && fundedLastBar)
    {
        ObserveFundedCompletion();
    }
}
```

Retain the historical-state requirement. A position becoming flat solely during teardown must not establish completion.

### 6.4 Historical partial-fill qualification

There is an inherited limitation in `BacktestExecution()` at lines 1158–1173.

The handler treats `exitQty >= filledQty` as completed and resets both counters. It also clears `pen`.

If four of ten entries fill, those four exit and six remain fillable, this historical handler can discard the outstanding reservation. The funded rollover check subsequently sees zero quantities.

The Standard historical fill engine may never generate this sequence on the baseline. I would preserve the verified evaluation handler and explicitly reject unsupported funded historical sequences.

For example:

```csharp
if (BacktestChain && Funded &&
    State == State.Historical && o != null &&
    o.Name != entryName && pos != 0)
{
    if (quantity > filledQty - exitQty ||
        (pen && exitQty + quantity == filledQty))
        FailFundedRun("Ambiguous historical partial fill");
}
```

This belongs before `BacktestExecution()`.

### 6.5 Independent funded reference results

I reran `funded.py` using the actual local MNQ data with the v9 preset values. I compared the resulting trades and payouts against the archived Python reference files.

I also independently replayed sizing, daily caps, account replacement, floor and payout arithmetic over those trade paths.

| V9 preset | Reference trades | Payouts | Reference comparison | Independent arithmetic |
|---|---:|---:|---|---|
| 0 | 3,109 | 31 | Exact | Match |
| 1 | 3,109 | 31 | Exact against the identical preset 0 | Match |
| 5 | 1,972 | 38 | Exact | Match |
| 10 | 3,163 | 45 | Exact | Match |

These results establish the reference behavior of the selected economics. They do not establish NinjaTrader v9 fill-engine parity.

The five-day fixture also reproduced the expected result.

| Day | Daily modeled profit | Accumulated profit before payout |
|---|---:|---:|
| 1 | $520 | $520 |
| 2 | $520 | $1,040 |
| 3 | $520 | $1,560 |
| 4 | $520 | $2,080 |
| 5 | $520 | $2,600 |

The reference pays **$500**, leaving **$2,100**.

The room boundary tests also reproduced successfully.

| Closing room | Python next-day result | V9 live intended result |
|---|---|---|
| $400.00 | Continue | Continue |
| $399.50 | Replace | STUCK |
| $0.00 | Replace | FAILED |

### 6.6 HIGH — Funded preset 10 disagrees with the selection evidence

This is an important finding that was unavailable in the review folder alone.

`funded.py` still has an empty `VERSIONS` dictionary. The parent project, however, contains:

- `../funded_select.py`
- `../funded_select.log`
- `../funded_versions.json`
- `../funded_select_all.json`

I inspected the top-ranked selection for each threshold and located the exact C# preset-10 configuration among all 9,216 tested settings.

| Selection threshold | Top-ranked configuration | V9 |
|---|---|---|
| 0% | Fixed one, $600 profit cap, $1 loss cap, no reserve | Match |
| 1% | Same as 0% | Match |
| 5% | 10% sizing, $600 cap, $1 loss cap, $1,000 reserve | Match |
| 10% | Same as the selected 5% configuration | **Mismatch** |

V9 lines 532–538 implement version 10 with a $300 daily profit cap, disabled daily loss cap and $2,000 reserve.

The exact setting is at zero-based index 8771 in `funded_select_all.json`.

Its recorded historical dead-account rates are:

| Selection period | Recorded rate |
|---|---:|
| A | **10.7554%** |
| B | 5.3455% |

The selection script requires the dead-account rate to be at or below the advertised limit **in both periods**. The implemented setting fails the 10% selection requirement in period A.

The archived `funded_chain_v10.csv` does agree with the implemented configuration. That establishes which economics generated the reference CSV. It does not resolve the disagreement with the selection criterion.

This appears inherited from the earlier funded implementation.

I would preserve the current configuration for reproducibility while resolving whether it was an intentional alternative selection. If the advertised preset represents the output of `funded_select.py`, version 10 should use the selected version-5 economics, followed by regeneration of the corresponding references.

The identical 0 and 1 settings now have supporting selection evidence.

### Funded verdict

**NOT QUALIFIED.**

The remaining requirements are:

1. Resolve the version-10 selection discrepancy.
2. Verify full-range and intermediate-session settlement.
3. Verify late historical position callbacks.
4. Run actual NT trade and payout comparisons for all supported presets.
5. Verify live daily-cap persistence through interrupted-trade reconciliation.
6. Establish the intended provider's commission, cash and execution-recovery behavior.

The current funded sizing and ordinary accounting arithmetic can be retained pending those checks.

---

## 7. All nineteen R83 drills

The following recommendations apply to **unmodified v9**.

| # | R83 drill | Verdict | Permitted scope and remaining restriction |
|---|---|---|---|
| 1 | Compile and reproduce evaluation baseline | **Proceed** | Compilation evidence accepted. Run v9 against the complete 3,853-row NT reference. |
| 2 | Mode barrier and normal startup | **Proceed** | Empty disposable Simulation account. Include the chain-mode log interaction and existing v3-state refusal. |
| 3 | Timer lifecycle | **Proceed** | Repeated enable/disable, no bars, dispatch exceptions, heartbeat completion and obsolete delegates. |
| 4 | Ownership and account lock | **Proceed** | Two instances and different expiries. Test restart with a retained lock and valid state. |
| 5 | State-file integrity | **Proceed** | Disposable records only. Include marked v8 conversion, backup, malformed records, missing state and rollback. |
| 6 | Pre-existing positions and orders | **Proceed** | Supervised simulation account with no scheduled strategy entries. Verify existing protection remains untouched. |
| 7 | Normal execution and stop states | **Proceed** | One supervised micro using scheduled drills and ordinary stop, target or timed closure. Full ordinary-signal/provider qualification remains outstanding. |
| 8 | Cash and commission | **Proceed** | Initial calibration with unknown fees. Use a harness for frozen, altered, delayed and contradictory postings. |
| 9 | Partial entries and cancellation order | **Harness only** | Include ten-contract sequences and the null-return, account-visible entry. |
| 10 | Partial exits and OCO | **Harness only** | Add conflicting IDs, disappearing observations, partial FPX allocation and sibling cancellation. |
| 11 | Deliberate protection removal | **Postpone** | A cancelled stop can leave a working target and indefinite liquidation veto. Resolve the conflicting-observation cases first. |
| 12 | Ignored orders and rejections | **Harness only** | Include a forgotten Filled snapshot, contradictory cancellation and entry rejection during retirement. |
| 13 | Entry and exit timeouts | **Harness only** | Verify the unbound working entry, delayed acknowledgement and entry interruption. |
| 14 | Connection interruption | **Proceed** | Flat-account interruption only. Pending-entry and protected-position interruption remain postponed. |
| 15 | Restart during unresolved trade | **Harness only** | Construct marked records and test disposition. Postpone real interruption of a working trade. |
| 16 | Balance boundaries and overnight recovery | **Harness only** | Run floor, replacement, commission amendments, zero-net, overnight and commit-race cases. |
| 17 | Timed exits, shortened sessions and rollover | **Proceed** | Clock and configuration tests plus supervised ordinary timed exit. Harness for missing bars, late platform closure and anomalous clocks. |
| 18 | Funded regression and restart | **Proceed** | Historical regression and disposable persisted-state tests. Funded qualification and exposed funded interruption remain blocked. |
| 19 | Full-settings endurance | **Postpone** | Require prior drill completion, actual regression and intended-provider evidence. |

### What the exposed one-micro rehearsal may do now

For the initial calibration, I would use the following settings on a separately verified, dedicated Simulation DEMO account with reconciled state.

| Setting | Value |
|---|---|
| Instrument | Active MNQ contract |
| Primary series | One-minute Last, instrument trading hours |
| History | 300 days |
| `BacktestChain` | `false` |
| `Funded` | `false` |
| `MaxMicros` | `1` |
| `TraceOrders` | `true` |
| `DrillAccount` | Exact independently verified DEMO account name |
| `DrillOnly` | `true` |
| `DrillTimes` | One chosen Chicago time initially |
| `DrillSide` | Explicit `1` or `-1` |
| `DrillStopTicks` | 40 |
| `DrillTargetTicks` | 80 |
| `DrillHoldMinutes` | 10 |
| `VerifiedRoundTurn` | `-1` |
| Platform session-close advance | 30 seconds |

Preserve the verified rehearsal baseline. The existing configuration script uses `AccountStartBalance=0`, `ProfitTarget=3000` and `MaxMicros=40`. It should not be reused unchanged for this drill.

At a qualifying scheduled primary-bar close, v9 may:

1. Reconcile the account and verify flatness.
2. Install the outstanding recovery marker.
3. Submit exactly one micro.
4. Establish the intended stop and target.
5. Observe their actual order states, prices, OCO identifiers and quantities.
6. Exit normally through the stop, target or holding deadline.
7. Record the executions, commissions, cash events and modeled result.
8. Enter HOLD for manual reconciliation because the fee setting is unknown.

A 40-tick stop and 80-tick target represent $20 and $40 gross respectively for one MNQ micro, before commission and execution slippage.

With unknown fees, a filled trade normally leaves the recovery marker outstanding. This is intentional. Restarting alone should not clear it. Do not schedule a series of calibration trades expecting automatic recycling.

The drill operator should retain independent access to the demo account's Orders, Executions and Positions and be prepared to reconcile manually if a bracket is missing or an exit remains unresolved.

For this initial rehearsal, I would observe normal execution only. I would not deliberately cancel protection, disconnect, terminate NinjaTrader with exposure, manufacture rejections or increase the quantity.

### Additional mandatory adversarial cases

| Test | Required outcome |
|---|---|
| Null FPX followed by an account Filled snapshot, disappearance and contradictory Cancelled callback | No replacement FPX |
| Two unproven stop IDs sharing one OCO | Preserve identity veto |
| Null entry return with an account-visible working entry | Verified cancellation or explicit actionable intervention alarm |
| Cancelled entry callback against Rejected account snapshot | No clean retirement |
| Reconnect with stale positions and an unchanged cash refresh | No automatic restoration of liquidation authority |
| Pending entry completes on the first reconnect audit | Interrupted-entry exit intention retained |
| Corrected commission on an existing execution ID | No automatic PASSED or marker clearance |
| Cash or connection event immediately before final replacement | No stale clean commit |
| Realtime chain refusal followed by first legitimate live startup | No false account-history refusal caused by the warning |
| Incomplete funded day followed by another trading date | No payout or silent settlement |
| Historical flat position notification follows the final execution | Exactly one eligible final payout |

---

## 8. Final assessment

V9 is a meaningful improvement over v8. I would retain its acknowledged FPX settlement, persistent entry reservations, independent protection supervision, conservative residual-lot treatment, pre-entry marker, Chicago cutoffs, accurate live execution dates, exact drill binding and `DrillOnly` behavior.

The verified historical evaluation trading logic and full-room sizing policy can remain unchanged.

**Required before exposed order-failure drills:**

1. Preserve contradictory and disappearing FPX/account observations.
2. Require proven order identity when resolving temporary and amended identifiers.
3. Resolve the account-visible entry cancellation gap and conflicting terminal entry states.
4. Establish trustworthy reconnect synchronization and preserve interrupted-entry exit intention.
5. Detect corrected commission evidence and verify the provider's final cash semantics.
6. Close the final recovery-marker commit race.
7. Correct the chain-warning startup interaction and verify session-close failure handling.
8. Complete the actual v9 NinjaTrader 3,853-trade regression.

Funded mode additionally requires the session-completion corrections, actual Analyzer comparisons and resolution of the preset-10 selection discrepancy.

**RESULT: READY FOR DRILLS AFTER FIXES**