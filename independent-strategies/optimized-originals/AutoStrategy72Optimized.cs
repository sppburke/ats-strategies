// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 108-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 108-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy72 (Strategy 70; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Generate/AutoStrategy72.cs
// Download: downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs
// ProfitTargetFraction replaces 0.01 in SetProfitTarget.
// StopLossFraction replaces 0.0075 in SetStopLoss.
// FisherPeriod replaces 9 in the entry indicator and its chart plot.
// FisherThreshold replaces -4.16 in ApproxCompare.
// FisherBarsAgo replaces 1 in the Fisher Transform history index.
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
	public class AutoStrategy72Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy72Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy72 (Strategy 70; not the author's settings).";
				SupportsOptimizationGraph                 = false;
				ProfitTargetFraction                      = 0.01;
				StopLossFraction                          = 0.0075;
				FisherPeriod                              = 9;
				FisherThreshold                           = -4.16;
				FisherBarsAgo                             = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 108-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ProfitTargetFraction = 0.0175; StopLossFraction = 0.00875; FisherPeriod = 11; FisherThreshold = -1.76;
				FisherBarsAgo = 4;
			}
			else if (State == State.Configure)
			{
				SetProfitTarget(CalculationMode.Percent, ProfitTargetFraction);
				SetStopLoss(CalculationMode.Percent, StopLossFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(FisherTransform(FisherPeriod));
				AddChartIndicator(FisherTransform(10));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (FisherTransform(FisherPeriod)[FisherBarsAgo].ApproxCompare(FisherThreshold) < 0)
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, double.MaxValue)]
		[Display(Name = "ProfitTargetFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ProfitTargetFraction { get; set; }

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "StopLossFraction", Order = 2, GroupName = "0. Optimized version")]
		public double StopLossFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FisherPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int FisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(double.MinValue, double.MaxValue)]
		[Display(Name = "FisherThreshold", Order = 4, GroupName = "0. Optimized version")]
		public double FisherThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0, 20)]
		[Display(Name = "FisherBarsAgo", Order = 5, GroupName = "0. Optimized version")]
		public int FisherBarsAgo { get; set; }
	}
}
