# FastPass50K v6 — Third live-mode review

**I would make several corrections before beginning the order-failure drills. I would not enable v6 on a paid evaluation account.**

V6 improves substantially on v4. The most important improvements are removal of the automatic startup liquidation, independent watchdog scheduling, retention of the actual order references, and protection of state files that fail parsing.

The most serious remaining problems are premature release of a partially filled entry, unsafe emergency-exit coordination, incorrect day-start decisions following restart, and insufficient evidence that a position is protected.

I accept the deliberate full-room evaluation sizing. None of the findings below depends on adding a risk reserve to that policy.

## Scope and verification

I reviewed the supplied files offline and read-only, without starting other agents.

- I confirmed that `v4_to_v6.diff` matches the actual source files byte-for-byte.
- I compared the historical evaluation paths against v3 and v4.
- I exercised selected execution sequences and balance transitions using in-memory models.
- I executed the supplied Python `chain` function on synthetic inputs and compared it with a separate translation of the relevant C# accounting and sizing logic.
- I checked 19,974 valid funded stop and target calculations against the Python implementation.

There is no NinjaTrader installation, C# compiler, original market dataset or reference trade CSV in this folder. Consequently, I cannot certify compilation against NT 8.1.9.1, reproduce the 3,853 trades, or establish the actual behavior of the three connection types.

All unqualified C# line numbers below refer to `FastPass50K_v6.cs`. The patches use C# 7.3 syntax. They are targeted integration patches. Where a correction requires coordinated changes across callbacks, I identify the additional state and integration requirements explicitly.

---

# 1. Disposition of R82 findings A–N

| R82 | Finding | v6 verdict | Remaining issue | Blocks paid evaluation? |
|---|---|---|---|---|
| A | HOLD can submit the entry that caused it | **Resolved** | Lines 437 and 471 stop the original synchronous failure. Concurrent connection loss remains under F and M. | No, for the original defect |
| B | Rejected state file can overwrite itself | **Resolved** | `stateOk` prevents saving after `LoadState()` fails. Some invalid records still pass validation, and baseline mismatch can overwrite an otherwise valid record. See L. | No, for the original defect |
| C | Incorrect day-start floor and terminal decisions | **Partly** | The original false FAILED example is fixed. Startup still skips day-start retirement. An internal estimate can finalize the floor while cash is unavailable. | **Yes** |
| D | Startup removes protection before confirming liquidation | **Partly** | The destructive recovery was removed. Startup misses outstanding orders and positions on other contracts. | **Yes** |
| E | Stop coverage is unreliable | **Partly** | Timer improves detection. Coverage can include unrelated orders, incorrect stops and excess quantity. Partial-stop fills and ordinary OCO transitions can generate false emergencies. | **Yes** |
| F | Callback ordering and concurrent order tracking | **Partly** | The mutable dictionary is gone. Submission callbacks can overwrite the new tracking state. Account and strategy snapshots remain inconsistent during transitions. | **Yes** |
| G | Partial cancellation releases the entry prematurely | **Partly** | Cancellation before executions is handled in the ordinary asynchronous case. An exit before the remaining entry becomes terminal still destroys the reservation. | **Yes** |
| H | Timeout leaves outstanding entries or duplicates exits | **Partly** | The entry timeout requests cancellation. Pending, ignored and emergency exits remain inadequately coordinated. | **Yes** |
| I | Balance history cannot reliably authorize another trade | **Not resolved** | `xi` still establishes terminal outcomes, `lastBal` is modeled, cash freshness is unverified, and the $3,000 firm cutoff is absent. | **Yes** |
| J | Data delay and early-close handling | **Not resolved** | The relevant checks are unchanged. Playback time, future signals and actual early-close deadlines remain problematic. | **Yes**, unless operationally excluded and verified |
| K | Startup validation can happen too late | **Partly** | Validation now precedes the first live signal. Quantity mode, calculation mode and several other assumptions remain unchecked. | **Yes**, until verified or enforced |
| L | File failures, baseline changes and ownership | **Partly** | Unique temporary files, exclusive lock and broader exception handling are improvements. A mismatched starting balance is still saved, and zero-baseline startup can poison the state file. | **Yes** |
| M | Connection loss defeats live safeguards | **Partly** | HOLD is latched on reported disconnection. There is no startup connectivity snapshot, complete recovery reconciliation or durable outstanding-trade marker. | **Yes** |
| N | Display contradicts HOLD and logs lack evidence | **Partly** | Chart HOLD is corrected. Startup can still report `status trading, HOLD`, and the log cannot establish the order lifecycle or confirmed protection. | **Yes** for operational evidence. Cosmetic wording can wait. |

The distinction in A and B matters. The author fixed both original failure paths. Related defects elsewhere should not obscure that accomplishment.

---

# 2. New defects and remaining safety defects

## 2.1 BLOCKER — Submission can erase an order update that has already occurred

**New in v6. Lines 462–477, 488–502, 515–525.**

The assignment at line 475 is too late.

```csharp
Order placed = side > 0
    ? EnterLong(0, pN, entryName)
    : EnterShort(0, pN, entryName);

entryOrder = placed;
entrySubmitTime = DateTime.Now;
entryTerminalFilled = -1;
emergencySent = false;
exitOrder = null;
```

NinjaTrader can deliver order callbacks during submission. The code assumes all relevant callbacks follow the return from `EnterLong` or `EnterShort`.

Consider the following sequence.

1. Request ten micros.
2. `OnOrderUpdate` reports `Cancelled`, cumulative filled quantity four.
3. The handler sets `entryTerminalFilled = 4`.
4. The submission method returns.
5. Line 475 resets `entryTerminalFilled` to −1.
6. The execution for four arrives.

The execution handler now believes it still needs ten. `pen` remains true, but the order is already terminal, so the entry timeout will never address it.

I reproduced this outcome in an in-memory translation of the relevant state changes. Five other permutations of the three events worked.

A second problem is that the previous trade's terminal quantity remains visible during submission of the next trade.

### Patch

Initialize the live state **before** calling any submission method.

```csharp
if (!BacktestChain)
{
    entryOrder = null;
    exitOrder = null;
    entryTerminalFilled = -1;
    emergencySent = false;
    entrySubmitTime = DateTime.Now;
    entryAge.Restart();
    entryCancelRequested = false;
}

Order placed = side > 0
    ? EnterLong(0, pN, entryName)
    : EnterShort(0, pN, entryName);

if (!BacktestChain && entryOrder == null)
{
    entryOrder = placed;

    if (placed == null && pen)
        Hold("entry submission returned no order; reconcile");
}
```

Add the following to the live order callback.

```csharp
if (!BacktestChain && order.Name == entryName)
{
    entryOrder = order;

    if (orderState == OrderState.Filled ||
        orderState == OrderState.Cancelled ||
        orderState == OrderState.Rejected)
    {
        entryTerminalFilled = filled;
        pen = filledQty != filled;

        if (filled > 0)
            pN = filled;
    }
}
```

The execution reconciliation in the next finding is also required. Do not overwrite an already processed terminal result or resurrect a completed order through the submission return value.

Apply the same initialization ordering to exit submissions.

---

## 2.2 BLOCKER — Closing the filled portion of an entry loses the outstanding remainder

**Inherited, aggravated by the new order-reference cleanup. Lines 283–287, 488–502, 513–552, 963–968.**

This remains the most serious execution-accounting defect.

Consider a ten-micro long entry.

| Event | Actual exposure | v6 tracking |
|---|---:|---|
| Four fill | Long 4 | `filledQty=4`, `pen=true` |
| The four hit their stop | Flat, six entry contracts can still fill | Trade declared closed |
| Line 551 resets counters | Flat | `pen=false`, `filledQty=0` |
| Line 552 clears `entryOrder` | Original remainder still outstanding | Watchdog has lost the order |
| Remaining six fill | Long 6 | Potentially incorrect entry price and reservation |

`LiveReady()` can prevent a new entry if the original order remains visible in the account collection. That does not restore the lost trade ledger or the watchdog's ability to manage the remainder.

There is also a measurable P&L error.

I modeled these executions using the current accounting logic.

| Execution | Quantity | Price |
|---|---:|---:|
| Entry | 4 | 20,000 |
| Exit | 4 | 19,995 |
| Late entry | 6 | 20,010 |
| Exit | 6 | 20,005 |

The correct modeled loss is **$120**.

If the late entry's cumulative order average is 20,006, v6 records **$72** of losses. It effectively uses the earlier four contracts' prices twice.

### Patch

Use execution values for the live entry average, and retain the reservation until the entry is terminal.

```csharp
private double entryValue;
private bool entryCancelRequested;
private readonly HashSet<string> seenExecutions =
    new HashSet<string>();
```

Reset `entryValue` before live submission. For live entry executions use:

