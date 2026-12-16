No. | First-review finding | v4 verdict | What remains and when to fix it
----|----------------------|------------|---------------------------------
1 | Missing protective stop | PARTLY RESOLVED | LiveWatch detects some shortages, but counts unacknowledged stops, waits for a bar, ignores shortages during an exit and can mistake normal execution sequencing for lost protection. Must fix before paid.
2 | WaitUntilFlat and account exposure | PARTLY RESOLVED | BookFlat checks the current instrument, but misses other contracts and several outstanding order states. Startup cancellation and flattening are unsafe and unconfirmed. Must fix before paid.
3 | Partial entry fills | PARTLY RESOLVED | A cancelled remainder now clears pen and adjusts pN. An exit before the remaining entry becomes terminal still releases the trade prematurely. A cancellation arriving before its executions introduces another race. Must fix before paid.
4 | Missed trailing-floor update | PARTLY RESOLVED | StartLive attempts the missed update. It can advance lastEodDate without a valid closing balance, skip REPLACE, and use an incorrect balance. Must fix before paid.
5 | Authority and freshness of CashValue | NOT RESOLVED | No reconciliation against executions or fresh account updates. Saving xi as lastBal does not establish the actual balance. Must fix before paid.
6 | Real-time equity breach and full-room sizing | NOT CHANGED, ACCEPTED DESIGN | I accept full-room sizing for this evaluation. No additional reserve is required on that basis. Detect and reconcile a provider-enforced liquidation before allowing another entry. That part must be covered before paid.
7 | Connection loss and recovery | NOT RESOLVED | No connection handler, outstanding-trade recovery or reconciliation after reconnect. The bar-delay check is insufficient. Must fix before paid.
8 | Missing cash and invalid numerical inputs | PARTLY RESOLVED | Startup now holds on unavailable cash. RefreshLive can set HOLD and still permit the current entry. Non-finite inputs and invalid initial state remain possible. Must fix before paid.
9 | Execution identification and accounting | NOT RESOLVED | Still accepts every other execution as an exit, ignores null-order executions, uses the mutable entry average and silently resets an unexplained flat position. Must fix before paid.
10 | Ignored, cancelled and rejected orders | PARTLY RESOLVED | New timeouts detect some problems. They leave unresolved entries outstanding and blindly resubmit exits. Partial entries escape the timeout. Must fix before paid.
11 | False FAILED and REPLACE decisions | PARTLY RESOLVED | RefreshLive now tests real for failure, but execution completion still uses xi, and day-start decisions can use stale x. Distinguish voluntary retirement from confirmed failure. Must fix the unreliable decisions before paid. The terminology alone can wait.
12 | FloorOverride and starting balance | PARTLY RESOLVED | Math.Max prevents a normal override from lowering a saved floor. A changed starting balance still reinterprets that floor, and impossible overrides are accepted. Must fix before paid.
13 | Corrupt state, identity collisions and duplicate instances | PARTLY RESOLVED | Atomic replacement and some validation are useful. Invalid state can be overwritten immediately, account identity is optional, filenames collide, and there is no ownership lock. Must fix before paid.
14 | File failures interrupting trading | PARTLY RESOLVED | Most state operations are caught. The hold logger itself can throw, and validation failure does not prevent subsequent saves. Must fix before paid.
15 | Early-close entries | PARTLY RESOLVED | The common cutoff blocks the ordinary final-bar example. It uses the signal timestamp, allows unknown session ends, and provides no independent early liquidation deadline. Must fix before paid.
16 | Real-time timing divergence | PARTLY RESOLVED | The delay check helps with stale signals. Playback, future timestamps, secondary-series ordering and exits without incoming ticks remain unresolved. Must fix the live timing and rehearsal issues before paid. Exact live fill parity cannot be guaranteed.
17 | Contract rollover | NOT RESOLVED | ActiveContract is unchanged. Verify the installed rollover records and boundary on the intended contract before paid. More extensive automatic metadata validation can wait if the owner performs that check at each roll.
18 | Startup assumptions | PARTLY RESOLVED | Checks tick size and part of the primary-hours name on the first live primary bar. No secondary-hours, quantity-mode, calculation-mode or history validation. Must fix or enforce and verify these settings before paid.
19 | Misleading status and logging | PARTLY RESOLVED | Hold and cancellation messages improve the log. The chart can still say trading during HOLD, some messages claim successful liquidation prematurely, and order evidence is inadequate. Fix the evidence needed for drills before paid. Cosmetic work can wait.
20 | Analyzer mode trading in realtime | PARTLY RESOLVED | TradingAllowed blocks new realtime entries in chain mode. Other realtime processing, including authored exits, remains reachable. Complete the mode separation before paid. The historical cancellation change also needs isolation.

NEW DEFECTS AND REGRESSIONS

I would not enable v4 on the paid account.

I compared the actual v3 and v4 files and confirmed that their diff matches the supplied v3_to_v4.diff. I reviewed the twin, settings, notes and reference sources, and exercised the relevant arithmetic and selected state transitions in memory.

This was a read-only, offline review. I have no NinjaTrader installation, NT8 assemblies, historical datasets or matching Analyzer CSVs in the supplied folder. I could neither compile against 8.1.9.1 nor repeat the 3,853-trade comparison. I distinguish source-level defects from behavior requiring platform confirmation below.

All line numbers below refer to FastPass50K_v4.cs unless another file is named. The C# fragments use 7.3 syntax. They are integration patches, with their necessary surrounding conditions described explicitly.

A. BLOCKER — A HOLD can still submit the entry that caused it.

Lines 241–245, 322–352, 367–378, 711–718, 765–769.

This is the most direct new defect.

Suppose the strategy is trading normally, x is zero, floorRel is −2000, and the yardstick is 544.63.

An eligible night signal arrives. TradingAllowed passes. BookFlat passes. CashValue then returns zero.

RefreshLive calls Hold and returns. It leaves alive true. TryEnter continues because line 352 checks alive without checking held again.

The resulting order is nine micros, with a 435-tick stop and, at the paid target setting, a 677-tick target.

The log can therefore contain these consecutive decisions.

    HOLD: the account's cash value is not available
    entry night long 9 micros ...

This violates the author's hold contract.

Patch the live branch immediately after RefreshLive.

    RefreshLive();

    if (!TradingAllowed(date) || !alive)
        return;

Also validate the sizing result before line 367.

    private static bool Finite(double value)
    {
        return !double.IsNaN(value) &&
               !double.IsInfinity(value);
    }

    // Immediately before allocating a live trade number
    if (!BacktestChain &&
        (!Finite(x) || !Finite(floorRel) ||
         !Finite(room) || !Finite(nn) ||
         !Finite(st) || !Finite(tg) ||
         nn < 1 || nn > Math.Min(40, MaxMicros) ||
         st < 2 || tg < 1 ||
         st > int.MaxValue || tg > int.MaxValue))
    {
        Hold("invalid live sizing inputs");
        return;
    }

