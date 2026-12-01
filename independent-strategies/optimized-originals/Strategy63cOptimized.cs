// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 32-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 32-minute bars, and set SL = 500, TP = 28.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy63c (Strategy 63; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_63c/Strategy63c.cs
// Archive: downloads/gdrive/copy-of-strategy-63c__1i0Aa99D9qA5VbYVjur0DhL9MG4xM6yj2/src/Strategies/Strategy63c.cs
// WindowStartHour = 8 replaces the start hour in TimeSpan(8, 0, 0).
// WindowStartMinute = 0 replaces the start minute in TimeSpan(8, 0, 0).
// WindowStartSecond = 0 replaces the start second in TimeSpan(8, 0, 0).
// WindowEndHour = 11 replaces the end hour in TimeSpan(11, 0, 0).
// WindowEndMinute = 0 replaces the end minute in TimeSpan(11, 0, 0).
// WindowEndSecond = 0 replaces the end second in TimeSpan(11, 0, 0).
// VolumeRocPeriod = 14 replaces the period of ROC(VOL1, 14).
// VolumeMacdFastPeriod = 12 replaces the fast period of MACD(ROC1, 12, 26, 9).
// VolumeMacdSlowPeriod = 26 replaces the slow period of MACD(ROC1, 12, 26, 9).
// VolumeMacdSignalPeriod = 9 replaces the smoothing period of MACD(ROC1, 12, 26, 9).
// PriceRocPeriod = 14 replaces the period of ROC(Close, 14).
// PriceMacdFastPeriod = 12 replaces the fast period of MACD(ROC2, 12, 26, 9).
// PriceMacdSlowPeriod = 26 replaces the slow period of MACD(ROC2, 12, 26, 9).
// PriceMacdSignalPeriod = 9 replaces the smoothing period of MACD(ROC2, 12, 26, 9).
// CrossLookbackBars = 1 replaces the lookback of every price-MACD CrossAbove and CrossBelow.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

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
	public class Strategy63cOptimized : Strategy
	{
		// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
		private static class Draw
		{
		    internal static void VerticalLine(params object[] a) { }
		}

		private VOL VOL1;
		private ROC ROC1;
		private MACD MACD1;
		private ROC ROC2;
		private MACD MACD2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy63c (Strategy 63; not the author's settings).";
				Name										= "Strategy63cOptimized";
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
				SL					= 100;
				TP					= 300;
				WindowStartHour = 8;
				WindowStartMinute = 0;
				WindowStartSecond = 0;
				WindowEndHour = 11;
				WindowEndMinute = 0;
				WindowEndSecond = 0;
				VolumeRocPeriod = 14;
				VolumeMacdFastPeriod = 12;
				VolumeMacdSlowPeriod = 26;
				VolumeMacdSignalPeriod = 9;
				PriceRocPeriod = 14;
				PriceMacdFastPeriod = 12;
				PriceMacdSlowPeriod = 26;
				PriceMacdSignalPeriod = 9;
				CrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 32-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				WindowStartHour = 7; WindowEndHour = 10; PriceRocPeriod = 8; SL = 2500; TP = 140;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				VOL1				= VOL(Close);
				ROC1				= ROC(VOL1, VolumeRocPeriod);
				MACD1				= MACD(ROC1, VolumeMacdFastPeriod, VolumeMacdSlowPeriod, VolumeMacdSignalPeriod);
				ROC2				= ROC(Close, PriceRocPeriod);
				MACD2				= MACD(ROC2, PriceMacdFastPeriod, PriceMacdSlowPeriod, PriceMacdSignalPeriod);
				VOL1.Plots[0].Brush = Brushes.DodgerBlue;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				MACD2.Plots[0].Brush = Brushes.DarkCyan;
				MACD2.Plots[1].Brush = Brushes.Crimson;
				MACD2.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(VOL1);
				AddChartIndicator(MACD1);
				AddChartIndicator(MACD2);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((MACD1.Default[0] > MACD1.Avg[0])
				 && (CrossAbove(MACD2.Default, MACD2.Avg, CrossLookbackBars))
				 && (Times[0][0].TimeOfDay > new TimeSpan(WindowStartHour, WindowStartMinute, WindowStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(WindowEndHour, WindowEndMinute, WindowEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
				Draw.VerticalLine(this, @"Pricechange5 Vertical line_1", 0, Brushes.Lime, DashStyleHelper.Solid, 2);
			}
			
			 // Set 2
			if ((CrossBelow(MACD2.Default, MACD2.Avg, CrossLookbackBars))
				 && (Times[0][0].TimeOfDay > new TimeSpan(WindowStartHour, WindowStartMinute, WindowStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(WindowEndHour, WindowEndMinute, WindowEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((MACD1.Default[0] > MACD1.Avg[0])
				 && (CrossBelow(MACD2.Default, MACD2.Avg, CrossLookbackBars))
				 && (Times[0][0].TimeOfDay > new TimeSpan(WindowStartHour, WindowStartMinute, WindowStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(WindowEndHour, WindowEndMinute, WindowEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
				Draw.VerticalLine(this, @"Pricechange5 Vertical line_1", 0, Brushes.Crimson, DashStyleHelper.Solid, 2);
			}
			
			 // Set 4
			if ((CrossAbove(MACD2.Default, MACD2.Avg, CrossLookbackBars))
				 && (Times[0][0].TimeOfDay > new TimeSpan(WindowStartHour, WindowStartMinute, WindowStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(WindowEndHour, WindowEndMinute, WindowEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "WindowStartHour", Order = 1, GroupName = "0. Optimized version")]
		public int WindowStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "WindowStartMinute", Order = 2, GroupName = "0. Optimized version")]
		public int WindowStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "WindowStartSecond", Order = 3, GroupName = "0. Optimized version")]
		public int WindowStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "WindowEndHour", Order = 4, GroupName = "0. Optimized version")]
		public int WindowEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "WindowEndMinute", Order = 5, GroupName = "0. Optimized version")]
		public int WindowEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "WindowEndSecond", Order = 6, GroupName = "0. Optimized version")]
		public int WindowEndSecond { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeRocPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int VolumeRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdFastPeriod", Order = 8, GroupName = "0. Optimized version")]
		public int VolumeMacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdSlowPeriod", Order = 9, GroupName = "0. Optimized version")]
		public int VolumeMacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdSignalPeriod", Order = 10, GroupName = "0. Optimized version")]
		public int VolumeMacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceRocPeriod", Order = 11, GroupName = "0. Optimized version")]
		public int PriceRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdFastPeriod", Order = 12, GroupName = "0. Optimized version")]
		public int PriceMacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdSlowPeriod", Order = 13, GroupName = "0. Optimized version")]
		public int PriceMacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdSignalPeriod", Order = 14, GroupName = "0. Optimized version")]
		public int PriceMacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 15, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP
		{ get; set; }
		#endregion

	}
}
