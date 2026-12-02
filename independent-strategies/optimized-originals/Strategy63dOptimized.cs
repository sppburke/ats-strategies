// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 46-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 46-minute bars, and set SL = 625, TP = 3.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy63d (Strategy 63; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_63d/Strategy63d.cs
// Archive: downloads/gdrive/copy-of-strategy-63d__1Rbd4-0yDqqIWbxDJylWouczWIPq9o3-9/src/Strategies/Strategy63d.cs
// StartHour, StartMinute, StartSecond replace 12, 0, 0 in the lower clock bound.
// EndHour, EndMinute, EndSecond replace 16, 0, 0 in the upper clock bound.
// VolumeRocPeriod replaces 14 in the volume ROC. VolumeMacdFast, VolumeMacdSlow and VolumeMacdSmooth replace 12, 26, 9 in its MACD.
// PriceRocPeriod replaces 14 in the closing-price ROC. PriceMacdFast, PriceMacdSlow and PriceMacdSmooth replace 12, 26, 9 in its MACD.
// CrossLookback replaces the 1-bar lookback in all price-MACD crossover tests.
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
	public class Strategy63dOptimized : Strategy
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
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy63d (Strategy 63; not the author's settings). Wednesday price and volume momentum signals.";
				Name										= "Strategy63dOptimized";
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
				StartHour = 12;
				StartMinute = 0;
				StartSecond = 0;
				EndHour = 16;
				EndMinute = 0;
				EndSecond = 0;
				VolumeRocPeriod = 14;
				VolumeMacdFast = 12;
				VolumeMacdSlow = 26;
				VolumeMacdSmooth = 9;
				PriceRocPeriod = 14;
				PriceMacdFast = 12;
				PriceMacdSlow = 26;
				PriceMacdSmooth = 9;
				CrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 46-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SL = 3125; TP = 15; StartHour = 9; EndHour = 14; VolumeRocPeriod = 4; PriceRocPeriod = 8;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				VOL1				= VOL(Close);
				ROC1				= ROC(VOL1, VolumeRocPeriod);
				MACD1				= MACD(ROC1, VolumeMacdFast, VolumeMacdSlow, VolumeMacdSmooth);
				ROC2				= ROC(Close, PriceRocPeriod);
				MACD2				= MACD(ROC2, PriceMacdFast, PriceMacdSlow, PriceMacdSmooth);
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
				 && (CrossAbove(MACD2.Default, MACD2.Avg, CrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(StartHour, StartMinute, StartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EndHour, EndMinute, EndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
				Draw.VerticalLine(this, @"Pricechange5 Vertical line_1", 0, Brushes.Lime, DashStyleHelper.Solid, 2);
			}
			
			 // Set 2
			if ((CrossBelow(MACD2.Default, MACD2.Avg, CrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(StartHour, StartMinute, StartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EndHour, EndMinute, EndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((MACD1.Default[0] > MACD1.Avg[0])
				 && (CrossBelow(MACD2.Default, MACD2.Avg, CrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(StartHour, StartMinute, StartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EndHour, EndMinute, EndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
				Draw.VerticalLine(this, @"Pricechange5 Vertical line_1", 0, Brushes.Crimson, DashStyleHelper.Solid, 2);
			}
			
			 // Set 4
			if ((CrossAbove(MACD2.Default, MACD2.Avg, CrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(StartHour, StartMinute, StartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EndHour, EndMinute, EndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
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

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "StartHour", Order = 1, GroupName = "0. Optimized version")]
		public int StartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "StartMinute", Order = 2, GroupName = "0. Optimized version")]
		public int StartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "StartSecond", Order = 3, GroupName = "0. Optimized version")]
		public int StartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EndHour", Order = 4, GroupName = "0. Optimized version")]
		public int EndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EndMinute", Order = 5, GroupName = "0. Optimized version")]
		public int EndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EndSecond", Order = 6, GroupName = "0. Optimized version")]
		public int EndSecond { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeRocPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int VolumeRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdFast", Order = 8, GroupName = "0. Optimized version")]
		public int VolumeMacdFast { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdSlow", Order = 9, GroupName = "0. Optimized version")]
		public int VolumeMacdSlow { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdSmooth", Order = 10, GroupName = "0. Optimized version")]
		public int VolumeMacdSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceRocPeriod", Order = 11, GroupName = "0. Optimized version")]
		public int PriceRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdFast", Order = 12, GroupName = "0. Optimized version")]
		public int PriceMacdFast { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdSlow", Order = 13, GroupName = "0. Optimized version")]
		public int PriceMacdSlow { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdSmooth", Order = 14, GroupName = "0. Optimized version")]
		public int PriceMacdSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookback", Order = 15, GroupName = "0. Optimized version")]
		public int CrossLookback { get; set; }
		#endregion

	}
}
