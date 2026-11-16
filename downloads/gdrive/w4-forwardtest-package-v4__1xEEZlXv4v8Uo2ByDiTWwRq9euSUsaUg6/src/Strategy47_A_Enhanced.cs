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
// ENHANCED build of Strategy47  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Base logic UNCHANGED (VWMA(180/14/90) + EMA(180/360) + SMA(90) moving-average-alignment + price-
// action: Set1 short / Set3 long on an 11-/12-condition MA-stack + pullback pattern; Set2/Set4 exit
// at any profit (Close vs Position.AveragePrice); Ticks SL). Three wrappers, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE   3) DIRECTION.  (Same base as the RTY sibling — inst/bar are chart settings.)
//
//   >>> Tag "100SL" = SL 100 ticks (base code default was 400); default below set to the deployed 100.
//
//   ROSTER STATS : n=27, winN=6, window PF 99.0 (no-loser window), PF-2d 99.0, window net +$950.
//   WINDOW       : 05:00-06:45 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : CL            DATA SERIES: 3-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy47_A_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private VWMA VWMA1, VWMA2, VWMA3;
		private EMA EMA1, EMA2;
		private SMA SMA1, SMA2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 47 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy47_A_Enhanced";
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
			}
			else if (State == State.DataLoaded)
			{
				VWMA1	= VWMA(Close, 180);
				EMA1	= EMA(Close, 180);
				EMA2	= EMA(Close, 360);
				VWMA2	= VWMA(Close, 14);
				SMA1	= SMA(Close, 90);
				SMA2	= SMA(Close, 90);
				VWMA3	= VWMA(Close, 90);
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

			if (CurrentBars[0] < 5)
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
			if ((VWMA1[2] < EMA1[2])
				 && (EMA1[2] < EMA2[2])
				 && (High[0] > VWMA1[0])
				 && (Close[1] < VWMA1[0])
				 && (VWMA1[5] < EMA1[5])
				 && (EMA1[5] < EMA2[5])
				 && (Close[1] < Close[0])
				 && (Close[1] < VWMA2[0])
				 && (High[2] < VWMA1[1])
				 && (Close[1] < SMA1[0])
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
			if ((VWMA1[2] > EMA1[2])
				 && (EMA1[2] > EMA2[2])
				 && (Low[0] < VWMA1[0])
				 && (Close[1] > VWMA1[0])
				 && (VWMA1[5] > EMA1[5])
				 && (EMA1[5] > EMA2[5])
				 && (Close[1] > Close[0])
				 && (Close[1] > VWMA2[0])
				 && (Low[2] > VWMA1[1])
				 && (Close[1] > SMA1[0])
				 && (SMA2[0] > VWMA3[0])
				 && (EMA1[1] < EMA1[0])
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
