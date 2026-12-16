I would not enable this build on the paid evaluation account. The most serious defects concern protection after an execution, recovery after a restart, and the balance used to authorize another trade.

I reviewed all the supplied files, read-only and offline. I also exercised the sizing arithmetic and selected callback sequences in memory. The NinjaTrader behavior references below are based on the NT8 NinjaScript API, the supplied strategy sources and NOTES.md. I distinguish confirmed code defects from provider-dependent risks. The patches use C# 7.3 syntax and NT8 APIs, but I could not compile or run them against NinjaTrader in this environment. They are review patches for integration and testing.

1. BLOCKER — A cancelled protective stop can leave a live position completely unprotected.

   FastPass50K.cs lines 152–163, 345–355, 366–377.
   src_ref/OpenVORB.cs lines 66–84, 373–423.

   Scenario. A 10-micro entry fills. NinjaTrader submits the stop and target. The stop is subsequently cancelled by the broker, manually cancelled, or removed during an order reconciliation. The position remains long. FastPass neither notices the missing stop nor requests an emergency exit. It can remain exposed until the slot ends.

   The same problem occurs if only six of ten contracts have working protection after partial fills.

   Why. I am sure the strategy ignores every protective-order update. SetStopLoss configures managed protection that NinjaTrader submits in response to entry executions. It does not establish an atomic, already-acknowledged stop before the entry fills. StopTargetHandling.PerEntryExecution can produce several separate protective orders. RealtimeErrorHandling.StopCancelClose normally handles rejections, but an order cancellation is not necessarily a rejection.

   The original VORB source contains protective-order recovery logic that was omitted from FastPass. Its exact implementation cannot simply be copied because it uses ByStrategyPosition.

   Patch. Add a separate emergency interlock. The following helper is also used in subsequent findings.

       private volatile bool held;
       private bool riskClosing;

       private void Hold(string reason)
       {
           held = true;
           Log("FastPass50K HOLD " + reason, LogLevel.Error);
       }

       private void StopForRisk(string reason)
       {
           Hold(reason);
           if (State == State.Realtime && !riskClosing)
           {
               riskClosing = true;
               CloseStrategy("FP_RISK");
           }
       }

   Change the live return at line 237 to

       return State == State.Realtime && !held && status == "";

   Track stop coverage by individual Order, using the values passed into OnOrderUpdate.

       private readonly Dictionary<Order, int> stopCover =
           new Dictionary<Order, int>();

       private void RecordStop(Order order, OrderState state,
           int quantity, int filled)
       {
           if (order.FromEntrySignal != entryName ||
               order.Name != "Stop loss") return;

           bool working = state == OrderState.Working ||
                          state == OrderState.PartFilled;

           stopCover[order] = working
               ? Math.Max(0, quantity - filled) : 0;
       }

       private void AuditStop()
       {
           int open = filledQty - exitQty;
           if (open <= 0) return;

           int covered = 0;
           foreach (int q in stopCover.Values) covered += q;

           if (covered != open)
               StopForRisk("protective stop quantity mismatch");
       }

   Clear the dictionary for each new entry and call RecordStop from OnOrderUpdate. Schedule AuditStop on the strategy thread after execution and order updates have settled, with a short, bounded acknowledgement deadline and a watchdog independent of one-minute bars. Check the action, stop price and instrument too.

   Do not immediately flatten on an ordinary OCO cancellation while its sibling's execution is still arriving. Establish whether this provider reports valid native stops as Accepted or Working before deciding which states count as protection.

   The emergency close itself requires confirmation. A disconnected platform cannot guarantee that it succeeds.

2. BLOCKER — WaitUntilFlat does not establish that the evaluation account is flat.

   FastPass50K.cs lines 150–163, 212–215, 249–253, 313–355, 639–674.
   rehearsal_settings_fp_1_configure.py lines 35–44.

   Scenario. NinjaTrader crashes while the account holds 20 MNQ contracts. After restart, FastPass reconstructs no historical trades because BacktestChain is false. Its new strategy position is flat. An entry signal submits another 30 contracts. The account can reach 50 micros, with the new strategy managing only its own 30.

   An old working GTC entry or stop creates a similar problem even when the account initially appears flat.

   Why. I am confident about the NT8 distinction between the strategy Position and the actual account position. StartBehavior.WaitUntilFlat concerns the strategy's calculated position and startup synchronization. It does not adopt existing account exposure or guarantee that no other orders exist. EntriesPerDirection with UniqueEntries is also not an account-wide quantity limit.

   Patch. For this dedicated evaluation account, require an empty account before startup and before every new entry.

       private bool FlatBook()
       {
           if (Position.MarketPosition != MarketPosition.Flat)
               return false;

           lock (Account.Positions)
               foreach (var p in Account.Positions)
                   if (p.MarketPosition != MarketPosition.Flat)
                       return false;

           lock (Account.Orders)
               foreach (var o in Account.Orders)
               {
                   OrderState s = o.OrderState;
                   if (s != OrderState.Filled &&
                       s != OrderState.Cancelled &&
                       s != OrderState.Rejected)
                       return false;
               }

           return true;
       }

   At startup, after account synchronization, and at the beginning of the live branch in TryEnter, use

       if (!FlatBook())
       {
           Hold("account has exposure or outstanding orders");
           return;
       }

   Require explicit reconciliation before releasing this hold. Do not automatically adopt or cancel unidentified orders. Combine this with the exclusive account ownership in finding 13 and the connection checks in finding 7.

