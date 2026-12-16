# FastPass50K v7 — Fourth live-mode review

**I would begin compilation, historical regression and flat-account tests now. I would postpone the order-failure drills until the remaining execution-management defects are corrected. I would not qualify funded mode yet.**

V7 is a substantial improvement over v6. The replacement execution ledger fixes the principal partial-entry accounting defect from R83. The historical evaluation path is also substantially restored.

The most important remaining problems are an exit that can leave late entry fills open indefinitely, a second exit during the interval between an order update and its execution, missing supervision of unresolved orders, and different account decisions following an ordinary intraday restart.

## Scope and verification

I worked offline and read-only, without starting other agents.

- Both supplied diffs match the actual source files byte-for-byte.
- I compared the historical evaluation logic against `FastPass50K_v3_installed.cs`.
- I exercised the live ledger, cancellation, exit and reconciliation logic using in-memory translations.
- I ran the supplied Python `twin.py` and `funded.py` functions on synthetic inputs.
- A separate translation of the funded accounting logic matched **13,947 synthetic trade records and 283 payouts** across the four advertised preset numbers.

The supplied folder contains neither the original market dataset and comparison CSVs nor a NinjaTrader installation or C# compiler. I cannot establish compilation against NT 8.1.9.1, reproduce the 3,853-trade regression, or establish actual adapter callback behavior here.

All unqualified C# line numbers below refer to **`FastPass50K_v7.cs`**. The patches use C# 7.3 syntax. Several are coordinated integration patches that require the indicated additional state and callback changes.

---

# 1. Disposition of the thirteen R83 fixes

The original checklist is in `R83_third_review.md`, lines 2165–2178.

| # | R83 requirement | V7 disposition | Blocks evaluation order-failure drills? |
|---|---|---|---|
| 1 | Initialize order tracking before submission and preserve synchronous callbacks | **Done for the original defect.** Lines 483–490 initialize before `EnterLong/Short`. A completed order reference can still be resurrected by the return value. | No for the original defect |
| 2 | Retain partial-entry reservations until terminal quantity and executions reconcile | **Done for the original accounting defect.** Lines 516–525 and 571–599 handle ordinary cancellation ordering and retain the ledger. Unresolved cancellation and late FPX fills still need supervision. | **Yes**, for the remaining cases |
| 3 | One monitored, ownership-aware exit routine | **Partly.** One routine exists. It does not wait for entry cancellation, establish account ownership, reliably track an outstanding exit or monitor a stuck exit. | **Yes** |
| 4 | Correct protective-order qualification, partial stops and discrepancy timing | **Partly.** Ownership by signal, action, type, quantity and initial grace improve substantially. Partial stops, incorrect stop prices and competing close operations remain problematic. | **Yes** |
| 5 | Timer lifecycle, connection-thread HOLD publication and watchdog failures | **Partly.** Termination checks and first-reason publication are improved. Dispatch failures disappear silently, the primary-bar watchdog bypasses `SafeWatch`, and connection callbacks still perform synchronous logging. | **Yes** for watchdog failure drills |
| 6 | Synchronized account-wide exposure and order checks | **Partly.** Both collections are checked under their locks. `Unknown` orders are excluded, and open-position account discrepancies are largely invisible. Startup connectivity remains unverified. | **Yes** |
| 7 | Protect saved state from baseline mismatch and unavailable initial cash | **Done for both original cases.** Lines 897–903, 954–961 and 1162 address them. A separate zero-baseline floor-override regression remains. | No for the original cases |
| 8 | Unified restart/day-start reconciliation and confirmed cash | **Partly.** Missing cash blocks entries. Same-day restart repeats day-start retirement, resets modeled profit and accepts potentially stale cash. | **Yes** |
| 9 | Evidence for order, execution, protection and recovery drills | **Partly.** Order and execution logging are much better. Coverage transitions, pending settlement, cash confirmation and recovery evidence remain incomplete. | **Yes** for the affected drills |
| 10 | Restore Analyzer evaluation isolation and verify 3,853 trades | **Partly.** Historical evaluation trading logic appears equivalent to v3. Actual regression remains unverified. | **Yes**, as a regression gate |
| F1 | Settle the final funded Analyzer day | **Partly.** Normal termination now settles the final day. Interrupted runs and unresolved positions are unconditionally settled too. | No. **Funded only** |
| F2 | Persist funded daily results | **Partly.** Ordinary same-day restart restores `dayPnl`. Mode, preset identity and unresolved transactions remain unprotected. | No. **Funded only** |
| F3 | Enforce live funded stuck-account policy | **Partly.** The $400 boundary is implemented. It is also applied on intraday restart and cash recovery, which differs from `funded.py`. | No. **Funded only** |

I would retain the author's full-room evaluation sizing policy. None of the following findings depends on introducing a discretionary sizing reserve.

---

# 2. Execution management

## 2.1 BLOCKER — A late entry fill can leave six micros open indefinitely

**Lines 303–309, 527–534, 571–581, 613–625, 700, 1104–1106.**

This is the most important new defect.

`RequestExit()` requests cancellation of the remaining entry at line 616, then immediately proceeds to submit an exit for the currently reported position.

Cancellation is asynchronous.

Consider a ten-micro entry.

| Event | Actual position | V7 state |
|---|---:|---|
| Four enter | Long 4 | `filledQty=4`, `pen=true` |
| Scheduled exit or Strategy 6 reversal | Long 4 | Requests entry cancellation, submits FPX for four, `pex=true` |
| Remaining six enter before cancellation succeeds | Long 10 | `filledQty=10` |
| FPX fills its four | Long 6 | `exitQty=4`, `pex=true` |
| Six remain correctly protected | Long 6 | No protection failure |
| Next scheduled exit | Long 6 | Suppressed by `!pex` |

At line 579, `TryCompleteTrade()` correctly refuses to complete this trade.

However, nothing releases the completed FPX reservation. Its order is `Filled`, so the rejected/cancelled retry path cannot run either.

I reproduced both relevant execution sequences in memory.

| Sequence following the FPX request | Final ledger |
|---|---|
| Remaining six enter, then FPX exits four | Six open, `pex=true` |
| FPX exits four, then remaining six enter | Six open, `pex=true` |

