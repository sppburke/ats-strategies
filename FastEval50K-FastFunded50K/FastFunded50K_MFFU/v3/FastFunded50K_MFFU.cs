// FastFunded50K_MFFU v3 — DEDICATED TO MFFU RAPID EOD $50K SIM-FUNDED ONLY (0% consistency, uncapped daily payouts, 30 max micros, Tier-1 news blackout). DO NOT RUN ON LUCID, BOXCAR, FUNDEDNEXT, OR EVAL ACCOUNTS.
// Derived from FastFunded50K v7. Preset 21 and the MFFU calendar apply to both funded slots.
// v7: SafetyFlat 15:05 CT, VBreak2 shortened-day guard, 20%-room-risk cap on forced
// 1-micro sizing, and Stage-2 bounded unverified entry-fee exit path.
// Round 1: group verified cash-only debits and check the ordered fee and gross path.
// Round 2: prove Initialized bracket transitions, confirm isolated PositionAccount
// recovery on two timer samples, and withhold dispatch on incomplete fee bursts.
// Round 3: enforce one-way bracket IDs, count only clean audits, retain missing-row
// timeouts, recheck fee authority and preserve target touches during recovery.
// Cash trail: prove the interleaved fees and lots of several fills, at settlement and before FPX.
// Drill handling and record format 9 unchanged.
using Stopwatch = System.Diagnostics.Stopwatch;
#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Text;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.FastFundedMffu
{
    public class FastFunded50K_MFFU : Strategy
    {
        // ---------- slots: minute index = minutes after 17:00 CT of the bar's closing time ----------
        private const int NightLastFill = 900;   // 08:00
        private const int NightFlat = 930;       // 08:30
        private const int OpenFirstFill = 945;   // 08:45
        private const int OpenLastFill = 1050;   // 10:30
        private const int OpenFlat = 1095;       // 11:15
        private const int MidFirstFill = 1110;   // 11:30
        private const int MidLastFill = 1275;    // 14:15
        private const int MidFlat = 1290;        // 14:30
        private const int SafetyFlat = 1325;     // 15:05 CT, five minutes before the regular MFFU cutoff
        private const int CashFirstM = 931;      // bar closing 08:31
        private const int CashLastM = 1320;      // bar closing 15:00

        private TimeZoneInfo barTimeZone;
        private TimeZoneInfo chicago;
        private bool ready;
        private readonly List<DateTime> tier1Events = new List<DateTime>();
        private DateTime newsValidThrough;

        // ---------- yardstick: median cash range of the last 20 sessions ----------
        private readonly List<double> cashRanges = new List<double>();
        private double cashHigh, cashLow;
        private bool hadCash;
        private double yardstick = double.NaN;
        private DateTime botDate = DateTime.MinValue;

        // ---------- account ----------
        private int accounts;
        private bool alive;
        private double x;          // profit since the account's start (internal; live: the lower of internal and real)
        private double xi;         // live: modeled profit for the reconciled trading date
        private double floorRel;   // trailing floor relative to the start
        private double freeAt = -1;
        private int passes;
        private string status = "";
        private string statePath;
        private DateTime lastEodDate = DateTime.MinValue;
        private double startBalance;
        private string liveLogPath, manualPath, runId, authorizedDrillTimes;
        private int authorizedHold;
        private string authorizedAccount;
        private double authorizedFee, authorizedDebit, authorizedCost;
        private bool authorizedOnly;
        private int authorizedSide, authorizedStop, authorizedTarget;

        private bool SameDrillSetup() =>
            DrillAccount == authorizedAccount &&
            authorizedOnly && DrillOnly && !Funded && MaxMicros == 1 &&
            DrillSide == authorizedSide &&
            DrillStopTicks == authorizedStop &&
            DrillTargetTicks == authorizedTarget &&
            DrillTimes == authorizedDrillTimes &&
            DrillHoldMinutes == authorizedHold &&
            VerifiedRoundTurn == authorizedFee &&
            CashOnlyEntryPerMicro == authorizedDebit &&
            CostPerMicro == authorizedCost;

        private readonly object manualLock = new object();
        private bool manualPresent;
        private volatile bool manualHold;
        // Live decisions run on the strategy thread. Workers only publish cash, a HOLD or a timer event.
        private const double FirmPassProfit = 3000.0;
        private const int SettleSeconds = 15, OrderSeconds = 30, CashSeconds = 60;
        private static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        private sealed class WatchRun
        {
            public int Queued;
            public bool Checking;
        }
        private volatile WatchRun run;
        private volatile bool held, terminating, liveStarted, validated, disconnected;
        private readonly object holdLock = new object(), cashLock = new object();
        private string holdReason = "";
        private readonly HashSet<string> faults = new HashSet<string>(StringComparer.Ordinal);
        private readonly Queue<string> faultLog = new Queue<string>(), cashLog = new Queue<string>();
        private bool stateOk, watching, watchAgain, submittingEntry, ownershipLost, platformRecovery;
        private bool markerInstalled, priorUse, stateExists;
        private DateTime lastAuditUtc;
        private System.Threading.Timer watchTimer;
        private FileStream instanceLock;
        private Account cashAccount, liveAccount;
        private NinjaTrader.Cbi.Connection liveConnection;
        private enum ConnectionCheck { Waiting, Deferred, Complete }
        private volatile ConnectionCheck connectionCheck;
        private ConnectionStatus deferredStatus, deferredPriceStatus;
        private int lossGeneration, reconnectGeneration;
        private bool freshOrder, freshPosition, changedCash, interruptedEntry;
        private double reconnectCash;
        private long cashSequence, preSequence, executionSequence, cashMovedSequence, cashReturnSequence, invalidCashSequence;
        private double eventCash, preCash, expectedNetCash, reportedFees, entryFees, confirmedProfit;
        private double idleExpected;
        private bool idleDisputed;
        private double lastDrillMove;
        private volatile bool closeHint;
        private bool drillPositionSeen, drillCacheMoved;
        private volatile bool drillMoneySeen, drillInvalidEvent;
        private int openViews;
        private bool ambiguousCash, entryDateConflict, feeConflict;
        private bool awaitingCash, tradeBooked, recoveryRequired;
        private bool calibrationFlatNoted;
        private DateTime modelDate, dayPnlDate, pendingTradingDate;
        private string pendingSignal = "";
        private readonly Stopwatch cashAge = new Stopwatch(), entryAge = new Stopwatch(), exitAge = new Stopwatch();
        private readonly Stopwatch retryAge = new Stopwatch(), mismatchAge = new Stopwatch(), closingAge = new Stopwatch();
        private readonly Stopwatch protectionAge = new Stopwatch(), cleanupAge = new Stopwatch(), siblingAge = new Stopwatch();
        private string lastExposure, lastCoverage, lastDecision, lastClosing, lastCash, lastSibling, lastRecovery;
        private Order entryOrder;
        private readonly List<Order> drillEntries =
            new List<Order>();
        private readonly HashSet<string> entryIds = new HashSet<string>(StringComparer.Ordinal);
        private OrderState? entryTerminalState;
        private volatile bool entryActive;
        private bool entryCancelRequested, entryAlarmed, exitWanted, exitAlarmed, sessionHandedOff;
        private int entryTerminalFilled = -1, entryReported, exitAttempt;
        private double entryValue;
        private string exitReason, lastExitName;
        private DateTime liveEntryCutoff, liveExitDeadline, liveSessionEnd;
        private sealed class ExecutionStamp
        {
            public CloseState Close;
            public Order Order;
            public string CallbackOrderId, ObjectId, Name, Signal, Oco;
            public OrderAction Action;
            public Execution Execution;
            public int Quantity;
            public double Price, Commission;
            public DateTime Time;
        }
        private readonly Dictionary<string, ExecutionStamp> seenExecutions = new Dictionary<string, ExecutionStamp>(StringComparer.Ordinal);
        private readonly HashSet<string> beforeEntry = new HashSet<string>(StringComparer.Ordinal);
        private readonly HashSet<string> priorOrders =
            new HashSet<string>();
        private readonly Dictionary<string, OrderObservation> priorTerms =
            new Dictionary<string, OrderObservation>();
        private readonly Dictionary<string,
            Tuple<int, double, OrderObservation, double, Execution>> priorExec =
            new Dictionary<string,
                Tuple<int, double, OrderObservation, double, Execution>>();
        private bool invalidHistory;
        private bool earlyFee;
        private bool protectiveFill;

        private bool ClosingDrill =>
            pex || exitQty > 0 || protectiveFill;

        private DateTime drillSent, drillEntryTime, drillCloseTime;
        private bool drillTimeConflict;
        private readonly Dictionary<string, double> firstFees =
            new Dictionary<string, double>();
        private readonly Dictionary<string, double> drillPrices =
            new Dictionary<string, double>();

        private HashSet<string> lastOrderRows =
            new HashSet<string>();

        private HashSet<string> lastExecRows =
            new HashSet<string>();

        private HashSet<string> lastLinks =
            new HashSet<string>();

        private readonly HashSet<string> observedOrders =
            new HashSet<string>();

        private readonly HashSet<string> observedExec =
            new HashSet<string>();

        private readonly HashSet<string> listedExec =
            new HashSet<string>();

        // Ordinary reservations can have several fills and several same-named legs.
        // Preserve evidence by execution ID and proven close, never by leg name alone.
        private readonly Dictionary<string, List<Execution>> retainedFills =
            new Dictionary<string, List<Execution>>();
        private readonly Dictionary<string, int> fillSizes = new Dictionary<string, int>();
        private readonly List<OrderObservation> historicalReferences = new List<OrderObservation>();
        private readonly List<OrderObservation> fillViews = new List<OrderObservation>();
        private readonly List<ExecutionStamp> executionOrder = new List<ExecutionStamp>();
        private readonly List<Order> disputedReferences = new List<Order>();
        private readonly HashSet<double> observedCash = new HashSet<double>();
        private readonly HashSet<double> pendingExitDebits = new HashSet<double>();
        private readonly HashSet<double> verifiedPartialCash = new HashSet<double>();
        private bool entryDisputed, accountingDispute;
        private Order bindingOrder;
        private readonly int[] positionPeaks = new int[5];
        private int minimumClosed;
        private int provisionalClosed, agreeingTimers;
        private bool positionDisagreed;
        private bool partialCash;
        private volatile bool evidenceGap;
        private readonly object ledgerLock = new object();
        private int publishing;
        private long dispatchSequence;

        // Per-call result for compound checks. A previous veto cannot explain a new failure.
        private sealed class EvidenceRead { public bool Contended; }
        private volatile bool contentionPending;

        // A retry can outlast the clock sample preceding it, even when the lock was acquired.
        [ThreadStatic] private static long readWaits;

        // Final dispatch also needs to detect retries by this strategy's other callbacks.
        private int tryReadWaits;

        private bool TryRead(object gate, int wait)
        {
            if (System.Threading.Monitor.TryEnter(gate, wait)) return true;
            if (wait != 0) return false;
            long start = Stopwatch.GetTimestamp();
            long budget = (long)(0.015 * Stopwatch.Frequency);
            ++readWaits;
            System.Threading.Interlocked.Increment(ref tryReadWaits);
            for (int retry = 0; retry < 3 && Stopwatch.GetTimestamp() - start < budget; ++retry)
                if (System.Threading.Monitor.TryEnter(gate, 5)) return true;
            return false;
        }

        private bool EvidenceBusy(EvidenceRead read = null)
        {
            if (!authorizedOnly)
            {
                if (read != null) read.Contended = true;
                evidenceGap = true;
                contentionPending = true;
                if (System.Threading.Monitor.TryEnter(holdLock, 0))
                {
                    try { LatchContention(); }
                    finally { System.Threading.Monitor.Exit(holdLock); }
                }
            }
            return false;
        }

        // Called under holdLock. A busy holdLock defers the notification, never the veto.
        private void LatchContention()
        {
            if (!contentionPending) return;
            contentionPending = false;
            LatchFromWorker("account evidence lock contention");
        }

        // Permit nested managed callbacks on this thread. Never wait for a different
        // dispatcher that may itself be waiting for the managed request to return.
        private bool EnterLedger() => authorizedOnly ||
            System.Threading.Monitor.TryEnter(ledgerLock, 0) || EvidenceBusy();

        private void LeaveLedger()
        {
            if (!authorizedOnly) System.Threading.Monitor.Exit(ledgerLock);
        }

        private bool WorkersAvailable(EvidenceRead read = null)
        {
            if (authorizedOnly) return true;
            if (!TryRead(holdLock, 0)) return EvidenceBusy(read);
            try
            {
                if (!TryRead(cashLock, 0)) return EvidenceBusy(read);
                System.Threading.Monitor.Exit(cashLock);
                LatchContention();
                return true;
            }
            finally { System.Threading.Monitor.Exit(holdLock); }
        }

        private bool WorkerClear(long? sequence = null, EvidenceRead read = null)
        {
            return WorkersAvailable(read) && !manualHold && !disconnected && !ownershipLost &&
                !platformRecovery && !terminating && !evidenceGap &&
                (!sequence.HasValue || System.Threading.Interlocked.Read(ref cashSequence) == sequence.Value) &&
                System.Threading.Volatile.Read(ref publishing) == 0;
        }

        private bool OrdinaryAuthority() =>
            !BacktestChain && State == State.Realtime && !authorizedOnly && !DrillOnly &&
            string.IsNullOrEmpty(DrillTimes) && VerifiedRoundTurn == authorizedFee &&
            CashOnlyEntryPerMicro == authorizedDebit && CostPerMicro == authorizedCost &&
            !invalidHistory && !evidenceGap && HistoryComplete();

        private void Dispute()
        {
            if (!ownershipLost) LoseOwnership("inconsistent trade evidence");
        }

        private void ResetOrdinary()
        {
            entryDisputed = false;
            disputedReferences.Clear();
            fillViews.Clear();
            executionOrder.Clear();
            Array.Clear(positionPeaks, 0, positionPeaks.Length);
            minimumClosed = 0;
            provisionalClosed = agreeingTimers = 0;
            partialCash = false;
            pendingExitDebits.Clear();
            verifiedPartialCash.Clear();
            feePath = new FeePath();
        }

        private bool ValidBasis(string id, double avg) =>
            id != null && basisById.TryGetValue(id, out double px) &&
            Finite(avg) && Math.Abs(avg - px) <= 1e-6;

        private bool RetiredAlias(ExecutionStamp f, string id) =>
            f.ObjectId != null && initialOrders.TryGetValue(f.ObjectId, out var row) &&
            initialOrders.TryGetValue(id, out var alias) &&
            object.ReferenceEquals(row.Order, alias.Order);

        private bool OrdinaryOriginal(string id, Execution e, bool fees)
        {
            if (entryActive && drillRows.ContainsKey(id)) return true;
            return e.ExecutionId == id && e.Order != null &&
                seenExecutions.TryGetValue(id, out var s) &&
                (!fees || s.Commission == PriorFee(e)) &&
                IdleFill(id, e.Quantity, e.Price, new OrderObservation(e.Order));
        }

        private static bool CountsValid(OrderObservation a) =>
            a.Quantity > 0 && a.Filled >= 0 && a.Filled <= a.Quantity &&
            (a.State != OrderState.Filled || a.Filled == a.Quantity) &&
            (a.State != OrderState.PartFilled || (a.Filled > 0 && a.Filled < a.Quantity)) &&
            (a.Filled != a.Quantity || (a.State != OrderState.Cancelled && a.State != OrderState.Rejected)) &&
            (a.Average == 0 || (a.Filled > 0 && Finite(a.Average) && a.Average > 0));

        // A repeat can look identical to the original local row. Revoke its
        // exception before either evidence list can discard the repeat.
        private void CheckBracketReversal(OrderObservation item)
        {
            if (pType == 4 || item.Id == null || item.Id.Length != 32 || !IsBracket(item.Name)) return;
            foreach (var local in fillViews)
                if (local.Id == item.Id && object.ReferenceEquals(local.Order, item.Order) &&
                    (local.FirstBound || fillViews.Exists(provider => InitializedTransition(local, provider)) ||
                     unbound.Exists(provider => InitializedTransition(local, provider))))
                {
                    local.RequireRefresh = true;
                    local.FirstBound = false;
                }
        }

        private void KeepView(OrderObservation a)
        {
            if (!CountsValid(a) || (!string.IsNullOrEmpty(a.Id) && priorOrders.Contains(a.Id)) ||
                (!string.IsNullOrEmpty(a.Oco) && (learnedOco.ContainsValue(a.Oco) ||
                 PriorGroup(a.Oco))))
            {
                Dispute();
                return;
            }
            CheckBracketReversal(a);
            if (!fillViews.Exists(v => SameExecutionOrder(v, a) &&
                object.ReferenceEquals(v.Order, a.Order)))
                fillViews.Add(a);
        }

        private bool PriorGroup(string group)
        {
            foreach (var a in initialOrders.Values)
                if (a.Oco == group) return true;
            return false;
        }

        private bool TrackFill(string id, Execution e, bool fees)
        {
            if (e.Order == null || e.Order.Instrument != Instrument || e.Quantity < 1 ||
                e.Quantity > pN || e.Price <= 0 || !Finite(e.Price) || e.Price % TickSize != 0)
                return false;
            if (!retainedFills.TryGetValue(id, out var copies))
            {
                retainedFills.Add(id, copies = new List<Execution>());
                fillSizes.Add(id, e.Quantity);
                drillPrices.Add(id, e.Price);
                drillRows.Add(id, new OrderObservation(e.Order));
            }
            if (!copies.Exists(x => object.ReferenceEquals(x, e))) copies.Add(e);
            KeepView(new OrderObservation(e.Order));
            if (fees && !seenExecutions.ContainsKey(id))
            {
                double fee = PriorFee(e);
                if (!Finite(fee) || (firstFees.TryGetValue(id, out double first) && first != fee))
                    earlyFee = true;
                firstFees[id] = fee;
            }
            return fillSizes[id] == e.Quantity && drillPrices[id] == e.Price;
        }

        private bool OrdinaryExecutions(bool fees)
        {
            if (drillPrices.ContainsKey("") || !listedExec.IsSubsetOf(lastExecRows))
                invalidHistory = true;
            bool ready = true;
            foreach (var id in drillRows.Keys)
            {
                if (!seenExecutions.TryGetValue(id, out var stamp))
                {
                    ready = false;
                    continue;
                }
                foreach (var e in retainedFills[id])
                {
                    if (fees && !stamp.Commission.Equals(PriorFee(e)))
                        earlyFee = true;
                    if (e.ExecutionId != id || e.Quantity != stamp.Quantity ||
                        e.Price != stamp.Price || e.Order == null)
                    {
                        invalidHistory = true;
                        continue;
                    }
                    var a = new OrderObservation(e.Order);
                    KeepView(a);
                    if (a.Name != stamp.Name || a.Signal != stamp.Signal ||
                        a.Action != stamp.Action || a.Instrument != Instrument ||
                        (!object.ReferenceEquals(bindingOrder, a.Order) &&
                         (stamp.Close == null ? !entryIds.Contains(a.Id) : !stamp.Close.Ids.Contains(a.Id))))
                        invalidHistory = true;
                }
            }
            if (invalidHistory || earlyFee)
                LatchFromWorker("unexplained account history");
            return ready && !invalidHistory && !evidenceGap;
        }

        // The account row can advance before its callback. This test identifies a
        // candidate transition only. A snapshot can never bind the provider ID.
        private static bool InitializedTransition(OrderObservation a, OrderObservation b)
        {
            if (a.State != OrderState.Initialized || a.RequireRefresh ||
                a.Id == null || a.Id.Length != 32 || string.IsNullOrEmpty(b.Id) || b.Id.Length >= 32 ||
                !object.ReferenceEquals(a.Order, b.Order) || !IsBracket(a.Name) ||
                a.Name != b.Name || a.Signal != b.Signal || a.Action != b.Action ||
                a.Instrument != b.Instrument || a.Quantity != b.Quantity || !SameTerms(a, b) ||
                a.Filled != 0 || b.Filled != 0 || a.Average != 0 || b.Average != 0 ||
                string.IsNullOrWhiteSpace(b.Oco) || (!string.IsNullOrEmpty(a.Oco) && a.Oco != b.Oco) ||
                (b.State != OrderState.Submitted && b.State != OrderState.Accepted &&
                 b.State != OrderState.Working)) return false;
            foreach (char ch in a.Id) if (!Uri.IsHexDigit(ch)) return false;
            foreach (char ch in b.Id) if (ch < '0' || ch > '9') return false;
            return true;
        }

        // A local ID is evidence about one frozen observation only. Never add it
        // to CloseState.Ids, where it could identify another row or an execution.
        private OrderObservation BindInitialized(OrderObservation callback, OrderObservation current)
        {
            var first = unbound.Find(a => object.ReferenceEquals(a.Order, callback.Order));
            if (first == null || !InitializedTransition(first, callback) || callback.Signal != entryName ||
                callback.Instrument != Instrument || callback.Action != RequiredAction(false) ||
                callback.Quantity <= 0 || callback.Quantity > pN || entryIds.Contains(first.Id) ||
                priorOrders.Contains(first.Id) || closes.Exists(c => c.Ids.Contains(first.Id)) ||
                protectiveFill || pending.Count != 0 || exitQty != 0) return null;

            // KeepView has already frozen both the callback arguments and its
            // handle. Include the post-log handle and inspection-only evidence.
            bool Compatible(OrderObservation a)
            {
                if (!object.ReferenceEquals(a.Order, callback.Order))
                    return a.Id != first.Id && a.Id != callback.Id &&
                        (a.Name != callback.Name || (!string.IsNullOrEmpty(first.Oco) &&
                         !string.IsNullOrEmpty(a.Oco) && a.Oco != callback.Oco));
                if (a.RequireRefresh) return false;
                if (a.Id == first.Id) return SameExecutionOrder(a, first);
                return a.Id == callback.Id && a.Oco == callback.Oco && InitializedTransition(first, a);
            }
            if (current.Id != callback.Id || !Compatible(current) ||
                !fillViews.TrueForAll(Compatible) || !unbound.TrueForAll(Compatible)) return null;
            foreach (var v in fillViews)
                if (v.Id == first.Id) v.FirstBound = true;
            return first;
        }

        private bool AcceptTerms(CloseState c, OrderObservation report, OrderObservation leg)
        {
            if (!SameTerms(leg, report) ||
                (leg.Quantity != report.Quantity &&
                 (!c.Bracket || leg.Quantity > report.Quantity)) ||
                (c.Terms != null && (!SameTerms(c.Terms, report) ||
                 (c.Terms.Oco ?? "") != (report.Oco ?? "")))) return false;
            if (c.Terms == null)
            {
                c.OriginalQty = report.Quantity;
                if (c.Bracket && c.Ids.Contains(report.Id))
                    foreach (var v in fillViews)
                        if (!v.RequireRefresh &&
                            FirstId(v, leg) && FirstId(v, report))
                            v.FirstBound = true;
            }
            else if (c.Terms.Quantity != report.Quantity)
            {
                // PairsAgree requires executed market closes before authorizing reductions.
                if (!c.Bracket ||
                    report.Quantity > c.Terms.Quantity ||
                    c.TerminalQty >= 0) return false;
            }
            c.Sizes.Add(report.Quantity);
            c.Terms = report;
            return true;
        }

        private int MarketClosed()
        {
            int qty = 0;
            foreach (var f in realized) if (!f.Close.Bracket) qty += f.Qty;
            return qty;
        }

        private bool TermsMatch(CloseState c, OrderObservation a)
        {
            if (c == null)
                return !BadDrillEntry(a) && a.Stop == 0 && a.Limit == 0;
            if (a.Name != c.Name || a.Instrument != Instrument || a.Action != RequiredAction(false) ||
                a.Signal != (c.Bracket || c.Requested > 0 ? entryName : "") ||
                (c.Terms != null && !SameTerms(c.Terms, a)) ||
                (!a.FirstBound &&
                 (c.Oco ?? "") != (a.Oco ?? ""))) return false;
            if (!c.Bracket)
                return a.Type == OrderType.Market && a.Stop == 0 && a.Limit == 0 &&
                    a.Quantity == (c.Requested > 0 ? c.Requested : c.OriginalQty);
            return a.Quantity <= c.OriginalQty && c.OriginalQty <= pN &&
                (c.Name == "Stop loss"
                    ? a.Type == OrderType.StopMarket && a.Limit == 0 && a.Stop > 0 && a.Stop % TickSize == 0
                    : pTg > 0 && a.Type == OrderType.Limit && a.Stop == 0 && a.Limit > 0 && a.Limit % TickSize == 0);
        }

        // Compare every supplied prefix with the executions of this particular order.
        // A missing average cannot replace a previously supplied contradictory one.
        private bool ProvenView(OrderObservation a)
        {
            CloseState c = null;
            if (a.Name != entryName)
            {
                c = closes.Find(x => x.Name == a.Name && Proven(x, a.Order, a.Id));
                if (c == null || c.Terms == null) return false;
            }
            if (!string.IsNullOrEmpty(a.Id))
            {
                if (a.FirstBound)
                {
                    if (c == null || c.Ids.Count != 1 || entryIds.Contains(a.Id) ||
                        closes.Exists(x => x.Ids.Contains(a.Id))) return false;
                }
                else if (c == null ? !entryIds.Contains(a.Id) :
                    !c.Ids.Contains(a.Id) || (c.Bracket && a.State == OrderState.Initialized && c.Ids.Count != 1))
                    return false;
            }
            if (!TermsMatch(c, a) || !CountsValid(a)) return false;
            if (c == null && fillViews.Exists(v => v.Name == entryName &&
                (v.Oco ?? "") != (a.Oco ?? ""))) return false;
            if (!string.IsNullOrEmpty(a.Oco) &&
                (closes.Exists(x => x != c && x.Oco == a.Oco && (c == null || !c.Bracket || !x.Bracket)) ||
                 (c != null && fillViews.Exists(v => v.Name == entryName && v.Oco == a.Oco))))
                return false;
            if (Terminal(a.State) && (c == null ? !EntrySettled(a.State, a.Filled) :
                !c.Settled || c.State != a.State || c.Executed != a.Filled)) return false;
            if (c != null && c.Bracket &&
                !c.Sizes.Contains(a.Quantity))
                return false;
            if (a.Filled == 0) return true;
            int qty = 0;
            double value = 0;
            foreach (var f in executionOrder)
            {
                if (f.Close != c) continue;
                qty += f.Quantity;
                value += f.Quantity * f.Price;
                if (qty >= a.Filled)
                    return qty == a.Filled && (a.Average == 0 || Math.Abs(a.Average - value / qty) <= 1e-6);
            }
            return false;
        }

        private void CheckReference(CloseState c, OrderObservation a, bool account)
        {
            bool entry = c == null;
            bool current = account || object.ReferenceEquals(a.Order, entry ? entryOrder : c.Order);
            bool known = !string.IsNullOrWhiteSpace(a.Id) &&
                (entry ? entryIds.Contains(a.Id) : c.Ids.Contains(a.Id));
            bool stale = !Terminal(a.State) &&
                (entry ? entryTerminalState.HasValue : c.TerminalQty >= 0);
            bool disputed = (!current && stale) ||
                (!known && (entry ? entryIds.Count : c.Ids.Count) != 0 &&
                 !object.ReferenceEquals(bindingOrder, a.Order)) ||
                ((entry || c.Terms != null) && !TermsMatch(c, a));
            if (disputed)
            {
                // An account copy of the same object cannot corroborate its own repair.
                if (entry) entryDisputed = true;
                else c.NeedsIndependentRow = true;
                if (!DisputedReference(a.Order)) disputedReferences.Add(a.Order);
            }
            if (!disputed || a.Filled != 0 || Terminal(a.State)) KeepView(a);
            if (disputed || VetoCancel(a.State) || stale ||
                a.Filled > (entry ? filledQty : c.Executed) ||
                (Terminal(a.State) && (entry ? !EntrySettled(a.State, a.Filled) :
                    !c.Settled || c.State != a.State || c.Executed != a.Filled)))
                ObserveUnbound(a, disputed || VetoCancel(a.State) || stale);
        }

        private void SampleOrdinaryStops()
        {
            if (!closes.Exists(c => (c.Name == "Stop loss" || (provisionalClosed != 0 && c.Bracket)) &&
                c.Terms != null && !c.Settled)) return;

            double q = pSide > 0 ? GetCurrentBid() : GetCurrentAsk();
            if (Finite(q) && q > 0)
                foreach (var c in closes)
                {
                    if (c.Terms == null || c.Settled) continue;
                    if (c.Name == "Stop loss")
                    {
                        if (pSide * (q - c.Terms.Stop) <= 0) c.Triggered = true;
                    }
                    else if (provisionalClosed != 0 && c.Bracket && pSide * (q - c.Terms.Limit) >= 0)
                        ConfirmReduction();
                }
        }

        private void OrdinaryCapture(Order result, bool readRows)
        {
            if (readRows)
            {
                ExecutionsAgree();
                if (!watching || submittingEntry || pex)
                    SampleOrdinaryStops();
            }
            foreach (var o in drillEntries)
                CheckReference(null, new OrderObservation(o), false);
            foreach (var c in closes)
                foreach (var o in c.References)
                    CheckReference(c, new OrderObservation(o), false);
            if (result != null) KeepView(new OrderObservation(result));
            if (!readRows) return;
            var rows = Account.Orders;
            if (!TryRead(rows, 0)) { EvidenceBusy(); return; }
            try
            {
                var ids = new HashSet<string>();
                foreach (Order o in rows)
                {
                    var a = new OrderObservation(o);
                    if (priorOrders.Contains(a.Id))
                    {
                        seedOrders.Add(a.Id);
                        if (!ids.Add(a.Id) || !IdleOrder(a)) invalidHistory = true;
                        continue;
                    }
                    observedOrders.Add(a.Id);
                    if (a.Name == entryName)
                    {
                        if (!ProvenEntryView(a)) { KeepView(a); ObserveUnbound(a); }
                        else CheckReference(null, a, true);
                    }
                    else
                    {
                        var c = closes.Find(x => x.Name == a.Name && Proven(x, o, a.Id));
                        if (c != null) CheckReference(c, a, true);
                        else
                        {
                            KeepView(a);
                            bool duplicate = !string.IsNullOrEmpty(a.Id) && !ids.Add(a.Id);
                            ObserveUnbound(a, duplicate && unbound.Exists(v =>
                                v.State == OrderState.Initialized && object.ReferenceEquals(v.Order, o)));
                        }
                    }
                }
                ids.UnionWith(lastLinks);
                if (!seedOrders.IsSubsetOf(ids)) invalidHistory = true;
            }
            finally { System.Threading.Monitor.Exit(rows); }
        }

        private bool DisputedReference(Order order) =>
            disputedReferences.Exists(o => object.ReferenceEquals(o, order));

        private bool OrdinaryViews(OrderObservation entry, Dictionary<CloseState, OrderObservation> visible)
        {
            if (!OrdinaryAuthority() || ownershipLost || fillViews.Exists(a => !ProvenView(a)))
                return false;
            if (entryDisputed && (entry == null || drillEntries.Exists(o => object.ReferenceEquals(o, entry.Order)) ||
                DisputedReference(entry.Order))) return false;
            if (entryOrder != null && (!entryIds.Contains(entryOrder.OrderId) ||
                string.IsNullOrWhiteSpace(entryOrder.OrderId))) return false;
            foreach (var o in drillEntries)
                if (!ProvenView(new OrderObservation(o))) return false;
            foreach (var c in closes)
            {
                if (c == attempt && pex) continue;
                if (c.Terms == null || c.Ids.Count == 0 ||
                    (c.NeedsIndependentRow && (!visible.TryGetValue(c, out var row) ||
                     DisputedReference(row.Order)))) return false;
                foreach (var o in c.References)
                    if (!ProvenView(new OrderObservation(o)) || !c.Ids.Contains(o.OrderId) ||
                        o.Quantity != c.Terms.Quantity) return false;
            }
            return true;
        }

        // Allocate each OCO as a unit, including cancelled and filled legs. Independent
        // stop and target multisets alone would accept a swap between two entry prices.
        private bool PairsAgree(bool complete)
        {
            int[] available = new int[lots.Count];
            for (int i = 0; i < lots.Count; i++) available[i] = lots[i].Qty;
            int reduced = 0;
            foreach (var stop in closes)
            {
                if (!stop.Bracket) continue;
                var a = stop.Terms;
                if (!stop.Acknowledged || stop.Ids.Count == 0 || a == null ||
                    string.IsNullOrWhiteSpace(stop.Oco) ||
                    closes.Exists(o => o != stop && o.Name == stop.Name && o.Oco == stop.Oco)) return false;
                var target = closes.Find(o => o.Bracket && o.Name != stop.Name && o.Oco == stop.Oco);
                if ((target != null) != (pTg > 0)) return false;
                if (stop.Name != "Stop loss") continue;
                var b = target?.Terms;
                if (target != null && (b == null ||
                    stop.Settled != target.Settled ||
                    b.Quantity != a.Quantity ||
                    target.OriginalQty != stop.OriginalQty || stop.Executed + target.Executed > a.Quantity ||
                    (stop.Executed != 0 && target.Executed != 0) ||
                    realized.Exists(f => f.Close == target && pSide * (f.Price - b.Limit) < 0)))
                    return false;
                int needed = stop.OriginalQty;
                reduced += needed - a.Quantity;
                for (int i = 0; i < lots.Count && needed > 0; ++i)
                {
                    if (a.Stop != lots[i].Stop || (b != null && b.Limit != lots[i].Target)) continue;
                    int take = Math.Min(available[i], needed);
                    available[i] -= take;
                    needed -= take;
                }
                if (needed != 0) return false;
            }
            return reduced <= MarketClosed() && (!complete || Array.TrueForAll(available, q => q == 0));
        }


        private void PositionEvidence(int index, int signed, bool callback = false)
        {
            if (signed == int.MinValue || signed * pSide < 0 || signed * pSide > pN)
            {
                Dispute();
                return;
            }
            int open = signed * pSide;
            drillPositionSeen |= open != 0;
            bool prefix = open >= filledQty;
            if (callback && !prefix && open > 0 && exitQty == 0)
            {
                int cumulative = 0;
                foreach (var lot in lots)
                    if ((cumulative += lot.Qty) == open)
                    {
                        prefix = true;
                        break;
                    }
            }

            if (callback &&
                (open == 0 || open < positionPeaks[index] || !prefix))
                minimumClosed = Math.Max(minimumClosed,
                    Math.Max(entryReported, filledQty) - open);
            minimumClosed = Math.Max(minimumClosed, positionPeaks[index] - open);
            positionPeaks[index] = Math.Max(positionPeaks[index], open + Math.Min(exitQty, Math.Max(0, filledQty - open)));
        }

        // Only an intact, unfilled protective pair can coexist with recovery.
        // Account rows and frozen reports can lead both execution streams.
        private bool CloseEvidence()
        {
            if (minimumClosed != 0 || exitQty != 0 || protectiveFill || closeHint ||
                drillInvalidEvent || pex || pending.Count != 0 ||
                closes.Exists(c => !c.Bracket || c.Triggered || c.Reported != 0 ||
                    c.Executed != 0 || c.TerminalQty >= 0) ||
                executionOrder.Exists(f => f.Close != null)) return true;
            foreach (var a in drillRows.Values)
                if (a.Name != entryName) return true;
            bool Closing(OrderObservation a) => a.Name != entryName &&
                (!IsBracket(a.Name) || a.Filled != 0 || a.Average != 0 ||
                 (a.State != OrderState.Initialized && a.State != OrderState.Submitted &&
                  a.State != OrderState.Accepted && a.State != OrderState.Working));
            return fillViews.Exists(Closing) || unbound.Exists(Closing);
        }

        private void ObserveAccountPosition(int account, bool isolated, bool agree)
        {
            if (!agree)
            {
                positionDisagreed = true;
                agreeingTimers = 0;
            }
            int open = account == int.MinValue ? -1 : account * pSide;
            if (isolated && open >= 0 && open < filledQty &&
                positionPeaks[1] == filledQty && !CloseEvidence())
            {
                // The peak is unchanged. Keep this lower bound separate so
                // releasing it can never lower a corroborated minimumClosed.
                provisionalClosed = Math.Max(provisionalClosed, filledQty - open);
                return;
            }
            PositionEvidence(1, account);
            if (provisionalClosed != 0 && (!agree || CloseEvidence()))
                ConfirmReduction();
        }

        private void ConfirmReduction()
        {
            minimumClosed = Math.Max(minimumClosed, provisionalClosed);
            provisionalClosed = agreeingTimers = 0;
        }

        private bool CashAt(double expected)
        {
            double value = ReadCash();
            return ValidCash(value) && Math.Abs(value - expected) <= 0.005;
        }

        // Under cashLock. Zero means no posting. Only exit fee components
        // share a short burst window. Verified entries can span many executions.
        private struct FeePath
        {
            public double Entry, Exit, Gross, EntryCache, PartialNet;
            public int PartialQty;
            public long Started;
            public bool Broken, EntryVeto;
        }
        private FeePath feePath;
        private const int FeeBurstMilliseconds = 5;
        private const int UnverifiedEntryBurstMilliseconds = 2000;

        private static long ClockTicks() => Stopwatch.GetTimestamp();

        // Remove subtraction noise at the inclusive half-cent boundary.
        private static double FeeDifference(double from, double to, double fee) =>
            Math.Round(from - to - fee, 9);

        private double AllowedEntryTotal(int qty) => authorizedDebit >= 0
            ? qty * authorizedDebit : Math.Min(entryFees, qty * authorizedFee);

        private bool EntryBalance(double value, int qty) =>
            value < preCash && FeeDifference(preCash, value, AllowedEntryTotal(qty)) <= 0.005;

        // Cash can precede the execution callback. The reservation bounds this
        // prefix only until the entry settles, never the amount allowed at dispatch.
        private bool TrackVerifiedEntry(double value)
        {
            double previous = feePath.Entry == 0 ? preCash : feePath.Entry;
            if (value > previous) return false;
            if (value == preCash) return true;
            double maxEntryPerMicro = authorizedDebit >= 0 ? authorizedDebit : authorizedFee;
            double limit = System.Threading.Volatile.Read(ref pen)
                ? pN * maxEntryPerMicro
                : AllowedEntryTotal(System.Threading.Volatile.Read(ref filledQty));
            if (!Finite(limit) || FeeDifference(preCash, value, limit) > 0.005) return false;
            feePath.Entry = value;
            return true;
        }

        private double ExitFeeLimit(int closed) =>
            (closed - feePath.PartialQty) * (authorizedFee - authorizedDebit);

        private bool FeesPosted(int qty)
        {
            double entry = feePath.Entry == 0 ? preCash : feePath.Entry;
            double basis = feePath.PartialQty == 0 ? entry : feePath.PartialNet;
            return feePath.Exit != 0 &&
                Math.Abs(FeeDifference(basis, feePath.Exit, ExitFeeLimit(qty))) <= 0.005 &&
                (feePath.PartialQty != 0 ||
                 Math.Abs(FeeDifference(preCash, feePath.Exit, qty * authorizedFee)) <= 0.005);
        }

        // Each close can debit only the newly closed micros. A single gross
        // posting ends the sequence until MatchedPartial verifies its net.
        private bool TrackFeePath(double value, int closed, out bool continuation)
        {
            continuation = false;
            double entry = feePath.Entry == 0 ? preCash : feePath.Entry;
            double basis = feePath.PartialQty == 0 ? entry : feePath.PartialNet;
            double previous = feePath.Gross != 0 ? feePath.Gross : feePath.Exit != 0 ? feePath.Exit : basis;
            if (value == previous) return true;

            int qty = System.Threading.Volatile.Read(ref filledQty);
            if (qty == 0 || feePath.Gross != 0 || reportedFees != 0 || earlyFee || feeConflict ||
                Math.Abs(FeeDifference(preCash, entry, qty * authorizedDebit)) > 0.005)
                return false;

            double limit = ExitFeeLimit(closed);
            if (value >= previous || limit <= 0 || FeeDifference(basis, value, limit) > 0.005 ||
                (feePath.PartialQty == 0 && FeeDifference(preCash, value, qty * authorizedDebit + limit) > 0.005))
            {
                if (closed == qty && feePath.PartialQty == 0 && !FeesPosted(qty)) return false;
                feePath.Gross = value;
                return true;
            }

            long now = ClockTicks();
            if (feePath.Exit == 0) feePath.Started = now;
            else
            {
                if (now - feePath.Started > Stopwatch.Frequency * FeeBurstMilliseconds / 1000 ||
                    VerifiedRoundTurn != authorizedFee || CashOnlyEntryPerMicro != authorizedDebit) return false;
                continuation = true;
            }
            feePath.Exit = value;
            if (closed < qty) pendingExitDebits.Add(value);
            return true;
        }

        // Stage 2 (VerifiedRoundTurn == -1): allow small monotonic entry-side fee debits
        // (including pre-fill and Tradovate multi-item cash-only fee bursts) ONLY within a
        // bounded burst window from the first entry debit. Repeated observations of the
        // established entry balance remain allowed; any later exit commission, credit,
        // upward bounce, return to preCash, or over-cap loss immediately latches closeHint.
        private bool ObserveUnverifiedEntryDebit(double value)
        {
            if (authorizedOnly || authorizedFee >= 0 || !ValidCash(value) || value >= preCash)
                return false;
            int qty = System.Threading.Volatile.Read(ref filledQty);
            int closed = System.Threading.Volatile.Read(ref exitQty);
            int boundQty = qty > 0 ? qty : pN;
            if (boundQty <= 0 || closed != 0) return false;
            double cap = boundQty * Math.Max(authorizedCost, 2.50) + 0.005;
            if (preCash - value > cap) return false;
            if (feePath.Entry != 0 && Math.Abs(value - feePath.Entry) <= 0.005)
                return true;
            if (feePath.Entry != 0 && value >= feePath.Entry - 0.005)
                return false;
            long now = ClockTicks();
            if (feePath.Entry == 0)
            {
                feePath.Started = now;
                feePath.Entry = value;
                return true;
            }
            if (now - feePath.Started > Stopwatch.Frequency * UnverifiedEntryBurstMilliseconds / 1000)
                return false;
            feePath.Entry = value;
            return true;
        }

        private bool UnverifiedEntryCashAllowed(double value)
        {
            if (authorizedOnly || authorizedFee >= 0 || !ValidCash(value) || value >= preCash)
                return false;
            int qty = System.Threading.Volatile.Read(ref filledQty);
            int closed = System.Threading.Volatile.Read(ref exitQty);
            if (qty <= 0 || closed != 0 || feePath.Entry == 0) return false;
            double cap = qty * Math.Max(authorizedCost, 2.50) + 0.005;
            return preCash - value <= cap && Math.Abs(value - feePath.Entry) <= 0.005;
        }

        private void ObserveOrdinaryCash(double value)
        {
            if (!ValidCash(value)) { drillInvalidEvent = feePath.Broken = true; return; }
            observedCash.Add(value);
            bool continuation = false;
            if (authorizedFee > 0)
            {
                int closed = System.Threading.Volatile.Read(ref exitQty);
                if (closed == 0)
                {
                    if (!TrackVerifiedEntry(value)) closeHint = feePath.EntryVeto = true;
                    if (value != preCash)
                    {
                        drillMoneySeen = true;
                        lastDrillMove = value;
                    }
                    return;
                }
                // A fresh event cannot reuse a matched balance to hide a reversal.
                // Cash-only postings for a new close are checked in order below.
                if (feePath.PartialQty != 0 && value != lastDrillMove &&
                    (closed == feePath.PartialQty || (authorizedDebit < 0 && verifiedPartialCash.Contains(value))))
                    feePath.Broken = true;
                if (!feePath.EntryVeto && !feePath.Broken && authorizedDebit >= 0)
                    feePath.Broken = !TrackFeePath(value, closed, out continuation);
            }
            if (Math.Abs(value - preCash) <= 0.005)
            {
                if (ValidCash(lastDrillMove)) closeHint = true;
                return;
            }
            drillMoneySeen = true;
            bool second = ValidCash(lastDrillMove) && Math.Abs(value - lastDrillMove) > 0.005;
            bool unverifiedDebit = ObserveUnverifiedEntryDebit(value);
            if (value > preCash || (!continuation && !unverifiedDebit &&
                (second || (authorizedFee < 0 && !authorizedOnly))))
                closeHint = true;
            lastDrillMove = value;
        }

        // Cash events of this trade in order, each with its monotonic time. Fixed size, under cashLock.
        // A longer trail proves nothing.
        private readonly double[] cashTrail = new double[512];
        private readonly long[] cashTimes = new long[512];
        private int cashSteps;

        private static long FeeBurst => Stopwatch.Frequency * FeeBurstMilliseconds / 1000;

        private void RecordCash(double value)
        {
            int last = Math.Min(cashSteps, cashTrail.Length) - 1;
            if (value == (last < 0 ? preCash : cashTrail[last])) return;
            if (++last < cashTrail.Length)
            {
                cashTrail[last] = value;
                cashTimes[last] = ClockTicks();
            }
            cashSteps = last + 1;
        }

        private bool OnTrail(double value)
        {
            if (cashSteps > cashTrail.Length) return false;
            for (int i = 0; i < cashSteps; ++i)
                if (cashTrail[i] == value) return true;
            return false;
        }

        private bool WholeDebit(double value)
        {
            double units = Math.Round((preCash - value) / authorizedDebit);
            return units >= 1 && Math.Abs(FeeDifference(preCash, value, units * authorizedDebit)) <= 0.005;
        }

        // A component can post before its own execution. That fill restarts the window of its unfinished debit.
        private void RestartBurst(int quantity)
        {
            if (!(authorizedDebit > 0) || exitQty != 0 || cashSteps == 0 || cashSteps > cashTrail.Length ||
                FeeDifference(preCash, cashTrail[cashSteps - 1], (filledQty - quantity) * authorizedDebit) <= 0.005 ||
                FeeDifference(preCash, cashTrail[cashSteps - 1], filledQty * authorizedDebit) > 0.005) return;
            long now = ClockTicks();
            for (int i = cashSteps - 1; i >= 0 && !WholeDebit(cashTrail[i]); --i) cashTimes[i] = now;
        }

        // The number of events that post the whole entry debit, or -1. Balances only fall, and the components
        // of one debit stay within the burst.
        private int EntryEvents(long burst)
        {
            double total = filledQty * authorizedDebit, low = preCash;
            long started = 0;
            for (int i = 0; total > 0; ++i)
            {
                if (i == cashSteps || cashTrail[i] >= low || (started != 0 && cashTimes[i] - started > burst)) return -1;
                low = cashTrail[i];
                double unpaid = FeeDifference(low, preCash, -total);
                if (Math.Abs(unpaid) <= 0.005) return i + 1;
                if (unpaid < 0) return -1;
                started = WholeDebit(low) ? 0 : started != 0 ? started : cashTimes[i];
            }
            return 0;
        }

        // Several fills post their own fees and lots in turn. Explain every cash event since the entry with this
        // trade's executions, in order and to the cent. Cash-only rates only.
        private bool CashProven(int closed)
        {
            if (authorizedOnly || !(authorizedFee > 0) || authorizedDebit < 0 || reportedFees != 0 || earlyFee || feeConflict ||
                VerifiedRoundTurn != authorizedFee || CashOnlyEntryPerMicro != authorizedDebit ||
                closed < 1 || cashSteps == 0 || cashSteps > cashTrail.Length) return false;
            // A balance that only the cache has shown has no place in this order.
            foreach (double v in observedCash)
                if (v != preCash && !OnTrail(v)) return false;
            int paid = EntryEvents(FeeBurst);
            if (paid < 0) return false;
            var proof = new CashProof {
                Cash = cashTrail, Times = cashTimes, Steps = cashSteps, Side = pSide, Closed = closed,
                Opened = preCash - filledQty * authorizedDebit, ExitFee = Math.Round(authorizedFee - authorizedDebit, 9),
                TickValue = TickSize * Instrument.MasterInstrument.PointValue,
                Entries = new FillPrices(executionOrder.Count), Exits = new FillPrices(realized.Count)
            };
            foreach (var f in executionOrder)
                if (f.Close == null) proof.Entries.Add((int)Math.Round(f.Price / TickSize), f.Quantity);
            foreach (var f in realized) proof.Exits.Add((int)Math.Round(f.Price / TickSize), f.Qty);
            return proof.Entries.Total == filledQty && proof.Exits.Total == closed && proof.Holds(paid);
        }

        // Distinct fill prices in ticks, with the micros at each that no event has used yet. End and Price
        // keep the order of the fills.
        private sealed class FillPrices
        {
            public readonly int[] Tick, Left, End, Price;
            public int Count, Fills, Total;

            public FillPrices(int most)
            {
                Tick = new int[most]; Left = new int[most]; End = new int[most]; Price = new int[most];
            }

            public int Find(int tick)
            {
                for (int i = 0; i < Count; ++i)
                    if (Tick[i] == tick) return i;
                return -1;
            }

            public void Add(int tick, int qty)
            {
                int i = Find(tick);
                if (i < 0) Tick[i = Count++] = tick;
                Left[i] += qty;
                Price[Fills] = i;
                End[Fills++] = Total += qty;
            }
        }

        // Each event is either exit fees or closed lots, never both. Fees are whole micros or a burst of their
        // components. Lots are the exact gross of micros not used yet, one lot or several, paired with the entries
        // in any order. Every fee and every closed micro is used once. Reads no account state.
        private sealed class CashProof
        {
            // Lot pairs tried, well under a millisecond in all. Running out proves nothing.
            private const int ByClose = 6000, AnyOrder = 6000;
            public double[] Cash;
            public long[] Times;
            public int Steps, Side, Closed;
            public double Opened, ExitFee, TickValue;
            public FillPrices Entries, Exits;
            private readonly long[] failed = new long[256];
            private int[] gain, worst, best;
            private bool byClose;
            private int matched, work;

            // Brokers finish one closing fill before the next. Try that order first, then any.
            public bool Holds(int step) => Search(step, true, ByClose) || Search(step, false, AnyOrder);

            private bool Search(int step, bool ordered, int limit)
            {
                byClose = ordered;
                work = limit;
                Array.Clear(failed, 0, failed.Length);
                // The ticks each pair of prices wins per micro, and their range from there to the last pair in reach.
                int width = Entries.Count, pairs = width * Exits.Count;
                gain = new int[pairs]; worst = new int[pairs]; best = new int[pairs];
                for (int p = pairs - 1; p >= 0; --p)
                {
                    gain[p] = worst[p] = best[p] = Side * (Exits.Tick[p / width] - Entries.Tick[p % width]);
                    if (p + 1 == pairs || (ordered && (p + 1) % width == 0)) continue;
                    worst[p] = Math.Min(gain[p], worst[p + 1]);
                    best[p] = Math.Max(gain[p], best[p + 1]);
                }
                return Explain(step, ExitFee > 0 ? 0 : Closed, 0);
            }

            private static bool Near(double a, double b) => Math.Abs(Math.Round(a - b, 9)) <= 0.005;

            // The micros with fees paid and the ticks won so far give the exact balance before this event.
            private bool Explain(int step, int paid, int won)
            {
                if (step == Steps) return paid == Closed && RestSilent();
                if (--work < 0) return false;
                long key = Key(step, paid);
                if (failed[key >> 1 & 255] == key) return false;

                int close = 0, last = Exits.Fills - 1;
                while (close < last && paid >= Exits.End[close] && matched >= Exits.End[close]) ++close;
                int due = byClose ? Exits.End[close] : Closed, price = Exits.Price[close];
                double from = Opened - paid * ExitFee + won * TickValue;
                for (int end = step; end < Steps && paid < due; ++end)
                {
                    if (Cash[end] >= (end == step ? from : Cash[end - 1]) || Times[end] - Times[step] > FeeBurst) break;
                    double units = Math.Round((from - Cash[end]) / ExitFee);
                    if (paid + units > due) break;
                    if (units >= 1 && Near(from - units * ExitFee, Cash[end]) && Explain(end + 1, paid + (int)units, won)) return true;
                }

                double move = Math.Round((Cash[step] - from) / TickValue);
                int first = byClose ? price : 0, past = byClose ? price + 1 : Exits.Count;
                if (move != 0 && Math.Abs(move) < 1e8 && Near(from + move * TickValue, Cash[step]) &&
                    Lots(first * Entries.Count, past * Entries.Count, (int)move, due, step + 1, paid, won + (int)move)) return true;

                // The rest of this close can have traded at its entry price, which moves no cash.
                int rest = due - matched, same = Entries.Find(Exits.Tick[price]);
                if (byClose && close < last && paid == due && rest > 0 && same >= 0 && Entries.Left[same] >= rest)
                {
                    Take(same, price, rest);
                    if (Explain(step, paid, won)) return true;
                    Take(same, price, -rest);
                }
                failed[key >> 1 & 255] = key;
                return false;
            }

            private bool RestSilent()
            {
                for (int i = 0; i < Exits.Count; ++i)
                {
                    int same = Entries.Find(Exits.Tick[i]);
                    if (Exits.Left[i] != 0 && (same < 0 || Entries.Left[same] < Exits.Left[i])) return false;
                }
                return true;
            }

            // Some number of micros, each between the worst and the best gain, must add up to the need.
            private static bool Reachable(long need, long worst, long best, int micros)
            {
                if (best < 0) return Reachable(-need, -best, -worst, micros);
                return worst <= 0 ? need >= micros * worst && need <= micros * best
                    : need > 0 && (need + best - 1) / best <= Math.Min(micros, need / worst);
            }

            // Find lots worth the rest of one event. Try a single lot first.
            private bool Lots(int first, int past, int need, int due, int step, int paid, int won)
            {
                if (first >= past || !Reachable(need, worst[first], best[first], due - matched)) return false;
                int width = Entries.Count;
                for (int pass = 0; pass < 2; ++pass)
                    for (int p = first, entry = first % width, exit = first / width; p < past; ++p, ++entry)
                    {
                        if (entry == width) { entry = 0; ++exit; }
                        if (--work < 0) return false;
                        int ticks = gain[p], least = 1;
                        int most = Math.Min(due - matched, Math.Min(Entries.Left[entry], Exits.Left[exit]));
                        if (ticks == 0 || most <= 0) continue;
                        if (pass == 0)
                        {
                            if (need % ticks != 0 || need / ticks < 1 || need / ticks > most) continue;
                            least = most = need / ticks;
                        }
                        for (int micros = most; micros >= least; --micros)
                        {
                            if (--work < 0) return false;
                            Take(entry, exit, micros);
                            if (pass == 0 ? Explain(step, paid, won)
                                : Lots(p + 1, past, need - micros * ticks, due, step, paid, won)) return true;
                            Take(entry, exit, -micros);
                        }
                    }
                return false;
            }

            private void Take(int entry, int exit, int micros)
            {
                Entries.Left[entry] -= micros;
                Exits.Left[exit] -= micros;
                matched += micros;
            }

            // Remembers dead ends. A collision can only reject.
            private long Key(int step, int paid)
            {
                unchecked
                {
                    ulong hash = 14695981039346656037UL ^ (ulong)(step * 128 + paid);
                    for (int i = 0; i < Entries.Count; ++i) hash = (hash ^ (ulong)Entries.Left[i]) * 1099511628211UL;
                    for (int i = 0; i < Exits.Count; ++i) hash = (hash ^ (ulong)Exits.Left[i]) * 1099511628211UL;
                    return (long)(hash ^ hash >> 32 | 1);
                }
            }
        }

        // One update can also carry the last fees and lots together. Before it, the trail can hold only the whole
        // entry debit and closes that were already proven, and no balance can return.
        private bool NetEndsTrail()
        {
            int first = cashSteps > cashTrail.Length ? -1 : EntryEvents(long.MaxValue);
            if (first < 0) return false;
            foreach (double v in observedCash)
                if (v != preCash && !OnTrail(v)) return false;
            for (int i = first; i < cashSteps - 1; ++i)
            {
                if (!verifiedPartialCash.Contains(cashTrail[i])) return false;
                for (int k = 0; k < i; ++k)
                    if (cashTrail[k] == cashTrail[i]) return false;
            }
            return true;
        }

        // Called under cashLock just before replacement. A verified partial
        // explains its own postings, never a later reversal.
        private bool CashPathAgrees()
        {
            if (authorizedOnly) return true;
            if (!feePath.EntryVeto && !feePath.Broken && FeesPosted(filledQty) &&
                Math.Abs((feePath.Gross == 0 ? feePath.Exit : feePath.Gross) - expectedNetCash) <= 0.005)
                return true;
            if (exitQty == filledQty && CashProven(filledQty) &&
                Math.Abs(cashTrail[cashSteps - 1] - expectedNetCash) <= 0.005) return true;
            if (feePath.PartialQty != 0 && feePath.Broken) return false;
            if (authorizedDebit >= 0 && authorizedFee > 0 && !NetEndsTrail()) return false;
            foreach (double value in observedCash)
            {
                if (Math.Abs(value - preCash) <= 0.005) continue;
                if (filledQty == 0) return false;
                if (EntryBalance(value, filledQty) || verifiedPartialCash.Contains(value)) continue;
                if (value < expectedNetCash - 0.005 ||
                    value > expectedNetCash + reportedFees + 0.005) return false;
            }
            return true;
        }

        // A close is matched through its own order or, when its lots post one by one, through the trail.
        private bool MatchedPartial(double value) => MatchedByOrder(value) || MatchedByTrail(value);

        private bool MatchedByTrail(double value)
        {
            if (exitQty == 0 || exitQty >= filledQty || tradeBooked || cashSequence <= executionSequence ||
                !ValidCash(value) || !ValidCash(eventCash) || Math.Abs(eventCash - value) > 0.005 ||
                realized.Exists(f => !f.Close.Settled || f.Close.Terms == null) || !CashProven(exitQty)) return false;
            for (int i = 0; i < cashSteps; ++i) verifiedPartialCash.Add(cashTrail[i]);
            return true;
        }

        private bool MatchedByOrder(double value)
        {
            // A matched close explains its own cash change, never an earlier reversal.
            if (exitQty == 0 || exitQty >= filledQty || tradeBooked || feePath.EntryVeto || feePath.Broken ||
                authorizedFee < 0 || feeConflict || earlyFee ||
                !Finite(reportedFees) ||
                reportedFees > filledQty * authorizedFee + 0.005 ||
                cashSequence <= executionSequence ||
                cashReturnSequence > preSequence ||
                !ValidCash(value) || !ValidCash(eventCash) ||
                Math.Abs(eventCash - value) > 0.005)
                return false;

            if (authorizedDebit >= 0 && reportedFees != 0) return false;
            double net = preCash - (authorizedDebit >= 0
                ? (filledQty - exitQty) * authorizedDebit + exitQty * authorizedFee
                : reportedFees);
            foreach (var f in realized)
            {
                var c = f.Close;
                if (!c.Settled || c.Terms == null ||
                    (!c.Bracket &&
                     lots.Exists(l => l.Stop != lots[0].Stop)))
                    return false;

                double basis = !c.Bracket ? epx :
                    c.Name == "Stop loss"
                        ? c.Terms.Stop + pSide * pSt * TickSize
                        : c.Terms.Limit - pSide * pTg * TickSize;

                net += pSide * (f.Price - basis) * f.Qty * 2.0;
            }

            bool matched = Math.Abs(net - value) <= 0.005 &&
                Math.Abs(net - preCash) > 0.005 &&
                (net > preCash || net < preCash - AllowedEntryTotal(filledQty) - 0.005);
            if (!matched) return false;

            foreach (double v in observedCash)
                if (Math.Abs(v - preCash) > 0.005 &&
                    Math.Abs(v - net) > 0.005 &&
                    !EntryBalance(v, filledQty) && !verifiedPartialCash.Contains(v) &&
                    !pendingExitDebits.Contains(v))
                    return false;

            // Promote only observed, ordered fee debits and the settled net.
            // Repeated dispatch checks must not start another fee allowance.
            if (exitQty > feePath.PartialQty)
            {
                verifiedPartialCash.UnionWith(pendingExitDebits);
                pendingExitDebits.Clear();
                verifiedPartialCash.Add(value);
                feePath.PartialNet = value;
                feePath.PartialQty = exitQty;
                feePath.Exit = feePath.Gross = 0;
            }
            return true;
        }

        // CashUpdate can lead Account.Get. Never replay a known stale balance
        // as a new posting. Dispatch and confirmation still require agreement.
        private void ObserveOrdinaryCache(double value)
        {
            bool hasEvent = cashSequence > preSequence && ValidCash(eventCash) && ValidCash(value);
            if (authorizedFee > 0 && exitQty == 0 && ValidCash(value))
            {
                double previous = feePath.EntryCache == 0 ? preCash : feePath.EntryCache;
                feePath.EntryCache = value;
                if (hasEvent && value > eventCash && value <= previous && value <= preCash) return;
            }
            if (hasEvent && Math.Abs(eventCash - value) > 0.005 &&
                ((!authorizedOnly && authorizedFee < 0) ||
                 (authorizedFee >= 0 && (observedCash.Contains(value) || Math.Abs(value - preCash) <= 0.005))))
                return;
            ObserveOrdinaryCash(value);
        }

        private bool OrdinaryCashSafe(bool dispatch) => CheckOrdinaryCash(dispatch, false);

        private bool CheckOrdinaryCash(bool dispatch, bool cancel)
        {
            double value;
            try { value = ReadCash(); }
            catch { value = double.NaN; }
            if (!TryRead(cashLock, 0)) return EvidenceBusy();
            try
            {
                ObserveOrdinaryCache(value);
                partialCash = MatchedPartial(value);
                if (!dispatch || drillInvalidEvent) return !drillInvalidEvent;
                dispatchSequence = cashSequence;
                if (partialCash) return true;
                if (closeHint || (cashSequence != preSequence && Math.Abs(eventCash - value) > 0.005))
                    return false;
                if (authorizedFee <= 0) return !drillMoneySeen || UnverifiedEntryCashAllowed(value);

                // Only a cancellation can be sent without any confirmed fills.
                if (filledQty <= 0) return cancel && pen && !drillMoneySeen && value == preCash;
                if (earlyFee || feeConflict || !Finite(entryFees) || entryFees < 0) return false;
                double difference = FeeDifference(preCash, value, AllowedEntryTotal(filledQty));
                return authorizedDebit >= 0
                    ? reportedFees == 0 && Math.Abs(difference) <= 0.005
                    : difference <= 0.005;
            }
            finally { System.Threading.Monitor.Exit(cashLock); }
        }

        private bool DispatchSafe(int remaining, bool cancel, out DateTime at)
        {
            at = DateTime.MinValue;
            for (int pass = 0; pass < 2; ++pass)
            {
                if (!Connected() || PlatformWindow(at = ChicagoNow()) || !CheckOrdinaryCash(true, cancel))
                    return false;
                double quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk();
                if (!Finite(quote) || quote <= 0 ||
                    (remaining > 0 && (!cancel || closes.Exists(c => c.Bracket && !c.Settled)) &&
                     !ProtectionSafe(remaining, false, quote)) ||
                    !ExposureAgrees(true) ||
                    !InspectClosing(remaining, out _, out _, true, pass == 0) ||
                    !Connected() || !CheckOrdinaryCash(true, cancel)) return false;
            }
            // Even a successful retry can leave the quote stale. Refresh all evidence
            // once, then defer dispatch to the next tick if the second pass also waited.
            for (int pass = 0; pass < 2; ++pass)
            {
                int waitsBefore = System.Threading.Volatile.Read(ref tryReadWaits);
                double finalQuote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk();
                if (!Finite(finalQuote) || finalQuote <= 0 ||
                    (remaining > 0 && (!cancel || closes.Exists(c => c.Bracket && !c.Settled)) &&
                     !ProtectionSafe(remaining, false, finalQuote))) return false;
                if (!(Connected() && CheckOrdinaryCash(true, cancel) && ExposureAgrees(true) &&
                      InspectClosing(remaining, out _, out _, true, false) &&
                      remaining == filledQty - exitQty && (!closeHint || partialCash) && !drillInvalidEvent &&
                      minimumClosed <= exitQty && provisionalClosed == 0 &&
                      !watchAgain && OrdinaryAuthority() && WorkerClear(dispatchSequence) &&
                      !PlatformWindow(at = ChicagoNow()))) return false;
                if (System.Threading.Volatile.Read(ref tryReadWaits) == waitsBefore) return true;
            }
            return false;
        }

        private bool FinalEvidence() => ReadFinalEvidence(null);

        private bool ReadFinalEvidence(EvidenceRead read)
        {
            for (int pass = 0; pass < 2; ++pass)
            {
                if (!Connected() || !CashAt(expectedNetCash)) return false;
                CheckCommissions(true, read);
                if (!InspectClosing(0, out _, out _, true, true, read) || !AccountFlat(read) ||
                    !ExposureAgrees(true, read) || !Connected() || !CashAt(expectedNetCash) ||
                    !InspectClosing(0, out _, out _, true, false, read) || !ExposureAgrees(true, read) ||
                    !CommitReady()) return false;
            }
            CheckCommissions(true, read);
            return CashAt(expectedNetCash) && Connected() &&
                InspectClosing(0, out _, out _, true, false, read) && ExposureAgrees(true, read) &&
                CommitReady() && WorkerClear(read: read);
        }

        private void RetireViews(OrderObservation a)
        {
            var c = a.Name == entryName ? null : closes.Find(x => x.Ids.Contains(a.Id));
            double value = 0;
            foreach (var f in executionOrder)
                if (f.Close == c) value += f.Quantity * f.Price;
            foreach (string id in c == null ? entryIds : c.Ids)
            {
                initialOrders[id] = new OrderObservation(a, a.Quantity, a.Stop, a.Limit, a.Type,
                    a.State, a.Filled, a.Average, id);
                if (a.Filled > 0) basisById[id] = value / a.Filled;
                if (lastOrderRows.Contains(id) ||
                    (id == a.Id && observedOrders.Contains(id)))
                    seedOrders.Add(id);
            }
            foreach (var o in c == null ? drillEntries : c.References)
                historicalReferences.Add(new OrderObservation(o));
        }

        private bool HistoryComplete()
        {
            foreach (string id in beforeEntry)
                if (!lastExecRows.Contains(id)) return false;

            foreach (string id in seedOrders)
                if (!lastOrderRows.Contains(id) && !lastLinks.Contains(id)) return false;

            return true;
        }

        private readonly Dictionary<string, OrderObservation> drillRows =
            new Dictionary<string, OrderObservation>();

        private readonly Dictionary<string, double> drillAverages =
            new Dictionary<string, double>();

        private readonly List<Tuple<string, OrderObservation>> earlyAliases =
            new List<Tuple<string, OrderObservation>>();

        private readonly Dictionary<string,
            Tuple<int, double, OrderObservation, double, Execution>> initialExec =
            new Dictionary<string,
                Tuple<int, double, OrderObservation, double, Execution>>();

        private readonly HashSet<string> retiredExecRows =
            new HashSet<string>();

        private readonly HashSet<string> seedOrders =
            new HashSet<string>();

        private readonly Dictionary<string, string> learnedOco =
            new Dictionary<string, string>();

        private readonly Dictionary<string, double> basisById =
            new Dictionary<string, double>();

        private bool ProvenAverage(OrderObservation a)
        {
            return a.Filled > 0 && a.Average > 0 &&
                Finite(a.Average) &&
                !string.IsNullOrWhiteSpace(a.Id) &&
                basisById.TryGetValue(a.Id, out double px) &&
                (a.Filled == 1
                    ? a.Average == px
                    : Math.Abs(a.Average - px) <= 1e-6);
        }

        private bool SeedRow(OrderObservation a,
            Dictionary<string, long> counts, bool complete)
        {
            counts.TryGetValue(a.Id, out long n);

            return a.Quantity > 0 &&
                n <= a.Filled && a.Filled <= a.Quantity &&
                (a.State == OrderState.Filled) ==
                    (a.Filled == a.Quantity) &&
                (!complete || n == a.Filled) &&
                (a.Average == 0 ||
                 (a.Filled > 0 && Finite(a.Average) &&
                  a.Average > 0 &&
                  (n != a.Filled || ProvenAverage(a))));
        }

        private bool SeedTotals()
        {
            bool complete = true;
            var counts = new Dictionary<string, long>();
            var values = new Dictionary<string, double>();

            foreach (var f in initialExec.Values)
            {
                var a = f.Item3;

                if (a == null)
                {
                    complete = false;
                    continue;
                }

                if (!Terminal(a.State) ||
                    string.IsNullOrWhiteSpace(a.Id) ||
                    (a.Instrument == Instrument &&
                     f.Item2 % TickSize != 0))
                    return false;

                counts.TryGetValue(a.Id, out long n);
                values.TryGetValue(a.Id, out double v);
                counts[a.Id] = n + f.Item1;
                values[a.Id] = v + f.Item1 * f.Item2;
            }

            foreach (var p in counts)
                basisById.Add(p.Key, values[p.Key] / p.Value);

            foreach (var f in initialExec.Values)
                if (f.Item3 != null &&
                    !SeedRow(f.Item3, counts, complete))
                    return false;

            foreach (var a in initialOrders.Values)
                if (!SeedRow(a, counts, complete))
                    return false;

            return true;
        }

        private bool LinkAgrees(OrderObservation old,
            OrderObservation link)
        {
            if (link == null)
                return old == null || seedOrders.Contains(old.Id);

            if (old == null || !HistoryMatch(old, link, true) ||
                string.IsNullOrWhiteSpace(link.Id))
                return false;

            if (string.IsNullOrEmpty(link.Oco))
                return true;

            if (learnedOco.TryGetValue(link.Id, out var oco))
                return oco == link.Oco;

            if (string.IsNullOrEmpty(old.Oco) &&
                (!initialOrders.TryGetValue(link.Id, out var row) ||
                 row.Oco != link.Oco))
            {
                foreach (var pair in learnedOco)
                    if (pair.Key != link.Id && pair.Value == link.Oco)
                        return false;

                foreach (var other in initialOrders.Values)
                    if (other.Id != link.Id && other.Oco == link.Oco)
                        return false;
            }

            learnedOco[link.Id] = link.Oco;
            return true;
        }

        private bool HistoryMatch(OrderObservation a,
            OrderObservation b, bool firstOco = false)
        {
            return SameExecutionOrder(a, b, firstOco,
                (a.Average == 0 || ProvenAverage(a)) &&
                (ProvenAverage(b) ||
                 (b.Average == 0 &&
                  !object.ReferenceEquals(a.Order, b.Order))));
        }

        private bool InitialFillFor(string id)
        {
            foreach (var f in initialExec.Values)
                if (f.Item3?.Id == id)
                    return true;

            return false;
        }

        private bool HistoryOrder(OrderObservation old,
            OrderObservation a)
        {
            if (HistoryMatch(old, a))
                return true;

            return old.Type == OrderType.Market &&
                old.Filled > 0 &&
                !string.IsNullOrWhiteSpace(old.Id) &&
                InitialFillFor(old.Id) &&
                LinkAgrees(old, a);
        }

        private bool IdleFill(string id, int qty, double price,
            OrderObservation link)
        {
            if (initialExec.TryGetValue(id, out var e))
                return qty == e.Item1 && price == e.Item2 &&
                    LinkAgrees(e.Item3, link);

            return seenExecutions.TryGetValue(id, out var f) &&
                qty == f.Quantity && price == f.Price &&
                link != null && RetiredLink(link, f) && link.Name == f.Name &&
                link.Signal == f.Signal && link.Action == f.Action &&
                link.Instrument == Instrument &&
                ((!authorizedOnly && RetiredAlias(f, link.Id)) || link.Id == f.ObjectId ||
                 link.Id == f.CallbackOrderId);
        }

        private bool RetiredLink(OrderObservation a,
            ExecutionStamp f)
        {
            return !string.IsNullOrWhiteSpace(a.Id) &&
                initialOrders.TryGetValue(a.Id, out var row) &&
                (authorizedOnly
                    ? (row.Average == 0 || row.Average == f.Price) &&
                      (a.Average == 0 || a.Average == f.Price)
                    : (row.Average == 0 || ProvenAverage(row)) &&
                      (a.Average == 0 || ProvenAverage(a))) &&
                HistoryMatch(row, a);
        }

        private bool IdleOrder(OrderObservation a) =>
            !string.IsNullOrWhiteSpace(a.Id) &&
            initialOrders.TryGetValue(a.Id, out var old) &&
            HistoryOrder(old, a);

        private readonly Dictionary<string, OrderObservation>
            initialOrders =
                new Dictionary<string, OrderObservation>();

        private bool RetiredIntact(bool priorFees = true)
        {
            if (!authorizedOnly)
            {
                foreach (var a in historicalReferences)
                    if (!HistoryOrder(a, new OrderObservation(a.Order)))
                        return false;

                foreach (var p in retainedFills)
                    foreach (var fill in p.Value)
                        if (!OrdinaryOriginal(p.Key, fill, priorFees))
                            return false;
            }
            foreach (var p in initialExec)
            {
                var e = p.Value.Item5;

                if (!authorizedOnly && priorFees && p.Value.Item4 != PriorFee(e))
                    return false;
                if (entryActive && priorFees &&
                    priorExec.TryGetValue(p.Key, out var snap) &&
                    !object.ReferenceEquals(e, snap.Item5) &&
                    p.Value.Item4 != PriorFee(e))
                    earlyFee = true;

                if ((!authorizedOnly && e.Order == null) || e.ExecutionId != p.Key ||
                    !IdleFill(p.Key, e.Quantity, e.Price,
                        e.Order == null ? null :
                            new OrderObservation(e.Order)))
                    return false;
            }

            foreach (var p in seenExecutions)
            {
                if (entryActive && drillRows.ContainsKey(p.Key))
                    continue;

                var e = p.Value.Execution;

                if (e.ExecutionId != p.Key ||
                    e.Order == null ||
                    !IdleFill(p.Key, e.Quantity, e.Price,
                        new OrderObservation(e.Order)))
                    return false;
            }

            return true;
        }

        private bool IdleHistory(bool seed, bool immediate = false) => IdleHistory(seed, immediate, out _);

        private bool IdleHistory(bool seed, bool immediate, out bool contended)
        {
            contended = false;
            if (!seed && !RetiredIntact())
                return false;

            var ids = new HashSet<string>();
            var represented = new HashSet<string>();

            var execRows = Account.Executions;

            if (!TryRead(execRows, immediate ? 0 : -1))
            {
                contended = true;
                EvidenceBusy();
                return false;
            }

            try
            {
                foreach (Execution e in execRows)
                {
                    string id = e?.ExecutionId;
                    if (string.IsNullOrWhiteSpace(id) ||
                        !ids.Add(id))
                        return false;

                    var link = e.Order == null
                        ? null : new OrderObservation(e.Order);

                    if (link != null)
                        represented.Add(link.Id);

                    if (!authorizedOnly && (link == null || !Finite(PriorFee(e))))
                        return false;
                    if (seed)
                        initialExec.Add(id, Tuple.Create(
                            e.Quantity, e.Price, link, PriorFee(e), e));
                    else if (!IdleFill(id, e.Quantity, e.Price, link) ||
                        (initialExec.TryGetValue(id, out var seedFill) &&
                         (seedFill.Item4 != PriorFee(e) ||
                          (!object.ReferenceEquals(e, seedFill.Item5) &&
                           seedFill.Item4 != PriorFee(seedFill.Item5)))))
                        return false;
                    else if (seenExecutions.ContainsKey(id))
                        retiredExecRows.Add(id);
                }
            }
            finally
            {
                System.Threading.Monitor.Exit(execRows);
            }

            foreach (string id in initialExec.Keys)
                if (!ids.Contains(id))
                    return false;

            if (!retiredExecRows.IsSubsetOf(ids))
                return false;

            ids.Clear();

            var ordRows = Account.Orders;

            if (!TryRead(ordRows, immediate ? 0 : -1))
            {
                contended = true;
                EvidenceBusy();
                return false;
            }

            try
            {
                foreach (Order o in ordRows)
                {
                    var a = new OrderObservation(o);

                    if (!Terminal(a.State) ||
                        string.IsNullOrWhiteSpace(a.Id) ||
                        !ids.Add(a.Id))
                        return false;

                    represented.Add(a.Id);

                    if (seed)
                    {
                        seedOrders.Add(a.Id);
                        initialOrders.Add(a.Id, a);
                    }
                    else if (!IdleOrder(a))
                        return false;
                    else
                        seedOrders.Add(a.Id);
                }
            }
            finally
            {
                System.Threading.Monitor.Exit(ordRows);
            }

            if (seed && !SeedTotals())
                return false;

            if (seed)
                foreach (var e in initialExec.Values)
                {
                    var a = e.Item3;

                    if (e.Item1 <= 0 || !Finite(e.Item2) || e.Item2 <= 0)
                        return false;

                    if (a == null) continue;

                    if (string.IsNullOrWhiteSpace(a.Id))
                        return false;

                    if (initialOrders.TryGetValue(a.Id, out var row))
                    {
                        if (!LinkAgrees(row, a) || a.Filled < e.Item1)
                            return false;
                    }
                    else if (Terminal(a.State))
                    {
                        if (a.Filled < e.Item1 || a.Filled > a.Quantity)
                            return false;

                        initialOrders.Add(a.Id, a);
                        seedOrders.Add(a.Id);
                    }
                }

            if (seed)
            {
                string Group(OrderObservation a) =>
                    learnedOco.TryGetValue(a.Id, out var g)
                        ? g : a.Oco;

                long missing = 0;

                foreach (var a in initialOrders.Values)
                {
                    missing += a.Filled;

                    if (a.Type == OrderType.Market &&
                        !string.IsNullOrEmpty(Group(a)))
                        foreach (var b in initialOrders.Values)
                            if (a.Id != b.Id && Group(a) == Group(b))
                                return false;
                }

                foreach (var f in initialExec.Values)
                    missing -= f.Item1;

                if (missing > 0) return false;
            }

            if (!authorizedOnly && seed)
                historicalReferences.AddRange(initialOrders.Values);
            return seedOrders.IsSubsetOf(represented);
        }

        private static bool SameExecutionOrder(
            OrderObservation a, OrderObservation b,
            bool firstOco = false, bool verifiedAverage = false)
        {
            return a.Id == b.Id &&
                ((a.Oco ?? "") == (b.Oco ?? "") ||
                 (firstOco && string.IsNullOrEmpty(a.Oco))) &&
                a.Name == b.Name && a.Instrument == b.Instrument &&
                a.Signal == b.Signal && a.Action == b.Action &&
                a.Quantity == b.Quantity && a.Filled == b.Filled &&
                a.State == b.State &&
                (a.Average.Equals(b.Average) || verifiedAverage) &&
                SameTerms(a, b);
        }

        private void KeepExecutionOrder(string id, Order o)
        {
            if (seenExecutions.ContainsKey(id)) return;

            var a = new OrderObservation(o);

            if (!drillRows.TryGetValue(id, out var first))
                drillRows.Add(id, a);
            else if (!SameExecutionOrder(first, a) &&
                !earlyAliases.Exists(x =>
                    x.Item1 == id && SameExecutionOrder(x.Item2, a)))
                earlyAliases.Add(Tuple.Create(id, a));
        }

        private bool RowMatches(OrderObservation a, ExecutionStamp s)
        {
            if (a.Instrument != Instrument || a.Name != s.Name ||
                (a.Type == OrderType.Market &&
                 (a.Oco ?? "") != (s.Oco ?? "")) ||
                a.Signal != s.Signal || a.Action != s.Action ||
                string.IsNullOrWhiteSpace(a.Id) || a.Quantity != 1 ||
                a.Filled < 0 || a.Filled > a.Quantity ||
                (a.State == OrderState.PartFilled &&
                 a.Filled == a.Quantity) ||
                (Terminal(a.State) && a.Filled != s.Quantity) ||
                (a.Average != 0 && a.Average != s.Price) ||
                (drillAverages.TryGetValue(s.Name, out var avg) &&
                 avg != 0 && avg != s.Price))
                return false;

            if (a.Name == entryName)
                return !BadDrillEntry(a) &&
                    (!Terminal(a.State) ||
                     !entryTerminalState.HasValue ||
                     entryTerminalState == a.State) &&
                    (a.Id == s.ObjectId ||
                     a.Id == s.CallbackOrderId ||
                     entryIds.Contains(a.Id));

            return closes.Exists(c =>
                c.Name == a.Name && c.Ids.Contains(a.Id) &&
                !BadLeg(c, a) && !DrillLegConflict(c, a) &&
                (!Terminal(a.State) || !c.Settled ||
                 c.State == a.State));
        }

        private readonly Dictionary<string, string> drillOco =
            new Dictionary<string, string>();

        private void DrillOrder(OrderObservation a)
        {
            if (!entryActive || pType != 4) return;
            if (a.Signal == entryName &&
                (a.Filled > 0 || a.State == OrderState.Filled))
                protectiveFill = true;

            if (!string.IsNullOrEmpty(a.Oco))
            {
                if (learnedOco.ContainsValue(a.Oco))
                    drillPrices[""] = double.NaN;

                foreach (var saved in initialOrders.Values)
                    if (saved.Oco == a.Oco)
                        drillPrices[""] = double.NaN;
            }

            foreach (var prior in priorExec.Values)
            {
                var pastOrder = prior.Item3;
                if (pastOrder == null) continue;

                if ((!string.IsNullOrEmpty(a.Id) &&
                     pastOrder.Id == a.Id) ||
                    (!string.IsNullOrEmpty(a.Oco) &&
                     pastOrder.Oco == a.Oco))
                    drillPrices[""] = double.NaN;
            }

            if (priorOrders.Contains(a.Id) &&
                (a.Name == entryName || a.Signal == entryName ||
                 DrillId(a.Id) || closes.Exists(c =>
                     c.Requested > 0 && c.Name == a.Name)))
                drillPrices[""] = double.NaN;

            if (!string.IsNullOrEmpty(a.Oco))
                foreach (var historic in priorTerms.Values)
                    if (historic.Oco == a.Oco &&
                        historic.Id != a.Id)
                        drillPrices[""] = double.NaN;

            DrillFill(a.Name, a.State, a.Average);

            if (a.Filled < 0 || a.Filled > a.Quantity ||
                (a.Quantity > 0 && a.Filled == a.Quantity &&
                 (a.State == OrderState.Cancelled ||
                  a.State == OrderState.Rejected ||
                  a.State == OrderState.PartFilled)))
                drillPrices[""] = double.NaN;

            if (a.Name != entryName &&
                !closes.Exists(c =>
                    c.Requested > 0 && c.Name == a.Name))
                return;

            string oco = a.Oco ?? "";
            if (oco.Length != 0 &&
                (closes.Exists(c => c.Bracket && c.Oco == oco) ||
                 (drillOco.ContainsValue(oco) &&
                  !drillOco.ContainsKey(a.Name))))
                drillPrices[""] = double.NaN;

            if (drillOco.TryGetValue(a.Name, out var old) &&
                old != oco)
                drillPrices[""] = double.NaN;
            else
                drillOco[a.Name] = oco;
        }

        private void DrillFill(string name, OrderState state, double avg)
        {
            if (pType != 4 || !entryActive ||
                (avg == 0 && state != OrderState.PartFilled))
                return;

            name = name ?? "";
            double old;

            if (drillAverages.TryGetValue(name, out old) && old != 0)
            {
                if (avg != 0 && avg != old)
                    drillPrices[""] = double.NaN;
                return;
            }

            drillAverages[name] = avg;
        }

        private double PriorFee(Execution e)
        {
            if (authorizedOnly && VerifiedRoundTurn < 0) return 0;
            try { return e.Commission; }
            catch { return double.NaN; }
        }

        private bool PriorLink(string id, OrderObservation frozen,
            Order order)
        {
            if (order == null)
                return frozen == null;

            var a = new OrderObservation(order);

            if (frozen != null && HistoryMatch(frozen, a))
                return true;

            var retained = priorExec[id].Item5.Order;

            if (retained == null)
                return false;

            if (!initialExec.TryGetValue(id, out var first) ||
                first.Item3 == null)
                return false;

            return (frozen == null ||
                    HistoryMatch(frozen, a, true)) &&
                LinkAgrees(first.Item3,
                    new OrderObservation(retained)) &&
                LinkAgrees(first.Item3, a);
        }

        private bool ExecutionsAgree() =>
            CheckDrillExecutions(true);

        private bool CheckDrillExecutions(bool priorFees, EvidenceRead read = null)
        {
            if (!entryActive) return true;

            if (!RetiredIntact(priorFees))
            {
                if (pType == 4) invalidHistory = true;
                else accountingDispute = true;
                LatchFromWorker("unexplained account history");
            }

            foreach (var old in priorTerms.Values)
                if (!HistoryOrder(old,
                    new OrderObservation(old.Order)))
                    drillPrices[""] = double.NaN;

            foreach (var pair in priorExec)
            {
                var frozen = pair.Value;
                var original = frozen.Item5;
                var priorOrder = original.Order;

                if (original.ExecutionId != pair.Key ||
                    original.Quantity != frozen.Item1 ||
                    !original.Price.Equals(frozen.Item2) ||
                    !PriorLink(pair.Key, frozen.Item3, priorOrder))
                    drillPrices[""] = double.NaN;

                if (priorFees && (!Finite(frozen.Item4) ||
                    frozen.Item4 != PriorFee(original)))
                    earlyFee = true;
            }

            var rows = Account.Executions;
            if (!TryRead(rows, 0))
                return EvidenceBusy(read);
            try
            {
                var ids = new HashSet<string>(StringComparer.Ordinal);
                var links = new HashSet<string>();
                foreach (Execution e in rows)
                {
                    string id = e?.ExecutionId;
                    var o = e?.Order;

                    if (o != null && o.FromEntrySignal == entryName &&
                        e.Quantity > 0)
                        protectiveFill = true;

                    if (string.IsNullOrWhiteSpace(id) ||
                        (beforeEntry.Contains(id) &&
                         (o?.Name == entryName ||
                          o?.FromEntrySignal == entryName)))
                    {
                        drillPrices[""] = double.NaN;
                        continue;
                    }

                    if (beforeEntry.Contains(id))
                    {
                        if (o != null)
                            links.Add(o.OrderId);

                        if (!ids.Add(id) ||
                            !priorExec.TryGetValue(id, out var b) ||
                            e.Quantity != b.Item1 ||
                            !e.Price.Equals(b.Item2) ||
                            !PriorLink(id, b.Item3, o))
                            drillPrices[""] = double.NaN;

                        if (priorFees &&
                            priorExec.TryGetValue(id, out var previous) &&
                            !object.ReferenceEquals(e, previous.Item5) &&
                            previous.Item4 != PriorFee(e))
                            earlyFee = true;
                        continue;
                    }

                    if (seenExecutions.TryGetValue(id, out var past) &&
                        !drillRows.ContainsKey(id))
                    {
                        var link = o == null ? null : new OrderObservation(o);

                        if (!ids.Add(id) ||
                            !IdleFill(id, e.Quantity, e.Price, link))
                            drillPrices[""] = double.NaN;
                        else
                        {
                            links.Add(link.Id);
                            retiredExecRows.Add(id);
                            beforeEntry.Add(id);

                            priorExec.Add(id, Tuple.Create(
                                e.Quantity, e.Price, link,
                                past.Commission, e));

                            if (priorFees && PriorFee(e) != past.Commission)
                                earlyFee = true;
                        }

                        continue;
                    }

                    if (pType != 4)
                    {
                        if (!ids.Add(id) || !TrackFill(id, e, priorFees))
                            invalidHistory = true;
                        continue;
                    }
                    ExecutionStamp known;
                    OrderObservation first;

                    if (!ids.Add(id) || o == null || o.Instrument != Instrument ||
                        (drillRows.TryGetValue(id, out first) &&
                         (first.Name != o.Name ||
                          first.Signal != (o.FromEntrySignal ?? "") ||
                          first.Action != o.OrderAction)) ||
                        (seenExecutions.TryGetValue(id, out known) &&
                         !object.ReferenceEquals(o, known.Order) &&
                         !RowMatches(new OrderObservation(o), known)))
                    {
                        drillPrices[id] = double.NaN;
                        continue;
                    }

                    KeepExecutionOrder(id, o);
                    if (VerifiedRoundTurn >= 0 &&
                        !seenExecutions.ContainsKey(id))
                    {
                        try
                        {
                            double fee = e.Commission;
                            if ((CashOnly && fee != 0) ||
                                (firstFees.TryGetValue(id, out var priorFee) &&
                                 priorFee != fee))
                                earlyFee = true;
                            firstFees[id] = fee;
                        }
                        catch (Exception) { earlyFee = true; }
                    }

                    double px;
                    drillPrices[id] = e.Quantity == 1 &&
                        (!drillPrices.TryGetValue(id, out px) ||
                         px == e.Price)
                        ? e.Price : double.NaN;
                }

                listedExec.UnionWith(ids);

                foreach (string id in ids)
                    if (seenExecutions.ContainsKey(id))
                        observedExec.Add(id);

                lastLinks = links;
                lastExecRows = ids;
            }
            finally { System.Threading.Monitor.Exit(rows); }

            if (pType != 4)
                return OrdinaryExecutions(priorFees);

            foreach (var id in drillRows.Keys)
                if (seenExecutions.TryGetValue(id, out var stamp))
                {
                    var o = stamp.Execution.Order;
                    if (object.ReferenceEquals(stamp.Order, o)) continue;

                    if (o == null)
                    {
                        drillPrices[id] = double.NaN;
                        continue;
                    }

                    var a = new OrderObservation(o);
                    DrillOrder(a);

                    if (!RowMatches(a, stamp) &&
                        !earlyAliases.Exists(x =>
                            x.Item1 == id &&
                            SameExecutionOrder(x.Item2, a)))
                        earlyAliases.Add(Tuple.Create(id, a));
                }

            var missing = new HashSet<string>(drillAverages.Keys);
            foreach (var p in drillPrices)
            {
                ExecutionStamp s;
                if (!seenExecutions.TryGetValue(p.Key, out s) ||
                    s.Quantity != 1 || s.Price != p.Value ||
                    s.Price % TickSize != 0 ||
                    earlyAliases.Exists(x =>
                        x.Item1 == p.Key && !RowMatches(x.Item2, s)) ||
                    !RowMatches(drillRows[p.Key], s))
                    return false;

                missing.Remove(s.Name);
                var attached = s.Execution.Order;
                if (attached == null ||
                    !RowMatches(new OrderObservation(attached), s))
                    return false;

                if (s.Execution.Quantity != 1 ||
                    s.Execution.Price != s.Price ||
                    s.Execution.ExecutionId != p.Key)
                {
                    drillPrices[p.Key] = double.NaN;
                    return false;
                }
            }
            return missing.Count == 0;
        }
        private readonly HashSet<string> retired = new HashSet<string>(StringComparer.Ordinal);
        private readonly HashSet<string> retiredEmpty =
            new HashSet<string>();

        // A callback's cumulative fill is independent of the execution stream and of the mutable Order.
        private sealed class CloseState
        {
            public Order Order;
            public Order ReturnOnly;
            public OrderObservation TerminalLeg, DrillTerms, Terms;
            public int OriginalQty;
            public readonly HashSet<int> Sizes = new HashSet<int>();
            public string Name;
            public OrderState State;
            public int Requested, Reported, Executed, TerminalQty = -1;
            public string Oco;
            public DateTime Sent;
            public double TelQuote;
            public readonly HashSet<string> Ids = new HashSet<string>(StringComparer.Ordinal);
            public readonly List<Order> References = new List<Order>();
            public bool Acknowledged, Ignored, Triggered, NeedsIndependentRow;
            public bool Settled { get { return Acknowledged && TerminalQty >= 0 && TerminalQty == Executed && Reported == Executed; } }
            public bool Bracket { get { return IsBracket(Name); } }
        }
        private static bool IsBracket(string name) => name == "Stop loss" || name == "Profit target";
        private sealed class ClosingFill
        {
            public CloseState Close;
            public string Id;
            public DateTime Date;
            public double Price;
            public int Qty;
        }
        // Freeze evidence while reading Account.Orders. NT may reuse/mutate the object.
        private sealed class OrderObservation
        {
            public readonly Order Order;
            public readonly string Name, Id, Oco, Signal;
            public readonly int Filled, Quantity;
            public readonly OrderState State;
            public readonly OrderType Type;
            public readonly OrderAction Action;
            public readonly Instrument Instrument;
            public readonly double Stop, Limit, Average;
            public bool RequireRefresh, FirstBound;

            public OrderObservation(Order o)
            {
                Order = o; Name = o.Name; Id = o.OrderId; Oco = o.Oco; Signal = o.FromEntrySignal ?? "";
                Filled = o.Filled; Quantity = o.Quantity; State = o.OrderState;
                Average = o.AverageFillPrice;
                Stop = o.StopPrice; Limit = o.LimitPrice; Type = o.OrderType;
                Action = o.OrderAction; Instrument = o.Instrument;
            }

            // Use the callback arguments with the identity frozen before logging.
            public OrderObservation(OrderObservation leg, int qty, double stop, double limit, OrderType type,
                OrderState state, int filled, double average = 0, string id = null)
            {
                Average = average;
                Order = leg.Order; Name = leg.Name; Id = id ?? leg.Id; Oco = leg.Oco; Signal = leg.Signal;
                Action = leg.Action; Instrument = leg.Instrument; State = state; Filled = filled;
                Quantity = qty; Stop = stop; Limit = limit; Type = type;
            }
        }
        private readonly List<OrderObservation> unbound = new List<OrderObservation>();
        private readonly Queue<string> evidenceNotes =
            new Queue<string>();
        private sealed class Lot
        {
            public double Stop, Target;
            public int Qty;
        }
        private readonly List<Lot> lots = new List<Lot>();
        private readonly List<CloseState> closes = new List<CloseState>();
        private readonly List<ClosingFill> pending = new List<ClosingFill>(), realized = new List<ClosingFill>();
        private CloseState attempt;
        private readonly HashSet<int> drills = new HashSet<int>();
        private DateTime lastDrillBar;
        private bool completedAnalyzerRange, fundedAtSessionEnd, fundedLastBar, fundedRunFailed;
        private bool lastFundedNonflat, usedFundedException;
        private DateTime requestedFundedEnd, lastFundedSecondary, secondaryClose;
        private readonly HashSet<DateTime> fundedExceptions = new HashSet<DateTime>();
        // All funded settlements require terminal orders and their executions.
        private sealed class FundedOrder
        {
            public readonly List<Order> Aliases = new List<Order>();
            public readonly Dictionary<int, double> Claimed =
                new Dictionary<int, double>();
            public readonly Dictionary<int, double> Actual =
                new Dictionary<int, double>();
            public string Id, Name, Signal, Oco;
            public OrderAction Action;
            public int Quantity, Reported, Executed;
            public double TerminalAverage, Value;
            public bool SawFill, EvidenceConflict, BoundFpx;
            public OrderState? FirstTerminal;
            public int FirstCount;
            public double FirstAverage, Limit, Planned;
            public string SeenOco, SeenId;
            public int HighFill;
            public double Worst;
            public int Side;
            public OrderState? TerminalState;
            public bool Settled { get { return TerminalState.HasValue && Reported == Executed; } }
        }
        private readonly List<FundedOrder> fundedOrders = new List<FundedOrder>();
        private FundedOrder fundedFpx;
        private readonly HashSet<string> fundedExecIds = new HashSet<string>(StringComparer.Ordinal);
        private double fundedEntryValue;
        private int fundedEntryFills;
        private DateTime fundedSettledDate = DateTime.MinValue;
        // MFFU Rapid EOD preset 21. Payouts simulated only in the Analyzer.
        private bool fUseS6, fUseOpen, fUseMid, fMin1;
        private double fShareS6, fShareOpen, fShareMid, fTargetMult, fRiskFrac, fRiskFrac2, fDayCap, fDayLossCap, fReserve;
        private int fMicros;
        private const double FundedMargin = 100, StuckRoom = 400, PayoutMin = 500, Buffer = 2100;
        private double dayPnl, fLastPostPayout;
        private int fPayouts;
        private StreamWriter payoutLog;

        // ---------- position ----------
        private int pos, n, typ;
        private double epx;
        private bool pen, pex;
        private int pSide, pType, pN;
        private double pSt, pTg;
        private string entryName = "";
        private int tradeNo;
        private int filledQty, exitQty;
        private double exitValue;
        private DateTime entryTime;
        private double stopTicksUsed, targetTicksUsed;
        private StreamWriter tradeLog;

        // ---------- Strategy 6 on 59-minute bars ----------
        private readonly List<double> s6c = new List<double>(), s6h = new List<double>(), s6l = new List<double>();
        private readonly List<double> s6single = new List<double>(), s6div = new List<double>(), s6pfe = new List<double>();
        private DStoch s6dsi, s6ds;
        private int s6pos;
        private DateTime s6Date = DateTime.MinValue;

        // ---------- VORB (from OpenVORB.cs) ----------
        private const int CashFirst = 511, OpeningLast = 525, SignalFirst = 540, SignalLast = 885, CashLast = 900, HistoryLength = 120;
        private sealed class CashSession { public double Reference; public double Close; public double OpeningFraction; }
        private readonly List<CashSession> history = new List<CashSession>(HistoryLength);
        private readonly Queue<double> quarterCloses = new Queue<double>(2);
        private SessionIterator sessionIterator;
        private DateTime vDate = DateTime.MinValue;
        private DateTime sessionEnd = DateTime.MinValue;
        private bool shortened, blocked, hasReference, consumed, highVolatility, pendingCandle;
        private double referenceOpen, openingHigh, openingLow, cashOpen, openingClose, openingFraction, quarterHigh, quarterLow, cashVolume, cashPriceVolume;
        private int lastCashMinute, pendingMinute, pendingSide;

        // ---------- VBreak2 (from OpenVBreak2.cs) ----------
        private const int CmeOpen = 17 * 60;
        private const int VbWindowStart = 600, VbLastEntry = 840, VbWindowEnd = 870, VbBarMinutes = 30;
        private const double VbLongBarrier = 0.45, VbShortBarrier = 0.12;
        private const int VbLongSL = 177, VbLongTP = 457, VbShortSL = 390, VbShortTP = 130;
        private readonly Queue<double> priorRanges = new Queue<double>();
        private DateTime vbDate = DateTime.MinValue;
        private bool vbValid;
        private double vbOpen, vbHigh, vbLow, vbPV, vbVol, vbAtr;
        private int vbBucket, vbBucketCount;
        private bool vbComplete;

        private sealed class DStoch
        {
            private readonly int period;
            private readonly List<double> p1 = new List<double>(), p2 = new List<double>(), p3 = new List<double>(), k = new List<double>();
            public DStoch(int period) { this.period = period; }
            public int Count { get { return k.Count; } }
            public double K(int ago) { return k[k.Count - 1 - ago]; }
            private static double Ema(List<double> y, double v, int n) { return y.Count == 0 ? v : v * (2.0 / (1 + n)) + (1 - 2.0 / (1 + n)) * y[y.Count - 1]; }
            public void Add(double v, List<double> hi, List<double> lo)
            {
                int t = hi.Count - 1, a = Math.Max(0, t - period + 1);
                double mh = double.MinValue, ml = double.MaxValue;
                for (int i = a; i <= t; i++) { mh = Math.Max(mh, hi[i]); ml = Math.Min(ml, lo[i]); }
                double r = mh - ml, v1;
                if (Math.Abs(r) < 1e-10) v1 = p1.Count == 0 ? 50 : p1[p1.Count - 1];
                else v1 = Math.Min(100, Math.Max(0, 100 * (v - ml) / r));
                p1.Add(v1);
                p2.Add(Ema(p2, v1, 3));
                int t2 = p2.Count - 1, a2 = Math.Max(0, t2 - period + 1);
                double m2h = double.MinValue, m2l = double.MaxValue;
                for (int i = a2; i <= t2; i++) { m2h = Math.Max(m2h, p2[i]); m2l = Math.Min(m2l, p2[i]); }
                double s = m2h - m2l, v3;
                if (Math.Abs(s) < 1e-10) v3 = p3.Count == 0 ? 50 : p3[p3.Count - 1];
                else v3 = Math.Min(100, Math.Max(0, 100 * (p2[t2] - m2l) / s));
                p3.Add(v3);
                k.Add(Ema(k, v3, 3));
            }
        }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "FastFunded50K_MFFU";
                Description = "MFFU Rapid EOD $50K Sim-Funded only. MNQ preset 21 uses VORB and VBreak2 with mandatory Tier-1 news protection in realtime.";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 20;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.UniqueEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IncludeCommission = false;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                TraceOrders = false;
                IsInstantiatedOnEachOptimizationIteration = true;

                BacktestChain = false;
                ChainStart = new DateTime(2019, 11, 25);
                AccountStartBalance = 50000;
                FloorOverride = 0;
                ProfitTarget = 3000;
                TrailingDrawdown = 2000;
                FloorLock = 100;
                AbandonBelowRoom = 1000;
                DeadRoom = 60;
                NewAccountDelayMinutes = 30;
                MaxMicros = 30;
                EnforceTier1NewsBlackout = true;
                NewsBlackoutPadMinutes = 5;
                ExtraNewsBlackouts = "";
                NewsScheduleValidThrough = "2027-12-31";
                CostPerMicro = 2.0;
                ShareNight = 0.20;
                ShareOpen = 0.30;
                ShareMidday = 0.20;
                TradeLogPath = "";
                DrillTimes = "";
                DrillSide = 0;
                DrillStopTicks = 40;
                DrillTargetTicks = 80;
                DrillHoldMinutes = 10;
                DrillAccount = "";
                DrillOnly = false;
                VerifiedRoundTurn = -1;
                FundedEndDate = "";
                FundedDataExceptions = "";
                CashOnlyEntryPerMicro = -1;
            }
            else if (State == State.Configure)
            {
                if (!BacktestChain) TraceOrders = true;
                AddDataSeries(BarsPeriodType.Minute, 59);
            }
            else if (State == State.DataLoaded)
            {
                Print("FastFunded50K_MFFU v3, module " +
                    typeof(FastFunded50K_MFFU).Module.ModuleVersionId +
                    ", Calculate=" + Calculate);
                barTimeZone = NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo;
                chicago = TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");
                sessionIterator = new SessionIterator(Bars);
                s6dsi = new DStoch(14);
                s6ds = new DStoch(10);
                LoadTier1Calendar();
                if (BacktestChain && Funded && !string.IsNullOrEmpty(FundedEndDate) &&
                    (!DateTime.TryParseExact(FundedEndDate, "yyyy-MM-dd", Inv, DateTimeStyles.None, out requestedFundedEnd) ||
                     requestedFundedEnd < ChainStart.Date))
                    throw new ArgumentException("FundedEndDate must be the last requested trading date (yyyy-MM-dd).");
                if (BacktestChain && Funded && !string.IsNullOrEmpty(FundedDataExceptions))
                    foreach (string part in FundedDataExceptions.Split(','))
                    {
                        DateTime date;
                        if (!DateTime.TryParseExact(part.Trim(), "yyyy-MM-dd", Inv, DateTimeStyles.None, out date))
                            throw new ArgumentException("FundedDataExceptions requires comma-separated Chicago dates (yyyy-MM-dd).");
                        fundedExceptions.Add(date);
                    }
                if (Funded) SetFundedPreset();
                ready = Instrument.MasterInstrument.Name == "MNQ" && BarsPeriod.BarsPeriodType == BarsPeriodType.Minute && BarsPeriod.Value == 1
                    && Math.Abs(Instrument.MasterInstrument.PointValue - 2.0) < 1e-9;
                if (!ready)
                    Print("FastFunded50K_MFFU: runs only on MNQ 1-minute bars; nothing will be traded here.");
                if (BacktestChain)
                {
                    string path = TradeLogPath;
                    if (string.IsNullOrEmpty(path))
                    {
                        string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastFunded50K_MFFU");
                        Directory.CreateDirectory(dir);
                        path = Path.Combine(dir, "chain_" + DateTime.Now.ToString("yyyyMMdd_HHmmss", CultureInfo.InvariantCulture) + ".csv");
                    }
                    else
                    {
                        if (!string.Equals(Path.GetExtension(path), ".csv", StringComparison.OrdinalIgnoreCase))
                            throw new ArgumentException("TradeLogPath must be a CSV file");
                        path = Path.GetFullPath(path);
                        foreach (string sibling in new[] { "FastEval50K", "FastPass50K", "FastFunded50K", "FastEval50K_MFFU" })
                        {
                            string root = Path.GetFullPath(Path.Combine(NinjaTrader.Core.Globals.UserDataDir, sibling));
                            if (path.StartsWith(root + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                                throw new ArgumentException("TradeLogPath cannot be in another strategy directory");
                        }
                    }
                    tradeLog = new StreamWriter(path, false, Encoding.ASCII);
                    if (Funded)
                    {
                        payoutLog = new StreamWriter(Path.ChangeExtension(path, null) + "_payouts.csv", false, Encoding.ASCII);
                        payoutLog.WriteLine("date,account,amount,balance_after");
                    }
                    tradeLog.WriteLine("entry_time,exit_time,side,n,entry,exit,type,account,x_after,why,stop_ticks,target_ticks,floor,yardstick");
                }
            }
            else if (State == State.Realtime)
            {
                if (BacktestChain)
                {
                    Print("FastFunded50K_MFFU: chain mode refused in realtime. No live orders or drills.");
                    return;
                }
                if (ready)
                {
                    try { StartLive(); }
                    catch (Exception e) { validated = false; Hold("live startup failed: " + e.Message); }
                }
                else
                {
                    if (!string.IsNullOrEmpty(DrillTimes))
                    {
                        Hold("drills off: requires MNQ 1-minute bars");
                    }
                }
            }
            else if (State == State.Terminated)
            {
                bool wasValidated;
                lock (holdLock)
                {
                    wasValidated = validated;
                    if (!BacktestChain &&
                        connectionCheck == ConnectionCheck.Deferred)
                        ConnectionLost(SavedLoss());

                    if (!BacktestChain)
                        connectionCheck = ConnectionCheck.Complete;
                    terminating = true;
                    liveStarted = validated = false;
                }
                run = null;
                if (watchTimer != null) { watchTimer.Dispose(); watchTimer = null; }
                if (cashAccount != null) { cashAccount.AccountItemUpdate -= CashUpdate; cashAccount = null; }
                if (BacktestChain && Funded && payoutLog != null)
                {
                    // Even a dead account or a day without a payout must prove range completion.
                    if (fundedRunFailed || !completedAnalyzerRange || lastFundedSecondary != requestedFundedEnd ||
                        secondaryClose != sessionEnd ||
                        !TrySettleFundedDay(DateTime.MinValue)) fundedRunFailed = true;
                    Print(string.Format(Inv, "FastFunded50K_MFFU: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}",
                        fundedRunFailed ? "FAILED, final settlement withheld" : "COMPLETE",
                        requestedFundedEnd, botDate, lastFundedSecondary, usedFundedException));
                }
                if (!BacktestChain && instanceLock == null)
                    FlushHold();
                if (instanceLock != null)
                {
                    FlushCashLog();
                    FlushHold();
                    Note("watchdog stopped, recovery required=" + recoveryRequired + " " + pendingSignal +
                        ", stateOk=" + stateOk + ", validated=" + wasValidated + ", run=" + runId);
                    instanceLock.Dispose();
                    instanceLock = null;
                }
                if (tradeLog != null) { tradeLog.Flush(); tradeLog.Dispose(); tradeLog = null; }
                if (payoutLog != null) { payoutLog.Flush(); payoutLog.Dispose(); payoutLog = null; }
            }
        }

        // ---------- time ----------
        // All releases are Chicago wall times. The two November 17, 2027 listings
        // share one guard. User additions can duplicate a built-in release safely.
        private void LoadTier1Calendar()
        {
            var events = new SortedSet<DateTime>();
            AddReleases(events, 13, 0, // FOMC statements
                "2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09 " +
                "2027-01-27 2027-03-17 2027-04-28 2027-06-09 2027-07-28 2027-09-15 2027-11-17");
            AddReleases(events, 13, 0, // FOMC minutes
                "2026-02-18 2026-04-08 2026-05-20 2026-07-08 2026-08-19 2026-10-07 2026-11-18 2026-12-30 " +
                "2027-02-17 2027-04-07 2027-05-19 2027-06-30 2027-08-18 2027-10-06 2027-11-17 2027-12-08");
            AddReleases(events, 7, 30, // CPI
                "2026-12-10 2027-01-13 2027-02-11 2027-03-10 2027-04-13 2027-05-12 2027-06-10 " +
                "2027-07-14 2027-08-11 2027-09-14 2027-10-14 2027-11-10 2027-12-10");
            AddReleases(events, 7, 30, // Employment Situation (NFP)
                "2026-12-04 2027-01-08 2027-02-05 2027-03-05 2027-04-02 2027-05-07 2027-06-04 " +
                "2027-07-02 2027-08-06 2027-09-03 2027-10-08 2027-11-05 2027-12-03");

            if (!DateTime.TryParseExact(NewsScheduleValidThrough, "yyyy-MM-dd", Inv, DateTimeStyles.None, out newsValidThrough))
            {
                RejectCalendar("NewsScheduleValidThrough requires yyyy-MM-dd");
                return;
            }
            if (!string.IsNullOrEmpty(ExtraNewsBlackouts))
                foreach (string item in ExtraNewsBlackouts.Split(';'))
                {
                    DateTime release;
                    if (!DateTime.TryParseExact(item, "yyyy-MM-dd@HH:mm", Inv, DateTimeStyles.None, out release))
                    {
                        RejectCalendar("ExtraNewsBlackouts requires semicolon-separated yyyy-MM-dd@HH:mm Chicago timestamps");
                        return;
                    }
                    events.Add(release);
                }
            tier1Events.Clear();
            tier1Events.AddRange(events);
        }

        private static void AddReleases(SortedSet<DateTime> events, int hour, int minute, string dates)
        {
            foreach (string date in dates.Split(' '))
                events.Add(DateTime.ParseExact(date, "yyyy-MM-dd", Inv).AddHours(hour).AddMinutes(minute));
        }

        private void RejectCalendar(string reason)
        {
            if (BacktestChain) throw new ArgumentException(reason);
            Hold(reason);
        }

        private bool NewsCalendarCurrent(DateTime tradingDate)
        {
            if (tradingDate <= newsValidThrough) return true;
            Hold("MFFU Tier-1 news calendar expired; update ExtraNewsBlackouts and NewsScheduleValidThrough before trading");
            return false;
        }

        private bool IsInTier1NewsBlackout(DateTime chicagoTime, out DateTime nextEvent)
        {
            return Tier1Window(chicagoTime, true, out nextEvent);
        }

        // Entries include the extra pre-release bar and the exact release + pad
        // instant. Flattening starts at release - pad and ends just before + pad.
        private bool Tier1Window(DateTime chicagoTime, bool entry, out DateTime nextEvent)
        {
            TimeSpan pad = TimeSpan.FromMinutes(NewsBlackoutPadMinutes);
            foreach (DateTime ev in tier1Events)
            {
                TimeSpan since = chicagoTime - ev;
                if (since > pad || (!entry && since == pad)) continue;
                nextEvent = ev;
                return since >= -(entry ? pad + TimeSpan.FromMinutes(1) : pad);
            }
            nextEvent = DateTime.MinValue;
            return false;
        }

        private DateTime NextPreNewsFlattenDeadline(DateTime entryChicagoTime, DateTime slotDeadline)
        {
            if (!EnforceTier1NewsBlackout) return slotDeadline;
            TimeSpan pad = TimeSpan.FromMinutes(NewsBlackoutPadMinutes);
            foreach (DateTime ev in tier1Events)
            {
                if (ev.Date > entryChicagoTime.Date) break;
                if (ev.Date == entryChicagoTime.Date && ev - entryChicagoTime > pad && ev - pad < slotDeadline)
                    return ev - pad;
            }
            return slotDeadline;
        }

        private void Clock(DateTime stamp, out int m, out int clock, out DateTime tradingDate)
        {
            DateTime ct = TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(stamp, DateTimeKind.Unspecified), barTimeZone, chicago);
            clock = ct.Hour * 60 + ct.Minute;
            m = (clock - 1020 + 1440) % 1440;
            if (m == 0) m = 1440;
            tradingDate = clock > 1020 ? ct.Date.AddDays(1) : ct.Date;
        }

        private bool TradingAllowed(DateTime tradingDate)
        {
            if (!ready) return false;
            if (BacktestChain) return State == State.Historical && tradingDate >= ChainStart.Date;   // the Analyzer mode never trades in real time
            return State == State.Realtime && liveStarted && validated && !terminating && status == "" &&
                !held && connectionCheck == ConnectionCheck.Complete && !awaitingCash && !entryActive &&
                !recoveryRequired && tradingDate == botDate && tradingDate == lastEodDate;
        }

        protected override void OnBarUpdate()
        {
            barEnterTs = BarsInProgress == 0 && State == State.Realtime ? Stopwatch.GetTimestamp() : 0;
            if (!ready) return;
            if (BacktestChain && State != State.Historical) return;          // the Analyzer mode never runs in real time
            if (BacktestChain && Funded) RememberFundedConflicts();
            if (BarsInProgress == 1)
            {
                if (BacktestChain && Funded && requestedFundedEnd != DateTime.MinValue)
                {
                    int secondaryMinute, secondaryClock; DateTime secondaryDate;
                    Clock(Times[1][0], out secondaryMinute, out secondaryClock, out secondaryDate);
                    CheckFundedRange(secondaryDate);
                    lastFundedSecondary = secondaryDate;
                    secondaryClose = ToChicago(Times[1][0]);
                }
                OnStrategy6Bar();
                return;
            }
            if (BarsInProgress != 0) return;

            int m, clock; DateTime date;
            Clock(Time[0], out m, out clock, out date);

            if (BacktestChain && pos != 0 && !pen && Position.MarketPosition == MarketPosition.Flat)
            {
                if (Funded) FailFundedRun("Unexplained flat strategy position");
                pos = 0; n = 0; pex = false; filledQty = 0; exitQty = 0; exitValue = 0;
            }
            if (!BacktestChain) TelBar();
            if (date != botDate) NewBotDay(date);
            if (!BacktestChain && State == State.Realtime)
            {
                // LiveWatch independently checks the wall clock on every timer audit.
                if (entryActive && EnforceTier1NewsBlackout && Tier1Window(ToChicago(Time[0]), false, out _))
                    RequestExit("MFFU Tier-1 news blackout");
                else SafeWatch();
                watchDoneTs = Stopwatch.GetTimestamp();
            }
            if (m >= CashFirstM && m <= CashLastM)
            {
                if (!hadCash) { cashHigh = High[0]; cashLow = Low[0]; hadCash = true; }
                else { cashHigh = Math.Max(cashHigh, High[0]); cashLow = Math.Min(cashLow, Low[0]); }
            }

            // decisions at the close of this bar: slot ends first
            if (pos != 0 && !pex)
            {
                if (BacktestChain && EnforceTier1NewsBlackout && Tier1Window(ToChicago(Time[0]), false, out _))
                    ExitPosition();
                else if ((typ == 1 && m >= NightFlat) || (typ == 2 && m >= OpenFlat) || (typ == 3 && m >= MidFlat) || m >= SafetyFlat)
                {
                    if (BacktestChain) ExitPosition();
                    else RequestExit("end of the slot");
                }
            }

            VorbBar(m, clock, date);
            VBreak2Bar(m, clock, date);
            if (BacktestChain && Funded)
            {
                fundedAtSessionEnd = sessionEnd.Date == date && ToChicago(Time[0]) == sessionEnd;
                fundedLastBar = fundedAtSessionEnd && CurrentBar == BarsArray[0].Count - 1 && date == requestedFundedEnd;
                ObserveFundedCompletion();
            }
            if (!BacktestChain && State == State.Realtime) TryDrill(m, clock, date);
            barEnterTs = 0;
            if (State == State.Realtime) ShowStatus();
        }

        // ---------- day boundaries ----------
        private void NewBotDay(DateTime date)
        {
            if (!BacktestChain && State == State.Realtime) NewsCalendarCurrent(date);
            if (BacktestChain && Funded)
            {
                // Check the incoming date before crediting even a complete previous session.
                CheckFundedRange(date);
                if (date < botDate) FailFundedRun("Funded date moved backwards");
                if (botDate != DateTime.MinValue && !TrySettleFundedDay(date))
                    FailFundedRun(fundedAtSessionEnd ? "Unsettled funded Analyzer day" : "Incomplete funded session");
                fundedOrders.RemoveAll(o => o.Settled);
                fundedExecIds.Clear();
                fundedAtSessionEnd = fundedLastBar = completedAnalyzerRange = false;
            }
            if (botDate != DateTime.MinValue)
            {
                if (hadCash) cashRanges.Add(cashHigh - cashLow);
                if (BacktestChain && !Funded && alive)
                {
                    floorRel = Math.Max(floorRel, Math.Min(x - TrailingDrawdown, FloorLock));
                    if (x - floorRel < DeadRoom) alive = false;
                }
            }
            botDate = date;
            hadCash = false;
            if (cashRanges.Count >= 10)
            {
                int c = Math.Min(20, cashRanges.Count);
                double[] last = new double[c];
                for (int i = 0; i < c; i++) last[i] = cashRanges[cashRanges.Count - c + i];
                Array.Sort(last);
                yardstick = c % 2 == 1 ? last[c / 2] : (last[c / 2 - 1] + last[c / 2]) / 2.0;
            }
            else
                yardstick = double.NaN;

            if (BacktestChain) dayPnl = 0; // live rolls only after prior-day settlement
            if (BacktestChain && !Funded && date >= ChainStart.Date)
            {
                if (!alive) NewAccount();
                else if (x - floorRel < AbandonBelowRoom) NewAccount();
            }
            if (BacktestChain && Funded && date >= ChainStart.Date && (!alive || x - floorRel < StuckRoom)) NewAccount();
            // The primary bar's SafeWatch handles live rollover, including a still-reserved prior day.
        }

        private void NewAccount()
        {
            accounts++; alive = true; x = 0; floorRel = -TrailingDrawdown; freeAt = -1;
            fLastPostPayout = 0; fPayouts = 0;
        }

        private void CheckFundedRange(DateTime date)
        {
            if (requestedFundedEnd != DateTime.MinValue && date > requestedFundedEnd)
                FailFundedRun("Data beyond declared funded end " + requestedFundedEnd.ToString("yyyy-MM-dd", Inv));
        }

        private void FailFundedRun(string reason)
        {
            fundedRunFailed = true;
            throw new InvalidOperationException(reason + " on " + botDate.ToString("yyyy-MM-dd", Inv));
        }

        private FundedOrder FundedOrderFor(Order order, string id, int quantity)
        {
            if (quantity <= 0) FailFundedRun("Invalid funded order quantity");
            FundedOrder found = null;
            foreach (FundedOrder item in fundedOrders)
            {
                if (!item.Aliases.Exists(a => object.ReferenceEquals(a, order)) &&
                    (string.IsNullOrEmpty(id) || item.Id != id)) continue;
                if (found != null || item.Name != order.Name || item.Signal != order.FromEntrySignal || item.Action != order.OrderAction ||
                    (!string.IsNullOrEmpty(item.Id) && !string.IsNullOrEmpty(id) && item.Id != id) ||
                    (!string.IsNullOrEmpty(item.Oco) && !string.IsNullOrEmpty(order.Oco) && item.Oco != order.Oco))
                    FailFundedRun("Ambiguous funded order");
                if (item.Quantity != quantity) FailFundedRun("Conflicting funded order quantity");
                found = item;
            }
            if (found == null)
            {
                if (order.Name == entryName && fundedOrders.Exists(r => r.Name == entryName))
                    FailFundedRun("Conflicting funded entry");
                found = new FundedOrder { Name = order.Name, Signal = order.FromEntrySignal,
                    Action = order.OrderAction, Quantity = quantity };
                fundedOrders.Add(found);
            }
            if (string.IsNullOrEmpty(found.Id)) found.Id = id;
            if (string.IsNullOrEmpty(found.Oco)) found.Oco = order.Oco;
            if (!found.Aliases.Exists(a => object.ReferenceEquals(a, order))) found.Aliases.Add(order);
            return found;
        }

        private void FundedLimit(FundedOrder o, double limit)
        {
            if (o.Name != "Profit target" || limit == 0)
                return;

            if (!Finite(limit) || limit < 0 ||
                (o.Limit != 0 && o.Limit != limit))
                o.EvidenceConflict = true;
            else
                o.Limit = limit;
        }

        private void FundedFillView(FundedOrder o,
            int n, double avg)
        {
            o.HighFill = Math.Max(o.HighFill, n);

            if (avg == 0) return;

            if (!Finite(avg) || avg < 0)
                o.EvidenceConflict = true;

            if (n > 0 && n < o.Quantity)
            {
                if (o.Claimed.TryGetValue(n, out double prior) &&
                    Math.Abs(prior - avg) > 1e-6)
                    o.EvidenceConflict = true;
                else
                    o.Claimed[n] = avg;
            }

            if (n != o.Quantity) return;

            if (o.FirstAverage == 0)
                o.FirstAverage = avg;
            else if (Math.Abs(o.FirstAverage - avg) > 1e-6)
                o.EvidenceConflict = true;
        }

        private void RememberFundedConflicts()
        {
            foreach (var o in fundedOrders)
            {
                foreach (var a in o.Aliases)
                {
                    FundedLimit(o, a.LimitPrice);

                    o.SawFill |= a.Filled > 0 ||
                                 a.AverageFillPrice != 0 ||
                                 a.OrderState == OrderState.Filled;

                    if ((a.Filled == 0 && a.AverageFillPrice != 0) ||
                        (o.TerminalState.HasValue &&
                         o.Reported == 0 && o.SawFill))
                        o.EvidenceConflict = true;

                    FundedFillView(o, a.Filled, a.AverageFillPrice);

                    if (!string.IsNullOrEmpty(a.OrderId))
                    {
                        if (o.SeenId == null)
                            o.SeenId = a.OrderId;
                        else if (o.SeenId != a.OrderId)
                            o.EvidenceConflict = true;
                    }

                    if (!string.IsNullOrEmpty(a.Oco))
                    {
                        if (o.SeenOco == null)
                            o.SeenOco = a.Oco;
                        else if (o.SeenOco != a.Oco)
                            o.EvidenceConflict = true;
                    }

                    if ((o.Name == "Profit target" &&
                         a.OrderType != OrderType.Limit) ||
                        (o.Name == "Stop loss" &&
                         a.OrderType != OrderType.StopMarket) ||
                        (o.Name != null &&
                         o.Name.StartsWith("FP", StringComparison.Ordinal) &&
                         a.OrderType != OrderType.Market))
                        o.EvidenceConflict = true;

                    if (a.Quantity != o.Quantity ||
                        a.Name != o.Name ||
                        a.OrderAction != o.Action ||
                        a.FromEntrySignal != o.Signal ||
                        a.Instrument != Instrument ||
                        (!string.IsNullOrEmpty(o.Id) &&
                         !string.IsNullOrEmpty(a.OrderId) &&
                         a.OrderId != o.Id) ||
                        (!string.IsNullOrEmpty(o.Oco) &&
                         !string.IsNullOrEmpty(a.Oco) &&
                         a.Oco != o.Oco) ||
                        (a.AverageFillPrice != 0 &&
                         !Finite(a.AverageFillPrice)))
                        o.EvidenceConflict = true;

                    if ((o.Name == "Profit target" && o.Limit != 0 &&
                         (a.OrderType != OrderType.Limit ||
                          a.LimitPrice != o.Limit)) ||
                        a.Filled < 0 || a.Filled > o.Quantity ||
                        (a.OrderState == OrderState.PartFilled &&
                         (a.Filled == 0 || a.Filled == o.Quantity)))
                        o.EvidenceConflict = true;

                    if (!Terminal(a.OrderState))
                        continue;

                    if (!o.FirstTerminal.HasValue)
                    {
                        o.FirstTerminal = a.OrderState;
                        o.FirstCount = a.Filled;
                    }

                    if (a.AverageFillPrice != 0 && o.FirstAverage == 0)
                        o.FirstAverage = a.AverageFillPrice;

                    if (a.OrderState != o.FirstTerminal ||
                        a.Filled != o.FirstCount ||
                        (a.AverageFillPrice != 0 &&
                         Math.Abs(a.AverageFillPrice -
                             o.FirstAverage) > 1e-6))
                        o.EvidenceConflict = true;
                }

                if (o.Side != 0 && o.Limit > 0 &&
                    o.Side * (o.Worst - o.Limit) < 0)
                    o.EvidenceConflict = true;

                if (o.Planned > 0 && o.Limit > 0 &&
                    o.Limit != o.Planned)
                    o.EvidenceConflict = true;

                if (o.Settled)
                    foreach (var p in o.Claimed)
                        if (!o.Actual.TryGetValue(p.Key, out double avg) ||
                            Math.Abs(avg - p.Value) > 1e-6)
                            o.EvidenceConflict = true;

                if (o.FirstTerminal.HasValue &&
                    o.TerminalState.HasValue &&
                    (o.FirstTerminal != o.TerminalState ||
                     o.FirstCount != o.Reported ||
                     (o.FirstAverage != 0 &&
                      (!Finite(o.FirstAverage) || o.Reported == 0 ||
                       (o.Settled &&
                        Math.Abs(o.Value / o.Executed -
                            o.FirstAverage) > 1e-6)))))
                    o.EvidenceConflict = true;

                if (!o.TerminalState.HasValue)
                    continue;

                foreach (var a in o.Aliases)
                    if (a.Quantity != o.Quantity ||
                        (Terminal(a.OrderState) &&
                         (a.OrderState != o.TerminalState ||
                          a.Filled != o.Reported ||
                          a.OrderAction != o.Action ||
                          a.Name != o.Name ||
                          a.FromEntrySignal != o.Signal ||
                          a.Instrument != Instrument ||
                          a.OrderId != o.Id ||
                          (a.Oco ?? "") != (o.Oco ?? "") ||
                          (a.AverageFillPrice != 0 &&
                           (!Finite(a.AverageFillPrice) ||
                            o.Reported == 0 ||
                            (o.TerminalAverage != 0 &&
                             Math.Abs(o.TerminalAverage -
                                 a.AverageFillPrice) > 1e-6) ||
                            (o.Settled &&
                             Math.Abs(o.Value / o.Executed -
                                 a.AverageFillPrice) > 1e-6))))))
                        o.EvidenceConflict = true;
            }
        }

        // Either the terminal report or the last execution can arrive first.
        private void CheckFundedSettlement(FundedOrder item)
        {
            if (!Finite(item.Value)) FailFundedRun("Invalid funded execution value");
            if (!item.Settled) return;
            if ((item.Executed == 0 && item.TerminalAverage != 0) ||
                !Finite(item.TerminalAverage) || item.TerminalAverage < 0 ||
                (item.Executed > 0 && item.TerminalAverage != 0 &&
                 Math.Abs(item.Value / item.Executed - item.TerminalAverage) > 1e-6))
                FailFundedRun("Conflicting funded fill average");
            if (item == fundedFpx) pex = false;
        }

        // Capture position evidence while Historical. Teardown can itself make Position look flat.
        private void ObserveFundedCompletion()
        {
            completedAnalyzerRange = fundedLastBar && State == State.Historical && botDate == requestedFundedEnd &&
                pos == 0 && !pen && !pex && !lastFundedNonflat &&
                PrimaryPosition.MarketPosition == MarketPosition.Flat && PrimaryPosition.Quantity == 0;
        }

        private bool TrySettleFundedDay(DateTime nextDate)
        {
            RememberFundedConflicts();

            if (fundedRunFailed || botDate == DateTime.MinValue || pos != 0 || pen || pex ||
                filledQty != exitQty || lastFundedNonflat ||
                fundedOrders.Exists(o =>
                    !o.Settled || o.EvidenceConflict ||
                    (o.Name == "FPX" && !o.BoundFpx) ||
                    string.IsNullOrWhiteSpace(o.Id) ||
                    o.HighFill > o.Executed ||
                    (o.SeenOco != null && o.SeenOco != o.Oco) ||
                    (o.SeenId != null && o.SeenId != o.Id) ||
                    (o.Executed > 0 && o.Name == "Profit target" &&
                     !(o.Limit > 0)) ||
                    (o.Planned > 0 && o.Limit != o.Planned) ||
                    o.Aliases.Exists(a =>
                        a.Filled != o.Executed ||
                        a.OrderState != o.TerminalState ||
                        a.Quantity != o.Quantity ||
                        a.Name != o.Name ||
                        a.FromEntrySignal != o.Signal ||
                        a.OrderAction != o.Action ||
                        a.Instrument != Instrument ||
                        a.OrderId != o.Id ||
                        (a.Oco ?? "") != (o.Oco ?? "") ||
                        (o.Name == "Profit target" &&
                         a.OrderType != OrderType.Limit) ||
                        (o.Name == "Stop loss" &&
                         a.OrderType != OrderType.StopMarket) ||
                        (o.Name != null &&
                         o.Name.StartsWith("FP", StringComparison.Ordinal) &&
                         a.OrderType != OrderType.Market) ||
                        (a.AverageFillPrice != 0 &&
                         (o.Executed == 0 ||
                          !Finite(a.AverageFillPrice) ||
                          Math.Abs(a.AverageFillPrice -
                              o.Value / o.Executed) > 1e-6))))) return false;
            if (State == State.Historical && (PrimaryPosition.MarketPosition != MarketPosition.Flat || PrimaryPosition.Quantity != 0)) return false;
            if (fundedSettledDate == botDate) return true;
            if (botDate >= ChainStart.Date && !fundedAtSessionEnd)
            {
                if (State != State.Historical || nextDate <= botDate || !fundedExceptions.Contains(botDate) ||
                    payoutLog == null || requestedFundedEnd == DateTime.MinValue || nextDate > requestedFundedEnd)
                    return false;
                payoutLog.WriteLine("# HISTORICAL DATA EXCEPTION " + botDate.ToString("yyyy-MM-dd", Inv) +
                    " missing session-end bar, flat rollover to " + nextDate.ToString("yyyy-MM-dd", Inv) + ", diagnostic run only");
                usedFundedException = true;
            }
            if (alive) FundedDayEnd();
            fundedSettledDate = botDate;
            return true;
        }

        // Analyzer only. Record the gross request. The trader keeps 90% of that amount.
        private void FundedDayEnd()
        {
            floorRel = Math.Max(floorRel, Math.Min(x - TrailingDrawdown, FloorLock));
            double amt = x - Buffer - fReserve;
            if (amt >= PayoutMin && (fPayouts == 0 || x - fLastPostPayout >= PayoutMin) && x - amt > floorRel)
            {
                x -= amt;
                fLastPostPayout = x;
                fPayouts++;
                if (payoutLog != null)
                    payoutLog.WriteLine(string.Format(Inv, "{0:yyyy-MM-dd},{1},{2:F2},{3:F2}", botDate, accounts, amt, x));
            }
        }

        private void SetFundedPreset()
        {
            fUseS6 = false; fUseOpen = true; fUseMid = true;
            fShareS6 = 0.20; fShareOpen = 0.30; fShareMid = 0.20;
            fTargetMult = 2.0; fMicros = 0;
            fRiskFrac = 0.075; fRiskFrac2 = 0.10; fMin1 = true;
            fDayCap = 0; fDayLossCap = 0; fReserve = 1500;
        }

        // Keep Analyzer sizing, targets and modeled P&L on the configured cost.
        private double StopRoomCost()
        {
            double effCost = (VerifiedRoundTurn > 0 && Finite(VerifiedRoundTurn))
                ? Math.Max(CostPerMicro, VerifiedRoundTurn) : CostPerMicro;
            return BacktestChain ? CostPerMicro : effCost;
        }

        // funded sizing: stop = share of the yardstick (at most the strategy's own), target = multiple of the stop capped by the strategy's own
        private bool FundedSize(int type, int side, double nativeStop, double nativeTarget, out double st, out double tg, out double nn)
        {
            st = 0; tg = 0; nn = 0;
            if ((type == 1 && !fUseS6) || (type == 2 && !fUseOpen) || (type == 3 && !fUseMid)) return false;
            if (fDayCap > 0 && dayPnl >= fDayCap) return false;
            if (fDayLossCap > 0 && dayPnl <= -fDayLossCap) return false;
            double share = type == 1 ? fShareS6 : type == 2 ? fShareOpen : fShareMid;
            st = Math.Floor(share * yardstick / TickSize + 1e-9);
            double nt = 0;
            if (type == 2) { st = Math.Min(st, nativeStop); nt = nativeTarget; }
            else if (type == 3) { st = Math.Min(st, side > 0 ? VbLongSL : VbShortSL); nt = side > 0 ? VbLongTP : VbShortTP; }
            if (st < 1) return false;
            double tgPts = fTargetMult > 0 ? fTargetMult * st * TickSize : 0;
            if (nt > 0) tgPts = tgPts > 0 ? Math.Min(tgPts, nt * TickSize) : nt * TickSize;
            tg = tgPts > 0 ? Math.Ceiling(tgPts / TickSize - 1e-9) : 0;
            double pv = Instrument.MasterInstrument.PointValue, stPts = st * TickSize, room = x - floorRel;
            if (fMicros > 0) nn = fMicros;
            else
            {
                nn = Math.Min(MaxMicros, Math.Floor((floorRel >= FloorLock ? fRiskFrac2 : fRiskFrac) * room / (stPts * pv)));
                if (fMin1 && nn < 1 && stPts * pv <= 0.20 * room) nn = 1;
            }
            double nroom = Math.Floor((room - FundedMargin) / (stPts * pv + StopRoomCost()));
            TelSize(nn, nroom);
            if (nroom < 1) return false;
            nn = Math.Min(nn, nroom);
            return nn >= 1;
        }

        // ---------- entries ----------
        private void TryEnter(int type, int side, double nativeStop, double nativeTarget, int m, DateTime date)
        {
            if (!BacktestChain) signalReadyTs = Stopwatch.GetTimestamp();
            if (!BacktestChain) TelBeginSignal(type, side, nativeStop, date);
            try { TryEnterCore(type, side, nativeStop, nativeTarget, m, date); }
            finally { if (!BacktestChain) TelEndSignal(); }
        }

        private void TryEnterCore(int type, int side, double nativeStop, double nativeTarget, int m, DateTime date)
        {
            if (!TradingAllowed(date) || pos != 0 || pen || pex)
            {
                if (!BacktestChain && State == State.Realtime)
                    Note((type == 4 ? "drill" : "signal") + " skipped, reserved or unreconciled date, status " + LiveStatus());
                return;
            }
            DateTime entryClock = SlotTime(date, m);
            if (EnforceTier1NewsBlackout && IsInTier1NewsBlackout(entryClock, out _))
            {
                TelLimit("NewsBlackout");
                if (!BacktestChain) Note("signal skipped, MFFU Tier-1 news blackout");
                return;
            }
            if (BacktestChain && !Funded && !alive && m >= freeAt) NewAccount();
            if (!BacktestChain)
            {
                if ((authorizedOnly || DrillOnly) && type != 4)
                    return;
                if (type != 4 && BarsInProgress == 0 && drills.Count != 0)
                {
                    int ignored, clock; DateTime stamp;
                    Clock(Time[0], out ignored, out clock, out stamp);
                    if (drills.Contains(clock)) return;
                }
                try { if (!LiveReady(type, date)) return; }
                catch (Exception e) { Hold("entry check: " + e.Message); return; }
            }
            if (!alive || m < freeAt || !(yardstick > 0))
            {
                if (!BacktestChain) Note("entry skipped: account, time or yardstick unavailable");
                return;
            }
            double st, tg, nn, room = x - floorRel;
            double effCost = StopRoomCost();
            if (!BacktestChain && type == 4)
            {
                st = DrillStopTicks; tg = DrillTargetTicks; nn = 1;
                if (room < st * TickSize * Instrument.MasterInstrument.PointValue + effCost + (Funded ? FundedMargin : 0) ||
                    (Funded && ((fDayCap > 0 && dayPnl >= fDayCap) || (fDayLossCap > 0 && dayPnl <= -fDayLossCap))))
                {
                    Note("drill skipped, insufficient room or funded daily cap");
                    return;
                }
            }
            else if (Funded)
            {
                if (!FundedSize(type, side, nativeStop, nativeTarget, out st, out tg, out nn))
                {
                    TelLimit("FloorCap");
                    return;
                }
            }
            else
            {
                double share = type == 1 ? ShareNight : type == 2 ? ShareOpen : ShareMidday;
                double pv = Instrument.MasterInstrument.PointValue;
                double S = share * yardstick;
                nn = Math.Min(MaxMicros, Math.Floor(room / (S * pv)));
                if (nn < 1 && S * pv <= room) nn = 1;
                if (nn < 1) return;
                double cst = nn * CostPerMicro;
                double g = (ProfitTarget - x + cst) / (nn * pv);
                double se = Math.Min(S, (room - nn * effCost) / (nn * pv));
                tg = Math.Ceiling(g / TickSize - 1e-9); st = Math.Floor(se / TickSize + 1e-9);
                if (type == 2) { st = Math.Min(st, nativeStop); tg = Math.Min(tg, nativeTarget); }
                else if (type == 3) { st = Math.Min(st, side > 0 ? VbLongSL : VbShortSL); tg = Math.Min(tg, side > 0 ? VbLongTP : VbShortTP); }
                if (st < 2 || tg < 1) return;
            }

            if (!BacktestChain) { SubmitLive(type, side, (int)nn, st, tg, date); return; }
            tradeNo++;
            entryName = (side > 0 ? "FPL" : "FPS") + tradeNo.ToString(CultureInfo.InvariantCulture);
            pen = true; pType = type; pSide = side; pN = (int)nn; pSt = st; pTg = tg;
            filledQty = 0; exitQty = 0; exitValue = 0; fundedEntryFills = 0;
            SetStopLoss(entryName, CalculationMode.Ticks, st, false);
            if (tg > 0) SetProfitTarget(entryName, CalculationMode.Ticks, tg);
            Order sent;
            try
            {
                sent = side > 0
                    ? EnterLong(0, pN, entryName)
                    : EnterShort(0, pN, entryName);
            }
            catch
            {
                fundedRunFailed = true;
                throw;
            }

            if (sent == null || sent.Name != entryName ||
                sent.Instrument != Instrument ||
                !ExpectedAction(sent, true) || sent.Quantity != pN)
                FailFundedRun("Unconfirmed funded entry");

            FundedOrderFor(sent, sent.OrderId, pN);
            RememberFundedConflicts();
        }

        private void ExitPosition()
        {
            if (pos == 0 || pex) return;
            pex = true;                                                       // the Analyzer's exit, exactly as verified
            if (Funded && State == State.Historical)
            {
                int q = filledQty - exitQty;
                fundedFpx = null;
                Order sent;
                int countBefore = fundedOrders.Count;
                try
                {
                    sent = pos > 0
                        ? ExitLong(0, q, "FPX", entryName)
                        : ExitShort(0, q, "FPX", entryName);
                }
                catch
                {
                    fundedRunFailed = true;
                    throw;
                }
                if (sent == null || sent.Quantity != q || sent.Name != "FPX" || sent.FromEntrySignal != entryName ||
                    sent.Instrument != Instrument || !ExpectedAction(sent, false))
                    FailFundedRun("Unconfirmed funded FPX");
                fundedFpx = FundedOrderFor(sent, sent.OrderId, q);
                if (fundedOrders.IndexOf(fundedFpx) < countBefore)
                    FailFundedRun("Reused funded FPX");
                fundedFpx.BoundFpx = true;
                CheckFundedSettlement(fundedFpx);
                RememberFundedConflicts();
                return;
            }
            if (pos > 0) ExitLong(0, Math.Max(1, filledQty - exitQty), "FPX", entryName);
            else ExitShort(0, Math.Max(1, filledQty - exitQty), "FPX", entryName);
        }

        private DateTime ToChicago(DateTime stamp)
        {
            return TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(stamp, DateTimeKind.Unspecified), barTimeZone, chicago);
        }

        private DateTime ChicagoNow()
        {
            var playback = NinjaTrader.Cbi.Connection.PlaybackConnection;
            if (playback != null && object.ReferenceEquals(playback, liveConnection)) return ToChicago(playback.Now);
            return TimeZoneInfo.ConvertTimeFromUtc(DateTime.UtcNow, chicago);
        }

        private bool DrillSettingsValid()
        {
            if (MaxMicros == 1 && DrillOnly && !Funded && (DrillSide == 1 || DrillSide == -1)) return true;
            Hold("drills require MaxMicros=1, DrillOnly=true, Funded=false and explicit DrillSide=1 or -1");
            return false;
        }

        private bool DrillAllowed()
        {
            if (!DrillSettingsValid()) return false;
            if (!BacktestChain && State == State.Realtime && Connected() &&
                string.Equals(Account.Name, DrillAccount, StringComparison.Ordinal) &&
                !string.IsNullOrEmpty(DrillAccount) &&
                System.Text.RegularExpressions.Regex.IsMatch(DrillAccount, @"\ADEMO[0-9]+\z") &&
                liveConnection.Options != null &&
                string.Equals(liveConnection.Options.Name, "Simulation", StringComparison.Ordinal)) return true;
            Hold("drill refused, require exact DrillAccount DEMO plus digits on the bound Simulation connection");
            return false;
        }

        private void ConfigureDrills()
        {
            drills.Clear();
            authorizedAccount = DrillAccount;
            authorizedOnly = DrillOnly;
            authorizedSide = DrillSide;
            authorizedStop = DrillStopTicks;
            authorizedTarget = DrillTargetTicks;
            authorizedFee = VerifiedRoundTurn;
            authorizedDebit = CashOnlyEntryPerMicro;
            authorizedCost = CostPerMicro;
            authorizedDrillTimes = DrillTimes;
            authorizedHold = DrillHoldMinutes;
            if (string.IsNullOrEmpty(authorizedDrillTimes)) return;
            if (!DrillAllowed()) return;
            foreach (string part in authorizedDrillTimes.Split(','))
            {
                DateTime t;
                if (!DateTime.TryParseExact(part.Trim(), "HH:mm", Inv, DateTimeStyles.None, out t) ||
                    DrillStopTicks < 1 || DrillTargetTicks < 1 || authorizedHold < 1)
                {
                    drills.Clear();
                    Hold("drills off: invalid drill settings, use Chicago HH:mm separated by commas");
                    return;
                }
                drills.Add(t.Hour * 60 + t.Minute);
            }
        }

        private void TryDrill(int m, int clock, DateTime date)
        {
            if (!drills.Contains(clock) || lastDrillBar == Time[0] || !DrillAllowed()) return;
            lastDrillBar = Time[0];
            TryEnter(4, DrillSide, 0, 0, m, date);
        }

        // The slot constants are offsets from 17:00 on the preceding calendar date.
        private static DateTime SlotTime(DateTime date, int offset)
        {
            return date.AddDays(-1).AddMinutes(1020 + offset);
        }

        private DateTime EntryCutoff(int type, DateTime date)
        {
            DateTime slot = SlotTime(date, type == 1 ? NightLastFill : type == 2 ? OpenLastFill : type == 3 ? MidLastFill : SafetyFlat);
            return sessionEnd.AddMinutes(-30) < slot ? sessionEnd.AddMinutes(-30) : slot;
        }

        private bool EntryWindow(int type, DateTime date,
            bool dispatch = false)
        {
            DateTime now = ChicagoNow();
            DateTime stamp = BarsInProgress == 1 ? Times[1][0] : Time[0];
            DateTime bar = TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(stamp, DateTimeKind.Unspecified), barTimeZone, chicago);
            // Recheck on dispatch. A fresh bar and the dispatcher can straddle the boundary.
            if (!ValidateMffu(date, now)) return false;
            if (IsInTier1NewsBlackout(now, out _) || IsInTier1NewsBlackout(bar, out _))
            {
                TelLimit("NewsBlackout");
                Note("signal skipped, MFFU Tier-1 news blackout");
                return false;
            }
            double age = (now - bar).TotalSeconds;
            if (date != botDate || date != lastEodDate || age < -2 || age > 120 ||
                sessionEnd == DateTime.MinValue || sessionEnd.Date != date || now >= EntryCutoff(type, date))
            {
                if (shortened && sessionEnd.Date == date) TelLimit("ShortenedSession");
                Note(string.Format(Inv, "no entry: CT {0:s}, bar {1:s}, age {2:F2}s, session end {3:s}, cutoff {4:s}, date {5:d}, reconciled {6:d}",
                    now, bar, age, sessionEnd, sessionEnd == DateTime.MinValue ? sessionEnd : EntryCutoff(type, date), date, lastEodDate));
                return false;
            }
            if (!ActiveContract(date))
            {
                TelLimit("ActiveContractFalse");
                Note("no entry: inactive contract " + Instrument.FullName);
                return false;
            }
            if (dispatch && type == 4) SetDrillDeadline(drillSent = now);
            else if (dispatch) drillSent = now;
            return true;
        }

        private bool LiveReady(int type, DateTime date)
        {
            if (!liveStarted || terminating || !validated || !stateOk || held || connectionCheck != ConnectionCheck.Complete ||
                entryActive || recoveryRequired ||
                awaitingCash || exitWanted || platformRecovery || ownershipLost || status != "" || !alive) return false;
            if (!string.IsNullOrEmpty(DrillTimes) && !DrillSettingsValid()) return false;
            if (type == 4 ? (!DrillAllowed() || drills.Count == 0) : DrillOnly) return false;
            if (!EntryWindow(type, date)) return false;
            if (!Connected()) { Hold("connection unavailable before entry"); return false; }
            var read = new EvidenceRead();
            if (!AccountFlat(read) || !ExposureAgrees(read: read))
            {
                if (read.Contended) FlushHold();
                else Hold("account or strategy no longer flat");
                return false;
            }
            if (!Reconcile(date)) return false; // the last step writes the session line
            reconcileDoneTs = Stopwatch.GetTimestamp();
            return !held && connectionCheck == ConnectionCheck.Complete && alive && !awaitingCash;
        }

        private bool PriorAllowed()
        {
            if (!RetiredIntact())
                return false;

            var represented = new HashSet<string>(priorOrders);

            foreach (string id in initialExec.Keys)
                if (!priorExec.ContainsKey(id) || initialExec[id].Item3 == null)
                    return false;

            if (!listedExec.IsSubsetOf(beforeEntry))
                return false;

            if (!retiredExecRows.IsSubsetOf(beforeEntry))
                return false;

            foreach (var a in priorTerms.Values)
                if (!IdleOrder(a))
                    return false;

            foreach (var p in priorExec)
            {
                var e = p.Value;

                if (e.Item3 != null)
                    represented.Add(e.Item3.Id);

                if (!IdleFill(p.Key, e.Item1, e.Item2, e.Item3))
                    return false;

                if (seenExecutions.ContainsKey(p.Key))
                    retiredExecRows.Add(p.Key);

                if (initialExec.TryGetValue(p.Key, out var old) &&
                    old.Item4 != e.Item4)
                    earlyFee = true;
            }

            if (!seedOrders.IsSubsetOf(represented))
                return false;

            priorOrders.UnionWith(initialOrders.Keys);
            seedOrders.UnionWith(priorTerms.Keys);
            return true;
        }

        private void SnapshotHistory(int type, out bool historyContention)
        {
            historyContention = false;
            priorOrders.Clear();
            priorTerms.Clear();
            observedOrders.Clear();
            observedExec.Clear();
            invalidHistory = false;
            protectiveFill = false;
            var orders = Account.Orders;
            if (!TryRead(orders, type == 4 ? -1 : 0))
            {
                invalidHistory = true;
                historyContention = true;
                EvidenceBusy();
                return;
            }
            try
            {
                foreach (Order old in orders)
                {
                    if (old == null)
                    {
                        invalidHistory = true;
                        continue;
                    }

                    var a = new OrderObservation(old);

                    if (!Terminal(a.State) ||
                        string.IsNullOrWhiteSpace(a.Id) ||
                        !priorOrders.Add(a.Id))
                        invalidHistory = true;
                    else
                        priorTerms.Add(a.Id, a);
                }
            }
            finally { System.Threading.Monitor.Exit(orders); }
            beforeEntry.Clear();
            priorExec.Clear();
            earlyFee = false;
            var executions = Account.Executions;
            if (!TryRead(executions, type == 4 ? -1 : 0))
            {
                invalidHistory = true;
                historyContention = true;
                EvidenceBusy();
                return;
            }
            try
            {
                foreach (Execution e in executions)
                {
                    if (string.IsNullOrWhiteSpace(e?.ExecutionId) ||
                        beforeEntry.Contains(e.ExecutionId))
                        invalidHistory = true;
                    else if (!string.IsNullOrEmpty(e.ExecutionId))
                    {
                        beforeEntry.Add(e.ExecutionId);

                        priorExec[e.ExecutionId] =
                            Tuple.Create(e.Quantity, e.Price,
                                e.Order == null ? null :
                                    new OrderObservation(e.Order), PriorFee(e), e);
                    }
                }
            }
            finally { System.Threading.Monitor.Exit(executions); }
        }

        // Monotonic marks of the current bar, entry and exit. They are read only by the two timing lines.
        // barEnterTs is zero outside a primary realtime bar, so a timer or a callback cannot report a stale bar.
        private long barEnterTs, watchDoneTs, signalReadyTs, reconcileDoneTs, submitEnterTs, saveMarkerDoneTs,
            bracketsDoneTs, dispatchBeginTs, dispatchReturnTs, exitBeginTs, exitDispatchTs, exitReturnTs;

        private static double ElapsedMs(long from, long to) => (to - from) * 1000.0 / Stopwatch.Frequency;

        // Lines from just before an order call wait here with their own clock until the call has returned.
        private readonly Queue<Tuple<DateTime, string>> deferredNotes = new Queue<Tuple<DateTime, string>>();

        private void SubmitLive(int type, int side, int qty, double st, double tg, DateTime date)
        {
            if (!WorkersAvailable() || !EnterLedger()) return;
            try { SubmitLiveCore(type, side, qty, st, tg, date); }
            finally { LeaveLedger(); }
        }

        private void SubmitLiveCore(int type, int side, int qty, double st, double tg, DateTime date)
        {
            submitEnterTs = Stopwatch.GetTimestamp();
            if (BacktestChain || State != State.Realtime || entryActive || recoveryRequired ||
                connectionCheck != ConnectionCheck.Complete || CheckManualSwitch() ||
                (type == 4 ? (!DrillAllowed() || drills.Count == 0) : (authorizedOnly || DrillOnly))) return;
            if (qty < 1 || qty > MaxMicros || qty > 30 || !Finite(st) || !Finite(tg) || st <= 0 || tg < 0)
            {
                Hold("invalid live order parameters");
                return;
            }
            entryName = (side > 0 ? "FPL" : "FPS") + (++tradeNo).ToString(Inv) + "_" + Guid.NewGuid().ToString("N");
            lock (cashLock)
            {
                preSequence = cashSequence;
                idleExpected = 0;
                closeHint = false;
                drillPositionSeen = drillCacheMoved = drillMoneySeen = false;
                drillInvalidEvent = false;
                openViews = 0;
                lastDrillMove = 0;
                observedCash.Clear();
                cashSteps = 0;
            }
            pendingSignal = entryName;
            pendingTradingDate = date;
            recoveryRequired = true;
            lastInstalledCleanRecord = null;
            markerInstalled = false;
            try
            {
                SnapshotHistory(type, out bool historyContention);
                if (historyContention) FlushHold();

                if (!SaveState()) return; // also covers any attached orders created during the call
                saveMarkerDoneTs = Stopwatch.GetTimestamp();
                markerInstalled = true;
                if (invalidHistory || !PriorAllowed())
                {
                    if (!historyContention) Hold("unexplained account history");
                    return;
                }

                // Both bracket calls share one exclusive gate. The switch and state are still read between
                // them. Release it before the cash read, where an owner may take it to stop this entry.
                using (var gate = OrderGate())
                {
                    if (gate == null || held || connectionCheck != ConnectionCheck.Complete ||
                        manualHold || terminating || !liveStarted || !validated) return;
                    SetStopLoss(entryName, CalculationMode.Ticks, st, false);
                    if (tg > 0)
                    {
                        if (CheckManualSwitch() || held || connectionCheck != ConnectionCheck.Complete ||
                            terminating || !liveStarted || !validated) return;
                        SetProfitTarget(entryName, CalculationMode.Ticks, tg);
                    }
                }
                bracketsDoneTs = Stopwatch.GetTimestamp();
                // Capture a coherent pre-submit observation without taking a platform lock under cashLock.
                double balance = ReadCash();
                bool changed;
                lock (cashLock)
                {
                    preCash = balance;
                    changed = preSequence != cashSequence;
                }
                var read = new EvidenceRead();
                if (!IdleCashMatches(preCash, read) || changed ||
                    !ValidCash(preCash) || Math.Abs(preCash - startBalance - confirmedProfit) > 0.005 ||
                    !EntryWindow(type, date) || !Connected() || !AccountFlat(read) || !ExposureAgrees(read: read) ||
                    terminating || held || !liveStarted || !validated || awaitingCash || !alive)
                {
                    if (read.Contended) FlushHold();
                    else Hold("entry withheld after recovery marker, check clock, cash and exposure");
                    return;
                }

                TelResetTrade();
                TelCapturePrice(type);
                pSide = side; pN = qty; pSt = st; pTg = tg; pType = type;
                filledQty = exitQty = entryReported = 0;
                entryValue = exitValue = 0;
                entryTerminalFilled = -1;
                entryTerminalState = null;
                entryOrder = null;
                entryIds.Clear();
                entryCancelRequested = entryAlarmed = tradeBooked = sessionHandedOff = false;
                exitWanted = exitAlarmed = pex = ambiguousCash = entryDateConflict = false;
                exitReason = null;
                attempt = null;
                retryAge.Reset();
                reportedFees = entryFees = 0;
                if (type != 4) ResetOrdinary();
                drillTimeConflict = false;
                drillEntryTime = drillCloseTime = DateTime.MinValue;
                firstFees.Clear();
                drillPrices.Clear();
                drillRows.Clear();
                drillAverages.Clear();
                drillOco.Clear();
                earlyAliases.Clear();
                drillEntries.Clear();
                executionSequence = preSequence;
                entryActive = pen = true;
                lastDecision = lastCoverage = lastClosing = lastCash = lastSibling = lastRecovery = null;
                liveSessionEnd = sessionEnd;
                liveEntryCutoff = EntryCutoff(type, date);
                DateTime entryClock = ChicagoNow();
                liveExitDeadline = SlotTime(date, type == 1 ? NightFlat : type == 2 ? OpenFlat : type == 3 ? MidFlat : SafetyFlat);
                if (type == 4)
                    SetDrillDeadline(drillSent = entryClock);
                if (liveExitDeadline > liveSessionEnd.AddMinutes(-1)) liveExitDeadline = liveSessionEnd.AddMinutes(-1);
                liveExitDeadline = NextPreNewsFlattenDeadline(entryClock, liveExitDeadline);
                entryAge.Restart();
                string label = type == 1 ? "night" : type == 2 ? "open" : type == 3 ? "midday" : "drill";
                QueueDeferredNote("recovery marker installed for " + entryName + ", entry cutoff CT " + liveEntryCutoff.ToString("s", Inv));
                QueueDeferredNote(string.Format(Inv, "submitting {0} entry {1} side {2} qty {3} stop {4} target {5} ticks, CT deadline {6:s}, cash {7:F2}, model {8:F2}, room {9:F2}",
                    label, entryName, side, qty, st, tg, liveExitDeadline, preCash, xi, x - floorRel));
                // Nothing blocks between here and the gate now. Ordinary entries rescan inside it.
                if (type == 4) CheckCommissions(read: read);
                double barLag;
                Order placed;
                OrderObservation handle, returned;
                using (var gate = OrderGate())
                {
                    if (gate == null) return;
                    // The switch and gate may block. No switch I/O after these observations.
                    CheckCommissions(read: read);
                    double finalCash = ReadCash();
                    bool allowed = Connected() && EntryWindow(type, date) && (type != 4 || DrillAllowed());
                    // Both ordinary passes below repeat this scan after every read made here.
                    if (type == 4) CheckCommissions(read: read);
                    bool flat = AccountFlat(read) && ExposureAgrees(read: read);
                    if (allowed && flat && type == 4)
                    {
                        allowed = DrillAllowed();
                        CheckCommissions(read: read);
                        flat = AccountFlat(read) && ExposureAgrees(read: read);
                        if (allowed && flat)
                        {
                            double cashNow = ReadCash();
                            allowed = ValidCash(cashNow) && Math.Abs(cashNow - preCash) <= 0.005 && DrillAllowed();
                            CheckCommissions(true, read);
                            allowed = allowed && DrillAllowed();
                            double dispatchCash = ReadCash();
                            allowed = allowed && ValidCash(dispatchCash) && Math.Abs(dispatchCash - preCash) <= 0.005;
                            CheckCommissions(true, read);
                            // Fee getters can run even with a zero monitor timeout. Recheck
                            // permission and cached cash after the fee and clock queries.
                            allowed = allowed && EntryWindow(type, date) && DrillAllowed();
                            dispatchCash = ReadCash();
                            allowed = allowed && ValidCash(dispatchCash) && Math.Abs(dispatchCash - preCash) <= 0.005;
                            flat = ExposureAgrees(true, read) && ClosingReady(0, out _, out _, true);
                        }
                    }
                    allowed = allowed && EntryWindow(type, date) && Connected();
                    if (allowed && flat && type == 4)
                    {
                        // Revisit cash and prior executions after the last clock read.
                        // The final clock check also covers delayed monitor acquisitions.
                        double last = ReadCash();
                        CheckCommissions(true, read);
                        allowed = ValidCash(last) && Math.Abs(last - preCash) <= 0.005 && DrillAllowed();
                        // The fee and option getters can themselves change the cache.
                        // Also catch a replacement execution during either final read.
                        last = ReadCash();
                        allowed = allowed && ValidCash(last) && Math.Abs(last - preCash) <= 0.005 && DrillAllowed();
                        CheckCommissions(true, read);
                        last = ReadCash();

                        allowed = allowed && ValidCash(last) &&
                            Math.Abs(last - preCash) <= 0.005 &&
                            DrillAllowed() && EntryWindow(type, date);

                        CheckCommissions(true, read);
                        allowed = allowed &&
                            EntryWindow(type, date, true) && DrillAllowed();

                        last = ReadCash();
                        allowed = allowed && ValidCash(last) &&
                            Math.Abs(last - preCash) <= 0.005;
                        flat = ExposureAgrees(true, read) && ClosingReady(0, out _, out _, true);
                    }
                    long waitsBeforeClock = readWaits;
                    if (allowed && type == 4)
                    {
                        double finalBalance = ReadCash();
                        allowed = ValidCash(finalBalance) &&
                            Math.Abs(finalBalance - preCash) <= 0.005 &&
                            ExposureAgrees(true, read) &&
                            InspectClosing(0, out _, out _, true, false) &&
                            EntryWindow(type, date, true) &&
                            DrillAllowed();

                        finalBalance = ReadCash();
                        allowed = allowed && ValidCash(finalBalance) &&
                            Math.Abs(finalBalance - preCash) <= 0.005 &&
                            ExposureAgrees(true, read) &&
                            InspectClosing(0, out _, out _, true, false) &&
                            EntryWindow(type, date, true);
                    }
                    if (allowed && flat && type != 4)
                    {
                        for (int pass = 0; pass < 2 && allowed; ++pass)
                        {
                            CheckCommissions(true, read);
                            waitsBeforeClock = readWaits;
                            allowed = EntryWindow(type, date, true) && Connected() &&
                                CashAt(preCash) && Connected() && CashAt(preCash) && ExposureAgrees(true, read) &&
                                InspectClosing(0, out _, out _, true, pass == 0, read);
                        }
                        allowed = allowed && OrdinaryAuthority() && !drillMoneySeen &&
                            !drillInvalidEvent && !closeHint && !watchAgain && entryOrder == null;
                    }
                    if (read.Contended) { FlushHold(); return; }
                    bool cashContended = !TryRead(cashLock, 0);
                    if (cashContended)
                    {
                        changed = true;
                        EvidenceBusy();
                        FlushHold();
                        return;
                    }
                    try { changed = preSequence != cashSequence; }
                    finally { System.Threading.Monitor.Exit(cashLock); }
                    if (invalidHistory || accountingDispute || earlyFee || !HistoryComplete())
                        changed = true;
                    if (changed || feeConflict || !ValidCash(finalCash) || Math.Abs(finalCash - preCash) > 0.005 ||
                        !flat || !allowed || held || terminating || !liveStarted || !validated)
                    {
                        Hold("entry aborted before submission, recovery marker retained");
                        return;
                    }
                    if (qty > MaxMicros || qty > 30 || (type == 4
                        ? (BacktestChain ||
                           State != State.Realtime ||
                           !DrillSettingsValid() ||
                           !SameDrillSetup() ||
                           qty != 1 ||
                           drills.Count == 0 ||
                           side != DrillSide || string.IsNullOrEmpty(DrillTimes) ||
                            DrillTimes != authorizedDrillTimes || DrillStopTicks != st || DrillTargetTicks != tg ||
                            DrillHoldMinutes != authorizedHold)
                        : (authorizedOnly || DrillOnly || !string.IsNullOrEmpty(DrillTimes))))
                    {
                        Hold("entry authorization changed before managed submission, recovery marker retained");
                        return;
                    }
                    if (manualHold || held || connectionCheck != ConnectionCheck.Complete ||
                        terminating || !liveStarted || !validated) return;
                    if (type != 4 && (!WorkerClear(preSequence, read) || held || watchAgain))
                    {
                        if (read.Contended) FlushHold();
                        return;
                    }
                    // Playback clock getters can themselves publish evidence. Keep the validated
                    // sample on the fast path and refresh after any intervening monitor wait.
                    bool playback = object.ReferenceEquals(NinjaTrader.Cbi.Connection.PlaybackConnection, liveConnection);
                    if ((!playback || readWaits != waitsBeforeClock) &&
                        (!EntryWindow(type, date, true) || manualHold || held || watchAgain ||
                         System.Threading.Interlocked.Read(ref cashSequence) != preSequence))
                    {
                        Hold("entry aborted before submission, recovery marker retained");
                        return;
                    }
                    TelSubmit();
                    entryAge.Restart();
                    submittingEntry = true;
                    try
                    {
                        dispatchBeginTs = Stopwatch.GetTimestamp();
                        placed = side > 0 ? EnterLong(0, qty, entryName) : EnterShort(0, qty, entryName);
                        dispatchReturnTs = Stopwatch.GetTimestamp();
                        if (type != 4 && placed != null) KeepView(new OrderObservation(placed));
                    }
                    finally
                    {
                        submittingEntry = false;
                        CaptureBoundary();
                    }
                    barLag = BarLag();
                    // Either reference can change during logging, including a retention notice.
                    if (placed != null &&
                        !drillEntries.Exists(r =>
                            object.ReferenceEquals(r, placed)))
                        drillEntries.Add(placed);
                    handle = entryOrder == null ? null : new OrderObservation(entryOrder);
                    returned = placed == null ? null : object.ReferenceEquals(placed, entryOrder)
                        ? handle : new OrderObservation(placed);
                }
                if (entryActive)
                {
                    if (handle != null) KeepReturn(type, handle);
                    if (returned != null) KeepReturn(type, returned);
                }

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
                else if (entryActive && returned != null && (returned.Name != entryName || returned.Instrument != Instrument ||
                    returned.Quantity != qty || returned.Action != RequiredAction(true) ||
                    returned.Type != OrderType.Market ||
                    (entryTerminalState.HasValue && entryIds.Count != 0 && !entryIds.Contains(returned.Id)) ||
                    (entryOrder != null && !KnownEntry(placed, returned.Id)) ||
                    (entryTerminalState.HasValue && !EntryTerminalMatches(returned))))
                {
                    LoseOwnership("conflicting managed entry return " + entryName);
                }
                else if (entryActive && entryOrder == null && entryTerminalFilled < 0)
                {
                    BindEntry(placed, returned?.Id);
                    if (placed == null) Hold("entry " + entryName + " returned no order, reservation retained");
                }
                if (entryActive && !ownershipLost && !entryTerminalState.HasValue)
                {
                    ObserveReturn(handle);
                    if (returned != handle) ObserveReturn(returned);
                }
                Note("entry return " + entryName + " " + (returned == null ? "null" : returned.Id)); // writes the deferred lines first
                SafeWatch();
                Note("waiting: dispatch timing ms " + (barEnterTs == 0 ? "" : string.Format(Inv, "barToSub={0:F1} watch={1:F1} ",
                    ElapsedMs(barEnterTs, submitEnterTs), ElapsedMs(barEnterTs, watchDoneTs))) +
                    string.Format(Inv, "recon={0:F1} total={1:F1} save={2:F1} brackets={3:F1} check={4:F1} enter={5:F1}",
                    ElapsedMs(signalReadyTs, reconcileDoneTs), ElapsedMs(submitEnterTs, dispatchReturnTs),
                    ElapsedMs(submitEnterTs, saveMarkerDoneTs), ElapsedMs(saveMarkerDoneTs, bracketsDoneTs),
                    ElapsedMs(bracketsDoneTs, dispatchBeginTs), ElapsedMs(dispatchBeginTs, dispatchReturnTs)) +
                    (Finite(barLag) ? string.Format(Inv, " barLag={0:F1}", barLag) : ""));
            }
            catch (Exception e)
            {
                Hold("entry submission uncertain, recovery required: " + e.Message);
                if (watchAgain) SafeWatch();
            }
            finally
            {
                // Some refusals return without logging. Their pre-submit lines are still written.
                ReleaseDeferredNotes("entry");
            }
        }

        private void KeepReturn(int type, OrderObservation a)
        {
            if (type == 4) DrillOrder(a);
            else KeepView(a);
        }

        private void ObserveReturn(OrderObservation a)
        {
            if (a != null && (VetoCancel(a.State) || Terminal(a.State) || a.Filled > filledQty))
                ObserveUnbound(a, VetoCancel(a.State));
        }

        // Milliseconds from the bar close, on the clock EntryWindow uses. NaN unless the stamp is current.
        private double BarLag()
        {
            try
            {
                double lag = (ChicagoNow() - ToChicago(BarsInProgress == 1 ? Times[1][0] : Times[0][0])).TotalMilliseconds;
                return lag >= -2000 && lag <= 120000 ? lag : double.NaN;
            }
            catch { return double.NaN; }
        }

        private void SetDrillDeadline(DateTime from)
        {
            DateTime end = from.AddMinutes(authorizedHold);
            DateTime safety = SlotTime(pendingTradingDate, SafetyFlat);
            if (end > safety) end = safety;
            liveExitDeadline = end < liveSessionEnd.AddMinutes(-1) ? end : liveSessionEnd.AddMinutes(-1);
            liveExitDeadline = NextPreNewsFlattenDeadline(from, liveExitDeadline);
        }

        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice, int quantity, int filled,
            double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error, string comment)
        {
            bool guarded = !BacktestChain && liveStarted && !authorizedOnly;
            if (guarded && (!WorkersAvailable() || !EnterLedger())) return;
            try { OnOrderUpdateCore(order, limitPrice, stopPrice, quantity, filled, averageFillPrice, orderState, time, error, comment); }
            finally { if (guarded) LeaveLedger(); }
        }

        private void OnOrderUpdateCore(Order order, double limitPrice, double stopPrice, int quantity, int filled,
            double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error, string comment)
        {
            if (BacktestChain && State == State.Realtime) return;
            if (!BacktestChain && order == null && liveStarted) { LoseOwnership("null live order update"); return; }
            if (order == null && BacktestChain && Funded && State == State.Historical) FailFundedRun("Missing funded order");
            if (order == null) return;
            if (BacktestChain)
            {
                if (Funded && State == State.Historical)
                {
                    DateTime orderDate = TradingDateAt(ToChicago(time));
                    if (orderDate != botDate) FailFundedRun("Funded order crossed an unsettled Analyzer day");
                    FundedOrder item = FundedOrderFor(order, order.OrderId, quantity);
                    if ((filled == 0 &&
                         (averageFillPrice != 0 ||
                          orderState == OrderState.PartFilled)) ||
                        (filled == quantity &&
                         (orderState == OrderState.PartFilled ||
                          orderState == OrderState.Cancelled ||
                          orderState == OrderState.Rejected)))
                        FailFundedRun("Conflicting funded fill count");
                    if (order.Instrument != Instrument || order.Quantity != quantity || filled < item.Reported || filled > quantity ||
                        (orderState == OrderState.Filled && (filled == 0 || filled != quantity)) ||
                        (item.TerminalState.HasValue &&
                        (item.TerminalState != orderState || item.Reported != filled)))
                        FailFundedRun("Conflicting funded order evidence");
                    item.Reported = filled;
                    FundedLimit(item, limitPrice);
                    FundedFillView(item, filled, averageFillPrice);
                    if (filled > 0 && averageFillPrice != 0)
                    {
                        if (!Finite(averageFillPrice) || averageFillPrice < 0 ||
                            (item.Claimed.TryGetValue(filled, out double old) &&
                             Math.Abs(old - averageFillPrice) > 1e-6))
                            item.EvidenceConflict = true;

                        item.Claimed[filled] = averageFillPrice;
                    }
                    if (orderState == OrderState.PartFilled &&
                        (filled == 0 || filled == quantity))
                        item.EvidenceConflict = true;

                    if (order.Filled != 0 ||
                        order.OrderState == OrderState.Filled ||
                        order.AverageFillPrice != 0 ||
                        averageFillPrice != 0)
                        item.SawFill = true;

                    if (Terminal(orderState))
                    {
                        item.EvidenceConflict |=
                            (filled == 0 &&
                             (item.SawFill || item.Aliases.Exists(a =>
                                 a.Filled != 0 ||
                                 a.OrderState == OrderState.Filled ||
                                 a.AverageFillPrice != 0))) ||
                            (orderState != OrderState.Filled &&
                             filled == quantity) ||
                            (Terminal(order.OrderState) &&
                             (order.OrderState != orderState ||
                              order.Filled != filled));
                        item.TerminalState = orderState;
                        if (item.TerminalAverage == 0) item.TerminalAverage = averageFillPrice;
                        else if (averageFillPrice != 0 && (!Finite(averageFillPrice) || averageFillPrice < 0 ||
                            Math.Abs(item.TerminalAverage - averageFillPrice) > 1e-6))
                            FailFundedRun("Conflicting funded terminal averages");
                        CheckFundedSettlement(item);
                    }
                    RememberFundedConflicts();
                }
                if (order.Name == entryName && pen && (orderState == OrderState.Cancelled || orderState == OrderState.Rejected) && filled == 0)
                    pen = false;
                if (!Funded && order.Name == "FPX" && pex && (orderState == OrderState.Cancelled || orderState == OrderState.Rejected) && pos != 0)
                    pex = false;
                if (Funded && fundedLastBar) ObserveFundedCompletion();
                return;
            }
            if (!liveStarted || terminating || (!validated && !manualHold) || State != State.Realtime) return;
            try
            {
                var atCallback = new OrderObservation(order);
                if (!authorizedOnly && entryActive &&
                    !retired.Contains(atCallback.Name) && !retired.Contains(atCallback.Signal))
                {
                    KeepView(atCallback);
                    KeepView(new OrderObservation(atCallback, quantity, stopPrice, limitPrice,
                        atCallback.Type, orderState, filled, averageFillPrice));
                }
                if (pType == 4 && atCallback.Signal == entryName &&
                    (filled > 0 || orderState == OrderState.Filled ||
                     atCallback.Filled > 0 ||
                     atCallback.State == OrderState.Filled))
                    protectiveFill = true;

                bindingOrder = order;
                try { FreezeCloseFills(); }
                finally { bindingOrder = null; }
                CaptureCallbackViews();
                string callbackId = atCallback.Id;
                Note(string.Format(Inv, "order {0} {1} ({2}) {3} {4} qty {5} filled {6} stop {7} limit {8} error {9} {10} OCO {11} at {12:O}",
                    callbackId, atCallback.Name, atCallback.Signal, atCallback.Action, orderState, quantity, filled,
                    stopPrice, limitPrice, error, comment, atCallback.Oco, time));
                if (!validated) return; // Manual startup observes only. Never adopt prior orders.
                if (orderState == OrderState.Rejected)
                {
                    if (RealtimeErrorHandling == RealtimeErrorHandling.StopCancelClose)
                        lock (holdLock) platformRecovery = true;
                    Hold("rejected " + order.Name + ", platform recovery=" + platformRecovery + " " + error + " " + comment);
                }
                if (Terminal(orderState) && (retired.Contains(atCallback.Name) || retired.Contains(atCallback.Signal)))
                {
                    if ((retiredEmpty.Contains(atCallback.Name) ||
                         retiredEmpty.Contains(atCallback.Signal)) &&
                        (filled != 0 || atCallback.Filled != 0 ||
                         orderState == OrderState.Filled ||
                         atCallback.State == OrderState.Filled ||
                         averageFillPrice != 0 ||
                         atCallback.Average != 0))
                        LoseOwnership("late fill after retirement");
                    else if (!IdleOrder(atCallback) ||
                         quantity != atCallback.Quantity ||
                         stopPrice != atCallback.Stop ||
                         limitPrice != atCallback.Limit ||
                         orderState != atCallback.State ||
                         filled != atCallback.Filled ||
                         (averageFillPrice != 0 &&
                          averageFillPrice != atCallback.Average &&
                          !(!authorizedOnly && ValidBasis(atCallback.Id, averageFillPrice)) &&
                          !(atCallback.Average == 0 && filled == 1 &&
                            basisById.TryGetValue(atCallback.Id, out var proven) &&
                            averageFillPrice == proven)))
                        LoseOwnership("unexplained account history");
                    if (submittingEntry) SafeWatch();
                    return;
                }
                if (!authorizedOnly && (order.OrderId != callbackId || order.Name != atCallback.Name ||
                    (order.FromEntrySignal ?? "") != atCallback.Signal || order.OrderAction != atCallback.Action ||
                    order.Instrument != atCallback.Instrument))
                {
                    if (atCallback.Name == entryName && atCallback.Instrument == Instrument &&
                        atCallback.Action == RequiredAction(true) && atCallback.Quantity == pN &&
                        object.ReferenceEquals(entryOrder, order) && !string.IsNullOrWhiteSpace(callbackId))
                        entryIds.Add(callbackId);
                    Dispute();
                    return;
                }
                if (!entryActive || order.Instrument != Instrument || filled < 0 || filled > quantity ||
                    (orderState == OrderState.Filled && (filled == 0 || filled != quantity)))
                {
                    LoseOwnership("unexpected order or fill count: " + order.Name);
                    return;
                }
                if (pType == 4 && filled == quantity &&
                    quantity > 0 &&
                    (orderState == OrderState.Cancelled ||
                     orderState == OrderState.Rejected ||
                     orderState == OrderState.PartFilled))
                    drillPrices[""] = double.NaN;

                DrillFill(atCallback.Name, orderState, averageFillPrice);
                DrillOrder(atCallback);

                if (Terminal(orderState) &&
                    !Terminal(atCallback.State))
                    ObserveUnbound(atCallback, true);
                if (order.Name == entryName)
                {
                    if ((pType != 4 && filled < entryReported) || BadDrillEntry(atCallback) ||
                        !ExpectedAction(order, true) || quantity != pN || (entryOrder != null && !KnownEntry(order, callbackId)) ||
                        (entryTerminalState.HasValue && (orderState != entryTerminalState.Value || filled != entryTerminalFilled)))
                    {
                        LoseOwnership("conflicting entry update " + entryName);
                        return;
                    }
                    BindEntry(order, callbackId);
                    bool veto = VetoCancel(orderState) || VetoCancel(atCallback.State);
                    if (veto || (Terminal(atCallback.State) && atCallback.State != orderState) || atCallback.Filled > filled)
                        ObserveUnbound(atCallback, veto);
                    if (VetoCancel(order.OrderState))
                        ObserveUnbound(new OrderObservation(order), true);
                    entryReported = Math.Max(entryReported, filled);
                    if (Terminal(orderState))
                    {
                        entryTerminalState = orderState;
                        entryTerminalFilled = filled;
                    }
                    if (entryTerminalFilled >= 0 && (entryReported > entryTerminalFilled || filledQty > entryTerminalFilled))
                        LoseOwnership("entry fills exceed terminal quantity");
                    if (orderState == OrderState.Unknown) Hold("unknown entry status " + entryName);
                }
                else
                {
                    if (atCallback.Name != order.Name || atCallback.Signal != (order.FromEntrySignal ?? "") ||
                        atCallback.Action != order.OrderAction || atCallback.Instrument != order.Instrument ||
                        (!string.IsNullOrEmpty(atCallback.Oco) && atCallback.Oco != order.Oco))
                    {
                        LoseOwnership("closing identity changed during update " + atCallback.Name);
                        return;
                    }
                    CloseState c = CloseFor(order, callbackId, atCallback);
                    if (c == null || !ExpectedAction(order, false) || (c.Requested > 0 && quantity != c.Requested))
                    {
                        LoseOwnership("unidentified or wrong-side closing order " + order.Name);
                        return;
                    }
                    if (pType == 4 && c.Requested > 0 &&
                        (atCallback.Quantity != c.Requested ||
                         atCallback.Type != OrderType.Market))
                        ObserveUnbound(atCallback, true);

                    if (pType != 4)
                    {
                        var report = new OrderObservation(atCallback, quantity, stopPrice, limitPrice,
                            atCallback.Type, orderState, filled, averageFillPrice);
                        if (filled < c.Reported || !AcceptTerms(c, report, atCallback))
                            Dispute();
                    }
                    bool drill = c.Bracket && pType == 4;
                    if (c.Bracket &&
                        (VetoCancel(orderState) || VetoCancel(atCallback.State)))
                        ObserveUnbound(
                            new OrderObservation(atCallback, quantity, stopPrice,
                                limitPrice, atCallback.Type, orderState, filled),
                            true);

                    if (drill && c.DrillTerms == null && (orderState == OrderState.Working || orderState == OrderState.Accepted))
                        c.DrillTerms = atCallback;
                    OrderType type = !drill ? atCallback.Type :
                        (c.Name == "Stop loss"
                            ? OrderType.StopMarket
                            : OrderType.Limit);
                    bool contrary = drill && (quantity != 1 || atCallback.Quantity != quantity ||
                        atCallback.Stop != stopPrice || atCallback.Limit != limitPrice || atCallback.Type != type ||
                        DrillLegConflict(c, atCallback));
                    if (contrary)
                        c.NeedsIndependentRow = true;
                    if (contrary || atCallback.Filled > filled || (Terminal(atCallback.State) && atCallback.State != orderState))
                        ObserveUnbound(atCallback, contrary);
                    if (c.TerminalQty >= 0)
                    {
                        if (!Terminal(orderState) || c.State != orderState || c.TerminalQty != filled ||
                            (drill && (c.TerminalLeg.Quantity != quantity || c.TerminalLeg.Stop != stopPrice ||
                                c.TerminalLeg.Limit != limitPrice)))
                            LoseOwnership("conflicting terminal updates for " + c.Name);
                        if (submittingEntry || contrary ||
                            atCallback.Filled > filled ||
                            atCallback.State != orderState)
                            SafeWatch();
                        return;
                    }
                    c.Acknowledged = true;
                    c.State = orderState;
                    c.Reported = Math.Max(c.Reported, filled);
                    if (Terminal(orderState))
                    {
                        if (c.Bracket)
                        {
                            c.TerminalLeg = new OrderObservation(atCallback, quantity, stopPrice, limitPrice, type, orderState, filled);
                            if (drill)
                                c.DrillTerms = c.TerminalLeg;
                        }
                        c.TerminalQty = filled;
                        if (c.Reported > filled || c.Executed > filled) LoseOwnership("conflicting close quantity " + c.Name);
                        if (c == attempt && (orderState == OrderState.Cancelled || orderState == OrderState.Rejected))
                        {
                            retryAge.Restart();
                            int used = 0;
                            foreach (var prior in closes)
                                if (prior.Requested > 0) ++used;

                            Note(c.Name + (used >= 2
                                ? " refused, FPX exhausted, verify remaining exposure now"
                                : " refused, no retry for 30 seconds"));
                        }
                    }
                    if (c.Name == "Stop loss" && (orderState == OrderState.PartFilled || filled > 0)) c.Triggered = true;
                    if (orderState == OrderState.Unknown) Hold("unknown closing order state " + c.Name);
                }
                if (disconnected && Connected())
                    lock (holdLock) if (reconnectGeneration == lossGeneration) freshOrder = true;
                SafeWatch();
            }
            catch (Exception e) { LoseOwnership("order update failed: " + e.Message); }
        }

        private bool IdleViewsAgree(EvidenceRead read)
        {
            try { return ReadExposureCore(true, true, read); }
            catch { return false; }
        }

        protected override void OnPositionUpdate(Position position, double averagePrice, int quantity, MarketPosition marketPosition)
        {
            bool guarded = !BacktestChain && liveStarted && !authorizedOnly;
            if (guarded && (!WorkersAvailable() || !EnterLedger())) return;
            try { OnPositionUpdateCore(position, averagePrice, quantity, marketPosition); }
            finally { if (guarded) LeaveLedger(); }
        }

        private void OnPositionUpdateCore(Position position, double averagePrice, int quantity, MarketPosition marketPosition)
        {
            if (BacktestChain)
            {
                if (Funded && State == State.Historical)
                {
                    RememberFundedConflicts();
                    lastFundedNonflat = marketPosition != MarketPosition.Flat || quantity != 0;
                    if (fundedLastBar) ObserveFundedCompletion();
                }
                return;
            }
            var read = new EvidenceRead();
            if (State == State.Realtime && liveStarted && validated &&
                !terminating && !entryActive &&
                position != null && position.Instrument == Instrument &&
                (SignedQuantity(marketPosition, quantity) != 0 ||
                 SignedQuantity(position.MarketPosition,
                     position.Quantity) != 0 ||
                 !IdleViewsAgree(read)))
            {
                if (read.Contended) { FlushHold(); return; }
                LoseOwnership("unexpected exposure while idle");
            }

            if (State == State.Realtime && liveStarted && validated &&
                !terminating && !entryActive && !held &&
                stateOk && !recoveryRequired && !awaitingCash &&
                position != null && position.Instrument == Instrument)
            {
                try
                {
                    if (!IdleHistory(false, true, out bool contended) || (!authorizedOnly && !IdleCashMatches(ReadCash(), read)))
                    {
                        if (!contended && !read.Contended) Hold("unexplained account history");
                        else FlushHold();
                    }
                }
                catch
                {
                    Hold("unexplained account history");
                }
            }

            if (State == State.Realtime && entryActive && pType != 4)
            {
                if (position == null || position.Instrument != Instrument) Dispute();
                else
                {
                    PositionEvidence(3, SignedQuantity(marketPosition, quantity), true);
                    PositionEvidence(4, SignedQuantity(position.MarketPosition, position.Quantity), true);
                    CaptureBoundary();
                }
            }
            if (State == State.Realtime && entryActive && pType == 4 &&
                position != null && position.Instrument == Instrument)
            {
                int q = SignedQuantity(marketPosition, quantity);
                int current = SignedQuantity(
                    position.MarketPosition, position.Quantity);

                CaptureBoundary("position update");
                if (ClosingDrill &&
                    ((q != 0 && q != pSide) ||
                     (current != 0 && current != pSide)))
                    LoseOwnership(exitQty > 0
                        ? "unexpected exposure after close"
                        : "unexpected exposure during drill");

                if (exitQty == 0)
                {
                    if (q != 0 || current != 0)
                        drillPositionSeen = true;

                    if ((q != pSide ||
                         (current != pSide &&
                          (current != 0 || openViews != 0))) &&
                        (drillPositionSeen ||
                         filledQty > 0 || entryReported > 0))
                        closeHint = true;
                }
            }
            if (State == State.Realtime && liveStarted && !terminating && disconnected && Connected() &&
                position != null && position.Instrument == Instrument)
                lock (holdLock) if (reconnectGeneration == lossGeneration) freshPosition = true;
            if (submittingEntry) SafeWatch();
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            bool guarded = !BacktestChain && liveStarted && !authorizedOnly;
            if (guarded && (!WorkersAvailable() || !EnterLedger())) return;
            try { OnExecutionUpdateCore(execution, executionId, price, quantity, marketPosition, orderId, time); }
            finally { if (guarded) LeaveLedger(); }
        }

        private void OnExecutionUpdateCore(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (BacktestChain && State == State.Realtime) return;
            Order o = execution == null ? null : execution.Order;
            if (BacktestChain)
            {
                if (Funded && State == State.Historical)
                {
                    if (o == null || quantity <= 0 || o.Instrument != Instrument || !ExpectedAction(o, o.Name == entryName))
                        FailFundedRun("Invalid funded execution");
                    if (execution.Quantity != quantity || execution.Price != price)
                        FailFundedRun("Conflicting funded execution values");
                    string observedId = o.OrderId;
                    if (!string.IsNullOrEmpty(observedId) && !string.IsNullOrEmpty(orderId) && observedId != orderId)
                        FailFundedRun("Contradictory funded execution order ID");
                    if (string.IsNullOrWhiteSpace(executionId) ||
                        (!string.IsNullOrEmpty(execution.ExecutionId) && execution.ExecutionId != executionId) ||
                        !fundedExecIds.Add(executionId) ||
                        !Finite(price) || price <= 0 || !Finite(price * quantity))
                        FailFundedRun("Invalid or duplicate funded execution");
                    bool sessionExit = o.Name == "Exit on session close" && string.IsNullOrEmpty(o.FromEntrySignal);
                    if (o.Name != entryName && !sessionExit && (o.FromEntrySignal != entryName ||
                        (o.Name != "FPX" && o.Name != "Stop loss" && o.Name != "Profit target")))
                        FailFundedRun("Unidentified funded exit");
                    if (o.Name == entryName ? (!pen || quantity > pN - filledQty) : pos == 0)
                        FailFundedRun("Unreserved funded fill");
                    if ((o.Name == "FPX" && !pex) || (o.Name == "Profit target" && !(pTg > 0)))
                        FailFundedRun("No matching funded exit instruction");
                    DateTime executionDate = TradingDateAt(ToChicago(time));
                    if (executionDate != botDate) FailFundedRun("Funded execution crossed an unsettled Analyzer day");
                    if (o.Name != entryName && pos != 0 &&
                        (quantity > filledQty - exitQty || (pen && quantity == filledQty - exitQty)))
                        FailFundedRun("Ambiguous historical partial fill");
                    FundedOrder item = FundedOrderFor(o, string.IsNullOrEmpty(orderId) ? observedId : orderId, o.Quantity);
                    if (o.Name == "FPX" && item != fundedFpx) FailFundedRun("Unbound funded FPX");
                    if (quantity > item.Quantity - item.Executed ||
                        (item.TerminalState.HasValue && quantity > item.Reported - item.Executed))
                        FailFundedRun("Funded execution exceeds order evidence");

                    if (item.Name == "Profit target")
                    {
                        if (item.Executed == 0 ||
                            pSide * (price - item.Worst) < 0)
                            item.Worst = price;

                        item.Side = pSide;
                        if (fundedEntryFills == 1 && filledQty == pN && pTg > 0)
                            item.Planned = epx + pSide * pTg * TickSize;
                    }

                    item.Executed += quantity;
                    if (price % TickSize != 0)
                        item.EvidenceConflict = true;

                    item.Value += price * quantity;
                    item.Actual[item.Executed] = item.Value / item.Executed;
                    CheckFundedSettlement(item);
                    if (o.Name != entryName &&
                        (time < entryTime ||
                         (o.Name == "Profit target" &&
                          o.OrderType == OrderType.Limit &&
                          o.LimitPrice > 0 &&
                          pSide * (price - o.LimitPrice) < 0)))
                        item.EvidenceConflict = true;

                    RememberFundedConflicts();

                    if (item.Limit > 0 &&
                        pSide * (price - item.Limit) < 0)
                        item.EvidenceConflict = true;

                    if (o.Name == entryName)
                    {
                        if (filledQty == 0) fundedEntryValue = 0;
                        fundedEntryValue += price * quantity;
                        fundedEntryFills++;
                        double average = o.AverageFillPrice;
                        if (!Finite(fundedEntryValue) || (filledQty + quantity == pN && average != 0 &&
                            (!Finite(average) || Math.Abs(fundedEntryValue / pN - average) > 1e-6)))
                            FailFundedRun("Inconsistent funded entry average");
                    }
                    else if (!Finite(exitValue + price * quantity))
                        FailFundedRun("Invalid funded exit value");
                }
                BacktestExecution(o, price, quantity, time);
                // Keep the evaluation routine unchanged. No close can use a mutable funded entry average.
                if (Funded && State == State.Historical)
                {
                    if (o.Name == entryName) epx = fundedEntryValue / filledQty;
                    if (!Finite(epx) || !Finite(x) || !Finite(dayPnl)) FailFundedRun("Invalid funded economics");
                }
                if (Funded && fundedLastBar) ObserveFundedCompletion();
                return;
            }
            if (!liveStarted || terminating || (!validated && !manualHold) || State != State.Realtime) return;
            try
            {
                string objectId = o?.OrderId, name = o?.Name, signal = o?.FromEntrySignal ?? "", oco = o?.Oco;
                OrderAction action = o == null ? default(OrderAction) : o.OrderAction;
                if (!authorizedOnly && entryActive && o != null &&
                    !string.IsNullOrWhiteSpace(executionId) && !beforeEntry.Contains(executionId) &&
                    (!seenExecutions.ContainsKey(executionId) || drillRows.ContainsKey(executionId)))
                {
                    if (execution.ExecutionId != executionId || execution.Quantity != quantity ||
                        execution.Price != price || !TrackFill(executionId, execution, false))
                    {
                        Dispute();
                        return;
                    }
                }
                if (pType == 4 && signal == entryName && quantity > 0)
                    protectiveFill = true;

                FreezeCloseFills();
                ExecutionStamp duplicate;
                if (pType == 4 && entryActive && o != null &&
                    !string.IsNullOrWhiteSpace(executionId) &&
                    drillRows.ContainsKey(executionId) &&
                    seenExecutions.TryGetValue(executionId, out duplicate) &&
                    (execution.ExecutionId != executionId ||
                     execution.Quantity != quantity ||
                     execution.Price != price ||
                     !RowMatches(new OrderObservation(o), duplicate)))
                    drillPrices[executionId] = double.NaN;

                if (entryActive && pType == 4 && o != null &&
                    !string.IsNullOrWhiteSpace(executionId) &&
                    !seenExecutions.ContainsKey(executionId))
                {
                    KeepExecutionOrder(executionId, o);

                    if (!drillPrices.ContainsKey(executionId))
                        drillPrices.Add(executionId, price);

                    if (beforeEntry.Contains(executionId) ||
                        execution.ExecutionId != executionId ||
                        execution.Quantity != quantity ||
                        execution.Price != price)
                        drillPrices[executionId] = double.NaN;
                }

                CaptureCallbackViews();
                double commission = double.NaN;
                try
                {
                    if (execution != null)
                        commission = execution.Commission;
                }
                catch (Exception) when (entryActive)
                {
                    CommissionChanged(executionId);
                }
                if (entryActive && executionId != null &&
                    firstFees.TryGetValue(executionId, out var firstFee))
                    earlyFee |= firstFee != commission;
                Note(string.Format(Inv, "execution {0} order {1} {2} {3} qty {4} price {5} signal {6} at {7:O} commission {8:R}",
                    executionId, string.IsNullOrEmpty(orderId) && o != null ? objectId : orderId,
                    o == null ? "missing" : name, o == null ? "?" : action.ToString(),
                    quantity, price, o == null ? "" : signal, time, commission));
                if (!validated) return;
                if (o == null || o.Instrument != Instrument || string.IsNullOrWhiteSpace(executionId) ||
                    quantity <= 0 || !Finite(price) || price <= 0)
                {
                    LoseOwnership("execution identity, price or quantity unresolved");
                    return;
                }
                if (!authorizedOnly &&
                    (execution.ExecutionId != executionId || execution.Quantity != quantity ||
                     execution.Price != price || price % TickSize != 0 ||
                     !object.ReferenceEquals(o, execution.Order) ||
                     objectId != o.OrderId || action != o.OrderAction || name != o.Name ||
                     signal != (o.FromEntrySignal ?? "") || (oco ?? "") != (o.Oco ?? "")))
                {
                    Dispute();
                    return;
                }
                ExecutionStamp prior;
                if (seenExecutions.TryGetValue(executionId, out prior))
                {
                    if (entryActive && pType == 4 &&
                        drillRows.ContainsKey(executionId) &&
                        ToChicago(time) != (prior.Name == entryName
                            ? drillEntryTime : drillCloseTime))
                    {
                        drillTimeConflict = true;
                        Hold("changed execution time " + executionId);
                    }
                    if (!prior.Commission.Equals(commission)) CommissionChanged(executionId);
                    // Explicit IDs are immutable callback evidence. Never compare two mutable OrderId properties.
                    bool same = !string.IsNullOrWhiteSpace(prior.CallbackOrderId)
                        ? prior.CallbackOrderId == orderId
                        : string.IsNullOrEmpty(orderId) && object.ReferenceEquals(prior.Order, o);
                    same &= prior.ObjectId == objectId && prior.Name == name && prior.Signal == signal &&
                        (prior.Oco ?? "") == (oco ?? "") &&
                        prior.Action == action;

                    if (!authorizedOnly) same &= ToChicago(time) == prior.Time;
                    if (retired.Contains(prior.Name) || retired.Contains(prior.Signal))
                        same &= ToChicago(time) == prior.Time &&
                            execution.ExecutionId == executionId &&
                            IdleFill(executionId, execution.Quantity,
                                execution.Price, new OrderObservation(o));

                    if (!same || prior.Quantity != quantity || prior.Price != price)
                        LoseOwnership("conflicting reuse of execution ID " + executionId);
                    else if (prior.Commission.Equals(commission)) Note("duplicate execution " + executionId);
                    if (submittingEntry) SafeWatch();
                    return;
                }
                bool entering = o.Name == entryName;
                if (!authorizedOnly && beforeEntry.Contains(executionId))
                {
                    Dispute();
                    return;
                }
                if (!string.IsNullOrEmpty(orderId) &&
                    !string.IsNullOrEmpty(objectId) &&
                    orderId != objectId &&
                    !(entering
                        ? entryIds.Contains(orderId) &&
                          entryIds.Contains(objectId)
                        : closes.Exists(c =>
                            c.Name == name && c.Ids.Contains(orderId) &&
                            c.Ids.Contains(objectId))))
                {
                    LoseOwnership("unproven execution alias " + executionId);
                    return;
                }

                if (!entryActive || !ExpectedAction(o, entering) || tradeBooked)
                {
                    LoseOwnership("unassigned or wrong-action execution " + executionId);
                    return;
                }
                CloseState closing = null;
                DateTime ct = ToChicago(time);
                DateTime date = TradingDateAt(ct);
                if (entering)
                {
                    if (quantity > pN - filledQty || (entryTerminalFilled >= 0 && quantity > entryTerminalFilled - filledQty) ||
                        (entryOrder != null && !KnownEntry(o, orderId)))
                    {
                        LoseOwnership("entry execution beyond reservation " + executionId);
                        return;
                    }
                    BindEntry(o, orderId);
                    // Cash-only entry debits have no corresponding reported commission.
                    entryFees += pType != 4 && CashOnly ? quantity * CashOnlyEntryPerMicro : commission;
                    entryValue += price * quantity;
                    filledQty += quantity;
                    epx = entryValue / filledQty;
                    pos = pSide; n = filledQty; typ = pType;
                    lots.Add(new Lot {
                        Qty = quantity,
                        Stop = Instrument.MasterInstrument.RoundToTickSize(price - pSide * pSt * TickSize),
                        Target = Instrument.MasterInstrument.RoundToTickSize(price + pSide * pTg * TickSize)
                    });
                    if ((pType == 4 ? ChicagoNow() : ct) >= liveEntryCutoff ||
                        date != pendingTradingDate)
                    {
                        entryDateConflict |= date != pendingTradingDate;
                        Hold("late entry execution " + executionId + ", cancel remainder and exit owned fills");
                        WantExit("entry fill outside trading window");
                    }
                    if (filledQty == quantity && pType == 4)
                    {
                        drillEntryTime = ct;
                        if (ct < drillSent.AddSeconds(-2) ||
                            ct > ChicagoNow().AddSeconds(2))
                        {
                            drillTimeConflict = true;
                            Hold("drill fill time disputed, using submission deadline");
                        }
                        else SetDrillDeadline(ct);
                        Note("drill deadline CT " + liveExitDeadline.ToString("s", Inv));
                    }
                }
                else
                {
                    CloseState c = closing = CloseFor(o, orderId);
                    if (c == null) { LoseOwnership("unidentified closing execution " + executionId); return; }
                    if (pType != 4 && quantity > Math.Min(pN, o.Quantity) - c.Executed)
                        Dispute();
                    if (pType == 4)
                    {
                        drillCloseTime = ct;
                        if (c.Requested > 0 && ct < c.Sent.AddSeconds(-2))
                        {
                            drillTimeConflict = true;
                            Hold("execution predates FPX request");
                        }
                        if (ct > ChicagoNow().AddSeconds(2))
                        {
                            drillTimeConflict = true;
                            Hold("closing execution in future");
                        }
                    }
                    pending.Add(new ClosingFill { Close = c, Price = price, Qty = quantity, Date = date, Id = executionId });
                    if (exitQty + quantity > filledQty) Note("pending " + executionId + " awaiting entry executions");
                }
                TelFill(time, price, quantity, closing, o);
                seenExecutions.Add(executionId, new ExecutionStamp {
                    Time = ct, Close = closing,
                    Execution = execution, Order = o, CallbackOrderId = orderId,
                    ObjectId = objectId, Name = name, Signal = signal, Oco = oco, Action = action,
                    Quantity = quantity, Price = price, Commission = commission
                });
                if (pType != 4)
                {
                    executionOrder.Add(seenExecutions[executionId]);
                    if (ct < drillSent.AddSeconds(-2) || ct > ChicagoNow().AddSeconds(2) ||
                        (closing != null && closing.Requested > 0 && ct < closing.Sent.AddSeconds(-2)))
                        Dispute();
                }
                if (!TryRead(cashLock, authorizedOnly ? -1 : 0))
                    EvidenceBusy();
                else
                {
                    try
                    {
                        executionSequence = cashSequence;
                        if (entering && pType != 4) RestartBurst(quantity);
                    }
                    finally { System.Threading.Monitor.Exit(cashLock); }
                }
                reportedFees += commission >= 0 ? commission : double.NaN;
                SafeWatch();
            }
            catch (Exception e) { LoseOwnership("execution update failed: " + e.Message); }
        }

        private bool ExpectedAction(Order o, bool entering)
        {
            return o.OrderAction == RequiredAction(entering);
        }

        private OrderAction RequiredAction(bool entering)
        {
            return entering ? (pSide > 0 ? OrderAction.Buy : OrderAction.SellShort)
                            : (pSide > 0 ? OrderAction.Sell : OrderAction.BuyToCover);
        }

        private static bool VetoCancel(OrderState st)
        {
            return st == OrderState.CancelPending || st == OrderState.CancelSubmitted || st == OrderState.Unknown;
        }

        // Only the managed return and validated strategy callbacks can prove entry IDs.
        private void BindEntry(Order order, string id)
        {
            entryOrder = order;
            if (order != null &&
                !drillEntries.Exists(r =>
                    object.ReferenceEquals(r, order)))
                drillEntries.Add(order);
            if (!string.IsNullOrWhiteSpace(id) &&
                closes.Exists(c => c.Ids.Contains(id)))
                LoseOwnership("entry reused closing ID " + id);
            if (order != null && !string.IsNullOrEmpty(id)) entryIds.Add(id);
        }

        private bool KnownEntry(Order order, string id)
        {
            return entryOrder != null && (object.ReferenceEquals(entryOrder, order) ||
                (!string.IsNullOrEmpty(id) && entryIds.Contains(id)));
        }

        private bool ProvenEntryView(OrderObservation a)
        {
            return KnownEntry(a.Order, a.Id) &&
                (Terminal(a.State) ||
                 string.IsNullOrWhiteSpace(a.Id) ||
                 entryIds.Contains(a.Id));
        }

        private bool BadDrillEntry(OrderObservation a)
        {
            return (a.Name != entryName ||
                 a.Instrument != Instrument ||
                 a.Action != RequiredAction(true) ||
                 a.Type != OrderType.Market ||
                 a.Quantity != pN ||
                 !string.IsNullOrEmpty(a.Signal));
        }

        private bool EntryTerminalMatches(OrderObservation obs)
        {
            return obs.State == entryTerminalState && obs.Filled == entryTerminalFilled;
        }

        private static bool SameOrder(Order a, Order b)
        {
            return object.ReferenceEquals(a, b) || (a != null && b != null && !string.IsNullOrEmpty(a.OrderId) && a.OrderId == b.OrderId);
        }

        private static bool Matches(CloseState c, Order o)
        {
            return c.Name == o.Name && Proven(c, o, o.OrderId);
        }

        private static bool Proven(CloseState c, Order order, string id)
        {
            return c.References.Exists(r => object.ReferenceEquals(r, order)) ||
                (!string.IsNullOrEmpty(id) && c.Ids.Contains(id));
        }

        private static bool SameTerms(OrderObservation a, OrderObservation b)
        {
            return a.Type == b.Type && a.Stop == b.Stop && a.Limit == b.Limit;
        }

        private bool BadLeg(CloseState c, OrderObservation a)
        {
            if (c.Requested > 0 && c.Settled && a != null)
                return a.Name != c.Name ||
                    a.Signal != entryName ||
                    a.Instrument != Instrument ||
                    a.Action != RequiredAction(false) ||
                    a.Quantity != c.Requested ||
                    a.Type != OrderType.Market ||
                    string.IsNullOrWhiteSpace(a.Id) ||
                    !c.Ids.Contains(a.Id);

            return c.Bracket && a != null &&
                (a.Name != c.Name || a.Signal != entryName ||
                 a.Instrument != Instrument ||
                 a.Action != RequiredAction(false) ||
                 ((c.Ids.Count != 0 ||
                   !string.IsNullOrEmpty(a.Id)) &&
                  !c.Ids.Contains(a.Id)) ||
                 string.IsNullOrWhiteSpace(c.Oco) ||
                 a.Oco != c.Oco);
        }

        private static bool DrillLegConflict(CloseState c, OrderObservation leg)
        {
            return c.DrillTerms != null && (leg.Quantity != 1 || !SameTerms(leg, c.DrillTerms) ||
                (Terminal(leg.State) && (c.Ids.Count != 0 || !string.IsNullOrEmpty(leg.Id)) && !c.Ids.Contains(leg.Id)));
        }

        private static bool FirstId(OrderObservation a, OrderObservation b)
        {
            return a.Name == b.Name && a.Signal == b.Signal && a.Action == b.Action && a.Instrument == b.Instrument &&
                string.IsNullOrEmpty(a.Id) && !string.IsNullOrEmpty(b.Id) && object.ReferenceEquals(a.Order, b.Order) &&
                !string.IsNullOrEmpty(b.Oco) && (string.IsNullOrEmpty(a.Oco) || a.Oco == b.Oco) &&
                SameTerms(a, b) && a.State == b.State &&
                a.Filled == 0 && b.Filled == 0 && a.Quantity == b.Quantity &&
                (a.State == OrderState.Working || a.State == OrderState.Accepted);
        }

        private void Remember(CloseState c, Order o, string id, OrderObservation atCallback = null)
        {
            if (object.ReferenceEquals(o, c.ReturnOnly))
                c.ReturnOnly = null;
            if (c.Bracket && unbound.Count != 0)
            {
                var binding = new OrderObservation(o);
                var initial = pType != 4 && c.Order == null && atCallback != null
                    ? BindInitialized(atCallback, binding) : null;
                foreach (OrderObservation a in unbound)
                {
                    if (a == initial) continue;
                    if (a.Name != c.Name || (!string.IsNullOrEmpty(a.Oco) && !string.IsNullOrEmpty(binding.Oco) &&
                        a.Oco != binding.Oco)) continue;
                    // Logging can change the handle. Neither snapshot may hide a contradiction,
                    // even if the first managed callback still has a blank ID.
                    if (a.Id != id)
                        a.RequireRefresh |= id != binding.Id || !FirstId(a, binding) ||
                            (atCallback != null && !FirstId(a, atCallback));
                    else if ((!string.IsNullOrEmpty(id) ||
                              object.ReferenceEquals(a.Order, o)) &&
                             ((pType == 4 && a.Quantity != 1) ||
                              !SameTerms(a, binding) ||
                              (atCallback != null &&
                               !SameTerms(a, atCallback))))
                        a.RequireRefresh = true;
                }
            }
            if (!string.IsNullOrEmpty(o.Oco))
            {
                if (!string.IsNullOrEmpty(c.Oco) && c.Oco != o.Oco) LoseOwnership("OCO identity changed " + c.Name);
                c.Oco = o.Oco;
                if (pType == 4 && c.Bracket &&
                    drillOco.ContainsValue(c.Oco))
                    drillPrices[""] = double.NaN;
            }
            if (!string.IsNullOrWhiteSpace(id) &&
                (entryIds.Contains(id) ||
                 closes.Exists(other =>
                     other != c && other.Ids.Contains(id))))
                LoseOwnership("reused order ID " + id);

            if (!string.IsNullOrWhiteSpace(id))
                c.Ids.Add(id);
            if (!c.References.Exists(r => object.ReferenceEquals(r, o))) c.References.Add(o);
            c.Order = o;
        }

        // Account snapshots may veto. Only callbacks and the unique authored return can bind identity.
        private CloseState CloseFor(Order o, string id, OrderObservation atCallback = null)
        {
            bool session = o.Name == "Exit on session close" && string.IsNullOrEmpty(o.FromEntrySignal);
            if (!session && o.FromEntrySignal != entryName) return null;
            CloseState found = null;
            foreach (CloseState c in closes)
            {
                if (c.Name != o.Name || (c.Order != null && !Proven(c, o, id))) continue;
                if (found != null) return null;
                found = c;
            }
            if (found == null)
            {
                if (!session && o.Name != "Stop loss" && o.Name != "Profit target") return null;
                found = new CloseState { Name = o.Name };
                closes.Add(found);
            }
            Remember(found, o, id, atCallback);
            return found;
        }

        private void ApplyExecutions()
        {
            while (pending.Count != 0)
            {
                ClosingFill f = pending[0];
                if (f.Qty > filledQty - exitQty)
                {
                    if (pType != 4 && f.Qty > (entryTerminalFilled >= 0 ? entryTerminalFilled : pN) - exitQty)
                        Dispute();
                    break;
                }
                pending.RemoveAt(0);
                f.Close.Executed += f.Qty;
                if (f.Close.TerminalQty >= 0 && f.Close.Executed > f.Close.TerminalQty)
                    LoseOwnership("closing executions exceed terminal quantity " + f.Id);
                realized.Add(f);
                exitQty += f.Qty;
                exitValue += f.Price * f.Qty;
                lastExitName = f.Close.Name;
                Note(string.Format(Inv, "applied {0} on {1:yyyy-MM-dd}, entry qty {2}, closed {3}, remaining {4}",
                    f.Id, f.Date, filledQty, exitQty, filledQty - exitQty));
            }
            bool wasPending = pen;
            lock (holdLock)
            {
                interruptedEntry |= disconnected && pen;
                System.Threading.Volatile.Write(ref pen, entryTerminalFilled < 0 || filledQty != entryTerminalFilled);
            }
            // A terminal partial cancellation shrinks the reservation even if
            // there is no further cash event or the account cache is still stale.
            if (wasPending && !pen && pType != 4 && authorizedFee > 0 && exitQty == 0)
            {
                if (!TryRead(cashLock, 0)) EvidenceBusy();
                else
                {
                    try
                    {
                        if (feePath.Entry != 0 && !EntryBalance(feePath.Entry, filledQty))
                            closeHint = feePath.EntryVeto = true;
                    }
                    finally { System.Threading.Monitor.Exit(cashLock); }
                }
            }
            if (pex && attempt.Settled)
            {
                Note(attempt.Name + " settled, terminal=" + attempt.TerminalQty + " executed=" + attempt.Executed);
                pex = false;
                exitAge.Reset();
            }
        }

        private bool UnconfirmedEntry(string handleId)
        {
            if ((entryIds.Count == 0 && string.IsNullOrEmpty(handleId)) || entryIds.Contains(handleId))
                return false;
            Hold("unconfirmed entry ID, verify and cancel the remainder manually now " + entryName);
            return true;
        }

        private void RequestEntryCancellation()
        {
            if (entryCancelRequested || entryTerminalFilled >= 0 || entryOrder == null || disconnected ||
                !Connected() || platformRecovery || ownershipLost || terminating) return;
            try
            {
                using (var gate = OrderGate())
                {
                    if (gate == null || !Connected() || entryCancelRequested || entryTerminalFilled >= 0 ||
                        entryOrder == null || !entryActive || !liveStarted || !validated || watchAgain) return;
                    // Refresh the account evidence after the probe. Only the entry vetoes below
                    // apply to cancellation of a verified remainder.
                    bool inspect, accounted;
                    if (pType == 4 &&
                        (DrillCashVeto() || !ExposureAgrees(true) ||
                         string.IsNullOrWhiteSpace(entryOrder.OrderId)))
                        return;

                    bool clear = ClosingReady(filledQty - exitQty, out inspect, out accounted);
                    if (!ExecutionsAgree()) return;
                    if (pType == 4 &&
                        (!Connected() || DrillCashVeto() || !ExposureAgrees(true) ||
                         !InspectClosing(filledQty - exitQty,
                             out inspect, out accounted, true, false)))
                        return;
                    if (pType != 4 && (UnconfirmedEntry(entryOrder.OrderId) || !clear)) return;
                    // The drill also retains its explicit one-micro cancellation vetoes.
                    if (unbound.Exists(a => a.Name == entryName &&
                        (!ProvenEntryView(a) || a.RequireRefresh || a.Quantity != pN ||
                         a.Action != RequiredAction(true) || a.Filled >= pN ||
                         (a.State != OrderState.Working && a.State != OrderState.Accepted && a.State != OrderState.PartFilled))))
                    {
                        Hold("verify fills and cancel remainder manually now " + entryName);
                        return;
                    }

                    if (drillInvalidEvent || EntryEvidencePending() ||
                        BadOlderEntry() || filledQty >= pN || entryReported >= pN || entryOrder.Filled >= pN)
                        return;
                    if (!string.IsNullOrEmpty(entryOrder.FromEntrySignal) ||
                        entryOrder.OrderType != OrderType.Market ||
                        entryOrder.Instrument != Instrument ||
                        entryOrder.Name != entryName ||
                        entryOrder.Quantity != pN ||
                        !ExpectedAction(entryOrder, true))
                    {
                        LoseOwnership("entry identity changed before cancellation");
                        return;
                    }
                    string handleId = entryOrder.OrderId;
                    if (pType == 4 && UnconfirmedEntry(handleId)) return;
                    OrderState st = entryOrder.OrderState;
                    if (st == OrderState.Unknown) { Hold("entry cancellation unsafe, unknown order state"); return; }
                    if (Terminal(st) || st == OrderState.CancelPending || st == OrderState.CancelSubmitted) return;
                    if ((pType != 4 && !Connected()) ||
                        manualHold || disconnected || platformRecovery ||
                        ownershipLost || terminating ||
                        connectionCheck != ConnectionCheck.Complete || watchAgain || entryTerminalFilled >= 0 || entryCancelRequested) return;
                    if (pType == 4 &&
                        (drillInvalidEvent || EntryEvidencePending()))
                        return;
                    if (pType != 4 && ((st != OrderState.Working && st != OrderState.Accepted &&
                        st != OrderState.PartFilled) || !DispatchSafe(filledQty - exitQty, true, out _) ||
                        entryTerminalFilled >= 0 || entryCancelRequested || entryOrder.OrderId != handleId ||
                        entryOrder.OrderState != st || entryOrder.Filled != filledQty || entryReported != filledQty ||
                        filledQty >= pN || EntryEvidencePending())) return;
                    // The entry cutoff can request cancellation. Platform handoff ends our authority.
                    if (PlatformWindow()) return;
                    entryCancelRequested = true;
                    try { CancelOrder(entryOrder); }
                    finally { CaptureBoundary(); }
                }
                Note("cancellation requested for remaining " + entryName);
            }
            catch (Exception e)
            {
                Note("cancellation failed for " + entryName + " " + e.Message);
                Hold("entry cancellation failed: " + e.Message);
            }
        }

        // A scheduled exit queues its lines and dispatches first. Its caller releases them on every path.
        private void WantExit(string reason, bool scheduled = false)
        {
            TelNewsExit(reason);
            if (exitWanted) return;
            exitWanted = true;
            exitReason = reason;
            if (scheduled) QueueDeferredNote("exit wanted: " + reason);
            else Note("exit wanted: " + reason);
        }

        private void RequestExit(string reason)
        {
            if (BacktestChain || State != State.Realtime || !entryActive || terminating || !liveStarted) return;
            try
            {
                WantExit(reason, true);
                SafeWatch();
            }
            finally { ReleaseDeferredNotes("exit"); }
        }

        private void ExitDecision(string decision, bool dispatching = false)
        {
            if (!exitWanted) return;
            string message = "exit (" + exitReason + ") " + decision;
            if (!dispatching) { Change(ref lastDecision, message); return; }
            if (message == lastDecision) return;
            lastDecision = message;
            QueueDeferredNote(message);
        }

        // the Analyzer's execution accounting exactly as verified against the Python twin (3,853 trades)
        private void BacktestExecution(Order o, double price, int quantity, DateTime time)
        {
            if (o == null || string.IsNullOrEmpty(entryName)) return;
            if (o.Name == entryName)
            {
                filledQty += quantity;
                epx = o.AverageFillPrice;
                pos = pSide; n = filledQty; typ = pType;
                stopTicksUsed = pSt; targetTicksUsed = pTg;
                if (filledQty >= pN) pen = false;
                if (filledQty == quantity) entryTime = time;
                return;
            }
            if (pos == 0) return;
            exitQty += quantity;
            exitValue += price * quantity;
            if (exitQty < filledQty) return;
            double xp = exitValue / exitQty;
            double pv = Instrument.MasterInstrument.PointValue;
            double pnl = pos * (exitValue - fundedEntryValue) * pv
                       - filledQty * CostPerMicro;
            int why = o.Name == "Stop loss" ? 1 : o.Name == "Profit target" ? 2 : 3;
            int m, clock; DateTime date;
            Clock(time, out m, out clock, out date);
            if (Funded) dayPnl += pnl;
            x += pnl;
            if (tradeLog != null)
                tradeLog.WriteLine(string.Format(CultureInfo.InvariantCulture, "{0:yyyy-MM-dd HH:mm:ss},{1:yyyy-MM-dd HH:mm:ss},{2},{3},{4},{5},{6},{7},{8:F2},{9},{10},{11},{12:F2},{13:F4}",
                    entryTime, time, pos, filledQty, epx, xp, typ, accounts, x, why, stopTicksUsed, targetTicksUsed, floorRel, yardstick));
            pos = 0; n = 0; pen = false; pex = false; filledQty = 0; exitQty = 0; exitValue = 0;
            if (Funded)
            {
                if (x <= floorRel) alive = false;
            }
            else if (x >= ProfitTarget - 1e-6) { passes++; alive = false; freeAt = m + NewAccountDelayMinutes; }
            else if (x <= floorRel + 1) { alive = false; freeAt = m + NewAccountDelayMinutes; }
        }

        // ---------- Strategy 6: PFE(6,12) -> DoubleStochastics of it (14), DoubleStochastics of price (10) ----------
        private void OnStrategy6Bar()
        {
            const int Per = 6, Smooth = 12;
            double c = Closes[1][0], h = Highs[1][0], l = Lows[1][0];
            int t = s6c.Count;
            s6c.Add(c); s6h.Add(h); s6l.Add(l);
            double single = t == 0 ? 1.0 : Math.Sqrt((s6c[t - 1] - c) * (s6c[t - 1] - c) + 1);
            s6single.Add(single);
            double raw = 0;
            if (t < Per) s6div.Add(single + (t > 0 ? s6div[t - 1] : 0));
            else
            {
                double dv = single + s6div[t - 1] - s6single[t - Per];
                s6div.Add(dv);
                double d = c - s6c[t - Per];
                raw = (c < s6c[t - Per] ? -1 : 1) * Math.Sqrt(d * d + Per * Per) / dv;
            }
            double k = 2.0 / (1 + Smooth);
            s6pfe.Add(t == 0 ? raw : raw * k + (1 - k) * s6pfe[t - 1]);
            s6dsi.Add(s6pfe[t], s6pfe, s6pfe);
            s6ds.Add(c, s6h, s6l);

            int m, clock; DateTime date;
            Clock(Times[1][0], out m, out clock, out date);
            if (date != s6Date) { s6pos = 0; s6Date = date; }
            if (t < 20 || t < 1 || m >= 1380) return;
            bool rising = s6ds.K(0) > s6ds.K(1);
            double dsi = s6dsi.K(0);
            int s = 0;
            if (dsi >= 85 && rising) s = 1;
            if (dsi <= 4 && !rising) s = -1;
            if (s == 0 || s == s6pos) return;
            s6pos = s;
            if (!BacktestChain && entryActive && !tradeBooked && pType == 1 && pSide == -s)
            {
                RequestExit("Strategy 6 reversal on reserved entry");
                return;
            }
            if (pos == -s && typ == 1 && !pex) { if (BacktestChain) ExitPosition(); else RequestExit("Strategy 6 changed side"); return; }
            if (pos == 0 && !pen && !pex && m + 1 >= 1 && m + 1 < NightLastFill)
                TryEnter(1, s, 0, 0, m, date);
        }

        // ---------- VORB signal (OpenVORB.cs without its own orders) ----------
        private void VorbBar(int mBot, int clockUnused, DateTime dateUnused)
        {
            DateTime localStamp = DateTime.SpecifyKind(Time[0], DateTimeKind.Unspecified);
            DateTime ct = TimeZoneInfo.ConvertTime(localStamp, barTimeZone, chicago);
            int minute = ct.Hour * 60 + ct.Minute;
            if (sessionEnd == DateTime.MinValue || Bars.IsFirstBarOfSession)
            {
                sessionIterator.GetNextSession(Time[0], true);
                sessionEnd = TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(sessionIterator.ActualSessionEnd, DateTimeKind.Unspecified), barTimeZone, chicago);
            }
            DateTime tradingDate = minute > 1020 ? ct.Date.AddDays(1) : ct.Date;
            if (tradingDate != vDate) StartCashDate(tradingDate);
            if (CurrentBar < 15) return;

            DateTime utc = TimeZoneInfo.ConvertTimeToUtc(localStamp, barTimeZone);
            if (utc.Hour == 23 && utc.Minute == 1 && utc.Date.AddDays(1) == vDate) { referenceOpen = Open[0]; hasReference = true; }

            if (minute < CashFirst || minute > CashLast)
            {
                if (minute > CashLast && minute <= 960 && !shortened && !blocked && lastCashMinute < CashLast) Block();
                return;
            }
            if (blocked) return;
            if (!hasReference && !shortened) { Block(); return; }
            if (minute != lastCashMinute + 1) { Block(minute > lastCashMinute + 1); return; }
            lastCashMinute = minute;
            if (minute <= SignalFirst) { cashVolume += Volume[0]; cashPriceVolume += (High[0] + Low[0] + Close[0]) / 3 * Volume[0]; }
            if (minute == CashFirst) cashOpen = Open[0];
            if (minute <= OpeningLast) { openingHigh = Math.Max(openingHigh, High[0]); openingLow = Math.Min(openingLow, Low[0]); }
            if (minute == OpeningLast)
            {
                openingClose = Close[0];
                openingFraction = (openingHigh - openingLow) / ((openingHigh + openingLow) / 2);
                quarterCloses.Enqueue(openingClose);
                highVolatility = history.Count == HistoryLength && openingFraction >= OpeningQuartile();
            }
            if (minute % 15 == 1) { quarterHigh = High[0]; quarterLow = Low[0]; }
            else { quarterHigh = Math.Max(quarterHigh, High[0]); quarterLow = Math.Min(quarterLow, Low[0]); }

            if (shortened && !BacktestChain) TelShortVorb(minute, mBot);
            if (pendingMinute == minute)
            {
                int side = pendingSide;
                if (pendingCandle && side * (Close[0] - Open[0]) > 0) side = -side;
                pendingMinute = -1;
                VorbEntry(side, mBot);
            }
            if (minute % 15 == 0 && minute >= SignalFirst && minute <= SignalLast && quarterCloses.Count != 0)
            {
                double momentum = Close[0] / quarterCloses.Peek() - 1;
                if (quarterCloses.Count == 2) quarterCloses.Dequeue();
                quarterCloses.Enqueue(Close[0]);
                if (!shortened && !consumed && history.Count == HistoryLength) EvaluateBreakout(minute, momentum, mBot);
            }
            if (minute == CashLast && hasReference && openingHigh > openingLow)
            {
                if (history.Count == HistoryLength) history.RemoveAt(0);
                history.Add(new CashSession { Reference = referenceOpen, Close = Close[0], OpeningFraction = openingFraction });
            }
        }

        private void StartCashDate(DateTime tradingDate)
        {
            vDate = tradingDate;
            shortened = sessionEnd.Date == vDate && sessionEnd.Hour * 60 + sessionEnd.Minute <= CashLast;
            blocked = false; consumed = false; hasReference = false; referenceOpen = 0;
            lastCashMinute = CashFirst - 1;
            openingHigh = double.NegativeInfinity; openingLow = double.PositiveInfinity; openingFraction = 0;
            highVolatility = false; pendingMinute = -1; cashVolume = 0; cashPriceVolume = 0;
            quarterCloses.Clear();
        }

        private double OpeningQuartile()
        {
            double[] sorted = new double[history.Count];
            for (int i = 0; i < history.Count; i++) sorted[i] = history[i].OpeningFraction;
            Array.Sort(sorted);
            double rank = (sorted.Length - 1) * 0.75;
            int low = (int)rank;
            return sorted[low] + (rank - low) * (sorted[low + 1] - sorted[low]);
        }

        private int BreakoutSide(int minute, double momentum, out int delay)
        {
            delay = 0;
            double width = openingHigh - openingLow;
            int side = Close[0] > openingHigh ? 1 : Close[0] < openingLow ? -1 : 0;
            if (side == 0 || width <= 0 || quarterHigh <= quarterLow) return 0;
            double fromAdverse = side > 0 ? Close[0] - quarterLow : quarterHigh - Close[0];
            if (5 * fromAdverse < 3 * (quarterHigh - quarterLow)) return 0;
            double penetration = side > 0 ? Close[0] - openingHigh : openingLow - Close[0];
            bool weak = 4 * penetration <= width;
            CashSession previous = history[history.Count - 1];
            bool trap = side * (previous.Close / previous.Reference - 1) >= 0.01 && side * (openingClose - cashOpen) <= 0;
            bool allowDelay = minute != SignalFirst || (cashVolume > 0 && side * (Close[0] / (cashPriceVolume / cashVolume) - 1) >= 0.002);
            if (trap && allowDelay) { delay = 2; return -side; }
            if (weak && side * momentum >= 0.0025 && allowDelay) delay = 1;
            return side;
        }

        private void EvaluateBreakout(int minute, double momentum, int mBot)
        {
            int side = BreakoutSide(minute, momentum, out int delay);
            if (side == 0) return;
            consumed = true;
            if (delay != 0) { pendingMinute = minute + delay; pendingSide = side; pendingCandle = delay == 1; }
            else VorbEntry(side, mBot);
        }

        private int AbsoluteOffsetTicks(double offset) { return (int)Math.Abs(Math.Floor(offset / TickSize + 0.5)); }

        private void VorbEntry(int side, int mBot)
        {
            double rawRisk = Math.Min(100, (openingHigh - openingLow) * 1.25);
            int stopTicks = AbsoluteOffsetTicks(-side * rawRisk);
            int targetTicks = AbsoluteOffsetTicks(side * rawRisk * (highVolatility ? 1.25 : 3));
            int fill = mBot + 1;
            if (fill >= OpenFirstFill && fill < OpenLastFill)
                TryEnter(2, side, stopTicks, targetTicks, mBot, vDate);
        }

        private void Block(bool gap = true)
        {
            blocked = true;
            pendingMinute = -1;
            if (gap) TelVorbGap();
        }

        // ---------- VBreak2 signal (OpenVBreak2.cs without its own orders) ----------
        private void VBreak2Bar(int mBot, int clockUnused, DateTime dateUnused)
        {
            DateTime ct = TimeZoneInfo.ConvertTime(DateTime.SpecifyKind(Time[0], DateTimeKind.Unspecified), barTimeZone, chicago);
            int clock = ct.Hour * 60 + ct.Minute;
            int elapsed = (clock - CmeOpen + 1440) % 1440;
            DateTime date = ct.Date.AddDays(clock > CmeOpen ? 1 : 0);
            if (date != vbDate)
            {
                if (vbValid && vbHigh > vbLow)
                {
                    priorRanges.Enqueue(vbHigh - vbLow);
                    while (priorRanges.Count > 1) priorRanges.Dequeue();
                }
                vbDate = date;
                vbValid = elapsed == 1;
                vbOpen = Open[0]; vbHigh = High[0]; vbLow = Low[0]; vbPV = 0; vbVol = 0;
                vbBucket = -1; vbBucketCount = 0; vbComplete = false;
                vbAtr = priorRanges.Count >= 1 ? LastRange() : 0;
            }
            vbHigh = Math.Max(vbHigh, High[0]);
            vbLow = Math.Min(vbLow, Low[0]);
            double close = Close[0];
            vbPV += (High[0] + Low[0] + close) / 3.0 * Volume[0];
            vbVol += Volume[0];
            double vwap = vbVol > 0 ? vbPV / vbVol : close;
            int bucket = (elapsed - 1) / VbBarMinutes;
            int previousBucket = vbBucket, previousCount = vbBucketCount;
            if (bucket != vbBucket) { vbBucket = bucket; vbBucketCount = 0; }
            vbBucketCount++;
            vbComplete = elapsed % VbBarMinutes == 0 && vbBucketCount == VbBarMinutes;
            if (bucket != previousBucket || elapsed % VbBarMinutes == 0)
                TelVbGaps(previousBucket, previousCount, elapsed);

            if (!vbValid || !vbComplete || vbAtr <= 0 || clock < VbWindowStart || clock > VbLastEntry || clock >= VbWindowEnd) return;
            if (pos != 0 || pen || pex) return;
            int side = 0;
            if (close - vbOpen > vbAtr * VbLongBarrier && close > vwap) side = 1;
            else if (vbOpen - close > vbAtr * VbShortBarrier && close < vwap) side = -1;
            if (side == 0) return;
            int fill = mBot + 1;
            if (fill >= MidFirstFill && fill < MidLastFill)
            {
                if (shortened && date == vDate) TelShortSignal(3, side, 0, date);
                else TryEnter(3, side, 0, 0, mBot, date);
            }
        }

        private double LastRange()
        {
            double last = 0;
            foreach (double r in priorRanges) last = r;
            return last;
        }

        // ---------- live startup and durable account record ----------
        private void PreparePaths()
        {
            string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastFunded50K_MFFU");
            StringBuilder safe = new StringBuilder();
            foreach (char ch in Account.Name) safe.Append(char.IsLetterOrDigit(ch) ? ch : '_');
            statePath = Path.Combine(dir, safe.ToString() + ".txt");
            manualPath = Path.ChangeExtension(statePath, ".manual");
            Directory.CreateDirectory(dir);
        }

        // The timer also samples while the dispatcher is busy. Queue its timestamped
        // transitions for the strategy thread. Removal never restores order authority.
        private bool CheckManualSwitch(bool worker = false)
        {
            // Serialize probes without blocking disconnect or termination on filesystem I/O.
            lock (manualLock)
            {
                if (terminating) return true;
                try
                {
                    bool present = ExistsChecked(manualPath);
                    lock (holdLock)
                    {
                        if (terminating) return true;
                        if (present != manualPresent)
                        {
                            manualPresent = present;
                            TelQueueSafety("MANUAL_SWITCH", present ? "ON" : "OFF");
                            if (present)
                            {
                                manualHold = true;
                                LatchFromWorker("manual recovery, all authored order actions disabled until restart");
                            }
                            faultLog.Enqueue("MANUAL " + (present ? "ON" : "OFF") + " UTC " + DateTime.UtcNow.ToString("O", Inv) +
                                " " + manualPath + ", run=" + runId + ", HOLD, no authored orders until reconciliation and restart");
                        }
                    }
                }
                catch (Exception e)
                {
                    lock (holdLock)
                    {
                        manualHold = true;
                        LatchFromWorker("manual switch unavailable, all authored order actions disabled until restart: " + e.Message);
                    }
                }
            }
            if (!worker && manualHold) FlushHold();
            return manualHold;
        }

        // The operator must hold this same exclusive sibling file while creating .manual.
        // Each live call (and only the final clean replacement) holds it through completion.
        private FileStream OrderGate()
        {
            if (manualHold || terminating) return null;
            FileStream gate = null;
            try
            {
                gate = new FileStream(manualPath + ".gate", FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
                if (!CheckManualSwitch()) return gate;
            }
            catch (Exception e)
            {
                lock (holdLock) manualHold = true;
                Hold("manual gate unavailable, all authored order actions disabled until restart: " + e.Message);
            }
            if (gate != null) gate.Dispose();
            return null;
        }

        private static int livePathPrepared;

        // Compile this strategy's own methods once per process, before any live state opens. Otherwise the first
        // entry and the first exit pay for it. Nothing is invoked here, so no order, file or account state can
        // change. A failure is ignored and leaves the usual compilation on first use.
        private void PrepareLivePath()
        {
            if (BacktestChain || System.Threading.Interlocked.Exchange(ref livePathPrepared, 1) != 0) return;
            try
            {
                long from = Stopwatch.GetTimestamp();
                // Sets of doubles are framework code, but every value type gets its own compiled copy.
                int methods = PrepareMethods(typeof(FastFunded50K_MFFU)) + PrepareMethods(typeof(HashSet<double>));
                Print(string.Format(Inv, "FastFunded50K_MFFU live path prepared, methods={0}, ms={1:F0}", methods,
                    ElapsedMs(from, Stopwatch.GetTimestamp())));
            }
            catch (Exception) { }
        }

        private static int PrepareMethods(System.Type type)
        {
            if (type.ContainsGenericParameters) return 0;
            int count = 0;
            var arguments = Array.ConvertAll(type.GetGenericArguments(), a => a.TypeHandle);
            foreach (var member in type.GetMembers(System.Reflection.BindingFlags.DeclaredOnly |
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Static |
                System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic))
            {
                // Closures and evidence records are nested types.
                if (member is System.Type nested) { count += PrepareMethods(nested); continue; }
                if (!(member is System.Reflection.MethodBase method) || method.IsAbstract ||
                    method.ContainsGenericParameters || method.Name == ".cctor") continue;
                try
                {
                    System.Runtime.CompilerServices.RuntimeHelpers.PrepareMethod(method.MethodHandle, arguments);
                    ++count;
                }
                catch (Exception) { }
            }
            return count;
        }

        private void StartLive()
        {
            try { StartLiveCore(); }
            finally { FlushHold(); }
        }

        private void StartLiveCore()
        {
            PrepareLivePath();
            telReady = telSessionLogged = false;
            connectionCheck = ConnectionCheck.Waiting;
            terminating = false;
            liveStarted = true;
            validated = false;
            if (Account == null || string.IsNullOrWhiteSpace(Account.Name) || Account.Name.IndexOfAny(new[] { '=', '\r', '\n' }) >= 0)
            {
                Hold("missing or invalid account identity");
                return;
            }
            if (System.Text.RegularExpressions.Regex.IsMatch(Account.Name, @"\A[0-9]+\z"))
            {
                Hold("plain numeric account refused");
                return;
            }
            liveAccount = Account;
            liveConnection = Account.Connection;
            runId = Guid.NewGuid().ToString("N");
            // Reject static errors before a first enable can leave evidence of prior use.
            Validate();
            ConfigureDrills();
            if (held) return;
            PreparePaths();
            try
            {
                string lockPath = Path.ChangeExtension(statePath, ".lock");
                // Check before this run creates a lock, writes a log line or starts the heartbeat.
                bool existingLock = ExistsChecked(lockPath);
                string logPath = Path.ChangeExtension(statePath, ".log");
                priorUse = existingLock || ExistsChecked(logPath) || ExistsChecked(statePath + ".heartbeat");
                if (!priorUse && !ExistsChecked(statePath) && ExistsChecked(manualPath))
                {
                    manualHold = true;
                    Hold("fresh manual startup refused, no watchdog or account record, reconcile before first enable");
                    return;
                }
                instanceLock = new FileStream(lockPath, existingLock ? FileMode.Open : FileMode.CreateNew,
                    FileAccess.ReadWrite, FileShare.None);
                liveLogPath = logPath;
            }
            catch (Exception e) { Hold("account lock unavailable: " + e.Message); return; }

            if (drills.Count != 0)
                Note("Simulation drills enabled on " + DrillAccount + " at " + DrillTimes + " Chicago, DrillOnly=" + DrillOnly);
            floorRel = -TrailingDrawdown;
            startBalance = AccountStartBalance;
            lastEodDate = DateTime.MinValue;
            status = "";
            accounts = 1;
            LogSettings();
            stateOk = LoadState();
            bool connected = Connected();
            var read = new EvidenceRead();
            bool flat = AccountFlat(read);
            Note("FastFunded50K_MFFU v3, module " +
                typeof(FastFunded50K_MFFU).Module.ModuleVersionId +
                ", Calculate=" + Calculate);
            Note(string.Format(Inv, "MFFU Tier-1 news: {0} distinct CT releases, pad {1} minutes, valid through {2:yyyy-MM-dd}",
                tier1Events.Count, NewsBlackoutPadMinutes, newsValidThrough));
            Note("startup " + Account.Name + " " + Instrument.FullName + ", run=" + runId +
                ", stateOk=" + stateOk + ", orders and prices connected=" + connected +
                ", flat=" + flat + ", recovery required=" + recoveryRequired + " " + pendingSignal +
                (recoveryRequired ? " " + pendingTradingDate.ToString("yyyy-MM-dd", Inv) : ""));
            TelStart();
            FlushHold();
            if (recoveryRequired)
            {
                // Format 9 has no entry time, slot or order authority. Reconstruct
                // only an upper bound for the operator. Never adopt a prior trade.
                DateTime entryClock = ChicagoNow();
                liveExitDeadline = SlotTime(pendingTradingDate, SafetyFlat);
                liveExitDeadline = NextPreNewsFlattenDeadline(entryClock, liveExitDeadline);
                if (entryClock < liveExitDeadline && Tier1Window(entryClock, false, out _))
                    liveExitDeadline = entryClock;
                Hold("previous trade requires reconciliation: " + pendingSignal);
                Note("Check exposure and working orders immediately. Latest safety/news deadline CT " +
                    liveExitDeadline.ToString("s", Inv) + ", no prior orders adopted");
            }
            if (!connected) Hold("startup requires connected order and price services");
            if ((!flat || !ExposureAgrees(read: read)) && !read.Contended)
                Hold("existing account exposure or unresolved order, nothing cancelled or closed");
            FlushHold();
            CheckManualSwitch();
            if (terminating || (!manualHold && (!stateOk || held))) return;
            if (!manualHold && !IdleHistory(true, !authorizedOnly, out bool contended))
            {
                if (!contended) Hold("unexplained account history");
                else FlushHold();
                return;
            }
            idleExpected = startBalance + confirmedProfit;
            cashAccount = Account;
            cashAccount.AccountItemUpdate += CashUpdate;
            if (manualHold) Note("manual startup, observing only, no prior orders adopted");
            else
            {
                alive = status == "";
                validated = true;
                Reconcile(botDate);
                Note(string.Format(Inv, "live on {0}, start {1:F2}, yardstick {2:F2}, active contract {3}, mode {4}, status {5}",
                    Instrument.FullName, startBalance, yardstick, ActiveContract(botDate),
                    Funded ? "funded " + FundedVersion.ToString(Inv) : "evaluation", LiveStatus()));
                if (held || terminating) return;
            }
            run = new WatchRun();
            watchTimer = new System.Threading.Timer(WatchTick, run, 5000, 5000);
            Note("watchdog started, heartbeat " + statePath + ".heartbeat, run=" + runId);
        }

        private bool ValidateMffu(DateTime tradingDate, DateTime now)
        {
            if (MaxMicros > 30) Hold("MFFU Rapid EOD 50K allows at most 30 micros");
            if (MaxMicros < 1) Hold("MaxMicros must be positive");
            if (!EnforceTier1NewsBlackout) Hold("MFFU Rapid Sim-Funded requires EnforceTier1NewsBlackout=true");
            if (NewsBlackoutPadMinutes < 3 || NewsBlackoutPadMinutes > 30)
                Hold("MFFU NewsBlackoutPadMinutes must be between 3 and 30");
            DateTime currentDate = TradingDateAt(now);
            return NewsCalendarCurrent(currentDate > tradingDate ? currentDate : tradingDate) && !held;
        }

        private void Validate()
        {
            LoadTier1Calendar();
            if (!ValidateMffu(botDate, ChicagoNow())) return;
            if (Calculate != Calculate.OnBarClose || StartBehavior != StartBehavior.WaitUntilFlat ||
                RealtimeErrorHandling != RealtimeErrorHandling.StopCancelClose || TimeInForce != TimeInForce.Gtc ||
                BarsPeriod.MarketDataType != MarketDataType.Last || BarsArray.Length < 2 ||
                BarsArray[1].BarsPeriod.MarketDataType != MarketDataType.Last)
                Hold("requires OnBarClose, Last data, WaitUntilFlat, GTC and StopCancelClose");
            if (!IsExitOnSessionCloseStrategy || ExitOnSessionCloseSeconds <= 0 || ExitOnSessionCloseSeconds >= 60)
                Hold("requires platform session close 1 to 59 seconds before session end");
            if (!Finite(VerifiedRoundTurn) || (VerifiedRoundTurn < 0 && VerifiedRoundTurn != -1))
                Hold("invalid verified round turn");
            if (CashOnlyEntryPerMicro != -1 &&
                (!Finite(CashOnlyEntryPerMicro) || CashOnlyEntryPerMicro < 0 ||
                 !(VerifiedRoundTurn > 0) || CashOnlyEntryPerMicro > VerifiedRoundTurn ||
                 (string.IsNullOrEmpty(DrillTimes) ? DrillOnly : !DrillOnly || MaxMicros != 1 || Funded)))
                Hold("invalid cash-only calibration");
            if (!Finite(TickSize) || Math.Abs(TickSize - 0.25) > 1e-9) Hold("the tick size is not 0.25");
            if (!Finite(AccountStartBalance) || AccountStartBalance < 0 || !Finite(FloorOverride) || FloorOverride < 0 ||
                !Finite(TrailingDrawdown) || TrailingDrawdown <= 0 || !Finite(FloorLock) || FloorLock < 0 ||
                !Finite(CostPerMicro) || CostPerMicro < 0 || !Finite(ProfitTarget) ||
                !Finite(DeadRoom) || !Finite(AbandonBelowRoom)) Hold("invalid account parameters");
            if (FloorOverride > 0 && AccountStartBalance > 0 && !ValidFloor(FloorOverride - AccountStartBalance))
                Hold("invalid floor override");
            string th = Bars.TradingHours != null ? Bars.TradingHours.Name : "";
            string th1 = BarsArray.Length > 1 && BarsArray[1].TradingHours != null ? BarsArray[1].TradingHours.Name : "";
            if (string.IsNullOrEmpty(th) || th.IndexOf("US Index Futures ETH", StringComparison.OrdinalIgnoreCase) < 0 || th1 != th)
                Hold("requires matching CME US Index Futures ETH templates");
            if (StopTargetHandling != StopTargetHandling.PerEntryExecution || SetOrderQuantity != SetOrderQuantity.Strategy)
                Hold("requires per-entry execution stops and strategy quantities");
        }

        private void LogSettings()
        {
            Note("session close enabled=" + IsExitOnSessionCloseStrategy + ", seconds=" + ExitOnSessionCloseSeconds +
                ", tick=" + TickSize + ", point value=" + Instrument.MasterInstrument.PointValue +
                ", fees per micro=" + (VerifiedRoundTurn < 0 ? "unknown, first fill requires reconciliation" : VerifiedRoundTurn.ToString("R", Inv)));
            Note("trading hours " + Bars.TradingHours.Name + " / " + BarsArray[1].TradingHours.Name + ", cash sessions " + history.Count + ", ranges " + cashRanges.Count +
                ", MaxMicros " + MaxMicros + ", quantity " + SetOrderQuantity + ", brackets " + StopTargetHandling);
            if (history.Count < HistoryLength) Note("warning: VORB needs 120 full cash sessions");
            if (!(yardstick > 0)) Note("warning: no sizing until 10 cash ranges are loaded");
        }

        private DateTime LatestTradingDate()
        {
            return TradingDateAt(ChicagoNow());
        }

        private static DateTime TradingDateAt(DateTime now)
        {
            return now.Hour >= 17 ? now.Date.AddDays(1) : now.Date;
        }

        private static bool ExistsChecked(string path)
        {
            try { File.GetAttributes(path); return true; }
            catch (FileNotFoundException) { return false; }
        }

        private bool ValidFloor(double floor)
        {
            return Finite(floor) && floor >= -TrailingDrawdown - 1e-6 && floor <= FloorLock + 1e-6;
        }

        private static double StateNumber(string text)
        {
            double value = double.Parse(text, NumberStyles.AllowLeadingSign | NumberStyles.AllowDecimalPoint | NumberStyles.AllowExponent, Inv);
            if (!Finite(value)) throw new FormatException("nonfinite balance");
            return value;
        }

        private DateTime StateDate(string text)
        {
            DateTime date = DateTime.ParseExact(text, "yyyy-MM-dd", Inv);
            if (date.Year < 2019 || date > LatestTradingDate()) throw new FormatException("invalid trading date " + text);
            return date;
        }

        private bool LoadState()
        {
            lastInstalledCleanRecord = null;
            try
            {
                string[] lines;
                try { lines = File.ReadAllLines(statePath); }
                catch (FileNotFoundException)
                {
                    if (!priorUse) return true;
                    Hold("missing state with prior lock, log or heartbeat, reconcile account history");
                    return false;
                }
                stateExists = true;
                var d = new Dictionary<string, string>(StringComparer.Ordinal);
                foreach (string line in lines)
                {
                    int i = line.IndexOf('=');
                    if (i <= 0 || i != line.LastIndexOf('=')) throw new FormatException("malformed state line");
                    string key = line.Substring(0, i);
                    if (d.ContainsKey(key)) throw new FormatException("duplicate key " + key);
                    d.Add(key, line.Substring(i + 1));
                }
                if (!d.ContainsKey("format"))
                {
                    Hold("legacy state, preserve file and reconcile account history before migration");
                    return false;
                }
                bool v8 = d["format"] == "8";
                if ((!v8 && d["format"] != "9") || d.Count != 17 || d["account"] != Account.Name)
                    throw new FormatException("state format, keys or account identity");
                int savedPreset;
                if (d["mode"] != (Funded ? "funded" : "evaluation") ||
                    !int.TryParse(d["FundedVersion"], NumberStyles.Integer, Inv, out savedPreset) ||
                    (Funded && savedPreset != FundedVersion))
                    throw new FormatException("saved account mode or funded preset differs");
                double savedStart = StateNumber(d["start"]);
                if (savedStart <= 0 || (AccountStartBalance > 0 && Math.Abs(savedStart - AccountStartBalance) > 0.005))
                    throw new FormatException("saved baseline differs from AccountStartBalance or is invalid");
                startBalance = savedStart;
                floorRel = StateNumber(d["floor"]);
                if (!ValidFloor(floorRel)) throw new FormatException("impossible floor");
                lastEodDate = StateDate(d["lastEod"]);
                confirmedProfit = StateNumber(d["confirmedProfit"]);
                xi = StateNumber(d["modelProfit"]);
                modelDate = StateDate(d["modelDate"]);
                dayPnl = StateNumber(d["dayPnl"]);
                dayPnlDate = StateDate(d["dayPnlDate"]);
                if (StateDate(d["confirmedDate"]) != lastEodDate || modelDate != lastEodDate || dayPnlDate != lastEodDate ||
                    !ValidCash(startBalance + confirmedProfit)) throw new FormatException("inconsistent dated balances");
                status = d["status"];
                recoveryRequired = d["recoveryRequired"] == "1";
                if (recoveryRequired)
                {
                    if (status != (v8 ? "" : "RECOVERY")) throw new FormatException("invalid recovery status");
                    status = "";
                }
                if (status != "" && status != "FAILED" && !(Funded && status == "STUCK") &&
                    !(!Funded && (status == "PASSED" || status == "REPLACE"))) throw new FormatException("invalid status");
                pendingSignal = d["pendingSignal"];
                if (recoveryRequired)
                {
                    pendingTradingDate = StateDate(d["pendingDate"]);
                    if (pendingTradingDate != lastEodDate || string.IsNullOrWhiteSpace(pendingSignal))
                        throw new FormatException("incomplete pending trade");
                    if (v8)
                    {
                        // Fence a valid legacy pending record for old readers, keeping its exact bytes as backup.
                        string backup = statePath + "." + Guid.NewGuid().ToString("N") + ".v8";
                        for (int i = 0; i < lines.Length; i++)
                        {
                            if (lines[i] == "format=8") lines[i] = "format=9";
                            if (lines[i] == "status=") lines[i] = "status=RECOVERY";
                        }
                        InstallState(string.Join("\n", lines) + "\n", backup);
                        Note("outstanding v8 record fenced for rollback, original retained at " + backup);
                    }
                }
                else if (d["recoveryRequired"] != "0" || pendingSignal != "" || d["pendingDate"] != "")
                    throw new FormatException("inconsistent recovery marker");
                return true;
            }
            catch (Exception e) { Hold("state file left untouched: " + e.Message); return false; }
        }

        // The clean record this run last made durable, with the file's length and write time straight afterwards.
        // Null after a load, a marker, a settlement, a failure or lost ownership, so the next save writes in full.
        private string lastInstalledCleanRecord;
        private long lastInstalledLength, lastInstalledWriteTicks;

        private void RetainCleanRecord(string record)
        {
            try
            {
                var file = new FileInfo(statePath);
                lastInstalledLength = file.Length;
                lastInstalledWriteTicks = file.LastWriteTimeUtc.Ticks;
                lastInstalledCleanRecord = record;
            }
            catch (Exception) { lastInstalledCleanRecord = null; }
        }

        // The attributes catch an edit, a deletion or a replacement. The text catches one that kept both of them.
        private bool CleanRecordIntact()
        {
            try
            {
                var file = new FileInfo(statePath);
                return file.Exists && file.Length == lastInstalledLength &&
                    file.LastWriteTimeUtc.Ticks == lastInstalledWriteTicks &&
                    string.Equals(File.ReadAllText(statePath), lastInstalledCleanRecord, StringComparison.Ordinal);
            }
            catch (Exception) { return false; }
        }

        private bool SaveState(long? finalSequence = null, double finalProfit = 0, string finalStatus = null)
        {
            if (!stateOk || instanceLock == null || terminating) return false;
            try
            {
                if (!ValidCash(startBalance) || !ValidFloor(floorRel) || !Finite(xi) || !Finite(confirmedProfit) ||
                    !Finite(dayPnl) || lastEodDate == DateTime.MinValue || modelDate != lastEodDate || dayPnlDate != lastEodDate)
                    throw new InvalidOperationException("invalid dated account balances");
                bool marked = recoveryRequired && !finalSequence.HasValue;
                bool clean = !marked && !finalSequence.HasValue && !authorizedOnly;
                string record = string.Format(Inv,
                    "format=9\naccount={0}\nmode={1}\nFundedVersion={2}\nstart={3:R}\nfloor={4:R}\nstatus={5}\nlastEod={6:yyyy-MM-dd}\n" +
                    "confirmedProfit={7:R}\nconfirmedDate={6:yyyy-MM-dd}\nmodelProfit={8:R}\nmodelDate={9:yyyy-MM-dd}\n" +
                    "dayPnl={10:R}\ndayPnlDate={11:yyyy-MM-dd}\nrecoveryRequired={12}\npendingSignal={13}\npendingDate={14}\n",
                    Account.Name, Funded ? "funded" : "evaluation", FundedVersion, startBalance, floorRel,
                    marked ? "RECOVERY" : finalStatus ?? status, lastEodDate,
                    finalSequence.HasValue ? finalProfit : confirmedProfit, xi, modelDate, dayPnl, dayPnlDate, marked ? 1 : 0,
                    marked ? pendingSignal : "", marked ? pendingTradingDate.ToString("yyyy-MM-dd", Inv) : "");
                // An ordinary clean record that is already durable has its checks repeated, not its disk transaction.
                // Markers, settlements, drills and any changed record or file take the full replacement.
                if (clean && stateExists && lastInstalledCleanRecord != null &&
                    string.Equals(record, lastInstalledCleanRecord, StringComparison.Ordinal) &&
                    CommitClean(null, null)) return true;
                lastInstalledCleanRecord = null;
                InstallState(record, null, finalSequence);
                if (clean) RetainCleanRecord(record);
                return true;
            }
            catch (Exception e)
            {
                lastInstalledCleanRecord = null;
                stateOk = false;
                // A nested evidence read may already have queued this exact fault.
                if (e is InvalidOperationException && e.Message == "account evidence lock contention")
                    Hold("account evidence lock contention");
                else Hold("state write failed: " + e.Message);
                return false;
            }
        }

        private void InstallState(string record, string backup, long? finalSequence = null)
        {
            string tmp = statePath + "." + Guid.NewGuid().ToString("N") + ".tmp";
            try
            {
                byte[] bytes = Encoding.UTF8.GetBytes(record);
                using (var file = new FileStream(tmp, FileMode.CreateNew, FileAccess.Write, FileShare.None))
                {
                    file.Write(bytes, 0, bytes.Length);
                    file.Flush(true);
                }
                // Flushing can stall. Revalidate before replacing an outstanding marker.
                if (finalSequence.HasValue)
                {
                    using (var gate = OrderGate())
                    {
                        if (gate == null) throw new InvalidOperationException("manual recovery before final commit");
                        var read = new EvidenceRead();
                        CheckCommissions(read: read);
                        bool inspect, accounted;
                        double current = ReadCash();
                        if (!ValidCash(current) || Math.Abs(current - expectedNetCash) > 0.005 ||
                            !ClosingReady(0, out inspect, out accounted, read: read) || !ExposureAgrees(read: read) ||
                            !AccountFlat(read) || !CanCommit())
                            throw new InvalidOperationException(read.Contended
                                ? "account evidence lock contention" : "recovery or cash changed during final commit");
                        if (pType == 4 && !Connected())
                            throw new InvalidOperationException(
                                "drill changed on final fee read");
                        CheckCommissions(read: read);
                        if (pType == 4)
                        {
                            current = ReadCash();

                            if (!ValidCash(current) ||
                                Math.Abs(current - expectedNetCash) > 0.005 ||
                                !InspectClosing(0, out inspect, out accounted,
                                    false, false) ||
                                !ExposureAgrees() || !AccountFlat() || !CommitReady())
                                throw new InvalidOperationException(
                                    "drill changed on final fee read");
                            if (VerifiedRoundTurn >= 0 && priorExec.Count != 0)
                            {
                                if (!Connected() || !ExecutionsAgree())
                                    throw new InvalidOperationException(
                                        "drill changed on final fee read");
                                CheckCommissions();
                                current = ReadCash();

                                if (!ValidCash(current) ||
                                    Math.Abs(current - expectedNetCash) > 0.005 ||
                                    !InspectClosing(0, out inspect,
                                        out accounted, false, false) ||
                                    !ExposureAgrees() || !AccountFlat() ||
                                    !CommitReady())
                                    throw new InvalidOperationException(
                                        "drill changed on final fee read");
                            }
                        }
                        else if (!ReadFinalEvidence(read))
                            throw new InvalidOperationException(read.Contended
                                ? "account evidence lock contention" : "incomplete account evidence");

                        // No NT queries inside the worker locks. Publish either the worker event
                        // or the durable replacement first, with no unlocked check/replace gap.
                        if (!TryRead(holdLock, authorizedOnly ? -1 : 0))
                            throw new InvalidOperationException("account evidence lock contention");
                        try
                        {
                            if (!TryRead(cashLock, authorizedOnly ? -1 : 0))
                                throw new InvalidOperationException("account evidence lock contention");
                            try
                            {
                                if (cashSequence != finalSequence.Value || !stateExists || !CashPathAgrees() || !CommitReady())
                                    throw new InvalidOperationException("recovery changed during final commit");
                                File.Replace(tmp, statePath, backup);
                                idleExpected = expectedNetCash;
                            }
                            finally { System.Threading.Monitor.Exit(cashLock); }
                        }
                        finally { System.Threading.Monitor.Exit(holdLock); }
                    }
                    return;
                }
                if (!authorizedOnly && !recoveryRequired)
                {
                    CommitClean(tmp, backup);
                    return;
                }
                InstallRecord(tmp, backup);
            }
            finally
            {
                try { if (File.Exists(tmp)) File.Delete(tmp); } catch (Exception) { }
            }
        }

        // Every check of a clean replacement, ending inside both worker locks. Without a replacement the installed
        // record stays, provided the file still holds it. False means that it does not and must be written again.
        private bool CommitClean(string tmp, string backup)
        {
            double expected = startBalance + confirmedProfit;
            var read = new EvidenceRead();
            if (!IdleHistory(false, true, out bool idleContended) || !Connected() ||
                !AccountFlat(read) || !ExposureAgrees(true, read) || !CashAt(expected) ||
                !IdleHistory(false, true, out idleContended) || !Connected() || !ExposureAgrees(true, read) ||
                !WorkerClear(read: read) || !CashAt(expected) || !IdleHistory(false, true, out idleContended) ||
                !Connected() || !ExposureAgrees(true, read) || held)
                throw new InvalidOperationException(idleContended || read.Contended
                    ? "account evidence lock contention" : "incomplete account evidence");
            if (!TryRead(holdLock, 0))
                throw new InvalidOperationException("account evidence lock contention");
            try
            {
                if (!TryRead(cashLock, 0))
                    throw new InvalidOperationException("account evidence lock contention");
                try
                {
                    if (!IdleCashMatches(expected) || held || !WorkerClear())
                        throw new InvalidOperationException("incomplete account evidence");
                    if (tmp == null) return CleanRecordIntact();
                    InstallRecord(tmp, backup);
                    return true;
                }
                finally { System.Threading.Monitor.Exit(cashLock); }
            }
            finally { System.Threading.Monitor.Exit(holdLock); }
        }

        private void InstallRecord(string tmp, string backup)
        {
            if (stateExists) File.Replace(tmp, statePath, backup);
            else File.Move(tmp, statePath);
            stateExists = true;
        }

        private void ObserveDrillCash(double value)
        {
            if (!ValidCash(value)) return;

            if (Math.Abs(value - preCash) > 0.005)
                drillMoneySeen = true;

            double maxDebit = CashOnly
                ? CashOnlyEntryPerMicro : VerifiedRoundTurn;
            if (pType == 4 && VerifiedRoundTurn < 0)
                maxDebit = 1.88;

            if (value > preCash + 0.005 ||
                (ValidCash(lastDrillMove) &&
                 Math.Abs(value - lastDrillMove) > 0.005) ||
                ((CashOnly || maxDebit > 0) &&
                 value < preCash - maxDebit - 0.005))
                closeHint = true;

            if (Math.Abs(value - preCash) > 0.005)
                lastDrillMove = value;
        }

        private void DrillCache(double value)
        {
            if (pType != 4 || !ValidCash(value)) return;

            lock (cashLock)
            {
                drillCacheMoved |= Math.Abs(value - preCash) > 0.005;
                if (drillCacheMoved) ObserveDrillCash(value);
            }
        }

        private bool DrillCashVeto()
        {
            if (pType != 4) return false;

            double cached;
            try { cached = ReadCash(); }
            catch (Exception e)
            {
                Hold("drill cash unavailable, verify exposure: " +
                     e.Message);
                return true;
            }

            DrillCache(cached);

            if (!ValidCash(cached) || drillInvalidEvent)
            {
                Hold("drill cash unavailable, verify exposure");
                return true;
            }

            return closeHint;
        }

        // Only the account event advances this sequence. A cached Account.Get alone cannot release a trade.
        private void CashUpdate(object sender, AccountItemEventArgs e)
        {
            System.Threading.Interlocked.Increment(ref publishing);
            try { CashUpdateCore(sender, e); }
            finally { System.Threading.Interlocked.Decrement(ref publishing); }
        }

        private void CashUpdateCore(object sender, AccountItemEventArgs e)
        {
            if (terminating || !liveStarted || e == null || e.AccountItem != AccountItem.CashValue ||
                e.Currency != Currency.UsDollar) return;
            double value = e.Value;
            lock (cashLock)
            {
                if (terminating || !liveStarted) return;
                if (ValidCash(idleExpected) &&
                    (!ValidCash(value) ||
                     Math.Abs(value - idleExpected) > 0.005))
                    idleDisputed = true;
                drillInvalidEvent = (!authorizedOnly && drillInvalidEvent) || !ValidCash(value);
                if (authorizedOnly) ObserveDrillCash(value);
                else if (entryActive)
                {
                    RecordCash(value);
                    ObserveOrdinaryCash(value);
                }
                if (cashMovedSequence > preSequence && ValidCash(eventCash) && Math.Abs(eventCash - preCash) > 0.005 &&
                    ValidCash(value) && Math.Abs(value - preCash) <= 0.005)
                    cashReturnSequence = cashSequence + 1;
                eventCash = value;
                ++cashSequence;
                if (!ValidCash(value)) invalidCashSequence = cashSequence;
                else if (Math.Abs(value - preCash) > 0.005) cashMovedSequence = cashSequence;
                if (disconnected && reconnectGeneration != 0 && ValidCash(value))
                {
                    if (!ValidCash(reconnectCash)) reconnectCash = value;
                    else if (Math.Abs(value - reconnectCash) > 0.005) changedCash = true;
                }
                cashLog.Enqueue(string.Format(Inv, "USD CashValue #{0} {1:R} UTC {2:O}", cashSequence, eventCash, DateTime.UtcNow));
            }
        }

        private void FlushCashLog()
        {
            string[] items;
            lock (cashLock)
            {
                if (cashLog.Count == 0) return;
                items = cashLog.ToArray();
                cashLog.Clear();
            }
            foreach (string line in items) Note(line);
        }

        private static bool Finite(double value)
        {
            return !double.IsNaN(value) && !double.IsInfinity(value);
        }

        private static bool ValidCash(double cash)
        {
            return Finite(cash) && cash > 0;
        }

        private bool IdleCashMatches(double value, EvidenceRead read = null)
        {
            if (!TryRead(cashLock, authorizedOnly ? -1 : 0)) return EvidenceBusy(read);
            try
            {
                return !idleDisputed && ValidCash(value) &&
                    Math.Abs(value - startBalance - confirmedProfit) <= 0.005 &&
                    (cashSequence == 0 || (ValidCash(eventCash) &&
                     Math.Abs(eventCash - value) <= 0.005));
            }
            finally { System.Threading.Monitor.Exit(cashLock); }
        }

        private double ReadCash()
        {
            return Account.Get(AccountItem.CashValue, Currency.UsDollar);
        }

        private bool CashOnly
        {
            get { return CashOnlyEntryPerMicro >= 0; }
        }

        private bool FeesAgree()
        {
            return !earlyFee &&
                Finite(reportedFees) &&
                (CashOnly
                    ? reportedFees == 0
                    : Math.Abs(reportedFees -
                        filledQty * VerifiedRoundTurn) <= 0.005);
        }

        private void BookTrade()
        {
            tradeBooked = awaitingCash = true;
            calibrationFlatNoted = false;
            cashAge.Restart();
            double gross = pSide * (exitValue - entryValue) * Instrument.MasterInstrument.PointValue;
            double cost = filledQty * CostPerMicro;
            expectedNetCash = filledQty == 0 ? preCash : VerifiedRoundTurn < 0 ? double.NaN :
                preCash + gross - filledQty * VerifiedRoundTurn;
            Note(string.Format(Inv, "cash expected {0:F2} from {1:F2}, gross {2:F2}, modeled net {3:F2}, execution fees {4:R}, execution sequence {5}",
                expectedNetCash, preCash, gross, gross - cost, reportedFees, executionSequence));
            if (filledQty == 0) return;
            TelTrade(gross, cost);
            if (pType != 4)
            {
                foreach (var close in executionOrder)
                {
                    if (close.Close == null) continue;
                    int balance = 0;
                    foreach (var f in executionOrder)
                        if (f.Time <= close.Time)
                            balance += f.Close == null ? f.Quantity : -f.Quantity;
                    if (balance < 0) Dispute();
                }
            }
            if (pType == 4 && drillCloseTime < drillEntryTime)
            {
                drillTimeConflict = true;
                Hold("closing execution predates entry");
            }
            // Even an exact match can be a delayed entry-side posting. Refuse ambiguous losses.
            double change = expectedNetCash - preCash;
            double possibleEntry = CashOnly ? filledQty * CashOnlyEntryPerMicro : entryFees;
            ambiguousCash = change < -0.005 && change >= -possibleEntry - 0.005;
            if (!Finite(expectedNetCash)) Hold("commission unverified, reconcile calibration trade and cash manually");
            else if (!FeesAgree())
                Hold("execution commissions differ from verified fees, reconcile manually");
            else if (ambiguousCash) Hold("expected cash overlaps possible entry commission, reconcile manually");
            else if (Math.Abs(change) <= 0.005)
                Note("zero-net round trip, require observed cash movement and a post-execution return to baseline");

            // Use execution dates even if the final entry cancellation arrives on another trading day.
            var totals = new SortedDictionary<DateTime, double>();
            foreach (ClosingFill f in realized)
            {
                double subtotal;
                totals.TryGetValue(f.Date, out subtotal);
                totals[f.Date] = subtotal + f.Qty * (pSide * (f.Price - epx) * Instrument.MasterInstrument.PointValue - CostPerMicro);
            }
            foreach (KeyValuePair<DateTime, double> item in totals)
                Note(string.Format(Inv, "realized model {0:yyyy-MM-dd} {1:F2}", item.Key, item.Value));
            if (entryDateConflict || totals.Count != 1 || realized[0].Date != pendingTradingDate || realized[0].Date > LatestTradingDate())
            {
                LoseOwnership("trade crosses unresolved daily cash boundaries, reconcile daily balances");
                return;
            }
            dayPnl += gross - cost;
            xi += gross - cost;
            Note(string.Format(Inv, "closed {0} {1} micros, {2} -> {3} ({4}), model {5:F2}, daily {6:F2} on {7:yyyy-MM-dd}",
                pSide > 0 ? "long" : "short", filledQty, epx, exitValue / exitQty, lastExitName, xi, dayPnl, dayPnlDate));
        }

        private void CommissionChanged(string id)
        {
            lock (holdLock) feeConflict = true;
            Hold("execution commission changed for " + id + ", reconcile fees and final cash manually");
        }

        // The execution can be amended in place, or replaced in the account collection
        // without another strategy callback. Never rewrite the first fee or replay a fill.
        private void CheckCommissions(bool immediate = false, EvidenceRead read = null)
        {
            if (feeConflict || seenExecutions.Count == 0) return;
            foreach (var pair in seenExecutions)
                if (!pair.Value.Commission.Equals(pair.Value.Execution.Commission))
                {
                    CommissionChanged(pair.Key);
                    return;
                }
            string conflict = null;
            var rows = Account.Executions;
            if (!TryRead(rows, immediate || !authorizedOnly ? 0 : -1))
            {
                if (authorizedOnly) Hold("execution review busy");
                else
                {
                    EvidenceBusy(read);
                    FlushHold();
                }
                return;
            }
            try
            {
                foreach (Execution e in rows)
                {
                    ExecutionStamp stamp;
                    if (!string.IsNullOrEmpty(e.ExecutionId) && seenExecutions.TryGetValue(e.ExecutionId, out stamp) &&
                        !stamp.Commission.Equals(e.Commission))
                    {
                        conflict = e.ExecutionId;
                        break;
                    }
                }
            }
            finally { System.Threading.Monitor.Exit(rows); }
            if (conflict != null) CommissionChanged(conflict);
        }

        private bool CanCommit()
        {
            return Connected() && CommitReady();
        }

        private bool CommitReady()
        {
            if (pType != 4 && (!OrdinaryAuthority() || accountingDispute || earlyFee || drillInvalidEvent ||
                minimumClosed > exitQty || !PairsAgree(true) || (filledQty == 0 && drillMoneySeen) ||
                System.Threading.Volatile.Read(ref publishing) != 0)) return false;
            if (pType == 4 &&
                (invalidHistory || !HistoryComplete() ||
                 drillTimeConflict || earlyFee || !SameDrillSetup()))
                return false;
            if (filledQty > 0 && pTg > 0 &&
                (!closes.Exists(c =>
                    c.Name == "Stop loss" && c.Settled) ||
                 !closes.Exists(c =>
                    c.Name == "Profit target" && c.Settled)))
                return false;

            if (EntryEvidencePending() || BadOlderEntry())
                return false;

            if (!entryActive || !tradeBooked || !stateOk || !markerInstalled || !recoveryRequired ||
                pendingSignal != entryName || pendingTradingDate != lastEodDate || instanceLock == null ||
                manualHold || platformRecovery || disconnected || ownershipLost || pen || pex || pending.Count != 0 ||
                !entryTerminalState.HasValue || entryTerminalFilled != filledQty || unbound.Count != 0 ||
                feeConflict || filledQty != exitQty || terminating || !liveStarted || !validated || watchAgain) return false;
            foreach (CloseState c in closes) if (!c.Settled) return false;
            return true;
        }

        private void ConfirmTrade()
        {
            if (!CanCommit()) return;
            double cash = ReadCash(), update;
            if (filledQty == 0) DrillCache(cash);
            long sequence, moved, returned, invalid;
            if (!TryRead(cashLock, authorizedOnly ? -1 : 0)) { EvidenceBusy(); return; }
            try
            {
                if (pType != 4) ObserveOrdinaryCache(cash);
                sequence = cashSequence; update = eventCash;
                moved = cashMovedSequence; returned = cashReturnSequence; invalid = invalidCashSequence;
            }
            finally { System.Threading.Monitor.Exit(cashLock); }
            Change(ref lastCash, string.Format(Inv, "cash observed {0:F2}, update {1:F2} sequence {2}, pre-trade sequence {3}",
                cash, update, sequence, preSequence));
            if (!ValidCash(cash) || !ValidCash(expectedNetCash) || Math.Abs(cash - expectedNetCash) > 0.005) return;
            // A zero-fill cancellation cannot explain any movement. A zero-net trade
            // needs a return after both the last execution and the latest movement.
            if (filledQty == 0 && (invalid > preSequence || moved > preSequence ||
                (sequence > preSequence && (!ValidCash(update) || Math.Abs(update - cash) > 0.005)))) return;
            if (filledQty > 0 && (ambiguousCash || !FeesAgree() ||
                (Math.Abs(expectedNetCash - preCash) <= 0.005 && returned <= Math.Max(executionSequence, moved)) ||
                sequence <= preSequence || sequence <= executionSequence || !ValidCash(update) ||
                Math.Abs(update - cash) > 0.005 || Math.Abs(update - expectedNetCash) > 0.005)) return;
            if (!AccountFlat() || !ExposureAgrees() || !CanCommit()) return;
            if (!TryRead(cashLock, authorizedOnly ? -1 : 0)) { EvidenceBusy(); return; }
            try { if (cashSequence != sequence) return; }
            finally { System.Threading.Monitor.Exit(cashLock); }
            double profit = cash - startBalance;
            string result = NextStatus(profit, false);
            var done = new List<OrderObservation>();

            done.Add(new OrderObservation(entryOrder));
            foreach (var c in closes)
                done.Add(new OrderObservation(c.Order));
            if (done.Exists(a => string.IsNullOrWhiteSpace(a.Id))) return;

            if (!SaveState(sequence, profit, result))
                return;

            foreach (var a in done)
            {
                initialOrders[a.Id] = a;

                if (pType != 4)
                    RetireViews(a);
                else if (a.Filled == 1)
                    basisById[a.Id] =
                        a.Name == entryName ? epx : exitValue;

                if (pType == 4 && observedOrders.Contains(a.Id))
                    seedOrders.Add(a.Id);
            }

            foreach (string id in observedExec)
                if (!beforeEntry.Contains(id))
                    retiredExecRows.Add(id);

            confirmedProfit = profit;
            x = Math.Min(xi, confirmedProfit);
            if (result != status) SetStatus(result);
            Note(string.Format(Inv, "cash confirmed {0:F2}, real profit {1:F2}, model {2:F2}, sizing {3:F2}",
                cash, confirmedProfit, xi, x));

            markerInstalled = recoveryRequired = awaitingCash = entryActive = exitWanted = pen = false;
            pendingSignal = "";
            pendingTradingDate = DateTime.MinValue;
            retired.Add(entryName);
            if (filledQty == 0)
                retiredEmpty.Add(entryName);
            entryOrder = null;
            attempt = null;
            closes.Clear(); lots.Clear(); realized.Clear();
            entryAge.Reset(); exitAge.Reset(); protectionAge.Reset(); cleanupAge.Reset(); closingAge.Reset(); cashAge.Reset();
            siblingAge.Reset(); retryAge.Reset();
            exitAlarmed = false;
            exitReason = null;
            pos = n = filledQty = exitQty = 0;
            entryValue = exitValue = 0;
            TelResetTrade();
            tradeBooked = false;
            Note("retired " + entryName + ", flat and cleaned up, recovery marker cleared, status " + LiveStatus());
            if (!held && botDate > lastEodDate) Reconcile(botDate);
        }

        private void SetStatus(string value)
        {
            status = value;
            alive = false;
            Note(value + ": no further entries on this account");
        }

        private void DecideStatus(bool newDay)
        {
            string result = NextStatus(confirmedProfit, newDay);
            if (result != status) SetStatus(result);
        }

        private string NextStatus(double profit, bool newDay)
        {
            if (status != "") return status;
            double room = profit - floorRel;
            if (!Funded && profit >= FirmPassProfit - 1e-6) return "PASSED";
            if (profit <= floorRel) return "FAILED";
            if (!newDay) return "";
            if (Funded && room < StuckRoom) return "STUCK";
            if (!Funded && room < DeadRoom) return "FAILED";
            if (!Funded && room < AbandonBelowRoom) return "REPLACE";
            return "";
        }

        private void BeginDay(DateTime date, double real)
        {
            bool newDay = lastEodDate != DateTime.MinValue;
            if (newDay)
            {
                TelEndSession(date);
                Note(string.Format(Inv, "prior confirmed close {0:yyyy-MM-dd} profit {1:F2}", lastEodDate, confirmedProfit));
                floorRel = Math.Max(floorRel, Math.Min(confirmedProfit - TrailingDrawdown, FloorLock));
            }
            modelDate = dayPnlDate = lastEodDate = date;
            dayPnl = 0;
            confirmedProfit = xi = real;
            TelNewSession(real);
            DecideStatus(newDay || Funded);
        }

        private bool Reconcile(DateTime date)
        {
            if (!WorkersAvailable() || !EnterLedger()) return false;
            try { return ReconcileCore(date); }
            finally { LeaveLedger(); }
        }

        private bool ReconcileCore(DateTime date)
        {
            if (held || !stateOk || !validated || !liveStarted || terminating || entryActive || recoveryRequired) return false;
            if (date < lastEodDate || date == DateTime.MinValue || date > LatestTradingDate())
            {
                Hold("trading date precedes saved reconciliation or is invalid: " + date.ToString("yyyy-MM-dd", Inv));
                return false;
            }
            var read = new EvidenceRead();
            if (!Connected() || !AccountFlat(read) || !ExposureAgrees(read: read))
            {
                if (read.Contended) FlushHold();
                else Hold("cannot reconcile until connected and flat");
                return false;
            }
            double cash = ReadCash();
            if (!authorizedOnly && !ValidCash(cash))
            {
                if (!awaitingCash) { Note("waiting for account cash"); cashAge.Restart(); }
                awaitingCash = true;
                if (Expired(cashAge, CashSeconds)) Hold("account cash unavailable for 60 seconds");
                return false;
            }
            if (!ValidCash(cash) ||
                (lastEodDate != DateTime.MinValue && !IdleCashMatches(cash, read)))
            {
                if (read.Contended) FlushHold();
                else Hold("unexplained cash difference, reconcile account history");
                return false;
            }
            bool first = lastEodDate == DateTime.MinValue;

            if (!authorizedOnly && first && (initialOrders.Count != 0 || initialExec.Count != 0))
            {
                Hold("prior activity requires reconciliation");
                return false;
            }
            if (!authorizedOnly || first || date > lastEodDate || run == null)
            {
                if (!IdleHistory(false, !authorizedOnly, out bool contended))
                {
                    if (!contended) Hold("unexplained account history");
                    else FlushHold();
                    return false;
                }

                if (!Connected() || !AccountFlat(read) || !ExposureAgrees(read: read))
                {
                    if (read.Contended) FlushHold();
                    else Hold("cannot reconcile until connected and flat");
                    return false;
                }

                bool bad;
                lock (cashLock)
                    bad = idleDisputed || (cashSequence != 0 &&
                        (!ValidCash(eventCash) ||
                         Math.Abs(eventCash - cash) > 0.005));

                if (bad)
                {
                    Hold("unexplained cash difference, reconcile account history");
                    return false;
                }
            }

            if (first && startBalance == 0) startBalance = cash;
            double real = cash - startBalance;
            if (FloorOverride > 0)
            {
                double requested = FloorOverride - startBalance;
                if (!ValidFloor(requested)) { stateOk = false; Hold("invalid floor override"); return false; }
                floorRel = Math.Max(floorRel, requested);
            }
            if (first && (Math.Abs(real) > 0.005 ||
                          FloorOverride > 0 ||
                          AccountStartBalance == 0))
            {
                Hold("funded startup requires reconciled balance, floor and daily history");
                return false;
            }
            if (!first && Math.Abs(real - confirmedProfit) > 0.005)
            {
                Change(ref lastCash, string.Format(Inv, "cash changed outside a trade, saved {0:F2}, observed {1:F2}",
                    startBalance + confirmedProfit, cash));
                if (!awaitingCash) cashAge.Restart();
                awaitingCash = true;
                if (Expired(cashAge, CashSeconds)) Hold("unexplained cash difference, reconcile account history");
                return false;
            }
            awaitingCash = false;
            cashAge.Reset();
            if (first || date > lastEodDate) BeginDay(date, real);
            else
            {
                confirmedProfit = real;
                DecideStatus(false);
            }
            x = Math.Min(xi, confirmedProfit);
            if (held || !SaveState()) return false;
            lock (cashLock) idleExpected = cash;
            Note(string.Format(Inv, "session {0:yyyy-MM-dd}, confirmed cash {1:F2}, model {2:F2}, floor {3:F2}, room {4:F2}, daily {5:F2}, status {6}",
                date, cash, xi, floorRel, x - floorRel, dayPnl, LiveStatus()));
            telSessionLogged = true;
            double available = x - Buffer - fReserve;
            if (Funded && alive && available >= PayoutMin)
                Note(string.Format(Inv, "MFFU: {0:F2} above buffer and reserve, verify $500 minimum and $500 fresh net profit since any previous payout", available));
            return true;
        }

        // Read both NT position views and the dedicated account's instrument row. Never net unrelated positions.
        private static int SignedQuantity(MarketPosition side, int qty)
        {
            if (side == MarketPosition.Long && qty > 0) return qty;
            if (side == MarketPosition.Short && qty > 0) return -qty;
            return side == MarketPosition.Flat && qty == 0 ? 0 : int.MinValue;
        }

        private void CaptureBoundary(
            string origin = "drill boundary")
        {
            if (!entryActive) return;

            try
            {
                FreezeCloseFills();
                CaptureCallbackViews(origin);
            }
            catch (Exception e)
            {
                LoseOwnership("drill observation failed: " + e.Message);
            }
        }

        private void CaptureCallbackViews(
            string origin = "drill callback")
        {
            if (!entryActive) return;
            if (pType != 4)
            {
                ReadExposure(true, true);
                OrdinaryCashSafe(false);
                return;
            }

            if (exitQty == 0)
            {
                CaptureDrillViews();
                DrillCashVeto();
            }
            else
                ReadExposure(true, true);

            if (VerifiedRoundTurn >= 0)
            {
                try { CheckCommissions(true); }
                catch (Exception)
                {
                    CommissionChanged(origin);
                }
            }
        }

        private void CaptureDrillViews()
        {
            if (!entryActive || pType != 4 || exitQty != 0) return;

            try { ReadExposure(true, true); }
            catch { closeHint = drillPositionSeen = true; }
        }

        private bool ExposureAgrees(bool immediate = false, EvidenceRead read = null)
        {
            return ReadExposureCore(immediate, false, read);
        }

        // Callbacks can inherit the 59-minute series, whose account position stays flat.
        private Position PrimaryPosition => Positions != null && Positions.Length > 0 && Positions[0] != null ? Positions[0] : Position;
        private Position PrimaryPositionAccount => PositionsAccount != null && PositionsAccount.Length > 0 && PositionsAccount[0] != null ? PositionsAccount[0] : PositionAccount;
        private Instrument PrimaryInstrument => Instruments != null && Instruments.Length > 0 && Instruments[0] != null ? Instruments[0] : Instrument;

        private bool ReadExposure(bool immediate, bool captureOnly) =>
            ReadExposureCore(immediate, captureOnly, null);

        private bool ReadExposureCore(bool immediate, bool captureOnly, EvidenceRead read)
        {
            var primary = PrimaryPosition;
            var primaryAccount = PrimaryPositionAccount;
            var primaryInst = PrimaryInstrument;
            int strategy = SignedQuantity(primary.MarketPosition, primary.Quantity);
            int account = SignedQuantity(primaryAccount.MarketPosition, primaryAccount.Quantity);
            int direct = 0;
            bool foreign = false;
            var positions = Account.Positions;
            if (!TryRead(positions, immediate || !authorizedOnly ? 0 : -1)) return EvidenceBusy(read);
            try
            {
                foreach (Position p in positions)
                {
                    int q = SignedQuantity(p.MarketPosition, p.Quantity);
                    if (q == 0) continue;
                    if (p.Instrument != primaryInst || direct != 0) foreign = true;
                    else direct = q;
                }
            }
            finally { System.Threading.Monitor.Exit(positions); }
            int ledger = entryActive ? pSide * (filledQty - exitQty) : 0;
            bool agree = !foreign && strategy == ledger && account == ledger && direct == ledger;
            if (entryActive && pType != 4)
            {
                PositionEvidence(0, strategy);
                PositionEvidence(2, direct);
                ObserveAccountPosition(account, !foreign && strategy == ledger && direct == ledger, agree);
                if (foreign) Dispute();
            }
            if (entryActive && pType == 4 && ClosingDrill &&
                ((strategy != 0 && strategy != pSide) ||
                 (account != 0 && account != pSide) ||
                 (direct != 0 && direct != pSide) ||
                 foreign))
                LoseOwnership(exitQty > 0
                    ? "unexpected exposure after close"
                    : "unexpected exposure during drill");
            if (entryActive && pType == 4 && exitQty == 0)
            {
                drillPositionSeen |=
                    foreign || strategy != 0 || account != 0 || direct != 0;

                int nowOpen = (strategy != 0 ? 1 : 0) |
                    (account != 0 ? 2 : 0) | (direct != 0 ? 4 : 0);

                if ((openViews & ~nowOpen) != 0 || foreign ||
                    (strategy != 0 && strategy != pSide) ||
                    (account != 0 && account != pSide) ||
                    (direct != 0 && direct != pSide))
                    closeHint = true;

                openViews |= nowOpen;
            }

            if (captureOnly) return agree;

            Change(ref lastExposure, string.Format(Inv, "signed strategy {0}, PositionAccount {1}, account row {2}, ledger {3}, other exposure {4}: {5}",
                strategy, account, direct, ledger, foreign, agree ? "agree" : "discrepancy"));
            if (agree) mismatchAge.Reset();
            else if (!entryActive || foreign || (!disconnected && Expired(mismatchAge, SettleSeconds)))
            {
                LoseOwnership("signed exposure unresolved: " + lastExposure);
                if (entryActive && entryTerminalFilled < 0)
                    Hold("entry cancellation authority lost, verify fills and cancel any remainder manually now " + entryName);
            }
            else if (disconnected) mismatchAge.Reset();
            return agree;
        }

        private bool AccountFlat(EvidenceRead read = null)
        {
            string obstacle = null;
            var positions = Account.Positions;
            if (!TryRead(positions, authorizedOnly ? -1 : 0)) return EvidenceBusy(read);
            try
            {
                foreach (Position p in positions)
                    if (p.MarketPosition != MarketPosition.Flat || p.Quantity != 0)
                    {
                        obstacle = "position " + p.Instrument + " " + p.MarketPosition + " " + p.Quantity;
                        break;
                    }
            }
            finally { System.Threading.Monitor.Exit(positions); }
            var orders = Account.Orders;
            if (!TryRead(orders, authorizedOnly ? -1 : 0)) return EvidenceBusy(read);
            try
            {
                foreach (Order o in orders)
                    if (!Terminal(o.OrderState))
                    {
                        obstacle = "unresolved order " + o.OrderId + " " + o.Name + " " + o.OrderState + " " + o.Instrument;
                        break;
                    }
            }
            finally { System.Threading.Monitor.Exit(orders); }
            if (obstacle != null) Change(ref lastClosing, "account obstacle: " + obstacle);
            return obstacle == null;
        }

        // Cancellation says nothing about whether the other leg has already traded.
        // Never pair by name, price or list position. Missing OCO evidence remains a veto.
        private bool SiblingsResolved()
        {
            foreach (CloseState c in closes)
            {
                if (!c.Bracket || !c.Acknowledged || pTg <= 0)
                    continue;

                if (c.Ids.Count == 0)
                {
                    if (Expired(siblingAge, SettleSeconds))
                        Hold("unproven protective ID");
                    return false;
                }

                if (c.State != OrderState.Cancelled &&
                    !string.IsNullOrEmpty(c.Oco) &&
                    closes.Exists(o => o.Bracket && o.Acknowledged &&
                        o.Name != c.Name && o.Oco == c.Oco))
                    continue;
                int peers = 0, sameLeg = 0;
                bool resolved = false;
                if (!string.IsNullOrEmpty(c.Oco))
                    foreach (CloseState other in closes)
                    {
                        if (!other.Bracket || other.Oco != c.Oco) continue;
                        if (other.Name == c.Name) { ++sameLeg; continue; }
                        ++peers;
                        resolved = other.Settled && (other.State == OrderState.Filled || other.State == OrderState.Cancelled);
                    }
                if (sameLeg == 1 && peers == 1 && resolved && c.Settled) continue;
                Change(ref lastSibling, "waiting for sibling of " + c.Name + " OCO " + (c.Oco ?? "(unknown)"));
                if (Expired(siblingAge, SettleSeconds)) Hold("OCO cancellation unresolved for 15 seconds, " + lastSibling);
                return false;
            }
            if (siblingAge.IsRunning) Change(ref lastSibling, "OCO cancellation reconciled");
            siblingAge.Reset();
            return true;
        }

        // A terminal account row can also precede the strategy callback.
        private bool SawTerminal(OrderObservation item)
        {
            return unbound.Exists(a => a.Name == item.Name && Terminal(a.State) &&
                (object.ReferenceEquals(a.Order, item.Order) || (!string.IsNullOrEmpty(item.Id) && a.Id == item.Id) ||
                 (item.Name == entryName && KnownEntry(a.Order, a.Id) && KnownEntry(item.Order, item.Id)) ||
                 closes.Exists(c => c.Name == item.Name && Proven(c, a.Order, a.Id) && Proven(c, item.Order, item.Id))));
        }

        // Never overwrite a terminal report or a higher cumulative fill with a later snapshot.
        private void ObserveUnbound(OrderObservation item, bool requireRefresh = false)
        {
            if (pType == 4 &&
                (item.Name == "Stop loss" ||
                 item.Name == "Profit target") &&
                (item.Instrument != Instrument ||
                 item.Action != RequiredAction(false) ||
                 (!string.IsNullOrEmpty(item.Signal) &&
                  item.Signal != entryName)))
                requireRefresh = true;
            CheckBracketReversal(item);
            item.RequireRefresh |= requireRefresh;
            foreach (OrderObservation prior in unbound)
            {
                if (prior.Name != item.Name || !(object.ReferenceEquals(prior.Order, item.Order) ||
                    (!string.IsNullOrEmpty(item.Id) && prior.Id == item.Id))) continue;
                if (Terminal(prior.State) && (item.Filled > prior.Filled ||
                    (Terminal(item.State) && (prior.State != item.State || prior.Filled != item.Filled))))
                    LoseOwnership("conflicting terminal observation " + prior.Name + " " + prior.Id);
                if (SameExecutionOrder(prior, item))
                {
                    prior.RequireRefresh |= item.RequireRefresh;
                    return;
                }
            }
            unbound.Add(item);
            evidenceNotes.Enqueue(
                "retaining account evidence " + item.Name +
                " " + item.Id + " " + item.State +
                " filled " + item.Filled);
        }

        private bool EntryEvidencePending()
        {
            if (filledQty != 0) return false;

            if (drillPositionSeen || pending.Count != 0 ||
                closes.Exists(c => c.Bracket) ||
                unbound.Exists(a => a.Signal == entryName ||
                    a.Name != entryName))
                return true;

            return drillMoneySeen;
        }

        private bool BadOlderEntry()
        {
            return drillEntries.Exists(o =>
                !object.ReferenceEquals(o, entryOrder) &&
                (BadDrillEntry(new OrderObservation(o)) ||
                 ((entryIds.Count != 0 || !string.IsNullOrEmpty(o.OrderId)) &&
                  !entryIds.Contains(o.OrderId))));
        }

        private void FreezeEntry(
            OrderObservation a, bool accountRow = false)
        {
            DrillOrder(a);
            if (object.ReferenceEquals(a.Order, entryOrder) &&
                DrillId(a.Id) && !entryIds.Contains(a.Id))
                drillPrices[""] = double.NaN;

            if (!entryTerminalState.HasValue &&
                (accountRow || object.ReferenceEquals(a.Order, entryOrder)) &&
                !ProvenEntryView(a))
                ObserveUnbound(a);

            if (!entryTerminalState.HasValue && !Terminal(a.State) &&
                object.ReferenceEquals(a.Order, entryOrder) &&
                BadDrillEntry(a))
                LoseOwnership("entry identity changed before cancellation");

            bool veto = VetoCancel(a.State) ||
                (!entryTerminalState.HasValue && Terminal(a.State) &&
                 (BadDrillEntry(a) ||
                  (entryIds.Count != 0 && !entryIds.Contains(a.Id)))) ||
                (!entryTerminalState.HasValue &&
                 !Terminal(a.State) &&
                 (accountRow || object.ReferenceEquals(a.Order, entryOrder)) &&
                 entryIds.Count != 0 &&
                 string.IsNullOrWhiteSpace(a.Id)) ||
                (entryTerminalState.HasValue && entryIds.Count != 0 &&
                 (accountRow || (!submittingEntry &&
                  (Terminal(a.State) ||
                   object.ReferenceEquals(a.Order, entryOrder)))) &&
                 !entryIds.Contains(a.Id)) ||
                ((!object.ReferenceEquals(a.Order, entryOrder) ||
                  entryTerminalState.HasValue) && BadDrillEntry(a)) ||
                (entryTerminalState.HasValue && !Terminal(a.State) &&
                 (object.ReferenceEquals(a.Order, entryOrder) ||
                  accountRow));

            if (veto || a.Filled > filledQty ||
                (Terminal(a.State) &&
                 !EntrySettled(a.State, a.Filled)))
                ObserveUnbound(a, veto);
        }

        private bool DrillId(string id)
        {
            return !string.IsNullOrWhiteSpace(id) &&
                (entryIds.Contains(id) ||
                 closes.Exists(c => c.Ids.Contains(id)));
        }

        private bool NewDrillRow(Order o)
        {
            return (!priorOrders.Contains(o.OrderId) ||
                 (priorTerms.TryGetValue(o.OrderId, out var old)
                    ? !HistoryOrder(old, new OrderObservation(o))
                    : !IdleOrder(new OrderObservation(o))));
        }

        private bool BadFpxRow(OrderObservation a)
        {
            return closes.Exists(c =>
                c.Requested > 0 && c.Name == a.Name &&
                (a.Type != OrderType.Market ||
                 a.Quantity != c.Requested ||
                 a.Signal != entryName ||
                 a.Action != RequiredAction(false) ||
                 a.Instrument != Instrument));
        }

        private void FreezeCloseFills(
            Order result = null, bool readRows = true)
        {
            if (!entryActive) return;
            if (pType != 4) { OrdinaryCapture(result, readRows); return; }
            if (readRows) ExecutionsAgree();

            foreach (var o in drillEntries)
                FreezeEntry(new OrderObservation(o));

            var list = new List<OrderObservation>();
            foreach (CloseState c in closes)
                foreach (Order o in c.References)
                    list.Add(new OrderObservation(o));

            if (result != null)
                list.Add(new OrderObservation(result));

            var rows = Account.Orders;
            int accountStart = list.Count;
            var oldRows = new HashSet<string>();
            if (readRows &&
                TryRead(rows, 0))
            {
                try
                {
                    foreach (Order o in rows)
                    {
                        if (o != null)
                            observedOrders.Add(o.OrderId);

                        if (o != null && priorOrders.Contains(o.OrderId))
                            seedOrders.Add(o.OrderId);

                        if (o != null && priorOrders.Contains(o.OrderId) &&
                            !oldRows.Add(o.OrderId))
                            drillPrices[""] = double.NaN;

                        if (o != null && (o.Name == entryName ||
                            o.FromEntrySignal == entryName || DrillId(o.OrderId) ||
                            !Terminal(o.OrderState) || NewDrillRow(o) ||
                            closes.Exists(c => c.Requested > 0 && c.Name == o.Name)))
                            list.Add(new OrderObservation(o));
                    }
                }
                finally { System.Threading.Monitor.Exit(rows); }
            }

            for (int i = 0; i < list.Count; ++i)
            {
                var a = list[i];
                DrillOrder(a);
                if (i >= accountStart && DrillId(a.Id) &&
                    (entryIds.Contains(a.Id) ? a.Name != entryName :
                     !closes.Exists(c =>
                         c.Ids.Contains(a.Id) && c.Name == a.Name &&
                         (a.Signal == entryName ||
                          (!c.Bracket && c.Requested == 0)))))
                    drillPrices[""] = double.NaN;

                if (closes.Exists(c =>
                    object.ReferenceEquals(c.Order, a.Order) &&
                    (!c.Settled || c.Requested > 0) &&
                    (c.Name != a.Name ||
                     (DrillId(a.Id) && !c.Ids.Contains(a.Id)))))
                    drillPrices[""] = double.NaN;

                if (a.Name == entryName)
                {
                    FreezeEntry(a, true);
                    continue;
                }

                if (i >= accountStart &&
                    !closes.Exists(c => c.Name == a.Name &&
                        c.Acknowledged && Proven(c, a.Order, a.Id)))
                    ObserveUnbound(a);

                foreach (var c in closes)
                    if (c.Bracket && c.Settled && c.Name == a.Name &&
                        !string.IsNullOrEmpty(c.Oco) &&
                        !string.IsNullOrEmpty(a.Oco) && c.Oco != a.Oco)
                    {
                        if (i >= accountStart)
                            ObserveUnbound(a, true);
                        else if (object.ReferenceEquals(c.Order, a.Order))
                            ObserveUnbound(c.TerminalLeg, true);
                    }

                foreach (var c in closes)
                    if (c.Bracket && c.Settled &&
                        (object.ReferenceEquals(c.Order, a.Order) ||
                         (i >= accountStart && c.Name == a.Name &&
                          Proven(c, a.Order, a.Id))) &&
                        (BadLeg(c, a) || DrillLegConflict(c, a)))
                    {
                        c.NeedsIndependentRow = true;
                        ObserveUnbound(c.TerminalLeg, true);
                    }

                foreach (var c in closes)
                    if (c.Requested > 0 && Terminal(a.State) &&
                        !object.ReferenceEquals(c.ReturnOnly, a.Order) &&
                        c.References.Exists(r =>
                            object.ReferenceEquals(r, a.Order)) &&
                        (a.Name != c.Name || BadFpxRow(a) ||
                         (c.Ids.Count != 0 &&
                          !c.Ids.Contains(a.Id)) ||
                         (c.Settled &&
                          (c.State != a.State ||
                           c.Executed != a.Filled))))
                        ObserveUnbound(a, true);

                if ((i >= accountStart && BadFpxRow(a)) ||
                    closes.Exists(c => c.Requested > 0 &&
                        (object.ReferenceEquals(c.Order, a.Order) ||
                         (i >= accountStart && c.References.Exists(r =>
                             object.ReferenceEquals(r, a.Order)))) &&
                        (BadLeg(c, a) || BadFpxRow(a) ||
                         (c.Ids.Count > 0 && !c.Ids.Contains(a.Id)))))
                    ObserveUnbound(a, true);

                foreach (var c in closes)
                    if (c.Bracket && c.DrillTerms != null &&
                        (c.Settled || (c.Ids.Count > 0 &&
                         !string.IsNullOrWhiteSpace(c.Oco))) &&
                        c.References.Exists(r =>
                            object.ReferenceEquals(r, a.Order)) &&
                        (BadLeg(c, a) || DrillLegConflict(c, a)))
                        c.NeedsIndependentRow = true;

                if (closes.Exists(c =>
                    (i >= accountStart ||
                     object.ReferenceEquals(c.Order, a.Order)) &&
                    c.Bracket && c.Name == a.Name &&
                    c.DrillTerms != null && !c.Settled &&
                    (a.Instrument != Instrument ||
                     a.Signal != entryName ||
                     a.Action != RequiredAction(false) ||
                     DrillLegConflict(c, a) ||
                     (!string.IsNullOrEmpty(c.Oco) &&
                      !string.IsNullOrEmpty(a.Oco) &&
                      a.Oco != c.Oco) ||
                     (c.Ids.Count != 0 &&
                      !Proven(c, a.Order, a.Id)))))
                    ObserveUnbound(a, true);

                if (((a.Name == "Stop loss" || a.Name == "Profit target") ||
                     ((i >= accountStart || closes.Exists(c =>
                            c.Requested > 0 &&
                            object.ReferenceEquals(c.Order, a.Order))) &&
                       Terminal(a.State) &&
                      closes.Exists(c =>
                          c.Requested > 0 && c.Name == a.Name))) &&
                    (filledQty == 0 || VetoCancel(a.State) || Terminal(a.State)) &&
                    !closes.Exists(c =>
                        c.Name == a.Name && c.Settled &&
                        c.State == a.State && c.Executed == a.Filled &&
                        Proven(c, a.Order, a.Id)))
                    ObserveUnbound(a, VetoCancel(a.State));

                bool stale = object.ReferenceEquals(a.Order, result) &&
                    (VetoCancel(a.State) ||
                     (attempt.TerminalQty >= 0 &&
                      !Terminal(a.State)));
                stale |= !Terminal(a.State) &&
                    closes.Exists(c =>
                        (c.Requested > 0 || c.Bracket) &&
                        c.TerminalQty >= 0 &&
                        c.Name == a.Name &&
                        Proven(c, a.Order, a.Id));

                if (stale ||
                    ((a.Filled > 0 || a.State == OrderState.Filled) &&
                     !closes.Exists(c =>
                         c.Name == a.Name && c.Settled &&
                         c.State == a.State &&
                         c.Executed == a.Filled &&
                         Proven(c, a.Order, a.Id))))
                    ObserveUnbound(a, stale);
            }
        }

        // Only a strategy reference or an ID established by a callback/managed return
        // proves identity. OCO can contradict a match, never establish one.
        private bool ObservationResolved(OrderObservation item, bool entryRefreshed, Dictionary<CloseState, OrderObservation> visible)
        {
            if (item.Name == entryName)
            {
                if (!ProvenEntryView(item)) return false;
                if (item.RequireRefresh && !entryRefreshed) return false;
                return filledQty >= item.Filled && (!Terminal(item.State) ||
                    (entryTerminalState == item.State && entryTerminalFilled == item.Filled && filledQty == item.Filled));
            }
            CloseState found = null;
            foreach (CloseState c in closes)
            {
                if (item.Name != c.Name || !c.Acknowledged || !Proven(c, item.Order, item.Id)) continue;
                if (found != null || (!string.IsNullOrEmpty(item.Oco) && !string.IsNullOrEmpty(c.Oco) &&
                    item.Oco != c.Oco)) return false;
                found = c;
            }
            if (found != null && item.RequireRefresh &&
                found.Requested > 0 && BadLeg(found, item) &&
                visible.TryGetValue(found, out var refresh) &&
                found.References.Exists(r =>
                    object.ReferenceEquals(r, refresh.Order)))
                return false;
            bool corroborated = pType != 4 && found != null && found.NeedsIndependentRow &&
                found.Bracket && !VetoCancel(item.State) && !Terminal(item.State) &&
                item.Filled == 0 && found.Executed == 0 && visible.TryGetValue(found, out var copy) &&
                !DisputedReference(copy.Order) &&
                !found.References.Exists(o => object.ReferenceEquals(o, copy.Order)) &&
                copy.State == found.State && TermsMatch(found, copy);
            return found != null && (!item.RequireRefresh || corroborated || (found.Settled && visible.ContainsKey(found))) &&
                found.Executed >= item.Filled && (!Terminal(item.State) ||
                (found.Settled && found.State == item.State && found.Executed == item.Filled));
        }

        private bool EntrySettled(OrderState state, int filled)
        {
            return entryTerminalState == state && entryTerminalFilled == filled && filledQty == filled;
        }

        // Snapshots can veto submission and retirement. They never create managed handles.
        private bool ClosingReady(int remaining, out bool inspect,
            out bool accounted, bool immediate = false, EvidenceRead read = null)
            => InspectClosing(remaining, out inspect,
                out accounted, immediate, true, read);

        private bool InspectClosing(int remaining, out bool inspect,
            out bool accounted, bool immediate, bool priorFees, EvidenceRead read = null)
        {
            inspect = accounted = false;
            FreezeCloseFills(null, false);
            var orders = new List<OrderObservation>();
            var rows = Account.Orders;
            if (!TryRead(rows, immediate || !authorizedOnly ? 0 : -1)) return EvidenceBusy(read);
            try
            {
                var priorIds = new HashSet<string>();

                foreach (Order o in rows)
                    if (!priorIds.Add(o.OrderId) &&
                        priorOrders.Contains(o.OrderId))
                        drillPrices[""] = double.NaN;
                    else if (!Terminal(o.OrderState) || NewDrillRow(o) ||
                        o.FromEntrySignal == entryName ||
                        o.Name == entryName || DrillId(o.OrderId) ||
                        closes.Exists(c => Matches(c, o) ||
                            (!c.Bracket && c.Name == o.Name &&
                             c.Name != "Exit on session close")))
                        orders.Add(new OrderObservation(o));

                observedOrders.UnionWith(priorIds);
                foreach (string id in priorIds)
                    if (priorOrders.Contains(id))
                        seedOrders.Add(id);

                lastOrderRows = priorIds;
            }
            finally { System.Threading.Monitor.Exit(rows); }
            string wait = pending.Count != 0 ? "queued execution " + pending[0].Id : null;
            if (pType == 4)
                foreach (var item in orders)
                    DrillOrder(item);

            if (!CheckDrillExecutions(priorFees, read))
                wait = "account executions unresolved";
            if (remaining > 0 &&
                ((closeHint && (pType == 4 || !partialCash)) ||
                 (pType != 4 && minimumClosed > exitQty)))
                wait = "possible close in position or cash update";
            if (EntryEvidencePending())
                wait = drillPositionSeen ? "position before entry execution" :
                    "possible fill before entry execution";

            if (BadOlderEntry())
                wait = "earlier entry identity unresolved";

            bool entryGap = entryReported > filledQty, entryVisible = false;
            OrderObservation entrySeen = null;
            if (entryOrder != null && Terminal(entryOrder.OrderState) && !EntrySettled(entryOrder.OrderState, entryOrder.Filled))
                ObserveUnbound(new OrderObservation(entryOrder));
            if (!pen && (entryOrder == null || !EntrySettled(entryOrder.OrderState, entryOrder.Filled)))
                wait = "terminal entry snapshot pending";
            var visible = new Dictionary<CloseState, OrderObservation>();
            foreach (OrderObservation item in orders)
            {
                Order o = item.Order;
                if (item.Instrument != Instrument || item.Quantity < 1 || item.Filled < 0 || item.Filled > item.Quantity ||
                    (item.State == OrderState.Filled && item.Filled != item.Quantity) ||
                    (item.State == OrderState.PartFilled && item.Filled == 0))
                {
                    LoseOwnership("invalid account instrument or quantity " + item.Name + " " + item.Id);
                    return false;
                }
                if (item.Name == entryName && item.Action == RequiredAction(true))
                {
                    if (entrySeen != null || item.Quantity != pN || (entryOrder != null && !KnownEntry(o, item.Id)))
                    {
                        LoseOwnership("conflicting account entry " + entryName + ", verify and cancel outstanding entries manually");
                        return false;
                    }
                    entrySeen = item;
                    if (pType != 4) CheckReference(null, item, true);
                    if (BadDrillEntry(item))
                    {
                        ObserveUnbound(item, true);
                        wait = "entry terms unresolved";
                    }
                    entryVisible = entryOrder != null;
                    // An account-side cancellation or unknown state vetoes another cancel even at zero fills.
                    bool staleEntry = !Terminal(item.State) && (entryTerminalState.HasValue || SawTerminal(item) ||
                        VetoCancel(item.State));
                    if (!entryVisible || item.Filled > filledQty ||
                        staleEntry || (Terminal(item.State) && !EntrySettled(item.State, item.Filled)))
                    {
                        ObserveUnbound(item, staleEntry);
                        wait = "entry snapshot pending " + item.State + ", callback " + entryTerminalState;
                    }
                    entryGap |= item.Filled > filledQty;
                    continue;
                }
                bool session = item.Name == "Exit on session close" && string.IsNullOrEmpty(item.Signal);
                if ((!session && item.Signal != entryName) || item.Action != RequiredAction(false))
                {
                    LoseOwnership("unidentified account order " + item.Id + " " + item.Name);
                    return false;
                }
                CloseState match = null;
                foreach (CloseState c in closes)
                {
                    if (c.Name != item.Name) continue;
                    if (c.Requested > 0 && c.Requested != item.Quantity)
                    {
                        LoseOwnership("conflicting account quantity for " + c.Name + " " + item.Id);
                        return false;
                    }
                    if (!Proven(c, o, item.Id)) continue;
                    if (match != null) { LoseOwnership("multiple closing identities " + item.Id); return false; }
                    match = c;
                }
                if (match == null)
                {
                    if (!session && item.Name != "Stop loss" && item.Name != "Profit target" &&
                        !closes.Exists(c => c.Name == item.Name))
                    {
                        LoseOwnership("unknown closing order " + item.Name);
                        return false;
                    }
                    bool repeated = orders.Exists(a => a != item && a.Name == item.Name &&
                        (object.ReferenceEquals(a.Order, o) || (!string.IsNullOrEmpty(item.Id) && a.Id == item.Id)));
                    bool ambiguous = closes.Exists(c => c.Name == item.Name && (c.Requested > 0 ||
                        (c.Bracket && c.Order != null &&
                         (string.IsNullOrEmpty(item.Oco) || string.IsNullOrEmpty(c.Oco) || c.Oco == item.Oco))));
                    if (!string.IsNullOrEmpty(item.Oco))
                    {
                        Predicate<OrderObservation> peer = a => a.Name == item.Name && a.Id != item.Id &&
                            (a.Oco == item.Oco || (string.IsNullOrEmpty(a.Oco) && object.ReferenceEquals(a.Order, o)));
                        ambiguous |= unbound.Exists(a => peer(a) && !FirstId(a, item) &&
                            (pType == 4 || !InitializedTransition(a, item))) || orders.Exists(peer);
                    }
                    if (pType != 4 && item.State == OrderState.Initialized) KeepView(item);
                    ObserveUnbound(item, repeated || ambiguous || (!Terminal(item.State) && SawTerminal(item)));
                    continue;
                }
                if (pType != 4)
                {
                    CheckReference(match, item, true);
                    if (match.Terms != null && item.Quantity != match.Terms.Quantity)
                        wait = "inconsistent trade evidence";
                }
                bool duplicate = visible.ContainsKey(match);
                if (duplicate) wait = "duplicate account snapshot " + item.Id;
                else visible.Add(match, item);
                // Preserve contrary evidence even while a pending attempt bypasses inspection.
                bool refresh = duplicate || BadFpxRow(item) ||
                    (pType == 4 && match.Requested > 0 &&
                     match.Ids.Count != 0 &&
                     !match.Ids.Contains(item.Id)) ||
                    DrillLegConflict(match, item) ||
                    (pType == 4 && match.Bracket && VetoCancel(item.State)) ||
                    (!Terminal(item.State) && (match.TerminalQty >= 0 || SawTerminal(item)));
                if (refresh || (!string.IsNullOrEmpty(item.Oco) && !string.IsNullOrEmpty(match.Oco) && item.Oco != match.Oco) ||
                    item.Filled > match.Executed || (Terminal(item.State) &&
                    (!match.Settled || item.State != match.State || item.Filled != match.Executed)))
                    ObserveUnbound(item, refresh);
                if (match == attempt && pex) continue;
                if (match.Order == null || item.State != match.State || item.Filled != match.Executed)
                    wait = "different account snapshot " + item.Name + " " + item.Id;
            }
            var seen = entrySeen ?? unbound.Find(a => a.Name == entryName);
            if (!submittingEntry && entryOrder == null && seen != null)
                Hold("account-visible entry " + entryName + " ID " + seen.Id +
                    " lacks a managed handle, verify fills and cancel any working remainder manually now");
            foreach (CloseState c in closes)
            {
                var managed = c.Order == null ? null : new OrderObservation(c.Order);
                if (managed != null)
                {
                    bool changed = DrillLegConflict(c, managed);
                    bool refresh = changed || (!Terminal(managed.State) && (c.TerminalQty >= 0 || SawTerminal(managed)));
                    if (changed) wait = "different managed snapshot " + c.Name;
                    if (refresh || managed.Filled > c.Executed || (Terminal(managed.State) &&
                        (!c.Settled || managed.State != c.State || managed.Filled != c.Executed)))
                        ObserveUnbound(managed, refresh);
                }
                OrderObservation row;
                bool present = visible.TryGetValue(c, out row);
                if (c.NeedsIndependentRow &&
                    (!present || c.References.Exists(r =>
                        object.ReferenceEquals(r, row.Order))))
                    wait = "unproven protective identity " + c.Name;
                if (BadLeg(c, managed) || BadLeg(c, row))
                    wait = "unproven protective identity " + c.Name;
                if (pType == 4)
                    foreach (Order refOrder in c.References)
                    {
                        var view = new OrderObservation(refOrder);

                        if (c.Requested > 0 && c.Settled &&
                            !object.ReferenceEquals(refOrder, c.Order) &&
                            (BadLeg(c, view) ||
                             (Terminal(view.State) &&
                              (view.State != c.State ||
                               view.Filled != c.Executed))))
                            wait = "inconsistent FPX reference " + c.Name;

                        if (c.Bracket &&
                            !object.ReferenceEquals(refOrder, c.Order) &&
                            (BadLeg(c, view) || DrillLegConflict(c, view) ||
                             (c.Settled && Terminal(view.State) &&
                              (view.State != c.State || view.Filled != c.Executed))))
                            wait = "inconsistent protective reference " + c.Name;

                        if (c.Bracket && !c.Settled &&
                            (Terminal(view.State) || VetoCancel(view.State)))
                            ObserveUnbound(view, VetoCancel(view.State));
                    }

                if (c.Settled)
                {
                    if (pType == 4 && remaining == 0 && lots.Count == 1 &&
                        c.Name == "Profit target" && realized.Exists(f =>
                            f.Close == c &&
                            pSide * (f.Price - lots[0].Target) < 0))
                        wait = "target executed through its limit";

                    if (pType == 4 && c.Bracket &&
                        remaining == 0 && filledQty == 1 &&
                        (c.TerminalLeg == null || lots.Count != 1 ||
                         !(c.Name == "Stop loss"
                            ? AtPrice(c.TerminalLeg.Stop, lots[0].Stop)
                            : AtPrice(c.TerminalLeg.Limit, lots[0].Target))))
                        wait = "unexpected terminal protection price";

                    if (managed == null || !Terminal(managed.State) || managed.State != c.State || managed.Filled != c.Executed)
                        wait = c.Name + " awaiting matching terminal snapshot";
                    if (pType == 4 && c.Bracket && managed != null &&
                        !string.IsNullOrEmpty(c.Oco) &&
                        managed.Oco != c.Oco)
                        wait = "different managed OCO " + c.Name;
                    // Check after collecting both views. A reused reference cannot
                    // establish a new ID or certify the mutable object's terms.
                    var terminal = c.TerminalLeg;
                    if (present && terminal != null && unbound.Exists(a => a.RequireRefresh && a.Name == c.Name &&
                        Proven(c, a.Order, a.Id)) &&
                        (((pType == 4 || c.Ids.Count != 0) && !c.Ids.Contains(row.Id)) ||
                         (pType == 4 && row.Quantity != 1) || row.Quantity != terminal.Quantity ||
                         (!string.IsNullOrEmpty(c.Oco) && row.Oco != c.Oco) || !SameTerms(row, terminal)))
                        wait = "different terminal snapshot " + row.Name + " " + row.Id;
                    continue;
                }
                if (c == attempt && pex) continue;
                if (managed == null || !present || !c.Acknowledged ||
                    c.Reported != c.Executed || managed.Filled != c.Executed || c.TerminalQty >= 0 ||
                    Terminal(managed.State) || c.State != managed.State)
                {
                    wait = c.Name + " reported " + c.Reported + " executed " + c.Executed + " awaiting settlement";
                    continue;
                }
                if (managed.Quantity != row.Quantity || !SameTerms(managed, row) || managed.Oco != row.Oco)
                    wait = "different account snapshot " + c.Name + " " + managed.Id;
                if (!c.Bracket || c.Triggered || c.Executed != 0 || remaining == 0 ||
                    (c.State != OrderState.Working && c.State != OrderState.Accepted))
                    wait = "closing transition " + c.Name + " " + c.State;
            }
            if (entryOrder != null && !Terminal(entryOrder.OrderState))
            {
                var managed = new OrderObservation(entryOrder);
                bool stale = entryTerminalState.HasValue || SawTerminal(managed) || VetoCancel(managed.State);
                if (stale || managed.Filled > filledQty) ObserveUnbound(managed, stale);
            }
            var h = entryOrder == null
                ? null : new OrderObservation(entryOrder);

            bool badHandle = h != null &&
                (BadDrillEntry(h) ||
                 (filledQty == 0 && string.IsNullOrWhiteSpace(h.Id)) ||
                 ((entryIds.Count != 0 ||
                   !string.IsNullOrEmpty(h.Id)) &&
                  !entryIds.Contains(h.Id)));

            if (badHandle)
                wait = "entry identity unresolved";
            bool entryRefreshed = entryVisible &&
                !(pType == 4 &&
                  drillEntries.Exists(r =>
                      object.ReferenceEquals(entrySeen.Order, r)) &&
                  unbound.Exists(a =>
                      a.Name == entryName && a.RequireRefresh &&
                      (BadDrillEntry(a) ||
                       (entryIds.Count != 0 &&
                        !entryIds.Contains(a.Id))))) &&
                !BadDrillEntry(entrySeen) && !badHandle &&
                entrySeen.Type == OrderType.Market &&
                entryOrder.OrderType == OrderType.Market &&
                (entryIds.Count == 0 || (entryIds.Contains(entrySeen.Id) && entryIds.Contains(entryOrder.OrderId))) &&
                EntrySettled(entrySeen.State, entrySeen.Filled) &&
                EntrySettled(entryOrder.OrderState, entryOrder.Filled);
            if (pType != 4 && (!OrdinaryViews(entrySeen, visible) || !PairsAgree(tradeBooked) ||
                (provisionalClosed != 0 && !pen && !entryVisible)))
                wait = "inconsistent trade evidence";
            while (evidenceNotes.Count != 0)
                Note(evidenceNotes.Dequeue());
            unbound.RemoveAll(item => (!item.RequireRefresh || item.Name == entryName || wait == null) &&
                ObservationResolved(item, entryRefreshed, visible));
            // A pending FPX must not mask an independent bracket shortage. Retained
            // evidence is always a veto even when inspection can safely continue.
            inspect = wait == null && !entryGap;
            if (unbound.Count != 0)
            {
                OrderObservation first = unbound[0];
                wait = "unresolved account evidence " + first.Name + " " + first.Id + " " + first.State +
                    " filled " + first.Filled + ", reconcile order identity and executions";
                if (attempt == null || unbound.Exists(a => a.Name != attempt.Name)) inspect = false;
            }
            if (wait != null)
            {
                Change(ref lastClosing, "waiting: " + wait);
                if (Expired(closingAge, SettleSeconds)) Hold("closing operation unresolved for 15 seconds: " + wait);
            }
            else
            {
                if (closingAge.IsRunning) Change(ref lastClosing, "closing updates reconciled");
                closingAge.Reset();
            }
            bool siblings = SiblingsResolved();
            accounted = inspect && unbound.Count == 0 && entryVisible && visible.Count == closes.Count;
            if (pex) ExitDecision(attempt.Ignored && !attempt.Acknowledged ? "submission uncertain, awaiting " +
                attempt.Name + " acknowledgement" : "waiting for " + attempt.Name);
            else if (wait != null) ExitDecision("waiting for " + wait);
            else if (!siblings) ExitDecision("waiting for OCO sibling reconciliation");
            else if (entryGap) ExitDecision("waiting for reported entry fills");
            return inspect && !pex && siblings && unbound.Count == 0;
        }

        private bool AtPrice(double a, double b)
        {
            return Finite(a) && Finite(b) && a > 0 && b > 0 &&
                a == b;
        }

        // Match quantities as a multiset, so two stops cannot both claim the same entry fill.
        private bool Allocate(int[] available, bool stop, double price, int qty)
        {
            for (int i = 0; i < lots.Count && qty > 0; ++i)
            {
                if (!AtPrice(price, stop ? lots[i].Stop : lots[i].Target)) continue;
                int take = Math.Min(available[i], qty);
                available[i] -= take;
                qty -= take;
            }
            return qty == 0;
        }

        // The numbers behind the last coverage text, so an unchanged coverage is not formatted again.
        private string coverageText;
        private int coverageStops, coverageOpen, coverageTargets, coverageCondition;

        private bool ProtectionSafe(int remaining, bool observeOnly = false, double? quote = null)
        {
            int[] available = new int[lots.Count];
            for (int i = 0; i < lots.Count; ++i) available[i] = lots[i].Qty;
            // An execution may receive price improvement or slip. Identify its bracket by the order price.
            bool dangerous = false;
            int unattributed = 0;
            foreach (ClosingFill f in realized)
            {
                Order o = f.Close.Order;
                if (f.Close.Name == "Stop loss" && !Allocate(available, true, o.StopPrice, f.Qty)) dangerous = true;
                if (f.Close.Name == "Profit target" && !Allocate(available, false, o.LimitPrice, f.Qty)) dangerous = true;
                if (!f.Close.Bracket) unattributed += f.Qty;
            }
            // An FPX has no per-entry lot link. Only interchangeable surviving brackets admit
            // a unique risk result. Never assume FIFO across distinct fill prices.
            if (unattributed > 0)
            {
                Lot basis = null;
                for (int i = 0; i < lots.Count; ++i)
                {
                    if (available[i] == 0) continue;
                    if (basis == null) basis = lots[i];
                    else if (basis.Stop != lots[i].Stop || (pTg > 0 && basis.Target != lots[i].Target))
                    {
                        Change(ref lastCoverage, "partial close lot allocation unresolved, " + remaining + " exposed");
                        if (Expired(cleanupAge, SettleSeconds)) Hold(lastCoverage);
                        protectionAge.Reset();
                        return false;
                    }
                }
                if (basis == null || !Allocate(available, true, basis.Stop, unattributed)) dangerous = true;
            }
            int[] targets = (int[])available.Clone();
            int covered = 0, offered = 0;
            double market = quote ?? (pSide > 0 ? GetCurrentBid() : GetCurrentAsk());
            bool pendingClose = false;
            foreach (CloseState c in closes)
            {
                if (pex && c == attempt && !c.Settled) continue;
                var leg = new OrderObservation(c.Order);
                // The account monitor may be busy. Check even a previously settled
                // cancellation before allowing an emergency exit or a retry.
                if (DrillLegConflict(c, leg) || (c.Settled && (leg.State != c.State || leg.Filled != c.Executed)))
                {
                    ObserveUnbound(leg, true);
                    dangerous = true;
                    continue;
                }
                if (c.Settled) continue;
                if (Terminal(leg.State) || leg.Filled > c.Executed)
                {
                    ObserveUnbound(leg);
                    dangerous = true;
                    continue;
                }
                int q = leg.Quantity - leg.Filled;
                if (leg.State != c.State || leg.Filled != c.Executed || q <= 0 || q > remaining ||
                    leg.Action != RequiredAction(false) || leg.Signal != entryName ||
                    leg.Instrument != Instrument || !Finite(market) || market <= 0)
                {
                    dangerous = true;
                    continue;
                }
                if (c.Name == "Profit target")
                {
                    if (leg.Type != OrderType.Limit || !Allocate(targets, false, leg.Limit, q)) dangerous = true;
                    if (pSide * (market - leg.Limit) >= 0)
                    {
                        pendingClose = true;
                        if (pType != 4 && provisionalClosed != 0) ConfirmReduction();
                    }
                    offered += q;
                    continue;
                }
                if (c.Name != "Stop loss" || leg.Type != OrderType.StopMarket ||
                    !Allocate(available, true, leg.Stop, q))
                {
                    dangerous = true;
                    continue;
                }
                if (pSide * (market - leg.Stop) <= 0)
                {
                    c.Triggered = true;
                    pendingClose = true;
                    continue;
                }
                covered += q;
            }
            dangerous |= covered > remaining || offered > remaining || pendingClose;
            if (dangerous) ClosingReady(remaining, out _, out _, true);
            int condition = dangerous ? 0 : covered == remaining ? 1 : 2;
            // A new trade clears lastCoverage and a lot warning replaces it. Both must format and log again.
            if (lastCoverage == null || !object.ReferenceEquals(lastCoverage, coverageText) || condition != coverageCondition ||
                covered != coverageStops || remaining != coverageOpen || offered != coverageTargets)
            {
                Change(ref lastCoverage, string.Format(Inv, "stop coverage {0}/{1}, targets {2}, {3}", covered, remaining, offered,
                    condition == 0 ? "unsafe or closing" : condition == 1 ? "protected" : "shortage"));
                coverageText = lastCoverage;
                coverageCondition = condition;
                coverageStops = covered;
                coverageOpen = remaining;
                coverageTargets = offered;
            }
            if (dangerous || covered == remaining)
            {
                protectionAge.Reset();
                if (!dangerous) { cleanupAge.Reset(); return !observeOnly; }
                if (Expired(cleanupAge, SettleSeconds)) Hold("dangerous or excess closing orders: " + lastCoverage);
                ExitDecision("blocked by " + lastCoverage);
                return false;
            }
            bool unresolved = Expired(cleanupAge, SettleSeconds);
            if (!Expired(protectionAge, SettleSeconds))
            {
                if (unresolved) Hold("protection unresolved for 15 seconds, " + lastCoverage);
                ExitDecision("waiting for protection or OCO settlement");
                return false;
            }
            Hold("confirmed stop shortage for 15 seconds: " + lastCoverage);
            WantExit("missing protection");
            return !observeOnly;
        }

        private bool PlatformWindow(DateTime? at = null)
        {
            if (IsExitOnSessionCloseStrategy &&
                ExitOnSessionCloseSeconds > 0 &&
                (at ?? ChicagoNow()) >=
                    liveSessionEnd.AddSeconds(-ExitOnSessionCloseSeconds))
                sessionHandedOff = true;
            return sessionHandedOff;
        }

        private void TrySubmitExit(int remaining)
        {
            exitBeginTs = Stopwatch.GetTimestamp();
            exitReturnTs = 0;
            if (manualHold || platformRecovery || ownershipLost || disconnected || !Connected() || !liveStarted || terminating ||
                !markerInstalled || instanceLock == null || !entryActive || !recoveryRequired ||
                pendingSignal != entryName || pen || pex || remaining <= 0)
            {
                ExitDecision("blocked, recovery or ownership unresolved");
                return;
            }
            int requests = 0;
            foreach (CloseState c in closes)
                if (c.Requested > 0 && (++requests >= 2 || !c.Settled))
                    return;
            if (retryAge.IsRunning && retryAge.Elapsed.TotalSeconds < OrderSeconds)
            {
                ExitDecision("waiting for 30 second refusal interval");
                return;
            }
            if (PlatformWindow())
            {
                ExitDecision("withheld for platform session close");
                Hold("session liquidation window reached, verify platform close");
                return;
            }
            // The pre-entry record covers every exit. No new state write is needed.
            string exitName = "FPX" + (exitAttempt + 1).ToString(Inv) + "_" + entryName;
            ExitDecision("checking " + exitName + " qty " + remaining + " signed " + (pSide * remaining), true);
            bool inspect, accounted;
            if (!ExposureAgrees() || !ClosingReady(remaining, out inspect, out accounted) || !ProtectionSafe(remaining))
            {
                ClosingReady(remaining, out _, out _, true);
                ExitDecision("withheld on final exposure or closing-order check");
                return;
            }
            CloseState sent;
            DateTime sentAt;
            double barLag = double.NaN;
            using (var gate = OrderGate())
            {
                double quote;
                if (gate == null || !ExposureAgrees() || !ClosingReady(remaining, out inspect, out accounted) ||
                    !ProtectionSafe(remaining) || !Connected() || PlatformWindow() ||
                    !ClosingReady(remaining, out inspect, out accounted) || !ExposureAgrees() ||
                    !Connected() || PlatformWindow() ||
                    !ProtectionSafe(remaining, false, quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk()) ||
                    DrillCashVeto() ||
                    // After the clock query inspect all three views, even on contention.
                    (PlatformWindow(sentAt = ChicagoNow()) | DrillCashVeto() |
                     !ExposureAgrees(true) |
                     !ClosingReady(remaining, out inspect, out accounted, true) |
                     !ProtectionSafe(remaining, false, quote)) || !Connected() ||
                    (pType == 4 &&
                     closes.Exists(c => c.Bracket && !c.Settled) &&
                     (!ProtectionSafe(remaining, false,
                          quote = pSide > 0 ? GetCurrentBid() : GetCurrentAsk()) |
                      PlatformWindow(sentAt = ChicagoNow()) | DrillCashVeto() |
                      !ExposureAgrees(true) |
                      !ClosingReady(remaining, out inspect, out accounted, true) |
                      !ProtectionSafe(remaining, false, quote))) || !Connected() ||
                    (pType == 4 &&
                     ((closes.Exists(c => c.Bracket && !c.Settled) &&
                       (!ProtectionSafe(remaining) |
                        !ExposureAgrees(true) |
                        !ClosingReady(remaining, out inspect,
                            out accounted, true))) ||
                      PlatformWindow(sentAt = ChicagoNow()) ||
                      !Connected() ||
                      DrillCashVeto() ||
                      (closes.Exists(c => c.Bracket && !c.Settled) &&
                       !ProtectionSafe(remaining)) ||
                      !Connected() ||
                      (DrillCashVeto() | !ExposureAgrees(true) |
                       !InspectClosing(remaining, out inspect,
                           out accounted, true, false)) ||
                      PlatformWindow(sentAt = ChicagoNow()))) ||
                    (pType == 4 ? (closeHint || drillInvalidEvent) :
                        !DispatchSafe(remaining, false, out sentAt)) ||
                    PlatformWindow(sentAt = ChicagoNow()) ||
                    remaining != filledQty - exitQty || platformRecovery || ownershipLost || disconnected ||
                    !markerInstalled || instanceLock == null || !entryActive || !recoveryRequired ||
                    pendingSignal != entryName || manualHold || connectionCheck != ConnectionCheck.Complete ||
                    terminating || !liveStarted || !validated || watchAgain || pen || pex)
                {
                    ClosingReady(remaining, out _, out _, true);
                    ExitDecision("withheld on final exposure or closing-order check");
                    return;
                }
                ++exitAttempt;
                sent = new CloseState {
                    Name = exitName,
                    Requested = remaining,
                    Sent = sentAt
                };
                TelExitQuote(sent, quote);
                closes.Add(sent);
                attempt = sent;
                pex = true;
                exitAlarmed = false;
                exitAge.Restart();
                retryAge.Reset();
                try
                {
                    exitDispatchTs = Stopwatch.GetTimestamp();
                    Order placed = pSide > 0 ? ExitLong(0, remaining, sent.Name, entryName)
                                             : ExitShort(0, remaining, sent.Name, entryName);
                    exitReturnTs = Stopwatch.GetTimestamp();
                    if (pType != 4 && placed != null)
                    {
                        var first = new OrderObservation(placed);
                        KeepView(first);
                        if (first.Type != OrderType.Market || first.Name != sent.Name ||
                            first.Signal != entryName || first.Action != RequiredAction(false) ||
                            first.Quantity != remaining || first.Instrument != Instrument)
                            Dispute();
                    }
                    FreezeCloseFills(placed);
                    CaptureCallbackViews();
                    barLag = BarLag();
                    if (placed == null)
                    {
                        sent.Ignored = true;
                        Note(sent.Name + " returned null, requires terminal acknowledgement and executions");
                        if (sent.Order == null) Hold(sent.Name + " returned no order, exit still wanted");
                    }
                    else
                    {
                        if (placed.Name != sent.Name || placed.FromEntrySignal != entryName || placed.Quantity != remaining ||
                            placed.OrderType != OrderType.Market ||
                            placed.Instrument != Instrument || !ExpectedAction(placed, false) ||
                            (sent.Order != null && !Matches(sent, placed))) LoseOwnership("conflicting return for " + sent.Name);
                        else if (sent.Order == null) Remember(sent, placed, placed.OrderId);
                        else if (!sent.References.Exists(r =>
                                     object.ReferenceEquals(r, placed)))
                        {
                            sent.ReturnOnly = placed;
                            sent.References.Add(placed);
                        }
                        Note(sent.Name + " returned order " + placed.OrderId);
                    }
                }
                catch (Exception e)
                {
                    CaptureBoundary();
                    Hold(sent.Name + " submission uncertain: " + e.Message);
                }
            }
            // The gate is free again. Only a call that returned has a duration.
            if (exitReturnTs != 0)
                Note("waiting: exit timing ms " + (barEnterTs == 0 ? "" : string.Format(Inv, "barToExit={0:F1} ",
                    ElapsedMs(barEnterTs, exitBeginTs))) + string.Format(Inv, "prep={0:F1} exitCall={1:F1}",
                    ElapsedMs(exitBeginTs, exitDispatchTs), ElapsedMs(exitDispatchTs, exitReturnTs)) +
                    (Finite(barLag) ? string.Format(Inv, " barLag={0:F1}", barLag) : ""));
        }

        private void LiveWatch(bool timerSample)
        {
            FreezeCloseFills();
            CaptureCallbackViews();
            CheckManualSwitch();
            FlushCashLog();
            bool connected = Connected();
            if (!connected && !disconnected) ConnectionLost("order or price connection unavailable");
            FlushHold();
            if (!held) ValidateMffu(botDate, ChicagoNow());
            if (botDate < lastEodDate) Hold("trading date precedes saved reconciliation");
            if (!entryActive)
            {
                var read = new EvidenceRead();
                if (!ExposureAgrees(read: read) || !AccountFlat(read))
                {
                    if (read.Contended) FlushHold();
                    else LoseOwnership("unexpected exposure or order while idle");
                    return;
                }
                CheckCommissions();
                if (feeConflict) return;
                if (validated && stateOk && !held &&
                    !awaitingCash && !recoveryRequired)
                {
                    if (!IdleHistory(false, !authorizedOnly, out bool contended))
                    {
                        if (!contended) Hold("unexplained account history");
                        else FlushHold();
                    }
                    double value = ReadCash();
                    if (!IdleCashMatches(value, read))
                    {
                        if (read.Contended) FlushHold();
                        else Hold("unexplained cash difference, reconcile account history");
                    }
                }
                if (awaitingCash && Expired(cashAge, CashSeconds)) Hold("cash unavailable for 60 seconds");
                if (!held && connected && (awaitingCash || botDate != lastEodDate)) Reconcile(botDate);
                return;
            }

            if (pType == 4 && !SameDrillSetup())
            {
                feeConflict = true;
                Hold("drill settings changed");
            }

            if (pType != 4 && drillInvalidEvent) Hold("incomplete account evidence");
            PlatformWindow();
            ApplyExecutions();
            if (interruptedEntry || (disconnected && pen)) WantExit("entry interrupted by connection loss");
            int remaining = filledQty - exitQty;
            if (pType == 4 && (remaining > 0 || filledQty == 0)) DrillCashVeto();
            if (remaining > 0 && ChicagoNow() >= liveSessionEnd)
            {
                sessionHandedOff = true;
                Hold("position survived platform session close: " + remaining + " micros, reconcile immediately");
            }
            // An adapter failure reading fees cannot disable supervision of known exposure.
            try { CheckCommissions(); }
            catch (Exception e)
            {
                lock (holdLock) feeConflict = true;
                Hold("execution fees unavailable, reconcile manually: " + e.Message);
            }
            if (pen && entryTerminalFilled < 0 && ChicagoNow() >= liveEntryCutoff)
                WantExit("pending entry reached cutoff CT " + liveEntryCutoff.ToString("s", Inv));
            DateTime now = ChicagoNow();
            if (EnforceTier1NewsBlackout && Tier1Window(now, false, out _))
                WantExit("MFFU Tier-1 news blackout", true);
            if ((pType != 4 || filledQty > 0) && now >= liveExitDeadline)
                WantExit("scheduled CT deadline " +
                    liveExitDeadline.ToString("s", Inv), true);
            if (pen && !entryAlarmed && entryAge.Elapsed.TotalSeconds >= OrderSeconds)
            {
                entryAlarmed = true;
                Note("entry unresolved at 30 seconds: " + entryName + " terminal=" + entryTerminalFilled + " executions=" + filledQty);
                Hold("entry cancellation or execution unresolved for 30 seconds");
            }
            if (pex && !exitAlarmed && exitAge.Elapsed.TotalSeconds >= OrderSeconds)
            {
                exitAlarmed = true;
                Note(attempt.Name + " unresolved at 30 seconds, terminal=" + attempt.TerminalQty + " executions=" + attempt.Executed);
                Hold(attempt.Name + " unresolved for 30 seconds, check exposure");
            }
            bool agree = ExposureAgrees();
            bool inspect, accounted;
            bool clear = ClosingReady(remaining, out inspect, out accounted);
            if (pType != 4 && provisionalClosed != 0 &&
                (!clear || !accounted || !agree || !connected || disconnected || watchAgain))
                agreeingTimers = 0;
            if (connected && disconnected) AuditReconnect(clear && agree && accounted && !ownershipLost && !platformRecovery);
            if (pen && entryTerminalFilled < 0 && (exitWanted || entryAlarmed || (filledQty > 0 && remaining == 0)))
            {
                if (connected && !disconnected && !platformRecovery && !ownershipLost) RequestEntryCancellation();
                if (watchAgain) return; // synchronous cancellation changed the ledger
            }
            if (!pen && remaining == 0 && pending.Count == 0 && !tradeBooked) BookTrade();
            if (tradeBooked)
            {
                if (Expired(cashAge, CashSeconds))
                {
                    if (filledQty > 0 && authorizedFee < 0 && !Finite(expectedNetCash) &&
                        clear && agree && AccountFlat())
                    {
                        if (!calibrationFlatNoted)
                        {
                            calibrationFlatNoted = true;
                            Note("calibration trade flat and orders settled, manual cash reconciliation still required");
                        }
                        return;
                    }
                    Hold(filledQty > 0 && Math.Abs(expectedNetCash - preCash) <= 0.005 ?
                        "zero-net trade unconfirmed for 60 seconds, reconcile cash and orders manually" :
                        "trade cash or cleanup unconfirmed for 60 seconds");
                }
                if (clear && agree && CanCommit() && AccountFlat()) ConfirmTrade();
                else ExitDecision("awaiting flat account, closing orders and executions");
                return;
            }
            if (!inspect || !agree || !connected || remaining == 0 || ownershipLost || platformRecovery || disconnected)
            {
                if (pType != 4 && !pex)
                    SampleOrdinaryStops();
                protectionAge.Reset();
                if (remaining == 0) cleanupAge.Reset();
                else if (Expired(cleanupAge, SettleSeconds))
                    Hold("protection unverified for 15 seconds with open exposure, check closing orders and connection");
                if (!agree || !connected || ownershipLost || platformRecovery || disconnected) ExitDecision("waiting for ownership or platform recovery");
                else if (pen) ExitDecision("waiting for entry reconciliation");
                return;
            }
            bool safe = ProtectionSafe(remaining, !clear);
            if (pType != 4 && provisionalClosed != 0)
            {
                // Count at most one sample per five-second WatchTick dispatch.
                // Bars, callbacks and synchronous reruns can veto but never count.
                if (!safe || !clear || !accounted || watchAgain || positionDisagreed || CloseEvidence())
                    agreeingTimers = 0;
                else if (timerSample && ++agreeingTimers >= 2)
                    provisionalClosed = agreeingTimers = 0;
            }
            if (!safe || !clear || !exitWanted || (pType != 4 && provisionalClosed != 0)) return;
            if (pen)
            {
                ExitDecision("waiting for entry cancellation and executions");
                RequestEntryCancellation();
                return;
            }
            TrySubmitExit(remaining);
        }

        // Never nest decisions inside a synchronous order call. Its callbacks update the ledger
        // immediately and request another pass before control returns to the dispatcher.
        private bool SafeWatch() => RunWatch(false);

        private bool RunWatch(bool timerSample)
        {
            if (!WorkersAvailable() || !EnterLedger()) return false;
            try { return SafeWatchCore(timerSample); }
            finally { LeaveLedger(); }
        }

        private bool SafeWatchCore(bool timerSample)
        {
            if (BacktestChain || State != State.Realtime || !liveStarted || terminating || (!validated && !manualHold)) return false;
            if (watching) { watchAgain = true; return false; }
            watching = true;
            // A nested callback can contradict an earlier read in this same audit.
            if (pType != 4) positionDisagreed = false;
            try
            {
                if (submittingEntry)
                {
                    watchAgain = true;
                    bool inspect, accounted;
                    if (entryActive && validated)
                    {
                        if (pType == 4)
                        {
                            DrillCashVeto();
                            CaptureDrillViews();
                        }
                        ClosingReady(filledQty - exitQty, out inspect, out accounted);
                    }
                    return false;
                }
                FlushHold();
                do
                {
                    watchAgain = false;
                    try { LiveWatch(timerSample); }
                    finally { ReleaseDeferredNotes("exit"); }
                    timerSample = false;
                }
                while (watchAgain && liveStarted && !terminating);
                if (ChartControl != null) ShowStatus();
                lastAuditUtc = DateTime.UtcNow;
                return true;
            }
            catch (Exception e)
            {
                if (pType != 4) agreeingTimers = 0;
                if (submittingEntry) LoseOwnership("entry observation failed: " + e.Message);
                else Hold("watchdog error: " + e.Message);
                return false;
            }
            finally
            {
                watching = false;
                // The news deadline must dispatch before telemetry does any I/O.
                TelFlushSafety();
            }
        }

        private string SavedLoss()
        {
            return "connection lost, orders " + deferredStatus +
                ", prices " + deferredPriceStatus;
        }

        private void WatchTick(object token)
        {
            WatchRun current = (WatchRun)token;
            if (terminating || run != current) return;
            try
            {
                // Only the first timer tick settles a conflicting update. Bar and callback audits do not.
                if (connectionCheck != ConnectionCheck.Complete)
                {
                    lock (holdLock)
                    {
                        if (terminating || run != current || current.Checking)
                            return;

                        current.Checking = true;
                    }

                    bool up;
                    try { up = Connected(); }
                    catch (Exception) { up = false; }

                    lock (holdLock)
                    {
                        if (terminating || run != current) return;

                        bool pendingUpdate =
                            connectionCheck == ConnectionCheck.Deferred;

                        if (!up)
                            ConnectionLost(pendingUpdate
                                ? SavedLoss()
                                : "order or price connection unavailable");
                        else if (pendingUpdate && !disconnected)
                            faultLog.Enqueue(
                                "connection confirmed, deferred update cleared");

                        connectionCheck = ConnectionCheck.Complete;
                    }
                }
                CheckManualSwitch(true);
                if (System.Threading.Interlocked.Exchange(ref current.Queued, 1) != 0) return;
                TriggerCustomEvent(unused =>
                {
                    try
                    {
                        if (terminating || run != current || State != State.Realtime) return;
                        DateTime dispatch = DateTime.UtcNow;
                        bool success = RunWatch(true);
                        if (!terminating && run == current)
                            File.WriteAllText(statePath + ".heartbeat", string.Format(Inv,
                                "dispatchUtc={0:O}\nlastCompletedAuditUtc={1:O}\ncompleted={2}\nheld={3}\n",
                                dispatch, lastAuditUtc, success, held) +
                                "run=" + runId + "\nmanualHold=" + manualHold + "\nstateOk=" + stateOk +
                                "\nvalidated=" + validated + "\nrecoveryRequired=" + recoveryRequired + "\n");
                    }
                    catch (Exception e) { Hold("watchdog heartbeat: " + e.Message); }
                    finally { System.Threading.Interlocked.Exchange(ref current.Queued, 0); }
                }, 0, null);
            }
            catch (Exception e)
            {
                if (!terminating && run == current) LatchFromWorker("watchdog dispatch: " + e.Message);
                System.Threading.Interlocked.Exchange(ref current.Queued, 0);
            }
        }

        private bool Connected()
        {
            bool up;
            try { up = BoundServicesUp(); }
            catch (Exception) { up = false; }

            if (!up && liveStarted && !terminating && !BacktestChain &&
                connectionCheck == ConnectionCheck.Complete &&
                !disconnected)
                ConnectionLost("order or price connection unavailable");

            return up;
        }

        private bool BoundServicesUp()
        {
            return liveAccount != null && liveConnection != null && object.ReferenceEquals(Account, liveAccount) &&
                object.ReferenceEquals(Account.Connection, liveConnection) &&
                liveConnection.Status == ConnectionStatus.Connected && liveConnection.PriceStatus == ConnectionStatus.Connected;
        }

        protected override void OnConnectionStatusUpdate(ConnectionStatusEventArgs update)
        {
            System.Threading.Interlocked.Increment(ref publishing);
            try { OnConnectionStatusUpdateCore(update); }
            finally { System.Threading.Interlocked.Decrement(ref publishing); }
        }

        private void OnConnectionStatusUpdateCore(ConnectionStatusEventArgs update)
        {
            if (BacktestChain || !liveStarted || terminating || update == null || State != State.Realtime) return;
            if (liveConnection == null || !object.ReferenceEquals(update.Connection, liveConnection)) return;
            ConnectionStatus? status = null, priceStatus = null;
            bool up = false;

            try
            {
                status = liveConnection.Status;
                priceStatus = liveConnection.PriceStatus;

                up = status == ConnectionStatus.Connected &&
                    priceStatus == ConnectionStatus.Connected &&
                    object.ReferenceEquals(Account, liveAccount) &&
                    object.ReferenceEquals(
                        Account.Connection, liveConnection);
            }
            catch (Exception) { }
            bool lost = update.Status != ConnectionStatus.Connected || update.PriceStatus != ConnectionStatus.Connected;
            lock (holdLock)
            {
                if (terminating) return;
                bool defer = up && !disconnected &&
                    connectionCheck != ConnectionCheck.Complete &&
                    (run == null || !run.Checking) &&
                    update.Status == ConnectionStatus.Connecting &&
                    update.PriceStatus == ConnectionStatus.Connecting;
                if (defer)
                {
                    deferredStatus = update.Status;
                    deferredPriceStatus = update.PriceStatus;
                    connectionCheck = ConnectionCheck.Deferred;
                }
                else if (lost)
                    ConnectionLost("connection lost, orders " + update.Status + ", prices " + update.PriceStatus);
                else if (!up)
                    ConnectionLost("order or price connection unavailable");
                faultLog.Enqueue("connection update Status=" + update.Status + ", PriceStatus=" + update.PriceStatus +
                    ", PreviousStatus=" + update.PreviousStatus + ", PreviousPriceStatus=" + update.PreviousPriceStatus +
                    ", live Status=" + (status?.ToString() ?? "?") +
                    ", live PriceStatus=" + (priceStatus?.ToString() ?? "?") +
                    ", deferred=" + defer);

                if (!up || lost || !disconnected) return;
                lock (cashLock)
                {
                    if (terminating || reconnectGeneration == lossGeneration) return;
                    TelQueueSafety("RECONNECT", "ServicesUp");
                    reconnectGeneration = lossGeneration;
                    reconnectCash = eventCash;
                    freshOrder = freshPosition = changedCash = false;
                }
            }
        }

        private void ConnectionLost(string reason)
        {
            lock (holdLock)
            lock (cashLock)
            {
                if (terminating) return;
                if (!disconnected || reconnectGeneration != 0) TelQueueSafety("DISCONNECT", "ServicesDown");
                disconnected = true;
                interruptedEntry |= entryActive && pen;
                ++lossGeneration;
                reconnectGeneration = 0;
                freshOrder = freshPosition = changedCash = false;
                LatchFromWorker(reason + ", reconcile orders, fills, positions and cash manually before restart");
            }
        }

        // Diagnostic evidence only. The portable callbacks do not certify completion of the
        // provider replay. A fill can be missing from BOTH histories. Never clear disconnected
        // on this instance, even when every visible row agrees. Keep the durable marker.
        private void AuditReconnect(bool viewsAgree)
        {
            string evidence;
            bool fresh;
            lock (holdLock)
            lock (cashLock)
            {
                fresh = reconnectGeneration == lossGeneration && freshOrder && freshPosition && changedCash;
                evidence = "reconnect " + reconnectGeneration + ", new order callback=" + freshOrder +
                    ", position callback=" + freshPosition + ", changed cash=" + changedCash;
            }
            if (!fresh || !viewsAgree)
            {
                Change(ref lastRecovery, evidence + ", matching views=" + viewsAgree + ", manual reconciliation required");
                return;
            }
            var ids = new HashSet<string>(StringComparer.Ordinal);
            bool consistent = true;
            var rows = Account.Executions;
            if (!TryRead(rows, authorizedOnly ? -1 : 0)) { EvidenceBusy(); return; }
            try
            {
                foreach (Execution e in rows)
                {
                    Order o = e.Order;
                    if (!string.IsNullOrEmpty(e.ExecutionId) && beforeEntry.Contains(e.ExecutionId)) continue;
                    ExecutionStamp stamp;
                    if (o == null || string.IsNullOrEmpty(e.ExecutionId) || !ids.Add(e.ExecutionId) ||
                        !seenExecutions.TryGetValue(e.ExecutionId, out stamp) || !SameOrder(o, stamp.Order) ||
                        e.Quantity != stamp.Quantity || e.Price != stamp.Price || !e.Commission.Equals(stamp.Commission)) consistent = false;
                }
            }
            finally { System.Threading.Monitor.Exit(rows); }
            foreach (var pair in seenExecutions)
            {
                Order o = pair.Value.Order;
                if ((o.Name == entryName || o.FromEntrySignal == entryName || closes.Exists(c => Matches(c, o))) &&
                    !ids.Contains(pair.Key)) consistent = false;
            }
            if (!consistent || !Connected() || !ExposureAgrees())
            {
                Change(ref lastRecovery, "reconnect history or positions unresolved");
                return;
            }
            Change(ref lastRecovery, evidence + ", matching executions " + ids.Count +
                ", replay completion unverified, manual reconciliation required");
        }

        private static bool Terminal(OrderState state)
        {
            return state == OrderState.Cancelled || state == OrderState.Filled || state == OrderState.Rejected;
        }

        private static bool Expired(Stopwatch age, int seconds)
        {
            if (!age.IsRunning) age.Start();
            return age.Elapsed.TotalSeconds >= seconds;
        }

        private void Change(ref string previous, string message)
        {
            if (message == previous) return;
            previous = message;
            Note(message);
        }

        private void LoseOwnership(string reason)
        {
            lastInstalledCleanRecord = null;
            lock (holdLock)
            {
                if (!ownershipLost) TelQueueSafety("RECOVERY", "OwnershipLost");
                ownershipLost = true;
            }
            Hold(reason);
        }

        private void LatchFromWorker(string reason)
        {
            lock (holdLock)
            {
                if (!faults.Add(reason)) return;
                TelQueueSafety("HOLD", reason.Contains("lock contention")
                    ? "EvidenceContention" : (held ? "AdditionalFault" : "Latched"));
                if (held) faultLog.Enqueue("additional safety fault: " + reason);
                else
                {
                    holdReason = reason;
                    held = true;
                    faultLog.Enqueue("HOLD: " + reason + " (no new entries until restart)");
                }
            }
        }

        private void FlushHold()
        {
            string[] items;
            lock (holdLock)
            {
                LatchContention();
                if (faultLog.Count == 0) return;
                items = faultLog.ToArray();
                faultLog.Clear();
            }
            foreach (string line in items) Note(line);
            TelFlushSafety();
        }

        private void Hold(string reason)
        {
            LatchFromWorker(reason);
            FlushHold();
        }

        private bool ActiveContract(DateTime tradingDate)
        {
            MasterInstrument mi = Instrument.MasterInstrument;
            if (mi.InstrumentType != InstrumentType.Future) return true;
            DateTime best = DateTime.MinValue, month = DateTime.MinValue;
            foreach (Rollover r in mi.RolloverCollection)
                if (r.Date.Date <= tradingDate.Date && r.Date >= best) { best = r.Date; month = r.ContractMonth; }
            return best != DateTime.MinValue && month.Year == Instrument.Expiry.Year && month.Month == Instrument.Expiry.Month;
        }

        // ---------- TELEMETRY_V1: write-only observations, never evidence for a trading decision ----------
        // The strategy files must each compile on their own. Keep the wire writer identical.
        private volatile bool telReady, telSessionLogged;
        private double telSignalPrice, telRoomBefore, telYardstick, telExpectedValue;
        private double telMfeTicks, telMaeTicks, telHigh, telLow;
        private DateTime telSubmitUtc, telFirstFillUtc, telLastFillUtc, telExitUtc;
        private int telEntryFillCount, telExpectedQty, telTrades, telBlocked, telHolds;
        private double telRoomStart, telDayYardstick, telOpeningWidth;
        private HashSet<string> telSeen;

        // Keep gaps across historical preload and live reconciliation. An incomplete
        // bucket can be noticed at its boundary and again when the next bucket starts.
        private bool telBarGapsPending;
        // Gaps can arrive before the first reconciliation, including during a prior-day rollover.
        private DateTime telEarlyGapDate;
        private int telEarlyGaps;
        private DateTime telVorbGapDate;
        private int telVorbGapMinute;
        private readonly HashSet<int> telVbGapMinutes = new HashSet<int>();

        private void TelVorbGap()
        {
            try
            {
                if (BacktestChain || shortened || telVorbGapDate == vDate) return;
                telVorbGapDate = vDate;
                telVorbGapMinute = lastCashMinute + 1;
                TelBarGap(2, vDate, telVorbGapMinute);
            }
            catch { }
        }

        private void TelVbGaps(int previousBucket, int previousCount, int elapsed)
        {
            try
            {
                if (BacktestChain) return;
                if (previousBucket < 0) telVbGapMinutes.Clear();
                if (shortened && vbDate == vDate) return;
                if (!vbValid)
                {
                    // A missing session open invalidates every decision on this date.
                    if (previousBucket < 0 && telVbGapMinutes.Add(0)) TelBarGap(3, vbDate, 0);
                    return;
                }
                if (previousBucket >= 0 && vbBucket > previousBucket)
                {
                    if (previousCount < VbBarMinutes) TelVbBucketGap(previousBucket);
                    for (int b = previousBucket + 1; b < vbBucket; ++b) TelVbBucketGap(b);
                }
                if (elapsed % VbBarMinutes == 0 && vbBucketCount < VbBarMinutes)
                    TelVbBucketGap(vbBucket);
            }
            catch { }
        }

        private void TelVbBucketGap(int bucket)
        {
            int minute = (CmeOpen + (bucket + 1) * VbBarMinutes) % 1440;
            if (minute >= VbWindowStart && minute <= VbLastEntry && minute < VbWindowEnd &&
                telVbGapMinutes.Add(minute)) TelBarGap(3, vbDate, minute);
        }

        private void TelFlushBarGaps()
        {
            try
            {
                if (!telBarGapsPending || !telReady || BacktestChain || State != State.Realtime ||
                    botDate == DateTime.MinValue) return;
                telBarGapsPending = false;
                if (telVorbGapDate == botDate) TelBarGap(2, botDate, telVorbGapMinute);
                if (vbDate == botDate)
                    foreach (int minute in telVbGapMinutes) TelBarGap(3, botDate, minute);
            }
            catch { }
        }

        // TELEMETRY_V1 requires a side. LONG is a placeholder for directionless gaps.
        private void TelBarGap(int type, DateTime date, int barMinute)
        {
            try
            {
                if (!telReady || State != State.Realtime) { telBarGapsPending = true; return; }
                string key = date.Ticks.ToString(Inv) + "/" + type.ToString(Inv) + "/" +
                    barMinute.ToString(Inv) + "/BarGap";
                if (telSeen == null) telSeen = new HashSet<string>(StringComparer.Ordinal);
                if (!telSeen.Add(key)) return;
                if (date == lastEodDate) ++telBlocked;
                else
                {
                    if (telEarlyGapDate != date) { telEarlyGapDate = date; telEarlyGaps = 0; }
                    ++telEarlyGaps;
                }
                TelEmit("signal_blocked", date, "slot", type == 2 ? "VORB" : "VBreak2",
                    "side", "LONG", "reason", "BarGap", "barMinute", barMinute, "signalPrice", null,
                    "yardstick", Finite(yardstick) ? (object)yardstick : null, "room", x - floorRel,
                    "dayPnl", dayPnl, "intendedQty", null, "cappedQty", 0);
            }
            catch { }
        }

        private readonly System.Collections.Concurrent.ConcurrentQueue<KeyValuePair<string, string>> telSafety =
            new System.Collections.Concurrent.ConcurrentQueue<KeyValuePair<string, string>>();
        private struct SignalLimit
        {
            public string Reason;
            public int Intended, Capped;
        }

        private sealed class SignalObservation
        {
            public int Type, Side, Intended;
            public DateTime Date, Bar;
            public double Price, Room, Yardstick, Pnl;
            public bool Submitted, Blocked;
            public readonly List<SignalLimit> Limits = new List<SignalLimit>(3);
        }
        private SignalObservation telSignal;

        private void TelStart()
        {
            try
            {
                if (BacktestChain || State != State.Realtime) return;
                telReady = true;
                TelNewSession(xi - dayPnl);
                TelFlushSafety();
                TelFlushBarGaps();
            }
            catch { }
        }

        // Only fixed labels and a validated strategy-generated signal may reach the string branch.
        // Do not forward account data, provider IDs, exception messages or free-form HOLD reasons.
        private void TelEmit(string name, DateTime date, params object[] fields)
        {
            try
            {
                if (!telReady || BacktestChain || State != State.Realtime || date == DateTime.MinValue) return;
                var b = new StringBuilder(640);
                b.Append("{\"v\":1,\"event\":\"").Append(name).Append("\",\"ts\":\"")
                    .Append(DateTime.UtcNow.ToString("O", Inv)).Append("\",\"tradingDate\":\"")
                    .Append(date.ToString("yyyy-MM-dd", Inv)).Append("\",\"bot\":\"FastFunded50K_MFFU\",\"build\":\"v3\"");
                for (int i = 0; i < fields.Length; i += 2)
                {
                    b.Append(",\"").Append((string)fields[i]).Append("\":");
                    object value = fields[i + 1];
                    if (value == null) b.Append("null");
                    else if (value is string label) b.Append('"').Append(label).Append('"');
                    else if (value is int count) b.Append(count.ToString(Inv));
                    else
                    {
                        double number = (double)value;
                        b.Append(Finite(number) ? number.ToString("0.#########", Inv) : "0");
                    }
                }
                string json = b.Append('}').ToString();
                Note("TELEMETRY_V1 " + json);
            }
            catch { }
        }

        private void TelNewSession(double openingProfit)
        {
            try
            {
                if (!telReady || BacktestChain) return;
                telSeen = new HashSet<string>(StringComparer.Ordinal);
                telTrades = telHolds = 0;
                telBlocked = telEarlyGapDate == lastEodDate ? telEarlyGaps : 0;
                telEarlyGaps = 0;
                telRoomStart = openingProfit - floorRel;
                telDayYardstick = yardstick;
                telOpeningWidth = vDate == botDate ? Math.Max(0, openingHigh - openingLow) : 0;
            }
            catch { }
        }

        private void TelEndSession(DateTime next)
        {
            try
            {
                if (!telReady || BacktestChain || next <= lastEodDate) return;
                TelEmit("session_eod", lastEodDate, "yardstick", telDayYardstick, "orWidthPts", telOpeningWidth,
                    "roomStart", telRoomStart, "roomEnd", Math.Min(xi, confirmedProfit) - floorRel,
                    "floorRel", floorRel, "confirmedProfit", confirmedProfit, "modelProfit", xi,
                    "driftUSD", confirmedProfit - xi, "dayPnl", dayPnl, "tradesCount", telTrades,
                    "blockedCount", telBlocked, "holdCount", telHolds);
            }
            catch { }
        }

        // Worker callbacks already publish faults for the strategy thread. Never print or do I/O
        // while publishing under the cash, manual-switch or HOLD locks.
        private void TelQueueSafety(string kind, string detail)
        {
            try
            {
                if (!BacktestChain && (telReady || kind == "HOLD"))
                    telSafety.Enqueue(new KeyValuePair<string, string>(kind, detail));
            }
            catch { }
        }

        private void TelFlushSafety()
        {
            try
            {
                if (!telReady || BacktestChain) return;
                while (telSafety.TryDequeue(out var item))
                {
                    if (item.Key == "HOLD") telHolds++;
                    TelEmit("safety_event", botDate, "kind", item.Key, "detail", item.Value);
                }
            }
            catch { }
        }

        private void TelResetTrade()
        {
            try
            {
                telSubmitUtc = telFirstFillUtc = telLastFillUtc = telExitUtc = DateTime.MinValue;
                telEntryFillCount = telExpectedQty = 0;
                telSignalPrice = telRoomBefore = telYardstick = telExpectedValue = 0;
                telMfeTicks = telMaeTicks = telHigh = telLow = 0;
                telNews = false;
            }
            catch { }
        }

        private void TelCapturePrice(int type)
        {
            try { telSignalPrice = telSignal != null ? telSignal.Price : type == 1 ? Closes[1][0] : Closes[0][0]; }
            catch { }
        }

        private void TelSubmit()
        {
            try
            {
                if (!telReady || BacktestChain) return;
                telSubmitUtc = DateTime.UtcNow;
                telRoomBefore = x - floorRel;
                telYardstick = yardstick;
                if (telSignal != null) telSignal.Submitted = true;
            }
            catch { }
        }

        // Sample only completed primary bars while exposed. Rebase extrema to the entry VWAP
        // as additional partial fills arrive. Include actual executions on intra-bar closes.
        private void TelObserve(double high, double low)
        {
            try
            {
                if (Finite(high) && high > 0) telHigh = Math.Max(telHigh, high);
                if (Finite(low) && low > 0) telLow = telLow == 0 ? low : Math.Min(telLow, low);
                if (TickSize <= 0 || telHigh <= 0 || telLow <= 0) return;
                telMfeTicks = Math.Max(0, pSide * ((pSide > 0 ? telHigh : telLow) - epx) / TickSize);
                telMaeTicks = Math.Max(0, pSide * (epx - (pSide > 0 ? telLow : telHigh)) / TickSize);
            }
            catch { }
        }

        private void TelBar()
        {
            try
            {
                if (!telReady || BacktestChain || State != State.Realtime) return;
                if (botDate == lastEodDate)
                {
                    telDayYardstick = yardstick;
                    if (vDate == botDate) telOpeningWidth = Math.Max(0, openingHigh - openingLow);
                }
                if (entryActive && filledQty > exitQty && !tradeBooked) TelObserve(Highs[0][0], Lows[0][0]);
            }
            catch { }
        }

        private void TelFill(DateTime time, double price, int quantity, CloseState closing, Order order)
        {
            try
            {
                if (!telReady || BacktestChain) return;
                DateTime utc = time.Kind == DateTimeKind.Utc ? time :
                    TimeZoneInfo.ConvertTimeToUtc(DateTime.SpecifyKind(time, DateTimeKind.Unspecified), barTimeZone);
                if (closing == null)
                {
                    if (++telEntryFillCount == 1 || utc < telFirstFillUtc) telFirstFillUtc = utc;
                    if (utc > telLastFillUtc) telLastFillUtc = utc;
                }
                else
                {
                    if (utc > telExitUtc) telExitUtc = utc;
                    // Use the specific OCO leg for split exits, or the bid/ask already validated
                    // by the dispatch path. Never query a quote or commission for telemetry.
                    OrderObservation terms = closing.Terms ?? closing.DrillTerms;
                    double expected = closing.Name == "Stop loss" ? (terms?.Stop ?? order.StopPrice) :
                        closing.Name == "Profit target" ? (terms?.Limit ?? order.LimitPrice) : closing.TelQuote;
                    if (Finite(expected) && expected > 0)
                    {
                        telExpectedValue += quantity * expected;
                        telExpectedQty += quantity;
                    }
                }
                TelObserve(price, price);
            }
            catch { }
        }

        private void TelTrade(double gross, double cost)
        {
            try
            {
                if (!telReady || BacktestChain || filledQty <= 0) return;
                telTrades++;
                double entry = entryValue / filledQty, exit = exitValue / filledQty;
                double signal = telSignalPrice > 0 && Finite(telSignalPrice) ? telSignalPrice : entry;
                // A weighted benchmark requires a captured price for every exit fill.
                double? expectedExit = telExpectedQty == filledQty && Finite(telExpectedValue)
                    ? telExpectedValue / filledQty : (double?)null;
                double? fees = reportedFees;
                if (VerifiedRoundTurn < 0 && !(Finite(reportedFees) && reportedFees > 0))
                    fees = null;
                else if (CashOnly || !Finite(reportedFees))
                    fees = VerifiedRoundTurn * filledQty;
                string reason = lastExitName == "Stop loss" ? "StopLoss" : lastExitName == "Profit target" ? "ProfitTarget" :
                    lastExitName == "Exit on session close" ? "SessionClose" : telNews ? "NewsFlatten" : "FPX";
                string signalId = System.Text.RegularExpressions.Regex.IsMatch(entryName ?? "",
                    @"\AFP[LS][0-9]+(?:_[0-9a-f]{32})?\z") ? entryName : (pSide > 0 ? "FPL" : "FPS");
                DateTime first = telFirstFillUtc == DateTime.MinValue ? telSubmitUtc : telFirstFillUtc;
                TelEmit("trade_complete", pendingTradingDate,
                    "slot", pType == 2 ? "VORB" : pType == 3 ? "VBreak2" : pType == 4 ? "Drill" : "Night",
                    "side", pSide > 0 ? "LONG" : "SHORT", "entrySignal", signalId,
                    "qtyRequested", pN, "qtyFilled", filledQty, "fillCount", telEntryFillCount,
                    "entrySpanMs", Math.Max(0, (telLastFillUtc - first).TotalMilliseconds),
                    "signalPrice", signal, "avgEntryPrice", entry, "entrySlipTicks", pSide * (entry - signal) / TickSize,
                    "exitReason", reason, "expectedExitPrice", expectedExit, "avgExitPrice", exit,
                    "exitSlipTicks", pSide * (expectedExit - exit) / TickSize,
                    "mfeTicks", telMfeTicks, "maeTicks", telMaeTicks, "grossUSD", gross, "actualFeeUSD", fees ?? -1,
                    "modeledFeeUSD", cost, "netActualUSD", gross - fees, "netModeledUSD", gross - cost,
                    "driftUSD", cost - fees, "holdSeconds", Math.Max(0, (telExitUtc - first).TotalSeconds),
                    "yardstick", telYardstick, "roomBefore", telRoomBefore, "stopTicks", pSt, "targetTicks", pTg);
            }
            catch { }
        }

        // Snapshot the unconstrained risk size even when an earlier gate vetoes sizing.
        // Only the existing strategy gates determine which limits were actually applied.
        private void TelBeginSignal(int type, int side, double nativeStop, DateTime date)
        {
            try
            {
                telSignal = null;
                if (!telReady || BacktestChain || State != State.Realtime || (type != 2 && type != 3)) return;
                var s = new SignalObservation { Type = type, Side = side, Date = date, Bar = Times[0][0],
                    Price = Closes[0][0], Room = x - floorRel, Yardstick = yardstick, Pnl = dayPnl };
                telSignal = s;
                double pv = Instrument.MasterInstrument.PointValue;
                double native = type == 2 ? nativeStop : side > 0 ? VbLongSL : VbShortSL;
                double share = type == 2 ? fShareOpen : fShareMid;
                double risk = Math.Min(native, Math.Floor(share * yardstick / TickSize + 1e-9)) * TickSize * pv;
                double size = Math.Floor((floorRel >= FloorLock ? fRiskFrac2 : fRiskFrac) * s.Room / risk);
                if (fMin1 && size < 1 && risk <= .20 * s.Room) size = 1;
                if (risk > 0 && Finite(risk)) s.Intended = (int)Math.Min(int.MaxValue, Math.Max(0, size));
            }
            catch { }
        }

        private void TelLimit(string reason, double capped = 0, double intended = -1)
        {
            try
            {
                var s = telSignal;
                if (s == null || BacktestChain) return;
                foreach (var prior in s.Limits) if (prior.Reason == reason) return;
                if (capped <= 0) s.Blocked = true;
                s.Limits.Add(new SignalLimit { Reason = reason, Intended = intended < 0 ? s.Intended : (int)intended,
                    Capped = (int)Math.Max(0, capped) });
            }
            catch { }
        }

        private void TelSize(double size, double roomLimit)
        {
            try
            {
                if (telSignal == null || BacktestChain) return;
                if (telSignal.Intended > MaxMicros) TelLimit("MaxMicrosCap", MaxMicros);
                if (size < 1 || roomLimit < 1) TelLimit("FloorCap", 0, size);
                else if (roomLimit < size) TelLimit("FloorCap", roomLimit, size);
            }
            catch { }
        }

        // Defer diagnostics until any managed order call has returned. A cap can coexist
        // with a subsequent veto. Deduplicate by session, slot, bar and reason, not side.
        private void TelEndSignal()
        {
            try
            {
                var s = telSignal;
                if (s == null || BacktestChain) return;
                if (!s.Submitted && !s.Blocked)
                    TelLimit(held || manualHold ? "HoldActive" : status == "REPLACE" || status == "STUCK" ?
                        "AbandonBelowRoom" : status == "FAILED" ? "FloorCap" :
                        (authorizedOnly || DrillOnly) ? "DrillOnly" : "Other");
                telSignal = null;
                foreach (var limit in s.Limits)
                {
                    string key = s.Date.Ticks.ToString(Inv) + "/" + s.Type.ToString(Inv) + "/" +
                        s.Bar.Ticks.ToString(Inv) + "/" + limit.Reason;
                    if (!telSeen.Add(key)) continue;
                    telBlocked++;
                    TelEmit("signal_blocked", s.Date, "slot", s.Type == 2 ? "VORB" : "VBreak2",
                        "side", s.Side > 0 ? "LONG" : "SHORT", "reason", limit.Reason, "signalPrice", s.Price,
                        "yardstick", s.Yardstick, "room", s.Room, "dayPnl", s.Pnl,
                        "intendedQty", limit.Intended, "cappedQty", limit.Capped);
                }
            }
            catch { }
        }

        private bool telNews;

        private void TelNewsExit(string reason)
        {
            try
            {
                if (!telReady || BacktestChain || telNews || !entryActive || tradeBooked) return;
                // A late audit can miss the entire window but still hit the news-clamped deadline.
                if (reason != "MFFU Tier-1 news blackout" &&
                    !(reason.StartsWith("scheduled CT deadline ", StringComparison.Ordinal) &&
                      EnforceTier1NewsBlackout && Tier1Window(liveExitDeadline, false, out _))) return;
                telNews = true;
                TelQueueSafety("NEWS_FLATTEN", "Tier1");
            }
            catch { }
        }

        private void TelExitQuote(CloseState sent, double quote)
        {
            try { sent.TelQuote = quote; }
            catch { }
        }

        private void TelShortSignal(int type, int side, double stop, DateTime date)
        {
            try
            {
                if (!telReady || BacktestChain) return;
                TelBeginSignal(type, side, stop, date);
                TelLimit("ShortenedSession");
                TelEndSignal();
            }
            catch { }
        }

        // Shortened sessions do not run the order-producing VORB path. Observe the same
        // breakout and delayed-candle rules using separate state, never the order flags.
        private DateTime telBreakoutDate;
        private int telPendingMinute, telPendingSide;
        private bool telPendingCandle;

        private void TelShortVorb(int minute, int m)
        {
            try
            {
                if (!telReady || BacktestChain || history.Count != HistoryLength) return;
                int side;
                if (telBreakoutDate == vDate)
                {
                    if (minute != telPendingMinute) return;
                    side = telPendingSide;
                    if (telPendingCandle && side * (Close[0] - Open[0]) > 0) side = -side;
                    telPendingMinute = -1;
                }
                else
                {
                    if (minute % 15 != 0 || minute < SignalFirst || minute > SignalLast || quarterCloses.Count == 0) return;
                    side = BreakoutSide(minute, Close[0] / quarterCloses.Peek() - 1, out int delay);
                    if (side == 0) return;
                    telBreakoutDate = vDate;
                    telPendingMinute = minute + delay;
                    telPendingSide = side;
                    telPendingCandle = delay == 1;
                    if (delay > 0) return;
                }
                if (m + 1 >= OpenFirstFill && m + 1 < OpenLastFill)
                    TelShortSignal(2, side, AbsoluteOffsetTicks(-side * Math.Min(100, (openingHigh - openingLow) * 1.25)), vDate);
            }
            catch { }
        }

        // Capture a pre-dispatch line without Print or disk I/O. Note drains the queue before its own line,
        // so a refusal, a HOLD or a nested callback still follows these lines in time order.
        private void QueueDeferredNote(string text)
        {
            lock (deferredNotes) deferredNotes.Enqueue(Tuple.Create(DateTime.Now, text));
        }

        private void FlushDeferredNotes()
        {
            while (true)
            {
                Tuple<DateTime, string> item;
                lock (deferredNotes)
                {
                    if (deferredNotes.Count == 0) return;
                    item = deferredNotes.Dequeue();
                }
                WriteNote(item.Item1, item.Item2);
            }
        }

        // Lines still waiting when their caller leaves, for example after an unlogged refusal.
        private void ReleaseDeferredNotes(string caller)
        {
            try { FlushDeferredNotes(); }
            catch (Exception e) { LatchFromWorker(caller + " log failed: " + e.Message); }
        }

        private void Note(string text)
        {
            FlushDeferredNotes();
            WriteNote(DateTime.Now, text);
        }

        private void WriteNote(DateTime at, string text)
        {
            string line = at.ToString("yyyy-MM-dd HH:mm:ss.fff", CultureInfo.InvariantCulture) + " " + text;
            Print("FastFunded50K_MFFU " + line);
            if (liveLogPath != null)
            {
                if (text.StartsWith("TELEMETRY_V1 ", StringComparison.Ordinal))
                {
                    // A telemetry write failure must never enter the mandatory log's HOLD path.
                    try
                    {
                        // Fleet's startup grammar lasts through BeginDay, after awaitingCash clears.
                        string prefix = telSessionLogged ? "waiting: " : "no entry: CT session awaiting validation, ";
                        File.AppendAllText(liveLogPath, line.Insert(24, prefix) + Environment.NewLine);
                    }
                    catch { }
                    return;
                }
                try { File.AppendAllText(liveLogPath, line + Environment.NewLine); }
                catch (Exception e)
                {
                    if (liveStarted)
                    {
                        LatchFromWorker("live log write failed: " + e.Message);
                        Print("FastFunded50K_MFFU live log unavailable: " + e.Message);
                    }
                }
            }
        }

        private string LiveStatus()
        {
            if (held) return "HOLD: " + holdReason;
            if (awaitingCash) return "waiting for confirmed cash";
            if (!validated || botDate != lastEodDate) return "waiting for reconciliation";
            if (exitWanted || pex) return "waiting for exit";
            if (pen) return "waiting for entry reconciliation";
            return status == "" ? "trading" : status;
        }

        private string lastStatusText;

        private void ShowStatus()
        {
            if (ChartControl == null) return;
            string text = string.Format(CultureInfo.InvariantCulture, "FastFunded50K_MFFU  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}",
                LiveStatus(), x, floorRel, x - floorRel, yardstick);
            if (text == lastStatusText) return; // already on the chart
            Draw.TextFixed(this, "FastFunded50K_MFFU_status", text, TextPosition.TopLeft);
            lastStatusText = text;
        }

        #region Properties
        [NinjaScriptProperty]
        [Display(Name = "EnforceTier1NewsBlackout", Description = "Mandatory in realtime. Disable only for Analyzer comparisons.", GroupName = "MFFU News", Order = 1)]
        public bool EnforceTier1NewsBlackout { get; set; }

        [NinjaScriptProperty]
        [Range(3, 30)]
        [Display(Name = "NewsBlackoutPadMinutes", Description = "Minutes before and after Tier-1 news. Entry protection starts one minute earlier.", GroupName = "MFFU News", Order = 2)]
        public int NewsBlackoutPadMinutes { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ExtraNewsBlackouts", Description = "Additional Chicago releases in yyyy-MM-dd@HH:mm format, separated by semicolons.", GroupName = "MFFU News", Order = 3)]
        public string ExtraNewsBlackouts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "NewsScheduleValidThrough", Description = "Last covered Chicago trading date (yyyy-MM-dd). Update the calendar before extending.", GroupName = "MFFU News", Order = 4)]
        public string NewsScheduleValidThrough { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "BacktestChain", Description = "Strategy Analyzer only: trade the history with simulated accounts one after another.", GroupName = "Mode", Order = 1)]
        public bool BacktestChain { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ChainStart", GroupName = "Mode", Order = 2)]
        public DateTime ChainStart { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeLogPath", Description = "Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastFunded50K_MFFU\\chain_<time>.csv).", GroupName = "Mode", Order = 3)]
        public string TradeLogPath { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "AccountStartBalance", Description = "The funded account's starting balance; 0 uses the saved record's baseline (first start requires a positive balance).", GroupName = "Account", Order = 1)]
        public double AccountStartBalance { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "FloorOverride", Description = "0: the floor kept by the strategy; otherwise the account's floor balance now.", GroupName = "Account", Order = 2)]
        public double FloorOverride { get; set; }

        [NinjaScriptProperty]
        [Range(1, double.MaxValue)]
        [Display(Name = "ProfitTarget", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Account", Order = 3)]
        public double ProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Range(1, double.MaxValue)]
        [Display(Name = "TrailingDrawdown", GroupName = "Account", Order = 4)]
        public double TrailingDrawdown { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "FloorLock", Description = "The floor stops rising at start + this amount.", GroupName = "Account", Order = 5)]
        public double FloorLock { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "AbandonBelowRoom", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Account", Order = 6)]
        public double AbandonBelowRoom { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "DeadRoom", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Account", Order = 7)]
        public double DeadRoom { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "NewAccountDelayMinutes", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Account", Order = 8)]
        public int NewAccountDelayMinutes { get; set; }

        // No selector, setter or backing field for a template or optimizer to override.
        private bool Funded => true;
        private int FundedVersion => 21;

        [NinjaScriptProperty]
        [Range(1, 30)]
        [Display(Name = "MaxMicros", GroupName = "Size", Order = 1)]
        public int MaxMicros { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "CostPerMicro", Description = "Round-trip commission and slippage per micro, in dollars.", GroupName = "Size", Order = 2)]
        public double CostPerMicro { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 5)]
        [Display(Name = "ShareNight", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Size", Order = 3)]
        public double ShareNight { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 5)]
        [Display(Name = "ShareOpen", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Size", Order = 4)]
        public double ShareOpen { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 5)]
        [Display(Name = "ShareMidday", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Size", Order = 5)]
        public double ShareMidday { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "DrillTimes", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Drill (demo only)", Order = 1)]
        public string DrillTimes { get; set; }

        [NinjaScriptProperty]
        [Range(-1, 1)]
        [Display(Name = "DrillSide", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Drill (demo only)", Order = 2)]
        public int DrillSide { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DrillStopTicks", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Drill (demo only)", Order = 3)]
        public int DrillStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DrillTargetTicks", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Drill (demo only)", Order = 4)]
        public int DrillTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DrillHoldMinutes", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Drill (demo only)", Order = 5)]
        public int DrillHoldMinutes { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "DrillAccount", Description = "Evaluation only; not used by FastFunded50K_MFFU.", GroupName = "Drill (demo only)", Order = 6)]
        public string DrillAccount { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "DrillOnly", Description = "Suppress ordinary live entries.", GroupName = "Drill (demo only)", Order = 7)]
        public bool DrillOnly { get; set; }

        [NinjaScriptProperty]
        [Range(-1, double.MaxValue)]
        [Display(Name = "VerifiedRoundTurn", Description = "Verified live USD fees per micro, both sides. -1 means unknown and requires manual cash reconciliation after a fill.", GroupName = "Account", Order = 9)]
        public double VerifiedRoundTurn { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FundedEndDate", Description = "Funded Analyzer only. Last requested Chicago trading date (yyyy-MM-dd). Empty withholds final settlement.", GroupName = "Funded", Order = 3)]
        public string FundedEndDate { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FundedDataExceptions", Description = "Diagnostic funded Analyzer only. Chicago trading dates (yyyy-MM-dd) separated by commas. Empty requires complete sessions.", GroupName = "Funded", Order = 4)]
        public string FundedDataExceptions { get; set; }

        [NinjaScriptProperty]
        [Range(-1, double.MaxValue)]
        [Display(Name = "CashOnlyEntryPerMicro", Description = "Verified entry cash debit in USD per micro for scheduled one-micro drills with zero execution commissions. -1 disables.", GroupName = "Account", Order = 10)]
        public double CashOnlyEntryPerMicro { get; set; }
        #endregion
    }
}
