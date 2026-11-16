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
// ENHANCED build of Strategy54  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (OBV + MACD-of-ROC(price) [MACD1] + MACD-of-ROC(volume) [MACD2]:
// Set1 long = IsRising(OBV) & CrossAbove(MACD1) & MACD2.Default>MACD2.Avg; Set2 exit-long =
// CrossBelow(MACD1) & !IsRising(OBV); Set3 short = !IsRising(OBV) & CrossBelow(MACD1) &
// MACD2.Default<MACD2.Avg; Set4 exit-short = CrossAbove(MACD1) & IsRising(OBV); Ticks SL 100 / TP 300).
// Three wrappers, all DEFAULTED ON:  1) TIME GATE   2) SIZE   3) DIRECTION.
//
//   ROSTER STATS : n=62, winN=11, window PF 2.79, PF-2d 2.26, window net +$3,850.
//   WINDOW       : 13:00-15:45 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 28-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy54_Enhanced : Strategy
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
				Description = "Strategy 54 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy54_Enhanced";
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
			}
			else if (State == State.DataLoaded)
			{
				OBV1	= OBV(Close);
				ROC1	= ROC(Close, 14);
				MACD1	= MACD(ROC1, 12, 26, 9);
				VOL1	= VOL(Close);
				ROC2	= ROC(VOL1, 14);
				MACD2	= MACD(ROC2, 12, 26, 9);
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
				 && (CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (MACD2.Default[0] > MACD2.Avg[0])
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (exit long)
			if ((CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (IsRising(OBV1) == false))
			{
				ExitLong(Convert.ToInt32(Quantity), "", "");
			}

			// Set 3 (short entry)
			if ((IsRising(OBV1) == false)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, 1))
				 && (MACD2.Default[0] < MACD2.Avg[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 4 (exit short)
			if ((CrossAbove(MACD1.Default, MACD1.Avg, 1))
				 && (IsRising(OBV1) == true))
			{
				ExitShort(Convert.ToInt32(Quantity), "", "");
			}
		}

		#region Properties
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
