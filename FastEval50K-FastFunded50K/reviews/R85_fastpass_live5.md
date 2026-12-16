# FastPass50K v8 — Fifth live-mode review

**V8 fixes the central execution-accounting defects in v7. I would proceed with regression, controlled startup tests and deterministic callback testing. I would still postpone the exposed order-failure drills. Funded mode remains unqualified.**

The most important remaining defects concern an exit incorrectly declared absent, an ambiguous OCO cancellation treated as permission to liquidate, an emergency exit dependent on another successful disk write, and cash confirmation that can accept an intermediate commission posting. The new drill-account restriction is also insufficient.

## Scope and verification

I worked read-only, offline, without starting other agents.

- Verified that `v7_to_v8.diff` matches the actual source files byte-for-byte.
- Compared the historical execution paths against both v7 and the installed v3.
- Checked the state writer's field names against the loader and constructed marked and cleared records in memory.
- Exercised simplified callback sequences and cash-confirmation calculations in memory.
- Ran the supplied Python reference functions on synthetic inputs, including an independent translation of the funded accounting calculations.

**There is a discrepancy in the compilation evidence.**

| Evidence | SHA-256 |
|---|---|
| `FastPass50K_v8.cs` in this folder | `847cc8c040a9d6d5422b0a656666f70140f70b0376bfdd8e8e1960e29fa87d71` |
| `compile_receipt.txt` | `1B10BD7E79F0C817667B90FA336EC438182AD85D1A3DCF96F523A910D17C35C7` |

The receipt reports zero errors and warnings. Its hash starts with the installed build identifier in `README.md`, line 50. The receipt's path is truncated. I also checked ordinary line-ending and encoding variations without finding a match.

I accept the reported successful installation-side compilation as useful evidence. The supplied receipt does not establish that this exact v8 source was compiled.

The original market data, comparison CSVs, temporary callback harness, NinjaTrader assemblies and a C# compiler are unavailable in the supplied workspace. I cannot independently reproduce the claimed 241 C# assertions or the actual 3,853-trade regression.

All unqualified C# line numbers below refer to **`FastPass50K_v8.cs`**. The patches are C# 7.3 integration changes. Where a patch needs provider-specific evidence, I identify that dependency explicitly.

---

# 1. Disposition of every R84 item

The last column refers to the evaluation order-failure drills. Funded-specific requirements are marked separately.

| R84 | Requirement | V8 disposition | Blocks drills? |
|---|---|---|---|
| 2.1 | Retain exit intention through entry cancellation and late fills | **Done for the original race.** Lines 948–984, 1940–1985 retain intention and wait for terminal entry reconciliation. An unfilled pending Strategy 6 reversal remains an edge case. | No for original race |
| 2.2 | Independently settle each FPX attempt | **Partly.** Acknowledged attempts reconcile correctly at 106–115 and 931–955. Lines 1724–1733 manufacture settlement for an unacknowledged attempt. | **Yes** |
| 2.3 | Verify signed strategy, account and ledger exposure | **Done.** Lines 1641–1663 and 1891–1894 compare all four views and reject unrelated exposure. | No |
| 2.4 | Supervise ignored, rejected and stuck exits | **Partly.** Separate monotonic clocks, refusal tracking and rejection recovery work. Absence inference, pending-exit protection supervision and restart recovery remain deficient. | **Yes** |
| 2.5 | Supervise unresolved entry cancellation and missing executions | **Done for the specified sequences.** Lines 721–725, 948–970 and 1942–1959 retain the reservation, alarm and suppress duplicate cancellation. | No |
| 2.6 | Validate executions and queue premature closes | **Done for the specified cases.** Lines 825–955 validate identity, action, price and quantity, deduplicate and queue. Session-close identity and mutable order identity still require adapter verification. | No for original cases |
| 3.1 | Normal OCO settlement and account-position lag | **Partly.** Ordinary short callback gaps settle correctly. An unresolved sibling cancellation can become an authored exit after fifteen seconds. Account-snapshot identity also needs hardening. | **Yes** |
| 3.2 | Intended stop prices, partial stops and excess coverage | **Partly.** Lines 1793–1862 fix the original three examples. Missing protection is suppressed during FPX, partial targets can remain active during a residual exit, and per-fill attribution is incomplete after a partial FPX. | **Yes** |
| 4.1 | Distinguish day start, restart and cash recovery | **Done for ordinary operation.** Lines 1543–1623 correctly separate these cases. Missing-history initialization and genuine overnight exposure need separate handling. | No for original cases |
| 4.2 | Preserve modeled and confirmed balances | **Done.** Lines 1372–1379, 1490–1514 and 1617–1623 preserve same-day modeled profit. | No |
| 4.3 | Confirm actual cash and separate firm pass from trading target | **Partly.** The $3,000 comparison is correct. The allowed cash interval cannot establish final commission settlement. | **Yes** |
| 4.4 | Apply override after automatic baseline discovery | **Done.** Lines 1592–1600 correctly resolve and validate the override. | No |
| 4.5 | Reject existing exposure and unresolved account orders | **Partly.** Lines 1271–1287 and 1665–1684 reject the specified cases, including Unknown. Connected status alone does not prove initial account synchronization. | Verify during 2, 3 and 6 |
| 4.6 | Durable interrupted-trade recovery | **Partly.** The intact v8 marker works on restart. Premature cash confirmation, assumed FPX absence, missing history and unresolved platform recovery can undermine it. | **Yes** |
| 5.1 | Watchdog lifecycle and dispatch failures | **Done for the original defects.** Lines 327–344 and 1990–2099 implement coalescing, run identity, guarded dispatch and heartbeat. Heartbeat success has a narrower meaning than successful supervision. | No |
| 5.2 | Reject malformed or dangerous state | **Partly.** The 17-key format is structurally sound. Legacy coexistence, lost state, semantic consistency and migration remain concerns. | **Yes** for recovery and migration |
| 5.3 | Actual-time entry cutoffs and bar-independent liquidation | **Partly.** Chicago wall-clock and deadline checks work. Late pending entries, session-close settings and replay remain unresolved. | **Yes** for drill 17 |
| 5.4 | Sufficient diagnostic evidence | **Partly.** Substantially improved. Subsequent critical failures can disappear behind the first HOLD, and some evidence is described too confidently. | Affected failure drills |
| 6 | Analyzer invariance and actual regression | **Partly.** Supported evaluation path appears equivalent. Both realtime callback guards are present. Actual regression and exact-build evidence remain outstanding. | **Yes**, regression gate |
| 7.1 | Verified final funded session settlement | **Partly.** Last-primary-bar and flatness guards are useful. Completion of the requested session is unestablished, and failed rollover settlement can discard a day's accounting. | Funded only |
| 7.2 | Funded daily-result persistence and execution dates | **Partly.** Ordinary restart, preset mismatch and delayed cancellation are handled. A trade crossing the day boundary with all closing executions on the later date can still be accepted. | Funded only |
| 7.3 | Actual floor and day-start-only $400 test | **Done for ordinary confirmed days.** Lines 1543–1568 reproduce the reference boundary. | Funded only |
| 7.4 | Preset validation, definitions and payout advice | **Partly.** Supported selections and $500 minimum implemented. The authoritative preset definitions remain unavailable. Evaluation unnecessarily validates the funded selection. | Funded only, except configuration regression |

