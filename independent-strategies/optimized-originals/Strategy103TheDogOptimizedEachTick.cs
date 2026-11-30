// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// NQ and MNQ: 84-minute bars (the defaults of this class).
// ES and MES: 84-minute bars, and set TpOffsetTicks = 2, ExitRepriceTicks = 1.
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant is Strategy103TheDogOptimized.cs; how both were made: README.md beside this file.
// Each-tick study of Strategy103TheDog with an optional per-bar entry submission limit.
// OPTIMIZED version of the author's open-source ATS class Strategy103TheDog (Strategy 103; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy103_The_Dog/Strategy103TheDog.cs
// Archive: downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs
// ExitRepriceTicks replaces 2 in both tick-distance checks for refreshing the position exits.
#region Using declarations
using System;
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

                // Critical: Aggregated stop/target
                StopTargetHandling  = StopTargetHandling.ByStrategyPosition;
                // ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
                MaxEntriesPerBar = 2; BbPeriod = 8; AtrPeriod = 8; StopAtrMult = 0.9; TpOffsetTicks = 10;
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
                isRealtime = true;
            }
        }
        #endregion

        #region Order Tracking
        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice, int quantity, int filled, double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error, string nativeError)
        {
            if (order == null) return;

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
            // Cancel when flat
            if (Position.MarketPosition == MarketPosition.Flat || Position.Quantity <= 0)
            {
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
                               
            if (!shouldUpdate) return;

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