// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 5-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 5-minute bars, and set EntryStdDevLevel = 11.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AIStrategy9LongandShort (Strategy 75; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI6and9LongShort/AIStrategy9LongandShort.cs
// Download: downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy9LongandShort.cs
// EntryStdDevPeriod replaces 14 (entry standard deviation period).
// EntryStdDevLevel replaces 76.000000000062 (level for both crosses, in price points).
// EntryCrossLookback replaces 1 (number of bars searched for either cross).
// ExitStdErrorPeriod replaces 13 (period of the regression line used for exits).
// ExitComparisonBarsAgo replaces 1 (earlier bar compared with the current regression value).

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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class AIStrategy9LongandShortOptimized : Strategy
    {
        private StdDev stdDev14;
        private StdDev stdDev15;
        private StdError stdError13;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class AIStrategy9LongandShort (Strategy 75; not the author's settings).";
                Name = "AIStrategy9LongandShortOptimized";
                IncludeTradeHistoryInBacktest = false;
                IsExitOnSessionCloseStrategy = true;
                IsInstantiatedOnEachOptimizationIteration = true;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                SupportsOptimizationGraph = false;
                EntryStdDevPeriod = 14;
                EntryStdDevLevel = 76.000000000062;
                EntryCrossLookback = 1;
                ExitStdErrorPeriod = 13;
                ExitComparisonBarsAgo = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 5-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                EntryStdDevPeriod = 25; EntryStdDevLevel = 55; ExitComparisonBarsAgo = 2;
            }
            else if (State == State.DataLoaded)
            {
                stdDev14 = StdDev(EntryStdDevPeriod);
                stdDev15 = StdDev(15);
                stdError13 = StdError(ExitStdErrorPeriod);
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
            if (CrossBelow(stdDev14, EntryStdDevLevel, EntryCrossLookback)
                && (Times[0][0].DayOfWeek == DayOfWeek.Sunday || Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Friday))
            {
                EnterLong();
                ExitShort(); // Exit any existing short positions
            }

            // Short Entry
            if (CrossAbove(stdDev14, EntryStdDevLevel, EntryCrossLookback)
                && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday || Times[0][0].DayOfWeek == DayOfWeek.Thursday))
            {
                EnterShort();
                ExitLong(); // Exit any existing long positions
            }

            // Long Exit
            if (stdError13[0].ApproxCompare(stdError13[ExitComparisonBarsAgo]) == 0
                && (Times[0][0].DayOfWeek == DayOfWeek.Sunday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Saturday))
            {
                ExitLong();
            }

            // Short Exit
            if (stdError13[0].ApproxCompare(stdError13[ExitComparisonBarsAgo]) == 0
                && (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday || Times[0][0].DayOfWeek == DayOfWeek.Friday))
            {
                ExitShort();
            }
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "EntryStdDevPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int EntryStdDevPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "EntryStdDevLevel", Order = 2, GroupName = "0. Optimized version")]
        public double EntryStdDevLevel { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "EntryCrossLookback", Order = 3, GroupName = "0. Optimized version")]
        public int EntryCrossLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ExitStdErrorPeriod", Order = 4, GroupName = "0. Optimized version")]
        public int ExitStdErrorPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "ExitComparisonBarsAgo", Order = 5, GroupName = "0. Optimized version")]
        public int ExitComparisonBarsAgo { get; set; }
    }
}