3. BLOCKER — Partial entry fills can permanently corrupt pen, pos and the trade ledger.

   FastPass50K.cs lines 249–253, 345–348, 358–400, 417.

   Scenario A. An entry for ten fills four, then the remaining six are cancelled. OnOrderUpdate receives Cancelled with filled equal to four. Line 370 ignores it. Line 390 never clears pen because four is less than ten.

   Slot exits can still execute, but until a tracked exit closes the position, pen remains incorrectly true. If the position subsequently disappears outside the tracked execution path, the recovery condition at line 249 is also disabled by pen.

   Scenario B. Four contracts fill and their protective stop executes before the other six entry contracts finish filling. Line 400 considers the trade closed because exitQty equals filledQty. Line 417 clears everything while the original entry can still be working. A new signal can now submit another entry. A late original fill may be attributed to the wrong trade or ignored.

   Why. These are confirmed state-machine defects. NT8 can report separate entry executions, protective executions and terminal order updates. A partially filled order may finish in Cancelled state with a positive cumulative filled quantity.

   Patch. Track the terminal entry quantity independently of the requested quantity.

       private int terminalEntryQty = -1;
       private double entryValue;

   At submission, before calling EnterLong or EnterShort, reset both fields.

       terminalEntryQty = -1;
       entryValue = 0;

   Replace the entry cancellation logic in OnOrderUpdate with

       if (order.Name == entryName &&
           (orderState == OrderState.Filled ||
            orderState == OrderState.Cancelled ||
            orderState == OrderState.Rejected))
       {
           terminalEntryQty = filled;
           pen = filledQty != terminalEntryQty;

           if (filled == 0 && filledQty == 0)
               pen = false;
       }

   In the entry execution branch use

       entryValue += price * quantity;
       filledQty += quantity;
       epx = entryValue / filledQty;
       pen = terminalEntryQty < 0 ||
             filledQty != terminalEntryQty;

   Centralize trade completion in a helper called from both callbacks. Its completion condition must include

       if (terminalEntryQty <= 0 ||
           filledQty != terminalEntryQty ||
           exitQty != filledQty)
           return;

   If an exit occurs while the remainder of the entry is working, cancel that remainder using the tracked entry Order and wait for its terminal update. Keep the trade reserved until all related executions and outstanding orders are accounted for. A partially filled, cancelled entry also requires recalculating the achievable target or explicitly accepting a smaller winning trade.

4. BLOCKER — A restart can skip the trailing-floor update and almost double permitted size.

   FastPass50K.cs lines 254, 274–305, 639–674, 691–708.
   twin.py lines 77–81, 194–197.

   Scenario. Yesterday's account closes at $51,800. The saved relative floor is still −$2,000. NinjaTrader is stopped before the next trading session and restarted during that session.

   Historical processing has already advanced botDate to today's date. LiveDayStart was suppressed during historical processing. StartLive loads yesterday's floor and never calls LiveDayStart. The first realtime bar has the same botDate, so NewBotDay does not run again.

   Using the reported yardstick of approximately 544.63, the result is:

       Correct floor                 $49,800
       Loaded floor                  $48,000
       Correct room                   $2,000
       Incorrect room                 $3,800
       Correct night quantity              9
       Incorrect night quantity           17

   The same defect can skip REPLACE or FAILED at the start of a day.

   Why. This follows directly from the code. Another confirmed failure occurs when LiveDayStart returns because pos is nonzero or RealProfit is unavailable. NewBotDay has already advanced botDate, so the operation is never retried that day.

   Patch. Make a successfully reconciled trading date mandatory for every entry.

       if (!BacktestChain &&
           (lastEodDate != date || botDate != date))
       {
           Hold("trading-day reconciliation incomplete");
           return;
       }

   Remove the unconditional initialization at line 670. For a genuinely new evaluation, explicitly initialize lastEodDate after confirming its starting balance and floor. For an existing evaluation, reconcile the saved date during StartLive and retry incomplete reconciliation on subsequent primary bars.

   Use a dedicated function for applying a verified previous closing balance.

       private void ApplyVerifiedClose(DateTime date, double closeCash)
       {
           if (date <= lastEodDate || !FlatBook()) return;
           if (!Finite(closeCash) || closeCash <= 0) return;

           double prior = closeCash - startBalance;

           floorRel = Math.Max(floorRel,
               Math.Min(prior - TrailingDrawdown, FloorLock));

           lastEodDate = date;

           if (prior >= ProfitTarget)
               SetStatus("PASSED");
           else if (prior <= floorRel)
               SetStatus("FAILED");
           else if (prior - floorRel < AbandonBelowRoom)
               SetStatus("REPLACE");

           SaveState();
       }

   Finite is defined in finding 8. Apply the function only to a confirmed previous close. On a mid-session restart, today's cash may include today's trading. Using it as yesterday's close can incorrectly raise the floor. Multiple missed sessions require the intervening closing balances or the firm's confirmed current floor. The current balance alone cannot reconstruct the highest previous EOD balance.

