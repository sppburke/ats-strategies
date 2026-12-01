// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 65-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 65-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy5_A_Enhanced (Strategy 5; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy5_A_Enhanced.cs
// Archived download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs
// New settings and reference literals:
//   MacdFastPeriod (the author's literal: 12)
//   MacdSlowPeriod (the author's literal: 26)
//   MacdSignalPeriod (the author's literal: 9)
//   RssFastEmaPeriod (the author's literal: 10)
//   RssSlowEmaPeriod (the author's literal: 40)
//   RssLength (the author's literal: 5)
//   StochasticPeriod (the author's literal: 10)
//   EntryCrossLookbackBars (the author's literal: 2)
//   ExitCrossLookbackBars (the author's literal: 1)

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
	public class Strategy5_A_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;
		private RSS RSS1;
		private DoubleStochasticsinput DoubleStochasticsinput1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy5_A_Enhanced (Strategy 5; not the author's settings).";
				Name										= "Strategy5_A_EnhancedOptimized";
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
				DStop										= 90;
				Dsbottom									= 10;
				Period										= 14;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 213000;	// 21:30 CT
				EndTime				= 10000;	// 01:00 CT  -- overnight window (Start > End)
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				RssFastEmaPeriod = 10;
				RssSlowEmaPeriod = 40;
				RssLength = 5;
				StochasticPeriod = 10;
				EntryCrossLookbackBars = 2;
				ExitCrossLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 65-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EndTime = 20000; MacdFastPeriod = 16; RssLength = 3; StochasticPeriod = 14; ExitCrossLookbackBars = 2;
			}
			else if (State == State.DataLoaded)
			{
				MACD1					= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				RSS1					= RSS(Close, RssFastEmaPeriod, RssSlowEmaPeriod, RssLength);
				DoubleStochasticsinput1	= DoubleStochasticsinput(RSS1, StochasticPeriod);
				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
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

			if (CurrentBars[0] < 2)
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

			// ---- Base Strategy5 logic (unchanged), entries direction-gated ----
			// Set 1 (long)
			if ((CrossAbove(MACD1.Default, MACD1.Avg, EntryCrossLookbackBars))
				 && (DoubleStochasticsinput1[0] >= DStop)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (short)
			if ((CrossBelow(MACD1.Default, MACD1.Avg, EntryCrossLookbackBars))
				 && (DoubleStochasticsinput1[0] <= Dsbottom)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 3 (exit long)
			if (CrossBelow(MACD1.Default, MACD1.Avg, ExitCrossLookbackBars))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 4 (exit short)
			if (CrossAbove(MACD1.Default, MACD1.Avg, ExitCrossLookbackBars))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Period", Order=3, GroupName="Parameters")]
		public int Period { get; set; }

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
		[Display(Name = "RssFastEmaPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int RssFastEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssSlowEmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int RssSlowEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RssLength", Order = 6, GroupName = "0. Optimized version")]
		public int RssLength { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StochasticPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int StochasticPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookbackBars", Order = 8, GroupName = "0. Optimized version")]
		public int EntryCrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookbackBars", Order = 9, GroupName = "0. Optimized version")]
		public int ExitCrossLookbackBars { get; set; }
		#endregion
	}
}
