// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 70-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 70-minute bars, the same settings.
// SL and TP are fractions of the entry price: the author's defaults SL = 1 and TP = 3 are 100% and 300% of it. Such a stop (a price of zero)
// or target (four times the price, below zero for a short) cannot be reached and would be refused on a live market, so this class sends no
// stop at SL of 1 or more and no target at TP of 1 or more. In the study's runs no such order ever filled; the results are the same.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy77c_A_Enhanced (Strategy 77c; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy77c_A_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs
// MacdFastPeriod replaces 12 in MACD. MacdSlowPeriod replaces 26. MacdSignalPeriod replaces 9.
// FoscChangeLookback replaces 1 in FOSC1[1]. Keep it at or below FOSCPeriod for the existing warm-up.
// MacdCrossLookback replaces 1 in both MACD crossover tests.
// The source identifies this build with the 70-minute MNQ roster window. It says the version
// used for the historical window analysis could have used a session-relative price change.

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
	public class Strategy77c_A_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private FOSC FOSC1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy77c_A_Enhanced (Strategy 77c; not the author's settings).";
				Name										= "Strategy77c_A_EnhancedOptimized";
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
				BarsRequiredToTrade							= 1;
				IsInstantiatedOnEachOptimizationIteration	= true;
				FOSCPeriod									= 3;
				NetChangemax								= 1;
				Netchangemin								= -1;
				SL											= 1;
				TP											= 3;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 70000;	// 07:00 CT
				EndTime				= 91500;	// 09:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Long;	// base is long-only
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				FoscChangeLookback = 1;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 70-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				NetChangemax = 0.075; Netchangemin = 1.7; SL = 0.0025; TP = 0.01; StartTime = 50000; EndTime = 113000;
				FlattenAtWindowEnd = false; Direction = TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				FOSC1 = FOSC(Close, Convert.ToInt32(FOSCPeriod));
				MACD1 = MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				AddChartIndicator(MACD1);

				if (SL < 1) SetStopLoss("Long", CalculationMode.Percent, SL, false);
				if (TP < 1) SetProfitTarget("Long", CalculationMode.Percent, TP);
				if (SL < 1) SetStopLoss("Short", CalculationMode.Percent, SL, false);
				if (TP < 1) SetProfitTarget("Short", CalculationMode.Percent, TP);

				if (Instrument != null && Instrument.MasterInstrument.Name != "MNQ")
					Print($"[{Name}] WARNING: intended instrument is MNQ but applied to {Instrument.MasterInstrument.Name}.");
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
			if (CurrentBars[0] < FOSCPeriod)
				return;

			// TIME GATE: outside the window, flatten once and take no further action.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong(Convert.ToInt32(Quantity), "ExitLong", "Long");
					else                                                ExitShort(Convert.ToInt32(Quantity), "ExitShort", "Short");
				}
				return;
			}

			// ---- Base FOSC net-change logic (unchanged); EnableLong/EnableShort replaced by Direction ----
			double foscNetChange = FOSC1[0] - FOSC1[FoscChangeLookback];
			bool macdCrossAbove  = CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback);
			bool macdCrossBelow  = CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback);
			bool ncAboveMax = foscNetChange > NetChangemax;
			bool ncBelowMin = foscNetChange <= Netchangemin;
			bool ncInMiddle = (foscNetChange >= Netchangemin) && (foscNetChange < NetChangemax);

			// Long logic
			if (Direction != TradeDir.Short)
			{
				if ((ncAboveMax || ncBelowMin) && macdCrossAbove)
					EnterLong(Quantity, "Long");

				if (macdCrossBelow && ncInMiddle)
					ExitLong(Convert.ToInt32(Quantity), "ExitLong", "Long");
			}

			// Short logic
			if (Direction != TradeDir.Long)
			{
				if ((ncAboveMax || ncBelowMin) && macdCrossBelow)
					EnterShort(Quantity, "Short");

				if (macdCrossAbove && ncInMiddle)
					ExitShort(Convert.ToInt32(Quantity), "ExitShort", "Short");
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
		[Display(Name = "FoscChangeLookback", Order = 4, GroupName = "0. Optimized version")]
		public int FoscChangeLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="FOSCPeriod", Order=1, GroupName="Parameters")]
		public int FOSCPeriod { get; set; }

		[NinjaScriptProperty] [Range(-10, double.MaxValue)]
		[Display(Name="NetChangemax", Order=2, GroupName="Parameters")]
		public double NetChangemax { get; set; }

		[NinjaScriptProperty] [Range(-10, double.MaxValue)]
		[Display(Name="Netchangemin", Order=3, GroupName="Parameters")]
		public double Netchangemin { get; set; }

		[NinjaScriptProperty] [Range(0, double.MaxValue)]
		[Display(Name="SL", Order=4, GroupName="Parameters")]
		public double SL { get; set; }

		[NinjaScriptProperty] [Range(0, double.MaxValue)]
		[Display(Name="TP", Order=5, GroupName="Parameters")]
		public double TP { get; set; }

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