```csharp
entryValue += price * quantity;
filledQty += quantity;
epx = entryValue / filledQty;

pen = entryTerminalFilled < 0 ||
      filledQty != entryTerminalFilled;
```

Before the trade-completion block at line 535:

```csharp
if (!BacktestChain)
{
    if (exitQty > filledQty)
    {
        Hold("exit executions exceed entry executions");
        return;
    }

    if (exitQty == filledQty &&
        entryTerminalFilled < 0)
    {
        pen = true;
        RequestEntryCancellation();
        return;
    }

    if (entryTerminalFilled < 0 ||
        filledQty != entryTerminalFilled ||
        exitQty != filledQty)
        return;
}
```

The cancellation helper should operate exclusively on the tracked entry.

```csharp
private void RequestEntryCancellation()
{
    if (entryCancelRequested || entryOrder == null)
        return;

    OrderState s = entryOrder.OrderState;

    if (s == OrderState.Unknown)
    {
        Hold("entry order state unknown");
        return;
    }

    if (Terminal(s) ||
        s == OrderState.CancelPending ||
        s == OrderState.CancelSubmitted)
        return;

    entryCancelRequested = true;

    try { CancelOrder(entryOrder); }
    catch (Exception ex)
    {
        Hold("entry cancellation failed " + ex.Message);
    }
}
```

Move the completed-trade accounting into a common routine invoked by both order and execution callbacks. Otherwise, cancellation of the final remainder after the protective exit can leave the completed trade waiting forever.

Handle zero-fill cancellation separately.

Keep the historical execution accounting unchanged.

### The unexplained flat reset must also go

Lines 283–287 can erase a live execution ledger merely because the strategy position becomes flat before the expected callback.

Retain that branch for the Analyzer. In live mode, preserve the ledger and schedule reconciliation.

```csharp
if (pos != 0 && !pen &&
    Position.MarketPosition == MarketPosition.Flat)
{
    if (BacktestChain)
    {
        pos = 0;
        n = 0;
        pex = false;
        filledQty = exitQty = 0;
        exitValue = 0;
    }
    else
    {
        reconciliationPending = true;
    }
}
```

Block subsequent entries while reconciliation is pending. Allow a bounded callback-settling interval before declaring a permanent mismatch.

Finally, deduplicate execution IDs, reject unmatched execution directions, and retain a separate recognized path for NinjaTrader's session-close execution with an empty `FromEntrySignal`.

The existing `NOTES.md` observation establishes the empty entry signal. It does not establish that every unrelated execution is a legitimate exit.

---

## 2.3 BLOCKER — `EmergencyExit()` can submit an incorrect or competing market exit

**New in v6. Lines 480–486, 506–507, 970–1002.**

Using NinjaTrader's strategy `Position` in `EmergencyExit()` is an improvement over trusting the bot's counters alone.

The remaining problem is that three distinct quantities can disagree.

1. The bot's `filledQty - exitQty`.
2. NinjaTrader's strategy `Position.Quantity`.
3. The account's `PositionAccount.Quantity`.

### Failure scenarios

**A. An order is already attempting to close the position.**

The normal slot exit has submitted an FPX market order. Its cancellation of the protective bracket becomes visible before the FPX execution.

The watchdog sees insufficient stops and calls `EmergencyExit()` without checking the existing exit order.

A second FPX request is now possible.

Managed-order rules may suppress the second request. That behavior requires verification and should not be the only protection against an over-close.

**B. The account is already flat.**

The strategy believes it holds six micros, but a broker liquidation or manual intervention has made the account flat.

The watchdog checks account exposure only when the strategy itself is flat. It can therefore attempt another sell order from a stale strategy position.

**C. The emergency request returns null.**

`EmergencyExit()` sets `pex=true` and `emergencySent=true`. If `ExitLong` returns null, coverage checking is disabled and the retry condition cannot run.

The position can remain unprotected indefinitely.

**D. The bot's counters are wrong.**

`ExitPosition()` still uses:

```csharp
Math.Max(1, filledQty - exitQty)
```

A nonpositive quantity is evidence of inconsistent accounting. Manufacturing a quantity of one can introduce another incorrect exit.

**E. The promised 30-second retry limit is bypassed.**

Line 507 clears `pex` immediately following a cancelled or rejected FPX order. The next eligible bar can submit another exit before the timer's 30-second condition applies.

### Patch

Use one coordinated live exit routine for scheduled exits, missing protection and retries.

```csharp
private bool exitRequested;
private bool platformRecovery;
private readonly System.Diagnostics.Stopwatch exitAge =
    new System.Diagnostics.Stopwatch();

private void RequestLiveExit(string reason)
{
    if (BacktestChain || State != State.Realtime ||
        !liveStarted || platformRecovery)
        return;

    if (exitRequested)
        return;

    if (exitOrder != null &&
        !Terminal(exitOrder.OrderState))
        return;

    MarketPosition side = Position.MarketPosition;
    int q = Position.Quantity;

    if (side == MarketPosition.Flat)
        return;

    if (q <= 0 ||
        PositionAccount.MarketPosition != side ||
        PositionAccount.Quantity != q)
    {
        Hold("strategy/account exposure mismatch; check immediately");
        return;
    }

    if (string.IsNullOrEmpty(entryName))
    {
        Hold("cannot establish ownership of open position");
        return;
    }

    exitRequested = true;
    pex = true;
    exitAge.Restart();

    Note("exit requested " + reason + " quantity " + q);

    Order submitted = side == MarketPosition.Long
        ? ExitLong(0, q, "FPX", entryName)
        : ExitShort(0, q, "FPX", entryName);

    if (exitOrder == null)
        exitOrder = submitted;

    if (exitOrder == null && exitRequested)
        Hold("exit submission returned no order; check immediately");
}
```

Before invoking this routine, establish that this is the strategy's own exposure, that the captured account snapshot has settled, and that no other closing operation is underway.

When the strategy and account agree on six confirmed owned contracts but the local counters say four, use the confirmed six for emergency liquidation. Latch HOLD and reconcile the accounting separately.

When ownership or the account position is uncertain, preserve the author's no-automatic-intervention policy.

Additional changes are essential.

- Remove the immediate live `pex=false` retry at line 507.
- Clear `exitRequested` only after confirmed completion or a reconciled terminal cancellation.
- Continue auditing protection while an exit is pending.
- A null or unresolved exit must generate an actionable failure and remain under supervision.
- Do not send a competing authored exit while `StopCancelClose` is performing platform recovery.

This finding blocks the missing-stop drill until corrected.

---

## 2.4 BLOCKER — Stop coverage can pass with the wrong protection

**New implementation, residual R82 E. Lines 969–983.**

The present test counts every `Working` or `Accepted` order on the instrument named `"Stop loss"`.

It does not establish:

- Which entry owns the stop.
- Whether its action closes the current position.
- Whether it is a stop-market order.
- Whether its price is valid.
- Whether its remaining quantity is excessive.
- Whether another position's stop is being counted.

A ten-contract position with a stale twenty-contract stop passes the test. So does a position with an acknowledged stop on the wrong side or at an incorrect price.

### Accepted versus Working

| Environment | Assessment |
|---|---|
| Supplied Simulation connection | `Accepted` can be a legitimate state for a protective stop. Its behavior must be observed on this particular DEMO connection. The configuration explicitly says it is not local Sim101. |
| Tradovate/CQG | Do not require every valid stop to reach `Working` without testing the selected adapter. Establish whether an `Accepted` stop is native, acknowledged and retained during disconnection. |
| Rithmic | Establish the actual stop lifecycle independently, including partial executions and callback ordering. Do not inherit conclusions from Simulation or CQG. |

I would **not** change the implementation to require `Working` exclusively. That could close healthy positions unnecessarily.

Conversely, the local source files do not establish that every `Accepted` order represents effective broker protection. The provider-specific meaning is a drill result.

### Patch

Qualify each protective order.

```csharp
private bool acceptedStopVerified;

private int ProtectiveQuantity(Order o)
{
    if (o == null ||
        o.Instrument != Instrument ||
        o.Name != "Stop loss" ||
        o.FromEntrySignal != entryName ||
        o.OrderType != OrderType.StopMarket)
        return 0;

    if (Position.MarketPosition == MarketPosition.Long &&
        o.OrderAction != OrderAction.Sell)
        return 0;

    if (Position.MarketPosition == MarketPosition.Short &&
        o.OrderAction != OrderAction.BuyToCover)
        return 0;

    OrderState s = o.OrderState;

    if (s != OrderState.Working &&
        s != OrderState.PartFilled &&
        !(s == OrderState.Accepted &&
          acceptedStopVerified))
        return 0;

    if (!Finite(o.StopPrice) || o.StopPrice <= 0)
        return 0;

    return Math.Max(0, o.Quantity - o.Filled);
}
```

