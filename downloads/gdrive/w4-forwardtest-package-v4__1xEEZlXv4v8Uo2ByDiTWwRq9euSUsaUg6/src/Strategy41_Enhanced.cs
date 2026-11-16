#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy41  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (MACD(12,26,9): Set1 SHORT when MACD.Avg<MACDMinimum & CrossAbove(MACD.Default,
// MACD.Avg) & day!=Friday; Set2 exit short on CrossBelow(MACD.Default,ShortMACDexit); Set3 LONG when
// MACD.Avg>MACDMaximum & CrossBelow(MACD.Default,MACD.Avg) & day!=Friday; Set4 exit long on
// CrossAbove(MACD.Default,LongMACDexit); Ticks SL 25 / TP 100000=unlimited). Three wrappers, DEFAULTED
// ON: 1) TIME GATE  2) SIZE  3) DIRECTION.  (Base's Friday exclusion + tick fill-resolution preserved.)
//
//   ROSTER STATS : n=24, winN=5, window PF 10.72, PF-2d 10.72, window net +$6,075.
//   WINDOW       : 17:15-18:30 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : ES            DATA SERIES: 22-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy41_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 41 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy41_Enhanced";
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

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 171500;	// 17:15 CT
				EndTime				= 183000;	// 18:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Close, 12, 26, 9);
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
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (exit short)
			if (CrossBelow(MACD1.Default, ShortMACDexit, 1))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (long entry)
			if ((MACD1.Avg[0] > MACDMaximum)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (Times[0][0].DayOfWeek != DayOfWeek.Friday)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 4 (exit long)
			if (CrossAbove(MACD1.Default, LongMACDexit, 1))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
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