Both are internally consistent enough to pass the quantity watchdog.

### Patch

Separate the **intention to flatten** from the **outstanding exit order**.

```csharp
private bool exitWanted;

private void RequestExit(string reason)
{
    if (BacktestChain || State != State.Realtime ||
        terminating || !liveStarted)
        return;

    exitWanted = true;

    if (entryTerminalFilled < 0)
    {
        RequestEntryCancellation();
        return;
    }

    if (filledQty != entryTerminalFilled)
        return;

    TrySubmitExit(reason);
}
```

`TrySubmitExit` should implement the ownership and outstanding-order conditions in the next two findings.

Drive the outstanding intention from the watchdog and after relevant order/execution updates.

```csharp
if (exitWanted && !pex && pos != 0)
    RequestExit("remaining position");
```

Clear `exitWanted` only when the trade has reconciled flat.

Also release an individual FPX reservation when that particular order's terminal quantity and executions reconcile, even if the overall trade remains open.

A stalled cancellation requires an independent alarm. A genuinely unprotected partially filled entry needs supervised recovery if cancellation cannot be confirmed. Waiting silently would create another exposure problem.

## 2.2 BLOCKER — An order reported Filled is treated as safe to replace before its execution arrives

**Lines 527–534, 613–625, 1019–1022, 1096–1106.**

`Terminal(OrderState.Filled)` means the order has reached a terminal order state. It does not establish that the execution ledger and strategy position have processed that fill.

V7 recognizes this distinction for entries. Its FPX handling lacks the equivalent reconciliation.

### Failure scenario

1. Missing protection persists beyond fifteen seconds.
2. The watchdog submits an FPX exit for six.
3. `OnOrderUpdate` reports FPX `Filled`, cumulative filled six.
4. The corresponding `OnExecutionUpdate` has not yet run.
5. A watchdog or relevant strategy event sees the old position.
6. Line 617 considers the previous FPX terminal.
7. Line 618 finds no recorded rejection.
8. Another FPX can be requested.

`RequestExit()` does not check `pex` itself.

Whether NinjaTrader suppresses the second managed order is an adapter/platform question. The source permits the competing request.

A similar interval exists when a target or stop becomes filled immediately before a scheduled exit decision.

### Patch

Track each exit attempt independently. Initialize its counters before submission.

```csharp
private int fpxTerminalQty = -1;
private int fpxExecutedQty;
private int exitAttempt;
private string fpxName;
```

Before submitting:

```csharp
if (pex) return;

pex = true;
exitOrder = null;
fpxTerminalQty = -1;
fpxExecutedQty = 0;

fpxName = "FPX" + (++exitAttempt)
    .ToString(CultureInfo.InvariantCulture);
```

Use `fpxName` in the live `ExitLong/ExitShort` calls. Retain `"FPX"` in the Analyzer.

In the live order callback:

```csharp
if (order.Name == fpxName &&
    order.FromEntrySignal == entryName)
{
    exitOrder = order;

    if (Terminal(orderState))
        fpxTerminalQty = filled;

    TrySettleExitAttempt();
}
```

In the execution callback, after validating and accepting the execution:

```csharp
if (o.Name == fpxName)
{
    fpxExecutedQty += quantity;
    TrySettleExitAttempt();
}
```

The settlement condition is:

```csharp
private void TrySettleExitAttempt()
{
    if (!pex || fpxTerminalQty < 0)
        return;

    if (fpxExecutedQty != fpxTerminalQty)
        return;

    pex = false;
}
```

Before any subsequent submission, also require matching strategy/account exposure and no pending protective or platform close operation.

The unique attempt name prevents a late update from a previous FPX attempt from replacing the current order reference.

## 2.3 BLOCKER — Exit quantity is taken from an unverified strategy position

**Lines 615–624, 1107–1118.**

The quantity watchdog compares only:

```csharp
(open ? Position.Quantity : 0) == mine
```

It ignores direction and the account's actual exposure while the strategy is open.

Examples that can pass this test:

| Execution ledger | Strategy position | Account position | Existing check |
|---|---|---|---|
| Long 6 | Long 6 | Flat | Pass |
| Long 6 | Short 6 | Short 6 | Pass |
| Long 6 | Long 6 | Long 10 | Pass |

In the first case, `RequestExit()` can attempt to sell six against an already flat account. In the second, the execution ledger describes the opposite trade.

The account discrepancy check at line 1117 only runs when the strategy and ledger are both flat.

The protection branch can also invoke `RequestExit()` before the discrepancy check runs.

### Patch

Compare signed quantities.

```csharp
private static int SignedQuantity(
    MarketPosition side, int quantity)
{
    if (side == MarketPosition.Long) return quantity;
    if (side == MarketPosition.Short) return -quantity;
    return 0;
}
```

Use this in the watchdog:

```csharp
int strategy = SignedQuantity(
    Position.MarketPosition, Position.Quantity);

int account = SignedQuantity(
    PositionAccount.MarketPosition,
    PositionAccount.Quantity);

int ledger = pos * (filledQty - exitQty);

bool agree = strategy == ledger &&
             strategy == account;
```

For a normal authored exit, after cancellation and any callback settlement:

```csharp
if (strategy == 0 || strategy != account ||
    strategy != ledger ||
    string.IsNullOrEmpty(entryName))
{
    Hold("exit exposure or ownership unresolved");
    return;
}

int q = Math.Abs(strategy);
```

Use a bounded settling period for expected callback sequencing before latching a permanent discrepancy. Block new exit submissions during that interval.

For an emergency where the strategy and account agree but the internal ledger is demonstrably incomplete, require separately established ownership before using the confirmed exposure.

Preserve the existing policy of avoiding automatic intervention against unidentified account positions.

## 2.4 HIGH — The exit throttle and timeout handling remain incomplete

**Lines 527–534, 617–625, 1096–1106.**

The ordinary rejection path is improved. A rejected FPX received while the position is still visibly open normally records `exitFailTime`, and subsequent routine calls respect thirty seconds.

There are four remaining defects.

