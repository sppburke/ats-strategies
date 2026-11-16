
#region Using declarations
using System;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
using System.Windows.Media;
using System.ComponentModel.DataAnnotations;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class VWAPROC_ADXStrategy : Strategy
    {
        #region Variables
        private VWAP vwap;
        private ROC roc;
        private ADX adx;
        private double previousClose;
        #endregion

        #region Properties
        [Range(10, 50), NinjaScriptProperty]
        [Display(Name = "ADX Threshold", GroupName = "Parameters", Order = 1)]
        public double AdxThreshold { get; set; }

        [Range(0.0, 1.0), NinjaScriptProperty]
        [Display(Name = "Net Percent Change Threshold", GroupName = "Parameters", Order = 2)]
        public double NetPercentChangeThreshold { get; set; }

        [Range(0.01, 1.0), NinjaScriptProperty]
        [Display(Name = "ROC Threshold", GroupName = "Parameters", Order = 3)]
        public double RocThreshold { get; set; }

        [Range(0.001, 0.05), NinjaScriptProperty]
        [Display(Name = "VWAP Buffer", GroupName = "Parameters", Order = 4)]
        public double VwapBuffer { get; set; }

        [Range(5, 50), NinjaScriptProperty]
        [Display(Name = "ROC Period", GroupName = "Parameters", Order = 5)]
        public int RocPeriod { get; set; }

        [Range(5, 50), NinjaScriptProperty]
        [Display(Name = "ADX Period", GroupName = "Parameters", Order = 6)]
        public int AdxPeriod { get; set; }
        #endregion

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "VWAP + ROC Strategy with Net Percentage Change and ADX thresholds as parameters.";
                Name = "VWAPROC_ADXStrategy";
                Calculate = Calculate.OnEachTick;
                IsOverlay = true;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;

                // Default parameter values
                AdxThreshold = 25;
                NetPercentChangeThreshold = 0.1;
                RocThreshold = 0.5;
                VwapBuffer = 0.01;
                RocPeriod = 14;
                AdxPeriod = 14;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(Data.BarsPeriodType.Tick, 1); // Tick data for precise execution
            }
            else if (State == State.DataLoaded)
            {
                vwap = VWAP();
                roc = ROC(Close, RocPeriod);
                adx = ADX(AdxPeriod);
                AddChartIndicator(vwap);
                AddChartIndicator(roc);
                AddChartIndicator(adx);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBars[0] < Math.Max(RocPeriod, AdxPeriod))
                return;

            // Calculate Net Percentage Change
            double netPercentChange = (Close[0] - previousClose) / previousClose * 100;
            previousClose = Close[0];

            // Determine Market Regime
            bool isTrending = Math.Abs(netPercentChange) > NetPercentChangeThreshold && adx[0] > AdxThreshold;

            // Predictive Enhancement: ROC Divergence and Market Regime
            double currentROC = roc[0];
            double priceToVWAP = Close[0] - vwap[0];

            // Long Entry: Trending market, ROC rising, and price near or above VWAP
            if (isTrending && currentROC > RocThreshold && Math.Abs(priceToVWAP) <= VwapBuffer)
            {
                if (Position.MarketPosition == MarketPosition.Flat)
                {
                    EnterLong("VWAPROC_Long");
                }
            }

            // Short Entry: Trending market, ROC falling, and price near or below VWAP
            if (isTrending && currentROC < -RocThreshold && Math.Abs(priceToVWAP) <= VwapBuffer)
            {
                if (Position.MarketPosition == MarketPosition.Flat)
                {
                    EnterShort("VWAPROC_Short");
                }
            }

            // Exit Logic: Divergence or crossing VWAP
            if (Position.MarketPosition == MarketPosition.Long && priceToVWAP < -VwapBuffer)
            {
                ExitLong("ExitLongVWAP", "VWAPROC_Long");
            }
            else if (Position.MarketPosition == MarketPosition.Short && priceToVWAP > VwapBuffer)
            {
                ExitShort("ExitShortVWAP", "VWAPROC_Short");
            }
        }
    }
}
