#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy42  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (MACD(12,26,9); Sets 1-4 record bid + MACD at each cross; Sets 5-6 long /
// 7-8 short enter on a MACD cross when current bid ± Limit*TickSize compares against the prior
// opposite-cross bid AND the MACD level, inside the base's own 00:00-22:00 filter; wide managed
// SL/TP = 1000 ticks each = the "0limits" tag). Cross-tracking (Sets 1-4) runs every tick so the
// prior-cross references stay continuous; only the ENTRY sets are window-gated. OnEachTick.
// Three wrappers added, all DEFAULTED ON:  1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION.
//
//   ROSTER STATS : n=56, winN=14, window PF 4.20, PF-2d 2.05, window net +$22,360.
//   WINDOW       : 07:00-11:00 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 86-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central. (Base's own 00:00-22:00 filter is
//                  kept verbatim but is subsumed by the tighter window below.)
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy42_A_Enhanced : Strategy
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
				Description = "Strategy 42 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy42_A_Enhanced";
				Calculate									= Calculate.OnEachTick;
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
				Limitlong									= 0;   // W4 v4 2026-07-13: account name '_0limits' indicates the recorded instance zeroed these (name-tell, not DB-verified)
				Limitshort									= 0;   // W4 v4 2026-07-13: account name '_0limits' indicates the recorded instance zeroed these (name-tell, not DB-verified)
				PreviousCrossupBid							= 1;
				PreviouscrossdownBid						= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD						= 1;
				PreviouscrossaboveMACD						= 1;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 70000;	// 07:00 CT
				EndTime				= 110000;	// 11:00 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Close, 12, 26, 9);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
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

			if (CurrentBars[0] < 1)
				return;

			// ---- Base cross-tracking (Sets 1-4) — runs every tick to keep prior-cross refs continuous ----
			// Set 1
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(0));

			// Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(0));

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

			// ---- Base entries (Sets 5-8), direction-gated ----
			// Set 5 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(0) + (Limitlong * TickSize)) > PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(0, 0, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(22, 0, 0)))
			{
				EnterLong(Quantity, "");
			}

			// Set 6 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(0) + (Limitlong * TickSize)) < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(0, 0, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(22, 0, 0)))
			{
				EnterLong(Quantity, "");
			}

			// Set 7 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(0) + (Limitshort * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(0, 0, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(22, 0, 0)))
			{
				EnterShort(Quantity, "");
			}

			// Set 8 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(0) + (Limitshort * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(0, 0, 0))
				 && (Times[0][0].TimeOfDay < new TimeSpan(22, 0, 0)))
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
