#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy 106 "The Barbell"  (roster: "(account)", Satellite; DB/ET)
//   >>> Account (account) maps to Strategy 106 (Barbell), NOT "Strategy11" (confirmed via NT8
//       Strategies tab). Base = Strategy106.cs.
//
// Base logic UNCHANGED — dual-pod netting: HUNTER (PFE on primary 32-min, always-in ±1, no stop) +
// GRINDER (on the added 33-min series: DoubleStochasticsinput>=DStop & DS.K rising -> +1, <=Dsbottom &
// !rising -> -1, with a virtual $GrinderStopLoss kill). AGGREGATOR nets (hunter+grinder)*qty and
// EnterLong/Short the difference. Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE — outside the window the net TARGET is 0 (flattens); pods keep tracking state.
//   2) SIZE (Quantity, = base 'qty' per pod).
//   3) DIRECTION — clamps the net target (Long: >=0, Short: <=0).
//
//   ROSTER STATS : n=1938, winN=464, window PF 1.31, PF-2d 1.24, window net +$12,103.
//   WINDOW       : native 07:45-11:30 ET (local/Eastern machine) == 06:45-10:30 CT.
//   INSTRUMENT   : MGC           DATA SERIES: 32-Min (primary) + 33-Min (added)
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy106_A_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private PFE hunterPFE, grinderPFE;
		private DoubleStochasticsinput grinderDSInput;
		private DoubleStochastics grinderDS;
		private int hunterPosition = 0, grinderPosition = 0;
		private double grinderEntryPrice = 0;
		private bool grinderStoppedOut = false;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 106 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy106_A_Enhanced";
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

				DStop			= 90;
				Dsbottom		= 10;
				Period			= 14;
				GrinderStopLoss	= 500;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 64500;	// 06:45 CT (07:45 ET)
				EndTime				= 103000;	// 10:30 CT (11:30 ET)
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(BarsPeriodType.Minute, 33);
			}
			else if (State == State.DataLoaded)
			{
				hunterPFE		= PFE(Close, 14, 10);
				grinderPFE		= PFE(BarsArray[1], 14, 10);
				grinderDSInput	= DoubleStochasticsinput(grinderPFE, 10);
				grinderDS		= DoubleStochastics(BarsArray[1], 10);
				if (Instrument != null && Instrument.MasterInstrument.Name != "MGC")
					Print($"[{Name}] WARNING: intended instrument is MGC but applied to {Instrument.MasterInstrument.Name}.");
			}
		}

		// Central-clock gate on the PRIMARY series time (aggregator runs for both series).
		private bool InSession()
		{
			if (!EnableTimeFilter) return true;
			int now = ToTime(Times[0][0]);
			return StartTime <= EndTime
				? (now >= StartTime && now < EndTime)
				: (now >= StartTime || now < EndTime);
		}

		protected override void OnBarUpdate()
		{
			if (CurrentBars[0] < BarsRequiredToTrade || CurrentBars[1] < BarsRequiredToTrade)
				return;

			// ---- HUNTER (Bars[0], 32-Min): always-in ±1, no stop ----
			if (BarsInProgress == 0)
			{
				if (IsRising(hunterPFE)) hunterPosition = 1;
				else                     hunterPosition = -1;
			}

			// ---- GRINDER (Bars[1], 33-Min): DS signals + virtual $ stop ----
			if (BarsInProgress == 1)
			{
				if (grinderPosition != 0 && !grinderStoppedOut)
				{
					double currentProfit = 0;
					if (grinderPosition == 1)  currentProfit = (Close[0] - grinderEntryPrice) * Instrument.MasterInstrument.PointValue;
					if (grinderPosition == -1) currentProfit = (grinderEntryPrice - Close[0]) * Instrument.MasterInstrument.PointValue;
					if (currentProfit <= -GrinderStopLoss)
					{
						grinderPosition  = 0;
						grinderStoppedOut = true;
					}
				}

				bool signalLong  = (grinderDSInput[0] >= DStop) && IsRising(grinderDS.K);
				bool signalShort = (grinderDSInput[0] <= Dsbottom) && !IsRising(grinderDS.K);

				if (signalLong)
				{
					if (grinderPosition != 1)
					{
						grinderPosition   = 1;
						grinderEntryPrice = Close[0];
						grinderStoppedOut = false;
					}
				}
				else if (signalShort)
				{
					if (grinderPosition != -1)
					{
						grinderPosition   = -1;
						grinderEntryPrice = Close[0];
						grinderStoppedOut = false;
					}
				}
			}

			// ---- AGGREGATOR (netting) — TIME GATE + DIRECTION + SIZE applied here ----
			int netDesiredPosition = 0;
			if (InSession())
			{
				netDesiredPosition = (hunterPosition * Quantity) + (grinderPosition * Quantity);
				if (Direction == TradeDir.Long && netDesiredPosition < 0)  netDesiredPosition = 0;
				else if (Direction == TradeDir.Short && netDesiredPosition > 0) netDesiredPosition = 0;
			}

			int currentActualPosition = 0;
			if (Position.MarketPosition == MarketPosition.Long)       currentActualPosition = (int)Position.Quantity;
			else if (Position.MarketPosition == MarketPosition.Short) currentActualPosition = -(int)Position.Quantity;

			if (netDesiredPosition != currentActualPosition)
			{
				// W4 PATCH 2026-07-22: when the target is FLAT (window closed or direction-filtered),
				// use Exit orders. Managed Enter* REVERSES an opposite position instead of flattening,
				// which made target-zero unreachable and caused all-night ping-pong reversals outside
				// the trading window (found by the forward test day 1; confirmed on a fresh install).
				if (netDesiredPosition == 0)
				{
					if (currentActualPosition > 0) ExitLong();
					else if (currentActualPosition < 0) ExitShort();
					return;
				}
				int diff = netDesiredPosition - currentActualPosition;
				if (diff > 0)      EnterLong(diff, "NetAdjustLong");
				else if (diff < 0) EnterShort(Math.Abs(diff), "NetAdjustShort");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, 100)]
		[Display(Name="DStop (DS high)", Order=1, GroupName="Parameters")]
		public int DStop { get; set; }

		[NinjaScriptProperty] [Range(0, 100)]
		[Display(Name="Dsbottom (DS low)", Order=2, GroupName="Parameters")]
		public int Dsbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Period", Order=3, GroupName="Parameters")]
		public int Period { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Grinder Stop Loss ($)", Order=4, GroupName="Parameters")]
		public double GrinderStopLoss { get; set; }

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

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size per pod)", Order=13, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=14, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }
		#endregion
	}
}
