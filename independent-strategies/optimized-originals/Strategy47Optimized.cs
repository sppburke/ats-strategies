// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 16-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 16-minute bars, and set SL = 20000.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy47 (Strategy 47; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_47/Strategy47.cs
// Archived download: downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs
// TrendVwmaPeriod replaces 180 (VWMA1 period).
// TrendEmaPeriod replaces 180 (EMA1 period).
// SlowEmaPeriod replaces 360 (EMA2 period).
// FastVwmaPeriod replaces 14 (VWMA2 period).
// PriceFilterSmaPeriod replaces 90 (SMA1 period).
// AlignmentSmaPeriod replaces 90 (SMA2 period).
// AlignmentVwmaPeriod replaces 90 (VWMA3 period).
// RecentAlignmentBarsAgo replaces 2 (recent VWMA1, EMA1 and EMA2 comparisons).
// OlderAlignmentBarsAgo replaces 5 (older VWMA1, EMA1 and EMA2 comparisons and matching history guard).
// PriorCloseBarsAgo replaces 1 (prior close in both entry rules).
// PullbackExtremeBarsAgo replaces 2 (earlier high or low compared with the earlier VWMA1).
// PullbackVwmaBarsAgo replaces 1 (earlier VWMA1 compared with the earlier high or low).
// EmaSlopeBarsAgo replaces 1 (earlier EMA1 in the long-only slope check).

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
	public class Strategy47Optimized : Strategy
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
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy47 (Strategy 47; not the author's settings).";
				Name										= "Strategy47Optimized";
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
				SL					= 400;
				TrendVwmaPeriod = 180;
				TrendEmaPeriod = 180;
				SlowEmaPeriod = 360;
				FastVwmaPeriod = 14;
				PriceFilterSmaPeriod = 90;
				AlignmentSmaPeriod = 90;
				AlignmentVwmaPeriod = 90;
				RecentAlignmentBarsAgo = 2;
				OlderAlignmentBarsAgo = 5;
				PriorCloseBarsAgo = 1;
				PullbackExtremeBarsAgo = 2;
				PullbackVwmaBarsAgo = 1;
				EmaSlopeBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 16-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				TrendVwmaPeriod = 108; TrendEmaPeriod = 240; FastVwmaPeriod = 6; SL = 100000;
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
				SMA1				= SMA(Close, PriceFilterSmaPeriod);
				SMA2				= SMA(Close, AlignmentSmaPeriod);
				VWMA3				= VWMA(Close, AlignmentVwmaPeriod);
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
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < OlderAlignmentBarsAgo)
				return;

			 // Set 1
			if ((VWMA1[RecentAlignmentBarsAgo] < EMA1[RecentAlignmentBarsAgo])
				 && (EMA1[RecentAlignmentBarsAgo] < EMA2[RecentAlignmentBarsAgo])
				 && (High[0] > VWMA1[0])
				 && (Close[PriorCloseBarsAgo] < VWMA1[0])
				 && (VWMA1[OlderAlignmentBarsAgo] < EMA1[OlderAlignmentBarsAgo])
				 && (EMA1[OlderAlignmentBarsAgo] < EMA2[OlderAlignmentBarsAgo])
				 && (Close[PriorCloseBarsAgo] < Close[0])
				 && (Close[PriorCloseBarsAgo] < VWMA2[0])
				 && (High[PullbackExtremeBarsAgo] < VWMA1[PullbackVwmaBarsAgo])
				 && (Close[PriorCloseBarsAgo] < SMA1[0])
				 && (SMA2[0] < VWMA1[0]))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (Close[0] < Position.AveragePrice)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((VWMA1[RecentAlignmentBarsAgo] > EMA1[RecentAlignmentBarsAgo])
				 && (EMA1[RecentAlignmentBarsAgo] > EMA2[RecentAlignmentBarsAgo])
				 && (Low[0] < VWMA1[0])
				 && (Close[PriorCloseBarsAgo] > VWMA1[0])
				 && (VWMA1[OlderAlignmentBarsAgo] > EMA1[OlderAlignmentBarsAgo])
				 && (EMA1[OlderAlignmentBarsAgo] > EMA2[OlderAlignmentBarsAgo])
				 && (Close[PriorCloseBarsAgo] > Close[0])
				 && (Close[PriorCloseBarsAgo] > VWMA2[0])
				 && (Low[PullbackExtremeBarsAgo] > VWMA1[PullbackVwmaBarsAgo])
				 && (Close[PriorCloseBarsAgo] > SMA1[0])
				 && (SMA2[0] > VWMA3[0])
				 && (EMA1[EmaSlopeBarsAgo] < EMA1[0]))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (Close[0] > Position.AveragePrice)
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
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
		[Display(Name = "PriceFilterSmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int PriceFilterSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AlignmentSmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int AlignmentSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AlignmentVwmaPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int AlignmentVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "RecentAlignmentBarsAgo", Order = 8, GroupName = "0. Optimized version")]
		public int RecentAlignmentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(4, 255)]
		[Display(Name = "OlderAlignmentBarsAgo", Order = 9, GroupName = "0. Optimized version")]
		public int OlderAlignmentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PriorCloseBarsAgo", Order = 10, GroupName = "0. Optimized version")]
		public int PriorCloseBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PullbackExtremeBarsAgo", Order = 11, GroupName = "0. Optimized version")]
		public int PullbackExtremeBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PullbackVwmaBarsAgo", Order = 12, GroupName = "0. Optimized version")]
		public int PullbackVwmaBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "EmaSlopeBarsAgo", Order = 13, GroupName = "0. Optimized version")]
		public int EmaSlopeBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL
		{ get; set; }
		#endregion

	}
}
