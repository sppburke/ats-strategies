// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 55-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 55-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy78 (Strategy 75; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate_Batch3/AutoStrategy78.cs
// Archive: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy78.cs
// ParabolicStopFraction = 0.0175 (initial parabolic stop distance as a fraction of entry price).
// ChaikinFastPeriod = 3 (fast EMA period in both oscillator calls).
// ChaikinSlowPeriod = 10 (slow EMA period in both oscillator calls).
// ChaikinEntryThreshold = 8660 (current-bar oscillator entry threshold).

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
	public class AutoStrategy78Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy78Optimized";
				SupportsOptimizationGraph                 = false;
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy78 (Strategy 75; not the author's settings).";

				ParabolicStopFraction    = 0.0175;
				ChaikinFastPeriod        = 3;
				ChaikinSlowPeriod        = 10;
				ChaikinEntryThreshold    = 8660;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 55-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.0125; ChaikinFastPeriod = 4; ChaikinEntryThreshold = 15150;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ChaikinOscillator(ChaikinFastPeriod, ChaikinSlowPeriod));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (ChaikinOscillator(ChaikinFastPeriod, ChaikinSlowPeriod)[0].ApproxCompare(ChaikinEntryThreshold) > 0)
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ChaikinFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int ChaikinFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ChaikinSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int ChaikinSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "ChaikinEntryThreshold", Order = 4, GroupName = "0. Optimized version")]
		public int ChaikinEntryThreshold { get; set; }
	}
}
