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
// ENHANCED build of Strategy49  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (MIN(14)/MAX(14)/VWMA(14)/SMA(360)/MACD(12,26,9): Set1 long = Low<MIN & VWMA
// rising & SMA rising; Set2 exit-long = CrossBelow(MACD); Set3 short = High>MAX & VWMA falling & SMA
// falling; Set4 exit-short = CrossAbove(MACD); Ticks SL=50). Three wrappers, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE   3) DIRECTION.
//
//   >>> POINT WINDOW: roster window was a degenerate 09:30-09:30; bracketed to 09:15-09:45 CT so the
//       gate has width and reliably includes the 90-min bar-close cluster near 09:30.
//
//   ROSTER STATS : n=38, winN=8, window PF 7.33, PF-2d 99.0, window net +$1,781.
//   WINDOW       : 09:15-09:45 CT (native Central clock; bracketed point window).
//   INSTRUMENT   : ZB            DATA SERIES: 90-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy49_A_Enhanced : Strategy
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
				Description = "Strategy 49 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy49_A_Enhanced";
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
			}
			else if (State == State.DataLoaded)
			{
				MIN1	= MIN(Close, 14);
				VWMA1	= VWMA(Close, 14);
				SMA1	= SMA(Close, 360);
				MACD1	= MACD(Close, 12, 26, 9);
				MAX1	= MAX(Close, 14);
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

			// ---- Base Strategy49 logic (unchanged), entries direction-gated ----
			// Set 1 (long)
			if ((Low[0] < MIN1[0])
				 && (IsRising(VWMA1) == true)
				 && (SMA1[1] < SMA1[0])
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (exit long)
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (short)
			if ((High[0] > MAX1[0])
				 && (IsRising(VWMA1) == false)
				 && (SMA1[1] > SMA1[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 4 (exit short)
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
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
