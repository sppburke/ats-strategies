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
namespace NinjaTrader.NinjaScript.Strategies
{
    // Ensure Class Name matches the File Name (e.g., Strategy93.cs)
    public class Strategy93 : Strategy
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
                Description = @"Strategy incorporating Time Filter, Skip after 3 Losses, MAE 70% Stop, No MFE Target, and Multi-level Sizing.";
                Name = "Strategy93";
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
            }
            else if (State == State.DataLoaded)
            {
                PFE1 = PFE(Close, 14, 10);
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
                if (consecutiveWins == 2) qty *= SizeMultiplierWin2;
                else if (consecutiveWins == 3) qty *= SizeMultiplierWin3;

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
        #endregion
    }
}