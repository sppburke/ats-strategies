// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 39-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 39-minute bars, and set StopLossAmount = 750.
// On the micros the settings in account currency are one tenth: MNQ StopLossAmount = 375; MES StopLossAmount = 75 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy6_B_Enhanced (Strategy 6; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy6_B_Enhanced.cs
// Archived download: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs
// New settings and the reference literals they replace:
//   PfePeriod = 14 (PFE(Close, 14, 10), period)
//   PfeSmooth = 10 (PFE(Close, 14, 10), smoothing)
//   PfeStochPeriod = 10 (DoubleStochasticsinput(PFE1, 10), period)
//   PriceStochPeriod = 10 (DoubleStochastics(Close, 10), period)

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

// ================================================================================================
// ENHANCED build of Strategy6 (Satellite)
//
// Base logic UNCHANGED (DoubleStochasticsinput on PFE + DoubleStochastics.K: DSinput>=DStop & K rising
// -> long; DSinput<=Dsbottom & K not rising -> short; SetStopLoss Currency $StopLossAmount). Bidirectional.
// Three wrappers added, all ON:  1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION.
//
//   WINDOW       : 17:00-19:15 CT (native Central clock — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 33-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy6_B_EnhancedOptimized : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private PFE PFE1;
		private DoubleStochasticsinput DoubleStochasticsinput1;
		private DoubleStochastics DoubleStochastics1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy6_B_Enhanced (Strategy 6; not the author's settings).";
				Name										= "Strategy6_B_EnhancedOptimized";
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
				DStop										= 90;
				Dsbottom									= 10;
				Period										= 14;
				StopLossAmount								= 500;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 170000;	// 17:00 CT
				EndTime				= 191500;	// 19:15 CT
				FlattenAtWindowEnd	= true;
				Quantity			= 1;
				Direction			= TradeDir.Both;

				PfePeriod = 14;
				PfeSmooth = 10;
				PfeStochPeriod = 10;
				PriceStochPeriod = 10;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 39-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				StopLossAmount = 3750; StartTime = 90000; EndTime = 151500; PfePeriod = 22; PriceStochPeriod = 20;
			}
			else if (State == State.Configure)
			{
				SetStopLoss(CalculationMode.Currency, StopLossAmount);
			}
			else if (State == State.DataLoaded)
			{
				PFE1					= PFE(Close, PfePeriod, PfeSmooth);
				DoubleStochasticsinput1	= DoubleStochasticsinput(PFE1, PfeStochPeriod);
				DoubleStochastics1		= DoubleStochastics(Close, PriceStochPeriod);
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
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// ---- Base Strategy6 logic (unchanged), direction-gated ----
			// Set 1 (long)
			if ((DoubleStochasticsinput1[0] >= DStop)
				 && (IsRising(DoubleStochastics1.K) == true)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}

			// Set 2 (short)
			if ((DoubleStochasticsinput1[0] <= Dsbottom)
				 && (IsRising(DoubleStochastics1.K) == false)
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="Period", Order=3, GroupName="Parameters")]
		public int Period { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="StopLossAmount", Description="Stop Loss Amount in Currency", Order=4, GroupName="Parameters")]
		public double StopLossAmount { get; set; }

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

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int PfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeStochPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PfeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PriceStochPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PriceStochPeriod { get; set; }
		#endregion
	}
}
