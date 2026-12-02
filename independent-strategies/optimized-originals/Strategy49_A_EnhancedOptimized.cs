// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 41-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 41-minute bars, and set SL = 37.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy49_A_Enhanced (Strategy 49; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy49_A_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy49_A_Enhanced.cs
// New settings and the literals they replace:
//   CloseExtremePeriod = 14 (lookback of MIN(Close) and MAX(Close))
//   VwmaPeriod = 14 (volume-weighted moving average period)
//   SmaPeriod = 360 (simple moving average period)
//   SmaSlopeBars = 1 (prior SMA index on both entries and minimum current bar index)
//   MacdFastPeriod = 12 (fast MACD period)
//   MacdSlowPeriod = 26 (slow MACD period)
//   MacdSmoothPeriod = 9 (MACD average smoothing period)
//   MacdCrossLookback = 1 (lookback for both MACD exit crosses)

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
	public class Strategy49_A_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MIN MIN1;
		private VWMA VWMA1;
		private SMA SMA1;
		private MACD MACD1;
		private MAX MAX1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy49_A_Enhanced (Strategy 49; not the author's settings).";
				Name										= "Strategy49_A_EnhancedOptimized";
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
				SL											= 50;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 91500;	// 09:15 CT
				EndTime				= 94500;	// 09:45 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				CloseExtremePeriod = 14;
				VwmaPeriod = 14;
				SmaPeriod = 360;
				SmaSlopeBars = 1;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				MacdCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 41-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdCrossLookback = 3; SL = 182; FlattenAtWindowEnd = false;
			}
			else if (State == State.DataLoaded)
			{
				MIN1	= MIN(Close, CloseExtremePeriod);
				VWMA1	= VWMA(Close, VwmaPeriod);
				SMA1	= SMA(Close, SmaPeriod);
				MACD1	= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				MAX1	= MAX(Close, CloseExtremePeriod);
				MIN1.Plots[0].Brush = Brushes.DarkCyan;
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				MAX1.Plots[0].Brush = Brushes.Yellow;
				SMA1.Plots[0].Brush = Brushes.Goldenrod;
				AddChartIndicator(MIN1);
				AddChartIndicator(VWMA1);
				AddChartIndicator(MAX1);
				AddChartIndicator(SMA1);
				SetStopLoss("", CalculationMode.Ticks, SL, false);

				if (Instrument != null && Instrument.MasterInstrument.Name != "ZB")
					Print($"[{Name}] WARNING: intended instrument is ZB but applied to {Instrument.MasterInstrument.Name}.");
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

			if (CurrentBars[0] < SmaSlopeBars)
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

			// ---- Base Strategy49 logic (unchanged), entries direction-gated ----
			// Set 1 (long)
			if ((Low[0] < MIN1[0])
				 && (IsRising(VWMA1) == true)
				 && (SMA1[SmaSlopeBars] < SMA1[0])
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (exit long)
			if (CrossBelow(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (short)
			if ((High[0] > MAX1[0])
				 && (IsRising(VWMA1) == false)
				 && (SMA1[SmaSlopeBars] > SMA1[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 4 (exit short)
			if (CrossAbove(MACD1.Default, MACD1.Avg, MacdCrossLookback))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CloseExtremePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int CloseExtremePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VwmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int VwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SmaPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int SmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "SmaSlopeBars", Order = 4, GroupName = "0. Optimized version")]
		public int SmaSlopeBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int MacdCrossLookback { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL { get; set; }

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
