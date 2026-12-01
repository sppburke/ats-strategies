// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 40-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 40-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy66a (Strategy 66; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_66a/Strategy66a.cs
// Download: downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs
// RSquaredPeriod replaces 9 in RSquared(Close, 9).
// MacdFastPeriod, MacdSlowPeriod and MacdSmoothPeriod replace 12, 26 and 9 in MACD.
// DoubleStochasticsPeriod replaces 9 in DoubleStochasticsinput.
// CrossLookback replaces 1 in both CrossBelow and CrossAbove.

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
	public class Strategy66aOptimized : Strategy
	{
		private RSquared RSquared1;
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy66a (Strategy 66; not the author's settings).";
				Name										= "Strategy66aOptimized";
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
				DStop					= 90;
				DSbottom					= 10;
				Rsquaredtop					= 0.9;
				RSquaredPeriod = 9;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				DoubleStochasticsPeriod = 9;
				CrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 40-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				RSquaredPeriod = 13; MacdFastPeriod = 17; MacdSlowPeriod = 34; DoubleStochasticsPeriod = 5; DStop = 97;
				DSbottom = 2; Rsquaredtop = 0.76;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				RSquared1				= RSquared(Close, RSquaredPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Default, DoubleStochasticsPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				DoubleStochasticsinput1.Plots[0].Brush = Brushes.Crimson;
				AddChartIndicator(MACD1);
				AddChartIndicator(DoubleStochasticsinput1);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((RSquared1[0] > Rsquaredtop)
				 && (CrossBelow(DoubleStochasticsinput1, DSbottom, CrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((RSquared1[0] > Rsquaredtop)
				 && (CrossAbove(DoubleStochasticsinput1, DStop, CrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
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
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int CrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DSbottom", Order=2, GroupName="Parameters")]
		public int DSbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(0, double.MaxValue)]
		[Display(Name="Rsquaredtop", Order=3, GroupName="Parameters")]
		public double Rsquaredtop
		{ get; set; }
		#endregion

	}
}
