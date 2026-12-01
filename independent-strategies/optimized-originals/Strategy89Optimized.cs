// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-12-01; none of the candidates compared on the four markets beat them) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy89 (Strategy 89; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).
// Reference: boxsrc/Strategies/ATS/Strategy89/Strategy89.cs
// Archive: downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs
// AtrPeriod replaces 14 (ATR lookback on the primary series).
// TargetToStopRatio replaces 2 (factor multiplying atrMultiplier for the target distance).
// EntryOffsetTicks replaces 2 (bid/ask offset in both entry limit prices).
// MinPrimaryBarIndex replaces 20 (minimum zero-based primary index for processing an update).
// The code uses the 100-tick EMA and primary ATR. Entries use primary updates. Explicit exits run on every series after warm-up.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy89OptimizedEachTick), tuned on that shorter tick history (README.md lists them).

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
    public class Strategy89Optimized : Strategy
    {
        // Input parameters
        private double atrMultiplier = 1.0; // Stop distance based on ATR
        private int emaPeriod = 21; // EMA period
        private int tickChartInterval = 100; // Tick interval for entries

        private EMA emaTrend;
        private ATR atrVolatility;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy89 (Strategy 89; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).";
                Name = "Strategy89Optimized";
                Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnEachTick
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;

                AtrPeriod = 14;
                TargetToStopRatio = 2;
                EntryOffsetTicks = 2;
                MinPrimaryBarIndex = 20;
                // ---- OPTIMIZED DEFAULTS (2026-12-01: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
            }
            else if (State == State.Configure)
            {
                AddDataSeries(Data.BarsPeriodType.Tick, tickChartInterval); // Add tick-based data series
                AddDataSeries(Data.BarsPeriodType.Minute, 5); // Add 5-minute data series for trend confirmation
            }
            else if (State == State.DataLoaded)
            {
                emaTrend = EMA(BarsArray[1], emaPeriod); // EMA on 5-minute chart
                atrVolatility = ATR(BarsArray[0], AtrPeriod); // ATR on tick chart
            }
        }

        protected override void OnBarUpdate()
        {
            // Ensure there is enough data for calculations
            if (CurrentBars[0] < MinPrimaryBarIndex || CurrentBars[1] < emaPeriod) return;

            // Check trend bias on the 5-minute chart
            bool isUptrend = Close[0] > emaTrend[0];
            bool isDowntrend = Close[0] < emaTrend[0];

            // Define stop-loss and take-profit levels
            double stopLoss = atrVolatility[0] * atrMultiplier;
            double takeProfit = atrVolatility[0] * (atrMultiplier * TargetToStopRatio);

            // Entry conditions (executed on the tick chart)
            if (BarsInProgress == 0)
            {
                if (isUptrend && Low[0] > emaTrend[0])
                {
                    EnterShortLimit(0, GetCurrentBid() - EntryOffsetTicks * TickSize, "ShortEntry");
                }
                else if (isDowntrend && High[0] < emaTrend[0])
                {
                    EnterLongLimit(0, GetCurrentAsk() + EntryOffsetTicks * TickSize, "LongEntry");
                }
            }

            // Exit conditions (executed on the tick chart)
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ExitShortLimit(0, Position.AveragePrice + takeProfit, "TakeProfit", "ShortEntry");
                ExitShortStopMarket(0, Position.AveragePrice - stopLoss, "StopLoss", "ShortEntry");
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ExitLongLimit(0, Position.AveragePrice - takeProfit, "TakeProfit", "LongEntry");
                ExitLongStopMarket(0, Position.AveragePrice + stopLoss, "StopLoss", "LongEntry");
            }
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "TargetToStopRatio", Order = 2, GroupName = "0. Optimized version")]
        public double TargetToStopRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "EntryOffsetTicks", Order = 3, GroupName = "0. Optimized version")]
        public int EntryOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MinPrimaryBarIndex", Order = 4, GroupName = "0. Optimized version")]
        public int MinPrimaryBarIndex { get; set; }
    }
}