---

# 2. Execution management

## 2.1 What now works

The separation between `exitWanted`, `pen` and `pex` is a substantial improvement.

### Four enter, six remain fillable

The applicable code is at lines 948–984 and 1940–1985.

| Event | Entry ledger | Closing ledger | Result |
|---|---:|---:|---|
| Four enter | 4 | 0 | Entry remains reserved |
| Scheduled exit | 4 | 0 | Records intention and asks for cancellation |
| Six more enter | 10 | 0 | Waits for terminal entry reconciliation |
| Entry reports terminal ten | 10 | 0 | Eligible to request ten after other checks |
| Alternatively, four close before the late six | 10 | 4 | Eligible to request remaining six after reconciliation |

The original v7 sequence requiring FPX for four while six remain fillable is prevented.

For the execution-weighted example in `SCENARIOS.md`, I obtain the following results.

| Quantity sequence | Weighted entry | Weighted exit | Modeled result |
|---|---:|---:|---:|
| Four plus six | 20,006 | 20,001 | **−$120** |
| Four and cancelled remainder | 20,000 | 19,995 | **−$48** |

`ApplyExecutions()` retains the prerequisite quantities. A synchronous cancellation can request another audit pass through `watchAgain`. The return from `EnterLong/EnterShort` cannot resurrect an already retired entry.

### Delayed FPX execution

For an acknowledged six-contract FPX, the following states work.

| Reported | Terminal | Executed | `Settled` |
|---:|---:|---:|---|
| 6 | 6 | 0 | False |
| 6 | 6 | 4 | False |
| 6 | 6 | 6 | True |
| 4 | 4, cancelled | 4 | True |

The last case correctly releases that particular attempt while retaining the overall exit intention for the remaining position.

These are genuine fixes.

## 2.2 BLOCKER — An ignored FPX can be replaced without evidence that it never existed

**Lines 114, 1724–1733, 1864–1925.**

This is the most important new execution defect.

When `ExitLong/ExitShort` returns null without a synchronous callback, v8 retains the attempt and starts a thirty-second refusal interval.

After thirty seconds, this branch runs:

```csharp
attempt.Absent = true;
attempt.TerminalQty = 0;
ApplyExecutions();
```

The new attempt starts with `Reported=0` and `Executed=0`. Consequently, `Settled` becomes true immediately. `ApplyExecutions()` releases `pex`.

### Failure sequence

1. The strategy owns six micros.
2. FPX1 returns null. No order is visible yet.
3. The account continues to report six micros.
4. The dispatcher stalls or the provider delays acknowledgement.
5. After thirty seconds, the next audit finds no matching order.
6. V8 declares FPX1 absent and permits FPX2.
7. FPX1 subsequently appears or executes.

The contradictory arrival is detected by `CloseFor()` at line 920, provided the original trade is still active. By then FPX2 may already have been submitted.

There is also no continuous observation requirement across those thirty seconds. The decisive check is one snapshot at or after the deadline.

`SCENARIOS.md` §2.4 describes this as *confirmed absence*. The source establishes absence from the observations available to the strategy. That distinction matters when deciding whether another market order is safe.

### Patch

Remove lines 1724–1733. Require an acknowledged terminal report for ordinary settlement.

```csharp
public bool Settled
{
    get
    {
        return Acknowledged &&
               TerminalQty >= 0 &&
               TerminalQty == Executed &&
               Reported == Executed;
    }
}
```

Keep the existing timeout alarm. Add an explicit unresolved-attempt decision.

```csharp
if (pex && attempt.Ignored && attempt.Order == null)
{
    ExitDecision("submission uncertain; awaiting "
               + "authoritative order reconciliation");
}
```

Keep `pex` and the recovery marker until the order is reconciled or a provider-supported reconciliation establishes that the submission was never accepted.

A verified local managed-order refusal can have a separate zero-fill settlement path. An elapsed stopwatch cannot establish that fact.

The existing thirty-second throttle should continue to apply to genuine cancellations and confirmed refusals.

## 2.3 HIGH — The refusal clock survives retirement of the trade

**Lines 811–815, 1518–1532, 1872–1876, 1905–1915.**

`retryAge` is restarted on an FPX cancellation or null return. It is reset when another FPX is submitted.

It is never reset when a trade retires or a new trade begins.

Consider this sequence.

1. A scheduled FPX is cancelled while a target closes the position.
2. The target and cash settle successfully.
3. A new signal enters within thirty seconds.
4. That new position needs an immediate authorized exit.

The previous trade's refusal clock can block its exit.

The same effect is possible when a null return follows a successful synchronous callback.

### Patch

At retirement, alongside the clock resets at line 1527:

```csharp
retryAge.Reset();
exitAlarmed = false;
```

Also initialize the new reservation explicitly.

```csharp
exitWanted = false;
exitReason = null;
attempt = null;
retryAge.Reset();
```

Apply these initializations only when starting a genuinely new reservation.

## 2.4 HIGH — A pending exit suspends protection supervision

**Lines 1744, 1772, 1948–1953, 1970–1978.**

`ClosingReady()` returns false whenever `pex` is true.

`LiveWatch()` responds by resetting both `protectionAge` and `cleanupAge` before returning.

Consequently, an outstanding FPX suppresses the protection audit entirely.

### Failure sequence

- A healthy scheduled FPX is submitted.
- The existing stop disappears.
- The FPX remains Submitted or Working.
- The position remains open.

The thirty-second FPX alarm still works. The fifteen-second missing-protection alarm cannot run.

This contradicts the independent supervision requested in R84 §2.4. It also affects R83 drill 11, which specifically exercises a missing stop while another exit is pending.

### Patch

Separate the ability to inspect protection from permission to submit another exit.

For example, add an observation-only mode to `ProtectionSafe()`.

```csharp
private bool ProtectionSafe(int remaining,
                            bool observeOnly = false)
```

Exclude the outstanding FPX itself from the stop/target allocation loop.

```csharp
if (c == attempt && pex)
    continue;
```

At the shortage deadline:

```csharp
Hold("confirmed stop shortage: " + lastCoverage);
WantExit("missing protection");
return !observeOnly;
```

