// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 52-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 52-minute bars, and set SL = 25, TP = 8.
// On the micros the settings in account currency are one tenth: MNQ MaxPnl = 5000000, MaxlossPnl = -5000000; MES MaxPnl = 5000000, MaxlossPnl = -5000000 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy0_B_Enhanced (Strategy 0; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy0_B_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs
// MacdFastPeriod replaces 12, the fast MACD period.
// MacdSlowPeriod replaces 26, the slow MACD period.
// MacdSignalPeriod replaces 9, the MACD signal smoothing period.
// DiffLookbackBars replaces 1 in both Diff slope comparisons and their history guard.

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
	public class Strategy0_B_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;
		private bool Dailylimitreached = false;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy0_B_Enhanced (Strategy 0; not the author's settings).";
				Name										= "Strategy0_B_EnhancedOptimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Minute;
				OrderFillResolutionValue					= 1;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				IsInstantiatedOnEachOptimizationIteration	= true;
				MACDtop										= 1;
				MACDbottom									= -1;
				MaxPnl										= 50000000;    // W4 FIX 2026-07-13: recorded history ran uncapped; $50 CUMULATIVE latch would stop the strategy permanently
				MaxlossPnl									= -50000000;   // W4 FIX 2026-07-13: latch is cumulative and never resets
				SL											= 60;
				TP											= 20;
				MACDDifftop									= 1;
				MACDDiffbottom								= -1;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 233000;	// 23:30 CT
				EndTime				= 61500;	// 06:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				DiffLookbackBars = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 52-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 16; MacdSlowPeriod = 22; SL = 125; TP = 38; FlattenAtWindowEnd = false;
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

			if (CurrentBars[0] < DiffLookbackBars)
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

			// ---- Base Strategy0 logic (unchanged), entries direction-gated ----
			// Set 1 (short)
			if ((Dailylimitreached == false)
				 && (MACD1.Avg[0] >= MACDbottom)
				 && (MACD1.Avg[0] <= MACDtop)
				 && (MACD1.Diff[0] >= MACDDifftop)
				 && (MACD1.Diff[DiffLookbackBars] > MACD1.Diff[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (daily P&L kill switch — latches)
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit >= MaxPnl)
				 || (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= MaxlossPnl))
			{
				Dailylimitreached = true;
			}

			// Set 3 (long)
			if ((Dailylimitreached == false)
				 && (MACD1.Diff[0] <= MACDDiffbottom)
				 && (MACD1.Diff[DiffLookbackBars] < MACD1.Diff[0])
				 && (MACD1.Avg[0] >= MACDbottom)
				 && (MACD1.Avg[0] <= MACDtop)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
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
		[Range(1, 255)]
		[Display(Name = "DiffLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int DiffLookbackBars { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=1, GroupName="Parameters")]
		public int MACDtop { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=2, GroupName="Parameters")]
		public int MACDbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="MaxPnl", Order=3, GroupName="Parameters")]
		public int MaxPnl { get; set; }

		// W4 FIX 2026-07-16: floor widened; -50M default was below old -2000 floor and NT8 rejected it at load
		[NinjaScriptProperty]
		[Range(-2000000000, int.MaxValue)]
		[Display(Name = "MaxlossPnl", Order = 4, GroupName = "Parameters")]
		public int MaxlossPnl { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=5, GroupName="Parameters")]
		public int SL { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="TP", Order=6, GroupName="Parameters")]
		public int TP { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="MACDDifftop", Order=7, GroupName="Parameters")]
		public int MACDDifftop { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="MACDDiffbottom", Order=8, GroupName="Parameters")]
		public int MACDDiffbottom { get; set; }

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
