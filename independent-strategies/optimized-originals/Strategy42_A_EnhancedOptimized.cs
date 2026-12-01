// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 117-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 117-minute bars, and set SL = 120, TP = 200.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy42_A_Enhanced (Strategy 42; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy42_A_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs
// MacdFastPeriod = 12, MacdSlowPeriod = 26, MacdSignalPeriod = 9 replace the MACD periods.
// CrossLookbackBars = 1 replaces the lookback in every cross test, for both tracking and entry.
// BaseStartHour = 0, BaseStartMinute = 0, BaseStartSecond = 0 replace the strict lower TimeSpan bound.
// BaseEndHour = 22, BaseEndMinute = 0, BaseEndSecond = 0 replace the strict upper TimeSpan bound.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy42_A_EnhancedOptimizedEachTick), tuned on that shorter tick history (README.md lists them).

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy42_A_EnhancedOptimized : Strategy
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
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy42_A_Enhanced (Strategy 42; not the author's settings).";
				Name										= "Strategy42_A_EnhancedOptimized";
				Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnEachTick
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
				Limitlong									= 0;
				Limitshort									= 0;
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
				CrossLookbackBars = 1;
				BaseStartHour = 0;
				BaseStartMinute = 0;
				BaseStartSecond = 0;
				BaseEndHour = 22;
				BaseEndMinute = 0;
				BaseEndSecond = 0;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 70000;	// 07:00 CT
				EndTime				= 110000;	// 11:00 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 117-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 14; MacdSlowPeriod = 18; SL = 600; EndTime = 130000; FlattenAtWindowEnd = false;
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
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
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(0));

			// Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(0));

			// Set 3
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);

			// Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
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
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(BaseStartHour, BaseStartMinute, BaseStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(BaseEndHour, BaseEndMinute, BaseEndSecond)))
			{
				EnterLong(Quantity, "");
			}

			// Set 6 (long)
			if (Direction != TradeDir.Short
				&& ((GetCurrentBid(0) + (Limitlong * TickSize)) < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(BaseStartHour, BaseStartMinute, BaseStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(BaseEndHour, BaseEndMinute, BaseEndSecond)))
			{
				EnterLong(Quantity, "");
			}

			// Set 7 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(0) + (Limitshort * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(BaseStartHour, BaseStartMinute, BaseStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(BaseEndHour, BaseEndMinute, BaseEndSecond)))
			{
				EnterShort(Quantity, "");
			}

			// Set 8 (short)
			if (Direction != TradeDir.Long
				&& ((GetCurrentBid(0) + (Limitshort * TickSize)) > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (Times[0][0].TimeOfDay > new TimeSpan(BaseStartHour, BaseStartMinute, BaseStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(BaseEndHour, BaseEndMinute, BaseEndSecond)))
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
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "BaseStartHour", Order = 5, GroupName = "0. Optimized version")]
		public int BaseStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "BaseStartMinute", Order = 6, GroupName = "0. Optimized version")]
		public int BaseStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "BaseStartSecond", Order = 7, GroupName = "0. Optimized version")]
		public int BaseStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "BaseEndHour", Order = 8, GroupName = "0. Optimized version")]
		public int BaseEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "BaseEndMinute", Order = 9, GroupName = "0. Optimized version")]
		public int BaseEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "BaseEndSecond", Order = 10, GroupName = "0. Optimized version")]
		public int BaseEndSecond { get; set; }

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
