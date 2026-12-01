// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 27-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 27-minute bars, and set EntryOffsetTicks = 1.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy89_Enhanced (Strategy 89; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy89_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs
// New settings and the author's literals they replace:
//   AtrPeriod replaces the primary ATR period 14.
//   TargetToStopRatio replaces the reward multiple 2 in the ATR target.
//   EntryOffsetTicks replaces both 2-tick bid/ask entry offsets.
//   PrimaryWarmupBars replaces the primary CurrentBars threshold 20.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy89_EnhancedOptimizedEachTick), tuned on that shorter tick history (README.md lists them).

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
	public class Strategy89_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private double atrMultiplier = 1.0;
		private int emaPeriod = 21;
		private int tickChartInterval = 100;
		private EMA emaTrend;
		private ATR atrVolatility;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy89_Enhanced (Strategy 89; not the author's settings).";
				Name										= "Strategy89_EnhancedOptimized";
				Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnEachTick
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;
				StartBehavior								= StartBehavior.WaitUntilFlatSynchronizeAccount;
				RealtimeErrorHandling						= RealtimeErrorHandling.IgnoreAllErrors;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 170000;	// 17:00 CT (18:00 ET)
				EndTime				= 214500;	// 21:45 CT (22:45 ET)
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				AtrPeriod = 14;
				TargetToStopRatio = 2;
				EntryOffsetTicks = 2;
				PrimaryWarmupBars = 20;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 27-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StartTime = 180000; EndTime = 34500; EntryOffsetTicks = 4;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Tick, tickChartInterval);
				AddDataSeries(Data.BarsPeriodType.Minute, 5);
			}
			else if (State == State.DataLoaded)
			{
				emaTrend		= EMA(BarsArray[1], emaPeriod);
				atrVolatility	= ATR(BarsArray[0], AtrPeriod);
				if (Instrument != null && Instrument.MasterInstrument.Name != "GC")
					Print($"[{Name}] WARNING: intended instrument is GC but applied to {Instrument.MasterInstrument.Name}.");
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
			if (CurrentBars[0] < PrimaryWarmupBars || CurrentBars[1] < emaPeriod) return;

			bool isUptrend   = Close[0] > emaTrend[0];
			bool isDowntrend = Close[0] < emaTrend[0];
			double stopLoss   = atrVolatility[0] * atrMultiplier;
			double takeProfit = atrVolatility[0] * (atrMultiplier * TargetToStopRatio);

			// Entries only on the primary series, inside the window, direction-gated.
			if (BarsInProgress == 0)
			{
				if (!InSession())
				{
					if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
					{
						if (Position.MarketPosition == MarketPosition.Long) ExitLong();
						else                                                ExitShort();
					}
				}
				else
				{
					if (isUptrend && Low[0] > emaTrend[0] && Direction != TradeDir.Long)     // fade: uptrend -> SHORT (gate on the order side)
						EnterShortLimit(Quantity, GetCurrentBid() - EntryOffsetTicks * TickSize, "ShortEntry");
					else if (isDowntrend && High[0] < emaTrend[0] && Direction != TradeDir.Short)   // fade: downtrend -> LONG
						EnterLongLimit(Quantity, GetCurrentAsk() + EntryOffsetTicks * TickSize, "LongEntry");
				}
			}

			// Exit block — reproduced VERBATIM from base Strategy89 (signal names + 0-qty as-in-base).
			if (Position.MarketPosition == MarketPosition.Long)
			{
				ExitShortLimit(0, Position.AveragePrice + takeProfit, "TakeProfit", "ShortEntry");
				ExitShortStopMarket(0, Position.AveragePrice - stopLoss, "StopLoss", "ShortEntry");
			}
			else if (Position.MarketPosition == MarketPosition.Short)
			{
				ExitLongLimit(0, Position.AveragePrice - takeProfit, "TakeProfit", "LongEntry");
				ExitLongStopMarket(0, Position.AveragePrice + stopLoss, "StopLoss", "LongEntry");
			}
		}

		#region Properties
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

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int AtrPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "TargetToStopRatio", Order = 2, GroupName = "0. Optimized version")]
		public int TargetToStopRatio { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "EntryOffsetTicks", Order = 3, GroupName = "0. Optimized version")]
		public int EntryOffsetTicks { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "PrimaryWarmupBars", Order = 4, GroupName = "0. Optimized version")]
		public int PrimaryWarmupBars { get; set; }
		#endregion
	}
}
