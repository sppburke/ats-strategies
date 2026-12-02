// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, and set AtrThresholdPoints = 4.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class AutoStrategy99_Enhanced (Strategy 99; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/AutoStrategy99_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs
// New settings and the literals they replace:
//   AtrPeriod = 14 (entry ATR and its chart indicator).
//   AtrThresholdPoints = 12.00000000004 (strict upper threshold in price points).
//   ParabolicStopFraction = 0.0025 (percentage-mode stop, expressed as a fraction).

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class AutoStrategy99_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		protected override void OnStateChange()
		{
			base.OnStateChange();

			if (State == State.SetDefaults)
			{
				IncludeTradeHistoryInBacktest             = false;
				IsInstantiatedOnEachOptimizationIteration = true;
				MaximumBarsLookBack                       = MaximumBarsLookBack.TwoHundredFiftySix;
				Name                                      = "AutoStrategy99_EnhancedOptimized";
				Description = "OPTIMIZED version of the author's open-source ATS class AutoStrategy99_Enhanced (Strategy 99; not the author's settings).";
				SupportsOptimizationGraph                 = false;
				DisconnectDelaySeconds                    = 8000;
				ConnectionLossHandling                    = ConnectionLossHandling.Recalculate;
				StartBehavior                             = StartBehavior.WaitUntilFlatSynchronizeAccount;
				RealtimeErrorHandling                     = RealtimeErrorHandling.IgnoreAllErrors;

				AtrPeriod = 14;
				AtrThresholdPoints = 12.00000000004;
				ParabolicStopFraction = 0.0025;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 113000;	// 11:30 CT
				EndTime				= 150000;	// 15:00 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Long;	// base is long-only
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 30-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				AtrPeriod = 25; AtrThresholdPoints = 20.0000000001; ParabolicStopFraction = 0.0015; StartTime = 123000;
				EndTime = 170000; FlattenAtWindowEnd = false;
			}
			else if (State == State.Configure)
			{
				SetParabolicStop(CalculationMode.Percent, ParabolicStopFraction);
			}
			else if (State == State.DataLoaded)
			{
				AddChartIndicator(ATR(AtrPeriod));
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
			base.OnBarUpdate();

			if (CurrentBars[0] < BarsRequiredToTrade)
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

			// ---- Base AutoStrategy99 logic (unchanged), direction-gated ----
			if (ATR(AtrPeriod)[0].ApproxCompare(AtrThresholdPoints) < 0
				&& (Times[0][0].DayOfWeek == DayOfWeek.Monday || Times[0][0].DayOfWeek == DayOfWeek.Tuesday || Times[0][0].DayOfWeek == DayOfWeek.Thursday || Times[0][0].DayOfWeek == DayOfWeek.Friday || Times[0][0].DayOfWeek == DayOfWeek.Saturday)
				&& Direction != TradeDir.Short)
				EnterLong(Quantity, "");
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int AtrPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "AtrThresholdPoints", Order = 2, GroupName = "0. Optimized version")]
		public double AtrThresholdPoints { get; set; }

		[NinjaScriptProperty]
		[Range(0.0000001, 1.0)]
		[Display(Name = "ParabolicStopFraction", Order = 3, GroupName = "0. Optimized version")]
		public double ParabolicStopFraction { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Enable Time Filter", Order=0, GroupName="Enhanced")]
		public bool EnableTimeFilter { get; set; }

		[NinjaScriptProperty] [Range(0, 235959)]
		[Display(Name="Start Time (HHMMSS, CT)", Order=1, GroupName="Enhanced")]
		public int StartTime { get; set; }

		[NinjaScriptProperty] [Range(0, 235959)]
		[Display(Name="End Time (HHMMSS, CT)", Order=2, GroupName="Enhanced")]
		public int EndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Flatten At Window End", Order=3, GroupName="Enhanced")]
		public bool FlattenAtWindowEnd { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size)", Order=4, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=5, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }
		#endregion
	}
}
