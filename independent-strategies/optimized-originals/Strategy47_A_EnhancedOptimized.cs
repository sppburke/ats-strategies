// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-11-30; none of the candidates compared on the four markets beat them) ----
// NQ and MNQ: 3-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 3-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy47_A_Enhanced (Strategy 47; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy47_A_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs
// TrendVwmaPeriod replaces 180 in the VWMA1 period.
// TrendEmaPeriod replaces 180 in the EMA1 period.
// SlowEmaPeriod replaces 360 in the EMA2 period.
// FastVwmaPeriod replaces 14 in the VWMA2 period.
// PriceFilterSmaPeriod replaces 90 in the SMA1 period.
// AlignmentSmaPeriod replaces 90 in the SMA2 period.
// AlignmentVwmaPeriod replaces 90 in the VWMA3 period.
// RecentAlignmentBarsAgo replaces 2 in the recent VWMA/EMA alignment.
// OlderAlignmentBarsAgo replaces 5 in the older VWMA/EMA alignment and its bar-count guard.
// PriorCloseBarsAgo replaces 1 in the prior close in the pullback checks.
// PullbackExtremeBarsAgo replaces 2 in the prior high/low in the pullback checks.
// PullbackVwmaBarsAgo replaces 1 in the VWMA compared with that prior extreme.
// EmaSlopeBarsAgo replaces 1 in the earlier EMA in the long slope check.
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
	public class Strategy47_A_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private VWMA VWMA1, VWMA2, VWMA3;
		private EMA EMA1, EMA2;
		private SMA SMA1, SMA2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy47_A_Enhanced (Strategy 47; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).";
				Name										= "Strategy47_A_EnhancedOptimized";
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
				SL											= 100;	// deployed (base code default was 400)
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 50000;	// 05:00 CT
				EndTime				= 64500;	// 06:45 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				TrendVwmaPeriod = 180;
				TrendEmaPeriod = 180;
				SlowEmaPeriod = 360;
				FastVwmaPeriod = 14;
				PriceFilterSmaPeriod = 90;
				AlignmentSmaPeriod = 90;
				AlignmentVwmaPeriod = 90;
				RecentAlignmentBarsAgo = 2;
				OlderAlignmentBarsAgo = 5;
				PriorCloseBarsAgo = 1;
				PullbackExtremeBarsAgo = 2;
				PullbackVwmaBarsAgo = 1;
				EmaSlopeBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (2026-11-30: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
			}
			else if (State == State.DataLoaded)
			{
				VWMA1	= VWMA(Close, TrendVwmaPeriod);
				EMA1	= EMA(Close, TrendEmaPeriod);
				EMA2	= EMA(Close, SlowEmaPeriod);
				VWMA2	= VWMA(Close, FastVwmaPeriod);
				SMA1	= SMA(Close, PriceFilterSmaPeriod);
				SMA2	= SMA(Close, AlignmentSmaPeriod);
				VWMA3	= VWMA(Close, AlignmentVwmaPeriod);
				VWMA1.Plots[0].Brush = Brushes.DodgerBlue;
				EMA1.Plots[0].Brush = Brushes.Goldenrod;
				EMA2.Plots[0].Brush = Brushes.Goldenrod;
				SMA1.Plots[0].Brush = Brushes.Crimson;
				SMA2.Plots[0].Brush = Brushes.Goldenrod;
				VWMA3.Plots[0].Brush = Brushes.DodgerBlue;
				AddChartIndicator(VWMA1);
				AddChartIndicator(EMA1);
				AddChartIndicator(EMA2);
				AddChartIndicator(SMA1);
				AddChartIndicator(SMA2);
				AddChartIndicator(VWMA3);
				SetStopLoss("", CalculationMode.Ticks, SL, false);

				if (Instrument != null && Instrument.MasterInstrument.Name != "CL")
					Print($"[{Name}] WARNING: intended instrument is CL but applied to {Instrument.MasterInstrument.Name}.");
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

			if (CurrentBars[0] < OlderAlignmentBarsAgo)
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

			// ---- Base Strategy47 logic (unchanged), entries direction-gated ----
			// Set 1 (short entry)
			if ((VWMA1[RecentAlignmentBarsAgo] < EMA1[RecentAlignmentBarsAgo])
				 && (EMA1[RecentAlignmentBarsAgo] < EMA2[RecentAlignmentBarsAgo])
				 && (High[0] > VWMA1[0])
				 && (Close[PriorCloseBarsAgo] < VWMA1[0])
				 && (VWMA1[OlderAlignmentBarsAgo] < EMA1[OlderAlignmentBarsAgo])
				 && (EMA1[OlderAlignmentBarsAgo] < EMA2[OlderAlignmentBarsAgo])
				 && (Close[PriorCloseBarsAgo] < Close[0])
				 && (Close[PriorCloseBarsAgo] < VWMA2[0])
				 && (High[PullbackExtremeBarsAgo] < VWMA1[PullbackVwmaBarsAgo])
				 && (Close[PriorCloseBarsAgo] < SMA1[0])
				 && (SMA2[0] < VWMA1[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (exit short at profit)
			if (Close[0] < Position.AveragePrice)
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (long entry)
			if ((VWMA1[RecentAlignmentBarsAgo] > EMA1[RecentAlignmentBarsAgo])
				 && (EMA1[RecentAlignmentBarsAgo] > EMA2[RecentAlignmentBarsAgo])
				 && (Low[0] < VWMA1[0])
				 && (Close[PriorCloseBarsAgo] > VWMA1[0])
				 && (VWMA1[OlderAlignmentBarsAgo] > EMA1[OlderAlignmentBarsAgo])
				 && (EMA1[OlderAlignmentBarsAgo] > EMA2[OlderAlignmentBarsAgo])
				 && (Close[PriorCloseBarsAgo] > Close[0])
				 && (Close[PriorCloseBarsAgo] > VWMA2[0])
				 && (Low[PullbackExtremeBarsAgo] > VWMA1[PullbackVwmaBarsAgo])
				 && (Close[PriorCloseBarsAgo] > SMA1[0])
				 && (SMA2[0] > VWMA3[0])
				 && (EMA1[EmaSlopeBarsAgo] < EMA1[0])
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 4 (exit long at profit)
			if (Close[0] > Position.AveragePrice)
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TrendVwmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int TrendVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TrendEmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int TrendEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SlowEmaPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int SlowEmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FastVwmaPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int FastVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceFilterSmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int PriceFilterSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AlignmentSmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int AlignmentSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AlignmentVwmaPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int AlignmentVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "RecentAlignmentBarsAgo", Order = 8, GroupName = "0. Optimized version")]
		public int RecentAlignmentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(4, 255)]
		[Display(Name = "OlderAlignmentBarsAgo", Order = 9, GroupName = "0. Optimized version")]
		public int OlderAlignmentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PriorCloseBarsAgo", Order = 10, GroupName = "0. Optimized version")]
		public int PriorCloseBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PullbackExtremeBarsAgo", Order = 11, GroupName = "0. Optimized version")]
		public int PullbackExtremeBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PullbackVwmaBarsAgo", Order = 12, GroupName = "0. Optimized version")]
		public int PullbackVwmaBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "EmaSlopeBarsAgo", Order = 13, GroupName = "0. Optimized version")]
		public int EmaSlopeBarsAgo { get; set; }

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