After signed exposure and closing-order inspection, but before the current early return:

```csharp
if (pex && remaining > 0 && agree && connected &&
    !ownershipLost && !platformRecovery)
{
    ProtectionSafe(remaining, true);
    return;
}
```

In the integrated version, retain a separate condition for pending bracket executions and transitions. They should suspend an unsupported coverage conclusion while preserving an independent alarm for an exposed, unresolved exit.

No second FPX should be sent during this interval.

## 2.5 BLOCKER — An emergency exit requires another successful state-file write

**Lines 675–679, 1425–1430, 1866–1869, 1888–1889.**

The pre-entry marker is appropriately required before the strategy creates exposure.

V8 also requires another successful `SaveState()` before each FPX. It writes essentially the same outstanding marker.

### Failure sequence

1. The pre-entry marker is successfully flushed and installed.
2. Ten micros enter.
3. The disk fills, the state directory becomes inaccessible, or replacement fails.
4. Protection disappears.
5. The shortage reaches its fifteen-second deadline.
6. `TrySubmitExit()` calls `SaveState()`.
7. The write fails, setting `stateOk=false`.
8. This exit and all later authored exits are blocked.

The original durable recovery marker already established that the trade requires reconciliation.

The extra write introduces a new dependency precisely when the strategy is attempting to reduce exposure.

### Patch

Remember successful installation of the original outstanding marker.

```csharp
private bool markerInstalled;
```

At line 679:

```csharp
markerInstalled = false;
if (!SaveState()) return;
markerInstalled = true;
```

For supervised exits, replace the state-write eligibility condition with:

```csharp
if (!markerInstalled || !recoveryRequired ||
    pendingSignal != entryName ||
    instanceLock == null)
{
    ExitDecision("outstanding marker not established");
    return;
}
```

Remove the mandatory rewrite at line 1889. Preserve the final ownership, quantity, competing-order and session checks.

Clear `markerInstalled` only following a successful final commit.

A state-storage failure must continue to prevent new exposure and ordinary retirement. It should leave an already established, owned position eligible for a supervised risk-reducing exit.

## 2.6 HIGH — Two further exit-intention edge cases

### A. Strategy 6 can consume a reversal before its entry execution

**Lines 1062–1066.**

The reversal check uses `pos`, which remains zero until an entry execution arrives.

If a Strategy 6 entry is pending and an opposite signal arrives during an execution delay, `s6pos` is updated, the exit condition fails, and the pending entry can subsequently fill in the old direction.

The watchdog eventually cancels a stalled entry. It does not preserve that reversal intention.

Add a live-only check immediately after updating `s6pos`.

```csharp
if (!BacktestChain && entryActive && !tradeBooked &&
    pType == 1 && pSide == -s)
{
    RequestExit("Strategy 6 reversed during entry");
    return;
}
```

### B. A recovered connection permanently disables authored exits

**Lines 1866, 1892, 1930, 2042–2048.**

`disconnected` is set to true and never cleared. Restoring connectivity does not restore exit eligibility.

Keeping HOLD after disconnection is appropriate. The unresolved issue is that a position with confirmed ownership and restored connectivity can subsequently lose its stop and remain ineligible for authored recovery.

The callback also latches on any connection update without establishing whether it concerns the strategy's required connection.

Use separate latches for entry prohibition and unresolved provider synchronization. Clear only the latter after positive reconciliation.

```csharp
if (disconnected && connected &&
    ProviderResynchronized() &&
    ExposureAgrees() &&
    OrdersReconciled())
{
    disconnected = false;
    Note("exit supervision restored; HOLD retained");
}
```

The two reconciliation predicates require actual connection-specific implementations. Merely receiving `Connected` is insufficient.

---

# 3. Closing orders and OCO behavior

## 3.1 The ordinary target-fill race has substantially improved

**Lines 788–820, 931–955, 1688–1773, 1960–1968.**

For a known target, these cases work as intended.

- Target Filled arrives before its execution.
- Target execution arrives before its terminal order update.
- Stop cancellation arrives shortly before either target callback.
- The ledger becomes flat before `PositionAccount`.
- Cash arrives before the final execution callback.
- A new signal arrives during closing-order cleanup.

I exercised an in-memory, simplified one-contract model of the applicable conditions. Across 360 short permutations starting with a target report, target execution or sibling cancellation, all completed without a competing FPX.

That test assumes stable order identity, an already registered bracket and prompt delivery of the remaining observations. It does not establish adapter behavior.

The important improvement is that `entryActive` survives position closure. The trade is reserved through closing-order settlement and balance confirmation.

## 3.2 BLOCKER — A cancelled OCO sibling can still provoke a competing exit

**Lines 808–810, 1752–1757, 1853–1861, 1877–1881.**

Consider a long position with a known target and stop.

| Elapsed | Observation |
|---:|---|
| 0 s | The stop reports Cancelled because the target has filled |
| 1 s | The scheduled deadline arrives |
| 5 s | Target still appears Working, displayed position remains long |
| 10 s | Same observations |
| 15 s | Both the sibling grace and missing-protection interval have expired |
| 16 s | Target Filled report arrives |
| 17 s | Target execution arrives |

Assume the market has moved back below the target by the time of the audit.

At fifteen seconds, v8 can treat the position as unprotected and send an FPX. The target has already filled in this scenario.

I reproduced that decision in the simplified model. Delivering the target's Filled report before the deadline prevented it.

The dangerous distinction is between an independently cancelled stop and an OCO cancellation caused by an execution that is still in transit. Both can initially produce the same strategy observations.

### Patch

Represent unresolved sibling cancellation explicitly, preferably by OCO group and bracket identity.

```csharp
private bool siblingOutcomeUnknown;
```

For a protective cancellation with an unresolved sibling:

```csharp
siblingOutcomeUnknown = true;
siblingAge.Restart();
```

Before submitting FPX:

```csharp
if (siblingOutcomeUnknown)
{
    if (Expired(siblingAge, SettleSeconds))
        Hold("OCO cancellation outcome unresolved");

    ExitDecision("awaiting sibling reconciliation");
    return;
}
```

Clear the condition following a reconciled sibling execution, confirmed replacement, or authoritative evidence that the sibling remains unfilled and the cancellation was independent.

For deliberate stop-removal drills, distinguish a confirmed independent cancellation from an unidentified OCO cancellation. This requires a real adapter observation or controlled harness evidence.

Increasing the grace interval alone leaves the same race at a later time.

## 3.3 HIGH — Closing-order identity can become stranded

**Lines 905–928, 1690–1722, 1734–1751.**

The code uses the order reference or the current nonempty `OrderId` as identity.

`ClosingReady()` also calls `CloseFor()` on account snapshots. This can create a closing record before the strategy receives its own order callback.

