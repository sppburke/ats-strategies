// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 33-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 33-minute bars, and set GrinderStopLoss = 400.
// On the micros the settings in account currency are one tenth: MNQ GrinderStopLoss = 200; MES GrinderStopLoss = 40 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy106_B_Enhanced (Strategy 106; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy106_B_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy106_B_Enhanced.cs
// HunterPfePeriod replaces 14, the period in PFE(Close, 14, 10).
// HunterPfeSmooth replaces 10, the smoothing in PFE(Close, 14, 10).
// GrinderPfePeriod replaces 14, the period in PFE(BarsArray[1], 14, 10).
// GrinderPfeSmooth replaces 10, the smoothing in PFE(BarsArray[1], 14, 10).
// GrinderInputStochPeriod replaces 10, the period in DoubleStochasticsinput(grinderPFE, 10).
// GrinderPriceStochPeriod replaces 10, the period in DoubleStochastics(BarsArray[1], 10).

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy106_B_EnhancedOptimized : Strategy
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
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy106_B_Enhanced (Strategy 106; not the author's settings).";
				Name										= "Strategy106_B_EnhancedOptimized";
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
				StartTime			= 170000;	// 17:00 CT (18:00 ET)
				EndTime				= 220000;	// 22:00 CT (23:00 ET)
				Quantity			= 1;
				Direction			= TradeDir.Both;

				HunterPfePeriod = 14;
				HunterPfeSmooth = 10;
				GrinderPfePeriod = 14;
				GrinderPfeSmooth = 10;
				GrinderInputStochPeriod = 10;
				GrinderPriceStochPeriod = 10;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 33-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				HunterPfePeriod = 8; GrinderPfePeriod = 20; GrinderStopLoss = 2000; EndTime = 190000;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(BarsPeriodType.Minute, 33);
			}
			else if (State == State.DataLoaded)
			{
				hunterPFE		= PFE(Close, HunterPfePeriod, HunterPfeSmooth);
				grinderPFE		= PFE(BarsArray[1], GrinderPfePeriod, GrinderPfeSmooth);
				grinderDSInput	= DoubleStochasticsinput(grinderPFE, GrinderInputStochPeriod);
				grinderDS		= DoubleStochastics(BarsArray[1], GrinderPriceStochPeriod);
				if (Instrument != null && Instrument.MasterInstrument.Name != "MHG")
					Print($"[{Name}] WARNING: intended instrument is MHG but applied to {Instrument.MasterInstrument.Name}.");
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
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "HunterPfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int HunterPfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "HunterPfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int HunterPfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "GrinderPfePeriod", Order = 3, GroupName = "0. Optimized version")]
		public int GrinderPfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "GrinderPfeSmooth", Order = 4, GroupName = "0. Optimized version")]
		public int GrinderPfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "GrinderInputStochPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int GrinderInputStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "GrinderPriceStochPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int GrinderPriceStochPeriod { get; set; }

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