5. BLOCKER — CashValue is treated as authoritative and current without establishing either property.

   FastPass50K.cs lines 328–340, 405–428, 663–703.
   NOTES.md lines 31–35.

   Scenario. Ten micros are bought with a $500 yardstick. A timed exit earns 607 ticks per micro.

       Gross profit                   $3,035
       Actual profit at $1 per micro  $3,025
       Internal estimate              $3,015

   The actual account is now at $53,025. If CashValue still reports $50,000 when the next signal arrives, RefreshLive sets x to zero. Neither its pass check nor the previous execution's estimate detects the pass. The strategy can risk another $2,000 on an account that has already passed.

   Conversely, a temporarily elevated cash reading can permanently latch PASSED. A stale high balance at LiveDayStart can incorrectly raise the floor. An adapter reporting a static starting cash value or a balance excluding fees can corrupt every subsequent calculation.

   Why. I am confident that account-item updates and strategy executions are separate NT8 update mechanisms. I cannot establish offline what CashValue means or how quickly it updates on this particular Lucid Rithmic or Tradovate connection. The Simulation connection is insufficient evidence.

   Math.Min(xi, real) helps when a loss is known internally and the cash reading still predates it. It does not solve the winning-trade case or establish the correctness of either input.

   Patch. Maintain a separate expected net balance using actual executions and the contracted commission. Block further entries after every completed trade until an authoritative account update reconciles.

       private double expectedNet;
       private bool awaitingCash;

       private const double ActualRoundTurn = 1.00;

       private bool ConfirmCash(double real)
       {
           if (!Finite(real) || !Finite(expectedNet) ||
               Math.Abs(real - expectedNet) > 0.005)
               return false;

           awaitingCash = false;
           x = real;

           if (real >= ProfitTarget)
               SetStatus("PASSED");
           else if (real <= floorRel)
               SetStatus("FAILED");

           return status == "";
       }

   Seed expectedNet from a verified flat balance at startup. Before clearing filledQty at the end of a trade, add

       expectedNet += pnl +
           filledQty * (CostPerMicro - ActualRoundTurn);
       awaitingCash = true;

   Require a fresh account update and ConfirmCash before another entry. Handle updates that arrive before the execution callback by retaining their timestamps or sequence numbers. Remove live terminal decisions based solely on xi at lines 419–428.

   If the provider does not supply a reliable commission-inclusive balance, use a separately reconciled execution ledger and verified account statements. Do not substitute NetLiquidation or RealizedProfitLoss without establishing its actual semantics on that connection.

   The owner's specific concern has a reassuring answer under the stated assumptions. With correct starting cash, complete actual fills and exactly $1 round-turn commission, the internal calculation is conservative.

       Actual net profit = xi + $1 × completed micros
                           since the last accurate reset

   Slippage is already present in the actual execution prices used at lines 402–405. Charging $2 internally subtracts another dollar per contract compared with Lucid.

   For example, ten micros earning 609 ticks produce xi of $3,025 and actual profit of $3,035. The resulting balance is $53,035.

   Therefore, the $2 cost estimate alone cannot produce PASSED below $53,000. However, the current implementation can still do so through an incorrect xi seed or incorrect execution accounting. If xi starts $50 too high, that same example produces an actual balance of $52,985 while the strategy declares PASSED. The $25 cushion does not cover arbitrary reconciliation errors.

6. BLOCKER — The strategy cannot detect a real-time equity breach and can budget right up to the loss limit.

   FastPass50K.cs lines 331–343, 402–429, 682–705.
   NOTES.md lines 10–15.

   Scenario. With a $125 yardstick, the night slot requests 40 micros with a 96-tick stop.

       Stop-price loss                   $1,920
       Actual round-turn commission         $40
       Remaining room at that price         $40
       Two more ticks of slippage           $40
       Final loss                        $2,000

   Two ticks through the stop reach the evaluation floor. A gap can do considerably worse. Equity can also touch the floor before a later fill or recovery leaves the realized account balance above it.

   Why. The code never monitors intratrade equity. It examines profit after completed exits and at selected account refreshes. Lucid enforces its floor on real-time equity according to NOTES.md. NT8 stop-market orders do not guarantee a fill at the stop price.

   Patch. Add a separate live risk reserve. For example, the following reserves another four ticks per micro plus $1. This is an illustrative safety margin that requires rehearsal.

       double room = x - floorRel;
       double reserve = BacktestChain ? 0.0 :
           1.0 + Math.Min(40, MaxMicros) * 4.0 * TickSize * pv;

       room -= reserve;
       if (!Finite(room) || room <= 0) return;

   Use the reduced room in both the quantity and stop-distance calculations. A descending search over candidate quantities can reserve only the amount needed for the candidate size.

   Also consume the provider's verified real-time equity updates. The protective comparison should be equivalent to

       private void CheckEquity(double equity)
       {
           if (!Finite(equity) || equity <= 0) return;

           if (equity <= startBalance + floorRel)
           {
               SetStatus("FAILED");
               StopForRisk("equity reached account floor");
           }
       }

   Wire this to the confirmed provider equity field on the strategy thread, with a separate pre-breach emergency threshold. A detected breach must remain latched even if equity subsequently recovers.

   No client-side patch can guarantee survival of a sufficiently large gap or a disconnected broker. The firm's risk engine remains decisive.

7. BLOCKER — A lost connection and reconnection have no reconciliation procedure.

   FastPass50K.cs lines 142–220, 233–253, 366–429, 639–708.

   Scenario. The entry fills after an order connection is interrupted but before the local strategy receives the execution. Alternatively, the stop executes while disconnected and the client misses the corresponding execution. On reconnection, market data resumes with stale pos, pen, pex, xi or floorRel.

   The strategy may suppress all future trades, submit a duplicate entry, or accept a flat-position reset without booking the loss.

   Why. There is no OnConnectionStatusUpdate handler, no reconnect-specific account reconciliation and no persisted outstanding-trade record. NT8 behavior depends on ConnectionLossHandling and provider reconnection behavior. I cannot establish which executions and order updates will replay on these providers.

   Patch. Explicitly stop authorizing entries on loss of either required connection.

       protected override void OnConnectionStatusUpdate(
           ConnectionStatusEventArgs update)
       {
           if (BacktestChain || State != State.Realtime) return;

           if (update.Status != ConnectionStatus.Connected ||
               update.PriceStatus != ConnectionStatus.Connected)
               held = true;
       }

   Filter the event to the actual account and market-data connections if multiple unrelated connections are present.

   On reconnection, keep the hold until account positions, working orders, execution history, confirmed cash, protection and the trading date have been reconciled. Do not clear it simply because Connected was reported. Persist the outstanding trade identity and filled quantities, or require manual recovery whenever a restart interrupted an active trade.

   Review the platform's configured ConnectionLossHandling explicitly. Neither automatic recalculation nor continued execution supplies the missing account ledger.

