// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 10-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 10-minute bars, and set MACDMaximum = 12, MACDMinimum = -18, LongMACDexit = 2, ShortMACDexit = 2.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy39_Enhanced (Strategy 39; not the author's settings).
// Reference file: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy39_Enhanced.cs
// Archived source: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs
// Each new setting defaults to the literal it replaces.
// MacdFastPeriod = 12, fast EMA length in MACD(Close, 12, 26, 9).
// MacdSlowPeriod = 26, slow EMA length in MACD(Close, 12, 26, 9).
// MacdSmoothPeriod = 9, signal smoothing length in MACD(Close, 12, 26, 9).
// ShortEntryCrossLookback = 1, lookback in CrossAbove(MACD1.Default, MACD1.Avg, 1).
// ShortExitCrossLookback = 1, lookback in CrossBelow(MACD1.Default, ShortMACDexit, 1).
// LongEntryCrossLookback = 1, lookback in CrossBelow(MACD1.Default, MACD1.Avg, 1).
// LongExitCrossLookback = 1, lookback in CrossAbove(MACD1.Default, LongMACDexit, 1).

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
	public class Strategy39_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy39_Enhanced (Strategy 39; not the author's settings).";
				Name										= "Strategy39_EnhancedOptimized";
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
				LongMACDexit								= 0;
				ShortMACDexit								= 0;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) — no time gate (all-session) ----
				Quantity	= 1;
				Direction	= TradeDir.Both;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				ShortEntryCrossLookback = 1;
				ShortExitCrossLookback = 1;
				LongEntryCrossLookback = 1;
				LongExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 10-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MACDMaximum = 60; MACDMinimum = -90; LongMACDexit = 10; ShortMACDexit = 10;
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);

				if (Instrument != null && Instrument.MasterInstrument.Name != "ES")
					Print($"[{Name}] WARNING: intended instrument is ES but applied to {Instrument.MasterInstrument.Name}.");
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0)
				return;

			if (CurrentBars[0] < 1)
				return;

			// ---- Base Strategy39 logic (unchanged), entries direction-gated ----
			// Set 1 (short entry)
			if ((MACD1.Avg[0] < MACDMinimum)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, ShortEntryCrossLookback))
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (exit short)
			if (CrossBelow(MACD1.Default, ShortMACDexit, ShortExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (long entry)
			if ((MACD1.Avg[0] > MACDMaximum)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, LongEntryCrossLookback))
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 4 (exit long)
			if (CrossAbove(MACD1.Default, LongMACDexit, LongExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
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
		[Display(Name = "MacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortEntryCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int ShortEntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortExitCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int ShortExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongEntryCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int LongEntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongExitCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int LongExitCrossLookback { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="MACDMaximum", Order=1, GroupName="Parameters")]
		public int MACDMaximum { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDMinimum", Order=2, GroupName="Parameters")]
		public int MACDMinimum { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="LongMACDexit", Order=3, GroupName="Parameters")]
		public int LongMACDexit { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="ShortMACDexit", Order=4, GroupName="Parameters")]
		public int ShortMACDexit { get; set; }

		// ---- Enhanced ----
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size)", Order=10, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=11, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }
		#endregion
	}
}
