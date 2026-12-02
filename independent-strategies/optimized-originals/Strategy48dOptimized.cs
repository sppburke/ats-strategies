// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 1-minute bars, and set BidLimit = 0, AskLimit = 3.
// On the micros the settings in account currency are one tenth: MNQ Two_Contract_Minimum = 100, Three_Contract_Minimum = 150, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800; MES Two_Contract_Minimum = 100, Three_Contract_Minimum = 150, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy48d (Strategy 48; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/Copy_of_Strategy_48d/Strategy48d.cs
// Archived download: downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs
// New settings and the literals they replace:
//   TrendVwmaPeriod = 180 (VWMA1 close period).
//   TrendEmaPeriod = 180 (EMA1 close period).
//   SlowEmaPeriod = 360 (EMA2 close period).
//   FastVwmaPeriod = 14 (VWMA2 close period).
//   PriceSmaPeriod = 90 (SMA1 close period).
//   FilterSmaPeriod = 90 (SMA2 close period).
//   FilterVwmaPeriod = 90 (VWMA3 close period).
//   PreviousBarsAgo = 1 (previous close, comparison VWMA and EMA slope).
//   RecentBarsAgo = 2 (recent moving-average ordering and prior high or low).
//   EarlierBarsAgo = 5 (earlier moving-average ordering and primary-bar history guard).
//   QuantityAtTier1 = 2 (order quantity assigned above the level 1 profit threshold).
//   QuantityAtTier2 = 3 (order quantity assigned above the level 2 profit threshold).
//   QuantityAtTier3 = 4 (order quantity assigned above the level 3 profit threshold).
//   QuantityAtTier4 = 5 (order quantity assigned above the level 4 profit threshold).
// Platform settings of the study's runs: IsExitOnSessionCloseStrategy = false (the author's file: true).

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
	public class Strategy48dOptimized : Strategy
	{
		private int OrderQuantity;

		private VWMA VWMA1;
		private EMA EMA1;
		private EMA EMA2;
		private VWMA VWMA2;
		private SMA SMA1;
		private SMA SMA2;
		private VWMA VWMA3;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy48d (Strategy 48; not the author's settings).";
				Name										= "Strategy48dOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;   // the set-up of the study's runs (the author's file: true)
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
				BidLimit					= 0;
				AskLimit					= 0;
				OrderQuantity					= 1;

				TrendVwmaPeriod = 180;
				TrendEmaPeriod = 180;
				SlowEmaPeriod = 360;
				FastVwmaPeriod = 14;
				PriceSmaPeriod = 90;
				FilterSmaPeriod = 90;
				FilterVwmaPeriod = 90;
				PreviousBarsAgo = 1;
				RecentBarsAgo = 2;
				EarlierBarsAgo = 5;
				QuantityAtTier1 = 2;
				QuantityAtTier2 = 3;
				QuantityAtTier3 = 4;
				QuantityAtTier4 = 5;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 1-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				TrendVwmaPeriod = 252; TrendEmaPeriod = 252; QuantityAtTier1 = 1; QuantityAtTier2 = 1; QuantityAtTier3 = 1;
				QuantityAtTier4 = 1; Two_Contract_Minimum = 1000; Three_Contract_Minimum = 1500; BidLimit = -1; AskLimit = 17;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				VWMA1				= VWMA(Close, TrendVwmaPeriod);
				EMA1				= EMA(Close, TrendEmaPeriod);
				EMA2				= EMA(Close, SlowEmaPeriod);
				VWMA2				= VWMA(Close, FastVwmaPeriod);
				SMA1				= SMA(Close, PriceSmaPeriod);
				SMA2				= SMA(Close, FilterSmaPeriod);
				VWMA3				= VWMA(Close, FilterVwmaPeriod);
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				EMA1.Plots[0].Brush = Brushes.Goldenrod;
				EMA2.Plots[0].Brush = Brushes.Goldenrod;
				SMA1.Plots[0].Brush = Brushes.Crimson;
				SMA2.Plots[0].Brush = Brushes.Goldenrod;
				VWMA3.Plots[0].Brush = Brushes.DodgerBlue;
				AddChartIndicator(VWMA1);
				AddChartIndicator(EMA1);
				AddChartIndicator(EMA2);
				AddChartIndicator(SMA1);
				AddChartIndicator(SMA2);
				AddChartIndicator(VWMA3);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < EarlierBarsAgo)
				return;

			 // Set 1
			if ((VWMA1[RecentBarsAgo] < EMA1[RecentBarsAgo])
				 && (EMA1[RecentBarsAgo] < EMA2[RecentBarsAgo])
				 && (High[0] > VWMA1[0])
				 && (Close[PreviousBarsAgo] < VWMA1[0])
				 && (VWMA1[EarlierBarsAgo] < EMA1[EarlierBarsAgo])
				 && (EMA1[EarlierBarsAgo] < EMA2[EarlierBarsAgo])
				 && (Close[PreviousBarsAgo] < Close[0])
				 && (Close[PreviousBarsAgo] < VWMA2[0])
				 && (High[RecentBarsAgo] < VWMA1[PreviousBarsAgo])
				 && (Close[PreviousBarsAgo] < SMA1[0])
				 && (SMA2[0] < VWMA1[0]))
			{
				EnterLongLimit(Convert.ToInt32(OrderQuantity), (GetCurrentBid(0) + (BidLimit * TickSize)) , "");
			}
			
			 // Set 2
			if (Close[0] < Position.AveragePrice)
			{
				ExitLongLimit(Convert.ToInt32(OrderQuantity), (GetCurrentAsk(0) + (AskLimit * TickSize)) , "", "");
			}
			
			 // Set 3
			if ((VWMA1[RecentBarsAgo] > EMA1[RecentBarsAgo])
				 && (EMA1[RecentBarsAgo] > EMA2[RecentBarsAgo])
				 && (Low[0] < VWMA1[0])
				 && (Close[PreviousBarsAgo] > VWMA1[0])
				 && (VWMA1[EarlierBarsAgo] > EMA1[EarlierBarsAgo])
				 && (EMA1[EarlierBarsAgo] > EMA2[EarlierBarsAgo])
				 && (Close[PreviousBarsAgo] > Close[0])
				 && (Close[PreviousBarsAgo] > VWMA2[0])
				 && (Low[RecentBarsAgo] > VWMA1[PreviousBarsAgo])
				 && (Close[PreviousBarsAgo] > SMA1[0])
				 && (SMA2[0] > VWMA3[0])
				 && (EMA1[PreviousBarsAgo] < EMA1[0]))
			{
				EnterShortLimit(Convert.ToInt32(OrderQuantity), (GetCurrentAsk(0) + (AskLimit * TickSize)) , "");
			}
			
			 // Set 4
			if (Close[0] > Position.AveragePrice)
			{
				ExitShortLimit(Convert.ToInt32(DefaultQuantity), (GetCurrentBid(0) + (BidLimit * TickSize)) , "", "");
			}
			
			 // Set 5
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Two_Contract_Minimum)
			{
				OrderQuantity = QuantityAtTier1;
			}
			
			 // Set 6
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Three_Contract_Minimum)
			{
				OrderQuantity = QuantityAtTier2;
			}
			
			 // Set 7
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Four_Contract_Minimum)
			{
				OrderQuantity = QuantityAtTier3;
			}
			
			 // Set 8
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Five_Contract_Minimum)
			{
				OrderQuantity = QuantityAtTier4;
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TrendVwmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int TrendVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TrendEmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int TrendEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SlowEmaPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int SlowEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FastVwmaPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int FastVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceSmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int PriceSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FilterSmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int FilterSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FilterVwmaPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int FilterVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 2)]
		[Display(Name = "PreviousBarsAgo", Order = 8, GroupName = "0. Optimized version")]
		public int PreviousBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(2, 3)]
		[Display(Name = "RecentBarsAgo", Order = 9, GroupName = "0. Optimized version")]
		public int RecentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(4, 255)]
		[Display(Name = "EarlierBarsAgo", Order = 10, GroupName = "0. Optimized version")]
		public int EarlierBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAtTier1", Order = 11, GroupName = "0. Optimized version")]
		public int QuantityAtTier1 { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAtTier2", Order = 12, GroupName = "0. Optimized version")]
		public int QuantityAtTier2 { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAtTier3", Order = 13, GroupName = "0. Optimized version")]
		public int QuantityAtTier3 { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QuantityAtTier4", Order = 14, GroupName = "0. Optimized version")]
		public int QuantityAtTier4 { get; set; }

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
		[Range(-100, int.MaxValue)]
		[Display(Name="BidLimit", Order=5, GroupName="Parameters")]
		public int BidLimit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="AskLimit", Order=6, GroupName="Parameters")]
		public int AskLimit
		{ get; set; }
		#endregion

	}
}