8. HIGH — Missing cash can cause invalid order parameters or a permanent silent shutdown.

   FastPass50K.cs lines 330–350, 663–689, 691–705.

   Scenario A. AccountStartBalance is 50000 and CashValue temporarily returns zero during startup. RealProfit returns NaN. StartLive stores NaN in xi and x while alive remains true.

   At a later signal, CashValue becomes valid. Math.Min(NaN, real) is still NaN. The checks nn < 1, st < 2 and tg < 1 all evaluate false for NaN. The code can reach the integer conversion and managed order calls with invalid parameters.

   Scenario B. CashValue becomes unavailable during an ordinary RefreshLive. Line 685 sets alive to false. No later successful refresh restores alive. Even LiveDayStart fails to restore it. The chart continues to say trading.

   Scenario C. With AccountStartBalance equal to zero, a missing initial cash value can become the stored starting balance. Subsequent valid cash cannot repair startBalance during that enable.

   Why. All three follow directly from the C# control flow and floating-point rules. The exact result of submitting the invalid quantity is platform-dependent.

   Patch.

       private static bool Finite(double v)
       {
           return !double.IsNaN(v) && !double.IsInfinity(v);
       }

   Validate the baseline before applying an override or saving state.

       if (!Finite(startBalance) || startBalance <= 0)
       {
           Hold("invalid starting balance");
           return;
       }

   Do not initialize xi until a verified balance is available. A transient missing reading should enter a pending reconciliation state, without permanently changing the terminal account state.

   Immediately before line 345 add

       if (!Finite(x) || !Finite(floorRel) ||
           !Finite(nn) || nn < 1 || nn > Math.Min(40, MaxMicros) ||
           !Finite(st) || !Finite(tg) ||
           st < 2 || tg < 1 ||
           st > int.MaxValue || tg > int.MaxValue)
           return;

   After successful reconciliation, explicitly restore alive only when status is empty and there is no other hold.

   Also reject non-finite persisted numbers. Checking cash > 0 alone admits positive infinity and potentially inappropriate provider sentinel values.

9. HIGH — The execution classifier can lose executions, misprice entries and erase a loss.

   FastPass50K.cs lines 249–253, 379–417.
   NOTES.md lines 25–29.

   Scenario. A position is closed by the platform at session close. Its execution has no associated Order, or the position becomes flat before FastPass processes the final execution. Line 383 discards the execution or line 252 erases the accumulated quantities. xi never receives the closing P&L.

   Another scenario is an old entry execution arriving after entryName has changed. While a new position is open, line 398 treats that old entry as an exit.

   Why. I am sure the code accepts every non-entry execution while pos is nonzero, ignores executionId and orderId, and uses the mutable Order.AverageFillPrice. NT8's OnExecutionUpdate guidance favors the passed execution values when processing partial fills, particularly where provider event ordering is uncertain. Whether this Lucid connection produces null-order session exits or out-of-order callbacks requires rehearsal.

   The supplied Analyzer observation establishes that FromEntrySignal can be empty. It does not establish that every unrelated execution is a valid exit.

   Patch. Accumulate entry value from price and quantity as in finding 3. Track processed execution identities and validate exit direction and attribution.

       private readonly HashSet<string> seenExecutions =
           new HashSet<string>();

   In the live execution branch, before committing the execution,

       if (string.IsNullOrEmpty(executionId))
       {
           Hold("execution without identity");
           return;
       }

       string key = orderId + "|" + executionId;
       if (!seenExecutions.Add(key)) return;

   For a non-entry order use a check such as

       bool closingSide = o != null &&
           (pos > 0 && o.OrderAction == OrderAction.Sell ||
            pos < 0 && o.OrderAction == OrderAction.BuyToCover);

       if (!closingSide || exitQty + quantity > filledQty)
       {
           Hold("unmatched execution");
           return;
       }

   Match the current entry signal, registered protective orders or the tracked market exit. Handle the verified platform session-close execution separately, including the null-Order case if observed.

   Replace the silent reset at lines 249–253 with

       if (pos != 0 && Position.MarketPosition == MarketPosition.Flat)
       {
           Hold("flat position requires execution reconciliation");
           return;
       }

   Perform that check after pending execution events have settled. Preserve the unfinished ledger until the missing P&L has been reconciled. A manually flattened account can also disagree with the strategy's Position, so monitor account-level position updates as well.

10. HIGH — Ignored orders can leave pen or pex set forever. Rejected exits do not reliably retry.

   FastPass50K.cs lines 163–164, 345–377, 464–468.

   Scenario. EnterLong is ignored by a managed-order rule or startup restriction. No accepted order follows, but pen was set before submission. All future entries are blocked.

   Similarly, ExitLong can be ignored while pex remains true. A cancelled Strategy 6 reversal exit clears pex, but s6pos has already changed. The same signal is consumed and the reversal exit is not necessarily retried until the scheduled slot exit.

   A rejected exit is more serious. The comment at line 376 promises another attempt at the next bar close, while StopCancelClose can stop the strategy immediately.

   Why. NT8 managed-order methods can ignore submissions. OnOrderUpdate can also occur during the submission call. A submitted order, accepted order, working order and executed order are distinct states. RealtimeErrorHandling.StopCancelClose normally cancels strategy orders, attempts to close the strategy position and stops the strategy following a rejection.

   Patch. Capture the return value without overwriting state already changed by callbacks.

       Order submitted = side > 0
           ? EnterLong(0, pN, entryName)
           : EnterShort(0, pN, entryName);

       if (!BacktestChain && submitted == null && pen)
           Hold("entry submission requires reconciliation");

   For exits, remove the artificial minimum quantity of one and retain the exit intent.

       private bool exitWanted;

       private void RequestLiveExit()
       {
           exitWanted = true;
           if (pex || pos == 0) return;

           int q = filledQty - exitQty;
           if (q <= 0)
           {
               Hold("exit quantity mismatch");
               return;
           }

           pex = true;
           Order submitted = pos > 0
               ? ExitLong(0, q, "FPX", entryName)
               : ExitShort(0, q, "FPX", entryName);

           if (submitted == null && pex)
               Hold("exit submission requires reconciliation");
       }

   Retry a confirmed cancellation only after checking remaining exposure and outstanding exit orders. Clear exitWanted after confirmed flatness. Track submission acknowledgements with a bounded timeout and enable TraceOrders during rehearsal.

   Keep StopCancelClose enabled until a replacement rejection-handling implementation has actually been tested. Changing it to IgnoreAllErrors would remove an existing safety mechanism.

