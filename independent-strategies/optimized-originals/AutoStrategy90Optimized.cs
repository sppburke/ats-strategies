// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 44-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 44-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy90 (Strategy 75; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate_Batch3/AutoStrategy90.cs
// Archive: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy90.cs
// Each setting replaces the following source literal.
// ProfitTargetFraction = 0.0375
// TrailingStopFraction = 0.0175
// WilliamsPeriod = 14
// WilliamsLevel = -47.999999999948
// UpVolumeThreshold = 24600
// VolumeBarsAgo = 1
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
	public class AutoStrategy90Optimized : Strategy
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
				Name                                      = "AutoStrategy90Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy90 (Strategy 75; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				ProfitTargetFraction = 0.0375;
				TrailingStopFraction = 0.0175;
				WilliamsPeriod = 14;
				WilliamsLevel = -47.999999999948;
				UpVolumeThreshold = 24600;
				VolumeBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 44-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ProfitTargetFraction = 0.015; TrailingStopFraction = 0.0225; UpVolumeThreshold = 16400; VolumeBarsAgo = 0;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, ProfitTargetFraction);
				SetTrailStop(CalculationMode.Percent, TrailingStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(WilliamsR(WilliamsPeriod));
				AddChartIndicator(VolumeUpDown());
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if ((WilliamsR(WilliamsPeriod)[0].ApproxCompare(WilliamsLevel) == 0
				|| VolumeUpDown()[VolumeBarsAgo].ApproxCompare(UpVolumeThreshold) > 0))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(0.000001, 1.0)]
		[Display(Name = "ProfitTargetFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ProfitTargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(0.000001, 1.0)]
		[Display(Name = "TrailingStopFraction", Order = 2, GroupName = "0. Optimized version")]
		public double TrailingStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "WilliamsPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int WilliamsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(-100.0, 0.0)]
		[Display(Name = "WilliamsLevel", Order = 4, GroupName = "0. Optimized version")]
		public double WilliamsLevel { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "UpVolumeThreshold", Order = 5, GroupName = "0. Optimized version")]
		public int UpVolumeThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0, 1)]
		[Display(Name = "VolumeBarsAgo", Order = 6, GroupName = "0. Optimized version")]
		public int VolumeBarsAgo { get; set; }
	}
}
