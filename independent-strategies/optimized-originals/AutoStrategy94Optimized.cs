// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 72-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 72-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy94 (Strategy 81; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_81_AIBactch3/AutoStrategy94.cs
// Archived source: downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs
// ExitStartOffsetMinutes replaces -105 (signed minutes from the actual session end to the start of the timed exit).
// ExitWindowMinutes replaces 60 (minutes from the timed exit start to its end).
// ProfitTargetFraction replaces 0.03 (profit target as a fraction of the entry price).
// TrailStopFraction replaces 0.015 (trailing stop distance as a fraction of price).
// FoscPeriod replaces 14 (Forecast Oscillator period for the chart and the entry signal).
// FoscThreshold replaces 0.016 (upper Forecast Oscillator level for a long entry).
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
	public class AutoStrategy94Optimized : Strategy
	{
		private DateTime                           endTimeForLongExits;
		private Data.SessionIterator               sessionIterator;
		private DateTime                           startTimeForLongExits;
		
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
				Name                                      = "AutoStrategy94Optimized";
				SupportsOptimizationGraph                 = false;
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy94 (Strategy 81; not the author's settings).";

				ExitStartOffsetMinutes = -105;
				ExitWindowMinutes = 60;
				ProfitTargetFraction = 0.03;
				TrailStopFraction = 0.015;
				FoscPeriod = 14;
				FoscThreshold = 0.016;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 72-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ExitStartOffsetMinutes = -75; ExitWindowMinutes = 75; ProfitTargetFraction = 0.025; TrailStopFraction = 0.025;
				FoscPeriod = 7;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, ProfitTargetFraction);
				SetTrailStop(CalculationMode.Percent, TrailStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(FOSC(FoscPeriod));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (sessionIterator == null || BarsArray[0].IsFirstBarOfSession)
			{
				if (sessionIterator == null)
				{
					sessionIterator = new Data.SessionIterator(BarsArray[0]);
					sessionIterator.GetNextSession(Times[0][0], true);
				}
				else if (BarsArray[0].IsFirstBarOfSession)
					sessionIterator.GetNextSession(Times[0][0], true);

				startTimeForLongExits     = sessionIterator.ActualSessionEnd.AddMinutes(ExitStartOffsetMinutes);
				endTimeForLongExits       = startTimeForLongExits.AddMinutes(ExitWindowMinutes);
			}

			if (FOSC(FoscPeriod)[0].ApproxCompare(FoscThreshold) <= 0
				&& (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Thursday || Times[0][0].DayOfWeek == DayOfWeek.Friday))
				EnterLong();

			if (startTimeForLongExits < Times[0][0] && Times[0][0] <= endTimeForLongExits
				&& (Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday || Times[0][0].DayOfWeek == DayOfWeek.Thursday || Times[0][0].DayOfWeek == DayOfWeek.Friday))
				ExitLong();
		}

		[NinjaScriptProperty]
		[Range(-1440, -1)]
		[Display(Name = "ExitStartOffsetMinutes", Order = 1, GroupName = "0. Optimized version")]
		public int ExitStartOffsetMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(1, 1440)]
		[Display(Name = "ExitWindowMinutes", Order = 2, GroupName = "0. Optimized version")]
		public int ExitWindowMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "ProfitTargetFraction", Order = 3, GroupName = "0. Optimized version")]
		public double ProfitTargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "TrailStopFraction", Order = 4, GroupName = "0. Optimized version")]
		public double TrailStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FoscPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int FoscPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(double.MinValue, double.MaxValue)]
		[Display(Name = "FoscThreshold", Order = 6, GroupName = "0. Optimized version")]
		public double FoscThreshold { get; set; }
	}
}