| Case | V7 behavior |
|---|---|
| `ExitLong/Short` returns null | HOLD, `pex=false`, `exitOrder=null`. The watchdog's explicit retry requires a non-null order. |
| An FPX remains Working or Submitted indefinitely | No independent timeout alarm. |
| Cancellation arrives while `Position` temporarily reports flat | No `exitFailTime` is recorded. A subsequent open position can bypass the throttle. |
| FPX rejection starts platform `StopCancelClose` recovery | There is no platform recovery latch preventing another authored exit. |

The null case is particularly important for a Strategy 6 reversal. The signal has already been consumed at line 699. A healthy protective bracket means the missing-stop path will not retry the ignored exit. The position can remain until its scheduled slot end.

A pending FPX also suppresses the missing-protection HOLD at line 1098. An unresolved exit with no effective stop can therefore remain without a visible alarm.

### Patch

Use separate monotonic clocks for the outstanding attempt and the refusal interval.

```csharp
private readonly System.Diagnostics.Stopwatch exitAge =
    new System.Diagnostics.Stopwatch();

private readonly System.Diagnostics.Stopwatch retryAge =
    new System.Diagnostics.Stopwatch();

private bool platformRecovery;
private bool exitAlarmed;
```

Before submission:

```csharp
if (platformRecovery || pex)
    return;

if (retryAge.IsRunning &&
    retryAge.Elapsed.TotalSeconds < 30)
    return;

exitAge.Restart();
exitAlarmed = false;
```

On cancellation or rejection, record the refusal independently of the current position snapshot.

```csharp
if (orderState == OrderState.Cancelled ||
    orderState == OrderState.Rejected)
{
    retryAge.Restart();

    if (orderState == OrderState.Rejected &&
        RealtimeErrorHandling ==
            RealtimeErrorHandling.StopCancelClose)
        platformRecovery = true;
}
```

In the watchdog:

```csharp
if (pex && !exitAlarmed &&
    exitAge.Elapsed.TotalSeconds >= 30)
{
    exitAlarmed = true;
    Hold("exit unresolved for 30 seconds; check exposure");
}
```

For a null return, retain `exitWanted`, start the refusal clock and establish whether an order actually exists before permitting a retry.

Drive retries from `exitWanted`, with confirmed absence of an outstanding competing order. Elapsed time alone cannot authorize another market exit.

## 2.5 HIGH — `TryCompleteTrade()` fixes the P&L defect, but cancellation can still stall silently

**Lines 516–525, 571–609, 1073–1077.**

### What now works

The central accounting sequence from R83 is fixed.

| Event | Quantity | Price |
|---|---:|---:|
| Entry | 4 | 20,000 |
| Exit | 4 | 19,995 |
| Late entry | 6 | 20,010 |
| Exit | 6 | 20,005 |

V7 produces the following values.

- Weighted entry price of 20,006.
- Weighted exit price of 20,001.
- Gross loss of $100.
- Modeled cost of $20.
- **Total modeled loss of $120.**

I also tested cancellation after four fills in these orders:

- Terminal update, entry execution, exit execution.
- Entry execution, terminal update, exit execution.
- Entry execution, exit execution, terminal update.
- A terminal cancellation callback occurring synchronously inside `RequestEntryCancellation()`.

Each produced one completed four-contract trade with a modeled loss of $48.

The recursive callback case does **not** inherently double-book the trade. The outer call returns immediately at line 580.

### What remains broken

Suppose four enter and those four hit their target before the remaining six enter.

Line 580 calls `RequestEntryCancellation()`, which sets `entryCancelRequested=true`.

If cancellation never completes:

- The ledger remains reserved.
- The strategy position may be flat.
- The quantity watchdog sees zero against zero.
- At thirty seconds, line 1075 suppresses HOLD because cancellation was already requested.
- Line 603 prevents another attempt.

The strategy can remain quietly stranded with a potentially fillable remainder.

A terminal order whose expected executions never arrive also bypasses the entry timeout because line 1073 requires a nonterminal order.

A repeated terminal update following completion introduces another problem. `entryName` remains unchanged, the counters have been cleared, and line 523 can set `pen=true` again for a completed trade.

### Patch

Supervise the reservation itself.

```csharp
private readonly System.Diagnostics.Stopwatch entryAge =
    new System.Diagnostics.Stopwatch();

private bool entryActive;
private bool entryAlarmed;
```

Initialize these before submission.

```csharp
entryActive = true;
entryAlarmed = false;
entryAge.Restart();
```

Replace the entry timeout test:

```csharp
if (entryActive && pen && !entryAlarmed &&
    entryAge.Elapsed.TotalSeconds >= 30)
{
    entryAlarmed = true;
    Hold("entry cancellation or execution unresolved");

    if (entryTerminalFilled < 0)
        RequestEntryCancellation();
}
```

Set `entryActive=false` on confirmed zero-fill cancellation and completed-trade settlement. Ignore repeated entry terminal updates for a retired ledger.

At line 489, additionally require an active submission before restoring the returned reference:

```csharp
if (entryActive && entryOrder == null &&
    entryTerminalFilled < 0)
    entryOrder = placed;
```

Retain the reservation after a failed cancellation until actual reconciliation. Record the cancellation failure separately from the timeout.

## 2.6 HIGH — Execution identity and direction checks are incomplete

**Lines 540–565.**

The execution deduplication condition has two distinct failure modes.

```csharp
if (executionId != null &&
    !seenExecutions.Add(executionId)) return;
```

- A null ID is counted every time.
- An empty ID is counted once, after which distinct executions with empty IDs disappear.

The entry branch checks the signal name without checking its order action.

The exit branch assumes the callback's `marketPosition` always represents the opposite execution direction. That assumption requires confirmation on the selected connection. The supplied reference sources do not establish it.

Also, an exit received before its corresponding entry execution is consumed by the deduplication set and discarded at line 559. It cannot later be reconciled merely by replaying the same ID.

### Patch

Require an identifiable execution and validate the closing action explicitly.

```csharp
if (o == null || o.Instrument != Instrument ||
    string.IsNullOrWhiteSpace(executionId) ||
    quantity <= 0)
{
    Hold("execution identity or quantity unresolved");
    return;
}

bool entering = o.Name == entryName;

OrderAction expected = entering
    ? (pSide > 0 ? OrderAction.Buy
                 : OrderAction.SellShort)
    : (pSide > 0 ? OrderAction.Sell
                 : OrderAction.BuyToCover);

if (o.OrderAction != expected)
{
    Hold("unexpected execution action");
    return;
}

if (!seenExecutions.Add(executionId))
    return;
```

