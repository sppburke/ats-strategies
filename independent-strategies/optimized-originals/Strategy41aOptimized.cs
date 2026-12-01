// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 19-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 19-minute bars, and set MACDMaximum = 12, MACDMinimum = -18, SL = 1000000, TP = 1000000, LongMACDexit = 1, ShortMACDexit = -2.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy41a (Strategy 41; not the author's settings).
// Reference: boxsrc/Strategies/ATS_CT/Strategy41aCT.cs
// Archived source: downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs
// New settings and reference literals:
//   MACDFastPeriod = 12 (fast MACD period)
//   MACDSlowPeriod = 26 (slow MACD period)
//   MACDSmoothPeriod = 9 (MACD signal-line smoothing period)
//   EntryCrossLookback = 1 (bar lookback for both entry crosses)
//   ExitCrossLookback = 1 (bar lookback for both exit crosses)

// Strategy41aCT: copy of the author's Strategy41a whose weekday tests read the bar time one hour ahead, so that on a
// NinjaTrader set to Central time they pick the same weekdays as the original on Eastern time (the author's
// 2021-2024 backtests were on Eastern). Logic otherwise unchanged.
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
	public class Strategy41aOptimized : Strategy
	{
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy41a (Strategy 41; not the author's settings).";
				Name										= "Strategy41aOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Tick;
				OrderFillResolutionValue					= 1;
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
				MACDMaximum					= 12;
				MACDMinimum					= -18;
				SL					= 25;
				TP					= 100000;
				LongMACDexit					= 2;
				ShortMACDexit					= -2;
				MACDFastPeriod = 12;
				MACDSlowPeriod = 26;
				MACDSmoothPeriod = 9;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 19-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MACDMaximum = 60; MACDMinimum = -90; SL = 5000000; TP = 5000000; LongMACDexit = 5; ShortMACDexit = -10;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MACDFastPeriod, MACDSlowPeriod, MACDSmoothPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
				SetProfitTarget("", CalculationMode.Ticks, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((MACD1.Avg[0] < MACDMinimum)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (Times[0][0].AddHours(1).DayOfWeek != DayOfWeek.Friday)
				 && (Times[0][0].AddHours(1).DayOfWeek != DayOfWeek.Sunday))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, ShortMACDexit, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((MACD1.Avg[0] > MACDMaximum)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (Times[0][0].AddHours(1).DayOfWeek != DayOfWeek.Friday)
				 && (Times[0][0].AddHours(1).DayOfWeek != DayOfWeek.Sunday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CrossAbove(MACD1.Default, LongMACDexit, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="MACDMaximum", Order=1, GroupName="Parameters")]
		public int MACDMaximum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDMinimum", Order=2, GroupName="Parameters")]
		public int MACDMinimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Description="unlimited", Order=4, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="LongMACDexit", Order=5, GroupName="Parameters")]
		public int LongMACDexit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="ShortMACDexit", Order=6, GroupName="Parameters")]
		public int ShortMACDexit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MACDFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MACDFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MACDSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MACDSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MACDSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MACDSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }
		#endregion

	}
}
