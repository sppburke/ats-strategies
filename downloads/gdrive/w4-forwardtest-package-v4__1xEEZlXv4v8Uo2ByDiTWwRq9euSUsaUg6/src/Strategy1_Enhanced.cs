#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy1  (roster: "(account)", Satellite)
//   >>> Account (account) maps to Strategy1 (confirmed via NT8 Strategies tab). Base = Strategy1.cs.
//
// Base logic UNCHANGED (LinReg/VWMA cross: CrossAbove(LinReg,VWMA) -> long, CrossBelow -> short;
// LinRegres=14, VMARes=14; no stops). Bidirectional. Three wrappers added, all ON:
//   1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION.
//
//   ROSTER STATS : n=73, winN=15, window PF 1.57, PF-2d 1.62, window net +$3,210.
//   WINDOW       : 09:15-12:30 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : GC            DATA SERIES: 88-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy1_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private LinReg LinReg1;
		private VWMA VWMA1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 1 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy1_Enhanced";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Minute;
				OrderFillResolutionValue					= 1;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				IsInstantiatedOnEachOptimizationIteration	= true;
				LinRegres									= 14;
				VMARes										= 14;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 91500;	// 09:15 CT
				EndTime				= 123000;	// 12:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				LinReg1	= LinReg(Close, Convert.ToInt32(LinRegres));
				VWMA1	= VWMA(Close, Convert.ToInt32(VMARes));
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
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// ---- Base Strategy1 logic (unchanged), direction-gated ----
			// Set 1 (long)
			if (CrossAbove(LinReg1, VWMA1, 1) && Direction != TradeDir.Short)
				EnterLong(Quantity, "");

			// Set 2 (short)
			if (CrossBelow(LinReg1, VWMA1, 1) && Direction != TradeDir.Long)
				EnterShort(Quantity, "");
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="LinRegres", Order=1, GroupName="Parameters")]
		public int LinRegres { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="VMARes", Order=2, GroupName="Parameters")]
		public int VMARes { get; set; }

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
		#endregion
	}
}
