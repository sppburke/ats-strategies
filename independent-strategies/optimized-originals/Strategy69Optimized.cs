// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 57-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 57-minute bars, and set SL = 136.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy69 (Strategy 69; not the author's settings).
// The indicator's counter text and alerts are switched off (ShowPatternCount, ShowAlerts): they change no order, and on every bar of every pass they
// take NinjaTrader's lock on drawing objects.
// Reference: boxsrc/Strategies/ATS/Strategy69_69a_69v2/Strategy69.cs
// Archive: downloads/gdrive/strategy69-69a-69v2__1HoeMk4CZ9hsfiV8QayuQ5bgsJAnBGqaC/src/Strategies/Strategy69.cs
// CandleTrendStrength replaces 10 in all four candlestick indicators.
// UpExitBarCount replaces 3 in NBarsUp.
// DownExitBarCount replaces 3 in NBarsDown.
// RequireUpCloseAboveOpen replaces the first false in NBarsUp.
// RequireUpHigherHigh replaces the second false in NBarsUp.
// RequireUpHigherLow replaces the third false in NBarsUp.
// RequireDownCloseBelowOpen replaces the first true in NBarsDown.
// RequireDownLowerHigh replaces the second true in NBarsDown.
// RequireDownLowerLow replaces the third true in NBarsDown.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnPriceChange). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy69OptimizedEachTick), tuned on that shorter tick history (README.md lists them).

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
	public class Strategy69Optimized : Strategy
	{
		private CandlestickPattern CandlestickPattern1;
		private CandlestickPattern CandlestickPattern2;
		private CandlestickPattern CandlestickPattern3;
		private CandlestickPattern CandlestickPattern4;
		private NBarsUp NBarsUp1;
		private NBarsDown NBarsDown1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy69 (Strategy 69; not the author's settings).";
				Name										= "Strategy69Optimized";
				Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnPriceChange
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
				SL					= 40;
				TP					= 500;

				CandleTrendStrength = 10;
				UpExitBarCount = 3;
				DownExitBarCount = 3;
				RequireUpCloseAboveOpen = false;
				RequireUpHigherHigh = false;
				RequireUpHigherLow = false;
				RequireDownCloseBelowOpen = true;
				RequireDownLowerHigh = true;
				RequireDownLowerLow = true;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 57-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				CandleTrendStrength = 14; UpExitBarCount = 5; RequireDownCloseBelowOpen = false; RequireDownLowerHigh = false;
				RequireDownLowerLow = false; SL = 680; TP = 10000;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				CandlestickPattern1				= CandlestickPattern(Close, ChartPattern.Hammer, CandleTrendStrength);
				CandlestickPattern1.ShowPatternCount = false; CandlestickPattern1.ShowAlerts = false;
				CandlestickPattern2				= CandlestickPattern(Close, ChartPattern.MorningStar, CandleTrendStrength);
				CandlestickPattern2.ShowPatternCount = false; CandlestickPattern2.ShowAlerts = false;
				CandlestickPattern3				= CandlestickPattern(Close, ChartPattern.EveningStar, CandleTrendStrength);
				CandlestickPattern3.ShowPatternCount = false; CandlestickPattern3.ShowAlerts = false;
				CandlestickPattern4				= CandlestickPattern(Close, ChartPattern.InvertedHammer, CandleTrendStrength);
				CandlestickPattern4.ShowPatternCount = false; CandlestickPattern4.ShowAlerts = false;
				NBarsUp1				= NBarsUp(Close, UpExitBarCount, RequireUpCloseAboveOpen, RequireUpHigherHigh, RequireUpHigherLow);
				NBarsDown1				= NBarsDown(Close, DownExitBarCount, RequireDownCloseBelowOpen, RequireDownLowerHigh, RequireDownLowerLow);
				CandlestickPattern1.Plots[0].Brush = Brushes.Transparent;
				CandlestickPattern2.Plots[0].Brush = Brushes.Transparent;
				CandlestickPattern3.Plots[0].Brush = Brushes.Transparent;
				CandlestickPattern4.Plots[0].Brush = Brushes.Transparent;
				NBarsUp1.Plots[0].Brush = Brushes.DarkCyan;
				NBarsDown1.Plots[0].Brush = Brushes.Crimson;
				AddChartIndicator(CandlestickPattern1);
				AddChartIndicator(CandlestickPattern2);
				AddChartIndicator(CandlestickPattern3);
				AddChartIndicator(CandlestickPattern4);
				AddChartIndicator(NBarsUp1);
				AddChartIndicator(NBarsDown1);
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
			if (CandlestickPattern1[0] == 1)
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CandlestickPattern2[0] == 1)
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CandlestickPattern3[0] == 1)
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CandlestickPattern4[0] == 1)
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 5
			if (NBarsUp1[0] == 1)
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 6
			if (NBarsDown1[0] == 0)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "CandleTrendStrength", Order = 1, GroupName = "0. Optimized version")]
		public int CandleTrendStrength { get; set; }

		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "UpExitBarCount", Order = 2, GroupName = "0. Optimized version")]
		public int UpExitBarCount { get; set; }

		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "DownExitBarCount", Order = 3, GroupName = "0. Optimized version")]
		public int DownExitBarCount { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "RequireUpCloseAboveOpen", Order = 4, GroupName = "0. Optimized version")]
		public bool RequireUpCloseAboveOpen { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "RequireUpHigherHigh", Order = 5, GroupName = "0. Optimized version")]
		public bool RequireUpHigherHigh { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "RequireUpHigherLow", Order = 6, GroupName = "0. Optimized version")]
		public bool RequireUpHigherLow { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "RequireDownCloseBelowOpen", Order = 7, GroupName = "0. Optimized version")]
		public bool RequireDownCloseBelowOpen { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "RequireDownLowerHigh", Order = 8, GroupName = "0. Optimized version")]
		public bool RequireDownLowerHigh { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "RequireDownLowerLow", Order = 9, GroupName = "0. Optimized version")]
		public bool RequireDownLowerLow { get; set; }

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
