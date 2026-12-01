// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 22-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 22-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy98 (Strategy 81; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_81_AIBactch3/AutoStrategy98.cs
// Author download: downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs
// ParabolicStopFraction replaces 0.0125 (initial parabolic stop, fraction of entry price).
// AdxPeriod replaces 14 (ADX length in both the entry and the chart).
// AdxThreshold replaces 40.800000000032 (ADX crossing level).
// CrossLookbackBars replaces 1 (bar lookback for CrossAbove).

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
	public class AutoStrategy98Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy98 (Strategy 81; not the author's settings).";
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy98Optimized";
				SupportsOptimizationGraph                 = false;

				ParabolicStopFraction = 0.0125;
				AdxPeriod = 14;
				AdxThreshold = 40.800000000032;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 22-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.0145; AdxPeriod = 8; AdxThreshold = 55.800000000032; CrossLookbackBars = 3;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ADX(AdxPeriod));
				AddChartIndicator(ADL());
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossAbove(ADX(AdxPeriod), AdxThreshold, CrossLookbackBars)
				&& (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday || Times[0][0].DayOfWeek == DayOfWeek.Saturday))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int AdxPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 100.0)]
		[Display(Name = "AdxThreshold", Order = 3, GroupName = "0. Optimized version")]
		public double AdxThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
	}
}
