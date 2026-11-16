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
// ENHANCED (TACTICAL / ALL-SESSION) build of Strategy47  (roster: "(account)", Tactical)
//
// Base logic UNCHANGED (VWMA(180/14/90) + EMA(180/360) + SMA(90) moving-average-alignment + price-
// action: Set1 short / Set3 long on an 11-/12-condition MA-stack + pullback pattern; Set2/Set4 exit
// at any profit (Close vs Position.AveragePrice); Ticks SL). Three wrappers, all DEFAULTED ON:
//   1) TIME GATE   2) SIZE   3) DIRECTION.  (Same base as the RTY sibling — inst/bar are chart settings.)
//
//   >>> TACTICAL tier trades ALL-SESSION (no time gate). SL at base default 400 (no SL tag).
//
//   ROSTER STATS : n=4, all-session PF 8.65, net +$4,285 (all-session, not window-gated).
//   WINDOW       : none (all-session). no time-gate params.
//   INSTRUMENT   : NQ            DATA SERIES: 16-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy47_C_Enhanced : Strategy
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
				Name										= "Strategy47_C_Enhanced";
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

				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
			}
		}


		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0)
				return;

			if (CurrentBars[0] < 5)
				return;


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
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Quantity (size)", Order=1, GroupName="Enhanced")]
		public int Quantity { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=2, GroupName="Enhanced")]
		public TradeDir Direction { get; set; }
		#endregion
	}
}
