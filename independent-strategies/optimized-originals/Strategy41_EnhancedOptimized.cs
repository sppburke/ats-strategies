// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 10-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 10-minute bars, and set MACDMaximum = 3, MACDMinimum = -9, SL = 37, TP = 100000, LongMACDexit = 2.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy41_Enhanced (Strategy 41; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy41_Enhanced.cs
// Archived download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs
// MACDFastPeriod replaces 12, MACDSlowPeriod replaces 26 and MACDSmoothPeriod replaces 9 in MACD(Close, 12, 26, 9).
// EntryCrossLookback replaces 1 in both entry crosses against MACD.Avg.
// ExitCrossLookback replaces 1 in both exit crosses against the fixed MACD levels.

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
	public class Strategy41_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy41_Enhanced (Strategy 41; not the author's settings).";
				Name										= "Strategy41_EnhancedOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= false;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Tick;
				OrderFillResolutionValue					= 1;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				IsInstantiatedOnEachOptimizationIteration	= true;
				MACDMaximum									= 12;
				MACDMinimum									= -18;
				SL											= 25;
				TP											= 100000;
				LongMACDexit								= 2;
				ShortMACDexit								= -2;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				MACDFastPeriod = 12;
				MACDSlowPeriod = 26;
				MACDSmoothPeriod = 9;
				EntryCrossLookback = 1;
				ExitCrossLookback = 1;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 171500;	// 17:15 CT
				EndTime				= 183000;	// 18:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 10-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MACDMaximum = 15; MACDMinimum = -45; SL = 187; TP = 500000; LongMACDexit = 10; ShortMACDexit = 0; StartTime = 164500;
				EndTime = 180000;
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Close, MACDFastPeriod, MACDSlowPeriod, MACDSmoothPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
				SetProfitTarget("", CalculationMode.Ticks, TP);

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

			// ---- Base Strategy41 logic (unchanged), entries direction-gated ----
			// Set 1 (short entry)
			if ((MACD1.Avg[0] < MACDMinimum)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (exit short)
			if (CrossBelow(MACD1.Default, ShortMACDexit, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (long entry)
			if ((MACD1.Avg[0] > MACDMaximum)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, EntryCrossLookback))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 4 (exit long)
			if (CrossAbove(MACD1.Default, LongMACDexit, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MACDFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MACDFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MACDSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MACDSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MACDSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MACDSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="MACDMaximum", Order=1, GroupName="Parameters")]
		public int MACDMaximum { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDMinimum", Order=2, GroupName="Parameters")]
		public int MACDMinimum { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="TP", Description="unlimited", Order=4, GroupName="Parameters")]
		public int TP { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="LongMACDexit", Order=5, GroupName="Parameters")]
		public int LongMACDexit { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="ShortMACDexit", Order=6, GroupName="Parameters")]
		public int ShortMACDexit { get; set; }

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