11. HIGH — FAILED and REPLACE can be false terminal decisions even with normal order execution.

   FastPass50K.cs lines 405–428, 682–715.
   twin.py lines 128–133, 194–197.
   README.md lines 22–24.

   Scenario. The ten-micro example with a 396-tick stop loses $1,980 before commissions. The internal loss is $2,000. The real Lucid loss is $1,990. FastPass permanently writes FAILED while the account still has $10 of room.

   Similarly, a real $50 remaining at the day boundary produces FAILED because DeadRoom is $60, even though the firm has not necessarily closed the account.

   A temporary cash reading showing only $900 of room at day start can also produce an irreversible REPLACE.

   Why. The execution-based failure allowance of one dollar and the $60 dead-room threshold intentionally reproduce the twin's simulated account retirement rules. These thresholds are not identical to Lucid's actual failure rule. A conservative internal estimate makes the distinction larger.

   Patch. Separate a voluntary retirement from a confirmed firm failure.

       private void CheckConfirmedStatus(double real, bool dayStart)
       {
           if (!Finite(real) || status != "") return;

           double room = real - floorRel;

           if (real >= ProfitTarget)
               SetStatus("PASSED");
           else if (room <= 0)
               SetStatus("FAILED");
           else if (dayStart && room < AbandonBelowRoom)
               SetStatus("REPLACE");
           else if (room < DeadRoom)
               Hold("insufficient operating room");
       }

   Apply this only after cash reconciliation, and retain any previously confirmed equity-breach latch. Keep the twin's existing account retirement logic inside BacktestChain.

   Also note the intentional $25 difference between the firm's $3,000 pass threshold and the configured $3,025 threshold. With the current configuration, trading at a confirmed balance between $53,000 and $53,024.99 is permitted by the strategy. If Lucid considers the evaluation passed immediately at $53,000, implement a separate $3,000 hard entry cutoff while retaining $3,025 as the desired target price.

12. HIGH — FloorOverride and changing AccountStartBalance can silently lower the actual floor.

   FastPass50K.cs lines 647–671, 765–773.

   Scenario. FloorOverride is set to 48000 during the first enable. Several days later, the saved floor has risen to 49800. The owner restarts using the same settings. Line 665 overwrites the saved floor with 48000, restoring $1,800 of fictitious room.

   Another scenario is a state file originally initialized using AccountStartBalance equal to zero and a different balance. Switching to 50000 replaces the baseline while retaining a floor expressed relative to the old baseline.

   Why. Both effects are certain. FloorOverride is applied on every enable, and startBalance from the file is overwritten without validating its relationship to the stored floor.

   Patch. Preserve the loaded baseline before applying configuration.

       double savedStart = startBalance;

       if (AccountStartBalance > 0 && savedStart > 0 &&
           Math.Abs(AccountStartBalance - savedStart) > 0.005)
       {
           Hold("configured and saved starting balances disagree");
           return;
       }

       if (AccountStartBalance > 0)
           startBalance = AccountStartBalance;

   After validating startBalance, use

       if (FloorOverride > 0)
       {
           double requested = FloorOverride - startBalance;

           if (!Finite(requested) ||
               requested < -TrailingDrawdown ||
               requested > FloorLock)
           {
               Hold("invalid floor override");
               return;
           }

           floorRel = Math.Max(floorRel, requested);
       }

   Treat a genuine downward correction as a separate explicit state-repair operation. A first enable on an already-used account requires confirmation of its current trailing floor even when AccountStartBalance is correctly set to 50000.

   The demo's zero setting is valid only when the first observed balance is the intended starting baseline. On the paid account, the specified 50000 is the appropriate baseline.

13. HIGH — State-file corruption, account-name collisions and simultaneous instances can authorize unsafe trading.

   FastPass50K.cs lines 217–220, 639–671, 710–741.

   Scenario A. NinjaTrader or Windows stops during File.WriteAllText. The next enable reads an empty or incomplete file. Missing keys silently retain the default −$2,000 floor and empty status. An account that had passed or whose floor had risen can trade again.

   Scenario B. Accounts named ABC-1 and ABC_1 both map to ABC_1.txt. Different providers can also expose identical account names. One account's PASSED status or floor becomes the other account's state.

   Scenario C. Two strategy instances on the same account, including an old contract and a newly rolled contract, both read the same initial balance. Each can submit its own full-size entry and overwrite the other's state.

   Why. These are confirmed file and ownership defects. File.WriteAllText replaces contents non-atomically. The filename sanitization is many-to-one. There is no exclusive ownership mechanism.

   Patch. Use a stable account identity containing the provider and immutable account identifier. Hash it instead of replacing punctuation.

       private static string AccountKey(string identity)
       {
           using (var sha =
               System.Security.Cryptography.SHA256.Create())
           {
               byte[] bytes = sha.ComputeHash(
                   Encoding.UTF8.GetBytes(identity));
               return BitConverter.ToString(bytes).Replace("-", "");
           }
       }

   Acquire and retain an exclusive lease before reading account state.

       private FileStream accountLease;

       private void AcquireLease(string path)
       {
           accountLease = new FileStream(path + ".lock",
               FileMode.OpenOrCreate, FileAccess.ReadWrite,
               FileShare.None);
       }

   Dispose it in State.Terminated. A lease-acquisition failure must prevent trading. Keep the same lease across contract changes for a given account identity.

   Replace the direct state write with an atomic local-file replacement.

       private void WriteStateAtomic(string contents)
       {
           string temp = statePath + "." +
               Guid.NewGuid().ToString("N") + ".tmp";

           using (var fs = new FileStream(temp, FileMode.CreateNew,
               FileAccess.Write, FileShare.None))
           {
               byte[] bytes = Encoding.UTF8.GetBytes(contents);
               fs.Write(bytes, 0, bytes.Length);
               fs.Flush(true);
           }

           if (File.Exists(statePath))
               File.Replace(temp, statePath, statePath + ".bak");
           else
               File.Move(temp, statePath);
       }

   Require exactly one valid start, floor, lastEod and status, together with a schema version and account identity. Reject duplicate, missing, non-finite or out-of-range values and unknown status strings. Distinguish a newly provisioned evaluation from a missing file on an existing evaluation.

   Existing files need explicit migration to the new account key. Otherwise the filename change itself would reset account history.