Suppose an account snapshot exposes an OCO child under a temporary identifier. The strategy subsequently receives a different order object carrying a different identifier for the same child.

V8 can create two `CloseState` records. One remains unacknowledged indefinitely, even if the actual target and stop have settled successfully.

That produces a false HOLD and an outstanding marker after an otherwise ordinary target fill.

Whether the selected connection exhibits these object and identifier transitions remains unverified. The code has no reconciliation for them.

There is a second weakness in the settled branch. It checks that the snapshot is terminal and has the same filled quantity, without requiring agreement about which terminal state occurred.

### Patch

Keep callback identity and account-observation identity separate. Use an established NT order identity where available and retain proven identifier aliases when an acknowledged order is amended.

At minimum, strengthen the settled comparison.

```csharp
if (c.Settled)
{
    if (o == null ||
        o.OrderState != c.State ||
        !Terminal(o.OrderState) ||
        o.Filled != c.Executed)
    {
        wait = c.Name + " terminal snapshot differs";
    }
    continue;
}
```

Do not create a second permanent reservation from an ambiguous account observation. Preserve the observation as a veto until identity is resolved.

Do not merge distinct protective orders merely because they share a name and entry signal. `PerEntryExecution` legitimately creates multiple such orders.

## 3.4 HIGH — Partial FPX settlement loses per-fill protection attribution

**Lines 871–875, 1793–1844.**

The original price-validation examples work.

- A forty-tick stop on a long at 20,000 requires 19,990.
- A stop at 18,000 fails qualification.
- A partially executed stop blocks another liquidation.
- Ten closing stops against six remaining contracts are dangerous.

There is an additional case after an authored partial exit.

`ProtectionSafe()` reconstructs available lots by subtracting realized stop and target quantities. It does not subtract quantities realized through FPX.

For example:

| Original lot | Quantity | Required stop |
|---|---:|---:|
| Entry at 20,000 | 4 | 19,990 |
| Entry at 20,010 | 6 | 20,000 |

An FPX closes four and is cancelled. Six remain.

The allocation array still contains both original lots. A set of six stops can pass using four quantities from the original lower-priced lot, even if the surviving six belong entirely to the higher-priced lot.

The aggregate `covered == remaining` test cannot establish the correct surviving risk distance.

Additionally, lines 1755–1756 permit a partially filled target to remain an active closing operation during a residual FPX decision. The broad claim in `CHANGES.md` that partial closing orders are blocked needs qualification.

### Patch

Retain the bracket or lot allocation of authored closing fills. If that allocation is unavailable, prevent automatic residual liquidation until the reduced bracket is positively reconciled.

```csharp
if (f.Close.Name.StartsWith("FPX",
                            StringComparison.Ordinal))
{
    if (!AllocateConfirmedClosedLots(available, f))
    {
        Hold("partial FPX lot allocation unresolved");
        return false;
    }
}
```

`AllocateConfirmedClosedLots` must use observed entry/closing associations or verified provider allocation behavior.

For partially filled targets, require explicit confirmation that the unfilled remainder is safely resting and the corresponding OCO protection has been resized. Until then, classify it as a closing transition.

---

# 4. Cash, account status and restart recovery

## 4.1 BLOCKER — The permitted cash interval can confirm an intermediate balance

**Lines 685–689, 1434–1444, 1461–1470, 1496–1520.**

The current implementation accepts a newer USD CashValue event that agrees with `Account.Get()` and lies within:

```text
pre-trade cash + gross − modeled cost
through
pre-trade cash + gross
```

For ten micros with `CostPerMicro=2`, that interval is $20 wide.

This accommodates a zero-commission simulation account and a paid account charging approximately $1 per round turn.

It cannot establish whether the observed value is final.

### A. False PASSED

Suppose ten micros earn 600 ticks.

| Item | Amount |
|---|---:|
| Starting cash | $50,000 |
| Gross profit | $3,000 |
| Modeled profit | $2,980 |
| Allowed cash interval | $52,980–$53,000 |
| Intermediate gross cash update | **$53,000** |
| Final cash after $10 commission | **$52,990** |

If the gross update arrives first, both the event and cached account read can agree at $53,000.

V8 immediately sets PASSED, persists it, clears the outstanding marker and retires the trade.

The later commission adjustment does not undo the saved terminal decision.

A similar example works even if entry-side commission has already posted. A 601-tick gain produces $3,005 gross. Deducting the first $5 gives exactly $53,000 cash. Final settlement gives $52,995.

### B. An entry-side commission event can confirm an entire round trip

One micro gains two ticks.

| Item | Amount |
|---|---:|
| Gross | $1.00 |
| Allowed cash interval | $49,999–$50,001 |
| Cash after entry-side commission | $49,999.50 |
| Final cash after $1 round turn | $50,000 |

The entry-side cash event is newer than `preSequence`. It is inside the allowed interval.

If the cached cash still reflects that event when the position closes, v8 can accept it without any closing cash update.

This directly contradicts the freshness assurance in `SCENARIOS.md` §4.3.

### C. A genuine zero-net trade can produce no cash event

A connection might publish no changed CashValue following a round trip whose final net movement is zero.

V8 will retain the reservation and eventually HOLD. That is a conservative failure, but potentially common enough to interrupt the rehearsal.

### What works in the supplied examples

The following arithmetic is correct when the observed cash is genuinely final.

| Ten-micro move | Model | Actual at $1 round turn | Correct decision |
|---|---:|---:|---|
| −396 ticks | −$2,000 | −$1,990 | $10 above floor |
| +404 ticks | $2,000 | $2,010 | Continue, preserve both balances |
| +604 ticks | $3,000 | $3,010 | PASSED |
| +607 ticks | $3,015 | $3,025 | PASSED |

The $3,000 firm-pass constant at line 70 and its use at line 1547 are correct. The paid $3,025 setting remains in the target-distance calculation.

### Patch

Keep the $2 modeled cost for sizing. Establish actual commission separately.

```csharp
private double verifiedRoundTurn = double.NaN;
private double expectedNetCash;
private bool finalCashEvidence;
```

At booking:

```csharp
expectedNetCash = double.NaN;

if (Finite(verifiedRoundTurn) &&
    verifiedRoundTurn >= 0)
{
    expectedNetCash = preCash + gross
                    - filledQty * verifiedRoundTurn;
}
```

For a filled trade, replace the interval acceptance with:

```csharp
if (!Finite(expectedNetCash) ||
    !finalCashEvidence ||
    sequence <= preSequence ||
    !ValidCash(update) ||
    Math.Abs(update - cash) > 0.005 ||
    Math.Abs(cash - expectedNetCash) > 0.005)
    return;
```

`finalCashEvidence` must represent a verified final balance observation associated with this completed transaction. It cannot simply mean that any account update occurred after entry submission.

