// ---- OPTIMIZED EACH-TICK VARIANT (2026-12-01) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 11-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 11-minute bars, and set VwapBuffer = 0.002 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant is VWAPROC_ADXStrategyOptimized.cs; how both were made: README.md beside this file.
// Each-tick Strategy 88 study variant with an optional entry limit per primary bar.
// OPTIMIZED version of the author's open-source ATS class VWAPROC_ADXStrategy (Strategy 88; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy88/VWAPROCADXStrategy.cs
// Archive source: downloads/gdrive/strategy88__1fEIvnCHDaUexFm31PfNZ1bC-P0U3tFu9/src/Strategies/VWAPROCADXStrategy.cs
// New settings: none. The reference exposes the periods, thresholds and VWAP buffer.
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class VWAPROC_ADXStrategyOptimizedEachTick : Strategy
    {
        #region Variables
        private VWAPx vwap;
        private ROC roc;
        private ADX adx;
        private double previousClose;
        private int entriesThisBar;
        #endregion

        #region Properties
        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxEntriesPerBar", GroupName = "0. Optimized version", Order = 0)]
        public int MaxEntriesPerBar { get; set; }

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
                Description = "OPTIMIZED version of the author's open-source ATS class VWAPROC_ADXStrategy (Strategy 88; not the author's settings). VWAP + ROC Strategy with Net Percentage Change and ADX thresholds as parameters.";
                Name = "VWAPROC_ADXStrategyOptimizedEachTick";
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
                MaxEntriesPerBar = 0;
                AdxThreshold = 25;
                NetPercentChangeThreshold = 0.1;
                RocThreshold = 0.5;
                VwapBuffer = 0.01;
                RocPeriod = 14;
                AdxPeriod = 14;
                // ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-12-01 on the tick history). The lines above are the values this class started from. ----
                NetPercentChangeThreshold = 0.005; RocThreshold = 0.6; RocPeriod = 8; AdxPeriod = 20;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(Data.BarsPeriodType.Tick, 1); // Tick data for precise execution
            }
            else if (State == State.DataLoaded)
            {
                vwap = VWAPx();
                vwap.NumDeviations = 0;
                roc = ROC(Close, RocPeriod);
                adx = ADX(AdxPeriod);
                AddChartIndicator(vwap);
                AddChartIndicator(roc);
                AddChartIndicator(adx);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress == 0 && IsFirstTickOfBar)
                entriesThisBar = 0;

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
                if (Position.MarketPosition == MarketPosition.Flat && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
                {
                    entriesThisBar++;
                    EnterLong("VWAPROC_Long");
                }
            }

            // Short Entry: Trending market, ROC falling, and price near or below VWAP
            if (isTrending && currentROC < -RocThreshold && Math.Abs(priceToVWAP) <= VwapBuffer)
            {
                if (Position.MarketPosition == MarketPosition.Flat && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
                {
                    entriesThisBar++;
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
