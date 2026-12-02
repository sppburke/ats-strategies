// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 38-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 38-minute bars, and set StopLoss = 200.
// On the micros the settings in account currency are one tenth: MNQ StopLoss = 100, TakeProfit = 1000; MES StopLoss = 20, TakeProfit = 1000 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy62a (Strategy 62; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/Copy_of_Strategy_62a/Strategy62a.cs
// Archive source: downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs
// New settings and the reference literals they replace:
//   StdDevPeriod = 14 (period of the standard deviation of closes)
//   MacdFastPeriod = 12 (fast MACD length)
//   MacdSlowPeriod = 26 (slow MACD length)
//   MacdSignalPeriod = 9 (MACD signal smoothing length)
//   MacdCrossLookback = 3 (MACD crossover lookback in bars)
//   EarlyStartHour = 0 (early window start hour)
//   EarlyStartMinute = 0 (early window start minute)
//   EarlyEndHour = 6 (early window end hour)
//   EarlyEndMinute = 30 (early window end minute)
//   DayStartHour = 8 (daytime window start hour)
//   DayStartMinute = 0 (daytime window start minute)
//   DayEndHour = 16 (daytime window end hour)
//   DayEndMinute = 0 (daytime window end minute)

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
	public class Strategy62aOptimized : Strategy
	{
		private StdDev StdDev1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy62a (Strategy 62; not the author's settings).";
				Name										= "Strategy62aOptimized";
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
				StopLoss					= 10000;
				TakeProfit					= 10000;
				StdDevPeriod = 14;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				MacdCrossLookback = 3;
				EarlyStartHour = 0;
				EarlyStartMinute = 0;
				EarlyEndHour = 6;
				EarlyEndMinute = 30;
				DayStartHour = 8;
				DayStartMinute = 0;
				DayEndHour = 16;
				DayEndMinute = 0;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 38-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StdDevPeriod = 8; DayStartHour = 10; DayEndHour = 15; StopLoss = 1000;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				StdDev1				= StdDev(Close, StdDevPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				StdDev1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(StdDev1);
				AddChartIndicator(MACD1);
				SetStopLoss("", CalculationMode.Currency, StopLoss, false);
				SetProfitTarget("", CalculationMode.Currency, TakeProfit);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 3)
				return;

			 // Set 1
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1])
				 && (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(EarlyStartHour, EarlyStartMinute, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EarlyEndHour, EarlyEndMinute, 0))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1])
				 && (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(EarlyStartHour, EarlyStartMinute, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EarlyEndHour, EarlyEndMinute, 0))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1])
				 && (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(DayStartHour, DayStartMinute, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(DayEndHour, DayEndMinute, 0))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1])
				 && (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(DayStartHour, DayStartMinute, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(DayEndHour, DayEndMinute, 0))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 5
			if ((StdDev1[3] < StdDev1[2])
				 && (StdDev1[2] > StdDev1[1]))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StdDevPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int StdDevPeriod { get; set; }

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
		[Display(Name = "MacdSignalPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EarlyStartHour", Order = 6, GroupName = "0. Optimized version")]
		public int EarlyStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EarlyStartMinute", Order = 7, GroupName = "0. Optimized version")]
		public int EarlyStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EarlyEndHour", Order = 8, GroupName = "0. Optimized version")]
		public int EarlyEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EarlyEndMinute", Order = 9, GroupName = "0. Optimized version")]
		public int EarlyEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "DayStartHour", Order = 10, GroupName = "0. Optimized version")]
		public int DayStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "DayStartMinute", Order = 11, GroupName = "0. Optimized version")]
		public int DayStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "DayEndHour", Order = 12, GroupName = "0. Optimized version")]
		public int DayEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "DayEndMinute", Order = 13, GroupName = "0. Optimized version")]
		public int DayEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="StopLoss", Order=1, GroupName="Parameters")]
		public int StopLoss
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TakeProfit", Order=2, GroupName="Parameters")]
		public int TakeProfit
		{ get; set; }
		#endregion

	}
}
