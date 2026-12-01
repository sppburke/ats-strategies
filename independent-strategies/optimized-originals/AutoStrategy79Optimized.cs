// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 6-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 6-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy79 (Strategy 81; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_81_AIBactch3/AutoStrategy79.cs
// Archive: downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs
// Also distributed with Strategy 75: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy79.cs
// New settings and the literals they replace:
//   ProfitTargetFraction = 0.0125 (profit target as a fraction of the entry price).
//   TrailStopFraction = 0.01 (trailing-stop distance as a fraction of price).
//   FastPeriod = 3 (fast Chaikin period used in the signal and its matching chart plot).
//   SlowPeriod = 10 (slow Chaikin period used in the signal and its matching chart plot).
//   CrossBelowThreshold = 17200 (Chaikin level crossed from above).
//   CrossLookbackBars = 1 (lookback in bars for CrossBelow).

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
	public class AutoStrategy79Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy79Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy79 (Strategy 81; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				ProfitTargetFraction = 0.0125;
				TrailStopFraction = 0.01;
				FastPeriod = 3;
				SlowPeriod = 10;
				CrossBelowThreshold = 17200;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 6-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ProfitTargetFraction = 0.0075; TrailStopFraction = 0.014; FastPeriod = 5; SlowPeriod = 14; CrossBelowThreshold = 10320;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, ProfitTargetFraction);
				SetTrailStop(CalculationMode.Percent, TrailStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ChaikinOscillator(FastPeriod, SlowPeriod));
				AddChartIndicator(ChaikinOscillator(4, 12));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossBelow(ChaikinOscillator(FastPeriod, SlowPeriod), CrossBelowThreshold, CrossLookbackBars))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, double.MaxValue)]
		[Display(Name = "ProfitTargetFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ProfitTargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "TrailStopFraction", Order = 2, GroupName = "0. Optimized version")]
		public double TrailStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FastPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int FastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SlowPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int SlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "CrossBelowThreshold", Order = 5, GroupName = "0. Optimized version")]
		public int CrossBelowThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 6, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
	}
}