Keep the entry authorization and the reservation of the new trade serialized with other live state changes. A second check alone does not solve a concurrent callback changing the state during submission.

Analyzer impact: None, provided the new checks remain inside the live branch.

B. BLOCKER — Rejecting a state file can destroy that very file.

Lines 671–702, 824–862.

StartLive does this in sequence.

1. Initializes a default floor, starting balance and empty status.
2. Attempts to load the existing file.
3. Calls Hold if loading fails.
4. Continues initializing the account.
5. Calls SaveState unconditionally.

Suppose a previously passed account has a file with a damaged date, or a file belonging to ABC-1 is encountered while enabling ABC_1.

The load fails, HOLD is logged, and the original file can immediately be replaced with a syntactically valid file containing fresh or partially loaded values.

Restarting clears the in-memory hold. The evidence needed to repair the account may already be gone.

The atomic File.Replace actually makes the unwanted replacement quite effective.

There is a related problem when Directory.CreateDirectory fails. Execution continues into the rest of startup.

Patch by making successful initialization a prerequisite for all state writes.

    private bool stateUsable;

    // At the beginning of StartLive
    stateUsable = false;

    try
    {
        Directory.CreateDirectory(dir);
    }
    catch (Exception ex)
    {
        Hold("state directory unavailable " + ex.Message);
        return;
    }

    // After establishing statePath
    if (File.Exists(statePath) && !LoadState())
    {
        Hold("invalid state file, original preserved");
        return;
    }

    // Complete identity, baseline and balance validation first.
    // Set this only after those checks succeed.
    stateUsable = true;

At the beginning of SaveState use

    if (!stateUsable || statePath == null)
        return;

LiveDayStart must also require stateUsable.

LoadState should parse into local variables, validate the entire record and then commit the fields together.

Reject duplicate keys, unknown status values, impossible dates, invalid baselines and non-finite floor values. The optional balance fields use NaN as an explicit missing-value marker in v4. Handle that marker deliberately rather than rejecting every newly created record.

A missing file on an existing account still requires a verified floor. An explicit first-account initialization procedure is sufficient for this dedicated deployment.

Analyzer impact: None. These methods are exclusively live.

C. BLOCKER — The new end-of-day logic can declare a profitable account FAILED.

Lines 440–460, 695–700, 720–754.

This is a new interaction between two pieces of code.

At trade completion, line 441 retains the lower of the previous x and the new xi. RecordBalance saves xi.

At day start, EodUpdate can raise the floor using lastBal even when RealProfit is unavailable. LiveDayStart then makes terminal decisions using the old x.

I checked this example in memory.

    Starting balance                       $50,000
    Previous relative floor                −$2,000
    Position                                  10 MNQ
    Winning move                             404 ticks
    Gross profit                           $2,020
    Actual net profit                      $2,010
    Internal net profit xi                 $2,000
    x after line 441                           $0
    Saved lastBal                          $2,000

CashValue is unavailable at the next day boundary.

    New floorRel calculated by v4               $0
    Room calculated using stale x               $0
    Decision                               FAILED

The actual account has $52,010, a $50,010 floor and $2,000 of room.

A smaller winner can generate a similarly false REPLACE.

There is a second failure on restart. If neither lastBal nor eodBal nor real supplies a usable previous balance, line 730 still advances lastEodDate.

A subsequent restart with a valid balance skips the reconciliation permanently.

For example, with a v3-format state file, a previous closing balance of $51,800 and the 544.63 yardstick, that can still produce the original review's 17-micro request instead of nine.

A third failure is that StartLive calls EodUpdate directly. It never applies the day-start REPLACE decision in LiveDayStart.

For a newly started trading day with $800 of room, the paid strategy can therefore submit three night micros instead of retiring the account.

Patch the day transition around a confirmed previous close.

    private void ApplyConfirmedClose(DateTime date,
                                     double previousProfit)
    {
        if (date <= lastEodDate)
            return;

        if (!Finite(previousProfit) || pos != 0 ||
            pen || pex || !BookFlat())
        {
            Hold("day reconciliation incomplete");
            return;
        }

        floorRel = Math.Max(floorRel,
            Math.Min(previousProfit - TrailingDrawdown,
                     FloorLock));

        xi = previousProfit;
        x = previousProfit;
        lastEodDate = date;

        if (status == "")
        {
            if (previousProfit >= ProfitTarget)
                SetStatus("PASSED");
            else if (previousProfit <= floorRel)
                SetStatus("FAILED");
            else if (AbandonBelowRoom > 0 &&
                     previousProfit - floorRel < AbandonBelowRoom)
                SetStatus("REPLACE");
        }

        SaveState();
    }

Call the same reconciliation path from startup and normal day changes.

The argument must be a verified previous closing profit. Current cash is suitable when the account has been flat and has had no intervening transactions since that close. A mid-session balance after today's trading is unsuitable.

If the necessary balance cannot be established, leave lastEodDate unchanged and hold.

Add this live entry prerequisite.

    if (date != botDate || date != lastEodDate)
    {
        Hold("trading day has not been reconciled");
        return;
    }

For the first legitimately new evaluation, initialize the date after confirming the starting balance and initial floor.

Analyzer impact: None. Retain the existing chain logic on lines 283–314 unchanged.

D. BLOCKER — Startup can remove valid protection before confirming liquidation.

Lines 771–800.

BookFlat and LiveWatch address a real problem, but their combination creates a new one.

Suppose FastPass crashes while long ten micros with a valid broker-held stop.

After restart, LiveWatch discovers the position and immediately calls

    Account.CancelAllOrders(Instrument);
    Account.Flatten(new List<Instrument> { Instrument });

If cancellation succeeds and flattening fails, is delayed or encounters a connection interruption, a previously protected position can be left unprotected.

The HOLD message is printed before either operation. It says the position was flattened even if neither request succeeds.

The dedicated-account assumption removes the concern about interfering with another trader. It does not remove this sequencing risk.

A second instance accidentally enabled on the same account can also cancel the first instance's working bracket.

The smallest safe change is to remove the automatic cancel-then-flatten sequence during unidentified startup recovery.

    if (pos == 0 && !pen && !BookFlat())
    {
        Hold("startup exposure or outstanding orders; " +
             "account reconciliation required");
    }

The owner must immediately investigate that hold. An exposed account cannot be left unattended. Preserve existing broker protection during recovery. An automatic liquidation implementation needs its own monitored recovery process with confirmation of both flatness and remaining orders.