Also match the order against the current trade's protective-order registrations and validate its price against the relevant entry execution and `pSt`.

`StopTargetHandling.PerEntryExecution` means individually correct stops can have different prices. Comparing every stop against a single rounded aggregate entry price would introduce false alarms.

A `PartFilled` stop needs explicit tracking of the remaining closing quantity. A stop actively executing its remainder must not provoke a competing emergency order.

Require exact effective coverage.

```csharp
if (covered != Position.Quantity)
    protectionMismatch = true;
```

An excess is a different recovery problem from a shortage. In particular, do not blindly submit another market exit against an oversized working closing order.

---

## 2.5 HIGH — The 20-second protection check can be both too early and too late

**New in v6. Lines 73, 523, 530, 969–983.**

The interval is measured from the last execution, which is the wrong event for several cases.

### Too early

A position has been open for ten minutes. Its target fills, the sibling stop is cancelled, and the relevant execution or position update has yet to reach the strategy.

The timer runs during that transition.

The previous execution was ten minutes ago, so the condition at line 970 is immediately true. A routine OCO transition can result in an emergency market exit.

### Too late

A ten-contract entry receives partial fills at 0, 19 and 38 seconds. The first execution has never acquired effective protection.

Each new execution resets `lastExecTime`. The first unprotected exposure can persist for nearly a minute before detection.

### Ordinary healthy behavior

With valid coverage, neither twenty seconds nor sixty seconds should inherently produce a HOLD. A valid `Accepted` stop currently passes the coverage test.

The dangerous false alarms come from the observed order states and their timing.

### Patch

Measure the duration of the actual discrepancy using a monotonic clock.

```csharp
private readonly System.Diagnostics.Stopwatch protectionGap =
    new System.Diagnostics.Stopwatch();

private bool ProtectionExpired(int open, int covered)
{
    if (open == 0 || covered == open)
    {
        protectionGap.Reset();
        return false;
    }

    if (!protectionGap.IsRunning)
        protectionGap.Start();

    return protectionGap.Elapsed.TotalSeconds >= 20;
}
```

Start or update this audit after order, execution and position updates, and retain the timer as an independent fallback.

```csharp
if (ProtectionExpired(openQuantity, covered))
{
    Hold("persistent protective quantity mismatch");
    RequestEntryCancellation();
    RequestLiveExit("missing confirmed protection");
}
```

The last two operations require the ownership and competing-exit checks described above.

Keep auditing until flatness and order cleanup are confirmed. Remove `emergencySent` as a permanent suppression of further protection audits.

I would retain twenty seconds as an initial rehearsal setting, then determine the appropriate limit from observed acknowledgement times and actual exposure. A five-second poll adds scheduling latency.

---

## 2.6 HIGH — The 60-second entry timeout needs terminal reconciliation

**New in v6. Lines 475–476, 920–930, 963–968.**

These are market entries. A genuine unresolved market entry after sixty seconds deserves investigation. I do not consider sixty seconds inherently too aggressive for ordinary MNQ operation.

There are four implementation problems.

1. The age starts after submission returns.
2. `DateTime.Now` can move with system-clock adjustments.
3. `Unknown` is classified as terminal, preventing timeout recovery.
4. Cancellation can be requested repeatedly, including while cancellation is already pending.

An entry can also receive a terminal update without receiving all its expected executions. The timer currently considers that order finished.

### Patch

Separate safely reconciled terminal states from uncertain states.

```csharp
private static bool Terminal(OrderState s)
{
    return s == OrderState.Filled ||
           s == OrderState.Cancelled ||
           s == OrderState.Rejected;
}

private readonly System.Diagnostics.Stopwatch entryAge =
    new System.Diagnostics.Stopwatch();
```

In the watchdog:

```csharp
if (entryOrder != null &&
    entryOrder.OrderState == OrderState.Unknown)
{
    Hold("entry order status unknown; reconcile");
}
else if (pen && entryAge.IsRunning &&
         entryAge.Elapsed.TotalSeconds >= 60)
{
    Hold("entry unresolved after 60 seconds");

    if (entryOrder != null &&
        !Terminal(entryOrder.OrderState))
        RequestEntryCancellation();
}
```

Log the timeout once. Keep `pen` reserved until the terminal filled quantity and the execution ledger agree.

Add an independent unresolved-exit alarm.

```csharp
if (exitRequested && exitAge.IsRunning &&
    exitAge.Elapsed.TotalSeconds >= 30)
{
    Hold("exit remains unresolved; check exposure immediately");
}
```

Elapsed time alone must never authorize a second market exit.

---

## 2.7 HIGH — Timer disposal and event dispatch need a lifecycle guard

**New in v6. Lines 240–253, 780, 950–960.**

The architecture is reasonable. I would retain `System.Threading.Timer` and `TriggerCustomEvent`.

The callback already has two useful checks, one in `WatchTick` and another in `LiveWatch`.

There is nevertheless a lifecycle race.

- `Timer.Dispose()` prevents further ordinary scheduling but does not guarantee that an already queued callback has completed.
- A worker can observe `Realtime` immediately before termination.
- A custom event may already have been queued when the lock is released.
- `liveStarted` is never cleared.
- Repeated timer callbacks can queue work during a stalled strategy dispatcher.
- The empty catch at line 953 hides scheduling failures.
- The outer catch cannot reliably handle an exception thrown later inside the dispatched delegate.

I cannot establish from the supplied files that NinjaTrader will execute an already queued event after termination. The second state check mitigates that case. The source nevertheless lacks a reliable cancellation mechanism for an obsolete run.

### Patch

Give each live run an identity, invalidate it before releasing resources, and permit only one outstanding timer event.

```csharp
private sealed class WatchRun
{
    public int Queued;
}

private volatile WatchRun activeRun;
```

On successful live initialization:

```csharp
WatchRun r = new WatchRun();
activeRun = r;
liveStarted = true;

watchTimer = new System.Threading.Timer(
    WatchTick, r, 5000, 5000);
```

Replace `WatchTick` with:

```csharp
private void WatchTick(object state)
{
    WatchRun r = state as WatchRun;

    if (r == null || activeRun != r)
        return;

    if (System.Threading.Interlocked.Exchange(
            ref r.Queued, 1) != 0)
        return;

    try
    {
        TriggerCustomEvent(o =>
        {
            try
            {
                if (activeRun == r &&
                    liveStarted &&
                    State == State.Realtime)
                    LiveWatch();
            }
            catch (Exception ex)
            {
                if (activeRun == r)
                    Hold("watchdog failed " + ex.Message);
            }
            finally
            {
                System.Threading.Interlocked.Exchange(
                    ref r.Queued, 0);
            }
        }, null);
    }
    catch (Exception ex)
    {
        System.Threading.Interlocked.Exchange(ref r.Queued, 0);

        if (activeRun == r)
            LatchFromWorker("watchdog dispatch failed " +
                            ex.Message);
    }
}
```

At the beginning of termination:

```csharp
activeRun = null;
liveStarted = false;
validated = false;

System.Threading.Timer timer =
    System.Threading.Interlocked.Exchange(
        ref watchTimer, null);

if (timer != null)
    timer.Dispose();
```

Release the account lease after invalidating the running instance. Guard order submissions and state writes with the same active-run condition.

`LatchFromWorker` is defined in the next finding.

Do not synchronously wait on the strategy dispatcher for queued custom events to drain. That can introduce a shutdown deadlock.

One important limitation remains. A timer cannot guarantee timely intervention when the entire NinjaTrader process or strategy dispatcher has stopped responding. The native protective order is still essential.

---

## 2.8 HIGH — `volatile held` is useful but does not serialize the hold operation

**New in v6. Lines 69–71, 437, 471–475, 914–918, 1004–1009.**

The declaration `private volatile bool held` is appropriate for visibility across callback contexts.

Writing `holdReason` before setting `held=true` is also preferable to v4's ordering.

The complete operation is still vulnerable to concurrent callbacks.

```csharp
if (!held)
{
    holdReason = reason;
    held = true;
}
```

Two callbacks can both observe false, overwrite the reason and call `Note()` concurrently.

`Note()` performs both `Print()` and synchronous file I/O. The connection callback should avoid that work.

There is also a narrow interval between the last HOLD check and `EnterLong` at lines 471–472. A disconnect in that interval can leave an order in flight.

### Patch

Synchronize the first hold reason and defer logging to the strategy context.

```csharp
private readonly object liveGate = new object();

private readonly System.Collections.Concurrent.ConcurrentQueue<string>
    pendingReasons =
        new System.Collections.Concurrent.ConcurrentQueue<string>();

private void LatchFromWorker(string reason)
{
    lock (liveGate)
    {
        if (!held)
        {
            holdReason = reason;
            held = true;
        }

        pendingReasons.Enqueue(reason);
    }
}

private void DrainHoldReasons()
{
    string reason;

    while (pendingReasons.TryDequeue(out reason))
        Note("HOLD: " + reason +
             " (restart required)");
}
```

