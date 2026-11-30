// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnPriceChange); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 58-minute bars, the defaults of this class (MNQ: the same; the micros were not simulated).
// Chart on ES: 58-minute bars, and set SL = 200 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant (Strategy69Optimized.cs) follows when the class's turn in the study comes; how both were made: README.md beside this file.
// Each-tick study copy of Strategy69Optimized with an optional limit on entries per primary bar.
// OPTIMIZED version of the author's open-source ATS class Strategy69 (Strategy 69; not the author's settings).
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
	public class Strategy69OptimizedEachTick : Strategy
	{
		private CandlestickPattern CandlestickPattern1;
		private CandlestickPattern CandlestickPattern2;
		private CandlestickPattern CandlestickPattern3;
		private CandlestickPattern CandlestickPattern4;
		private NBarsUp NBarsUp1;
		private NBarsDown NBarsDown1;
		private int entriesThisBar;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy69 (Strategy 69; not the author's settings).";
				Name										= "Strategy69OptimizedEachTick";
				Calculate									= Calculate.OnPriceChange;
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
				MaxEntriesPerBar = 0;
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
				// ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
				MaxEntriesPerBar = 1; UpExitBarCount = 4; RequireDownCloseBelowOpen = false; RequireDownLowerHigh = false;
				RequireDownLowerLow = false; SL = 1000; TP = 10000;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				CandlestickPattern1				= CandlestickPattern(Close, ChartPattern.Hammer, CandleTrendStrength);
				CandlestickPattern2				= CandlestickPattern(Close, ChartPattern.MorningStar, CandleTrendStrength);
				CandlestickPattern3				= CandlestickPattern(Close, ChartPattern.EveningStar, CandleTrendStrength);
				CandlestickPattern4				= CandlestickPattern(Close, ChartPattern.InvertedHammer, CandleTrendStrength);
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

			if (IsFirstTickOfBar)
				entriesThisBar = 0;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (CandlestickPattern1[0] == 1 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
			{
				if (Position.MarketPosition != MarketPosition.Long)
					entriesThisBar++;
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CandlestickPattern2[0] == 1 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
			{
				if (Position.MarketPosition != MarketPosition.Long)
					entriesThisBar++;
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CandlestickPattern3[0] == 1 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
			{
				if (Position.MarketPosition != MarketPosition.Short)
					entriesThisBar++;
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CandlestickPattern4[0] == 1 && (MaxEntriesPerBar == 0 || entriesThisBar < MaxEntriesPerBar))
			{
				if (Position.MarketPosition != MarketPosition.Short)
					entriesThisBar++;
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
		[Display(Name = "MaxEntriesPerBar", Order = 10, GroupName = "0. Optimized version")]
		public int MaxEntriesPerBar { get; set; }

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
