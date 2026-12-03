// ---- OPTIMIZED DEFAULTS (2026-12-02) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, and set MaeStopThreshold = 179.4.
// On the micros the settings in account currency are one tenth: MNQ MaeStopThreshold = 89.7; MES MaeStopThreshold = 17.94 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy93 (Strategy 93; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy93/Strategy93.cs
// Download: downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs
// PfePeriod replaces 14 (PFE period).
// PfeSmooth replaces 10 (PFE smoothing length).
// FirstSizingWinCount replaces 2 (consecutive wins that select SizeMultiplierWin2).
// SecondSizingWinCount replaces 3 (consecutive wins that select SizeMultiplierWin3).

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

// This namespace holds Strategies in this folder and is required. Do not change it.
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    // Ensure Class Name matches the File Name (e.g., Strategy93Optimized.cs)
    public class Strategy93Optimized : Strategy
    {
        #region Variables
        private PFE PFE1;

        // State variables for filters and sizing
        private int consecutiveWins = 0;
        private int consecutiveLosses = 0;
        private bool skipNextTradeLoss = false;
        private MarketPosition previousPosition = MarketPosition.Flat;
        private int lastTradeCount = 0;

        private double maeStopThreshold = 2392.00;
        private int skipLossThreshold = 3;
        private int sizeMultiplierWin2 = 3;
        private int sizeMultiplierWin3 = 2;

        private List<int> hoursToExclude = new List<int> { 13, 14 };
        private List<DayOfWeek> daysToExclude = new List<DayOfWeek> { DayOfWeek.Thursday };
        #endregion

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"OPTIMIZED version of the author's open-source ATS class Strategy93 (Strategy 93; not the author's settings). At the delivered defaults, the day and hour filters apply, each losing or breakeven trade skips the next eligible bar, and entries use the base quantity. The MAE stop uses unmatched entry names. Positions exit at session close.";
                Name = "Strategy93Optimized";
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

                MaeStopThreshold = maeStopThreshold;
                SkipLossThreshold = skipLossThreshold;
                SizeMultiplierWin2 = sizeMultiplierWin2;
                SizeMultiplierWin3 = sizeMultiplierWin3;

                PfePeriod = 14;
                PfeSmooth = 10;
                FirstSizingWinCount = 2;
                SecondSizingWinCount = 3;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-02 for NQ and MNQ on 30-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                MaeStopThreshold = 897; SkipLossThreshold = 1; SizeMultiplierWin2 = 1; SizeMultiplierWin3 = 1; PfePeriod = 4;
                PfeSmooth = 2;
            }
            else if (State == State.DataLoaded)
            {
                PFE1 = PFE(Close, PfePeriod, PfeSmooth);
                consecutiveWins = 0;
                consecutiveLosses = 0;
                skipNextTradeLoss = false;
                lastTradeCount = SystemPerformance.AllTrades.Count;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBars[0] < BarsRequiredToTrade) return;

            if (Position.MarketPosition == MarketPosition.Flat && SystemPerformance.AllTrades.Count > lastTradeCount)
            {
                Trade lastTrade = SystemPerformance.AllTrades.Last();
                if (lastTrade.ProfitCurrency > 0) { consecutiveWins++; consecutiveLosses = 0; }
                else { consecutiveLosses++; consecutiveWins = 0; }
                skipNextTradeLoss = consecutiveLosses >= SkipLossThreshold;
                lastTradeCount = SystemPerformance.AllTrades.Count;
            }

            if (hoursToExclude.Contains(Time[0].Hour) || daysToExclude.Contains(Time[0].DayOfWeek)) return;
            if (skipNextTradeLoss) { skipNextTradeLoss = false; return; }

            if (Position.MarketPosition == MarketPosition.Flat)
            {
                int qty = DefaultQuantity;
                if (consecutiveWins == FirstSizingWinCount) qty *= SizeMultiplierWin2;
                else if (consecutiveWins == SecondSizingWinCount) qty *= SizeMultiplierWin3;

                if (IsRising(PFE1)) EnterLong(qty, "Long Entry");
                else EnterShort(qty, "Short Entry");
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.IsEntry && execution.Order.OrderState == OrderState.Filled)
                SetStopLoss(execution.Order.Name + "_Stop", CalculationMode.Currency, MaeStopThreshold, false);
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name="MAE Stop Threshold ($)", Order=1, GroupName="Parameters")]
        public double MaeStopThreshold
        {
            get => maeStopThreshold;
            set => maeStopThreshold = Math.Max(0, value);
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="Skip Trade After N Losses", Order=2, GroupName="Parameters")]
        public int SkipLossThreshold
        {
            get => skipLossThreshold;
            set => skipLossThreshold = Math.Max(1, value);
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="Size Multiplier After 2 Wins", Order=3, GroupName="Parameters")]
        public int SizeMultiplierWin2
        {
            get => sizeMultiplierWin2;
            set => sizeMultiplierWin2 = Math.Max(1, value);
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="Size Multiplier After 3 Wins", Order=4, GroupName="Parameters")]
        public int SizeMultiplierWin3
        {
            get => sizeMultiplierWin3;
            set => sizeMultiplierWin3 = Math.Max(1, value);
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
        public int PfePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
        public int PfeSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FirstSizingWinCount", Order = 3, GroupName = "0. Optimized version")]
        public int FirstSizingWinCount { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SecondSizingWinCount", Order = 4, GroupName = "0. Optimized version")]
        public int SecondSizingWinCount { get; set; }
        #endregion
    }
}