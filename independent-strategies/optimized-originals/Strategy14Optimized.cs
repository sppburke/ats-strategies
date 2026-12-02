// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 62-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 62-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy14 (Strategy 14; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_14_NT8/Strategy14.cs
// Archive: downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs
// New settings and the original literals they replace:
//   DoubleStochasticsPeriod = 10 (DoubleStochastics period).
//   RssEma1Period = 10 (RSS EMA1 period).
//   RssEma2Period = 40 (RSS EMA2 period).
//   RssLength = 5 (RSS length).
//   MacdFastPeriod = 12 (MACD fast period).
//   MacdSlowPeriod = 26 (MACD slow period).
//   MacdSmoothPeriod = 9 (MACD signal smoothing period).
//   MacdCrossLookback = 1 (lookback in bars for both MACD crossover entries and exits).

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
	public class Strategy14Optimized : Strategy
	{
		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy14 (Strategy 14; not the author's settings).";
				Name										= "Strategy14Optimized";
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
				DShigh					= 90;
				Dslow					= 10;

				DoubleStochasticsPeriod = 10;
				RssEma1Period = 10;
				RssEma2Period = 40;
				RssLength = 5;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 62-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				DoubleStochasticsPeriod = 14; RssEma2Period = 18; RssLength = 9; MacdFastPeriod = 16; MacdSlowPeriod = 18;
				MacdSmoothPeriod = 12; MacdCrossLookback = 2;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				DoubleStochastics1				= DoubleStochastics(Close, DoubleStochasticsPeriod);
				RSS1				= RSS(Close, RssEma1Period, RssEma2Period, RssLength);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((IsRising(DoubleStochastics1.K) == false)
				 && (IsRising(RSS1) == false)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (DoubleStochastics1[0] <= DShigh))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((IsRising(DoubleStochastics1.K) == true)
				 && (IsRising(RSS1) == true)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (DoubleStochastics1[0] <= DShigh))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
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
		[Display(Name="DShigh", Order=1, GroupName="Parameters")]
		public int DShigh
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dslow", Order=2, GroupName="Parameters")]
		public int Dslow
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssEma1Period", Order = 2, GroupName = "0. Optimized version")]
		public int RssEma1Period { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssEma2Period", Order = 3, GroupName = "0. Optimized version")]
		public int RssEma2Period { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssLength", Order = 4, GroupName = "0. Optimized version")]
		public int RssLength { get; set; }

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
		[Display(Name = "MacdSmoothPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }
		#endregion

	}
}
