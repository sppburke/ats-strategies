// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 50-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 50-minute bars, and set SL = 46.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy49 (Strategy 49; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_49/Strategy49.cs
// Download: downloads/gdrive/copy-of-strategy-49__1CSBGgX-AkzXUW_if8EdhDt8EVvQZTU1v/src/Strategies/Strategy49.cs
// CloseExtremaPeriod = 14 replaces 14 in the MIN and MAX periods on Close.
// VwmaPeriod = 14 replaces 14 in the VWMA period.
// SmaPeriod = 360 replaces 360 in the SMA period.
// SmaSlopeLookback = 1 replaces 1 in both SMA bars-ago comparisons and their history guard.
// MacdFastPeriod = 12 replaces 12 in the fast MACD period.
// MacdSlowPeriod = 26 replaces 26 in the slow MACD period.
// MacdSignalPeriod = 9 replaces 9 in the MACD average period.
// MacdCrossLookback = 1 replaces 1 in both MACD crossover lookbacks.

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
	public class Strategy49Optimized : Strategy
	{
		private MIN MIN1;
		private VWMA VWMA1;
		private SMA SMA1;
		private MACD MACD1;
		private MAX MAX1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy49 (Strategy 49; not the author's settings).";
				Name										= "Strategy49Optimized";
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
				SL					= 50;
				CloseExtremaPeriod = 14;
				VwmaPeriod = 14;
				SmaPeriod = 360;
				SmaSlopeLookback = 1;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 50-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				CloseExtremaPeriod = 29; VwmaPeriod = 16; MacdSignalPeriod = 15; SL = 230;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MIN1				= MIN(Close, CloseExtremaPeriod);
				VWMA1				= VWMA(Close, VwmaPeriod);
				SMA1				= SMA(Close, SmaPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				MAX1				= MAX(Close, CloseExtremaPeriod);
				MIN1.Plots[0].Brush = Brushes.DarkCyan;
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				MAX1.Plots[0].Brush = Brushes.Yellow;
				SMA1.Plots[0].Brush = Brushes.Goldenrod;
				AddChartIndicator(MIN1);
				AddChartIndicator(VWMA1);
				AddChartIndicator(MAX1);
				AddChartIndicator(SMA1);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < SmaSlopeLookback)
				return;

			 // Set 1
			if ((Low[0] < MIN1[0])
				 && (IsRising(VWMA1) == true)
				 && (SMA1[SmaSlopeLookback] < SMA1[0]))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 3
			if ((High[0] > MAX1[0])
				 && (IsRising(VWMA1) == false)
				 && (SMA1[SmaSlopeLookback] > SMA1[0]))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CloseExtremaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int CloseExtremaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VwmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int VwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SmaPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int SmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "SmaSlopeLookback", Order = 4, GroupName = "0. Optimized version")]
		public int SmaSlopeLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSignalPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MacdCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL
		{ get; set; }
		#endregion

	}
}
