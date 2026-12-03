// OPTIMIZED VERSION, AUTHOR'S NQ FEED: The 30-minute MACD and bid comparisons use NQ at the chart's contract month. Orders trade the chart instrument.
// ---- DEFAULTS: THE STUDY'S REFERENCE SETTINGS WITH ONE-CONTRACT SIZING (2026-12-02; with the author's NQ feed the author's settings score higher than the delivered chart-feed settings (F 1.10 against 0.14 on NQ, MNQ, ES and MES); the owner chose on 2026-12-02 that the higher-scoring preset is this class's default; README.md beside this file) ----
// NQ and MNQ: 48-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 48-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ Two_Contract_Minimum = 150, Three_Contract_Minimum = 200, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800; MES Two_Contract_Minimum = 150, Three_Contract_Minimum = 200, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version, author's NQ feed, of the author's open-source ATS class Strategy45 (Strategy 45; the study's reference settings with one-contract sizing are its defaults: with the author's NQ feed the author's settings score higher than the delivered chart-feed settings (F 1.10 against 0.14 on NQ, MNQ, ES and MES); the owner chose on 2026-12-02 that the higher-scoring preset is this class's default; README.md beside this file).
// Reference source: boxsrc/Strategies/ATS_CT/Strategy45CT.cs
// Archive source: downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs
// New settings and the reference literals they replace:
//   MacdFastPeriod = 12 (MACD fast period)
//   MacdSlowPeriod = 26 (MACD slow period)
//   MacdSmoothPeriod = 9 (MACD average smoothing period)
//   CrossLookbackBars = 1 (lookback for every crossover test)
//   TwoContractTierQuantity = 2 (quantity assigned above Two_Contract_Minimum)
//   ThreeContractTierQuantity = 3 (quantity assigned above Three_Contract_Minimum)
//   FourContractTierQuantity = 4 (quantity assigned above Four_Contract_Minimum)
//   FiveContractTierQuantity = 5 (quantity assigned above Five_Contract_Minimum)