BookFlat itself needs expanding.

    private bool BookFlat()
    {
        if (Account == null ||
            Position.MarketPosition != MarketPosition.Flat)
            return false;

        lock (Account.Positions)
        {
            foreach (var p in Account.Positions)
                if (p.MarketPosition != MarketPosition.Flat)
                    return false;
        }

        lock (Account.Orders)
        {
            foreach (Order o in Account.Orders)
            {
                OrderState s = o.OrderState;

                if (s != OrderState.Filled &&
                    s != OrderState.Cancelled &&
                    s != OrderState.Rejected)
                    return false;
            }
        }

        return true;
    }

For this dedicated account, the full-account check is appropriate.

The current whitelist misses CancelPending, CancelSubmitted, Initialized and Unknown. A cancellation request can still lose its race with a fill.

The instrument filter also permits a position left on the previous quarterly contract to coexist with a new entry on the rolled contract.

For example, 20 existing micros plus 40 new micros gives 60 account-wide even though the sizing formula correctly capped the new request at 40.

Perform the startup check after account synchronization, before either series may authorize trading. A transient, clearly identified OCO cleanup can enter a bounded waiting state. Unexplained outstanding orders should produce HOLD.

Analyzer impact: None when restricted to live startup and entry authorization.

E. BLOCKER — Stop coverage is neither timely nor proof of protection.

Lines 71–72, 371, 399–405, 422, 802–811.

There are five separate issues here.

1. Submitted is counted as protection.

A stop submitted to the order system can remain Submitted without becoming an acknowledged broker-held stop.

The same uncertainty applies to TriggerPending and change states. A requested increase in stop quantity may precede acceptance of the increase.

Accepted requires adapter-specific verification. Some providers legitimately leave native protective stops in Accepted.

2. One primary bar is an unreliable acknowledgement deadline.

The first audit can happen nearly a minute after an execution. With missing ticks it can be considerably later.

Conversely, a secondary-series execution immediately before the primary-series callback can satisfy CurrentBars[0] > entryFillBar almost immediately.

A later partial fill gets no separate acknowledgement grace period.

3. Ordinary OCO sequencing can produce a false HOLD.

A target fills. Its sibling stop is cancelled. The stop update reaches the strategy before the target execution changes exitQty.

An intervening primary callback observes coverage zero against the old open quantity and demands another market exit.

Whether that exact callback order occurs on the selected adapter requires testing.

4. A pending exit disables protection auditing.

The condition !pex at line 802 means an ignored or stuck exit can suppress the stop check precisely when it matters.

5. Excess protection and incorrect protection are accepted.

The test is covered < open. A stale 20-contract stop against ten open contracts passes. The price, action and order type are also unchecked.

I would retain the managed SetStopLoss arrangement. The missing element is a reliable audit and recovery process.

For example, the initial qualification of a protective-order update should resemble this.

    private bool acceptedIsNative; // establish in provider drills

    private int ConfirmedStopQuantity(
        Order order, OrderState state,
        int quantity, int filled, double stopPrice)
    {
        if (order == null ||
            order.Instrument != Instrument ||
            order.Name != "Stop loss" ||
            order.FromEntrySignal != entryName ||
            order.OrderType != OrderType.StopMarket ||
            !Finite(stopPrice) || stopPrice <= 0)
            return 0;

        if (pSide > 0 && order.OrderAction != OrderAction.Sell)
            return 0;

        if (pSide < 0 &&
            order.OrderAction != OrderAction.BuyToCover)
            return 0;

        bool confirmed =
            state == OrderState.Working ||
            state == OrderState.PartFilled ||
            (acceptedIsNative && state == OrderState.Accepted);

        return confirmed ? Math.Max(0, quantity - filled) : 0;
    }

Also validate the stop price against the relevant entry execution and authorized distance. With PerEntryExecution there may be different legitimate stop prices for different entry fills.

Use an elapsed-time audit after order and execution events have settled. A minimal timing pattern is

    private readonly System.Diagnostics.Stopwatch coverageGap =
        new System.Diagnostics.Stopwatch();

    private bool CoverageExpired(int open, int covered,
                                 int acknowledgementMs)
    {
        if (open <= 0 || covered == open)
        {
            coverageGap.Reset();
            return false;
        }

        if (!coverageGap.IsRunning)
            coverageGap.Start();

        return coverageGap.ElapsedMilliseconds >=
               acknowledgementMs;
    }

Drive this through a strategy-thread audit scheduled from order and execution updates, plus an independent watchdog. Select the acknowledgement interval from observed provider behavior.

A persistent mismatch must latch HOLD, cancel any outstanding entry remainder, and initiate one coordinated emergency exit. Continue verifying actual exposure and protection while the exit is pending.

Ordinary OCO cleanup that resolves within the acknowledgement interval must produce neither HOLD nor an extra exit.

Analyzer impact: The proposed audit should be entirely live-only. The current dictionary updates are not yet isolated.

F. HIGH — Dictionary keys and callback ordering need an explicit concurrency design.

Lines 68–72, 371, 389–407, 410–449, 802–805.

Dictionary<Order,int> is legal C#.

The supplied sources do not establish that the same Order object, with stable equality and hash behavior, represents every update throughout replacement and reconnection.

If a working stop and its later cancellation are represented by different keys, an old positive quantity can remain in the dictionary.

Using OrderId alone is also insufficient without verifying how the provider changes identifiers during the order lifecycle.

There is a separate concurrency concern. OnOrderUpdate writes the dictionary, OnExecutionUpdate changes the quantities and OnBarUpdate clears or enumerates the dictionary.

NinjaTrader callbacks can occur during order submission. Provider sequencing and Playback behavior also matter. I cannot establish from these files that every callback touching these fields is mutually serialized.

Concurrent mutation during enumeration could throw InvalidOperationException. Reentrant or differently ordered callbacks can produce inconsistent snapshots even without a dictionary exception.

At minimum, protect every dictionary access consistently.

    private readonly object coverLock = new object();

    private void ClearCoverage()
    {
        lock (coverLock)
            stopCover.Clear();
    }

    private void UpdateCoverage(Order order, int quantity)
    {
        lock (coverLock)
            stopCover[order] = quantity;
    }

    private int ReadCoverage()
    {
        lock (coverLock)
        {
            int total = 0;

            foreach (int quantity in stopCover.Values)
                total += quantity;

            return total;
        }
    }

This addresses collection access only.

The complete fix needs consistent snapshots of the trade ledger, an order identity verified on the adapter, and reconciliation against the actual account orders. Marshal recovery decisions onto the strategy thread. Avoid holding a collection lock while calling EnterLong, ExitLong, CancelOrder or account-level order methods.

