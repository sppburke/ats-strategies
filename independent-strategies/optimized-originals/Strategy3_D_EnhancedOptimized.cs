// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 54-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 54-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy3_D_Enhanced (Strategy 3; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy3_D_Enhanced.cs
// Archived download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy3_D_Enhanced.cs
// PfePeriod replaces 14, the PFE lookback in bars.
// PfeSmooth replaces 10, the PFE smoothing length in bars.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy3 (Strategy 3 D, Satellite roster)
//
// Base logic is UNCHANGED (PFE(Close,14,10) always-in reversal: IsRising -> long, else short).
// Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE  — trade only inside the validated window; flatten on exit from the window.
//   2) SIZE       — Quantity (contracts per entry).
//   3) DIRECTION  — Long / Short / Both.
//
//   WINDOW       : 06:15-10:30 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            (NinjaScript can't force the primary instrument/series from code;
//   DATA SERIES  : 88-Minute      apply on the right chart. DataLoaded warns if applied to non-NQ.)
//   TIMEZONE     : windows below are CENTRAL. Requires NT8 > Tools > Options > General > Time zone =
//                  "(UTC-06:00) Central Time (US & Canada)".
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy3_D_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private PFE PFE1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy3_D_Enhanced (Strategy 3; not the author's settings).";
				Name										= "Strategy3_D_EnhancedOptimized";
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
				StartTime			= 61500;	// 06:15 CT
				EndTime				= 103000;	// 10:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				PfePeriod = 14;
				PfeSmooth = 10;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 54-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				PfePeriod = 20; PfeSmooth = 14; EndTime = 143000;
			}
			else if (State == State.DataLoaded)
			{
				PFE1 = PFE(Close, PfePeriod, PfeSmooth);
				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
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
		[Range(1, int.MaxValue)]
		[Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int PfeSmooth { get; set; }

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
