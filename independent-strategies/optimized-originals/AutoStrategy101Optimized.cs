// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 68-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 68-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy101 (Strategy 81; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy_81_AIBactch3/AutoStrategy101.cs
// Archive source: downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs
// New settings and the author's literals they replace:
//   ParabolicStopFraction (the author's literal: 0.0075): SetParabolicStop in CalculationMode.Percent
//   DemaPeriod (the author's literal: 14): signal and chart DEMA period
//   DayHighBarsAgo (the author's literal: 1): bars ago for CurrentDayOHL plot 1
//   DemaBarsAgo (the author's literal: 2): bars ago for DEMA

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
	public class AutoStrategy101Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy101Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy101 (Strategy 81; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				ParabolicStopFraction = 0.0075;
				DemaPeriod = 14;
				DayHighBarsAgo = 1;
				DemaBarsAgo = 2;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 68-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.0069; DemaPeriod = 30; DayHighBarsAgo = 0; DemaBarsAgo = 4;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(CurrentDayOHL());
				AddChartIndicator(DEMA(DemaPeriod));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CurrentDayOHL().Values[1][DayHighBarsAgo].ApproxCompare(DEMA(DemaPeriod)[DemaBarsAgo]) <= 0)
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(0.000001, 0.999999)]
		[Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DemaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int DemaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0, 1)]
		[Display(Name = "DayHighBarsAgo", Order = 3, GroupName = "0. Optimized version")]
		public int DayHighBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(2, 20)]
		[Display(Name = "DemaBarsAgo", Order = 4, GroupName = "0. Optimized version")]
		public int DemaBarsAgo { get; set; }
	}
}
