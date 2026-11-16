#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy15c  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (MACD(12,26,9) + DoubleStochasticsinput(MACD.Diff,10); cross entries,
// MACD-cross exits). Params DSbottom/DStop preserved. Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION (Long/Short/Both).
//
//   ROSTER STATS : n=28, winN=8, window PF 24.26, PF-2d 1.44, window net +$82,100.
//   WINDOW       : 07:15-09:15 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 57-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
//   Dependency   : custom indicator DoubleStochasticsinput (bin/Custom/Indicators).
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy15c_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 15c — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy15c_Enhanced";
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
			}
			else if (State == State.DataLoaded)
			{
				MACD1					= MACD(Close, 12, 26, 9);
				DoubleStochasticsinput1	= DoubleStochasticsinput(MACD1.Diff, 10);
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
					if (Position.MarketPosition == MarketPosition.Long) ExitLong(Convert.ToInt32(Quantity), "", "");
					else                                                ExitShort(Convert.ToInt32(Quantity), "", "");
				}
				return;
			}

			// ---- Base Strategy15c logic (unchanged), entries direction-gated ----
			// Set 1 (long entry)
			if ((CrossAbove(DoubleStochasticsinput1, DSbottom, 1))
				 && (MACD1.Avg[1] < MACD1.Avg[0])
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (short entry)
			if ((CrossBelow(DoubleStochasticsinput1, DStop, 1))
				 && (MACD1.Avg[1] > MACD1.Avg[0])
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 3 (exit short) — base exit logic, unchanged
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}

			// Set 4 (exit long) — base exit logic, unchanged
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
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
		#endregion
	}
}