For rehearsal, log the order ID, signal, object identity, state, quantity and cumulative filled quantity on every protective update.

Analyzer impact: Guard the entire live coverage mechanism with !BacktestChain. This removes the new dictionary work from historical processing.

G. BLOCKER — Partial cancellation can release an entry before all its executions arrive.

Lines 393–398, 415–431, 448–449.

The ordinary sequence of four executions followed by cancellation of a ten-contract entry is better handled than before.

The following sequence still fails.

    Entry request                         10
    Entry executions received              4
    Protective exit executions             4
    Remaining entry quantity               6
    Entry terminal update             pending

Line 431 treats the trade as closed. Line 448 clears pen and the execution ledger. The remaining six can still fill.

There is also a new failure sequence.

    Entry cancellation reports filled = 4
    Entry execution callback has not arrived
    OnOrderUpdate sets pen = false
    pos is still zero

The strategy has relinquished its local reservation before accounting for the fill. BookFlat may catch the exposure, but its snapshot is not guaranteed to be current.

Use a terminal entry quantity independent of the requested quantity.

    private int terminalEntryQty = -1;
    private double entryValue;
    private Order liveEntryOrder;

Before live submission, initialize those fields.

    terminalEntryQty = -1;
    entryValue = 0;
    liveEntryOrder = null;

In the live order callback use

    if (order.Name == entryName)
    {
        liveEntryOrder = order;

        if (orderState == OrderState.Filled ||
            orderState == OrderState.Cancelled ||
            orderState == OrderState.Rejected)
        {
            terminalEntryQty = filled;
            pen = filledQty != terminalEntryQty;
        }
    }

In the live entry execution branch use

    entryValue += price * quantity;
    filledQty += quantity;
    epx = entryValue / filledQty;

    pen = terminalEntryQty < 0 ||
          filledQty != terminalEntryQty;

And make the completion test explicit.

    private bool LiveTradeComplete()
    {
        return terminalEntryQty > 0 &&
               filledQty == terminalEntryQty &&
               exitQty == filledQty;
    }

Run a centralized completion routine from both callbacks. When an exit executes before the entry becomes terminal, request cancellation of the unfilled entry remainder and keep the reservation until the terminal update and all executions have been reconciled.

Handle the zero-fill terminal case separately.

The unexplained flat-position reset at lines 257–260 must preserve the live ledger and initiate reconciliation. Otherwise the improved completion logic can still be bypassed.

Also deduplicate execution IDs and validate exit direction and ownership. The documented empty FromEntrySignal on a platform session-close execution needs its own recognized path.

Analyzer impact: This must be a separate live branch. The current cancellation change already violates strict Analyzer isolation, as discussed below.

H. BLOCKER — The two-minute timeout can create a second exit request and leave a late entry outstanding.

Lines 371, 381–387, 406–407, 812–821.

These are two-bar counters. They do not measure two elapsed minutes.

A secondary-series submission close to a primary-bar transition can time out sooner than two minutes. Missing data can postpone a timeout indefinitely.

Entry timeout:

    pen = false;
    Hold(...);

The outstanding entry has not been cancelled. It can fill after the strategy has entered HOLD.

The condition filledQty == 0 also exempts a permanently outstanding partial entry.

Exit timeout:

    pex = false;
    ExitPosition();

This sends another exit without establishing whether the previous exit is working, rejected, cancelled or partially filled.

Managed-order rules may suppress or modify the repeated request. That behavior cannot serve as the safety mechanism. A late execution combined with another exit creates a possible over-close or reversal, particularly during recovery.

There is no HOLD on the exit-timeout path.

Patch the timeout policy around independent elapsed-time measurements.

    private readonly System.Diagnostics.Stopwatch entryAge =
        new System.Diagnostics.Stopwatch();

    private readonly System.Diagnostics.Stopwatch exitAge =
        new System.Diagnostics.Stopwatch();

    private bool entryTimeoutHandled;
    private bool exitTimeoutHandled;

Start the appropriate stopwatch immediately before submission. Reset each handled flag for its new request.

In a strategy-thread watchdog use

    if (pen && !entryTimeoutHandled &&
        entryAge.Elapsed.TotalSeconds >= 120)
    {
        entryTimeoutHandled = true;
        Hold("entry acknowledgement timeout");

        if (liveEntryOrder != null && terminalEntryQty < 0)
            CancelOrder(liveEntryOrder);
    }

    if (pex && !exitTimeoutHandled &&
        exitAge.Elapsed.TotalSeconds >= 120)
    {
        exitTimeoutHandled = true;
        Hold("exit unresolved; verify remaining exposure");
    }

Do not clear pen or pex solely because time has passed.

Track the actual exit Order and retain the exit intent. Retry only after confirming the preceding request is terminal, the actual remaining position is known, and no competing closing order can execute.

Remove Math.Max(1, filledQty - exitQty) from the live exit branch. An inconsistent zero or negative quantity requires reconciliation.

Two minutes is also much too long to wait for a missing protective stop. The protection watchdog needs a separate, shorter, rehearsed deadline.

Keep StopCancelClose enabled. A rejection can cause NinjaTrader itself to stop and close the strategy, so a subsequent authored retry cannot be assumed.

Analyzer impact: None if these timers and order references are live-only.

I. BLOCKER — The balance history still cannot authorize another trade reliably.

Lines 440–460, 695–717, 722–737.

RecordBalance saves xi, which includes the $2 modeled cost. Under the stated commission schedule, actual realized profit is normally one dollar per completed micro higher than this estimate.

That is conservative for sizing when the starting balance and execution ledger are accurate. It is unsuitable as an authoritative closing balance.

A concrete paid-settings example is ten micros earning 604 ticks.

    Gross profit                          $3,020
    Actual net profit                     $3,010
    Internal estimate                     $3,000
    Configured profit target              $3,025

The firm threshold in NOTES.md is $3,000. The strategy permits another trade even with perfectly current cash.

The owner deliberately chose a $25 target cushion. I would preserve that cushion in the target calculation and introduce a separate hard entry cutoff at the firm's confirmed pass threshold.

Otherwise the strategy can risk an evaluation that has already achieved its objective.

There is a similar problem after a normal loss. A ten-micro, 396-tick stop gives an internal loss of $2,000 and an actual net loss of $1,990. Calling that evaluation voluntarily retired is consistent with the author's stated objective. Calling it a confirmed broker failure is inaccurate.

For live accounting, maintain a separate expected balance.

    private double expectedNet;
    private bool awaitingCash;
    private const double ActualRoundTurn = 1.00;
    private const double FirmPassProfit = 3000.00;

Seed expectedNet from a verified flat balance.