Use the same latch for all live HOLD writers.

```csharp
private void Hold(string reason)
{
    LatchFromWorker(reason);
    DrainHoldReasons();
}
```

In `OnConnectionStatusUpdate`, call `LatchFromWorker` immediately. Schedule `DrainHoldReasons()` through the guarded custom-event mechanism. Also drain at the beginning of each live watchdog invocation.

Use `liveGate` to serialize the final decision to reserve an entry and transition into submission.

Do not hold the lock across NinjaTrader order methods.

If a connection loss races an already committed submission, treat that order as outstanding, retain its ownership and observe its cancellation or execution. No boolean can make a connection interruption and an external order submission atomic.

---

## 2.9 BLOCKER — Startup does not establish a synchronized, empty account

**Residual R82 D and M. Lines 778–829, 920–948, 990–1008.**

The removal of `Account.CancelAllOrders` and `Account.Flatten` is correct.

However, the startup check is limited to `PositionAccount` on the current instrument.

### Concrete failures

- A prior MNQ contract remains open during rollover. The new contract appears flat.
- An old GTC entry is working while the account has no position. Startup reports trading. The order is discovered only when another signal reaches `LiveReady()`.
- An order in `Unknown` state does not meet `Live()` and is classified as terminal.
- An open strategy position of four contracts and actual account position of ten produce no HOLD through the current exposure check.
- A normal order and position update arriving in different callbacks can briefly make the strategy appear flat while `PositionAccount` remains nonflat.

The dedicated-account deployment makes an account-wide ownership check appropriate.

### Reading `Account.Orders`

Locking the collection during enumeration is the correct starting pattern. I would keep it.

The lock does not establish a simultaneous, immutable snapshot of every order, the strategy position and the account position.

Line 944 also calls `Hold()` while holding the account collection lock. That performs logging and file I/O inside a platform collection lock.

### Patch

Use a conservative flat-account check for startup and before entry.

```csharp
private bool EmptyAccount(out string problem)
{
    problem = null;

    lock (Account.Positions)
    {
        foreach (Position p in Account.Positions)
        {
            if (p.MarketPosition != MarketPosition.Flat)
            {
                problem = "existing position " +
                          p.Instrument.FullName;
                return false;
            }
        }
    }

    lock (Account.Orders)
    {
        foreach (Order o in Account.Orders)
        {
            OrderState s = o.OrderState;

            if (!Terminal(s))
            {
                problem = "outstanding order " +
                          o.Instrument.FullName + " " +
                          o.Name + " " + s;
                return false;
            }
        }
    }

    return true;
}
```

After account synchronization:

```csharp
string problem;

if (!EmptyAccount(out problem))
{
    Hold(problem + "; nothing cancelled or closed");
    return;
}
```

During a strategy-owned trade, run a separate ownership audit that permits only its registered orders and matching position.

Allow a bounded settling period for known OCO cleanup and position-update ordering. Unidentified exposure receives an immediate hold. Never automatically cancel unidentified orders.

### The startup connection issue

There is **no startup connectivity check** in v6.

`OnConnectionStatusUpdate()` responds only to events observed during `State.Realtime`.

This creates two different outcomes.

- A partially connected state established earlier may be missed entirely.
- A normal connection-initialization transition occurring after entry into realtime can permanently latch HOLD.

The second behavior follows the author's strict policy. It is operationally inconvenient but defensible.

Add an explicit snapshot during startup and again immediately before the entry reservation.

```csharp
if (!RequiredConnectionsReady())
{
    Hold("required order or price connection unavailable");
    return;
}
```

`RequiredConnectionsReady()` should inspect the actual configured account and data connections in the installed build. Verify the available status properties there.

For the supplied single-connection DEMO deployment, enable the strategy only after both services are established. Do not silently clear HOLD when they reconnect.

If multi-provider mode is later enabled, establish which connections are required. Otherwise an unrelated connection transition may disable a healthy strategy.

---

## 2.10 BLOCKER — Startup still bypasses REPLACE and can finalize an unconfirmed floor

**Residual R82 C. Lines 778–826, 851–903.**

The original false FAILED example from R82 is fixed.

When real cash is unavailable, line 886 now returns before making the final day-start decision.

Two other failures remain.

### A. Restart bypasses the day-start decision

Suppose the preceding session ended as follows.

| Item | Value |
|---|---:|
| Starting balance | $50,000 |
| Current balance | $48,800 |
| Floor | $48,000 |
| Room | $800 |
| Yardstick | 544.63 |

Continuous operation calls `LiveDayStart()` and selects REPLACE.

Restart during the new session calls `EodUpdate()` directly at line 822 and skips the entire retirement decision.

The next eligible night entry can request **three micros**.

I verified the arithmetic. This is a direct code-level difference between continuous operation and restart.

### B. Missing cash can establish the wrong floor

After a ten-micro, 404-tick winner:

| Item | Value |
|---|---:|
| Modeled profit | $2,000 |
| Actual net under the supplied commission assumption | $2,010 |
| Correct floor | $50,010 |
| Floor calculated from saved `xi` alone | $50,000 |

When `RealProfit()` returns NaN, `EodUpdate` can use `lastBal=2000` and advance `lastEodDate`.

`LiveDayStart` then returns without HOLD because a modeled balance was available.

A later successful cash read does not repeat the floor reconciliation.

The floor error in this example is $10. It can be larger following multiple trades or stale balance history.

### Patch

Use a single confirmed day-start path for startup and ordinary day changes.

```csharp
private bool ApplyConfirmedDay(
    DateTime date, double priorClose, double real)
{
    if (!Finite(priorClose) || !Finite(real))
    {
        Hold("day-start balance reconciliation incomplete");
        return false;
    }

    if (date <= lastEodDate)
        return true;

    floorRel = Math.Max(floorRel,
        Math.Min(priorClose - TrailingDrawdown,
                 FloorLock));

    xi = real;
    x = real;
    lastEodDate = date;

    if (status == "" && !Funded)
    {
        if (real >= FirmPassProfit - 1e-6)
            SetStatus("PASSED");
        else if (real - floorRel < DeadRoom)
            SetStatus("FAILED");
        else if (AbandonBelowRoom > 0 &&
                 real - floorRel < AbandonBelowRoom)
            SetStatus("REPLACE");
    }

    SaveState();
    return true;
}
```

`priorClose` must be a confirmed preceding closing profit. Current cash can supply it when the account has remained flat and there have been no intervening transactions.

A missed sequence of days with intervening trading requires the actual closing-balance history or verified firm floor.

Replace the direct startup `EodUpdate` call and the ordinary day-start logic with that same reconciliation path.

Before every live entry:

```csharp
if (date != botDate || date != lastEodDate)
{
    Hold("trading date has not been reconciled");
    return;
}
```

For a genuinely fresh account, initialize the date only after establishing its starting balance and initial floor.

A same-day restart must preserve the already completed day-start decision. It should not apply a new day-start REPLACE test to an ordinary intraday loss.

---

## 2.11 BLOCKER — Cash and terminal status are still inconsistent

**Residual R82 I. Lines 538–568, 845–858, 874–878, 888–899.**

The submitted design says final session-start status comes from real cash. That change is useful.

The execution-completion path still assigns terminal status using `xi`.

The following examples use the stated $1 actual round-turn cost and $2 modeled cost per micro.

| Ten-micro move | Modeled result | Actual net | Current consequence |
|---|---:|---:|---|
| −396 ticks | −$2,000 | −$1,990 | FAILED can be assigned from `xi` |
| +404 ticks | +$2,000 | +$2,010 | Modeled balance can enter floor history |
| +604 ticks | +$3,000 | +$3,010 | Another entry remains possible at a $3,025 target |
| +607 ticks | +$3,015 | +$3,025 | A stale cash update can conceal reaching even the configured target |

The $25 cushion is reasonable as a target calculation. The supplied firm pass rule is $3,000.

Under the +604-tick example, the strategy can risk another evaluation-sized trade after the stated objective has already been reached.

### Patch

Separate the firm's entry cutoff from the desired trade target.

```csharp
private const double FirmPassProfit = 3000.0;
private const double ActualRoundTurn = 1.0;

private bool awaitingCash;
private double expectedNet;

private static bool Finite(double v)
{
    return !double.IsNaN(v) &&
           !double.IsInfinity(v);
}
```

Seed `expectedNet` from confirmed flat-account profit.

Before clearing the trade quantities:

```csharp
if (!BacktestChain)
{
    expectedNet += pnl +
        filledQty * (CostPerMicro - ActualRoundTurn);

    awaitingCash = true;
}
```

When a fresh, commission-inclusive account update has been reconciled:

