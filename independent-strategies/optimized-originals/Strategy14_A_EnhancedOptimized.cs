// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 56-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 56-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy14_A_Enhanced (Strategy 14; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy14_A_Enhanced.cs
// Archived download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs
// New settings and the reference literals they replace:
//   DoubleStochasticsPeriod (the author's literal: 10) replaces 10 for the DoubleStochastics period.
//   RssFastPeriod (the author's literal: 10) replaces 10 for the RSS first EMA period.
//   RssSlowPeriod (the author's literal: 40) replaces 40 for the RSS second EMA period.
//   RssLength (the author's literal: 5) replaces 5 for the RSS length.
//   MacdFastPeriod (the author's literal: 12) replaces 12 for the MACD fast period.
//   MacdSlowPeriod (the author's literal: 26) replaces 26 for the MACD slow period.
//   MacdSmooth (the author's literal: 9) replaces 9 for the MACD signal-line smoothing period.
//   EntryCrossLookback (the author's literal: 1) replaces 1 for the MACD cross lookback in both entry tests.
//   ExitCrossLookback (the author's literal: 1) replaces 1 for the MACD cross lookback in both signal exits.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy14_A_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy14_A_Enhanced (Strategy 14; not the author's settings).";
				Name										= "Strategy14_A_EnhancedOptimized";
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
				StartTime			= 170000;	// 17:00 CT
				EndTime				= 200000;	// 20:00 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				DoubleStochasticsPeriod = 10;
				RssFastPeriod = 10;
				RssSlowPeriod = 40;
				RssLength = 5;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmooth = 9;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 56-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EndTime = 220000; MacdFastPeriod = 21; MacdSlowPeriod = 34; MacdSmooth = 4; ExitCrossLookback = 4;
			}
			else if (State == State.DataLoaded)
			{
				DoubleStochastics1	= DoubleStochastics(Close, DoubleStochasticsPeriod);
				RSS1				= RSS(Close, RssFastPeriod, RssSlowPeriod, RssLength);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmooth);
				if (Instrument != null && Instrument.MasterInstrument.Name != "GC")
					Print($"[{Name}] WARNING: intended instrument is GC but applied to {Instrument.MasterInstrument.Name}.");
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
				 && (CrossBelow(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (DoubleStochastics1[0] <= DShigh)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (long)
			if ((IsRising(DoubleStochastics1.K) == true)
				 && (IsRising(RSS1) == true)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (DoubleStochastics1[0] <= DShigh)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 3 (exit long)
			if (CrossBelow(MACD1.Default, MACD1.Avg, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 4 (exit short)
			if (CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookback))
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
		[Display(Name = "RssFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int RssFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int RssSlowPeriod { get; set; }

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
		[Display(Name = "MacdSmooth", Order = 7, GroupName = "0. Optimized version")]
		public int MacdSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }
		#endregion
	}
}