For the initial demo calibration:

- Capture execution prices, quantities, commissions and every cash update.
- Determine whether the Simulation connection charges zero commission and how it publishes gross, commission and final balance.
- Test a zero-net round turn.
- Accept an early cash event only when its relationship to the completed closing executions has been established.
- Keep unknown-commission observations in a supervised calibration state, with ordinary re-entry disabled.

A period of unchanged cash is useful corroboration. It cannot independently prove that a commission posting will never arrive.

## 4.2 Same-day restart and day-start arithmetic are now correct

**Lines 1543–1624.**

These R84 examples check out.

| Case | V8 result |
|---|---|
| Same-day restart with $800 of confirmed room | No new REPLACE decision |
| Same-day recovery of previously unavailable cash | Preserves modeled profit |
| Following day with $800 room | REPLACE |
| Funded intraday room $399.50 | No new STUCK decision |
| Funded next-day room $399.50 | STUCK |
| Funded next-day room $400 | Eligible |
| Funded room $0.50 above floor | Above the actual failure boundary |
| Automatic $50,000 baseline with $49,800 override | $200 room |

I also ran the supplied `twin.py` calculation with the synthetic 404-tick gain and a second night entry.

With a yardstick of 500 and target of $3,025, the second entry has:

- **20 micros**
- **396 stop ticks**
- **107 target ticks**

The modeled $2,000 survives the ordinary same-day restart. Provided the prior closing cash was genuinely confirmed at $52,010, the next day's floor becomes $50,010.

The sizing policy can remain unchanged.

## 4.3 HIGH — The recovery marker works on an intact restart, but can be cleared during unresolved recovery

**Lines 1271–1287, 1496–1533, 1724–1733, 1927–1968.**

I specifically checked whether startup accidentally clears the marker.

It does not.

With a valid format-8 record containing `recoveryRequired=1`, `StartLive()` loads the signal and date, latches HOLD, and returns before reconciliation. A flat account cannot override that result.

The write-before-entry sequence and atomic final replacement are also correctly ordered.

There are nevertheless three ways that a marker can disappear prematurely.

1. The cash-confirmation defect in §4.1.
2. The assumed-absent FPX in §2.2.
3. `ConfirmTrade()` can run during platform recovery or following disconnection without an explicit recovery-completion condition.

The third case exists because the booking branch at line 1963 precedes the platform-recovery exclusion at line 1970. `ConfirmTrade()` checks current connectivity and flatness but does not check `platformRecovery` or the sticky `disconnected` flag.

An entry rejected under `StopCancelClose`, for example, can be booked as a terminal zero-fill cancellation with unchanged cash and immediately clear the marker while platform recovery is still being processed.

### Patch

Make the final commit eligibility explicit.

```csharp
if (platformRecovery || disconnected ||
    ownershipLost || pen || pex ||
    pending.Count != 0 ||
    !entryActive || !recoveryRequired ||
    pendingSignal != entryName)
    return;

foreach (CloseState c in closes)
    if (!c.Settled) return;
```

Perform these checks after fixing the artificial absent-attempt settlement.

A platform recovery that has been independently reconciled can clear its recovery latch through a separate verified path.

Preserve the marker whenever actual intervening execution history remains uncertain.

## 4.4 HIGH — Missing state can silently become a fresh account

**Lines 1341–1360, 1592–1605.**

With `AccountStartBalance=0`, the first positive cash reading becomes `startBalance`.

The subsequent test for a used account evaluates `real = cash - startBalance`, which must be zero in that case.

Therefore, if the state file disappears from an already-used demo account, v8 can silently establish a new baseline, initialize a new floor and discard all evidence of the previously completed or interrupted transactions.

The existing rehearsal uses precisely this automatic-baseline configuration.

A missing file and an intentionally new account require distinct handling when prior use is known.

### Patch

Use a durable initialization record or another independent, account-bound indication that previous state existed.

```csharp
catch (FileNotFoundException)
{
    if (PreviouslyInitialized(Account.Name))
    {
        Hold("existing account state is missing");
        return false;
    }

    return true;
}
```

`PreviouslyInitialized` must survive removal or replacement of the main state file. The mere existence of a lock file is insufficient because a failed initial startup can also leave one.

For an explicitly fresh rehearsal, establish a new account record deliberately. A known used account needs its prior baseline, floor and transaction history reconciled.

## 4.5 HIGH — State format is internally consistent, but rollback can destroy recovery evidence

**V8 lines 1341–1433. V3 lines 639–672 and 718–722. V7 lines 1129–1177.**

I checked the field count specifically.

The writer emits exactly **17 distinct keys**. The reader accesses exactly those same 17 keys.

The following two representations are internally consistent.

| Field | Outstanding trade | Cleared trade |
|---|---|---|
| `recoveryRequired` | `1` | `0` |
| `pendingSignal` | Live entry identity | Empty |
| `pendingDate` | Saved trading date | Empty |

The loader rejects duplicate keys, missing required fields, malformed values, nonfinite numbers, mismatched account names, invalid dates and incompatible modes.

There is no off-by-one field-count defect.

### The compatibility problem

The installed v3 reads `floor`, `lastEod`, `status` and `start`, ignoring unfamiliar keys. Its startup then saves those four fields back to the same file.

V7 likewise accepts a record with the core fields and ignores the new recovery flag.

Consequently, rolling back to either earlier strategy while a v8 marker exists can remove recovery evidence and permit operation under the older rules.

The reverse direction is safer. V8 rejects an older record without `format`.

However, the current suggestion at line 1359 to rename an older state file and start fresh is dangerous for a used account.

### Patch

Use a backward-visible refusal status while an outstanding marker exists.

```csharp
string persistedStatus = marked
    ? "RECOVERY"
    : status;
```

Write `persistedStatus` into the existing status field. Update v8's loader to require consistency between `RECOVERY` and the recovery flag.

```csharp
if (recoveryRequired)
{
    if (status != "RECOVERY")
        throw new FormatException(
            "missing recovery status");

    status = "";
}
else if (status == "RECOVERY")
{
    throw new FormatException(
        "recovery status without marker");
}
```

Handle existing marked format-8 records explicitly during the transition, or introduce a new format version.

The installed v3 would then see a nonempty status and refuse normal trading. V7 would reject the unfamiliar status.

Also change the legacy-record message.

```csharp
Hold("older state format; preserve the file and "
   + "reconcile account history before migration");
```

I would migrate the current DEMO state only after verifying its original baseline, floor, transaction history and absence of outstanding orders.

---

# 5. Remaining operational and drill-entry defects

## 5.1 BLOCKER — Demo-only entries are authorized by an account-name prefix

**Lines 594–625, 656–660, 668–720.**

The eligibility test is:

