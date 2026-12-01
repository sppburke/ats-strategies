// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 42-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 42-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy97 (Strategy 81; not the author's settings).
// Reference file: boxsrc/Strategies/ATS_CT/AutoStrategy97CT.cs
// Archived source: downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs
// New settings and the literals they replace:
//   ProfitTargetFraction = 0.035
//   TrailingStopFraction = 0.0175
//   AdxPeriod = 14
//   AdxThreshold = 35.400000000041
//   AdxCrossLookback = 1
//   BollingerStdDevs = 2
//   BollingerPeriod = 14
//   BollingerPivotCrossLookback = 1
//   AdlThreshold = 11980
//   AdlCrossLookback = 1
// Platform settings of the study's runs: BarsRequiredToTrade = 1; EntriesPerDirection = 5.

// AutoStrategy97CT: copy of the author's AutoStrategy97 whose weekday tests read the bar time one hour ahead, so that on a
// NinjaTrader set to Central time they pick the same weekdays as the original on Eastern time (the author's
// 2021-2024 backtests were on Eastern). Logic otherwise unchanged.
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
	public class AutoStrategy97Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				EntriesPerDirection = 5;   // the set-up of the study's runs (not set in the author's file)
				BarsRequiredToTrade = 1;   // the set-up of the study's runs (not set in the author's file)
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy97Optimized";
				SupportsOptimizationGraph                 = false;
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy97 (Strategy 81; not the author's settings).";

				ProfitTargetFraction = 0.035;
				TrailingStopFraction = 0.0175;
				AdxPeriod = 14;
				AdxThreshold = 35.400000000041;
				AdxCrossLookback = 1;
				BollingerStdDevs = 2;
				BollingerPeriod = 14;
				BollingerPivotCrossLookback = 1;
				AdlThreshold = 11980;
				AdlCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 42-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ProfitTargetFraction = 0.0625; TrailingStopFraction = 0.0325; AdxThreshold = 12.2; BollingerPeriod = 7;
				AdlThreshold = 5985;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, ProfitTargetFraction);
				SetTrailStop(CalculationMode.Percent, TrailingStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ADX(AdxPeriod));
				AddChartIndicator(ATR(14));
				AddChartIndicator(Bollinger(BollingerStdDevs, BollingerPeriod));
				AddChartIndicator(Pivots(PivotRange.Daily, HLCCalculationMode.CalcFromIntradayData, 0, 0, 0, 20));
				AddChartIndicator(ADL());
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (!(CrossBelow(ADX(AdxPeriod), AdxThreshold, AdxCrossLookback))
				&& (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Tuesday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Wednesday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Thursday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Saturday))
				EnterLong();

			if ((CrossAbove(Bollinger(BollingerStdDevs, BollingerPeriod), Pivots(PivotRange.Daily, HLCCalculationMode.CalcFromIntradayData, 0, 0, 0, 20).Values[2], BollingerPivotCrossLookback)
				|| CrossAbove(ADL(), AdlThreshold, AdlCrossLookback))
				&& (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Tuesday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Wednesday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Thursday || Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Saturday))
				EnterShort();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, double.MaxValue)]
		[Display(Name = "ProfitTargetFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ProfitTargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(double.Epsilon, double.MaxValue)]
		[Display(Name = "TrailingStopFraction", Order = 2, GroupName = "0. Optimized version")]
		public double TrailingStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int AdxPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 100.0)]
		[Display(Name = "AdxThreshold", Order = 4, GroupName = "0. Optimized version")]
		public double AdxThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdxCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int AdxCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "BollingerStdDevs", Order = 6, GroupName = "0. Optimized version")]
		public int BollingerStdDevs { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "BollingerPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int BollingerPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "BollingerPivotCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int BollingerPivotCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "AdlThreshold", Order = 9, GroupName = "0. Optimized version")]
		public int AdlThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AdlCrossLookback", Order = 10, GroupName = "0. Optimized version")]
		public int AdlCrossLookback { get; set; }
	}
}
