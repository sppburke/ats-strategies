// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 42-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 42-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy14_B_Enhanced (Strategy 14; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy14_B_Enhanced.cs
// Download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs
// Source setup: ES, 62-minute bars, 03:15-06:30 US Central.
// New settings and the reference literals they replace:
//   DoubleStochasticsPeriod = 10 (DoubleStochastics period).
//   RssEma1Period = 10 (first RSS EMA period).
//   RssEma2Period = 40 (second RSS EMA period).
//   RssLength = 5 (RSS length).
//   MacdFastPeriod = 12 (fast MACD period).
//   MacdSlowPeriod = 26 (slow MACD period).
//   MacdSmoothPeriod = 9 (MACD average smoothing period).
//   MacdCrossLookback = 1 (lookback in bars for all four MACD cross checks).

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy14 (Q3/Q4 forward-test roster: Strategy 14 B, Core)
//
// SAME base as Strategy14_A_Enhanced (one Strategy14.cs serves both the GC and ES accounts —
// instrument + bar interval are chart settings, not code). Base logic UNCHANGED (DoubleStochastics
// + RSS + MACD; Set1 short / Set2 long; Set3/4 MACD-cross exits). Three wrappers, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE   3) DIRECTION.
//
//   WINDOW       : 03:15-06:30 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : ES            DATA SERIES: 62-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
//   Dependencies : custom indicators DoubleStochastics, RSS (bin/Custom/Indicators, vendor).
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy14_B_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy14_B_Enhanced (Strategy 14; not the author's settings).";
				Name										= "Strategy14_B_EnhancedOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				IsInstantiatedOnEachOptimizationIteration	= true;
				DShigh										= 90;
				Dslow										= 10;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 31500;	// 03:15 CT
				EndTime				= 63000;	// 06:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				DoubleStochasticsPeriod = 10;
				RssEma1Period = 10;
				RssEma2Period = 40;
				RssLength = 5;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 42-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StartTime = 41500; EndTime = 73000; MacdFastPeriod = 16; MacdSmoothPeriod = 6; MacdCrossLookback = 2;
			}
			else if (State == State.DataLoaded)
			{
				DoubleStochastics1	= DoubleStochastics(Close, DoubleStochasticsPeriod);
				RSS1				= RSS(Close, RssEma1Period, RssEma2Period, RssLength);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				if (Instrument != null && Instrument.MasterInstrument.Name != "ES")
					Print($"[{Name}] WARNING: intended instrument is ES but applied to {Instrument.MasterInstrument.Name}.");
			}
		}

		private bool InSession()
		{
			if (!EnableTimeFilter) return true;
			int now = ToTime(Time[0]);
			return StartTime <= EndTime
				? (now >= StartTime && now < EndTime)
				: (now >= StartTime || now < EndTime);
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0)
				return;

			if (CurrentBars[0] < 1)
				return;

			// TIME GATE: outside the window, flatten once and take no further action.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong(Convert.ToInt32(Quantity), "", "");
					else                                                ExitShort(Convert.ToInt32(Quantity), "", "");
				}
				return;
			}

			// ---- Base Strategy14 logic (unchanged), entries direction-gated ----
			// Set 1 (short)
			if ((IsRising(DoubleStochastics1.K) == false)
				 && (IsRising(RSS1) == false)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (DoubleStochastics1[0] <= DShigh)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (long)
			if ((IsRising(DoubleStochastics1.K) == true)
				 && (IsRising(RSS1) == true)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && (DoubleStochastics1[0] <= DShigh)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 3 (exit long)
			if (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 4 (exit short)
			if (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="DShigh", Order=1, GroupName="Parameters")]
		public int DShigh { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Dslow", Order=2, GroupName="Parameters")]
		public int Dslow { get; set; }

		// ---- Enhanced ----
		[NinjaScriptProperty]
		[Display(Name="Enable Time Filter", Order=10, GroupName="Enhanced")]
		public bool EnableTimeFilter { get; set; }

		[NinjaScriptProperty] [Range(0, 235959)]
		[Display(Name="Start Time (HHMMSS, CT)", Order=11, GroupName="Enhanced")]
		public int StartTime { get; set; }

		[NinjaScriptProperty] [Range(0, 235959)]
		[Display(Name="End Time (HHMMSS, CT)", Order=12, GroupName="Enhanced")]
		public int EndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Flatten At Window End", Order=13, GroupName="Enhanced")]
		public bool FlattenAtWindowEnd { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size)", Order=14, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=15, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }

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