```csharp
Account.Name.StartsWith("DEMO", StringComparison.Ordinal)
||
Account.Name.StartsWith("Sim", StringComparison.Ordinal)
```

This does not establish simulation status.

A non-demo account with a matching name would be accepted. The check does not verify the account's simulation classification, the connection providing it, or its identity against an independently verified rehearsal account.

The supplied configuration script is more restrictive. It requires exactly one account matching `DEMO` plus digits and verifies its display name. Even that naming convention alone cannot prove simulation status.

### What the drill implementation gets right

- The defaults disable drills.
- The primary historical path cannot invoke `TryDrill()`.
- `TradingAllowed()` requires realtime for live entries.
- The chain-mode branch cannot reach drill sizing.
- A drill uses exactly one micro.
- It passes through normal live reservation, recovery and protection handling.
- Alternation changes after an actual entry fill.
- The execution callback recalculates the drill deadline.

The Analyzer isolation is convincing at source level.

### What remains wrong

The demo classification must fail closed. The final submission method should independently enforce it.

Also, configuring drill times does **not** disable ordinary strategy entries. This is correctly disclosed in `CHANGES.md`.

A secondary-series Strategy 6 signal can consume the available reservation before a selected drill. Unrelated regular signals remain capable of entering at other times.

### Patch

Bind drill permission to a positively verified simulation account and connection.

```csharp
private Account verifiedDrillAccount;

private bool DrillAllowed()
{
    return !BacktestChain &&
           State == State.Realtime &&
           verifiedDrillAccount != null &&
           object.ReferenceEquals(
               Account, verifiedDrillAccount) &&
           Connected();
}
```

Populate `verifiedDrillAccount` only after checking authoritative simulation classification and the intended connection on the installed NT build. Leave it null whenever that check is unavailable or inconclusive.

Do not populate it using the current prefix test.

Use `DrillAllowed()` during configuration, `TryDrill()`, `LiveReady()` and immediately before submission.

```csharp
if (type == 4 && !DrillAllowed())
{
    Hold("drill submission requires verified simulation");
    return;
}
```

Repeat the final check before the managed entry call at line 720.

For a dedicated, scheduled failure-drill run, I would also provide an explicit live-only switch that suppresses ordinary signals.

```csharp
if (!BacktestChain && DrillOnly && type != 4)
    return;
```

Keep that switch false by default.

The authoritative account-classification API must be confirmed against the installed assemblies. I would not guess a NinjaTrader member name in a safety gate.

## 5.2 HIGH — The session-close handoff assumes a particular platform configuration

**Lines 229–242, 633–654, 705–708, 1297–1314, 1882–1887.**

The new wall-clock cutoff and deadline calculations are generally correct.

The noon early-close example now rejects an entry at 11:30 or later. The future timestamp tolerance is two seconds. A watchdog can initiate an exit without a new primary bar.

However, `TrySubmitExit()` withholds FPX during the platform liquidation window without verifying that session-close liquidation is actually enabled.

The strategy sets good defaults. `Validate()` does not enforce those settings.

If session close is disabled, or its configured advance overlaps the authored early-close deadline, the strategy can withhold its exit and rely on a platform action that will not occur as expected.

### Patch

For the advertised rehearsal configuration:

```csharp
if (!IsExitOnSessionCloseStrategy ||
    ExitOnSessionCloseSeconds <= 0 ||
    ExitOnSessionCloseSeconds >= 60)
{
    Hold("requires platform session close "
       + "inside the final minute");
}
```

Also validate the expected `Calculate`, start behavior, error handling and market-data configuration before enabling live trading.

A related issue is that `EntryWindow()` governs submission time. A pending entry can still fill after its permitted entry cutoff.

Store the applicable entry cutoff and supervise the outstanding remainder.

```csharp
if (pen && entryTerminalFilled < 0 &&
    ChicagoNow() >= liveEntryCutoff)
{
    RequestEntryCancellation();
}
```

A late fill remains possible during cancellation. Establish an explicit policy for such fills and preserve the existing ledger.

The replay-clock requirement from R84 remains open. `ChicagoNow()` unconditionally uses the real UTC clock. The current code cannot reproduce historical Chicago deadlines through ordinary recorded-time playback.

## 5.3 HIGH — A trade crossing a trading-date boundary can manufacture prior-day confirmation

**Lines 348–355, 1473–1491, 1557–1569.**

V8 correctly dates a trade by its closing execution when the terminal entry cancellation arrives later.

It also correctly refuses a trade whose closing executions span multiple trading dates.

There is one remaining case.

1. An entry occurs on Monday.
2. The strategy holds the position across the trading-date boundary.
3. Every closing execution occurs on Tuesday.

`totals.Count` equals one. The closing date is later than `pendingTradingDate`, which the current validation permits.

Line 1489 then calls:

```csharp
BeginDay(date, confirmedProfit);
```

That uses the previously confirmed profit as the intervening closing balance, even though the strategy carried exposure across the boundary.

The missing intervening account history has not been established.

### Patch

For this strategy's intended no-carry policy:

```csharp
if (totals.Count != 1 ||
    realized[0].Date != pendingTradingDate)
{
    LoseOwnership("overnight exposure requires "
                + "daily account reconciliation");
    return;
}
```

Remove the automatic `BeginDay()` call for this case.

Keep the valid delayed-cancellation case. A Monday close followed by Tuesday's cancellation callback still belongs to Monday.

There is also a minute-level discrepancy in the trading-date calculation. `Clock()` uses `clock > 1020`, while `LatestTradingDate()` uses `now.Hour >= 17`.

An actual execution timestamp between 17:00:00 and 17:00:59 can consequently be assigned to the preceding trading date. Use a separate live execution-date helper with the actual session boundary. Preserve the historical bar clock unchanged.

## 5.4 MEDIUM — Later safety failures can disappear behind the original HOLD

**Lines 2006–2025, 2074–2099, 2111–2127.**

The new first-reason publication is good. The original HOLD reason should remain stable.

However, `LatchFromWorker()` immediately returns once held. Several subsequent failure paths call `Hold()` without a separate `Note()`.

An account held because of a null exit can later experience cash timeout, a closing-order discrepancy or another recovery failure without recording the new reason.

Additionally, `SafeWatch()` catches its own exception. The timer callback can then write a fresh heartbeat despite an unsuccessful audit.

### Patch

Preserve the original reason while logging distinct subsequent faults.

```csharp
private string lastAdditionalFault;

private void Hold(string reason)
{
    if (held)
    {
        Change(ref lastAdditionalFault,
               "additional safety fault: " + reason);
        FlushHold();
        return;
    }

    LatchFromWorker(reason);
    FlushHold();
}
```

Keep worker-thread publication separate from dispatcher logging.

