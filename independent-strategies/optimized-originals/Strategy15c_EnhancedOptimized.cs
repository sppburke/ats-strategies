// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 40-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 40-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy15c_Enhanced (Strategy 15c; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy15c_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs
// New settings and reference literals:
//   MacdFastPeriod (the author's literal: 12): MACD fast EMA period.
//   MacdSlowPeriod (the author's literal: 26): MACD slow EMA period.
//   MacdSmoothPeriod (the author's literal: 9): MACD signal smoothing period.
//   DoubleStochasticPeriod (the author's literal: 10): DoubleStochasticsinput period on MACD.Diff.
//   StochasticCrossLookback (the author's literal: 1): lookback for both stochastic threshold crosses.
//   MacdCrossLookback (the author's literal: 1): lookback for the MACD crosses in both entries and exits.
//   MacdSlopeLookback (the author's literal: 1): bars back in the MACD.Avg slope comparisons and their history guard.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// Base logic UNCHANGED (MACD(12,26,9) + DoubleStochasticsinput(MACD.Diff,10); cross entries,
// MACD-cross exits). Params DSbottom/DStop preserved. Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION (Long/Short/Both).
//   WINDOW       : 07:15-09:15 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 57-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
//   Dependency   : custom indicator DoubleStochasticsinput (bin/Custom/Indicators).
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy15c_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy15c_Enhanced (Strategy 15c; not the author's settings).";
				Name										= "Strategy15c_EnhancedOptimized";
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
				DSbottom									= 10;
				DStop										= 90;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 71500;	// 07:15 CT
				EndTime				= 91500;	// 09:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				DoubleStochasticPeriod = 10;
				StochasticCrossLookback = 1;
				MacdCrossLookback = 1;
				MacdSlopeLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 40-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EndTime = 131500; FlattenAtWindowEnd = false; MacdFastPeriod = 8; MacdSlowPeriod = 42; MacdSmoothPeriod = 6;
				MacdCrossLookback = 3;
			}
			else if (State == State.DataLoaded)
			{
				MACD1					= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochasticsinput1	= DoubleStochasticsinput(MACD1.Diff, DoubleStochasticPeriod);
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

			if (CurrentBars[0] < MacdSlopeLookback)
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

			// ---- Base Strategy15c logic (unchanged), entries direction-gated ----
			// Set 1 (long entry)
			if ((CrossAbove(DoubleStochasticsinput1, DSbottom, StochasticCrossLookback))
				 && (MACD1.Avg[MacdSlopeLookback] < MACD1.Avg[0])
				 && (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (short entry)
			if ((CrossBelow(DoubleStochasticsinput1, DStop, StochasticCrossLookback))
				 && (MACD1.Avg[MacdSlopeLookback] > MACD1.Avg[0])
				 && (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 3 (exit short) — base exit logic, unchanged
			if (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}

			// Set 4 (exit long) — base exit logic, unchanged
			if (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="DSbottom", Order=1, GroupName="Parameters")]
		public int DSbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=2, GroupName="Parameters")]
		public int DStop { get; set; }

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
		[Display(Name = "MacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int DoubleStochasticPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "StochasticCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int StochasticCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MacdCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "MacdSlopeLookback", Order = 7, GroupName = "0. Optimized version")]
		public int MacdSlopeLookback { get; set; }
		#endregion
	}
}
