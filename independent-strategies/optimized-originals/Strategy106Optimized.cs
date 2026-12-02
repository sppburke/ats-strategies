// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 34-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 34-minute bars, and set GrinderStopLoss = 500.
// On the micros the settings in account currency are one tenth: MNQ GrinderStopLoss = 237.5; MES GrinderStopLoss = 50 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy106 (Strategy 106; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy106/Strategy106.cs
// Download: downloads/gdrive/strategy106__1oRxoowgdxT1F00aW5Kby4nL-uPZRpHo9/src/Strategies/Strategy106.cs
// HunterPfePeriod replaces 14 (primary PFE period).
// HunterPfeSmooth replaces 10 (primary PFE smoothing).
// GrinderPfePeriod replaces 14 (secondary PFE period).
// GrinderPfeSmooth replaces 10 (secondary PFE smoothing).
// GrinderPfeStochPeriod replaces 10 (DoubleStochasticsinput period on secondary PFE).
// GrinderPriceStochPeriod replaces 10 (DoubleStochastics period on secondary price).

#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy106Optimized : Strategy
    {
        // --- Pod A: Hunter Indicators (32 Min) ---
        private PFE hunterPFE;
        private int hunterPosition = 0; // +1, -1

        // --- Pod B: Grinder Indicators (33 Min) ---
        private PFE grinderPFE;
        private DoubleStochasticsinput grinderDSInput;
        private DoubleStochastics grinderDS;
        private int grinderPosition = 0; // +1, -1, or 0 (Stopped)
        private double grinderEntryPrice = 0;
        private bool grinderStoppedOut = false; // Tracks if we are currently in a "Stop Loss" penalty box

        // --- Master Parameters ---
        private int qty = 1; // Base quantity per bot

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"OPTIMIZED version of the author's open-source ATS class Strategy106 (Strategy 106; not the author's settings).";
                Name = "Strategy106Optimized";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;

                // Grinder Settings
                DStop = 90;
                Dsbottom = 10;
                Period = 14;
                GrinderStopLoss = 500; // Renamed for clarity

                HunterPfePeriod = 14;
                HunterPfeSmooth = 10;
                GrinderPfePeriod = 14;
                GrinderPfeSmooth = 10;
                GrinderPfeStochPeriod = 10;
                GrinderPriceStochPeriod = 10;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 34-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                HunterPfePeriod = 22; HunterPfeSmooth = 22; GrinderPfePeriod = 20; GrinderPfeStochPeriod = 12; GrinderPriceStochPeriod = 6;
                GrinderStopLoss = 2375;
            }
            else if (State == State.Configure)
            {
                // Add the Secondary Timeframe for the Grinder (33 Min)
                AddDataSeries(BarsPeriodType.Minute, 33);
                
                // NOTE: We do NOT use SetStopLoss() here because that is global.
                // We handle the Grinder's stop logically in OnBarUpdate.
            }
            else if (State == State.DataLoaded)
            {
                // Initialize Hunter Indicators (Primary Series - Bars[0])
                hunterPFE = PFE(Close, HunterPfePeriod, HunterPfeSmooth);

                // Initialize Grinder Indicators (Secondary Series - Bars[1])
                // 1. PFE runs on the 33-min bars
                grinderPFE = PFE(BarsArray[1], GrinderPfePeriod, GrinderPfeSmooth);
                
                // 2. DoubleStochasticsinput runs on the PFE
                // Corrected line: Logic runs on PFE (which is already on Bars[1])
                grinderDSInput = DoubleStochasticsinput(grinderPFE, GrinderPfeStochPeriod);
                
                // 3. Standard DoubleStochastics runs on the 33-min Price Data
                grinderDS = DoubleStochastics(BarsArray[1], GrinderPriceStochPeriod);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBars[0] < BarsRequiredToTrade || CurrentBars[1] < BarsRequiredToTrade)
                return;

            // ==========================================
            // LOGIC A: The HUNTER (Runs on Bars[0] - 32 Min)
            // ==========================================
            // The Hunter is an "Always In" system. It never goes flat, only Long or Short.
            // It has NO STOP LOSS.
            if (BarsInProgress == 0)
            {
                if (IsRising(hunterPFE))
                {
                    hunterPosition = 1;
                }
                else
                {
                    hunterPosition = -1;
                }
            }

            // ==========================================
            // LOGIC B: The GRINDER (Runs on Bars[1] - 33 Min)
            // ==========================================
            if (BarsInProgress == 1)
            {
                // 1. Virtual Stop Loss Check (Only applies to Grinder Position)
                if (grinderPosition != 0 && !grinderStoppedOut)
                {
                    double currentProfit = 0;
                    if (grinderPosition == 1) currentProfit = (Close[0] - grinderEntryPrice) * Instrument.MasterInstrument.PointValue;
                    if (grinderPosition == -1) currentProfit = (grinderEntryPrice - Close[0]) * Instrument.MasterInstrument.PointValue;

                    // If Grinder loses more than $500, kill it (Virtual Exit)
                    if (currentProfit <= -GrinderStopLoss)
                    {
                        grinderPosition = 0; 
                        grinderStoppedOut = true; // Mark as stopped so we don't re-enter immediately on the same signal
                    }
                }

                // 2. Entry Logic
                // We use the boolean logic from Strategy 6
                bool signalLong = (grinderDSInput[0] >= DStop) && IsRising(grinderDS.K);
                bool signalShort = (grinderDSInput[0] <= Dsbottom) && !IsRising(grinderDS.K);

                // If Signal Long
                if (signalLong)
                {
                    // Only enter if we aren't already long
                    // This resets the 'StoppedOut' flag because it's a NEW signal
                    if (grinderPosition != 1) 
                    {
                        grinderPosition = 1;
                        grinderEntryPrice = Close[0];
                        grinderStoppedOut = false; // New trade, reset stop flag
                    }
                }
                // If Signal Short
                else if (signalShort)
                {
                    if (grinderPosition != -1)
                    {
                        grinderPosition = -1;
                        grinderEntryPrice = Close[0];
                        grinderStoppedOut = false; // New trade, reset stop flag
                    }
                }
            }

            // ==========================================
            // LOGIC C: The AGGREGATOR (Position Netting)
            // ==========================================
            // This runs on EVERY tick of the primary bar to execute orders immediately
            
            int netDesiredPosition = (hunterPosition * qty) + (grinderPosition * qty);
            int currentActualPosition = 0;

            // Get current market position from NinjaTrader
            if (Position.MarketPosition == MarketPosition.Long)
                currentActualPosition = (int)Position.Quantity;
            else if (Position.MarketPosition == MarketPosition.Short)
                currentActualPosition = -(int)Position.Quantity;

            // Execute Adjustments only if there is a mismatch
            if (netDesiredPosition != currentActualPosition)
            {
                int diff = netDesiredPosition - currentActualPosition;

                if (diff > 0)
                    EnterLong(diff, "NetAdjustLong");
                else if (diff < 0)
                    EnterShort(Math.Abs(diff), "NetAdjustShort");
            }
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "HunterPfePeriod", Order = 1, GroupName = "0. Optimized version")]
        public int HunterPfePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "HunterPfeSmooth", Order = 2, GroupName = "0. Optimized version")]
        public int HunterPfeSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "GrinderPfePeriod", Order = 3, GroupName = "0. Optimized version")]
        public int GrinderPfePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "GrinderPfeSmooth", Order = 4, GroupName = "0. Optimized version")]
        public int GrinderPfeSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "GrinderPfeStochPeriod", Order = 5, GroupName = "0. Optimized version")]
        public int GrinderPfeStochPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "GrinderPriceStochPeriod", Order = 6, GroupName = "0. Optimized version")]
        public int GrinderPriceStochPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="DStop", Order=1, GroupName="Grinder Parameters")]
        public int DStop { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="Dsbottom", Order=2, GroupName="Grinder Parameters")]
        public int Dsbottom { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="Period", Order=3, GroupName="Grinder Parameters")]
        public int Period { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="GrinderStopLoss", Description="Stop Loss for Grinder ONLY ($)", Order=4, GroupName="Grinder Parameters")]
        public double GrinderStopLoss { get; set; }
        #endregion
    }
}
