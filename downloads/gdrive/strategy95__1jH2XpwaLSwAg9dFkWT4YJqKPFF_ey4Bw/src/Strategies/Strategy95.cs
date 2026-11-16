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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy95 : Strategy
    {
        private MACD macd;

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
                Description = "Adaptive MACD Cross Strategy that adjusts its logic intraday based on regime conditions.";
                Name = "Strategy95";
                Calculate = Calculate.OnBarClose;
                RegimeThreshold = 0.0;       // If MACD histogram >= 0, consider regime favorable
                UnfavorableAction = 0;       // 0 = flip logic by default
                ReducedPositionSize = 0.5;   // Use half the position size when reducing exposure
                Quantity = 1;                // Base trade size
                EntriesPerDirection = 1;
                ExitOnSessionCloseSeconds = 30;
                IsInstantiatedOnEachOptimizationIteration = true;
            }
            else if (State == State.Configure)
            {
                // Initialize MACD indicator with default parameters (12,26,9)
                macd = MACD(12, 26, 9);
                AddChartIndicator(macd);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < 26)
                return;

            // Calculate the MACD histogram as the difference between the MACD line and the Signal line.
            double hist = macd.Default[0] - macd.Avg[0];
            bool favorableRegime = (hist >= RegimeThreshold);
            bool unfavorableRegime = !favorableRegime;

            // Standard MACD cross signals
            bool crossUp = CrossAbove(macd.Default, macd.Avg, 1);
            bool crossDown = CrossBelow(macd.Default, macd.Avg, 1);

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