```csharp
private bool ConfirmBalance(double real)
{
    if (!Finite(real) ||
        Math.Abs(real - expectedNet) > 0.005)
        return false;

    awaitingCash = false;
    x = real;

    if (!Funded && real >= FirmPassProfit - 1e-6)
        SetStatus("PASSED");
    else if (real <= floorRel)
        SetStatus("FAILED");

    return status == "";
}
```

Block live entries while `awaitingCash` is true.

Track account-update sequence or timestamps because an account update can arrive before the final execution callback. A merely positive `Account.Get()` value is insufficient evidence of freshness.

Save confirmed account balances in `RecordBalance()`. Preserve the internal estimate separately if desired for conservative intraday sizing.

Retain the $3,025 target in the live target-distance calculation.

If the owner voluntarily retires a nearly exhausted account, preserve that policy. The log should distinguish voluntary retirement from a provider-confirmed failure.

A provider-enforced equity liquidation must also latch recovery even if the subsequently reported cash balance is above the floor.

The actual commission and CashValue behavior must be established on the intended provider's demo environment.

---

## 2.12 BLOCKER — A baseline mismatch is held and then written into the state file

**New in v6. Lines 794–826, 1011–1055.**

An ordinary saved file has:

```text
start=50000
floor=100
```

The actual absolute floor is $50,100.

Someone enables the strategy with `AccountStartBalance=49000`.

Line 802 correctly calls HOLD, but line 803 then assigns the new balance. Line 826 saves it because `stateOk` remains true.

The stored floor now corresponds to $49,100.

Restarting with the same incorrect setting no longer detects a baseline mismatch.

The HOLD has legitimized the configuration error.

### Second failure on the supplied DEMO configuration

The rehearsal uses `AccountStartBalance=0`.

If the first cash read is unavailable:

1. `startBalance` remains zero.
2. The account is held.
3. `SaveState()` writes `start=0`.
4. The next enable fails `LoadState()` because line 1032 requires a positive start.

A transient cash outage has created a permanently rejected state file.

### Patch

Fail initialization before permitting writes.

```csharp
if (savedStart > 0 &&
    AccountStartBalance > 0 &&
    Math.Abs(savedStart - AccountStartBalance) > 0.005)
{
    stateOk = false;
    Hold("configured starting balance differs from saved balance");
    return;
}
```

After resolving the starting balance:

```csharp
if (!Finite(startBalance) || startBalance <= 0)
{
    stateOk = false;
    Hold("no valid starting balance; state left unchanged");
    return;
}
```

Apply the same early return to invalid floor overrides.

```csharp
if (!Finite(f0) ||
    f0 < -TrailingDrawdown - 1e-6 ||
    f0 > FloorLock + 1e-6)
{
    stateOk = false;
    Hold("invalid floor override");
    return;
}
```

Only make the state writable after ownership, parsing, identity and baseline validation succeed.

### Additional state integrity defects

Lines 1015–1032 still permit duplicate keys and optional account identity.

For example, a file containing `status=PASSED` followed by `status=` silently clears the persisted terminal status.

Reject duplicate keys.

```csharp
int i = line.IndexOf('=');

if (i <= 0)
    return false;

string key = line.Substring(0, i);

if (d.ContainsKey(key))
    return false;

d.Add(key, line.Substring(i + 1));
```

Require the account identity for current-format files, validate finite numeric values and reject impossible future reconciliation dates.

The v3 state file has no account field. Migrate that format explicitly after confirming the account, floor and baseline.

`File.Exists` also cannot reliably distinguish absence from every kind of filesystem access failure. A safer loader treats only `FileNotFoundException` as a potentially new account and requires an explicit fresh-account initialization decision for an already-used evaluation.

---

## 2.13 MEDIUM — The lock file itself should survive a crash safely

**Lines 248–251, 781–789.**

I find no defect in the basic crash-recovery mechanism.

```csharp
new FileStream(path, FileMode.OpenOrCreate,
    FileAccess.ReadWrite, FileShare.None);
```

The exclusive ownership comes from the open file handle. Windows ordinarily releases that handle when the process actually terminates.

The `.lock` file can remain on disk. Its existence alone should not prevent the next enable.

**Do not delete the lock file automatically.**

There are three remaining problems.

- An access-denied or filesystem failure is reported as another running instance.
- A rejected second instance continues through startup initialization.
- Replacing punctuation with underscores can make distinct account names share a filename.

### Patch

```csharp
try
{
    instanceLock = new FileStream(
        lockPath, FileMode.OpenOrCreate,
        FileAccess.ReadWrite, FileShare.None);
}
catch (Exception ex)
{
    stateOk = false;
    Hold("cannot acquire account lock " + ex.Message);
    return;
}
```

Use a stable account identity incorporating the provider and immutable account identifier. Hash it when constructing filenames.

Keep the ownership lock account-wide, including across contract changes.

A still-running but hung NinjaTrader process should retain its lock. That is a legitimate refusal to enable a competing strategy.

---

## 2.14 HIGH — Trading-hours validation and clock handling

**Residual R82 J and K. Lines 414–425, 616–620, 833–843.**

### The template name

The exact documented template:

```text
CME US Index Futures ETH
```

passes line 839 when both series return the same string.

There is no reason in the supplied source to predict an unavoidable false HOLD on that exact configuration.

The current implementation can nevertheless:

- Accept an incorrectly configured custom template containing the substring.
- Reject two equivalent names differing only in case.
- Reject a legitimate renamed template.
- Permit an incorrect quantity or calculation mode.

### Patch

For this dedicated deployment, validate the actual known configuration.

```csharp
string expected = "CME US Index Futures ETH";

bool valid =
    Math.Abs(TickSize - 0.25) < 1e-9 &&
    Calculate == Calculate.OnBarClose &&
    SetOrderQuantity == SetOrderQuantity.Strategy &&
    StopTargetHandling ==
        StopTargetHandling.PerEntryExecution &&
    StartBehavior == StartBehavior.WaitUntilFlat &&
    string.Equals(th, expected,
        StringComparison.OrdinalIgnoreCase) &&
    string.Equals(th1, expected,
        StringComparison.OrdinalIgnoreCase);

if (!valid)
{
    Hold("invalid live configuration");
    return;
}

validated = true;
```

Move `validated=true` from the beginning of `Validate()` to its successful end.

Log both resolved template names, tick size, point value, quantity mode and history counts.

A deliberate custom-template deployment can establish an approved equivalent separately.

### Signal delay and early closes

The v4 clock defect remains.

A session ending at noon receives an 11:30 signal at 11:31:30.

The existing code accepts it because:

- It is less than two minutes late.
- The signal timestamp is exactly thirty minutes before the close.
- The cutoff comparison uses `< 30`.

The actual submission is inside the intended final half-hour exclusion.

Historical Playback can also reject every ordinary signal because `DateTime.Now` is compared with a replay date.

### Patch

```csharp
DateTime nowCt;

if (NinjaTrader.Cbi.Connection.PlaybackConnection != null)
{
    DateTime replay =
        NinjaTrader.Cbi.Connection.PlaybackConnection.Now;

    nowCt = TimeZoneInfo.ConvertTime(
        DateTime.SpecifyKind(replay,
            DateTimeKind.Unspecified),
        barTimeZone, chicago);
}
else
{
    nowCt = TimeZoneInfo.ConvertTimeFromUtc(
        DateTime.UtcNow, chicago);
}

double age = (nowCt - barCt).TotalSeconds;

if (age < -2 || age > 120)
{
    Note("signal timestamp outside allowed age");
    return;
}

if (sessionEnd == DateTime.MinValue ||
    sessionEnd.Date != date.Date ||
    nowCt >= sessionEnd.AddMinutes(-30))
{
    Note("session cutoff or unknown session");
    return;
}
```

Verify the Playback clock's time-zone interpretation on the installed build.

### Timed exits still need bars

The timer checks orders but does not enforce the slot liquidation times.

If market data stops before 11:15 while order connectivity remains available, an open VORB position can stay open until another primary bar arrives.

Store the live slot deadline when accepting the entry and use the earlier of that deadline and a monitored pre-session-close deadline.

```csharp
if (Position.MarketPosition != MarketPosition.Flat &&
    nowCt >= liveExitDeadline)
{
    RequestLiveExit("scheduled liquidation deadline");
}
```

Retain NinjaTrader's automatic session-close behavior as backup.

Restrict all clock changes to live mode.

---

## 2.15 HIGH — The live log cannot establish that the safety controls worked

**Lines 488–507, 827–829, 902–903, 965–988, 1067–1084.**

A successful demo entry currently gives insufficient information to establish what happened to its protective bracket.

The watchdog can also print a claim that an emergency exit was requested before knowing whether the managed order method returned an order.

The supplied deployment runs from the Strategies window. The chart is secondary evidence.

### Patch

