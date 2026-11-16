#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy14  (Q3/Q4 forward-test roster: "(account)", Core)
//
// SAME base as Strategy14_A_Enhanced (one Strategy14.cs serves both the GC and ES accounts —
// instrument + bar interval are chart settings, not code). Base logic UNCHANGED (DoubleStochastics
// + RSS + MACD; Set1 short / Set2 long; Set3/4 MACD-cross exits). Three wrappers, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE   3) DIRECTION.
//
//   ROSTER STATS : n=76, winN=13, window PF 3.43, PF-2d 1.77, window net +$15,938.
//   WINDOW       : 03:15-06:30 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : ES            DATA SERIES: 62-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
//   Dependencies : custom indicators DoubleStochastics, RSS (bin/Custom/Indicators, vendor).
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy14_B_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private DoubleStochastics DoubleStochastics1;
		private RSS RSS1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 14 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy14_B_Enhanced";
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
				DShigh										= 90;
				Dslow										= 10;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 31500;	// 03:15 CT
				EndTime				= 63000;	// 06:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				DoubleStochastics1	= DoubleStochastics(Close, 10);
				RSS1				= RSS(Close, 10, 40, 5);
				MACD1				= MACD(Close, 12, 26, 9);
				if (Instrument != null && Instrument.MasterInstrument.Name != "ES")
					Print($"[{Name}] WARNING: intended instrument is ES but applied to {Instrument.MasterInstrument.Name}.");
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

			// ---- Base Strategy14 logic (unchanged), entries direction-gated ----
			// Set 1 (short)
			if ((IsRising(DoubleStochastics1.K) == false)
				 && (IsRising(RSS1) == false)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (DoubleStochastics1[0] <= DShigh)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (long)
			if ((IsRising(DoubleStochastics1.K) == true)
				 && (IsRising(RSS1) == true)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (DoubleStochastics1[0] <= DShigh)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 3 (exit long)
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 4 (exit short)
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="DShigh", Order=1, GroupName="Parameters")]
		public int DShigh { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Dslow", Order=2, GroupName="Parameters")]
		public int Dslow { get; set; }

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