Retain the entry-signal ownership test and the separate session-close exception.

For executions arriving ahead of their prerequisite ledger events, preserve the execution data in a pending collection and reconcile it before releasing the reservation. Record unidentified executions for recovery.

`NOTES.md` establishes that session-close executions can have an empty `FromEntrySignal`. The precise live order name and execution fields still need observation on the demo connection.

---

# 3. Protection and normal OCO behavior

## 3.1 HIGH — The normal target-fill grace period is improved, with two remaining races

**Lines 303–309, 1078–1118, 1042–1049.**

A target fills after a ten-minute trade. Its sibling stop is cancelled before the target execution reaches the ledger.

V6 could submit an emergency exit immediately because the previous execution was already more than twenty seconds old.

V7 starts the discrepancy timer when it first observes insufficient coverage.

**That fixes the ordinary short OCO gap.** If the execution and position settle promptly, the missing stop alone does not trigger an emergency.

Two other paths remain.

### A. Immediate false HOLD after a healthy exit

1. The target execution completes the ledger.
2. `pos` becomes zero.
3. The strategy position becomes flat.
4. `PositionAccount` still reports the previous position.
5. Line 1117 immediately calls HOLD.

The fifteen-second discrepancy timer does not protect this condition.

Similarly, `LiveReady()` can immediately latch HOLD if an ordinary sibling cancellation remains visible when the next signal arrives.

### B. Scheduled exit during target execution

Suppose the target is reported filled at the 11:15 boundary.

Until its execution and position update arrive, the slot-ending code can still request an FPX for the full old position.

The protection grace period has no effect on that path.

### Patch

Track the cumulative reported and executed quantity of each owned closing order, including targets and stops.

```csharp
private sealed class CloseState
{
    public int Reported;
    public int Executed;
    public OrderState State;

    public bool AwaitingExecution
    {
        get { return Reported > Executed; }
    }
}
```

Update `Reported` from the callback's `filled` argument and `Executed` from accepted execution quantities.

Before sending FPX:

```csharp
if (closingExecutionPending ||
    ownedOcoCleanupPending)
    return;
```

Keep `exitWanted` set while waiting. Apply the same bounded settlement interval to the account-position discrepancy following a known closing execution.

Unrelated orders and unexplained exposure still require immediate intervention.

Clear the settlement state only once the execution ledger, strategy position, account position and relevant closing orders agree.

## 3.2 BLOCKER — A stop can still pass at the wrong price or provoke a competing exit

**Lines 1081–1101.**

The new coverage filter correctly improves six things.

- Instrument.
- Stop name.
- Entry signal.
- Closing action.
- Stop-market type.
- Exact remaining quantity.

Three important cases remain.

### A. A catastrophically distant stop passes

Suppose a long fills at 20,000 with a planned stop of 40 ticks.

The intended stop is 19,990.

A working stop for the correct quantity at 18,000 passes the existing test whenever the bid is above 18,000.

So can a zero stop price on a long order if such a snapshot is presented.

The code validates the side of the current market. It never validates the intended risk distance.

### B. A partially filled stop disappears from coverage

A ten-contract stop executes four and remains `PartFilled` with six outstanding.

The position is now six.

Line 1087 excludes the entire stop. Coverage becomes zero. A sufficiently persistent partial execution can result in another market exit competing with the remaining stop.

### C. Excess coverage triggers another closing order

A six-contract position has a stale ten-contract closing stop.

The mismatch is correctly detected. The recovery action at line 1100 requests another six-contract exit without resolving the oversized closing order.

The identification of the problem is correct. The recovery action can aggravate it.

### Patch

Register the intended stop of each entry execution.

```csharp
double expectedStop = Instrument.MasterInstrument
    .RoundToTickSize(
        fillPrice - pSide * pSt * TickSize);

bool priceOk =
    !double.IsNaN(o.StopPrice) &&
    !double.IsInfinity(o.StopPrice) &&
    o.StopPrice > 0 &&
    Math.Abs(o.StopPrice - expectedStop)
        < TickSize * 0.5;
```

`fillPrice` must come from the relevant entry execution. With `PerEntryExecution`, separate fills can legitimately have different stops.

Track a partially filled stop as a closing operation:

```csharp
if (o.OrderState == OrderState.PartFilled)
{
    int remaining = Math.Max(
        0, o.Quantity - o.Filled);

    closingStopPending = remaining > 0;
    continue;
}
```

A pending triggered stop requires execution supervision. It should not be treated as permanently healthy coverage or automatically replaced with a competing market order.

Distinguish excess or dangerous protection from a confirmed shortage.

```csharp
if (covered > Position.Quantity ||
    dangerousClosingOrder ||
    closingStopPending)
{
    Hold("closing orders require reconciliation");
    return;
}

if (confirmedShortage)
    RequestExit("missing protection");
```

Perform this decision after the applicable settlement interval.

I would retain support for `Accepted` stops, subject to verifying their actual acknowledgement and persistence on the connection being tested.

### Timing

The source uses `> 15` on a five-second polling timer. A discrepancy beginning just after an audit may persist for approximately twenty to twenty-five seconds before intervention, depending on scheduling.

Use a monotonic clock, `>= 15`, and initiate the audit on relevant order and execution updates as well as timer events.

Do not interpret the current implementation as a hard fifteen-second maximum.

---

# 4. Startup, restart and cash reconciliation

## 4.1 BLOCKER — Same-day restart repeats the day-start retirement decision

**Lines 915, 952–992, 1070.**

`Reconcile()` correctly distinguishes whether the floor needs advancing.

It does not make that distinction for the retirement decision.

Lines 978–990 run on every successful reconciliation.

Consider an evaluation account.

| Item | Value |
|---|---:|
| Starting balance | $50,000 |
| Floor | $48,000 |
| Intraday cash after loss | $48,800 |
| Remaining room | $800 |

Continuous operation can still trade that day, subject to the ordinary sizing rules.

Restart at 11:25 on the same trading date, and `Reconcile()` selects **REPLACE**.

