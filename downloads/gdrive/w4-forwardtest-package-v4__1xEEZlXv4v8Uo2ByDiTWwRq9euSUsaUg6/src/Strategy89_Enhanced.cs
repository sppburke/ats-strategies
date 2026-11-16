#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy89  (Q3/Q4 forward-test roster: "(account)", Satellite; DB/ET)
//
// Base logic UNCHANGED (tick-scalp FADE: EMA(21) trend on the added 100-tick series (BarsArray[1]),
// ATR(14) on primary; on the primary series, uptrend & Low>EMA -> SHORT limit @ bid-2t, downtrend &
// High<EMA -> LONG limit @ ask+2t; ATR-based TP=2xATR / SL=1xATR). NOTE: the base's exit block signal
// names + 0-qty are REPRODUCED VERBATIM (they read crossed vs entries in the base — not "fixed" here).
// OnEachTick; adds Tick(100) + Minute(5) series. Three wrappers added, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE (Quantity, on entries)   3) DIRECTION.
//
//   ROSTER STATS : n=1090, winN=184, window PF 1.47, PF-2d 1.49, window net +$40,670.
//   WINDOW       : native 18:00-22:45 ET (local/Eastern machine) == 17:00-21:45 CT.
//   INSTRUMENT   : GC            DATA SERIES: 1000-Tick (primary) + Tick(100) + 5-Min (added)
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy89_Enhanced : Strategy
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
				Description = "Strategy 89 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy89_Enhanced";
				Calculate									= Calculate.OnEachTick;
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
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Tick, tickChartInterval);
				AddDataSeries(Data.BarsPeriodType.Minute, 5);
			}
			else if (State == State.DataLoaded)
			{
				emaTrend		= EMA(BarsArray[1], emaPeriod);
				atrVolatility	= ATR(BarsArray[0], 14);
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
			if (CurrentBars[0] < 20 || CurrentBars[1] < emaPeriod) return;

			bool isUptrend   = Close[0] > emaTrend[0];
			bool isDowntrend = Close[0] < emaTrend[0];
			double stopLoss   = atrVolatility[0] * atrMultiplier;
			double takeProfit = atrVolatility[0] * (atrMultiplier * 2);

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
						EnterShortLimit(Quantity, GetCurrentBid() - 2 * TickSize, "ShortEntry");
					else if (isDowntrend && High[0] < emaTrend[0] && Direction != TradeDir.Short)   // fade: downtrend -> LONG
						EnterLongLimit(Quantity, GetCurrentAsk() + 2 * TickSize, "LongEntry");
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
		#endregion
	}
}
