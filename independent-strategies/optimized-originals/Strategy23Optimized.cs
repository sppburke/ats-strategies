// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 14-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 14-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy23 (Strategy 23; not the author's settings).
// Author: Celan Bryant (Automated Trading Strategies).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_23/Strategy23.cs
// Archived source: downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs
// VwmaPeriod replaces 180 in VWMA(Close, 180).
// MacdFastPeriod, MacdSlowPeriod and MacdSmooth replace 12, 26 and 9 in MACD.
// EntryCrossLookback replaces 1 in both quote/VWMA crosses.
// ExitCrossLookback replaces 1 in both MACD/signal-line crosses.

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
	public class Strategy23Optimized : Strategy
	{
		private VWMA VWMA1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy23 (Strategy 23; not the author's settings).";
				Name										= "Strategy23Optimized";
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

				VwmaPeriod = 180;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmooth = 9;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 14-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				VwmaPeriod = 60; MacdFastPeriod = 14; MacdSlowPeriod = 50; MacdSmooth = 11;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				VWMA1				= VWMA(Close, VwmaPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmooth);
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(VWMA1);
				AddChartIndicator(MACD1);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if (CrossAbove(GetCurrentBid(0), VWMA1, EntryCrossLookback))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossBelow(GetCurrentAsk(0), VWMA1, EntryCrossLookback))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossBelow(MACD1.Default, MACD1.Avg, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VwmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int VwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmooth", Order = 4, GroupName = "0. Optimized version")]
		public int MacdSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }
	}
}