14. HIGH — An ordinary file-access error can interrupt the strategy during a trade.

   FastPass50K.cs lines 303–304, 351–355, 392, 414–417, 641–653, 710–742.

   Scenario. Documents becomes unavailable, an antivirus program temporarily locks the state file, or directory permissions change. SaveState throws during LiveDayStart or SetStatus. NinjaTrader can disable the strategy because of an unhandled callback exception.

   More seriously, Note can throw UnauthorizedAccessException after a fill but before line 417 resets the trade ledger. Its current handler only catches IOException.

   Why. This is certain C# exception behavior. The precise NT8 response depends on the failing callback. A failure inside OnBarUpdate is particularly serious because it can terminate subsequent strategy processing.

   Patch. Make diagnostic logging non-throwing.

       private void AppendLiveLog(string line)
       {
           if (liveLogPath == null) return;

           try
           {
               File.AppendAllText(liveLogPath,
                   line + Environment.NewLine);
           }
           catch (IOException ex)
           {
               Print("FastPass50K log unavailable " + ex.Message);
           }
           catch (UnauthorizedAccessException ex)
           {
               Print("FastPass50K log denied " + ex.Message);
           }
           catch (System.Security.SecurityException ex)
           {
               Print("FastPass50K log security error " + ex.Message);
           }
       }

   For state persistence, catch errors separately and set held immediately.

       try
       {
           WriteStateAtomic(contents);
       }
       catch (Exception ex)
       {
           Hold("state persistence failed " + ex.Message);
       }

   Here contents is the invariant state string currently constructed at line 721. Apply equivalent handling to directory creation, file loading and parsing. State failure must block new entries while allowing protection and closing logic to continue.

   Complete the critical execution-accounting mutations before attempting optional logging.

15. HIGH — Early-close sessions can produce an entry at or after the actual session end.

   FastPass50K.cs lines 152–153, 261–270, 477–484, 532–540, 590–628.
   src_ref/OpenVBreak2.cs lines 152–170.
   twin.py lines 178–193.

   Scenario. MNQ has an early close at 12:00 CT. VORB recognizes the shortened session and suppresses its breakout. VBreak2 still evaluates its complete 12:00 half-hour bucket. Its ordinary trading window extends until 14:00, so it can request a market entry at the session boundary.

   The platform may have already performed its automatic session-close exit 30 seconds earlier. The final bar can also be delivered on a later tick.

   Why. The missing VBreak2 session-end guard is confirmed by comparison with its source. The actual late-order outcome depends on NT8's session-close suppression and provider timing. A final-bar decision has no valid next intraday fill in the twin.

   Patch. Apply a common live session guard to every entry.

       private bool BeforeSessionCutoff(DateTime nowCt)
       {
           if (sessionEnd == DateTime.MinValue) return false;

           DateTime cutoff = sessionEnd.AddSeconds(
               -ExitOnSessionCloseSeconds);

           return nowCt < cutoff;
       }

   Before submitting a live entry use

       DateTime nowCt = TimeZoneInfo.ConvertTimeFromUtc(
           DateTime.UtcNow, chicago);

       if (!BeforeSessionCutoff(nowCt)) return;

   Also restore the source's final-bar guard in VBreak2Bar.

       if (!BacktestChain && ct >= sessionEnd) return;

   Initialize the current session information before either series may authorize a live order. Maintain an explicit early-close exit deadline with sufficient time to confirm flatness. Retain NinjaTrader's automatic session close as a backup.

   The 14:30 and 15:30 fixed exits cannot protect an account when the exchange closes before those times.

16. MEDIUM — Real-time bar timing can diverge from the twin and authorize delayed entries.

   FastPass50K.cs lines 148, 186, 240–270, 433–469, 573–580, 620–628.
   twin.py lines 40–58, 83–95, 134–176.

   Scenario. A 59-minute bar has a signal stamped before 08:00 CT. Its closing tick is delayed by a data interruption. The callback arrives after 08:00. OnStrategy6Bar still tests the old timestamp and submits a live market order.

   A similar problem affects time exits. Without a new tick, Calculate.OnBarClose cannot be relied on to execute an exit at exactly 08:30, 11:15 or 14:30.

   Why. NT8 real-time bar-close processing is driven by incoming market data. The historical primary-first processing of equal timestamps is not a safe guarantee of real-time callback order. EnterLong(0, ...) selects the primary order context. It does not promise a historical next-bar-open fill in live trading.

   I cannot establish the exact ordering on the intended feed from the supplied Analyzer results. There is also no evidence that every 59-minute signal will systematically fill a whole minute late.

   Patch. Validate the actual live submission time in addition to the signal timestamp.

       private bool LiveWindow(int type, DateTime ct)
       {
           int clock = ct.Hour * 60 + ct.Minute;
           int m = (clock - 1020 + 1440) % 1440;

           if (type == 1) return m < NightLastFill;
           if (type == 2)
               return m >= OpenFirstFill && m < OpenLastFill;

           return m >= MidFirstFill && m < MidLastFill;
       }

   Gate TryEnter with LiveWindow, the confirmed trading date and the session cutoff. Reject stale signals after reconnect.

   For deterministic secondary-series ordering, cache each Strategy 6 flip with its timestamp and only release it once the primary series has processed the corresponding timestamp or the next available primary bar.

       private DateTime lastPrimaryClose;
       private DateTime pendingFlipTime;
       private int pendingFlip;

       private bool FlipReady()
       {
           return pendingFlip != 0 &&
                  lastPrimaryClose >= pendingFlipTime;
       }

   Update lastPrimaryClose in BIP 0 and test FlipReady after both relevant callbacks. Consume each queued flip exactly once. Preserve the twin's missing-final-minute convention during rehearsal.

   Use an independent strategy-thread timer for hard live exit deadlines. Do not change Calculate to OnEachTick without protecting all existing per-bar accumulators from repeated execution.

