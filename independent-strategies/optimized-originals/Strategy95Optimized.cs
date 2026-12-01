// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 36-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 36-minute bars, and set RegimeThreshold = 1.4.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy95 (Strategy 95; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy95/Strategy95.cs
// Archive source: downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs
// New settings and reference literals:
//   MacdFastPeriod (the author's literal: 12)
//   MacdSlowPeriod (the author's literal: 26)
//   MacdSignalPeriod (the author's literal: 9)
//   WarmupBars (the author's literal: 26)
//   CrossLookbackBars (the author's literal: 1)

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy95Optimized : Strategy
    {
        private MACD macd;

        #region Optimized settings
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int MacdFastPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
        public int MacdSlowPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
        public int MacdSignalPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "WarmupBars", Order = 4, GroupName = "0. Optimized version")]
        public int WarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossLookbackBars", Order = 5, GroupName = "0. Optimized version")]
        public int CrossLookbackBars { get; set; }
        #endregion

        #region Parameters
        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RegimeThreshold", Order = 1, GroupName = "Parameters")]
        public double RegimeThreshold { get; set; } // If MACD histogram >= this value, regime is favorable

        [NinjaScriptProperty]
        [Display(Name = "UnfavorableAction", Order = 2, GroupName = "Parameters")]
        public int UnfavorableAction { get; set; } // 0 = flip logic, 1 = reduce position size, 2 = sit out

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "ReducedPositionSize", Order = 3, GroupName = "Parameters")]
        public double ReducedPositionSize { get; set; } // Fraction of base quantity to trade when reducing position size

        [NinjaScriptProperty]
        [Display(Name = "Quantity", Order = 4, GroupName = "Parameters")]
        public int Quantity { get; set; } // Base quantity for trades
        #endregion

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy95 (Strategy 95; not the author's settings).";
                Name = "Strategy95Optimized";
                Calculate = Calculate.OnBarClose;
                MacdFastPeriod = 12;
                MacdSlowPeriod = 26;
                MacdSignalPeriod = 9;
                WarmupBars = 26;
                CrossLookbackBars = 1;
                RegimeThreshold = 0.0;       // If MACD histogram >= 0, consider regime favorable
                UnfavorableAction = 0;       // 0 = flip logic by default
                ReducedPositionSize = 0.5;   // Use half the position size when reducing exposure
                Quantity = 1;                // Base trade size
                EntriesPerDirection = 1;
                ExitOnSessionCloseSeconds = 30;
                IsInstantiatedOnEachOptimizationIteration = true;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 36-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                MacdFastPeriod = 8; MacdSlowPeriod = 17; MacdSignalPeriod = 13; RegimeThreshold = 7; UnfavorableAction = 2;
                ReducedPositionSize = 0.1;
            }
            else if (State == State.Configure)
            {
                // Initialize MACD indicator with default parameters (12,26,9)
                macd = MACD(MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
                AddChartIndicator(macd);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < WarmupBars)
                return;

            // Calculate the MACD histogram as the difference between the MACD line and the Signal line.
            double hist = macd.Default[0] - macd.Avg[0];
            bool favorableRegime = (hist >= RegimeThreshold);
            bool unfavorableRegime = !favorableRegime;

            // Standard MACD cross signals
            bool crossUp = CrossAbove(macd.Default, macd.Avg, CrossLookbackBars);
            bool crossDown = CrossBelow(macd.Default, macd.Avg, CrossLookbackBars);

            // Adaptive trading logic
            if (favorableRegime)
            {
                // Standard logic: Buy on cross up, sell on cross down.
                if (crossUp && Position.MarketPosition != MarketPosition.Long)
                {
                    if (Position.MarketPosition == MarketPosition.Short)
                        ExitShort("ExitShort");
                    EnterLong(Quantity, "LongEntry");
                }
                else if (crossDown && Position.MarketPosition != MarketPosition.Short)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        ExitLong("ExitLong");
                    EnterShort(Quantity, "ShortEntry");
                }
            }
            else // unfavorable regime
            {
                if (UnfavorableAction == 0)
                {
                    // Flip logic: Reverse the signals (buy on cross down, sell on cross up).
                    if (crossDown && Position.MarketPosition != MarketPosition.Long)
                    {
                        if (Position.MarketPosition == MarketPosition.Short)
                            ExitShort("ExitShort_Flip");
                        EnterLong(Quantity, "LongEntry_Flip");
                    }
                    else if (crossUp && Position.MarketPosition != MarketPosition.Short)
                    {
                        if (Position.MarketPosition == MarketPosition.Long)
                            ExitLong("ExitLong_Flip");
                        EnterShort(Quantity, "ShortEntry_Flip");
                    }
                }
                else if (UnfavorableAction == 1)
                {
                    // Reduce position size: use standard signals but with a reduced quantity.
                    int reducedQty = Math.Max(1, (int)Math.Round(Quantity * ReducedPositionSize));
                    if (crossUp && Position.MarketPosition != MarketPosition.Long)
                    {
                        if (Position.MarketPosition == MarketPosition.Short)
                            ExitShort("ExitShort_Reduce");
                        EnterLong(reducedQty, "LongEntry_Reduce");
                    }
                    else if (crossDown && Position.MarketPosition != MarketPosition.Short)
                    {
                        if (Position.MarketPosition == MarketPosition.Long)
                            ExitLong("ExitLong_Reduce");
                        EnterShort(reducedQty, "ShortEntry_Reduce");
                    }
                }
                else if (UnfavorableAction == 2)
                {
                    // Sit out: do not enter new trades in an unfavorable regime.
                    // Optionally, you could add logic to exit existing positions.
                }
            }
        }
    }
}