The same account now has a different terminal decision solely because the strategy restarted.

The equivalent funded example is $399.50 of room reached intraday. Restart immediately selects STUCK, even though the reference tests replacement at the beginning of the next day.

There is a second way to reach the same defect without restarting.

1. An intraday signal encounters unavailable cash.
2. `RefreshLive()` sets `awaitingCash=true`.
3. The timer subsequently calls `Reconcile(botDate)`.
4. Cash becomes available.
5. The day-start retirement tests run again.

### Patch

Determine whether a genuine new day is being processed before updating `lastEodDate`.

```csharp
bool first = lastEodDate == DateTime.MinValue;
bool newDay = !first && date > lastEodDate;

if (date < lastEodDate)
{
    Hold("trading date precedes saved reconciliation");
    return;
}
```

After the necessary balance confirmation and floor update:

```csharp
if (status == "")
{
    if (!Funded && real >= 3000.0 - 1e-6)
        SetStatus("PASSED");
    else if (real <= floorRel)
        SetStatus("FAILED");
    else if (newDay)
    {
        double room = real - floorRel;

        if (Funded && room < StuckRoom)
            SetStatus("STUCK");
        else if (!Funded && room < DeadRoom)
            SetStatus("FAILED");
        else if (!Funded &&
                 room < AbandonBelowRoom)
            SetStatus("REPLACE");
    }
}
```

A genuinely new account needs a separately established initial baseline and floor. An already-used account with missing history needs explicit recovery.

A same-day restart should preserve the already completed day-start decision.

## 4.2 HIGH — Restart while flat changes the next trade's stop and target

**Lines 587, 912, 945, 976, 997–1001.**

V7 loads `lastBal` into `xi` at line 912.

Line 976 then unconditionally replaces `xi` with real profit.

That discards the conservative internal cost calculation on every same-day restart.

### Reproducible example

Use a yardstick of 500, the paid target of $3,025, and the stated actual $1 round-trip cost versus the modeled $2.

The first night trade enters ten micros and exits 404 ticks higher.

| Item | Continuous | Same-day restart |
|---|---:|---:|
| Modeled profit after first trade | $2,000 | $2,000 saved |
| Real profit | $2,010 | $2,010 |
| Profit used for next sizing | $2,000 | $2,010 |
| Next size | 20 | 20 |
| Next stop | **396 ticks** | **397 ticks** |
| Next target | **107 ticks** | **106 ticks** |

I verified the continuous calculation using the supplied Python twin on a synthetic two-trade history.

The restart calculation follows directly from the v7 sizing expressions.

### Patch

Persist modeled and confirmed balances as distinct fields.

```csharp
if (first || newDay)
    xi = real;
else if (savedModelDate == date)
    xi = savedModelProfit;

x = Math.Min(xi, real);
```

Retain a separately confirmed real balance for floor history.

A same-day cash recovery also needs to preserve `xi`. Only reset it at the intended model-reset boundary.

## 4.3 BLOCKER — Positive cash still does not establish a confirmed balance

**Lines 587–598, 935–947, 956–976, 997–1001.**

Missing cash is handled better. A stale positive `CashValue` is still accepted.

Three issues remain from R83.

1. `TryCompleteTrade()` declares terminal status from `xi`.
2. `RecordBalance()` stores modeled profit as balance history.
3. A successful account read has no freshness or commission-settlement requirement.

There is no post-trade `awaitingCash` reservation.

Using the supplied cost assumptions:

| Ten-micro move | Modeled result | Actual net | Remaining issue |
|---|---:|---:|---|
| −396 ticks | −$2,000 | −$1,990 | Line 598 can declare FAILED from the estimate |
| +404 ticks | +$2,000 | +$2,010 | The recorded balance is $10 low |
| +604 ticks | +$3,000 | +$3,010 | Another entry is possible at the paid $3,025 setting |
| +607 ticks | +$3,015 | +$3,025 | Stale cash can conceal reaching the configured target |

The $3,025 setting is the owner's desired trading target. `NOTES.md`, lines 9–18, specifies the evaluation pass at $3,000.

The +604-tick example is particularly important. With a yardstick of 500, a subsequent eligible night signal can request **25 micros with a six-tick target** after the real account has already passed under the supplied rules.

### The trailing-floor problem

The new `Math.Max(eod, real)` calculation recovers the correct $50,010 floor for the +404-tick example when the real confirmed cash is available.

That is an improvement.

It cannot establish the correct floor when cash is stale or transactions occurred during downtime.

For example, with `lastBal=2000` and stale cash still reporting $50,000, the reconciliation can advance the floor to $50,000 and immediately declare FAILED using the stale zero profit.

### Patch

Reserve the account after a completed trade.

```csharp
private const double FirmPassProfit = 3000.0;
private double expectedNet;
private double confirmedProfit;

private static bool Finite(double value)
{
    return !double.IsNaN(value) &&
           !double.IsInfinity(value);
}
```

Before clearing the completed quantities:

```csharp
xi += pnl;

expectedNet += pnl +
    filledQty * (CostPerMicro - actualRoundTurn);

awaitingCash = true;
```

Here `actualRoundTurn` must be established for the connection. The supplied paid-account assumption is $1.

After a fresh account update has been reconciled:

```csharp
if (!Finite(real) ||
    Math.Abs(real - expectedNet) > 0.005)
    return;

confirmedProfit = real;
x = Math.Min(xi, real);
awaitingCash = false;

if (!Funded && real >= FirmPassProfit - 1e-6)
    SetStatus("PASSED");
else if (real <= floorRel)
    SetStatus("FAILED");
```

Remove the execution-estimate terminal assignments at lines 596–598.

Persist confirmed balance history separately. Capture account update sequencing because the relevant cash event can arrive before the final execution callback.

Keep the owner's $3,025 setting in the evaluation target-distance calculation.

A provider-enforced intraday equity liquidation also requires an explicit recovery latch. Subsequent cash alone cannot establish whether the firm has already closed the account.

## 4.4 HIGH — A zero configured baseline silently disables `FloorOverride` on first startup

**Lines 894–909, 955–959. New regression from v6.**

V6 resolved an automatic starting balance before applying the floor override.

V7 moved that resolution into `Reconcile()` but retained the override at its previous location.

