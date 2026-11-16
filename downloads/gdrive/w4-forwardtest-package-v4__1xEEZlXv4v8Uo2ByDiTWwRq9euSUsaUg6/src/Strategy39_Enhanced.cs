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
// ENHANCED (TACTICAL / ALL-SESSION) build of Strategy39  (roster: "(account)", Tactical)
//
// Base logic UNCHANGED (MACD threshold reversal: Set1 short = MACD.Avg<MACDMinimum & CrossAbove(MACD);
// Set2 exit-short = CrossBelow(MACD.Default, ShortMACDexit); Set3 long = MACD.Avg>MACDMaximum &
// CrossBelow(MACD); Set4 exit-long = CrossAbove(MACD.Default, LongMACDexit)). Bidirectional.
// TACTICAL tier trades ALL-SESSION — NO added time gate. Wrappers: SIZE (Quantity) + DIRECTION (Both).
//
//   ROSTER STATS : n=17, all-session PF 5.17, net +$25,675 (all-session, not window-gated).
//   INSTRUMENT   : ES            DATA SERIES: 20-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy39_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 39 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy39_Enhanced";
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
			}
			else if (State == State.DataLoaded)
			{
				MACD1 = MACD(Close, 12, 26, 9);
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
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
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
