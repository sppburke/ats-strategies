#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy77c  (Q3/Q4 forward-test roster: "(account)", Core)
//
// Built on the NEWER "internalized net-change" logic (from Strategy77c_NoNetChange_v3 /
// class Strategy77c_Diagnostic): net-change = FOSC(Close,FOSCPeriod)[0] - FOSC[1], a Forecast-
// Oscillator bar-over-bar delta, INSTEAD of the old session-relative (Close-dayOpen)/dayOpen %.
// Diagnostic Print()s and the unused AddDataSeries("NQ 12-25") tick series were STRIPPED; the
// entry/exit skeleton (MACD cross gated by net-change, Percent SL/TP) is otherwise verbatim.
// Three wrappers added, all DEFAULTED ON:  1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION.
//
//   >>> Base is NATIVELY LONG-ONLY (EnableShort=false). Direction DEFAULTS TO LONG (the unified
//       Direction toggle replaces the base's EnableLong/EnableShort). Set Both for the short setups.
//   >>> CAVEAT: the roster window (PF 12.52, +$2,120) was measured on historical trades whose
//       generating version is unconfirmed. If those came from the OLD session-% version, RE-RUN the
//       bucket analysis on this FOSC version's own trades before trusting the 09:00-11:30 window.
//
//   ROSTER STATS : n=33, winN=8, window PF 12.52, PF-2d 7.93, window net +$2,120.
//   WINDOW       : 09:00-11:30 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : MNQ            DATA SERIES: 74-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy77c_B_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private FOSC FOSC1;
		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 77c — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy77c_B_Enhanced";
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
				BarsRequiredToTrade							= 1;
				IsInstantiatedOnEachOptimizationIteration	= true;
				FOSCPeriod									= 3;
				NetChangemax								= 1;
				Netchangemin								= -1;
				SL											= 1;
				TP											= 3;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 90000;	// 09:00 CT
				EndTime				= 113000;	// 11:30 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Long;	// base is long-only
			}
			else if (State == State.DataLoaded)
			{
				FOSC1 = FOSC(Close, Convert.ToInt32(FOSCPeriod));
				MACD1 = MACD(Close, 12, 26, 9);
				AddChartIndicator(MACD1);

				SetStopLoss("Long", CalculationMode.Percent, SL, false);
				SetProfitTarget("Long", CalculationMode.Percent, TP);
				SetStopLoss("Short", CalculationMode.Percent, SL, false);
				SetProfitTarget("Short", CalculationMode.Percent, TP);

				if (Instrument != null && Instrument.MasterInstrument.Name != "MNQ")
					Print($"[{Name}] WARNING: intended instrument is MNQ but applied to {Instrument.MasterInstrument.Name}.");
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
			if (CurrentBars[0] < FOSCPeriod)
				return;

			// TIME GATE: outside the window, flatten once and take no further action.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong(Convert.ToInt32(Quantity), "ExitLong", "Long");
					else                                                ExitShort(Convert.ToInt32(Quantity), "ExitShort", "Short");
				}
				return;
			}

			// ---- Base FOSC net-change logic (unchanged); EnableLong/EnableShort replaced by Direction ----
			double foscNetChange = FOSC1[0] - FOSC1[1];
			bool macdCrossAbove  = CrossAbove(MACD1.Default, MACD1.Avg, 1);
			bool macdCrossBelow  = CrossBelow(MACD1.Default, MACD1.Avg, 1);
			bool ncAboveMax = foscNetChange > NetChangemax;
			bool ncBelowMin = foscNetChange <= Netchangemin;
			bool ncInMiddle = (foscNetChange >= Netchangemin) && (foscNetChange < NetChangemax);

			// Long logic
			if (Direction != TradeDir.Short)
			{
				if ((ncAboveMax || ncBelowMin) && macdCrossAbove)
					EnterLong(Quantity, "Long");

				if (macdCrossBelow && ncInMiddle)
					ExitLong(Convert.ToInt32(Quantity), "ExitLong", "Long");
			}

			// Short logic
			if (Direction != TradeDir.Long)
			{
				if ((ncAboveMax || ncBelowMin) && macdCrossBelow)
					EnterShort(Quantity, "Short");

				if (macdCrossAbove && ncInMiddle)
					ExitShort(Convert.ToInt32(Quantity), "ExitShort", "Short");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="FOSCPeriod", Order=1, GroupName="Parameters")]
		public int FOSCPeriod { get; set; }

		[NinjaScriptProperty] [Range(-10, double.MaxValue)]
		[Display(Name="NetChangemax", Order=2, GroupName="Parameters")]
		public double NetChangemax { get; set; }

		[NinjaScriptProperty] [Range(-10, double.MaxValue)]
		[Display(Name="Netchangemin", Order=3, GroupName="Parameters")]
		public double Netchangemin { get; set; }

		[NinjaScriptProperty] [Range(0, double.MaxValue)]
		[Display(Name="SL", Order=4, GroupName="Parameters")]
		public double SL { get; set; }

		[NinjaScriptProperty] [Range(0, double.MaxValue)]
		[Display(Name="TP", Order=5, GroupName="Parameters")]
		public double TP { get; set; }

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
