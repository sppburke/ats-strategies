// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 7-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 7-minute bars, and set RangeThresholdPoints = 21.6.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy67 (Strategy 70; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate/AutoStrategy67.cs
// Archive: downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs
// ParabolicStopFraction replaces 0.005 in SetParabolicStop (0.5% of entry price).
// RangeThresholdPoints replaces 148.000000000026 in CrossAbove (high minus low, in points).
// CrossLookbackBars replaces 1 in CrossAbove (bars searched for the crossing).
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
	public class AutoStrategy67Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy67Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy67 (Strategy 70; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				ParabolicStopFraction                     = 0.005;
				RangeThresholdPoints                      = 148.000000000026;
				CrossLookbackBars                         = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 7-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.0065; RangeThresholdPoints = 108.000000000026; CrossLookbackBars = 2;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(Range());
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossAbove(Range(), RangeThresholdPoints, CrossLookbackBars))
				EnterLong();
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
