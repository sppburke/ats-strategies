// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 44-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 44-minute bars, and set SL = 42, TP = 105.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy54_Enhanced (Strategy 54; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy54_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs
// Price ROC: PriceRocPeriod = 14.
// MACD of price ROC: PriceMacdFastPeriod = 12, PriceMacdSlowPeriod = 26, PriceMacdSignalPeriod = 9.
// Volume ROC: VolumeRocPeriod = 14.
// MACD of volume ROC: VolumeMacdFastPeriod = 12, VolumeMacdSlowPeriod = 26, VolumeMacdSignalPeriod = 9.
// PriceCrossLookback = 1 in the four price-MACD crossover tests.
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
	public class Strategy54_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private OBV OBV1;
		private ROC ROC1;
		private MACD MACD1;
		private VOL VOL1;
		private ROC ROC2;
		private MACD MACD2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy54_Enhanced (Strategy 54; not the author's settings).";
				Name										= "Strategy54_EnhancedOptimized";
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
				SL											= 100;
				TP											= 300;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 130000;	// 13:00 CT
				EndTime				= 154500;	// 15:45 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				PriceRocPeriod = 14;
				PriceMacdFastPeriod = 12;
				PriceMacdSlowPeriod = 26;
				PriceMacdSignalPeriod = 9;
				VolumeRocPeriod = 14;
				VolumeMacdFastPeriod = 12;
				VolumeMacdSlowPeriod = 26;
				VolumeMacdSignalPeriod = 9;
				PriceCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 44-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				PriceRocPeriod = 30; SL = 210; TP = 525; StartTime = 100000; EndTime = 134500;
			}
			else if (State == State.DataLoaded)
			{
				OBV1	= OBV(Close);
				ROC1	= ROC(Close, PriceRocPeriod);
				MACD1	= MACD(ROC1, PriceMacdFastPeriod, PriceMacdSlowPeriod, PriceMacdSignalPeriod);
				VOL1	= VOL(Close);
				ROC2	= ROC(VOL1, VolumeRocPeriod);
				MACD2	= MACD(ROC2, VolumeMacdFastPeriod, VolumeMacdSlowPeriod, VolumeMacdSignalPeriod);
				OBV1.Plots[0].Brush = Brushes.Goldenrod;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				MACD2.Plots[0].Brush = Brushes.DarkCyan;
				MACD2.Plots[1].Brush = Brushes.Crimson;
				MACD2.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(OBV1);
				AddChartIndicator(MACD1);
				AddChartIndicator(MACD2);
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

			// ---- Base Strategy54 logic (unchanged), entries direction-gated ----
			// Set 1 (long entry)
			if ((IsRising(OBV1) == true)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, PriceCrossLookback))
				 && (MACD2.Default[0] > MACD2.Avg[0])
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (exit long)
			if ((CrossBelow(MACD1.Default, MACD1.Avg, PriceCrossLookback))
				 && (IsRising(OBV1) == false))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (short entry)
			if ((IsRising(OBV1) == false)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, PriceCrossLookback))
				 && (MACD2.Default[0] < MACD2.Avg[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 4 (exit short)
			if ((CrossAbove(MACD1.Default, MACD1.Avg, PriceCrossLookback))
				 && (IsRising(OBV1) == true))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceRocPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PriceRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int PriceMacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PriceMacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceMacdSignalPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PriceMacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeRocPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int VolumeRocPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdFastPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int VolumeMacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdSlowPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int VolumeMacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "VolumeMacdSignalPeriod", Order = 8, GroupName = "0. Optimized version")]
		public int VolumeMacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int PriceCrossLookback { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP { get; set; }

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