Add live-only order tracing using the callback's supplied values.

```csharp
if (!BacktestChain && order != null)
{
    Note(string.Format(CultureInfo.InvariantCulture,
        "ORDER id={0} name={1} from={2} state={3} " +
        "qty={4} filled={5} stop={6} limit={7} " +
        "error={8} comment={9}",
        order.OrderId, order.Name,
        order.FromEntrySignal, orderState,
        quantity, filled, stopPrice,
        limitPrice, error, comment));
}
```

Add equivalent execution logging with execution ID, order ID, price and quantity.

Record coverage changes, both positions, cash observations, cancellation requests, exit acknowledgements and confirmed cleanup.

Use a common operating-status function.

```csharp
private string OperatingStatus()
{
    if (held) return "HOLD " + holdReason;
    if (status != "") return status;
    if (awaitingCash) return "WAITING FOR CASH";
    if (exitRequested) return "EXIT PENDING";
    if (pen) return "ENTRY PENDING";
    if (pos != 0) return "IN POSITION";
    return "TRADING";
}
```

Use millisecond timestamps and a visible fallback diagnostic when the log file is unavailable.

Do not print the same unexplained-position HOLD every five seconds indefinitely. Log the initial event and meaningful changes.

---

# 3. Funded mode against `funded.py`

## 3.1 What matches

The relevant references are `funded.py` lines 53–73 and 158–207.

| Rule | v6 | Python `chain` | Verdict |
|---|---|---|---|
| Stop share rounded down to ticks | 385–390 | 61–65 | Matches |
| VORB native stop and target | 388–393 | 63, 67–68 | Matches |
| VBreak2 long and short limits | 389–393 | 64–68 | Matches |
| Target multiple and native cap | 391–393 | 66–68 | Matches for `native_tg=1` |
| Fixed quantity | 395 | 181 | Matches |
| Fractional room risk | 398 | 183–184 | Matches for `risk=0` |
| Minimum one contract | 399 | 185 | Matches |
| $100 margin and modeled cost | 401–403 | 186–189 | Matches |
| Daily profit and loss limits | 383–384 | 178–179 | Matches |
| Account dies at floor | 555–558 | 195 | Matches in Analyzer |
| New funded account only at day start | 340, 411 | 166–167 | Matches |
| Replacement below $400 | 340 | 166 | Matches |
| Best-day consistency | 354–357 | 197–201 | Matches |
| First and later payout limits | 359 | 202 | Matches |
| Payout reserve and reset | 359–364 | 202–206 | Matches |

### The missing explicit peak is harmless

Python maintains `peak` explicitly.

C# uses:

```csharp
floorRel = Math.Max(floorRel,
    Math.Min(x - TrailingDrawdown, FloorLock));
```

With the reference defaults, that produces the same nondecreasing capped trailing floor.

I would leave it unchanged.

### Replacement examples tested in memory

| End-of-day room | Expected next account |
|---|---|
| $400.00 | Same account |
| $399.50 | New account |
| $0 following floor breach | New account |

The reference and translated C# accounting agreed.

I also compared four preset selections on 5,000 synthetic trading days each, using identical precomputed trade paths and the C# preset parameters.

| Version | Compared trades | Compared payouts | Agreement after final-day processing |
|---|---:|---:|---|
| 0 | 10,742 | 209 | Exact |
| 1 | 10,742 | 209 | Exact |
| 5 | 5,171 | 220 | Exact |
| 10 | 9,306 | 392 | Exact |

These comparisons establish arithmetic agreement for the tested inputs. They do not establish NinjaTrader execution parity.

## 3.2 HIGH — The final funded trading day is never settled in the Analyzer

**Lines 248–253, 309–315, 352–367. Reference `funded.py` lines 196–207.**

`FundedDayEnd()` is called only when a subsequent trading date starts.

Python settles every processed day, including the last one.

### Reproducible example

Use the fixed-one-contract, zero-reserve parameters.

Five consecutive days earn $520 each.

| Item | Value |
|---|---:|
| Cycle profit | $2,600 |
| Best day | $520 |
| Best-day percentage | 20% |
| Available above buffer | $500 |
| Expected payout | $500 |
| Remaining profit | $2,100 |

I ran this input through `funded.py` directly. It records a $500 payout on the fifth day.

V6 writes no payout for that day unless another trading date is processed.

### Patch

Make funded settlement idempotent.

```csharp
private DateTime fundedSettledDate = DateTime.MinValue;

private void SettleFundedDay()
{
    if (!BacktestChain || !Funded || !alive ||
        botDate == DateTime.MinValue ||
        fundedSettledDate == botDate)
        return;

    FundedDayEnd();
    fundedSettledDate = botDate;
}
```

Replace line 314 with:

```csharp
if (BacktestChain && Funded)
    SettleFundedDay();
```

Before closing the payout log on normal completion of a funded Analyzer run:

```csharp
if (BacktestChain && Funded &&
    payoutLog != null &&
    completedAnalyzerRange &&
    pos == 0 && !pen && !pex)
{
    SettleFundedDay();
}
```

Set `completedAnalyzerRange` when the requested final historical session has actually completed. An interrupted or manually terminated run must not manufacture a completed trading day.

This change is isolated from evaluation-mode Analyzer runs.

---

## 3.3 HIGH — Live funded daily limits disappear on restart

**Lines 334, 383–384, 542, 778–829, 1011–1042.**

`dayPnl` is not persisted.

Suppose version 10 earns $320 at the open. Its $300 cap prevents further trading that day.

Restarting at 11:25 reconstructs historical indicators without trading and leaves `dayPnl=0`.

A midday entry is now allowed.

Version 5 and versions 0/1 have a similar problem following a day loss of at least $1.

### Patch

Add the funded trading date, daily realized result, mode and preset version to the state file.

After validating the stored record:

```csharp
if (Funded && savedFundedDate == botDate)
    dayPnl = savedDayPnl;
else
    dayPnl = 0;
```

Save those fields atomically with each completed live trade and confirmed day transition.

```csharp
if (savedFunded != Funded ||
    (Funded && savedFundedVersion != FundedVersion))
{
    stateOk = false;
    Hold("saved account mode or funded preset differs");
    return;
}
```

Use explicit state migration for existing evaluation records.

A restart during an unresolved trade requires execution reconciliation before trusting the saved daily result.

---

## 3.4 HIGH — Live funded mode does not enforce the reference's stuck-account boundary

**Lines 340, 379–405, 894–900. Reference `funded.py` lines 159–167.**

The Analyzer replacement is correct.

Live funded mode has no equivalent stop-trading decision at a new day with less than $400 room.

For example, $350 room can still permit a small funded trade under `FundedSize()`.

The Python chain would start a fresh account.

Automatic live account replacement would be inappropriate. The equivalent live behavior is to stop and notify the owner.

### Patch

If the same replacement policy is intended live:

```csharp
if (Funded && status == "")
{
    if (real <= floorRel)
        SetStatus("FAILED");
    else if (real - floorRel < StuckRoom)
        SetStatus("REPLACE");
}
```

Apply this at a confirmed new-day boundary.

If the author deliberately intends to operate a funded account below $400 room, that is a different live policy from the reference chain. It should be documented and separately evaluated.

---

## 3.5 MEDIUM — Funded preset identities cannot be verified from the supplied reference

**Lines 369–376, 1143–1146. Reference `funded.py` lines 209–210.**

The supplied Python file ends with an empty `VERSIONS` dictionary.

The C# presets actually select:

| Version | Slots | Size | Target | Profit cap | Loss cap | Reserve |
|---|---|---|---|---:|---:|---:|
| 10 | Open and midday | 10% room, minimum one | 2×, native cap | $300 | Disabled | $2,000 |
| 5–9 | Open and midday | 10% room, minimum one | 2×, native cap | $600 | $1 | $1,000 |
| 0–4 | Open and midday | One micro | Native | $600 | $1 | $0 |

Versions 0 and 1 are identical.

That may be deliberate. The supplied materials cannot verify the selected version-to-risk mapping or the advertised annual failure percentages.

The property also permits undocumented values such as 3 and 8.

### Patch

```csharp
if (Funded &&
    FundedVersion != 0 &&
    FundedVersion != 1 &&
    FundedVersion != 5 &&
    FundedVersion != 10)
{
    throw new ArgumentException(
        "FundedVersion must be 0, 1, 5 or 10.");
}
```

Apply this before selecting the funded preset, with a live configuration refusal where appropriate.

Log the actual parameter values. Verify them against the original preset-selection output before relying on the advertised probabilities.

### Payout message

Lines 897–899 can report a possible payout when less than $500 is available above the buffer and reserve.

Use:

```csharp
double available = x - Buffer - fReserve;

if (available >= PayoutMin)
{
    Note("funded payout amount available before " +
         "cycle and best-day verification " +
         available.ToString("F2",
             CultureInfo.InvariantCulture));
}
```