17. MEDIUM — The roll guard can reject the active contract or continue accepting a stale one.

   FastPass50K.cs lines 224–230, 319–327, 672–673, 724–732.
   README.md lines 25–26.

   Scenario. The rollover collection is empty, unavailable, incomplete or missing the next quarterly record. The current guard either refuses every contract or continues accepting the last known month after it should have rolled.

   A second uncertainty occurs on the evening preceding the rollover date. Sunday at 17:01 CT is Monday's trading date under Clock. Whether NT8's active-contract convention uses that trading date at that instant must be confirmed against the installed rollover table.

   Why. The latest-record search and expiry year/month comparison are reasonable. The supplied demo confirms that MNQ MAR27 passed this check on the observed date. It does not validate the rollover boundary or completeness of future records.

   A missing record is currently reported as though the instrument has definitely rolled. Iterating a collection while it is being refreshed is also a possible exception risk, although I have no local evidence that NT8 mutates it concurrently.

   Patch. Distinguish unavailable metadata from a verified contract mismatch.

       private bool ActiveContract(DateTime tradingDate)
       {
           MasterInstrument mi = Instrument.MasterInstrument;

           if (mi.InstrumentType != InstrumentType.Future ||
               mi.RolloverCollection == null ||
               tradingDate == DateTime.MinValue)
               return false;

           DateTime best = DateTime.MinValue;
           DateTime month = DateTime.MinValue;

           try
           {
               foreach (Rollover r in mi.RolloverCollection)
               {
                   DateTime d = r.Date.Date;
                   if (d <= tradingDate.Date && d > best)
                   {
                       best = d;
                       month = r.ContractMonth;
                   }
               }
           }
           catch (InvalidOperationException)
           {
               Hold("rollover metadata changed during lookup");
               return false;
           }

           if (best == DateTime.MinValue ||
               month == DateTime.MinValue)
           {
               Hold("no applicable rollover record");
               return false;
           }

           return month.Year == Instrument.Expiry.Year &&
                  month.Month == Instrument.Expiry.Month;
       }

   Log the selected rollover date, month, instrument expiry and next available rollover date. Require verified future coverage of the intended trading period, especially before March 2027. Do not authorize an expired contract merely because it is the final entry in a stale table.

   Use the session iterator's exchange trading date to cross-check Clock around rollover and holiday sessions. Do not switch blindly to the computer's calendar date.

18. MEDIUM — The startup checks do not validate several assumptions that determine the signals and risk.

   FastPass50K.cs lines 148–163, 186–198, 224–230, 287–296, 477–487, 590–608.
   rehearsal_settings_fp_1_configure.py lines 27–61.

   Scenario. FastPass is enabled on MNQ one-minute bars using a different trading-hours template, an incorrectly configured tick size, insufficient history, or a different calculation mode. The ready check still succeeds.

   An RTH-only template can eliminate the night slot, invalidate VBreak2's required 17:01 bar and block VORB's UTC reference. A short history can silently suppress VORB for months because it requires 120 complete cash sessions.

   Why. The code checks the instrument name, minute period and point value. It does not validate the remaining assumptions. The supplied rehearsal configuration provides the appropriate 300-day history and standard instrument hours.

   Patch. Extend DataLoaded validation.

       ready = ready &&
           Math.Abs(TickSize - 0.25) < 1e-9 &&
           Calculate == Calculate.OnBarClose &&
           SetOrderQuantity == SetOrderQuantity.Strategy &&
           Bars.TradingHours.Name == "CME US Index Futures ETH" &&
           BarsArray[1].TradingHours.Name ==
               Bars.TradingHours.Name;

   At transition to realtime, report the number of usable cash sessions, VORB sessions, prior VBreak2 ranges and secondary bars. For the intended full strategy, hold if the necessary history is unavailable.

       if (cashRanges.Count < 20 ||
           history.Count < HistoryLength ||
           s6c.Count < 20)
           Hold("incomplete strategy warm-up");

   This proposed 20-session requirement is stricter than the twin's intentional minimum of ten. It would prevent a live deployment from silently using a shorter yardstick than the one described in README.md.

   The rehearsal also uses ProfitTarget 3000 and AccountStartBalance 0. The paid settings are 3025 and 50000. Rehearse those exact settings as well.