With a new state file:

```text
AccountStartBalance = 0
Account CashValue    = 50000
FloorOverride        = 49800
```

At line 904, `startBalance` is still zero. The override is skipped.

`Reconcile()` subsequently discovers $50,000 and saves the default $48,000 floor.

The intended room was $200. The saved room is $2,000.

The supplied rehearsal uses a zero override, so its existing configuration does not trigger this regression.

### Patch

Move override application into `Reconcile()` after resolving the baseline and before any floor or retirement decision.

```csharp
if (FloorOverride > 0)
{
    double f0 = FloorOverride - startBalance;

    if (!Finite(f0) ||
        f0 < -TrailingDrawdown - 1e-6 ||
        f0 > FloorLock + 1e-6)
    {
        stateOk = false;
        Hold("invalid floor override");
        return;
    }

    floorRel = Math.Max(floorRel, f0);
}
```

## 4.5 BLOCKER — Startup can reconcile and save an account that is already exposed

**Lines 913–915, 954–963, 1024–1039.**

When `AccountFlat()` returns false, `StartLive()` latches HOLD and continues into `Reconcile()`.

The latter checks only `pos` and `pen`.

Both are normally zero in a newly started strategy, including when the real account already holds a position.

An exposed account can therefore have its baseline, day-start status and floor saved during a startup refusal.

In addition, this implementation:

```csharp
return !Terminal(st) && st != OrderState.Unknown;
```

explicitly excludes an order in `Unknown` state from the empty-account test.

### Patch

Treat every unresolved order as an obstacle to entry.

```csharp
lock (Account.Orders)
{
    foreach (Order o in Account.Orders)
        if (!Terminal(o.OrderState))
            return false;
}
```

On startup:

```csharp
if (!stateOk || held)
    return;

if (!AccountFlat())
{
    Hold("existing account exposure or unresolved order");
    return;
}

Reconcile(botDate);
```

Also establish that the required price and order connections have completed synchronization before accepting the account snapshot.

`OnConnectionStatusUpdate()` cannot capture a disconnection that was already present before realtime initialization.

Finally, require a reconciled trading date for each live entry.

```csharp
if (!BacktestChain &&
    (date != botDate || date != lastEodDate))
    return;
```

This protects against a secondary-series signal arriving before the primary series has processed a new session.

## 4.6 HIGH — Restart after an interrupted trade still has no durable recovery marker

**Lines 471–490, 593–598, 1129–1177.**

The state file records a completed trade. It does not record that a submission or trade was outstanding.

Consider the following interruption:

1. The strategy submits an entry.
2. NinjaTrader or the machine stops.
3. The entry fills and subsequently closes through a native protective order.
4. NinjaTrader restarts with a flat account and no working orders.

`AccountFlat()` now returns true.

V7 has no durable evidence that a completed transaction is missing from its execution history. A fresh cash reading cannot recover all daily accounting or intervening floor decisions.

### Patch

Persist an outstanding-trade marker before submission.

```csharp
recoveryRequired = true;
pendingSignal = entryName;
pendingTradingDate = date;
SaveState();

if (held || !stateOk)
{
    pen = false;
    return;
}
```

Include those fields in the state format.

At startup:

```csharp
if (recoveryRequired)
{
    Hold("previous trade requires reconciliation");
    return;
}
```

Clear the marker only after confirmed terminal orders, reconciled executions, account flatness, closing-order cleanup and balance settlement.

This is required for R83 drill 15.

---

# 5. Remaining operational defects

## 5.1 HIGH — Watchdog dispatch failures are still silent

**Lines 249–255, 295, 1052–1068.**

V7 correctly checks `terminating` before dispatch and inside the dispatched delegate.

The lock around the first HOLD reason is also correct.

The remaining problems are:

- Line 1056 silently swallows failures of `TriggerCustomEvent`.
- Line 295 calls `LiveWatch()` directly, bypassing `SafeWatch()`.
- Multiple timer callbacks can queue during a stalled dispatcher.
- An already-running callback has no separate run identity.
- The connection callback still calls `Note()`, which writes synchronously to disk.

### Patch

Use `SafeWatch()` at line 295.

Permit only one outstanding timer event.

```csharp
private int watchQueued;

private void WatchTick(object unused)
{
    if (terminating ||
        System.Threading.Interlocked.Exchange(
            ref watchQueued, 1) != 0)
        return;

    try
    {
        TriggerCustomEvent(o =>
        {
            try
            {
                if (!terminating &&
                    State == State.Realtime)
                    SafeWatch();
            }
            finally
            {
                System.Threading.Interlocked.Exchange(
                    ref watchQueued, 0);
            }
        }, null);
    }
    catch (Exception e)
    {
        System.Threading.Interlocked.Exchange(
            ref watchQueued, 0);

        if (!terminating)
            LatchFromWorker("watchdog dispatch: " +
                            e.Message);
    }
}
```

`LatchFromWorker` should publish HOLD under the existing lock and enqueue its reason for logging on the strategy dispatcher.

Set `liveStarted=false` and `validated=false` at termination. Use a per-run token if a strategy instance can be reused.

Add an observable watchdog heartbeat for the rehearsal.

## 5.2 HIGH — State validation still permits dangerous records

**Lines 889–893, 1133–1155.**

The original unreadable-file and baseline-mismatch fixes work for their intended cases.

However, the loader still permits:

- Duplicate keys.
- Missing account identity.
- Missing funded daily-result fields.
- Nonfinite daily P&L.
- Impossible future reconciliation dates.
- An evaluation record being opened in funded mode.

For example:

```text
status=PASSED
status=
```

The second value silently replaces the first.

A `dayPnl=NaN` value also defeats the ordinary daily-cap comparisons at lines 392–393.

### Patch

Reject malformed and duplicate keys.

```csharp
int i = line.IndexOf('=');

if (i <= 0)
    return false;

string key = line.Substring(0, i);

if (d.ContainsKey(key))
    return false;

d.Add(key, line.Substring(i + 1));
```

Require account identity for the current format. Validate finite values, dates, mode and preset identity before making the record writable.

Handle older v3 and v6 records through an explicit migration path.

## 5.3 HIGH — Scheduled exits and early-close guards still depend on the wrong clock or missing bars

