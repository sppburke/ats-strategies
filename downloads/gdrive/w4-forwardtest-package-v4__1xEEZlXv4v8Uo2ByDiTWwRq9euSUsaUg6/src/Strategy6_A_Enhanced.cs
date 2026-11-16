#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy6  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (PFE(Close,14,10) -> DoubleStochasticsinput(PFE,10) + DoubleStochastics(Close,10);
// Set1 long: DSinput>=DStop & IsRising(DS.K); Set2 short: DSinput<=Dsbottom & !IsRising(DS.K).
// Exit = Currency stop (SetStopLoss Currency = StopLossAmount) + session close; no signal exit).
// Three wrappers added, all DEFAULTED ON:  1) TIME GATE   2) SIZE   3) DIRECTION.
//
//   ROSTER STATS : n=301, winN=19, window PF 12.46, PF-2d 12.46, window net +$12,150.
//   WINDOW       : 14:30-16:00 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 59-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
//   Dependencies : custom indicators DoubleStochasticsinput, DoubleStochastics (bin/Custom/Indicators).
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy6_A_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private PFE PFE1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochastics DoubleStochastics1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				StopLossAmount								= 500;
				Description = "Strategy 6 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy6_A_Enhanced";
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
				StartTime			= 143000;	// 14:30 CT
				EndTime				= 160000;	// 16:00 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.Configure)
			{
				SetStopLoss(CalculationMode.Currency, StopLossAmount);
			}
			else if (State == State.DataLoaded)
			{
				PFE1					= PFE(Close, 14, 10);
				DoubleStochasticsinput1	= DoubleStochasticsinput(PFE1, 10);
				DoubleStochastics1		= DoubleStochastics(Close, 10);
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

			// ---- Base Strategy6 logic (unchanged), entries direction-gated ----
			// Set 1 (long)
			if ((DoubleStochasticsinput1[0] >= DStop)
				 && (IsRising(DoubleStochastics1.K) == true)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (short)
			if ((DoubleStochasticsinput1[0] <= Dsbottom)
				 && (IsRising(DoubleStochastics1.K) == false)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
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

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="StopLossAmount", Description="Stop Loss Amount in Currency", Order=4, GroupName="Parameters")]
		public double StopLossAmount { get; set; }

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
