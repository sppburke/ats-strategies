// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 85-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 85-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy55 (Strategy 70; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate/AutoStrategy55.cs
// Download: downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs
// New settings and the source literals they replace:
//   EntryDelayMinutes = 30 (minutes from the actual session start).
//   EntryWindowMinutes = 90 (length of the entry window).
//   MapUpperVolumePercent = 80 (upper percentage argument shared by both depth maps).
//   MapLowerVolumePercent = 20 (lower percentage argument shared by both depth maps).
//   FirstDepthMapSetting = 100 (fifth argument of the map read through Values[1]).
//   SecondDepthMapSetting = 99 (fifth argument of the map read through its default output).
//   StochasticPeriod = 9 (period of the entry stochastic).
//   StochasticEntryThreshold = 24.000000000076 (inclusive entry threshold).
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
	public class AutoStrategy55Optimized : Strategy
	{
		private DateTime                           endTimeForLongEntries;
		private Data.SessionIterator               sessionIterator;
		private DateTime                           startTimeForLongEntries;
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy55Optimized";
				SupportsOptimizationGraph                 = false;
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy55 (Strategy 70; not the author's settings).";

				EntryDelayMinutes = 30;
				EntryWindowMinutes = 90;
				MapUpperVolumePercent = 80;
				MapLowerVolumePercent = 20;
				FirstDepthMapSetting = 100;
				SecondDepthMapSetting = 99;
				StochasticPeriod = 9;
				StochasticEntryThreshold = 24.000000000076;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 85-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EntryDelayMinutes = 5; StochasticPeriod = 13; StochasticEntryThreshold = 16.000000000076;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(DoubleStochastics(StochasticPeriod));
				AddChartIndicator(DoubleStochastics(10));
				AddChartIndicator(OrderFlowMarketDepthMap(BaseVolumeRange.Percent, MapUpperVolumePercent, MapLowerVolumePercent, OpacityDistribution.Normal, FirstDepthMapSetting, true, false));
				AddChartIndicator(OrderFlowMarketDepthMap(BaseVolumeRange.Percent, MapUpperVolumePercent, MapLowerVolumePercent, OpacityDistribution.Normal, SecondDepthMapSetting, true, false));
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

				startTimeForLongEntries   = sessionIterator.ActualSessionBegin.AddMinutes(EntryDelayMinutes);
				endTimeForLongEntries     = startTimeForLongEntries.AddMinutes(EntryWindowMinutes);
			}

			if (DoubleStochastics(StochasticPeriod)[0].ApproxCompare(StochasticEntryThreshold) <= 0
				&& startTimeForLongEntries < Times[0][0] && Times[0][0] <= endTimeForLongEntries
				&& (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
				EnterLong();

			if (OrderFlowMarketDepthMap(BaseVolumeRange.Percent, MapUpperVolumePercent, MapLowerVolumePercent, OpacityDistribution.Normal, FirstDepthMapSetting, true, false).Values[1][0].ApproxCompare(OrderFlowMarketDepthMap(BaseVolumeRange.Percent, MapUpperVolumePercent, MapLowerVolumePercent, OpacityDistribution.Normal, SecondDepthMapSetting, true, false)[0]) > 0)
				ExitLong();
		}

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "EntryDelayMinutes", Order = 1, GroupName = "0. Optimized version")]
		public int EntryDelayMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryWindowMinutes", Order = 2, GroupName = "0. Optimized version")]
		public int EntryWindowMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(1, 100)]
		[Display(Name = "MapUpperVolumePercent", Order = 3, GroupName = "0. Optimized version")]
		public int MapUpperVolumePercent { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "MapLowerVolumePercent", Order = 4, GroupName = "0. Optimized version")]
		public int MapLowerVolumePercent { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FirstDepthMapSetting", Order = 5, GroupName = "0. Optimized version")]
		public int FirstDepthMapSetting { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SecondDepthMapSetting", Order = 6, GroupName = "0. Optimized version")]
		public int SecondDepthMapSetting { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StochasticPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int StochasticPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 100.0)]
		[Display(Name = "StochasticEntryThreshold", Order = 8, GroupName = "0. Optimized version")]
		public double StochasticEntryThreshold { get; set; }
	}
}
