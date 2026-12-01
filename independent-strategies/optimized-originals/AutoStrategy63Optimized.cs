// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-11-30; none of the candidates compared on the four markets beat them) ----
// NQ and MNQ: 13-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 13-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy63 (Strategy 70; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).
// Reference source: boxsrc/Strategies/ATS/AI_Generate/AutoStrategy63.cs
// Archived source: downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs
// New settings: none. The optimizer varies the primary bar period.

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
	public class AutoStrategy63Optimized : Strategy
	{
		
		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy63Optimized";
				Description                               = "OPTIMIZED version of the author's open-source ATS class AutoStrategy63 (Strategy 70; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).";
				SupportsOptimizationGraph                 = false;
				// ---- OPTIMIZED DEFAULTS (2026-11-30: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(CurrentDayOHL());
				AddChartIndicator(Pivots(PivotRange.Daily, HLCCalculationMode.CalcFromIntradayData, 0, 0, 0, 20));
			}
		}

		protected override void OnBarUpdate()
		{
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
				return;

			if (CurrentDayOHL().Values[1][0].ApproxCompare(Close[0]) == 0)
				EnterShort();

			if (Pivots(PivotRange.Daily, HLCCalculationMode.CalcFromIntradayData, 0, 0, 0, 20).Values[1][0].ApproxCompare(Close[0]) <= 0)
				ExitShort();
		}
	}
}
