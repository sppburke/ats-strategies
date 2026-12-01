// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 26-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 26-minute bars, and set SL = 60, TP = 200, Limitlong = -2, MACDtop = 4, MACDbottom = -4.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy44_Enhanced (Strategy 44; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy44_Enhanced.cs
// Archived download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs
// The reference already adds the primary instrument's 30-minute series.
// MacdFastPeriod replaces 12, MacdSlowPeriod replaces 26, and MacdSignalPeriod replaces 9 in MACD.
// CrossLookback replaces 1 in each CrossAbove and CrossBelow call.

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
	public class Strategy44_EnhancedOptimized : Strategy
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
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy44_Enhanced (Strategy 44; not the author's settings).";
				Name										= "Strategy44_EnhancedOptimized";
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

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				CrossLookback = 1;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 53000;	// 05:30 CT
				EndTime				= 91500;	// 09:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 26-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 8; SL = 300; StartTime = 50000; FlattenAtWindowEnd = false;
			}
			else if (State == State.Configure)
			{
				// Base hardcoded "NQ 03-25" (expired). Use the primary instrument's 30-min series instead.
				AddDataSeries(BarsPeriodType.Minute, 30);
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Closes[1], MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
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
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookback))
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(1));

			// Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookback))
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(1));

			// Set 3
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookback))
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);

			// Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookback))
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
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookback))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Quantity, "");
			}

			// Set 6 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookback))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Quantity, "");
			}

			// Set 7 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) >= PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookback))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Quantity, "");
			}

			// Set 8 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) < PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookback))
				 && (MACD1.Default[0] > PreviouscrossdownMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop))
			{
				EnterLong(Quantity, "");
			}

			// Set 9 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookback))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterShort(Quantity, "");
			}

			// Set 10 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(1) + (Limitlong * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookback))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop))
			{
				EnterShort(Quantity, "");
			}
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookback { get; set; }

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