Live mode does not track the complete payout cycle. Its message must remain advisory unless that bookkeeping is added.

---

# 4. Strategy Analyzer invariance

## Assessment

I found no ordinary evaluation trading-path arithmetic change between v4 and v6.

The following matched v3 in my source comparison.

- The three signal implementations.
- The stochastic implementation.
- The clock conversion.
- Yardstick calculation.
- Evaluation sizing expressions.
- Completed-trade P&L calculation.
- Trade CSV header and formatting.
- Evaluation trailing-floor arithmetic.

The funded branches are disabled by default.

However, **strict historical isolation has not yet been restored**.

### Historical cancellation remains different from v3

At v3 lines 370–374, a cancelled or rejected entry clears `pen` only when `filled == 0`.

At v6 line 494, a partial cancellation clears `pen` and changes `pN`.

That was already a v4 difference. V6 retains it.

The documented 3,853-trade dataset may never exercise historical partial cancellation. The source behavior is still different.

### Patch

Restore the v3 order callback in the evaluation Analyzer branch.

```csharp
if (BacktestChain && !Funded)
{
    if (order.Name == entryName && pen &&
        (orderState == OrderState.Cancelled ||
         orderState == OrderState.Rejected) &&
        filled == 0)
    {
        pen = false;

        Print(string.Format(CultureInfo.InvariantCulture,
            "FastPass50K {0}: entry {1} {2}, nothing filled.",
            time, entryName, orderState));
    }

    if (order.Name == "FPX" && pex &&
        (orderState == OrderState.Cancelled ||
         orderState == OrderState.Rejected) &&
        pos != 0)
        pex = false;

    return;
}
```

Restore the historical entry-execution condition independently.

```csharp
if (BacktestChain)
{
    if (filledQty >= pN)
        pen = false;
}
else
{
    pen = entryTerminalFilled < 0 ||
          filledQty != entryTerminalFilled;
}
```

Restrict the extra bookkeeping to its useful branch.

```csharp
if (Funded)
    dayPnl += pnl;
```

Call `SetFundedPreset()` only when `Funded` is selected.

### Accidental realtime use of chain mode

Lines 270 and 274–305 still permit realtime processing of a historical position after an Analyzer template is accidentally attached to a live account.

Complete the mode barrier.

```csharp
if (BacktestChain && State != State.Historical)
    return;
```

Place that at the start of `OnBarUpdate()`.

In `TradingAllowed()`:

```csharp
if (BacktestChain)
    return State == State.Historical &&
           tradingDate >= ChainStart.Date;
```

Also guard authored order methods against realtime chain-mode use.

### Required regression evidence

On the identical historical dataset and settings, require:

- `BacktestChain=true`.
- `Funded=false`.
- Original historical `ProfitTarget=3000`.
- Original chain start of 25 November 2019.
- Exactly **3,853 trades**.
- Every trade CSV field matching the verified v3 reference, including account number, quantity, execution prices, balance, floor, stop ticks and target ticks.
- No live watchdog, account lock, live state or live account log.

Matching the trade count alone is insufficient.

Compile one version at a time. All three supplied files declare the same namespace and class.

---

# 5. False HOLD assessment

| Condition | Is a healthy account likely to hit it? | Judgment |
|---|---|---|
| Ordinary market entry takes over 60 seconds | Unlikely in normal continuous MNQ trading | Keep the timeout. Correct cancellation and reconciliation. |
| Properly acknowledged stop remains `Accepted` | Possible normal behavior | Current v6 accepts it. Verify its actual meaning independently for each connection. |
| Protective stop becomes `PartFilled` | Normal possible execution sequence | Current v6 can falsely report missing protection. |
| Ordinary OCO cancellation precedes sibling execution | Possible | Concrete false-emergency path. Add bounded discrepancy timing. |
| PositionAccount updates after strategy position | Possible | Current v6 can falsely hold during normal exit sequencing. |
| Exact documented ETH name on both series | No expected failure | Current string check passes. Log actual resolved names. |
| Equivalent template with a different name | Yes | Strict configuration restriction. Document approved templates. |
| Connection still initializing at enable | Yes | Enable after both services connect. Add the missing startup snapshot. |
| Unrelated connection changes status | Possible in multi-provider mode | Establish the required connections explicitly. |
| `.lock` file exists after a terminated process | No | `OpenOrCreate` with `FileShare.None` should reacquire it. |
| Another live process still owns the lock | Yes | Correct refusal. |
| DEMO starts with unavailable cash and baseline zero | Yes | Current code can create an invalid saved state. Fix before rehearsal. |
| Accelerated historical Playback | Yes | Computer-clock comparison can reject valid replay signals. |

---

# 6. Demo failure drills in execution order

## What can be done immediately

Compilation, historical regression, read-only configuration inspection, and controlled startup tests on an empty disposable simulation account can proceed now.

I would postpone deliberate protective-order removal, disconnection with exposure, partial-fill failure injection and forced exit failures until the blocking order-management corrections are installed.

The supplied rehearsal uses the **Simulation connection's DEMO account**, with multi-provider mode off. It does not use local Sim101.

The running configuration also differs from the intended paid configuration.

| Setting | Existing rehearsal | Paid-settings rehearsal |
|---|---:|---:|
| AccountStartBalance | 0 | 50000 |
| ProfitTarget | 3000 | 3025 |
| BacktestChain | False | False |
| Funded | Verify explicitly | False |
| MaxMicros | 40 | Start with 1, then restore 40 |

Use the active MNQ contract, one-minute Last bars, instrument trading hours, 300 days, OnBarClose, strategy quantity, WaitUntilFlat, GTC, PerEntryExecution and StopCancelClose.

Enable `TraceOrders` during the rehearsal.

For each drill retain the live log, NinjaScript Output, Control Center Log, Orders, Executions, Positions and account-item history. The expected log descriptions below include the additional instrumentation recommended in this review.

## Drill 1 — Compile and reproduce the evaluation baseline

**Do:** Compile the corrected strategy against NT 8.1.9.1. Run the original Analyzer test.

**Log must show:** Successful compilation and historical processing. No live initialization.

**Account and output must show:** Exactly 3,853 matching trades and no live account activity.

Stop on the first differing CSV field.

## Drill 2 — Verify the mode barrier and normal startup

**Do:** Attach chain mode to a disposable simulation account and reach realtime. Repeat with the historical strategy position open at transition if possible. Then attach the correct evaluation settings.

**Log must show:** Refusal of realtime chain operation. Correct instrument, templates, quantity settings, balance, floor, history counts and evaluation mode on the live enable.

**Account must show:** No order from chain mode. Flat position and no outstanding order at clean startup.

## Drill 3 — Test timer lifecycle without exposure

**Do:** Enable and disable the strategy repeatedly, including immediately before a timer tick. Test an enable during connection initialization. Leave the strategy enabled through a period with no primary bars.

**Log must show:** One watchdog lifecycle per enable, periodic watchdog evidence without bars, no obsolete callback activity following termination and no silent scheduling failures.

**Account must show:** No unexpected orders. The next clean enable acquires the account lock normally.

## Drill 4 — Test ownership and lock handling

**Do:** Enable a second instance on the same account. Repeat with a different MNQ expiry. On a disposable environment, terminate NinjaTrader while flat and restart with the existing lock file.

**Log must show:** Second instance refused. Healthy restart acquires the existing lock. Actual filesystem failures identify their cause.

**Account must show:** Only the first instance can trade or write its state. No order is cancelled by the rejected instance.

## Drill 5 — Test state-file integrity

**Do:** Preserve the original demo state. While disabled, test malformed dates, missing fields, duplicate keys, wrong account identity, an impossible floor, a changed baseline and an unwritable state location.

Also test first startup with baseline zero and unavailable cash.

**Log must show:** Explicit HOLD for each unresolved condition.

**Account and files must show:** No live entry. Original invalid file remains byte-for-byte unchanged. No invalid `start=0` file is created. A valid restored file preserves its floor and terminal status.

## Drill 6 — Test pre-existing positions and orders

**Do:** Before enabling, create separately a protected one-micro position, a working entry, a pending cancellation and exposure on the preceding MNQ contract.

**Log must show:** HOLD identifying the exposure or outstanding order before any eligible signal can enter.

**Account must show:** Existing protection and orders are untouched. No automatic liquidation or cancellation. No additional entry.

## Drill 7 — Establish normal execution and stop-state behavior

**Do:** With `MaxMicros=1`, obtain ordinary long and short trades. Exercise night, open and midday entries. Observe a stop exit, target exit and scheduled exit.

**Log must show:** Submission, order states, execution IDs, actual quantities, stop and target prices, coverage changes, exit completion and cash reconciliation.

