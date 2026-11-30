// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 42-minute bars, the defaults of this class (MNQ: the same; the micros were not simulated).
// Chart on ES: 42-minute bars, the same settings (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant (Strategy89Optimized.cs) follows when the class's turn in the study comes; how both were made: README.md beside this file.
// Each-tick study copy of Strategy89Optimized with an optional primary-bar entry limit (0 = unlimited).
// OPTIMIZED version of the author's open-source ATS class Strategy89 (Strategy 89; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy89/Strategy89.cs
// Archive: downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs
// AtrPeriod replaces 14 (ATR lookback on the primary series).
// TargetToStopRatio replaces 2 (factor multiplying atrMultiplier for the target distance).
// EntryOffsetTicks replaces 2 (bid/ask offset in both entry limit prices).
// MinPrimaryBarIndex replaces 20 (minimum zero-based primary index for processing an update).
// The code uses the 100-tick EMA and primary ATR. Entries use primary updates. Explicit exits run on every series after warm-up.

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
    public class Strategy89OptimizedEachTick : Strategy
    {
        // Input parameters
        private double atrMultiplier = 1.0; // Stop distance based on ATR
        private int emaPeriod = 21; // EMA period
        private int tickChartInterval = 100; // Tick interval for entries

        private EMA emaTrend;
        private ATR atrVolatility;
        private int entriesThisBar;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy89 (Strategy 89; not the author's settings).";
                Name = "Strategy89OptimizedEachTick";
                Calculate = Calculate.OnEachTick;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;

                AtrPeriod = 14;
                TargetToStopRatio = 2;
                EntryOffsetTicks = 2;
                MinPrimaryBarIndex = 20;
                MaxEntriesPerBar = 0;
                // ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
                EntryOffsetTicks = 0; MaxEntriesPerBar = 2;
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
            if (BarsInProgress == 0 && IsFirstTickOfBar)
                entriesThisBar = 0;

            // Ensure there is enough data for calculations
            if (CurrentBars[0] < MinPrimaryBarIndex || CurrentBars[1] < emaPeriod) return;

            // Check trend bias on the 5-minute chart
            bool isUptrend = Close[0] > emaTrend[0];
            bool isDowntrend = Close[0] < emaTrend[0];

            // Define stop-loss and take-profit levels
            double stopLoss = atrVolatility[0] * atrMultiplier;
            double takeProfit = atrVolatility[0] * (atrMultiplier * TargetToStopRatio);

            // Entry conditions (executed on the tick chart)
            if (BarsInProgress == 0 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
            {
                if (isUptrend && Low[0] > emaTrend[0])
                {
                    if (MaxEntriesPerBar > 0 && Position.MarketPosition != MarketPosition.Short)
                        entriesThisBar++;
                    EnterShortLimit(0, GetCurrentBid() - EntryOffsetTicks * TickSize, "ShortEntry");
                }
                else if (isDowntrend && High[0] < emaTrend[0])
                {
                    if (MaxEntriesPerBar > 0 && Position.MarketPosition != MarketPosition.Long)
                        entriesThisBar++;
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

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxEntriesPerBar", Order = 5, GroupName = "0. Optimized version")]
        public int MaxEntriesPerBar { get; set; }
    }
}
