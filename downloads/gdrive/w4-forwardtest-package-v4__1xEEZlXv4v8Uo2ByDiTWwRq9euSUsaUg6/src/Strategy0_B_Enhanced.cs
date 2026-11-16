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
// ENHANCED build of Strategy0  (roster: "(account)", Satellite)
//   >>> Account (account) maps to Strategy0 (confirmed via NT8 Strategies tab). Base = Strategy0.cs.
//
// Base logic UNCHANGED (MACD(12,26,9) band reversal: Set1 short = MACD.Avg in [bottom,top] & Diff>=Difftop
// & Diff falling; Set3 long = Diff<=Diffbottom & Diff rising & Avg in band; Ticks TP/SL; a daily-P&L kill
// switch 'Dailylimitreached' that latches at MaxPnl/MaxlossPnl and is NOT reset — reproduced verbatim).
// Bidirectional. Three wrappers added, all ON:  1) TIME GATE   2) SIZE (Quantity)   3) DIRECTION.
//
//   ROSTER STATS : n=805, winN=59, window PF 1.43, PF-2d 1.7, window net +$1,445.
//   WINDOW       : 23:30-06:15 CT (native Central clock, OVERNIGHT — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 1000-Tick
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy0_B_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		private MACD MACD1;
		private bool Dailylimitreached = false;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 0 — Q3/Q4 forward-test Enhanced build";
				Name										= "Strategy0_B_Enhanced";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.High;
				OrderFillResolutionType						= BarsPeriodType.Minute;
				OrderFillResolutionValue					= 1;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				IsInstantiatedOnEachOptimizationIteration	= true;
				MACDtop										= 1;
				MACDbottom									= -1;
				MaxPnl										= 50000000;    // W4 FIX 2026-07-13: recorded history ran uncapped (many +$120..$1,295 days); $50 CUMULATIVE latch would stop the strategy permanently
				MaxlossPnl									= -50000000;   // W4 FIX 2026-07-13: recorded drawdown days far exceeded the old floor; latch is cumulative and never resets
				SL											= 60;
				TP											= 20;
				MACDDifftop									= 1;
				MACDDiffbottom								= -1;
				DisconnectDelaySeconds						= 8000;
				ConnectionLossHandling						= ConnectionLossHandling.Recalculate;

				// ---- Enhanced wrappers (defaulted ON) ----
				EnableTimeFilter	= true;
				StartTime			= 233000;	// 23:30 CT
				EndTime				= 61500;	// 06:15 CT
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
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// ---- Base Strategy0 logic (unchanged), entries direction-gated ----
			// Set 1 (short)
			if ((Dailylimitreached == false)
				 && (MACD1.Avg[0] >= MACDbottom)
				 && (MACD1.Avg[0] <= MACDtop)
				 && (MACD1.Diff[0] >= MACDDifftop)
				 && (MACD1.Diff[1] > MACD1.Diff[0])
				 && Direction != TradeDir.Long)
			{
				EnterShort(Quantity, "");
			}

			// Set 2 (daily P&L kill switch — latches)
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit >= MaxPnl)
				 || (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= MaxlossPnl))
			{
				Dailylimitreached = true;
			}

			// Set 3 (long)
			if ((Dailylimitreached == false)
				 && (MACD1.Diff[0] <= MACDDiffbottom)
				 && (MACD1.Diff[1] < MACD1.Diff[0])
				 && (MACD1.Avg[0] >= MACDbottom)
				 && (MACD1.Avg[0] <= MACDtop)
				 && Direction != TradeDir.Short)
			{
				EnterLong(Quantity, "");
			}
		}

		#region Properties
		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=1, GroupName="Parameters")]
		public int MACDtop { get; set; }

		[NinjaScriptProperty] [Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=2, GroupName="Parameters")]
		public int MACDbottom { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="MaxPnl", Order=3, GroupName="Parameters")]
		public int MaxPnl { get; set; }

		[NinjaScriptProperty] [Range(-2000000000, int.MaxValue)] // W4 FIX 2026-07-16: floor widened; -50M default was below old -2000 floor and NT8 rejected it at load
		[Display(Name="MaxlossPnl", Order=4, GroupName="Parameters")]
		public int MaxlossPnl { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="SL", Order=5, GroupName="Parameters")]
		public int SL { get; set; }

		[NinjaScriptProperty] [Range(1, int.MaxValue)]
		[Display(Name="TP", Order=6, GroupName="Parameters")]
		public int TP { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="MACDDifftop", Order=7, GroupName="Parameters")]
		public int MACDDifftop { get; set; }

		[NinjaScriptProperty] [Range(-10, int.MaxValue)]
		[Display(Name="MACDDiffbottom", Order=8, GroupName="Parameters")]
		public int MACDDiffbottom { get; set; }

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