Track successful audit time separately from timer-dispatch time.

The existing heartbeat is useful evidence of dispatcher activity. It should not be interpreted as proof that exposure and protection were successfully checked.

---

# 6. Analyzer invariance and funded qualification

## 6.1 Evaluation regression against the installed v3

**I found no material historical evaluation trading-path change for the supported baseline configuration.**

| Component | Comparison |
|---|---|
| Double stochastic implementation | Identical to v3 |
| Clock and trading-date calculation | Identical |
| Strategy 6 calculations | Identical, with equivalent chain exit branch |
| VORB and VBreak2 signal calculations | Identical |
| Yardstick | Equivalent |
| Evaluation sizing, stop and target arithmetic | Equivalent |
| Managed entry signal names and quantities | Equivalent |
| Historical entry average | `o.AverageFillPrice`, as in v3 |
| Historical exit classification | Equivalent to v3 |
| Historical FPX signal | Literal `"FPX"` retained |
| Historical accounting, floor and account replacement | Equivalent |
| Trade CSV header and formatting | Equivalent |
| V7 versus v8 `BacktestExecution()` | Identical |
| Drill parsing, sizing and execution | Unreachable during historical chain processing |
| Live state, heartbeat and account subscription | Excluded from historical chain mode |

The existing eighteen v7 NinjaScript property signatures are preserved. The five drill properties are added afterward.

### One reachable configuration regression

**Lines 281–283.**

V8 validates `FundedVersion` even when `Funded=false`.

For example, an evaluation template containing `FundedVersion=2` could run in v7 and now throws during `DataLoaded`.

`ANALYZER.md` acknowledges this behavior. R84's proposed validation was conditional on funded mode.

### Patch

```csharp
if (Funded &&
    FundedVersion != 0 &&
    FundedVersion != 1 &&
    FundedVersion != 5 &&
    FundedVersion != 10)
{
    throw new ArgumentException(
        "Unsupported funded preset.");
}
```

The default evaluation value of ten remains valid with either implementation.

The state loader at line 1364 also unnecessarily requires the funded preset to match on an evaluation account. I would condition that comparison on `Funded` as well.

### Other reachable changes

The realtime chain callback guards at lines 743 and 828 are correct for their intended purpose.

The chain-mode warning can create a log directory on reaching realtime with configured drill times. Ordinary historical evaluation processing does not reach that branch.

The funded completion flag at lines 399–400 is short-circuited when `Funded=false`.

The original **3,853-trade result remains a required external regression** with:

- MNQ one-minute instrument trading hours.
- Original May 2019 through 8 December 2026 history.
- `BacktestChain=true`.
- `Funded=false`.
- `ProfitTarget=3000`.
- `ChainStart=2019-11-25`.

Require equality of every CSV field against the installed-v3 reference, including account numbers, exit reasons, floor and yardstick.

I would also repeat with deliberately populated, extreme drill settings to establish that the resulting historical CSV remains identical.

## 6.2 HIGH — Funded final-session completion is still inferred from the last available primary bar

**Lines 334, 375–379, 399–400, 406–437, 447–454.**

The new condition is:

```csharp
CurrentBar == BarsArray[0].Count - 1
```

together with flatness and no pending reservations.

This is a meaningful improvement. It prevents many ordinary interrupted runs from settling.

It does not prove that the requested historical session completed successfully.

### Counterexample

The requested final trading date has historical data ending at noon because the available history is incomplete. The account is flat at noon and has earned enough to qualify for a payout.

The last available primary bar satisfies the test.

Termination can therefore settle an incomplete trading day.

Conversely, if the final bar initiates a closing operation which settles after the completion flag is evaluated, v8 can omit a legitimate final payout. The installed build's actual last-bar and callback ordering must be observed.

### A separate rollover defect

`SettleFundedDay()` returns without settlement if an outstanding position or reservation exists.

`NewBotDay()` nevertheless continues, advances `botDate`, resets `dayPnl` and can create another funded account.

The previous day's accounting can be silently discarded.

The historical flat-reset branch at lines 375–378 can also remove evidence of an unexplained position discrepancy before settlement.

### Patch

Make funded settlement report failure explicitly.

```csharp
private bool TrySettleFundedDay()
{
    if (!alive || fundedSettledDate == botDate)
        return true;

    if (botDate == DateTime.MinValue ||
        pos != 0 || pen || pex)
        return false;

    if (State == State.Historical &&
        Position.MarketPosition != MarketPosition.Flat)
        return false;

    FundedDayEnd();
    fundedSettledDate = botDate;
    return true;
}
```

At funded rollover, before changing the date or resetting its results:

```csharp
if (BacktestChain && Funded && alive &&
    botDate != DateTime.MinValue &&
    !TrySettleFundedDay())
{
    throw new InvalidOperationException(
        "Unsettled funded Analyzer day");
}
```

For funded processing, treat unexplained historical flat resets as a failed regression requiring investigation.

For the final settlement, additionally require independently established completion of the requested trading date and its actual session end, including shortened sessions. A verified Analyzer completion indication or a validated requested-range/session contract is needed.

The statement in `ANALYZER.md` that an unfinished funded day cannot generate a settlement is stronger than the source supports.

## 6.3 Funded arithmetic

I extracted the supplied `funded.py` `chain` function for in-memory execution and compared it against an independent translation of the v8 accounting decisions.

I used 2,400 synthetic trading dates per selection, including overlapping signals, varying stop distances, daily caps, losses, replacement boundaries and multiple payout cycles.

| FundedVersion | Trades compared | Payouts compared | Result |
|---|---:|---:|---|
| 0 | 4,300 | 109 | Match |
| 1 | 4,300 | 109 | Match |
| 5 | 2,680 | 111 | Match |
| 10 | 3,570 | 164 | Match |
| **Total** | **14,850** | **493** | **Match** |

These results cover the accounting arithmetic using the selected C# preset values and supplied synthetic trade paths. They do not exercise NinjaTrader's fill engine or final-bar lifecycle.

The separate five-day example also reproduces:

| Day | Daily result | Accumulated profit before payout |
|---|---:|---:|
| 1 | $520 | $520 |
| 2 | $520 | $1,040 |
| 3 | $520 | $1,560 |
| 4 | $520 | $2,080 |
| 5 | $520 | $2,600 |

The reference pays **$500** and leaves **$2,100**.

I independently reproduced the next-day replacement boundary.

| Room | Python next day | V8 live confirmed new day |
|---:|---|---|
| $400.00 | Same account | Trading permitted |
| $399.50 | New account | STUCK |
| $0.00 | New account | FAILED |

The implemented funded presets remain:

