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
    public class AIStrategy9LongandShort : Strategy
    {
        private StdDev stdDev14;
        private StdDev stdDev15;
        private StdError stdError13;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "A strategy that uses Standard Deviation and Standard Error for entries and exits, with day-of-week conditions.";
                Name = "AIStrategy9LongandShort";
                IncludeTradeHistoryInBacktest = false;
                IsExitOnSessionCloseStrategy = true;
                IsInstantiatedOnEachOptimizationIteration = true;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                SupportsOptimizationGraph = false;
            }
            else if (State == State.DataLoaded)
            {
                stdDev14 = StdDev(14);
                stdDev15 = StdDev(15);
                stdError13 = StdError(13);
                AddChartIndicator(stdDev14);
                AddChartIndicator(stdDev15);
                AddChartIndicator(stdError13);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBars[0] < BarsRequiredToTrade)
                return;

            // Long Entry
            if (CrossBelow(stdDev14, 76.000000000062, 1)
                && (Times[0][0].DayOfWeek == DayOfWeek.Sunday || Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Friday))
            {
                EnterLong();
                ExitShort(); // Exit any existing short positions
            }

            // Short Entry
            if (CrossAbove(stdDev14, 76.000000000062, 1)
                && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday || Times[0][0].DayOfWeek == DayOfWeek.Thursday))
            {
                EnterShort();
                ExitLong(); // Exit any existing long positions
            }

            // Long Exit
            if (stdError13[0].ApproxCompare(stdError13[1]) == 0
                && (Times[0][0].DayOfWeek == DayOfWeek.Sunday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Saturday))
            {
                ExitLong();
            }

            // Short Exit
            if (stdError13[0].ApproxCompare(stdError13[1]) == 0
                && (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday || Times[0][0].DayOfWeek == DayOfWeek.Friday))
            {
                ExitShort();
            }
        }
    }
}