// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 16-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 16-minute bars, and set SL = 112.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy47_C_Enhanced (Strategy 47; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy47_C_Enhanced.cs
// Archived source: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs
// New settings and the author's literals they replace:
//   TrendVwmaPeriod (the author's literal: 180): slow volume-weighted average in the trend stack.
//   TrendEmaPeriod (the author's literal: 180): middle exponential average in the trend stack.
//   SlowEmaPeriod (the author's literal: 360): longest exponential average in the trend stack.
//   FastVwmaPeriod (the author's literal: 14): volume-weighted average for the pullback close.
//   SmaPeriod (the author's literal: 90): both instances of the same simple moving average.
//   AlignmentVwmaPeriod (the author's literal: 90): volume-weighted average compared with the SMA on long entries.
//   NearAlignmentBarsAgo (the author's literal: 2): nearer observation of the trend stack.
//   FarAlignmentBarsAgo (the author's literal: 5): older observation of the trend stack and its matching history guard.
//   PullbackCloseBarsAgo (the author's literal: 1): pullback close in both directions.
//   PriorExtremeBarsAgo (the author's literal: 2): historical high or low tested against the trend VWMA.
//   ExtremeVwmaBarsAgo (the author's literal: 1): trend VWMA tested against that historical high or low.
//   EmaSlopeBarsAgo (the author's literal: 1): earlier trend EMA in the long-side slope test.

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
	public class Strategy47_C_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private VWMA VWMA1, VWMA2, VWMA3;
		private EMA EMA1, EMA2;
		private SMA SMA1, SMA2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy47_C_Enhanced (Strategy 47; not the author's settings).";
				Name										= "Strategy47_C_EnhancedOptimized";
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
				SL											= 400;	// base default (Tactical, all-session)
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (TACTICAL: all-session, no time gate) ----
				Quantity			= 1;
				Direction			= TradeDir.Both;

				TrendVwmaPeriod = 180;
				TrendEmaPeriod = 180;
				SlowEmaPeriod = 360;
				FastVwmaPeriod = 14;
				SmaPeriod = 90;
				AlignmentVwmaPeriod = 90;
				NearAlignmentBarsAgo = 2;
				FarAlignmentBarsAgo = 5;
				PullbackCloseBarsAgo = 1;
				PriorExtremeBarsAgo = 2;
				ExtremeVwmaBarsAgo = 1;
				EmaSlopeBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 16-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				TrendVwmaPeriod = 108; FastVwmaPeriod = 6; SL = 560;
			}
			else if (State == State.DataLoaded)
			{
				VWMA1	= VWMA(Close, TrendVwmaPeriod);
				EMA1	= EMA(Close, TrendEmaPeriod);
				EMA2	= EMA(Close, SlowEmaPeriod);
				VWMA2	= VWMA(Close, FastVwmaPeriod);
				SMA1	= SMA(Close, SmaPeriod);
				SMA2	= SMA(Close, SmaPeriod);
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

				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
			}
		}


		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0)
				return;

			if (CurrentBars[0] < FarAlignmentBarsAgo)
				return;


			// ---- Base Strategy47 logic (unchanged), entries direction-gated ----
			// Set 1 (short entry)
			if ((VWMA1[NearAlignmentBarsAgo] < EMA1[NearAlignmentBarsAgo])
				 && (EMA1[NearAlignmentBarsAgo] < EMA2[NearAlignmentBarsAgo])
				 && (High[0] > VWMA1[0])
				 && (Close[PullbackCloseBarsAgo] < VWMA1[0])
				 && (VWMA1[FarAlignmentBarsAgo] < EMA1[FarAlignmentBarsAgo])
				 && (EMA1[FarAlignmentBarsAgo] < EMA2[FarAlignmentBarsAgo])
				 && (Close[PullbackCloseBarsAgo] < Close[0])
				 && (Close[PullbackCloseBarsAgo] < VWMA2[0])
				 && (High[PriorExtremeBarsAgo] < VWMA1[ExtremeVwmaBarsAgo])
				 && (Close[PullbackCloseBarsAgo] < SMA1[0])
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
			if ((VWMA1[NearAlignmentBarsAgo] > EMA1[NearAlignmentBarsAgo])
				 && (EMA1[NearAlignmentBarsAgo] > EMA2[NearAlignmentBarsAgo])
				 && (Low[0] < VWMA1[0])
				 && (Close[PullbackCloseBarsAgo] > VWMA1[0])
				 && (VWMA1[FarAlignmentBarsAgo] > EMA1[FarAlignmentBarsAgo])
				 && (EMA1[FarAlignmentBarsAgo] > EMA2[FarAlignmentBarsAgo])
				 && (Close[PullbackCloseBarsAgo] > Close[0])
				 && (Close[PullbackCloseBarsAgo] > VWMA2[0])
				 && (Low[PriorExtremeBarsAgo] > VWMA1[ExtremeVwmaBarsAgo])
				 && (Close[PullbackCloseBarsAgo] > SMA1[0])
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
		[Display(Name = "SmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int SmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AlignmentVwmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int AlignmentVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "NearAlignmentBarsAgo", Order = 7, GroupName = "0. Optimized version")]
		public int NearAlignmentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(4, 255)]
		[Display(Name = "FarAlignmentBarsAgo", Order = 8, GroupName = "0. Optimized version")]
		public int FarAlignmentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PullbackCloseBarsAgo", Order = 9, GroupName = "0. Optimized version")]
		public int PullbackCloseBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "PriorExtremeBarsAgo", Order = 10, GroupName = "0. Optimized version")]
		public int PriorExtremeBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "ExtremeVwmaBarsAgo", Order = 11, GroupName = "0. Optimized version")]
		public int ExtremeVwmaBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 3)]
		[Display(Name = "EmaSlopeBarsAgo", Order = 12, GroupName = "0. Optimized version")]
		public int EmaSlopeBarsAgo { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL { get; set; }

		// ---- Enhanced ----
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size)", Order=1, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=2, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }
		#endregion
	}
}