// Strategy45CT: copy of the author's Strategy45 whose weekday tests read the bar time one hour ahead, so that on a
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
	public class Strategy45OptimizedNQFeed : Strategy
	{
		private int PreviousCrossupBid;
		private int PreviouscrossdownBid;
		private int PreviouscrossaboveMACDbid;
		private int PreviouscrossdownMACD;
		private int PreviouscrossaboveMACD;
		private int OrderQuantityMNQ;
		private int OrderQuantityNQ;
		private int Order_Quantity;

		private MACD MACD1;
		

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version, author's NQ feed, of the author's open-source ATS class Strategy45 (Strategy 45; the study's reference settings with one-contract sizing are its defaults: with the author's NQ feed the author's settings score higher than the delivered chart-feed settings (F 1.10 against 0.14 on NQ, MNQ, ES and MES); the owner chose on 2026-12-02 that the higher-scoring preset is this class's default; README.md beside this file).";
				Name										= "Strategy45OptimizedNQFeed";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				OrderFillResolutionType						= BarsPeriodType.Minute;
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
				Limitlong					= -10;
				Two_Contract_Minimum					= 1500;
				Three_Contract_Minimum					= 2000;
				Four_Contract_Minimum					= 4000;
				Five_Contract_Minimum					= 8000;
				MACD_Max					= 100;
				MACD_Min					= -100;
				Stop_loss					= 1000000;
				Take_profit					= 1000000;
				PreviousCrossupBid					= 1;
				PreviouscrossdownBid					= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD					= 1;
				PreviouscrossaboveMACD					= 1;
				OrderQuantityMNQ					= 1;
				OrderQuantityNQ					= 1;
				Order_Quantity					= 1;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				CrossLookbackBars = 1;
				TwoContractTierQuantity = 2;
				ThreeContractTierQuantity = 3;
				FourContractTierQuantity = 4;
				FiveContractTierQuantity = 5;
				// ---- OPTIMIZED DEFAULTS (2026-12-02: the study's reference settings with one-contract sizing; with the author's NQ feed the author's settings score higher than the delivered chart-feed settings (F 1.10 against 0.14 on NQ, MNQ, ES and MES); the owner chose on 2026-12-02 that the higher-scoring preset is this class's default; README.md beside this file). The lines above are the values this class started from. ----
				MACD_Max = 50; MACD_Min = -50; TwoContractTierQuantity = 1; ThreeContractTierQuantity = 1; FourContractTierQuantity = 1;
				FiveContractTierQuantity = 1;
			}
			else if (State == State.Configure)
			{
				string nqContract = "NQ " + Instrument.Expiry.ToString("MM-yy", System.Globalization.CultureInfo.InvariantCulture);
				AddDataSeries(nqContract, Data.BarsPeriodType.Minute, 30, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Closes[1], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				SetProfitTarget("", CalculationMode.Ticks, Take_profit);
				SetStopLoss("", CalculationMode.Ticks, Stop_loss, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 3)
				return;

			 // Set 1
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 3
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossdownMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 5
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday)
				 && (MACD1.Avg[0] < MACD_Max)
				 && (MACD1.Avg[0] > MACD_Min))
			{
				EnterLong(Convert.ToInt32(Order_Quantity), "");
			}
			
			 // Set 6
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  > PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (MACD1.Avg[0] < MACD_Max)
				 && (MACD1.Avg[0] > MACD_Min)
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday))
			{
				EnterLong(Convert.ToInt32(Order_Quantity), "");
			}
			
			 // Set 7
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  >= PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday)
				 && (MACD1.Avg[0] < MACD_Max)
				 && (MACD1.Avg[0] > MACD_Min))
			{
				EnterLong(Convert.ToInt32(Order_Quantity), "");
			}
			
			 // Set 8
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  < PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossdownMACD)
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday)
				 && (MACD1.Avg[0] < MACD_Max)
				 && (MACD1.Avg[0] > MACD_Min))
			{
				EnterLong(Convert.ToInt32(Order_Quantity), "");
			}
			
			 // Set 9
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday)
				 && (MACD1.Avg[0] < MACD_Max)
				 && (MACD1.Avg[0] > MACD_Min))
			{
				EnterShort(Convert.ToInt32(Order_Quantity), @"");
			}
			
			 // Set 10
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (Times[0][0].AddHours(1).DayOfWeek == DayOfWeek.Monday)
				 && (MACD1.Avg[0] < MACD_Max)
				 && (MACD1.Avg[0] > MACD_Min))
			{
				EnterShort(Convert.ToInt32(Order_Quantity), "");
			}
			
			 // Set 11
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Two_Contract_Minimum)
			{
				Order_Quantity = TwoContractTierQuantity;
			}
			
			 // Set 12
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Three_Contract_Minimum)
			{
				Order_Quantity = ThreeContractTierQuantity;
			}
			
			 // Set 13
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Four_Contract_Minimum)
			{
				Order_Quantity = FourContractTierQuantity;
			}
			
			 // Set 14
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Five_Contract_Minimum)
			{
				Order_Quantity = FiveContractTierQuantity;
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitlong", Order=1, GroupName="Parameters")]
		public int Limitlong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Two_Contract_Minimum", Order=2, GroupName="Parameters")]
		public int Two_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Three_Contract_Minimum", Order=3, GroupName="Parameters")]
		public int Three_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Four_Contract_Minimum", Order=4, GroupName="Parameters")]
		public int Four_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Five_Contract_Minimum", Order=5, GroupName="Parameters")]
		public int Five_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-1000, int.MaxValue)]
		[Display(Name="MACD_Max", Order=6, GroupName="Parameters")]
		public int MACD_Max
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-1000, int.MaxValue)]
		[Display(Name="MACD_Min", Order=7, GroupName="Parameters")]
		public int MACD_Min
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Stop_loss", Order=8, GroupName="Parameters")]
		public int Stop_loss
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Take_profit", Order=9, GroupName="Parameters")]
		public int Take_profit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TwoContractTierQuantity", Order = 5, GroupName = "0. Optimized version")]
		public int TwoContractTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ThreeContractTierQuantity", Order = 6, GroupName = "0. Optimized version")]
		public int ThreeContractTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FourContractTierQuantity", Order = 7, GroupName = "0. Optimized version")]
		public int FourContractTierQuantity { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FiveContractTierQuantity", Order = 8, GroupName = "0. Optimized version")]
		public int FiveContractTierQuantity { get; set; }
		#endregion

	}
}