| Version | Size | Profit cap | Loss cap | Reserve |
|---|---|---:|---:|---:|
| 0 and 1 | One micro | $600 | $1 | $0 |
| 5 | 10% of room, minimum one | $600 | $1 | $1,000 |
| 10 | 10% of room, minimum one | $300 | Disabled | $2,000 |

`funded.py`, lines 209–210, still contains an empty `VERSIONS` dictionary. The corresponding selection results are unavailable.

Versions zero and one remain arithmetically identical. Their advertised separate statistical qualifications cannot be established from this material.

### Funded verdict

**Not qualified.**

Outstanding requirements include:

- Verified completion of the requested final Analyzer session.
- No silent loss of a funded day on failed settlement.
- Actual NT trade and payout log comparison for each supported preset.
- Verified preset-selection definitions.
- Correct treatment of genuine overnight exposure.
- Commission and balance reconciliation on the intended provider.
- Verification of live daily-cap persistence through interruption and recovery.

The live payout message now correctly requires at least $500 available above the buffer and reserve. It remains advisory and requires independent verification of the payout cycle and best-day condition.

---

# 7. R83's nineteen demo drills

The supplied rehearsal script selects the Simulation connection's DEMO account, with multi-provider mode off. Its automatic baseline and $3,000 target differ from the intended paid settings.

For every exposed rehearsal, explicitly verify the account, `Funded=false`, `BacktestChain=false`, `TraceOrders=true` and the intended quantity limit. Begin with one micro.

The following is my authorization recommendation for **unmodified v8**.

| # | R83 drill | Recommendation now |
|---|---|---|
| 1 | Compile and reproduce baseline | **Proceed.** Resolve the receipt hash discrepancy and run the actual 3,853-trade comparison. |
| 2 | Mode barrier and normal startup | **Proceed** on an empty disposable simulation account. Include populated drill settings in historical mode. |
| 3 | Timer lifecycle without exposure | **Proceed.** Check heartbeat, dispatch failure, repeated enable/disable and initial synchronization. |
| 4 | Ownership and lock handling | **Proceed.** Test a second instance, a different expiry and an existing lock after restart. |
| 5 | State-file integrity | **Proceed with disposable state.** Add missing-state, rollback and marked-record cases. Preserve the original rehearsal state. |
| 6 | Pre-existing positions and orders | **Proceed under controlled simulation supervision.** Prefer deterministic tests first. Check Unknown and an exposure on the previous contract. |
| 7 | Normal executions and stop states | **Postpone ordinary exposed operation** until the drill-account gate, exit and cash corrections. Then begin with one micro. |
| 8 | Cash and commission | **Proceed with synthetic tests.** A dedicated, verified-demo calibration trade is appropriate after the submission and exit safety fixes, with automatic re-entry disabled. |
| 9 | Partial entries and cancellation ordering | **Proceed in a callback harness.** The original ledger examples should pass. Postpone exposed failure injection. |
| 10 | Partial exits and OCO | **Harness only.** Add delayed sibling outcomes, partial FPX allocation and account/callback identity changes. |
| 11 | Deliberately remove protection | **Postpone exposed drill.** Resolve competing liquidation, pending-FPX monitoring and disk-write dependency. |
| 12 | Ignored orders and rejections | **Harness only.** In particular, deliver FPX1 after the thirty-second absence decision. |
| 13 | Entry and exit timeouts | **Harness only.** Test a missing stop during a pending exit and a late FPX acknowledgement. |
| 14 | Connection interruption | **Proceed with flat-account cases.** Postpone pending-entry and open-position interruption until recovery supervision is corrected. |
| 15 | Restart during unresolved trade | **Proceed with preconstructed marked records.** Postpone genuine interrupted-trade tests until marker retirement and balance evidence are corrected. |
| 16 | Balance boundaries and overnight recovery | **Proceed with synthetic cases.** Include intermediate commission postings, day-start boundaries and a missing state file. |
| 17 | Timed exits, shortened sessions and rollover | **Proceed with controlled clock and configuration tests.** Postpone exposed rollover and historical-time playback qualification. |
| 18 | Funded regression and restart | **Proceed with arithmetic and Analyzer tests.** Funded live qualification remains blocked. |
| 19 | Full-settings endurance | **Postpone.** Require the preceding smaller tests and provider-specific evidence first. |

The existing Simulation connection cannot establish actual Rithmic or Tradovate commission timing, native stop persistence, order identity transitions or recovery behavior.

## Additional mandatory adversarial cases

I would add the following to the implementer's temporary harness before running the corresponding exposed drills.

| Test | Required outcome |
|---|---|
| Null FPX, thirty-second silence, original FPX appears at second 31 | No competing authored exit |
| Stop cancellation at deadline, target report delayed sixteen seconds | No competing liquidation |
| FPX working, entire stop removed | Independent protection alarm, no second FPX |
| First trade's FPX cancelled, second trade needs an immediate exit | Previous refusal clock cannot suppress the new trade |
| State directory becomes unwritable after successful entry | Existing owned exposure remains eligible for supervised exit |
| Gross cash reaches $53,000, commission posts later | No premature PASSED |
| Entry commission alone falls within the predicted final cash interval | No premature retirement |
| Genuine zero-net round trip | Explicit reconciliation outcome |
| Restart with valid outstanding marker and flat account | HOLD, file unchanged |
| Older strategy reads an outstanding v8 state | Cannot resume ordinary trading |
| Non-demo account with a matching drill prefix | No drill submission |
| Funded historical period ends with incomplete final-session data | No final payout |
| Funded rollover occurs with unsettled exposure | Explicit failed run, no silent daily reset |

---

# 8. Final assessment

V8 has corrected much of the difficult execution bookkeeping. Its ordinary partial-entry arithmetic, acknowledged FPX settlement, signed exposure checks, same-day balance preservation, override handling and standard state-file parsing are credible improvements.

I would retain those changes and the existing full-room evaluation sizing policy.

**Required before the exposed order-failure drills:**

1. Positively establish simulation-account eligibility and enforce it at the final drill submission.
2. Remove time-based artificial settlement of an unacknowledged FPX.
3. Resolve ambiguous OCO sibling cancellation before authorizing another liquidation.
4. Restore independent protection supervision during pending FPX and reconcile residual per-fill protection.
5. Remove the additional successful state-write dependency from emergency exits.
6. Reset refusal clocks between trades and handle pending Strategy 6 reversals.
7. Establish commission-aware final cash confirmation and prevent premature recovery-marker clearance.
8. Harden missing-state, legacy-state, disconnection and platform-recovery handling.
9. Validate the session-close handoff, pending-entry cutoffs and the remaining failure evidence.
10. Bind the compilation receipt to the exact source and complete the actual 3,853-trade regression.

Funded qualification additionally requires the final-session, rollover, overnight-accounting and preset verification described in section 6.

**RESULT: READY FOR DRILLS AFTER FIXES**