Before resetting the completed trade quantities use

    expectedNet += pnl +
        filledQty * (CostPerMicro - ActualRoundTurn);

    awaitingCash = true;

After a fresh, commission-inclusive flat-account update use

    private bool ConfirmNet(double real)
    {
        if (!Finite(real) || !Finite(expectedNet) ||
            Math.Abs(real - expectedNet) > 0.005)
            return false;

        awaitingCash = false;
        x = real;

        if (real >= FirmPassProfit)
            SetStatus("PASSED");
        else if (real <= floorRel)
            SetStatus("FAILED");

        return status == "";
    }

Block new live entries while awaitingCash is true. Retain the account-update sequence or timestamp because a valid account update can arrive before the final execution callback.

Record confirmed profit in the live balance history. Remove the live terminal decisions based solely on xi.

This requires establishing CashValue semantics on the chosen provider. If it does not report commission-inclusive realized cash reliably, use a reconciled execution ledger and verified account statements.

Replacing CashValue with another account field without verifying its semantics would leave the same underlying problem.

Analyzer impact: Preserve the existing x, pnl, retirement and target calculations in chain mode.

J. HIGH — Data delay and session cutoff can suppress valid rehearsal entries and permit ill-timed live decisions.

Lines 329–340, 465–500, 504–515, 622–660.

The current data-delay check does not latch a HOLD. It rejects the individual signal. The signal may already have been consumed by the calling strategy.

DateTime.Now uses the computer clock. Historical Playback running in State.Realtime can therefore reject every otherwise valid signal as delayed.

A timestamp ahead of the computer clock is accepted because negative delays are never rejected.

On the stated Central-time installation, the conversion between local time and Chicago time is otherwise reasonable.

The regular signal schedule is more favorable than the generic timing risk might suggest. I checked its actual boundaries.

    Last ordinary night signal             07:45 CT
    Last possible open signal              10:17 CT
    Last midday signal                     14:00 CT

Consequently, an ordinary two-minute delay alone does not carry those signals past their normal entry windows.

The early-close issue remains.

With a noon session end, an 11:30 signal passes the strict less-than-30-minute comparison even if it arrives at 11:31:30. A 12:00 signal correctly fails.

VORB normally initializes sessionEnd before VBreak2 on the same primary callback. That ordering is sound. Strategy 6 can run separately, and an unknown or previous-session value must not authorize an entry.

