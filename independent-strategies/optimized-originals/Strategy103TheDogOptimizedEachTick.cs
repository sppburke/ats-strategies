// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 84-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 84-minute bars, and set ExitRepriceTicks = 1 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed, but for one safety setting (ExitWhenStopIsPassed, on by default): where the class would move a stop to a price the market has already passed, it closes the position at the market.
// The bar-close variant is Strategy103TheDogOptimized.cs; how both were made: README.md beside this file.
// Each-tick study of Strategy103TheDog with an optional per-bar entry submission limit.
// ExitWhenStopIsPassed closes every filled ladder rung at market if a new or revised stop reaches the quote.
// OPTIMIZED version of the author's open-source ATS class Strategy103TheDog (Strategy 103; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy103_The_Dog/Strategy103TheDog.cs
// Archive: downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs
// ExitRepriceTicks replaces 2 in both tick-distance checks for refreshing the position exits.
#region Using declarations
using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.Strategies;
#endregion

// =====================================================================================
// ATS_Strategy 103_The Dog
// =====================================================================================

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy103TheDogOptimizedEachTick : Strategy
    {
        #region Parameters
        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxEntriesPerBar", Order = 2, GroupName = "0. Optimized version")]
        public int MaxEntriesPerBar { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ExitWhenStopIsPassed", Order = 3, GroupName = "0. Optimized version")]
        public bool ExitWhenStopIsPassed { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ExitRepriceTicks", Order = 1, GroupName = "0. Optimized version")]
        public int ExitRepriceTicks { get; set; }

        [NinjaScriptProperty, Display(Name="BB Period", GroupName="Bollinger", Order=0)]
        public int BbPeriod { get; set; } = 20;

        [NinjaScriptProperty, Display(Name="BB StdDev", GroupName="Bollinger", Order=1)]
        public double BbStdDev { get; set; } = 2.0;

        [NinjaScriptProperty, Display(Name="ATR Period", GroupName="Risk", Order=2)]
        public int AtrPeriod { get; set; } = 14;

        [NinjaScriptProperty, Display(Name="Stop ATR Mult", GroupName="Risk", Order=3)]
        public double StopAtrMult { get; set; } = 1.5;

        [NinjaScriptProperty, Display(Name="Entry Offset (ticks)", GroupName="Entry", Order=4)]
        public int EntryOffsetTicks { get; set; } = 0;

        [NinjaScriptProperty, Display(Name="Scale Levels (0-2)", GroupName="Scaling", Order=5)]
        public int ScaleLevels { get; set; } = 2;

        [NinjaScriptProperty, Display(Name="Scale Step (σ)", GroupName="Scaling", Order=6)]
        public double ScaleStepDevs { get; set; } = 0.5;

        [NinjaScriptProperty, Display(Name="Scale Qty Mult", GroupName="Scaling", Order=7)]
        public double ScaleQtyMult { get; set; } = 2.0;

        [NinjaScriptProperty, Display(Name="Use Stop Loss", GroupName="Risk", Order=8)]
        public bool UseStopLoss { get; set; } = true;

        [NinjaScriptProperty, Display(Name="TP Offset (ticks)", GroupName="Exit", Order=9)]
        public int TpOffsetTicks { get; set; } = 0;

        [NinjaScriptProperty, Display(Name="Use Aux Tick Series", GroupName="Advanced", Order=10)]
        public bool UseAuxTickSeries { get; set; } = false;

        [NinjaScriptProperty, Display(Name="Verbose Logs", GroupName="Advanced", Order=11)]
        public bool VerboseLogs { get; set; } = false;
        #endregion

        #region Fields
        private int entriesThisBar;
        private Bollinger bb;
        private StdDev sd;
        private ATR atr;
        private double tickSize;

        private bool isRealtime = false;
        private MarketPosition lastMp = MarketPosition.Flat;
        private int lastQty = 0;

        // Aggregated order tracking
        private Order tpOrder;
        private Order slOrder;
        private double lastTp = double.NaN;
        private double lastSl = double.NaN;
        private const string PassedStopSignal = "STOP_PASSED_ALL";

        // A terminal order update can precede the execution that changes Position.Quantity.
        private sealed class PendingOrder
        {
            public int TerminalFilled = -1;
            public int Executed;
            public bool CancelRequested;
        }

        private readonly Dictionary<Order, PendingOrder> pendingOrders = new Dictionary<Order, PendingOrder>();
        private readonly ConditionalWeakTable<Order, PendingOrder> settledOrders = new ConditionalWeakTable<Order, PendingOrder>();
        private bool waitingForStopQuote;
        private volatile bool closingPassedStop;
        private bool advanceAgain;
        private bool advancingPassedStop;
        private bool marketExitSubmitted;
        private DateTime lastMaintain = DateTime.MinValue;
        #endregion

        #region State Management
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name                = "Strategy103TheDogOptimizedEachTick";
                Description         = "OPTIMIZED version of the author's open-source ATS class Strategy103TheDog (Strategy 103; not the author's settings).";
                Calculate           = Calculate.OnEachTick;
                EntriesPerDirection = 10;
                EntryHandling       = EntryHandling.AllEntries;
                IsUnmanaged         = false;
                BarsRequiredToTrade = 50;
                DefaultQuantity     = 1;
                TraceOrders         = false;
                ExitRepriceTicks    = 2;
                MaxEntriesPerBar    = 0;
                ExitWhenStopIsPassed = true;

                // Critical: Aggregated stop/target
                StopTargetHandling  = StopTargetHandling.ByStrategyPosition;
                // ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
                BbPeriod = 12; AtrPeriod = 8; StopAtrMult = 2.1;
            }
            else if (State == State.Configure)
            {
                if (UseAuxTickSeries)
                    AddDataSeries(BarsPeriodType.Tick, 1);
            }
            else if (State == State.DataLoaded)
            {
                bb       = Bollinger(Close, BbStdDev, BbPeriod);
                sd       = StdDev(Close, BbPeriod);
                atr      = ATR(AtrPeriod);
                tickSize = Instrument.MasterInstrument.TickSize;
            }
            else if (State == State.Transition)
            {
                isRealtime = false;
                lastMp = MarketPosition.Flat;
                lastQty = 0;
                tpOrder = null;
                slOrder = null;
                lastTp = double.NaN;
                lastSl = double.NaN;
                lastMaintain = DateTime.MinValue;
            }
            else if (State == State.Realtime)
            {
                if (ExitWhenStopIsPassed)
                    TransitionPassedStopOrders();
                isRealtime = true;
            }
        }
        #endregion

        #region Order Tracking
        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice, int quantity, int filled, double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error, string nativeError)
        {
            if (order == null) return;

            if (ExitWhenStopIsPassed)
            {
                bool terminal = orderState == OrderState.Filled || orderState == OrderState.Cancelled || orderState == OrderState.Rejected;
                lock (pendingOrders)
                {
                    PendingOrder pending = GetPendingOrder(order);
                    if (pending == null) return;
                    if (terminal)
                        pending.TerminalFilled = filled;
                    if (error != ErrorCode.NoError)
                        pending.CancelRequested = false;
                    RetireSettledOrder(order, pending);
                }
                if (closingPassedStop)
                    TriggerCustomEvent(AdvancePassedStop, null);
            }

            if (order.Name == "TP_ALL")
                tpOrder = order;
            else if (order.Name == "SL_ALL")
                slOrder = order;

            // Clean pointers on terminal states
            if (tpOrder != null && (tpOrder.OrderState == OrderState.Filled || tpOrder.OrderState == OrderState.Cancelled || tpOrder.OrderState == OrderState.Rejected))
                tpOrder = null;
            if (slOrder != null && (slOrder.OrderState == OrderState.Filled || slOrder.OrderState == OrderState.Cancelled || slOrder.OrderState == OrderState.Rejected))
                slOrder = null;
        }
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (!ExitWhenStopIsPassed) return;
            lock (pendingOrders)
            {
                Order order = execution.Order;
                if (order == null && !string.IsNullOrEmpty(orderId))
                {
                    // Platform-generated executions can supply an order ID without an Order reference.
                    foreach (Order candidate in pendingOrders.Keys)
                    {
                        if (candidate.OrderId != orderId) continue;
                        order = candidate;
                        break;
                    }
                }
                if (order == null) return;
                PendingOrder pending = GetPendingOrder(order);
                if (pending == null) return;
                pending.Executed += quantity;
                RetireSettledOrder(order, pending);
            }
            if (closingPassedStop)
                TriggerCustomEvent(AdvancePassedStop, null);
        }

        private PendingOrder GetPendingOrder(Order order)
        {
            PendingOrder pending;
            if (settledOrders.TryGetValue(order, out pending)) return null;
            if (!pendingOrders.TryGetValue(order, out pending))
            {
                pending = new PendingOrder();
                pendingOrders.Add(order, pending);
            }
            return pending;
        }

        private void RetireSettledOrder(Order order, PendingOrder pending)
        {
            if (pending.TerminalFilled < 0 || pending.Executed < pending.TerminalFilled) return;
            pendingOrders.Remove(order);
            // Ignore repeated terminal callbacks without retaining completed orders for the strategy lifetime.
            settledOrders.Add(order, pending);
            if (order.Name == PassedStopSignal)
                marketExitSubmitted = false;
        }

        private void TransitionPassedStopOrders()
        {
            lock (pendingOrders)
            {
                foreach (Order previous in new List<Order>(pendingOrders.Keys))
                {
                    Order live = previous.IsBacktestOrder ? GetRealtimeOrder(previous) : previous;
                    PendingOrder pending;
                    if (!pendingOrders.TryGetValue(previous, out pending)) continue;
                    if (!ReferenceEquals(live, previous))
                    {
                        pendingOrders.Remove(previous);
                        settledOrders.Add(previous, pending);
                        if (live == null)
                        {
                            if (previous.Name == PassedStopSignal) marketExitSubmitted = false;
                            continue;
                        }
                        PendingOrder current = GetPendingOrder(live);
                        if (current == null) continue;
                        // Some adapters reissue just the remaining quantity. Carry only fills included in the live order.
                        int carried = Math.Max(0, pending.Executed - Math.Max(0, previous.Quantity - live.Quantity));
                        current.Executed += Math.Min(carried, Math.Max(0, live.Filled - current.Executed));
                        if (pending.TerminalFilled >= 0 && current.TerminalFilled < 0 &&
                            (live.OrderState == OrderState.Filled || live.OrderState == OrderState.Cancelled || live.OrderState == OrderState.Rejected))
                            current.TerminalFilled = live.Filled;
                        RetireSettledOrder(live, current);
                    }
                    if (!pendingOrders.ContainsKey(live)) continue;
                    if (live.Name == "TP_ALL") tpOrder = live;
                    if (live.Name == "SL_ALL") slOrder = live;
                }
            }
        }

        private bool CanCancelForPassedStop(Order order)
        {
            return order.OrderState == OrderState.Accepted || order.OrderState == OrderState.Working ||
                order.OrderState == OrderState.PartFilled || order.OrderState == OrderState.TriggerPending;
        }

        private void AdvancePassedStop(object state)
        {
            List<Order> toCancel = new List<Order>();
            lock (pendingOrders)
            {
                if (!closingPassedStop) return;
                if (advancingPassedStop)
                {
                    advanceAgain = true;
                    return;
                }
                advancingPassedStop = true;
                foreach (var pair in pendingOrders)
                {
                    Order order = pair.Key;
                    PendingOrder pending = pair.Value;
                    // Leave market orders (including a session-close exit) to finish.
                    if (order.OrderType == OrderType.Market || pending.CancelRequested || pending.TerminalFilled >= 0)
                        continue;
                    if (CanCancelForPassedStop(order))
                    {
                        pending.CancelRequested = true;
                        toCancel.Add(order);
                    }
                }
            }

            try
            {
                foreach (Order order in toCancel)
                {
                    // The previous cancellation can deliver a fill or cancellation of another order inline.
                    if (CanCancelForPassedStop(order))
                        CancelOrder(order);
                    else
                    {
                        lock (pendingOrders)
                        {
                            PendingOrder pending;
                            if (pendingOrders.TryGetValue(order, out pending))
                                pending.CancelRequested = false;
                        }
                    }
                }

                MarketPosition side;
                int quantity;
                lock (pendingOrders)
                {
                    if (pendingOrders.Count != 0 || marketExitSubmitted) return;
                    side = Position.MarketPosition;
                    quantity = Position.Quantity;
                    if (side == MarketPosition.Flat || quantity == 0)
                    {
                        closingPassedStop = false;
                        return;
                    }
                    marketExitSubmitted = true;
                }

                // Empty fromEntrySignal covers every rung. Latch before submission for inline Playback callbacks.
                Order exit = side == MarketPosition.Long
                    ? ExitLong(0, quantity, PassedStopSignal, string.Empty)
                    : ExitShort(0, quantity, PassedStopSignal, string.Empty);
                if (exit == null)
                {
                    lock (pendingOrders)
                        marketExitSubmitted = false;
                }
            }
            finally
            {
                bool recheck;
                lock (pendingOrders)
                {
                    advancingPassedStop = false;
                    recheck = advanceAgain && closingPassedStop;
                    advanceAgain = false;
                }
                if (recheck)
                    TriggerCustomEvent(AdvancePassedStop, null);
            }
        }
        #endregion

        #region OnBarUpdate
        protected override void OnBarUpdate()
        {
            int minBars = Math.Max(BarsRequiredToTrade, Math.Max(BbPeriod, AtrPeriod));

            // Aux series for intrabar maintenance
            if (BarsInProgress == 1)
            {
                if (CurrentBars[0] >= minBars) 
                    MaintainStopsTargets(false);
                return;
            }

            if (BarsInProgress == 0 && IsFirstTickOfBar)
                entriesThisBar = 0;

            if (CurrentBars[0] < minBars) return;

            bool posChanged = (Position.MarketPosition != lastMp) || (Position.Quantity != lastQty);
            MaintainStopsTargets(posChanged);

            // Place entry orders on first tick of bar
            if (IsFirstTickOfBar && Position.MarketPosition == MarketPosition.Flat)
            {
                PlaceEntryOrders();
            }

            lastMp = Position.MarketPosition;
            lastQty = Position.Quantity;
        }
        #endregion

        #region Core Logic
        private bool CanSubmitEntry(MarketPosition direction)
        {
            if (ExitWhenStopIsPassed && closingPassedStop) return false;
            if (MaxEntriesPerBar == 0) return true;
            if (entriesThisBar >= MaxEntriesPerBar) return false;
            if (Position.MarketPosition != direction) entriesThisBar++;
            return true;
        }

        private void PlaceEntryOrders()
        {
            double mid   = bb.Middle[0];
            double upper = bb.Upper[0];
            double lower = bb.Lower[0];
            if (double.IsNaN(mid) || double.IsNaN(upper) || double.IsNaN(lower)) return;

            double std = sd[0];
            if (double.IsNaN(std) || std <= 0) std = tickSize;

            // Mean reversion: Buy low, sell high
            bool biasLong  = Close[0] <= mid;
            bool biasShort = Close[0] >= mid;

            int qty1 = Math.Max(1, DefaultQuantity);
            int qty2 = Math.Max(1, (int)Math.Round(DefaultQuantity * ScaleQtyMult));
            int qty3 = Math.Max(1, (int)Math.Round(DefaultQuantity * Math.Pow(ScaleQtyMult, 2)));

            if (biasLong)
            {
                // Buy at lower band
                double px1 = Math.Max(tickSize, lower - EntryOffsetTicks * tickSize);
                if (CanSubmitEntry(MarketPosition.Long))
                    EnterLongLimit(0, false, qty1, px1, "L1");

                if (ScaleLevels >= 1)
                {
                    double px2 = Math.Max(tickSize, lower - ScaleStepDevs * std - EntryOffsetTicks * tickSize);
                    if (CanSubmitEntry(MarketPosition.Long))
                        EnterLongLimit(0, false, qty2, px2, "L2");
                }
                if (ScaleLevels >= 2)
                {
                    double px3 = Math.Max(tickSize, lower - 2 * ScaleStepDevs * std - EntryOffsetTicks * tickSize);
                    if (CanSubmitEntry(MarketPosition.Long))
                        EnterLongLimit(0, false, qty3, px3, "L3");
                }

                if (VerboseLogs) 
                    Print(Time[0] + " Placing LONG limits at lower band");
            }
            else if (biasShort)
            {
                // Sell at upper band
                double px1 = upper + EntryOffsetTicks * tickSize;
                if (CanSubmitEntry(MarketPosition.Short))
                    EnterShortLimit(0, false, qty1, px1, "S1");

                if (ScaleLevels >= 1)
                {
                    double px2 = upper + ScaleStepDevs * std + EntryOffsetTicks * tickSize;
                    if (CanSubmitEntry(MarketPosition.Short))
                        EnterShortLimit(0, false, qty2, px2, "S2");
                }
                if (ScaleLevels >= 2)
                {
                    double px3 = upper + 2 * ScaleStepDevs * std + EntryOffsetTicks * tickSize;
                    if (CanSubmitEntry(MarketPosition.Short))
                        EnterShortLimit(0, false, qty3, px3, "S3");
                }

                if (VerboseLogs) 
                    Print(Time[0] + " Placing SHORT limits at upper band");
            }
        }

        private void MaintainStopsTargets(bool force)
        {
            if (ExitWhenStopIsPassed && closingPassedStop)
            {
                AdvancePassedStop(null);
                return;
            }

            // Cancel when flat
            if (Position.MarketPosition == MarketPosition.Flat || Position.Quantity <= 0)
            {
                if (ExitWhenStopIsPassed) waitingForStopQuote = false;
                if (tpOrder != null && IsOrderActive(tpOrder))
                    CancelOrder(tpOrder);
                if (slOrder != null && IsOrderActive(slOrder))
                    CancelOrder(slOrder);
                tpOrder = null; 
                slOrder = null;
                lastTp = double.NaN; 
                lastSl = double.NaN;
                return;
            }

            // Target at BB middle (mean reversion)
            double mid = bb.Middle[0];
            if (double.IsNaN(mid)) return;

            double tp = mid;
            if (Position.MarketPosition == MarketPosition.Long)
                tp -= TpOffsetTicks * tickSize;
            else if (Position.MarketPosition == MarketPosition.Short)
                tp += TpOffsetTicks * tickSize;
            tp = Instrument.MasterInstrument.RoundToTickSize(tp);

            // Stop loss based on ATR
            double stopDist = StopAtrMult * atr[0];
            double stop = Position.AveragePrice;
            
            if (Position.MarketPosition == MarketPosition.Long)
                stop = Instrument.MasterInstrument.RoundToTickSize(stop - stopDist);
            else if (Position.MarketPosition == MarketPosition.Short)
                stop = Instrument.MasterInstrument.RoundToTickSize(stop + stopDist);

            bool shouldUpdate = force || IsFirstTickOfBar || 
                               Math.Abs(tp - lastTp) >= ExitRepriceTicks * tickSize ||
                               Math.Abs(stop - lastSl) >= ExitRepriceTicks * tickSize;
                               
            if (ExitWhenStopIsPassed && waitingForStopQuote) shouldUpdate = true;
            if (!shouldUpdate) return;

            if (ExitWhenStopIsPassed && UseStopLoss && HoldStopRefresh(stop, false)) return;

            // Update or create target
            if (tpOrder == null)
            {
                if (Position.MarketPosition == MarketPosition.Long)
                    ExitLongLimit(0, true, Position.Quantity, tp, "TP_ALL", null);
                else
                    ExitShortLimit(0, true, Position.Quantity, tp, "TP_ALL", null);
            }
            else if (tpOrder.LimitPrice != tp || tpOrder.Quantity != Position.Quantity)
            {
                ChangeOrder(tpOrder, Position.Quantity, tp, double.NaN);
            }

            // Update or create stop
            if (UseStopLoss)
            {
                // Updating the target above can invoke order/execution callbacks inline.
                if (ExitWhenStopIsPassed && (Position.MarketPosition == MarketPosition.Flat || HoldStopRefresh(stop, true))) return;
                if (slOrder == null)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        ExitLongStopMarket(0, true, Position.Quantity, stop, "SL_ALL", null);
                    else
                        ExitShortStopMarket(0, true, Position.Quantity, stop, "SL_ALL", null);
                }
                else if (slOrder.StopPrice != stop || slOrder.Quantity != Position.Quantity)
                {
                    ChangeOrder(slOrder, Position.Quantity, double.NaN, stop);
                }
            }

            lastTp = tp;
            lastSl = stop;
            lastMaintain = DateTime.UtcNow;
        }

        private bool HoldStopRefresh(double stop, bool aboutToSendStop)
        {
            if (closingPassedStop) return true;
            waitingForStopQuote = false;
            if (slOrder != null && slOrder.StopPrice == stop && slOrder.Quantity == Position.Quantity) return false;
            bool isLong = Position.MarketPosition == MarketPosition.Long;
            double quote = isLong ? GetCurrentBid(0) : GetCurrentAsk(0);
            if (!(quote > 0) || double.IsInfinity(quote))
            {
                waitingForStopQuote = true;
                return aboutToSendStop;
            }
            if (isLong ? stop >= quote : stop <= quote)
            {
                closingPassedStop = true;
                AdvancePassedStop(null);
                return true;
            }
            return false;
        }

        private bool IsOrderActive(Order order)
        {
            return order != null && 
                   (order.OrderState == OrderState.Submitted || 
                    order.OrderState == OrderState.Accepted || 
                    order.OrderState == OrderState.Working || 
                    order.OrderState == OrderState.ChangeSubmitted);
        }
        #endregion
    }
}