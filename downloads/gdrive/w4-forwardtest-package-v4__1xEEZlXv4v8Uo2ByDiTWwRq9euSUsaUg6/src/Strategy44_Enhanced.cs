#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy44  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (MACD(Closes[1],12,26,9) on a SECONDARY 30-min series; Sets 1-4 record bid +
// MACD at each cross; Sets 5-8 long / 9-10 short enter on a MACD cross with bid-vs-prior-cross-bid
// (Limitlong) + MACD-level comparisons + MACD.Avg within [MACDbottom,MACDtop]; wide managed SL/TP =
// 1000 ticks). Cross-tracking (Sets 1-4) runs every primary bar so prior-cross refs stay continuous;
// only ENTRY sets are window-gated. Three wrappers, DEFAULTED ON: 1) TIME GATE 2) SIZE 3) DIRECTION.
//
//   >>> DEVIATION FROM VERBATIM (necessary): the base hardcoded AddDataSeries("NQ 03-25", Minute, 30)
//       — an EXPIRED contract that would fail to load. Replaced with AddDataSeries(BarsPeriodType.
//       Minute, 30), which adds the 30-min series of the PRIMARY instrument (same intent, portable).
//       Deploy on an NQ chart so the secondary series is NQ 30-min, matching the original.
//
//   ROSTER STATS : n=53, winN=10, window PF 2.56, PF-2d 2.56, window net +$10,645.
//   WINDOW       : 05:30-09:15 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 16-Minute (primary) + 30-Minute (secondary, auto)
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy44_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private int PreviousCrossupBid;
		private int PreviouscrossdownBid;
		private int PreviouscrossaboveMACDbid;
		private int PreviouscrossdownMACD;
		private int PreviouscrossaboveMACD;

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 44 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy44_Enhanced";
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
				SL											= 1000;
				TP											= 1000;
				Limitlong									= -10;
				Limitshort									= 10;
				MACDtop										= 20;
				MACDbottom									= -20;
				PreviousCrossupBid							= 1;
				PreviouscrossdownBid						= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD						= 1;
				PreviouscrossaboveMACD						= 1;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 53000;	// 05:30 CT
				EndTime				= 91500;	// 09:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.Configure)
			{
				// Base hardcoded "NQ 03-25" (expired). Use the primary instrument's 30-min series instead.
				AddDataSeries(BarsPeriodType.Minute, 30);
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Closes[1], 12, 26, 9);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);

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

			if (CurrentBars[0] < 1 || CurrentBars[1] < 3)
				return;

			// ---- Base cross-tracking (Sets 1-4) — every primary bar, keeps prior-cross refs continuous ----
			// Set 1
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(1));

			// Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(1));

			// Set 3
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);

			// Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				PreviouscrossdownMACD = Convert.ToInt32(MACD1.Default[0]);

			// TIME GATE: outside the window, flatten once and take no new entries.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// ---- Base entries (Sets 5-10), direction-gated ----
			// Set 5 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) > PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Quantity, "");
			}

			// Set 6 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Quantity, "");
			}

			// Set 7 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) >= PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Quantity, "");
			}

			// Set 8 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) < PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] > PreviouscrossdownMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop))
			{
				EnterLong(Quantity, "");
			}

			// Set 9 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterShort(Quantity, "");
			}

			// Set 10 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop))
			{
				EnterShort(Quantity, "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="Limitlong", Order=3, GroupName="Parameters")]
		public int Limitlong { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="Limitshort", Order=4, GroupName="Parameters")]
		public int Limitshort { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=5, GroupName="Parameters")]
		public int MACDtop { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=6, GroupName="Parameters")]
		public int MACDbottom { get; set; }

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
