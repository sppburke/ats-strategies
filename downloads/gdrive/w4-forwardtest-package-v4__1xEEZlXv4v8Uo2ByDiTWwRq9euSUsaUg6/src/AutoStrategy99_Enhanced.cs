#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of AutoStrategy99  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (long-only: EnterLong when ATR(14) < ~12 and the day is Mon/Tue/Thu/Fri/Sat;
// exit via a 0.25% Parabolic SAR stop + session close). Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION (Long/Short/Both).
//
//   >>> Base is LONG-ONLY (there is no short entry logic). Direction DEFAULTS TO LONG; setting
//       Short/Both has no short setups to act on — it only gates the long entry off under Short.
//
//   ROSTER STATS : n=63, winN=25, window PF 16.42, PF-2d 2.11, window net +$43,030.
//   WINDOW       : 11:30-15:00 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 1400-Tick
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class AutoStrategy99_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy99_Enhanced";
				Description = "AutoStrategy 99 — Q3/Q4 forward-test Enhanced build";
				SupportsOptimizationGraph                 = false;
				DisconnectDelaySeconds                    = 8000;
				ConnectionLossHandling                    = ConnectionLossHandling.Recalculate;
				StartBehavior                             = StartBehavior.WaitUntilFlatSynchronizeAccount;
				RealtimeErrorHandling                     = RealtimeErrorHandling.IgnoreAllErrors;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 113000;	// 11:30 CT
				EndTime				= 150000;	// 15:00 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Long;	// base is long-only
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, 0.0025);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ATR(14));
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
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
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

			// ---- Base AutoStrategy99 logic (unchanged), direction-gated ----
			if (ATR(14)[0].ApproxCompare(12.00000000004) < 0
				&& (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Thursday || Times[0][0].DayOfWeek == DayOfWeek.Friday || Times[0][0].DayOfWeek == DayOfWeek.Saturday)
				&& Direction != TradeDir.Short)
				EnterLong(Quantity, "");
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
