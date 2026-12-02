// ---- OPTIMIZED EACH-TICK VARIANT (2026-11-29) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 50-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 50-minute bars, and set SL = 100, TP = 8 (MES: the same).
// On the micros the settings in account currency would be one tenth (Two_Contract_Minimum, Three_Contract_Minimum, Four_Contract_Minimum, Five_Contract_Minimum); not simulated.
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant is Strategy69v2Optimized.cs; how both were made: README.md beside this file.
// Each-tick study of Strategy69v2 with an optional limit on entries per primary bar.
// OPTIMIZED version of the author's open-source ATS class Strategy69v2 (Strategy 69; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy69_69a_69v2/Strategy69v2.cs
// Archive: downloads/gdrive/strategy69-69a-69v2__1HoeMk4CZ9hsfiV8QayuQ5bgsJAnBGqaC/src/Strategies/Strategy69v2.cs
// New settings and original literals
//   CandleTrendStrength = 10 (all four candlestick trend-strength arguments)
//   UpExitBarCount = 3 (NBarsUp bar count)
//   DownExitBarCount = 3 (NBarsDown bar count)
//   RequireUpCloseAboveOpen = true (NBarsUp barUp)
//   RequireUpHigherHigh = true (NBarsUp higherHigh)
//   RequireUpHigherLow = true (NBarsUp higherLow)
//   RequireDownCloseBelowOpen = true (NBarsDown barDown)
//   RequireDownLowerHigh = true (NBarsDown lowerHigh)
//   RequireDownLowerLow = true (NBarsDown lowerLow)
//   QuantityAboveTwoContractMinimum = 2 (order quantity above the corresponding cumulative profit threshold)
//   QuantityAboveThreeContractMinimum = 3 (order quantity above the corresponding cumulative profit threshold)
//   QuantityAboveFourContractMinimum = 4 (order quantity above the corresponding cumulative profit threshold)
//   QuantityAboveFiveContractMinimum = 5 (order quantity above the corresponding cumulative profit threshold)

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
	public class Strategy69v2OptimizedEachTick : Strategy
	{
		private int OrderQuantity;
		private int entriesThisBar;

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
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy69v2 (Strategy 69; not the author's settings).";
				Name										= "Strategy69v2OptimizedEachTick";
				Calculate									= Calculate.OnEachTick;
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
				Two_Contract_Minimum					= 1500;
				Three_Contract_Minimum					= 2000;
				Four_Contract_Minimum					= 4000;
				Five_Contract_Minimum					= 8000;
				TradeonSunday					= false;
				TradeonMonday					= false;
				TradeonTuesday					= false;
				TradeonWednesday					= false;
				TradeonThursday					= false;
				TradeonFriday					= false;
				SL					= 500;
				TP					= 20;
				Start_Time						= DateTime.Parse("18:15", System.Globalization.CultureInfo.InvariantCulture);
				End_Time						= DateTime.Parse("16:10", System.Globalization.CultureInfo.InvariantCulture);
				OrderQuantity					= 1;
				MaxEntriesPerBar = 0;
				CandleTrendStrength = 10;
				UpExitBarCount = 3;
				DownExitBarCount = 3;
				RequireUpCloseAboveOpen = true;
				RequireUpHigherHigh = true;
				RequireUpHigherLow = true;
				RequireDownCloseBelowOpen = true;
				RequireDownLowerHigh = true;
				RequireDownLowerLow = true;
				QuantityAboveTwoContractMinimum = 2;
				QuantityAboveThreeContractMinimum = 3;
				QuantityAboveFourContractMinimum = 4;
				QuantityAboveFiveContractMinimum = 5;
				// ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-11-29 on the tick history). The lines above are the values this class started from. ----
				MaxEntriesPerBar = 1; CandleTrendStrength = 14; TradeonSunday = true; TradeonMonday = true; TradeonTuesday = true;
				TradeonWednesday = true; TradeonThursday = true; TradeonFriday = true; TP = 40; Start_Time = DateTime.MinValue.Add(new TimeSpan(0, 0, 0)); End_Time = DateTime.MinValue.Add(new TimeSpan(15, 10, 0));
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				CandlestickPattern1				= CandlestickPattern(Close, ChartPattern.Hammer, CandleTrendStrength);
				CandlestickPattern2				= CandlestickPattern(Close, ChartPattern.EveningStar, CandleTrendStrength);
				CandlestickPattern3				= CandlestickPattern(Close, ChartPattern.MorningStar, CandleTrendStrength);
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

			 // Set 1
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Two_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveTwoContractMinimum;
			}
			
			 // Set 2
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Three_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveThreeContractMinimum;
			}
			
			 // Set 3
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Four_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveFourContractMinimum;
			}
			
			 // Set 4
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Five_Contract_Minimum)
			{
				OrderQuantity = QuantityAboveFiveContractMinimum;
			}
			
			if (CurrentBars[0] < 1)
				return;

			 // Set 5
			if ((TradeonSunday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Sunday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern1[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 6
			if ((TradeonMonday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern1[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 7
			if ((TradeonTuesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern1[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 8
			if ((TradeonWednesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern1[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 9
			if ((TradeonThursday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern1[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 10
			if ((TradeonFriday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern1[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 11
			if ((TradeonSunday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Sunday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern2[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 12
			if ((TradeonMonday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern2[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 13
			if ((TradeonTuesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern2[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 14
			if ((TradeonWednesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern2[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 15
			if ((TradeonThursday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern2[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 16
			if ((TradeonFriday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern2[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 17
			if ((TradeonSunday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Sunday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern3[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 18
			if ((TradeonMonday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern3[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 19
			if ((TradeonTuesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern3[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 20
			if ((TradeonWednesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern3[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 21
			if ((TradeonThursday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern3[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 22
			if ((TradeonFriday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern3[0] == 1))
			{
				if (AllowEntry(MarketPosition.Long))
					EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 23
			if ((TradeonSunday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Sunday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern4[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 24
			if ((TradeonMonday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Monday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern4[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 25
			if ((TradeonTuesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Tuesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern4[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 26
			if ((TradeonWednesday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern4[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 27
			if ((TradeonThursday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern4[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 28
			if ((TradeonFriday == true)
				 && (Times[0][0].DayOfWeek == DayOfWeek.Friday)
				 && (Times[0][0].TimeOfDay > Start_Time.TimeOfDay)
				 && (Times[0][0].TimeOfDay < End_Time.TimeOfDay)
				 && (CandlestickPattern4[0] == 1))
			{
				if (AllowEntry(MarketPosition.Short))
					EnterShort(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 29
			if (NBarsUp1[0] == 1)
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 30
			if (NBarsDown1[0] == 0)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		private bool AllowEntry(MarketPosition direction)
		{
			if (Position.MarketPosition == direction)
				return true;
			if (MaxEntriesPerBar > 0 && entriesThisBar >= MaxEntriesPerBar)
				return false;
			entriesThisBar++;
			return true;
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "MaxEntriesPerBar", Order = 14, GroupName = "0. Optimized version")]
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
		[Display(Name = "QuantityAboveTwoContractMinimum", Order = 10, GroupName = "0. Optimized version")]
		public int QuantityAboveTwoContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveThreeContractMinimum", Order = 11, GroupName = "0. Optimized version")]
		public int QuantityAboveThreeContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveFourContractMinimum", Order = 12, GroupName = "0. Optimized version")]
		public int QuantityAboveFourContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAboveFiveContractMinimum", Order = 13, GroupName = "0. Optimized version")]
		public int QuantityAboveFiveContractMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Two_Contract_Minimum", Order=1, GroupName="Parameters")]
		public int Two_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Three_Contract_Minimum", Order=2, GroupName="Parameters")]
		public int Three_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Four_Contract_Minimum", Order=3, GroupName="Parameters")]
		public int Four_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Five_Contract_Minimum", Order=4, GroupName="Parameters")]
		public int Five_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonSunday", Order=5, GroupName="Parameters")]
		public bool TradeonSunday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonMonday", Order=6, GroupName="Parameters")]
		public bool TradeonMonday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonTuesday", Order=7, GroupName="Parameters")]
		public bool TradeonTuesday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonWednesday", Order=8, GroupName="Parameters")]
		public bool TradeonWednesday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonThursday", Order=9, GroupName="Parameters")]
		public bool TradeonThursday
		{ get; set; }

		[NinjaScriptProperty]
		[Display(Name="TradeonFriday", Order=10, GroupName="Parameters")]
		public bool TradeonFriday
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=11, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=12, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="Start_Time", Order=13, GroupName="Parameters")]
		public DateTime Start_Time
		{ get; set; }

		[NinjaScriptProperty]
		[PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
		[Display(Name="End_Time", Order=14, GroupName="Parameters")]
		public DateTime End_Time
		{ get; set; }
		#endregion

	}
}
