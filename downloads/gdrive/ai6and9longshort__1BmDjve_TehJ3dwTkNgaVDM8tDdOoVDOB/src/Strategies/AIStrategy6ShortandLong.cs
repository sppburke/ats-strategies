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
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class AIStrategy6ShortandLong : Strategy
    {
        private Range range;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "A strategy that goes long when Range crosses above a threshold and short when it crosses below.";
                Name = "AIStrategy6ShortandLong";
                IncludeTradeHistoryInBacktest = false;
                IsInstantiatedOnEachOptimizationIteration = true;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                SupportsOptimizationGraph = false;
            }
            else if (State == State.Configure)
            {
                SetParabolicStop(CalculationMode.Percent, 0.005);
            }
            else if (State == State.DataLoaded)
            {
                range = Range();
                AddChartIndicator(range);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBars[0] < BarsRequiredToTrade)
                return;

            if (CrossAbove(range, 148.000000000026, 1))
            {
                EnterLong();
                ExitShort();
            }
            else if (CrossBelow(range, 148.000000000026, 1))
            {
                EnterShort();
                ExitLong();
            }
        }
    }
}