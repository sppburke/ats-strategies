// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 99-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 99-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy33 (Strategy 70; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate/AutoStrategy33.cs
// Download: downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs
// ParabolicStopFraction replaces 0.0175 (initial parabolic stop as a fraction of price).
// PsychologicalLinePeriod replaces 10 (PsychologicalLine period in the chart and both entry rules).
// LongCrossLevel replaces 21.600000000076 (upward crossing level for a long entry).
// CrossLookbackBars replaces 1 (CrossAbove lookback in bars).
// ShortLevel replaces 17.100000000081 (upper threshold for the short condition).

//
// Copyright (C) 2023, NinjaTrader LLC <www.ninjatrader.com>.
// NinjaTrader reserves the right to modify or overwrite this NinjaScript component with each release.
//
#region Using declarations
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
#endregion

// This namespace holds strategies in this folder and is required. Do not change it.
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class AutoStrategy33Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy33Optimized";
				SupportsOptimizationGraph                 = false;
				Description = "OPTIMIZED version of the author's open-source ATS class AutoStrategy33 (Strategy 70; not the author's settings).";

				ParabolicStopFraction = 0.0175;
				PsychologicalLinePeriod = 10;
				LongCrossLevel = 21.600000000076;
				CrossLookbackBars = 1;
				ShortLevel = 17.100000000081;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 99-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.0325; PsychologicalLinePeriod = 9; LongCrossLevel = 35.6000000001; CrossLookbackBars = 4;
				ShortLevel = 6.0666666667;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(PsychologicalLine(PsychologicalLinePeriod));
				AddChartIndicator(Range());
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossAbove(PsychologicalLine(PsychologicalLinePeriod), LongCrossLevel, CrossLookbackBars))
				EnterLong();

			if (PsychologicalLine(PsychologicalLinePeriod)[0].ApproxCompare(ShortLevel) < 0)
				EnterShort();
		}

		[NinjaScriptProperty]
		[Range(0.000001, 1.0)]
		[Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PsychologicalLinePeriod", Order = 2, GroupName = "0. Optimized version")]
		public int PsychologicalLinePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 100.0)]
		[Display(Name = "LongCrossLevel", Order = 3, GroupName = "0. Optimized version")]
		public double LongCrossLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 100.0)]
		[Display(Name = "ShortLevel", Order = 5, GroupName = "0. Optimized version")]
		public double ShortLevel { get; set; }
	}
}
