// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 18-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 18-minute bars, and set StdDevThreshold = 13.2.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy77 (Strategy 75; not the author's settings).
// Reference: boxsrc/Strategies/ATS_CT/AutoStrategy77CT.cs
// Download: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy77.cs
// New settings and the literals they replace:
//   StdDevPeriod = 14 (period of the entry standard deviation).
//   StdDevThreshold = 76.000000000062 (entry standard-deviation threshold in price points).
//   EntryCrossLookback = 1 (lookback in bars for the downward cross).
//   StdErrorPeriod = 13 (period of both standard-error exit values).
//   ExitComparisonBarsAgo = 1 (bars ago for the second standard-error plot in the exit comparison).
// The reference shifts each primary timestamp forward one hour for Eastern weekday tests on a Central clock.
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
	public class AutoStrategy77Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsExitOnSessionCloseStrategy              = true;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy77Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy77 (Strategy 75; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				StdDevPeriod = 14;
				StdDevThreshold = 76.000000000062;
				EntryCrossLookback = 1;
				StdErrorPeriod = 13;
				ExitComparisonBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 18-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StdDevThreshold = 66.000000000062; EntryCrossLookback = 3; ExitComparisonBarsAgo = 3;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(StdDev(StdDevPeriod));
				AddChartIndicator(StdDev(15));
				AddChartIndicator(StdError(StdErrorPeriod));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossBelow(StdDev(StdDevPeriod), StdDevThreshold, EntryCrossLookback)
				&& (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Sunday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Friday))
				EnterLong();

			if (StdError(StdErrorPeriod)[0].ApproxCompare(StdError(StdErrorPeriod).Values[1][ExitComparisonBarsAgo]) == 0
				&& (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Sunday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Tuesday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Saturday))
				ExitLong();
		}

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StdDevPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int StdDevPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "StdDevThreshold", Order = 2, GroupName = "0. Optimized version")]
		public double StdDevThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 3, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StdErrorPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int StdErrorPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "ExitComparisonBarsAgo", Order = 5, GroupName = "0. Optimized version")]
		public int ExitComparisonBarsAgo { get; set; }
	}
}
