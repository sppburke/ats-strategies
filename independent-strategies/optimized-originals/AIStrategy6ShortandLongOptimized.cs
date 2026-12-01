// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 19-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 19-minute bars, and set RangeThresholdPoints = 29.6000000000052.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AIStrategy6ShortandLong (Strategy 6 (AI series); not the author's settings).
// Reference source: boxsrc/Strategies/ATS/AI6and9LongShort/AIStrategy6ShortandLong.cs
// Archived download: downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs
// New settings and the author's literals they replace:
//   ParabolicStopFraction (the author's literal: 0.005), the parabolic stop in CalculationMode.Percent.
//   RangeThresholdPoints (the author's literal: 148.000000000026), the price-point threshold in both cross tests.
//   CrossLookbackBars (the author's literal: 1), the look-back in bars in both cross tests.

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
    public class AIStrategy6ShortandLongOptimized : Strategy
    {
        private Range range;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class AIStrategy6ShortandLong (Strategy 6 (AI series); not the author's settings).";
                Name = "AIStrategy6ShortandLongOptimized";
                IncludeTradeHistoryInBacktest = false;
                IsInstantiatedOnEachOptimizationIteration = true;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                SupportsOptimizationGraph = false;

                ParabolicStopFraction = 0.005;
                RangeThresholdPoints = 148.000000000026;
                CrossLookbackBars = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 19-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                ParabolicStopFraction = 0.004; CrossLookbackBars = 2;
            }
            else if (State == State.Configure)
            {
                SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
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

            if (CrossAbove(range, RangeThresholdPoints, CrossLookbackBars))
            {
                EnterLong();
                ExitShort();
            }
            else if (CrossBelow(range, RangeThresholdPoints, CrossLookbackBars))
            {
                EnterShort();
                ExitLong();
            }
        }

        [NinjaScriptProperty]
        [Range(double.Epsilon, 1.0)]
        [Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
        public double ParabolicStopFraction { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RangeThresholdPoints", Order = 2, GroupName = "0. Optimized version")]
        public double RangeThresholdPoints { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossLookbackBars", Order = 3, GroupName = "0. Optimized version")]
        public int CrossLookbackBars { get; set; }
    }
}