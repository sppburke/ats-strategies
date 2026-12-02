// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 53-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 53-minute bars, and set MacdThreshold = 2, Sl = 18, Tp = 18.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Stddev (Strategy unnumbered; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy105/Stddev.cs
// Archive source: downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs
// RSquaredPeriod replaces the 12-bar R-squared period.
// MacdFastPeriod, MacdSlowPeriod and MacdSmoothPeriod replace the MACD periods 12, 26 and 9.
// RSquaredThreshold replaces 0.75 for both entries.
// MacdThreshold replaces the magnitude 10 in the positive and negative entry and exit tests.
// ExitCrossLookback replaces the 1-bar lookback in both crossover exits.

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
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

//This namespace holds Strategies in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class StddevOptimized : Strategy
	{
		private RSquared RSquared1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Stddev (Strategy unnumbered; not the author's settings).";
				Name										= "StddevOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlat;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				Diff					= 5;
				Sl					= 40;
				Tp					= 40;
				RSquaredPeriod = 12;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				RSquaredThreshold = 0.75;
				MacdThreshold = 10;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 53-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				RSquaredPeriod = 6; RSquaredThreshold = 0.9666666666; Sl = 90; Tp = 90;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				RSquared1				= RSquared(Close, RSquaredPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				RSquared1.Plots[0].Brush = Brushes.Crimson;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(RSquared1);
				AddChartIndicator(MACD1);
				SetProfitTarget("", CalculationMode.Ticks, Tp);
				SetStopLoss("", CalculationMode.Ticks, Sl, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((RSquared1[0] > RSquaredThreshold)
				 && (MACD1.Default[0] > MACD1.Avg[0])
				 && (MACD1.Default[0] > MacdThreshold))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 && (MACD1.Default[0] < -MacdThreshold))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((RSquared1[0] > RSquaredThreshold)
				 && (MACD1.Default[0] < MACD1.Avg[0])
				 && (MACD1.Default[0] < -MacdThreshold))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((CrossBelow(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 && (MACD1.Default[0] > MacdThreshold))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RSquaredPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int RSquaredPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "RSquaredThreshold", Order = 5, GroupName = "0. Optimized version")]
		public double RSquaredThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "MacdThreshold", Order = 6, GroupName = "0. Optimized version")]
		public int MacdThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Diff", Order=1, GroupName="Parameters")]
		public int Diff
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Sl", Order=2, GroupName="Parameters")]
		public int Sl
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Tp", Order=3, GroupName="Parameters")]
		public int Tp
		{ get; set; }
		#endregion

	}
}
