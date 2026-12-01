// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 52-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 52-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy (Strategy 70; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate/AutoStrategy.cs
// Archive: downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs
// New settings and the literals they replace:
//   ParabolicStopFraction = 0.02 (initial parabolic stop as a fraction of entry price)
//   RsiPeriod = 14 (signal RSI period, including its matching chart plot)
//   RsiSmooth = 3 (signal RSI average smoothing, including its matching chart plot)
//   RsiCrossLevel = 34 (level the RSI average must cross above)
//   CrossLookbackBars = 1 (lookback for the upward crossing)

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
	public class AutoStrategyOptimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategyOptimized";
				SupportsOptimizationGraph                 = false;
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy (Strategy 70; not the author's settings).";

				ParabolicStopFraction = 0.02;
				RsiPeriod = 14;
				RsiSmooth = 3;
				RsiCrossLevel = 34;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 52-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.04; RsiPeriod = 8; RsiSmooth = 4;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(RSI(RsiPeriod, RsiSmooth));
				AddChartIndicator(RSI(14, 1));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossAbove(RSI(RsiPeriod, RsiSmooth).Values[1], RsiCrossLevel, CrossLookbackBars))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(0.000001, 1.0)]
		[Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RsiPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int RsiPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RsiSmooth", Order = 3, GroupName = "0. Optimized version")]
		public int RsiSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "RsiCrossLevel", Order = 4, GroupName = "0. Optimized version")]
		public int RsiCrossLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 5, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
	}
}