**Lines 303–309, 424–435, 1066–1119. Inherited from v6.**

The timer checks order safety. It does not enforce 08:30, 11:15, 14:30 or 15:30 liquidation when primary bars stop arriving.

The entry cutoff uses `sessionEnd - barCt`, even though the order is submitted at the actual current time.

An 11:30 signal arriving at 11:31:30 on a noon close still passes the current checks.

Future timestamps are also accepted because the delay test checks only positive lateness.

### Patch

For live sessions:

```csharp
double age = (nowCt - barCt).TotalSeconds;

if (age < -2 || age > 120)
    return;

if (sessionEnd == DateTime.MinValue ||
    sessionEnd.Date != date.Date ||
    nowCt >= sessionEnd.AddMinutes(-30))
    return;
```

Store the live position's applicable deadline and supervise it in the watchdog.

```csharp
if (pos != 0 && nowCt >= liveExitDeadline)
    RequestExit("scheduled deadline");
```

Use the appropriate playback clock during replay. Verify its time-zone interpretation on the installed build.

## 5.4 MEDIUM — Logging is improved enough to follow orders, although recovery evidence remains incomplete

**Lines 514–515, 545, 590–591, 916–919, 993–994, 1093–1101, 1190–1198.**

The order log is a useful improvement. The execution log should include the order ID and actual order action.

```csharp
Note(string.Format(CultureInfo.InvariantCulture,
    "execution {0} order {1} {2} {3} qty {4} price {5}",
    executionId, orderId, o.Name,
    o.OrderAction, quantity, price));
```

For the failure drills, additionally log changes in:

- Confirmed protective quantity and required quantity.
- The first observed discrepancy and its resolution.
- Signed strategy, account and ledger positions.
- Exit attempt identity, acknowledgement and settlement.
- Expected, observed and confirmed cash.
- Startup recovery requirements.

Line 1099 can claim an exit was requested while the throttle prevents submission. Report the actual outcome of the submission decision.

The startup log can still report `status trading, HOLD`. Give HOLD and waiting states precedence.

---

# 6. Analyzer invariance against v3

## Evaluation mode

**I found no material historical evaluation trading-path difference from v3 for valid settings and ordinary historical processing.**

| Component | Assessment |
|---|---|
| Stochastic implementation | Identical |
| Strategy 6 calculations | Identical |
| VORB and VBreak2 signals | Identical |
| Clock and trading-date calculation | Identical |
| Yardstick | Identical |
| Evaluation size, stop and target arithmetic | Equivalent |
| Historical entry cancellation | Restored to v3 behavior |
| Historical entry execution average | Restored to `o.AverageFillPrice` |
| Historical exit classification | Restored to the v3 treatment of all non-entry executions |
| Historical P&L, floor and account replacement | Equivalent |
| Trade CSV header and formatting | Identical |
| Live timer, account lock and state initialization | Excluded from Analyzer mode |

The important restored sections are lines 506–512 and 629–664.

### Minor remaining differences

1. V3 printed a message when an entry was cancelled or rejected with zero fills. V7 silently releases `pen`.
2. V3 logged the unexplained historical flat reset. V7 performs the reset without that message.
3. V7 conditionally calls `SetProfitTarget` when `tg > 0`. Valid evaluation trades already require `tg >= 1`, making this equivalent.
4. Historical evaluation has additional unused funded-state resets. They do not affect evaluation decisions.

None of these should alter the verified trade CSV.

### Mode barrier

The authored bar-driven entry and exit paths are now appropriately isolated. The guard at line 283 fixes the principal realtime chain-mode concern.

The order and execution callbacks still select the historical branch solely from `BacktestChain` at lines 506 and 541. An unexpected realtime callback could therefore mutate chain bookkeeping even though no authored realtime chain orders should be submitted.

I would add a defensive callback guard:

```csharp
if (BacktestChain && State == State.Realtime)
    return;
```

This is a low-severity addition. It does not change ordinary Analyzer processing.

### Required evidence

Run the original historical regression with:

- `BacktestChain=true`
- `Funded=false`
- `ProfitTarget=3000`
- `ChainStart=2019-11-25`
- Original MNQ history and Analyzer settings

Require exactly **3,853 trades**, with every CSV field matching the v3 reference.

The source comparison gives me good confidence in that result. It does not substitute for running it.

---

# 7. Funded qualification

## 7.1 Final-day settlement works on normal completion

**Lines 252–259, 323, 361–376.**

The final-day call corrects the main R83 omission.

I reran the five-day fixed-one-contract example through the supplied Python `chain` function.

| Day | Daily modeled result | Accumulated profit |
|---|---:|---:|
| 1 | $520 | $520 |
| 2 | $520 | $1,040 |
| 3 | $520 | $1,560 |
| 4 | $520 | $2,080 |
| 5 | $520 | $2,600 |

With zero reserve, Python pays $500 on day five, leaving $2,100.

The v7 normal-completion arithmetic produces the same result.

### Remaining defect — HIGH

`State.Terminated` does not itself establish that the requested historical period completed successfully.

Stopping an Analyzer run midway through a qualifying day can manufacture a payout for an unfinished day. The call also permits an outstanding position.

### Patch

```csharp
private DateTime fundedSettledDate =
    DateTime.MinValue;

private void SettleFundedDay()
{
    if (!BacktestChain || !Funded || !alive ||
        botDate == DateTime.MinValue ||
        fundedSettledDate == botDate ||
        pos != 0 || pen || pex)
        return;

    FundedDayEnd();
    fundedSettledDate = botDate;
}
```

Use this helper at the normal day transition and on termination only when the requested Analyzer range has actually completed.

```csharp
if (completedAnalyzerRange && payoutLog != null)
    SettleFundedDay();
```

The completion flag must come from verified historical-range completion.

## 7.2 Daily-result persistence fixes ordinary same-day restart

**Lines 343, 588–589, 975, 1150–1154, 1163–1165.**

A normal funded version 10 trade earning $320 now saves the day's result.

Restarting later on the same trading date restores the $320, and `FundedSize()` correctly refuses another trade against the $300 cap.

The corresponding loss-cap case also works.

The remaining defects are account-mode identity, preset changes and interrupted transactions.