**Account must show:** Each filled contract receives the intended protection. The actual protective order state is recorded, including whether it remains `Accepted` or reaches `Working`. Each completed trade ends flat with no orphan order.

Repeat this drill on the actual intended provider's demo connection.

## Drill 8 — Establish cash and commission behavior

**Do:** Complete trades at known prices and quantities. Compare actual realized cash updates with the modeled ledger. Use a controlled harness to delay, freeze and invalidate the cash field.

**Log must show:** Actual cash, modeled P&L, expected net, outstanding reconciliation and confirmed balance.

**Account must show:** Correct commission-inclusive balance. Under the supplied $1 actual round-turn assumption, the actual realized result exceeds the modeled result by $1 per completed micro when execution prices agree.

No new entry is permitted while the required balance remains unconfirmed.

## Drill 9 — Partial entries and cancellation ordering

Use deterministic simulation or a callback harness capable of supplying these sequences.

| Requested ten micros | Required result |
|---|---|
| Fill four, then six | One ten-contract trade |
| Fill four, cancel six | Four-contract trade with released remainder |
| Cancellation reports four before execution arrives | Reservation remains until four executions are accounted for |
| Cancellation occurs during submission | Terminal quantity survives the submission return |
| Fill four, exit four, then cancel six | No early ledger reset |
| Fill four, exit four, then fill six | Late executions remain attributed to the original entry |
| Duplicate execution callback | No duplicate P&L or quantity |

Use the 20,000 / 19,995 / 20,010 / 20,005 example from finding 2.2.

**Log must show:** The exact execution ledger and **$120 modeled loss**.

**Account must show:** No duplicate entry, no lost exposure, no orphaned remainder and confirmed protection for each open quantity.

## Drill 10 — Partial exits and normal OCO sequencing

**Do:** Fill ten, execute four at the target and observe the remaining protection. Repeat with a partial stop fill. Deliver sibling cancellation immediately before a position update or watchdog audit.

**Log must show:** Six remaining contracts and corresponding effective protection, with no false emergency during ordinary OCO reconciliation.

**Account must show:** Six remaining contracts have six effective closing contracts. The completed position is flat and the final execution accounting is exact.

## Drill 11 — Deliberately remove protection

**Do:** On a small, supervised demo position, cancel the stop. Repeat with one missing per-execution stop. In a controlled harness, present incorrect action, price, quantity and ownership.

Repeat with no incoming primary bars.

**Log must show:** The discrepancy begins, its deadline expires, HOLD latches, the outstanding entry remainder is addressed, and one coordinated emergency exit is requested and confirmed.

**Account must show:** Flatness, no reversal and no surviving dangerous closing order.

Repeat while a normal market exit is already pending. A second competing exit must not be submitted.

## Drill 12 — Ignored orders and rejections

**Do:** Generate separate rejected entry, rejected stop, rejected target, rejected exit, ignored managed exit and unknown-order-state cases.

**Log must show:** The actual order error, comment and order identity. Capture NinjaTrader's `StopCancelClose` behavior, including any platform-generated liquidation and termination.

**Account must show:** No abandoned unidentified exposure. An ignored exit cannot remain silently pending. No competing authored liquidation while platform recovery is underway.

## Drill 13 — Entry and exit timeout behavior

**Do:** Delay an entry beyond sixty seconds, repeat after a partial fill, and deliver a late execution following the cancellation request. Separately delay an exit beyond thirty seconds.

**Log must show:** One entry cancellation request, retained reservation and terminal reconciliation. A stuck exit produces an alarm without blind resubmission.

**Account must show:** Actual exposure agrees with the execution ledger. No over-close or reversal. No new entry following HOLD.

## Drill 14 — Connection interruption

**Do:** Where supported, interrupt prices only, orders only and both services. Repeat while flat, while an entry is pending and with a protected position open. Allow a native stop to execute during an interruption where the provider supports that test.

**Log must show:** HOLD on the required connection failure. Connection restoration does not release HOLD. Record recovered executions, outstanding orders and account exposure.

**Account must show:** Actual status of the protective order during disconnection, confirmed final exposure and no delayed entry following reconnect.

Restart only after reconciling the account.

Repeat on the selected Tradovate/CQG or Rithmic demo. The existing Simulation connection cannot establish the paid adapter's behavior.

## Drill 15 — Restart during an unresolved trade

**Do:** In the disposable environment, interrupt the strategy while an entry remains outstanding and separately while a protected trade is open. Restart after the order has filled, been cancelled or been closed during the interruption.

**Log must show:** Outstanding-trade recovery required. Existing orders are identified, and reconciliation precedes permission to trade.

**Account must show:** Existing protection preserved, no duplicate transaction and complete accounting of executions that occurred during the interruption.

This requires persisting an outstanding-trade marker before submission and clearing it only after confirmed flatness, order cleanup and balance reconciliation.

## Drill 16 — Balance boundaries and overnight recovery

Test each case continuously across the trading-date boundary and again by stopping before the boundary and restarting afterward.

| Confirmed closing balance | Expected floor |
|---:|---:|
| $50,000 | $48,000 |
| $51,800 | $49,800 |
| $52,010 | $50,010 |
| $52,500 | $50,100 |
| Lower subsequent closing balance | Previously established floor retained |

Also test:

- $800 and $999 of room at day start.
- Exactly $1,000 of room.
- Missing cash with and without modeled balance history.
- The 404-tick winning example.
- Real profit immediately below and above $3,000.
- Real profit immediately below and above $3,025.
- A provider-enforced liquidation.

**Log must show:** The confirmed prior close, applied floor, trading date, resulting room and decision.

**Account must show:** Continuous operation and restart produce identical day-start results. A missing confirmed balance cannot authorize a new entry. A confirmed pass cannot be risked again.

At $51,800 and yardstick 544.63, the ordinary night calculation should produce nine micros.

## Drill 17 — Timed exits, shortened sessions and rollover

**Do:** Exercise 08:30, 11:15, 14:30 and 15:30 CT boundaries. Replay a shortened session, a missing final primary minute within a 59-minute bar, a future timestamp and signals arriving either side of the two-minute limit.

Repeat around the installed MNQ rollover date.

**Log must show:** Correct actual clock, session deadline, contract selection, signal rejection reasons and confirmed exit lifecycle.

**Account must show:** No entry inside the prohibited early-close interval, no stale-contract entry and no unintended position carried past its intended deadline.

Verify that the platform session-close execution is accounted for when `FromEntrySignal` is empty.

## Drill 18 — Funded regression and restart

Run separately from the evaluation rehearsal.

**Do:** Compare funded Analyzer trade and payout logs against `funded.py chain` for each supported version. Include the five-day $520 example, the $399.50/$400 replacement boundary, a floor breach and multiple payout cycles.

Restart a live funded demo after reaching its daily profit or loss cap.

**Log must show:** Correct preset parameters, daily result preservation, account replacement decisions and the final-day payout.

**Account must show:** No entry after the applicable daily cap. No automatic live replacement account. No evaluation pass decision in funded mode.

## Drill 19 — Full-settings endurance rehearsal

Restore the intended paid parameters on the provider's demo environment, including `MaxMicros=40`, after the smaller controlled tests have passed.

Run across several complete sessions, including a normal restart.

Require:

- Every order and execution identifiable.
- Every position protected for its actual quantity.
- No unexplained HOLD.
- No duplicate submissions.
- No orphan orders.
- No unexplained balance discrepancy.
- No inconsistent floor after restart.
- No subsequent entry following a terminal status.

A drill that the available simulator cannot reproduce remains unverified. In particular, genuine adapter rejection, native stop persistence and execution sequencing require suitable provider evidence.

---

# 7. Final assessment

V6 is close enough to justify a structured demo qualification effort. The source still contains deterministic failures that would make several of the intended failure drills unsafe or inconclusive.

**Fix these before beginning the order-failure drills:**

1. Initialize order tracking before submission and preserve callbacks received during submission.
2. Retain partial-entry reservations until terminal quantity and executions reconcile.
3. Replace the competing exit paths with one monitored, ownership-aware exit routine.
4. Correct protective-order qualification, partial-stop handling and discrepancy timing.
5. Guard timer lifecycle, connection-thread HOLD publication and watchdog failures.
6. Check synchronized account-wide exposure and orders before authorizing entry.
7. Prevent baseline mismatch and unavailable first-start cash from corrupting saved state.
8. Unify restart and ordinary day-start reconciliation, and block entries awaiting confirmed cash.
9. Add the order, execution, protection and recovery evidence required to judge the drills.
10. Restore historical evaluation isolation and verify the 3,853-trade regression.

Before qualifying funded mode separately, also correct final-day payout processing, funded daily-result persistence and the live stuck-account policy.

The full-room evaluation sizing requires no change on the evidence supplied.

**RESULT: READY FOR DRILLS AFTER FIXES**