Use a clock appropriate to the execution environment and validate actual submission time.

    DateTime nowCt;

    if (NinjaTrader.Cbi.Connection.PlaybackConnection != null)
    {
        DateTime replay =
            NinjaTrader.Cbi.Connection.PlaybackConnection.Now;

        nowCt = TimeZoneInfo.ConvertTime(
            DateTime.SpecifyKind(replay, DateTimeKind.Unspecified),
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
        Note("no entry: signal timestamp outside allowed age");
        return;
    }

    if (sessionEnd == DateTime.MinValue ||
        sessionEnd.Date != date.Date ||
        nowCt >= sessionEnd.AddMinutes(-30))
    {
        Note("no entry: session cutoff or unknown session");
        return;
    }

Validate the Playback clock's timezone on the installed build during rehearsal.

Also check the current slot window using nowCt, and make session initialization a prerequisite of secondary-series authorization.

The 30-minute entry buffer is reasonable as an intentional conservative rule. It is not an exit deadline. Add a monitored live liquidation deadline before the actual session close. Retain NinjaTrader's automatic 30-second session-close facility as backup.

Analyzer impact: None. Leave the existing historical timestamps and missing-final-minute convention intact.

K. HIGH — Startup validation can run after the first eligible entry.

Lines 196–224, 248–263, 324–350, 789–801.

The new tick-size and trading-hours checks run inside LiveWatch on the first realtime primary callback.

The secondary callback at line 251 returns earlier. An eligible night signal can reach TryEnter before those new checks have run.

The actual string "CME US Index Futures ETH" from NOTES.md passes the current Contains test. I see no reason to expect a false hold from that exact string.

However, the check is case-sensitive, can reject a differently named equivalent template, and accepts any custom name containing the same substring.

It does not check the secondary series.

The more consequential missing startup check is SetOrderQuantity. The sizing arithmetic limits the requested quantity, but an incompatible platform quantity setting can undermine that assumption.

Move configuration validation to live initialization before trading is enabled.

    private bool liveValidated;

    private bool ValidateLiveSettings()
    {
        if (BarsArray.Length < 2 ||
            BarsArray[0].TradingHours == null ||
            BarsArray[1].TradingHours == null)
            return false;

        string primary = BarsArray[0].TradingHours.Name;
        string secondary = BarsArray[1].TradingHours.Name;

        return Math.Abs(TickSize - 0.25) < 1e-9 &&
            Calculate == Calculate.OnBarClose &&
            SetOrderQuantity == SetOrderQuantity.Strategy &&
            StopTargetHandling ==
                StopTargetHandling.PerEntryExecution &&
            string.Equals(primary, "CME US Index Futures ETH",
                          StringComparison.OrdinalIgnoreCase) &&
            string.Equals(primary, secondary,
                          StringComparison.OrdinalIgnoreCase);
    }

Require liveValidated in TradingAllowed. Set it only after the configuration, account synchronization, state initialization and account checks succeed.

Log cashRanges.Count, history.Count, s6c.Count and priorRanges.Count. For the intended 300-day installation I would require at least 20 usable cash ranges, 120 VORB sessions, 20 secondary bars and a prior VBreak2 range, or explicitly acknowledge an intentionally incomplete deployment.

The twin intentionally accepts ten cash ranges. Keep its historical minimum unchanged.

Analyzer impact: None when invoked only for live initialization.

L. HIGH — File replacement improves durability, but file failure can still interrupt recovery.

Lines 676–700, 849–862, 875–884.

File.Replace(tmp, statePath, null) is valid .NET syntax. A null backup filename is allowed.

The same-directory temporary file is a reasonable improvement over direct replacement.

Remaining problems include the fixed temporary filename, lack of an exclusive instance lock, changed starting balances, and the narrow exception handler in Note.

An UnauthorizedAccessException while writing the log can escape from Hold itself.

Patch the logging block.

    if (liveLogPath != null)
    {
        try
        {
            File.AppendAllText(liveLogPath,
                line + Environment.NewLine);
        }
        catch (Exception ex)
        {
            Print("FastPass50K log unavailable " + ex.Message);
        }
    }

Validate the saved baseline before changing it.

    if (AccountStartBalance > 0 && startBalance > 0 &&
        Math.Abs(startBalance - AccountStartBalance) > 0.005)
    {
        Hold("configured and saved starting balances differ");
        return;
    }

Validate FloorOverride against the permitted absolute account floor range before applying Math.Max.

Use a unique temporary filename.

    string tmp = statePath + "." +
        Guid.NewGuid().ToString("N") + ".tmp";

Acquire a retained FileStream with FileShare.None on an account-specific lock file before loading state. Dispose it during State.Terminated.

Use a stable account identity including the provider, and migrate existing state explicitly. A filename sanitized only by replacing punctuation cannot distinguish all account names.

Analyzer impact: None. Acquire the lease only for live instances.

M. HIGH — A disconnect can defeat every new bar-based safeguard.

Lines 248–263, 389–461, 787–822.

This is an inherited defect made more significant by the new reliance on LiveWatch.

If order connectivity fails while data continues, account information and stop updates can become stale.

If market data fails, LiveWatch itself stops receiving its expected trigger.

At minimum, latch the live entry hold when either required connection is lost.

    protected override void OnConnectionStatusUpdate(
        ConnectionStatusEventArgs update)
    {
        if (BacktestChain || State != State.Realtime)
            return;

        if (update.Status != ConnectionStatus.Connected ||
            update.PriceStatus != ConnectionStatus.Connected)
        {
            held = true;

            TriggerCustomEvent(o =>
                Hold("required connection interrupted"), null);
        }
    }

Filter the events to the required account and data connections if multiple connections are present. Make held volatile if it is written from a separate callback context, and coordinate the rest of the state through the strategy thread.

The existing Hold helper should also be adjusted to retain the reason when the flag was set before the queued callback.

A successful reconnect must not release HOLD automatically. Verify account exposure, outstanding orders, executions, balance, floor and protective coverage before restart.

Persist an outstanding-trade marker before a live order is submitted and clear it only after confirmed reconciliation. An interrupted trade should force a recovery check on the next enable.

Analyzer impact: None.

N. MEDIUM — The live display contradicts the hold state.

Lines 701–702, 753–754, 765–769, 794–820, 886–890.

The chart still displays trading whenever status is empty. That includes held accounts.

Two log messages make premature claims that a position has already been closed or flattened.

Use operating states that distinguish requests from confirmed results.

    private string OperatingStatus()
    {
        if (status != "") return status;
        if (held) return "HOLD " + holdReason;
        if (awaitingCash) return "WAITING FOR CASH";
        if (!alive) return "INACTIVE";
        if (pex) return "EXIT PENDING";
        if (pen) return "ENTRY PENDING";

        return pos != 0 ? "IN POSITION" : "TRADING";
    }

Use this in ShowStatus and the startup/day messages. Guard optional chart drawing when ChartControl is null.

Log EXIT REQUESTED before submission, EXIT ACKNOWLEDGED when observed, and FLAT CONFIRMED after execution and account reconciliation.

Use Central timestamps including milliseconds. Include order IDs, execution IDs, requested and filled quantities, order state, error code, comment, confirmed balance and coverage.

The supplied demo runs from the Strategies window. The live log and Control Center evidence are particularly important there.

Analyzer impact: None for the live display and live logging changes.

COMPILE AND API CHECK

I found no definite C# 7.3 syntax error in the supplied v4 changes.

The following is my offline assessment of the named interfaces. The installed NinjaScript compiler remains the authority for the exact 8.1.9.1 build.

Interface or operation | Assessment
-----------------------|-----------
PositionAccount.MarketPosition, line 773 | Expected NT8 strategy API. It concerns actual account exposure on the instrument. It does not establish account-wide flatness or synchronization.
Account.Orders, lines 774–782 | Expected NT8 account collection. Locking during enumeration is appropriate. Order-state filtering and instrument scope need correction.
Account.CancelAllOrders(Instrument), line 795 | Expected account API signature. The safety problem is issuing an unconditional cancellation before confirmed liquidation.
Account.Flatten(new List<Instrument> { Instrument }), line 795 | Expected collection-based account API usage. Returning from the call does not prove a completed flatten.
Bars.TradingHours.Name, line 799 | Expected bars API. The primary callback context is appropriate. Validate the resolved template on both series.
File.Replace(tmp, statePath, null), line 859 | Valid .NET call. Replacement can still fail on unsupported storage, access restrictions or competing writers.
Dictionary<Order,int>, line 72 | Legal generic type. Stable logical order identity across callbacks and replacements needs verification.
CurrentBars[0] in OnExecutionUpdate, line 422 | Syntactically reasonable. Its observed value and synchronization with the primary callback need platform testing. It is unsuitable as an elapsed-time clock.
OrderState values on lines 401–403 and 779–780 | No obvious invalid enum member. Their interpretation as confirmed protection or settled cancellation is the problem.
OnOrderUpdate and OnBarUpdate | The sources do not establish sufficient serialization or ordering guarantees for the new shared mutable state.

Both source files declare the same FastPass50K class in the same namespace. Do not install v3 and v4 simultaneously as separate compiled NinjaScript files under those names. Use an isolated installation or replace the installed source during the controlled compilation test.

STRATEGY ANALYZER INVARIANCE

I inspected every changed region in the diff. The signal implementations, slot constants, sizing equations, historical day logic and ordinary completed-trade arithmetic are unchanged.

There is one definite historical behavior change and several unnecessary historical side effects.

v4 lines | Change | Analyzer assessment
---------|--------|--------------------
67–74 | Additional live fields | No trading effect by themselves.
244–245 | TradingAllowed | Historical eligibility remains unchanged in State.Historical. Realtime entry prohibition is desirable.
263 | LiveWatch | Properly excluded from chain mode.
328–340 | Book, clock and session guards | Properly inside the live branch.
371 | Submission bar and dictionary reset | Runs historically. No ordinary trading effect, but unnecessary. Guard it.
384 | Exit submission bar | Runs historically. No ordinary trading effect. Guard the additional assignment.
393–398 | Entry cancellation handling | DEFINITE BEHAVIOR CHANGE. Positive-filled cancellation now clears pen and changes pN in historical mode. Zero-fill diagnostics also changed.
399–405 | Protective dictionary updates | Runs historically. No intended historical use. Guard it.
422 | Entry fill bar | Runs historically. Preserve historical entryTime assignment and guard only the new field.
449 | RecordBalance | Properly excluded from chain mode.
671–754 | Startup, balance history and day reconciliation | Live-only through existing callers.
765–862 | Hold, BookFlat, LiveWatch and state management | Live-only through existing callers.

The historical cancellation difference is real even if the supplied 3,853-trade dataset never exercises that event.

The v3 cancellation behavior should remain literally intact inside the chain branch.

At the beginning of OnOrderUpdate, after the null check, use

    if (BacktestChain)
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

Then implement the improved live order handling below that branch.

Make the other additions conditional.

    if (!BacktestChain)
    {
        entrySubmitBar = CurrentBars[0];
        entryFillBar = -1;
        ClearCoverage();
    }

    pex = true;

    if (!BacktestChain)
        exitSubmitBar = CurrentBars[0];

    if (filledQty == quantity)
    {
        entryTime = time;

        if (!BacktestChain)
            entryFillBar = CurrentBars[0];
    }

At the top of OnBarUpdate, complete the chain-mode barrier.

    if (BacktestChain && State != State.Historical)
        return;

Use State == State.Historical in the chain branch of TradingAllowed as well. Verify the accidental-live-enable behavior on a simulated account, including a historical position open at the transition.

I find no evidence that v4 intentionally changes the standard 3,853-trade path. I cannot certify equality until the corrected version produces the same CSV.

ASSESSMENT OF THE FULL-ROOM DESIGN

I withdraw the recommendation to reserve additional evaluation room solely to prevent an otherwise terminal loss.

The original example remains arithmetically correct.

    Yardstick                               125
    Night quantity                           40
    Stop                                     96 ticks
    Stop-price loss                      $1,920
    Actual commission                       $40
    Two additional adverse ticks             $40
    Total loss                           $2,000

Under the supplied evaluation rules, the account ends. Leaving $40 before slippage has little practical value to this strategy.

I found no evidence in the supplied evaluation terms that the full-room policy alone creates a consequence worse than losing that evaluation. A gap can produce a larger realized loss, but the supplied materials do not establish additional personal liability.

The separate risks are duplicate exposure, an orphaned order, reversal after a competing exit, or another entry after the firm has already liquidated or passed the account. Those remain defects regardless of the chosen risk budget.

DEMO FAILURE DRILLS

Run these in order. Use isolated simulation accounts or Playback throughout. Correct the deterministic defects above before performing unattended order-failure drills.

For every drill retain the strategy log, NinjaScript Output, Control Center Log, Orders, Executions, Positions and the account balance history. Enable TraceOrders for the rehearsal.

The supplied Simulation account is useful for ordinary operation. Provider-specific tests must also be repeated on a demo environment representative of the intended Rithmic or Tradovate connection. A simulated test that cannot reproduce an event remains unverified.

1. Compile and reproduce the historical baseline.

Platform action:
Compile the corrected source in NinjaTrader 8.1.9.1. Run the identical MNQ Analyzer test covering the original dates, data, settings and contract configuration. Use the original historical ProfitTarget of 3000.

Required evidence:
No compiler errors. Exactly 3,853 trades. Compare every CSV field against v3, including account number, times, direction, quantity, prices, exit reason, balance, floor, yardstick, stop and target ticks.

No live state or account log should be created by the Analyzer run.

2. Verify the mode barrier and actual paid configuration.

Platform action:
On an isolated demo account, deliberately attach BacktestChain=true and reach realtime. Repeat with a historical position still open at transition if possible.

Then configure the intended live settings.

    BacktestChain                         false
    AccountStartBalance                   50000
    ProfitTarget                           3025
    FloorOverride                             0
    MaxMicros                                40
    CostPerMicro                              2
    Bars                                      1 Minute, Last
    History                                 300 days
    Trading hours                           Instrument ETH
    Calculation                             On bar close
    Order quantity                          Strategy
    Stop/target handling                   Per entry execution

Required evidence:
No live order from chain mode. The live startup shows the correct account, contract, tick size, point value, both trading-hours templates, usable history counts, actual cash, floor, room and operating state.

The existing demo configuration uses zero and 3000 for the starting balance and target. Rehearse the paid values separately.

3. Exercise startup validation and false holds.

Platform action:
Enable the valid configuration normally. Repeat with RTH hours, inadequate history, an incompatible quantity setting and an intentionally incorrect calculation setting.

Enable just before a 59-minute bar closes.

Required evidence:
Valid ETH configuration reaches TRADING without a false HOLD. Invalid configurations cannot submit an order from either series. The reason for refusal is explicit.

No entry occurs before startup validation has completed.

4. Test account ownership and restart while exposed.

Platform action:
On a disposable demo account, create a small existing position with a valid protective bracket. Restart FastPass. Repeat while flat with a working entry, with a cancellation pending, and with exposure in the preceding MNQ contract.

Attempt to enable a second FastPass instance on the same account.

Required evidence:
HOLD identifies the exposure or conflicting instance. No additional entry is submitted. The existing protective stop is preserved during recovery. Any intended liquidation is explicitly confirmed by the account becoming flat and the outstanding orders reaching terminal states.

The second instance cannot manage or overwrite the first instance's account state.

5. Test state-file integrity.

Platform action:
While disabled, preserve a copy of the demo state. In separate runs, truncate it, remove a mandatory key, introduce conflicting duplicate keys, give it another account identity, change the starting balance, and supply an impossible floor.

Test an inaccessible state directory and a locked replacement file.

Required evidence:
HOLD on every unresolved condition. Original invalid files remain available for diagnosis. No automatic reset to a fresh floor. No live order.

An ordinary restart preserves the floor and terminal status exactly. A smaller FloorOverride cannot lower the floor.

6. Establish a normal long and short execution baseline.

Platform action:
Use Playback segments with known signals or wait for genuine demo signals. Initially use a small quantity cap. Obtain a long and short entry and exercise all three slots before restoring the intended cap.

Required evidence:
One entry reservation per signal. The requested quantity is respected. Each entry execution receives the correct native stop and target, with the expected action, price and quantity.

The sum of acknowledged stop quantities equals actual open quantity.

Normal exits leave no working orphan order. The log and account executions agree exactly. No false coverage HOLD occurs.

7. Test the actual cash and commission behavior.

Platform action:
Complete winning and losing trades at known prices and quantities on the intended provider's demo system. Observe account-item updates before and after executions and while flat.

Use a test harness or controlled callback replay to delay, freeze and invalidate the cash reading.

Required evidence:
Identify which account field represents realized commission-inclusive cash, its update timing and its relationship to the statement.

Where the stated $1 round-turn charge applies, actual net profit exceeds the modeled $2-cost result by exactly $1 per completed micro, assuming execution prices agree.

No new entry while the balance is unresolved. Specifically reproduce missing cash during TryEnter. The HOLD message must never be followed by a submitted entry from that signal.

8. Test partial entries and cancellation races.

Platform action:
Use a simulator or controlled execution harness that can provide deterministic partial fills. Request ten and exercise these sequences.

    Fill 4, then fill 6.
    Fill 4, then cancel 6.
    Cancellation reports 4 before the execution callback.
    Fill 4, exit 4, then cancel the remaining 6.
    Fill 4, exit 4, then deliver a late entry fill.

Required evidence:
The weighted entry price matches actual executions. Protection covers each received fill. No trade reservation is released prematurely.

The cancelled remainder cannot leave pen permanently true. A late fill is managed and attributed to the original trade. No duplicate entry or second account assumption occurs.

9. Test partial exits and normal OCO sequencing.

Platform action:
Fill ten. Execute a partial target for four. Observe stop resizing or the remaining per-execution brackets. Repeat with a partial stop execution and with target execution immediately around a one-minute bar boundary.

Required evidence:
Six open contracts have six contracts of effective remaining protection. No false HOLD due to brief normal OCO cancellation or resize sequencing.

The final exit is booked once, with the correct weighted exit price and ten round-turn commissions. The account ends flat.

10. Deliberately remove or degrade protection.

Platform action:
On a small demo position, cancel the protective stop. Repeat by removing one of several per-execution stops. In a controlled test, delay stop acceptance and simulate an acknowledged stop with incorrect price, action or excess quantity.

Repeat while an exit request is pending.

Required evidence:
The strategy detects the discrepancy within its rehearsed elapsed-time deadline, including periods without primary bars.

HOLD is latched. Any entry remainder is addressed. Exactly one coordinated recovery exit is initiated when required.

The final evidence is confirmed flatness and no dangerous outstanding orders. A message claiming that an exit was sent is insufficient.

11. Exercise rejected and ignored orders.

Platform action:
Use simulator rejection controls or a controlled test adapter to generate a rejected entry, rejected stop, rejected target, rejected market exit and an ignored managed-order submission.

Do not induce these conditions on an evaluation account.

Required evidence:
Capture the actual StopCancelClose behavior, including any strategy termination and platform-generated close.

A rejected entry leaves no exposure. A protective-order rejection cannot leave an unattended position. An ignored exit cannot remain silently pending forever.

No competing authored exit is submitted while NinjaTrader's automatic recovery is active.

12. Exercise the timeout machinery.

Platform action:
Delay an entry acknowledgement beyond the configured deadline. Repeat with a partially filled entry, a delayed exit, a partially filled exit and a late execution immediately after the timeout.

Repeat with no incoming one-minute bars.

Required evidence:
Timeouts follow elapsed time. HOLD prevents replacement entries. Outstanding entry quantities remain reserved until resolved.

An exit timeout does not blindly submit a second market order. The actual remaining account position controls recovery. No reversal occurs.

13. Interrupt connections independently.

Platform action:
Disconnect the data feed while leaving order connectivity available where the test environment allows. Repeat with the order connection interrupted, then with both interrupted.

Perform these tests while flat, with an entry pending and with an open protected position.

Where supported, let a broker-held stop execute during the interruption.

Required evidence:
The required connection loss produces HOLD. No delayed signal enters after reconnection.

The log establishes which protective orders remained broker-held, which executions were recovered, the resulting account quantity and confirmed cash.

No unexplained flat reset. No automatic resumption without reconciliation and the owner's restart.

14. Test logging and persistence failure during a position.

Platform action:
After confirming an entry and its protection, make the test log unavailable. In a separate run prevent state replacement. Complete the trade.

Required evidence:
Logging failure produces a fallback diagnostic without preventing execution accounting or position management.

State failure blocks subsequent entries while the existing position remains managed. No unhandled exception disables the strategy. The previous valid state remains recoverable.

15. Verify timed exits, secondary-series ordering and early closes.

Platform action:
Replay ordinary sessions across 08:30, 11:15, 14:30 and 15:30 CT. Exercise a 59-minute decision with a missing final primary minute. Replay a shortened session and its final half-hour bucket.

Test signal delays below and above two minutes, a future timestamp and accelerated Playback.

Required evidence:
Ordinary exits complete by their intended deadlines within verified execution latency. Playback does not reject healthy signals merely because its calendar differs from today's date.

The missing-minute behavior is understood and logged. A shortened session permits no entry after the actual cutoff. The account becomes flat before the early close, with NinjaTrader's automatic close available as backup.

The session-close execution is accounted for correctly even when FromEntrySignal is empty.

16. Verify overnight floor recovery and retirement decisions.

Platform action:
Use controlled account balances and preserved test states. Run each case continuously across the session boundary and again after stopping the strategy before the boundary and restarting afterward.

    Prior closing balance      Expected floor
    $50,000                    $48,000
    $51,800                    $49,800
    $52,010                    $50,010
    $52,500                    $50,100

Then test decreasing balances after the floor has risen, $999 of day-start room, exactly $1,000 of room, and unavailable cash at the boundary.

Reproduce the ten-micro, 404-tick winner described above.

Required evidence:
Continuous operation and restart give the same floor and account decision. The floor never decreases or exceeds $50,100.

The profitable example retains approximately $2,000 of room and does not become FAILED. A missing balance cannot advance the reconciliation date.

The $51,800 example produces nine night micros at a 544.63 yardstick, with the correct $49,800 floor.

17. Test pass, voluntary retirement and provider liquidation.

Platform action:
Use controlled balances immediately below and above $53,000 and $53,025. Exercise a nearly exhausted account and a simulated provider-enforced equity liquidation.

Restart each terminal account.

Required evidence:
The strategy respects the agreed firm pass cutoff and the separate $3,025 target calculation. No subsequent order risks a confirmed pass.

A near-floor voluntary retirement is recorded accurately. A confirmed liquidation remains latched even if a subsequent balance reading changes.

Every terminal status survives restart. No new simulated account is created by live mode.

18. Verify rollover and run the final full-size rehearsal.

Platform action:
Inspect the installed MNQ rollover collection. Test the evening before the effective roll, the first session of the new trading date and both contract selections.

Then run the corrected strategy at the intended 40-micro cap on the representative provider's demo environment across multiple complete sessions, including a restart.

Required evidence:
Only the intended active contract can authorize an entry. Previous-contract positions and orders block new exposure.

Every submitted, executed and outstanding quantity reconciles with the dedicated account. Every open contract has confirmed protection. No unexplained HOLD, duplicate trade, lost execution or balance discrepancy remains.

The owner can determine the exact operating state and reason for every refusal from the log.

FINAL ASSESSMENT

v4 makes meaningful improvements to restart handling, auditability and basic account checks. The normal sizing calculation remains sound under the supplied assumptions.

The most serious remaining problems are the entry that bypasses its own HOLD, destructive state-file recovery, false terminal decisions at day boundaries, unidentified partial-fill exposure, unconfirmed stop coverage and blind exit resubmission.

These are actionable source-level defects. Several can be reproduced without relying on unusual provider behavior. I would correct them before beginning the unattended failure rehearsal, then require the historical comparison and provider-specific drills before enabling a paid evaluation.

RESULT: NOT READY