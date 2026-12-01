// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 37-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 37-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy76 (Strategy 75; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate_Batch3/AutoStrategy76.cs
// Archived download: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy76.cs
// TargetFraction replaces 0.0075 in the profit target (fraction of entry price).
// StopFraction replaces 0.0075 in the stop loss (fraction of entry price).
// AroonPeriod replaces 14 in the signal and the chart indicator.
// CrossAboveLevel replaces -100 in the Aroon cross.
// CrossLookbackBars replaces 1 in the CrossAbove lookback.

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
	public class AutoStrategy76Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy76Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy76 (Strategy 75; not the author's settings).";
				SupportsOptimizationGraph                 = false;
				TargetFraction = 0.0075;
				StopFraction = 0.0075;
				AroonPeriod = 14;
				CrossAboveLevel = -100;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 37-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StopFraction = 0.01; AroonPeriod = 8; CrossAboveLevel = -70;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, TargetFraction);
				SetStopLoss(CalculationMode.Percent, StopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(AroonOscillator(AroonPeriod));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossAbove(AroonOscillator(AroonPeriod), CrossAboveLevel, CrossLookbackBars))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(0.000001, 1.0)]
		[Display(Name = "TargetFraction", Order = 1, GroupName = "0. Optimized version")]
		public double TargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(0.000001, 0.999999)]
		[Display(Name = "StopFraction", Order = 2, GroupName = "0. Optimized version")]
		public double StopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AroonPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int AroonPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(-100, 99)]
		[Display(Name = "CrossAboveLevel", Order = 4, GroupName = "0. Optimized version")]
		public int CrossAboveLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 5, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
	}
}
