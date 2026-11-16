#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy3  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic is UNCHANGED (PFE(Close,14,10) always-in reversal: IsRising -> long, else short).
// Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE  — trade only inside the validated window; flatten on exit from the window.
//   2) SIZE       — Quantity (contracts per entry).
//   3) DIRECTION  — Long / Short / Both.
//
//   ROSTER STATS : n=226, winN=52, window PF 2.06, PF-2d 1.71, window net +$2,734.
//   WINDOW       : 05:45-09:45 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : ZN            (NinjaScript can't force the primary instrument/series from code;
//   DATA SERIES  : 59-Minute      apply on the right chart. DataLoaded warns if applied to non-ZN.)
//   TIMEZONE     : windows below are CENTRAL. Requires NT8 > Tools > Options > General > Time zone =
//                  "(UTC-06:00) Central Time (US & Canada)".
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy3_B_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private PFE PFE1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 3 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy3_B_Enhanced";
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
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 54500;	// 05:45 CT
				EndTime				= 94500;	// 09:45 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				PFE1 = PFE(Close, 14, 10);
				if (Instrument != null && Instrument.MasterInstrument.Name != "ZN")
					Print($"[{Name}] WARNING: intended instrument is ZN but applied to {Instrument.MasterInstrument.Name}.");
			}
		}

		// Central-clock session gate; handles overnight windows where StartTime > EndTime.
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

			// ---- Base Strategy3 logic (unchanged), direction-gated ----
			// Set 1
			if (IsRising(PFE1) == true && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2
			if (IsRising(PFE1) == false && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}
		}

		#region Properties
		[NinjaScriptProperty]
		[Display(Name="Enable Time Filter", Order=0, GroupName="Enhanced")]
		public bool EnableTimeFilter { get; set; }

		[NinjaScriptProperty] [Range(0, 235959)]
		[Display(Name="Start Time (HHMMSS, CT)", Order=1, GroupName="Enhanced")]
		public int StartTime { get; set; }

		[NinjaScriptProperty] [Range(0, 235959)]
		[Display(Name="End Time (HHMMSS, CT)", Order=2, GroupName="Enhanced")]
		public int EndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Flatten At Window End", Order=3, GroupName="Enhanced")]
		public bool FlattenAtWindowEnd { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size)", Order=4, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=5, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }
		#endregion
	}
}
