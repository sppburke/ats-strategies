// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 87-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 87-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy9_Enhanced (Strategy 9; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy9_Enhanced.cs
// Archive source: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy9_Enhanced.cs
// FisherPeriod replaces 10 in FisherTransform(Close, 10).
// CrossLookback replaces 1 in both CrossAbove and CrossBelow.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy9 (Satellite)
//
// Base logic UNCHANGED (FisherTransform(Close,10) zero-cross reversal: CrossAbove(FT, Middle) -> long,
// CrossBelow(FT, Middle) -> short; Middle=0; no stops). Bidirectional. Three wrappers added, all ON:
//   1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION.
//
//   WINDOW       : 07:30-11:15 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 73-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy9_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private FisherTransform FisherTransform1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy9_Enhanced (Strategy 9; not the author's settings). Strategy 9 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy9_EnhancedOptimized";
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
				Middle										= 0;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 73000;	// 07:30 CT
				EndTime				= 111500;	// 11:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				FisherPeriod = 10;
				CrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 87-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StartTime = 53000; EndTime = 151500; FisherPeriod = 14; CrossLookback = 2;
			}
			else if (State == State.DataLoaded)
			{
				FisherTransform1 = FisherTransform(Close, FisherPeriod);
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

			if (CurrentBars[0] < 1)
				return;

			// TIME GATE: outside the window, flatten once and take no further action.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// ---- Base Strategy9 logic (unchanged), direction-gated ----
			// Set 1 (long)
			if (CrossAbove(FisherTransform1, Middle, CrossLookback) && Direction != TradeDir.Short)
				EnterLong(Quantity, "");

			// Set 2 (short)
			if (CrossBelow(FisherTransform1, Middle, CrossLookback) && Direction != TradeDir.Long)
				EnterShort(Quantity, "");
		}

		#region Properties
		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="Middle", Order=1, GroupName="Parameters")]
		public int Middle { get; set; }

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
		[Display(Name = "FisherPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int FisherPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookback", Order = 2, GroupName = "0. Optimized version")]
		public int CrossLookback { get; set; }
		#endregion
	}
}
