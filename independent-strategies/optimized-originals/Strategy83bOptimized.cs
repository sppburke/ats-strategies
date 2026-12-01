// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 52-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 52-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy83b (Strategy 83; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_83b/Strategy83b.cs
// Archive: downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs
// MacdFastPeriod = 12 replaces the fast period in MACD(Close, 12, 26, 9).
// MacdSlowPeriod = 26 replaces the slow period in MACD(Close, 12, 26, 9).
// MacdSignalPeriod = 9 replaces the smoothing period in MACD(Close, 12, 26, 9).
// DoubleStochasticsPeriod = 10 replaces the period in DoubleStochastics(Close, 10).
// RssFastPeriod = 10 replaces the EMA1 in RSS(Close, 10, 40, 5).
// RssSlowPeriod = 40 replaces the EMA2 in RSS(Close, 10, 40, 5).
// RssLength = 5 replaces the length in RSS(Close, 10, 40, 5).
// EntryCrossLookback = 1 replaces the lookback in both entry CrossAbove calls.
// ExitCrossLookback = 1 replaces the lookback in both exit CrossBelow calls.
// EntryStartHour = 0 replaces the hour in the lower time bound.
// EntryStartMinute = 0 replaces the minute in the lower time bound.
// EntryStartSecond = 0 replaces the second in the lower time bound.
// EntryEndHour = 22 replaces the hour in the upper time bound.
// EntryEndMinute = 0 replaces the minute in the upper time bound.
// EntryEndSecond = 0 replaces the second in the upper time bound.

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
	public class Strategy83bOptimized : Strategy
	{
		private MACD MACD1;
		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy83b (Strategy 83; not the author's settings).";
				Name										= "Strategy83bOptimized";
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

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				DoubleStochasticsPeriod = 10;
				RssFastPeriod = 10;
				RssSlowPeriod = 40;
				RssLength = 5;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				EntryStartHour = 0;
				EntryStartMinute = 0;
				EntryStartSecond = 0;
				EntryEndHour = 22;
				EntryEndMinute = 0;
				EntryEndSecond = 0;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 52-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				DoubleStochasticsPeriod = 6; EntryStartHour = 2; EntryEndHour = 20;
			}
			else if (State == State.Configure)
			{
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				DoubleStochastics1				= DoubleStochastics(Close, DoubleStochasticsPeriod);
				RSS1				= RSS(Close, RssFastPeriod, RssSlowPeriod, RssLength);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1)
				return;

			 // Set 1
			if ((CrossAbove(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (CrossAbove(DoubleStochastics1, RSS1, EntryCrossLookback))
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(MACD1.Default, MACD1.Avg, ExitCrossLookback))
				 && (CrossBelow(DoubleStochastics1, RSS1, ExitCrossLookback)))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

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
		[Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssFastPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int RssFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssSlowPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int RssSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssLength", Order = 7, GroupName = "0. Optimized version")]
		public int RssLength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryStartHour", Order = 10, GroupName = "0. Optimized version")]
		public int EntryStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartMinute", Order = 11, GroupName = "0. Optimized version")]
		public int EntryStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartSecond", Order = 12, GroupName = "0. Optimized version")]
		public int EntryStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryEndHour", Order = 13, GroupName = "0. Optimized version")]
		public int EntryEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndMinute", Order = 14, GroupName = "0. Optimized version")]
		public int EntryEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndSecond", Order = 15, GroupName = "0. Optimized version")]
		public int EntryEndSecond { get; set; }
	}
}
