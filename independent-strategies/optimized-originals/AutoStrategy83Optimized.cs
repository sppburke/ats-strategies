// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 41-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 41-minute bars, and set MomentumThreshold = -64.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy83 (Strategy 75; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/AI_Generate_Batch3/AutoStrategy83.cs
// Archived source: downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy83.cs
// New settings and the source literals they replace:
//   ParabolicStopFraction = 0.0375 in SetParabolicStop (fraction of entry price)
//   MomentumPeriod = 14 in both Momentum calls
//   MomentumThreshold = -140 in CrossAbove (signed price points)
//   CrossLookbackBars = 1 in CrossAbove (bars)
// Platform settings of the study's runs: BarsRequiredToTrade = 1; EntriesPerDirection = 5.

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
	public class AutoStrategy83Optimized : Strategy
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
				Name                                      = "AutoStrategy83Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy83 (Strategy 75; not the author's settings).";
				SupportsOptimizationGraph                 = false;

				ParabolicStopFraction = 0.0375;
				MomentumPeriod = 14;
				MomentumThreshold = -140;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 41-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				ParabolicStopFraction = 0.0625; MomentumPeriod = 6; MomentumThreshold = -320; CrossLookbackBars = 2;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(Momentum(MomentumPeriod));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CrossAbove(Momentum(MomentumPeriod), MomentumThreshold, CrossLookbackBars))
				EnterLong();
		}

		[NinjaScriptProperty]
		[Range(double.Epsilon, 1.0)]
		[Display(Name = "ParabolicStopFraction", Order = 1, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MomentumPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MomentumPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "MomentumThreshold", Order = 3, GroupName = "0. Optimized version")]
		public int MomentumThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }
	}
}
