// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 46-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 46-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy81 (Strategy 75; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/AI_Generate_Batch3/AutoStrategy81.cs
// Archived source: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy81.cs
// New settings and their source literals
// ParabolicStopFraction = 0.0125 in SetParabolicStop, as a fraction of the entry price.
// ChaikinFastPeriod = 3 in both ChaikinOscillator calls, for the fast EMA.
// ChaikinSlowPeriod = 10 in both ChaikinOscillator calls, for the slow EMA.
// ChaikinThreshold = -5380 in CrossBelow, as the oscillator level.
// CrossLookbackBars = 1 in CrossBelow, as the crossing lookback in bars.
// Platform settings of the study's runs: BarsRequiredToTrade = 1; EntriesPerDirection = 5; ExitOnSessionCloseSeconds = 1800.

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
	public class AutoStrategy81Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				ExitOnSessionCloseSeconds = 1800;   // the set-up of the study's runs (not set in the author's file)
				EntriesPerDirection = 5;   // the set-up of the study's runs (not set in the author's file)
				BarsRequiredToTrade = 1;   // the set-up of the study's runs (not set in the author's file)
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy81Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy81 (Strategy 75; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				ParabolicStopFraction = 0.0125;
				ChaikinFastPeriod = 3;
				ChaikinSlowPeriod = 10;
				ChaikinThreshold = -5380;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 46-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.01125; ChaikinSlowPeriod = 8; ChaikinThreshold = -3228; CrossLookbackBars = 2;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ChaikinOscillator(ChaikinFastPeriod, ChaikinSlowPeriod));
				AddChartIndicator(ChaikinMoneyFlow(20));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossBelow(ChaikinOscillator(ChaikinFastPeriod, ChaikinSlowPeriod), ChaikinThreshold, CrossLookbackBars))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(0.000001, 1.0)]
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
		[Display(Name = "ChaikinThreshold", Order = 4, GroupName = "0. Optimized version")]
		public int ChaikinThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 5, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
	}
}
