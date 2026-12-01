// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 1-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy88 (Strategy 75; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate_Batch3/AutoStrategy88.cs
// Archive: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy88.cs
// ProfitTargetFraction replaces 0.04 (profit target as a fraction of price).
// TrailStopFraction replaces 0.02 (trailing-stop distance as a fraction of price).
// WilliamsRPeriod replaces 15 (length of the signal and its chart indicator).
// WilliamsRLevel replaces -47.999999999948 (Williams %R approximate-equality level).
// VolumeThreshold replaces 24600 (lower bound on the current VolumeUpDown value).
//
// Copyright (C) 2023, NinjaTrader LLC <www.ninjatrader.com>.
// NinjaTrader reserves the right to modify or overwrite this NinjaScript component with each release.
//
// Platform settings of the study's runs: EntriesPerDirection = 5.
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
	public class AutoStrategy88Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				EntriesPerDirection = 5;   // the set-up of the study's runs (not set in the author's file)
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy88 (Strategy 75; not the author's settings).";
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy88Optimized";
				SupportsOptimizationGraph                 = false;
				ProfitTargetFraction = 0.04;
				TrailStopFraction = 0.02;
				WilliamsRPeriod = 15;
				WilliamsRLevel = -47.999999999948;
				VolumeThreshold = 24600;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 1-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ProfitTargetFraction = 0.0275; TrailStopFraction = 0.01; WilliamsRPeriod = 9;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, ProfitTargetFraction);
				SetTrailStop(CalculationMode.Percent, TrailStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(WilliamsR(WilliamsRPeriod));
				AddChartIndicator(WilliamsR(14));
				AddChartIndicator(VolumeUpDown());
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if ((WilliamsR(WilliamsRPeriod)[0].ApproxCompare(WilliamsRLevel) == 0
				|| VolumeUpDown()[0].ApproxCompare(VolumeThreshold) > 0))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "ProfitTargetFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ProfitTargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "TrailStopFraction", Order = 2, GroupName = "0. Optimized version")]
		public double TrailStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "WilliamsRPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int WilliamsRPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(-100.0, 0.0)]
		[Display(Name = "WilliamsRLevel", Order = 4, GroupName = "0. Optimized version")]
		public double WilliamsRLevel { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "VolumeThreshold", Order = 5, GroupName = "0. Optimized version")]
		public int VolumeThreshold { get; set; }
	}
}
