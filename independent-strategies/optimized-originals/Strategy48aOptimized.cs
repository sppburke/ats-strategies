// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 1-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 1-minute bars, and set Bidlimit = 0, Asklimit = 3.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy48a (Strategy 48; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_48a/Strategy48a.cs
// Archived download: downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs
// TrendVwmaPeriod replaces 180 (period of the trend VWMA).
// TrendEmaPeriod replaces 180 (period of the EMA also used for the short slope check).
// SlowEmaPeriod replaces 360 (period of the slower EMA).
// FastVwmaPeriod replaces 14 (period of the VWMA compared to the previous close).
// PriceSmaPeriod replaces 90 (period of the SMA compared to the previous close).
// FilterSmaPeriod replaces 90 (period of the SMA compared to a VWMA).
// FilterVwmaPeriod replaces 90 (period of the VWMA compared to the SMA on shorts).
// PreviousBarsAgo replaces 1 (prior close, prior VWMA and prior EMA indices).
// RecentBarsAgo replaces 2 (recent moving-average, high and low indices).
// EarlierBarsAgo replaces 5 (earlier moving-average indices and matching bar guard).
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
	public class Strategy48aOptimized : Strategy
	{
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
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy48a (Strategy 48; not the author's settings). 1 minute, limit orders";
				Name										= "Strategy48aOptimized";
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
				Bidlimit					= 0;
				Asklimit					= 0;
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
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 1-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				TrendVwmaPeriod = 252; TrendEmaPeriod = 252; Bidlimit = -1; Asklimit = 17;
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
				EnterLongLimit(Convert.ToInt32(DefaultQuantity), (GetCurrentBid(0) + (Bidlimit * TickSize)) , "");
			}
			
			 // Set 2
			if (Close[0] < Position.AveragePrice)
			{
				ExitLongLimit(Convert.ToInt32(DefaultQuantity), (GetCurrentAsk(0) + (Asklimit * TickSize)) , "", @"");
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
				EnterShortLimit(Convert.ToInt32(DefaultQuantity), (GetCurrentAsk(0) + (Asklimit * TickSize)) , "");
			}
			
			 // Set 4
			if (Close[0] > Position.AveragePrice)
			{
				ExitShortLimit(Convert.ToInt32(DefaultQuantity), (GetCurrentBid(0) + (Bidlimit * TickSize)) , "", "");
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
		[Range(-100, int.MaxValue)]
		[Display(Name="Bidlimit", Order=1, GroupName="Parameters")]
		public int Bidlimit
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Asklimit", Order=2, GroupName="Parameters")]
		public int Asklimit
		{ get; set; }
		#endregion

	}
}