For example, switching from version 10 to version 5 on the same account changes the profit cap from $300 to $600. The saved record contains no evidence that the original configuration was different.

### Patch

Persist and require:

```csharp
if (savedFunded != Funded ||
    (Funded &&
     savedFundedVersion != FundedVersion))
{
    stateOk = false;
    Hold("saved account mode or funded preset differs");
    return;
}
```

Require finite daily P&L and its trading date.

Also timestamp the daily result from the actual closing executions. `TryCompleteTrade(time)` can be invoked by a later entry cancellation, and lines 586–589 currently mix that callback's date with `botDate`. A delayed cancellation across a trading-date boundary must preserve the realized trade's proper day.

## 7.3 The $400 boundary is correct at a genuine day start

**Lines 349, 984–987. Reference `funded.py`, lines 158–168.**

The Python reference tests account replacement at the start of each day.

I reproduced the boundary cases directly.

| Remaining room | Python next day | V7 live new day |
|---|---|---|
| $399.50 | New account | STUCK |
| $400.00 | Same account | Trading permitted |
| Floor reached | New account | FAILED |

That is the correct live equivalent for the $400 replacement rule.

The same test must be removed from ordinary intraday reconciliation, as described in section 4.1.

The live FAILED comparison also uses `floorRel + 1`, while funded Analyzer completion and Python use the actual floor. A $0.50 positive room can therefore be labeled FAILED during live reconciliation despite remaining above the reference floor.

Use the actual floor for the funded failure comparison, subject to provider-confirmed liquidation status.

## 7.4 Funded arithmetic and preset verification

I compared the supplied `funded.py` chain against an independent translation of the relevant v7 sizing, daily accounting, replacement and payout rules using 3,000 synthetic days per preset number.

| FundedVersion | Compared trades | Compared payouts | Result |
|---|---:|---:|---|
| 0 | 3,496 | 58 | Match |
| 1 | 3,496 | 58 | Match |
| 5 | 3,239 | 71 | Match |
| 10 | 3,716 | 96 | Match |

This supports the funded accounting implementation under the parameter values currently selected by v7.

The separate preset identity problem remains. `funded.py` lines 209–210 contain an empty `VERSIONS` dictionary.

The actual C# presets are:

| Version | Sizing | Profit cap | Loss cap | Reserve |
|---|---|---:|---:|---:|
| 10 | 10% of room, minimum one | $300 | Disabled | $2,000 |
| 5–9 | 10% of room, minimum one | $600 | $1 | $1,000 |
| 0–4 | One micro | $600 | $1 | $0 |

Versions 0 and 1 remain identical. The supplied materials cannot independently verify the advertised annual failure probabilities.

Restrict the property to the supported selections until the original preset-selection output is available.

```csharp
if (Funded &&
    FundedVersion != 0 &&
    FundedVersion != 1 &&
    FundedVersion != 5 &&
    FundedVersion != 10)
    throw new ArgumentException(
        "Unsupported funded preset.");
```

Live payout advice at lines 988–990 should also require at least `PayoutMin` available above the buffer and reserve.

---

# 8. Which drills can proceed now?

The rehearsal configuration is the Simulation connection's **DEMO account**, with multi-provider mode off. It uses automatic starting balance and a $3,000 target, as confirmed by `rehearsal_settings_fp_1_configure.py`, lines 26–62.

| R83 drill | Recommendation now |
|---|---|
| 1. Compile and reproduce baseline | **Proceed** |
| 2. Mode barrier and normal startup | **Proceed on an empty demo account** |
| 3. Timer lifecycle without exposure | **Proceed**, specifically exercise dispatch failure |
| 4. Ownership and lock handling | **Proceed** |
| 5. State-file integrity | **Proceed using disposable state**, expect the identified validation failures |
| 6. Existing positions and orders | Controlled harness or disposable demo after correcting startup reconciliation |
| 7–8. Normal execution and cash behavior | After the execution and cash corrections |
| 9–10. Partial entries, exits and OCO | **Postpone exposed tests** |
| 11–13. Missing protection, rejected orders and timeouts | **Postpone** |
| 14–15. Disconnection and interrupted trades | **Postpone** |
| 16. Balance boundaries | Synthetic tests can proceed |
| 17. Scheduled exits and shortened sessions | After deadline corrections |
| 18. Funded regression | Arithmetic testing can proceed. Qualification remains blocked. |
| 19. Full-settings endurance | **Postpone** |

For the first exposed rehearsal, use `MaxMicros=1`, explicitly verify `Funded=false`, enable `TraceOrders` and retain NinjaScript Output, Control Center logs, Orders, Executions, Positions and account-item history.

The current Simulation connection cannot establish the behavior of the eventual Rithmic or Tradovate connection.

---

# 9. Final assessment

V7 fixes the most important arithmetic defect in v6. It correctly retains the partial-entry ledger and calculates execution-weighted prices. The historical evaluation separation is convincing at source level.

The remaining execution defects are sufficiently concrete that I would correct them before deliberately removing stops, delaying exits or injecting partial fills.

**Required before the order-failure drills:**

1. Retain exit intention through entry cancellation and late fills. Release each FPX reservation after its own execution reconciliation.
2. Prevent competing exits during order-to-execution, protective-order and platform-recovery transitions.
3. Verify signed strategy, account and ledger exposure before submitting exits.
4. Supervise unresolved entries, cancellations, ignored exits and stuck exits independently of the retry throttle.
5. Correct partial-stop handling, intended stop-price validation and normal OCO settlement.
6. Reject unresolved account orders and prevent startup reconciliation against existing exposure.
7. Separate genuine day starts from same-day restart and cash recovery. Preserve the modeled balance.
8. Confirm post-trade cash, separate the $3,000 pass cutoff from the $3,025 trade target, and persist outstanding transaction recovery state.
9. Correct watchdog failure reporting, time-based liquidation and the remaining state-validation defects.
10. Complete the historical 3,853-trade regression and add the evidence needed to judge the failure drills.

**Funded qualification additionally requires** verified final-session completion, validated mode and preset persistence, correctly dated daily accounting, day-start-only STUCK decisions and confirmation of the intended funded preset definitions.

**RESULT: READY FOR DRILLS AFTER FIXES**