19. LOW — The displayed profit, operating status and live log can be misleading.

   FastPass50K.cs lines 370–376, 405–416, 682–689, 734–750.
   README.md lines 42–44.

   Scenario. A winning trade increases xi from zero to $1,000. Line 410 sets x to Math.Min(0, 1000), leaving the displayed profit at zero until another account refresh.

   If CashValue becomes unavailable, alive becomes false while status remains empty. The chart still reads trading. Entry cancellation messages go only to Print. Protective-order events, actual balances and reconciliation decisions are absent from the log.

   Why. These are confirmed reporting defects. They make it difficult to distinguish a legitimate absence of signals from a disabled trading path.

   Patch. Display the actual operating state and distinguish the estimate from confirmed profit.

       private string OperatingStatus()
       {
           if (status != "") return status;
           if (held) return "HOLD";
           if (awaitingCash) return "WAITING FOR CASH";
           if (!alive) return "INACTIVE";
           if (pen) return "ENTRY PENDING";
           if (pex) return "EXIT PENDING";
           return pos == 0 ? "TRADING" : "IN POSITION";
       }

   Use OperatingStatus in ShowStatus. Display confirmed cash profit and the internal estimate separately. Log every order state transition with signal, order ID, quantity, cumulative filled quantity, order state, error and comment.

   For consistent timestamps, replace the computer-local DateTime.Now in Note with

       DateTime nowCt = TimeZoneInfo.ConvertTimeFromUtc(
           DateTime.UtcNow, chicago);

   Record milliseconds for execution ordering. Guard optional chart drawing with ChartControl != null when running from the Strategies window.

20. LOW — BacktestChain has no independent realtime safety barrier.

   FastPass50K.cs lines 199–215, 233–237, 315–328.

   This is outside the intended false setting, but it is a significant configuration hazard.

   Scenario. An Analyzer template with BacktestChain enabled is accidentally attached to an account. TradingAllowed authorizes trading from ChainStart onward without checking State.Historical. The strategy can continue into realtime using its simulated account chain, bypassing the live cash and roll checks.

   Why. The branch at line 236 is unconditional with respect to runtime state.

   Patch.

       if (BacktestChain)
           return State == State.Historical &&
                  tradingDate >= ChainStart.Date;

   Also refuse realtime operation during OnStateChange when BacktestChain is enabled. This leaves the verified historical entry logic unchanged.

21. CHECKED AND FOUND CORRECT — The following live paths do not require correction under their stated assumptions.

   a. FastPass50K.cs lines 233–237. With BacktestChain false, historical bars build indicator and session history without submitting simulated strategy entries. This is appropriate for a fresh live start.

   b. Lines 331–343 and 805–813. With valid finite account inputs and Strategy order quantity selected, the sizing arithmetic limits a single requested entry to 40 micros and bounds its modeled stop loss plus CostPerMicro by room. I checked 449,372 accepted sizing combinations in memory. None exceeded either modeled limit. This conclusion excludes stale account state, duplicate positions and execution slippage.

   c. Lines 337–343. The stop rounds down and the required target rounds up. Subtracting the budgeted round-turn cost from available stop room and adding it to the target is mathematically correct. The VORB and VBreak2 native target caps are intentional. Those trades need not reach the full evaluation target in one winner.

   d. Lines 345–355. The unique entry signal, SetStopLoss with simulated set to false, SetProfitTarget before entry submission, and explicit primary-series entry context are the correct managed-order arrangement. There is no obvious ordinary entry path that deliberately omits the stop configuration.

   e. Lines 370–374. An ordinary zero-fill cancellation clears pen. A zero-fill rejection also clears it locally, subject to NinjaTrader's StopCancelClose behavior.

   f. Lines 398–405. Multiple normally ordered exit executions are quantity-weighted correctly when the complete entry quantity is already known and the entry average is accurate.

   g. Lines 395–400. Accepting a correctly identified platform session-close execution without relying on FromEntrySignal addresses the behavior documented in NOTES.md. The broader classifier and null-order risks remain as described in finding 9.

   h. Lines 691–698. With the correct previous closing balance, the trailing formula is correct. The relative floor begins at −$2,000, never falls and locks at +$100, equivalent to $50,100.

   i. Lines 710–716. A valid persisted terminal status blocks further live entries. The account-delay and replacement-account simulation do not by themselves restart trading in live mode.

   j. Lines 224–230 and 474–487. For the specified Central-time NinjaTrader installation and ordinary CME ETH minute bars, the closing-time convention is consistent with the twin. The 17:01 bar belongs to the following trading date. The VORB reference intentionally uses 23:01 UTC, corresponding to 17:01 CST and 18:01 CDT. Replacing it with a constant Chicago time would change the reference strategy.

   k. Lines 477–481 and 532–540. Initializing the SessionIterator on the first observed bar and on Bars.IsFirstBarOfSession is appropriate for determining sessionEnd using the configured template. The first loaded bar can be mid-session, which is why the separate reference and completeness checks matter.

   l. Lines 433–469, 501–529 and 543–550. The Strategy 6 list indexing, DStoch previous-value access and OpeningQuartile indexing are guarded sufficiently for the supplied calculation mode. I found no ordinary out-of-range exception in these paths.

   m. Lines 590–628. VBreak2's rejection of sessions lacking the 17:01 opening bar, its prior-session range and its complete 30-minute bucket requirement reproduce the source's signal rules.

   n. Lines 657–660, 721 and 736. The existing invariant-culture number and date serialization is appropriate. I found no ordinary locale-dependent decimal separator bug in state files written by this strategy. File validation and atomicity remain separate problems.

   o. Lines 724–731. Comparing expiry year and month is appropriate for identifying the selected quarterly contract. Comparing complete expiry dates instead could incorrectly reject a legitimate contract.

RESULT: NOT READY

The demo rehearsal must still demonstrate actual entry, partial entry, partial exit, cancelled remainder, stop cancellation, stop rejection, target rejection, rejected exit, session-close liquidation, early-close behavior, restart while flat and while exposed, interrupted connections, stale cash, day-boundary floor updates and rollover on both sides of the boundary. Use the intended paid settings and a simulation environment representative of the selected Rithmic or Tradovate connection. Verify every execution against the account statement, confirm the exact commission-inclusive CashValue and equity behavior, prove that every open contract receives acknowledged protection, and demonstrate that no additional entry occurs after a pass, breach or unresolved reconciliation. The current Simulation startup log proves initialization only. No live execution path has yet been demonstrated.