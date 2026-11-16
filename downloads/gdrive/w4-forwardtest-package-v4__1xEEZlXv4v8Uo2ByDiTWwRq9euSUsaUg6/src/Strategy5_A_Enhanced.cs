#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy5  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (MACD(12,26,9) + RSS(Close,10,40,5) + DoubleStochasticsinput(RSS,10);
// Set1 long on CrossAbove(MACD,2) & DSinput>=DStop; Set2 short on CrossBelow(MACD,2) &
// DSinput<=Dsbottom; Set3/4 exit on MACD cross lookback 1). Three wrappers, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE   3) DIRECTION.  (Distinct from the pre-existing Strategy5_Enhanced.cs.)
//
//   ROSTER STATS : n=72, winN=16, window PF 2.51, PF-2d 2.51, window net +$13,875.
//   WINDOW       : 21:30-01:00 CT (native Central clock — OVERNIGHT, Start>End; baked below).
//   INSTRUMENT   : NQ            DATA SERIES: 44-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
//   Dependencies : custom indicators DoubleStochasticsinput, RSS (bin/Custom/Indicators).
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy5_A_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;
		private RSS RSS1;
		private DoubleStochasticsinput DoubleStochasticsinput1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 5 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy5_A_Enhanced";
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
				DStop										= 90;
				Dsbottom									= 10;
				Period										= 14;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 213000;	// 21:30 CT
				EndTime				= 10000;	// 01:00 CT  -- overnight window (Start > End)
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				MACD1					= MACD(Close, 12, 26, 9);
				RSS1					= RSS(Close, 10, 40, 5);
				DoubleStochasticsinput1	= DoubleStochasticsinput(RSS1, 10);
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

			if (CurrentBars[0] < 2)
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

			// ---- Base Strategy5 logic (unchanged), entries direction-gated ----
			// Set 1 (long)
			if ((CrossAbove(MACD1.Default, MACD1.Avg, 2))
				 && (DoubleStochasticsinput1[0] >= DStop)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (short)
			if ((CrossBelow(MACD1.Default, MACD1.Avg, 2))
				 && (DoubleStochasticsinput1[0] <= Dsbottom)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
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
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Period", Order=3, GroupName="Parameters")]
		public int Period { get; set; }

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
