// Strategy120aIndep - independent NinjaTrader 8 source for the published Strategy 120a rule.
//
// Specification (published or UI-visible only; no build internals were opened):
//   * the author's post, content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md:
//     "One Trade Per Day" (line 3); "built to enter at the 9:30 AM ET market open", read in the
//     platform's time zone; on a Central platform set Entry Hour/Minute to 8:30 (lines 177-179);
//   * the keyed build's parameter panel as any licensee sees it in the Strategy Analyzer:
//     EntryHour 8, EntryMinute 30, AtrPeriod 14, StopAtrMult 4, TargetAtrMult 1.5,
//     FallbackStopTicks 640, FallbackTargetTicks 240, EnableLong True, EnableShort False,
//     EnableRegimeFilter False (120b/120c's filter; off in 120a), MaxBarsInTrade 5.
// Measured against the licensee's own Strategy Analyzer run of the keyed build; see
// replica/STRATEGY120a_FINDINGS.md and replica/entry_statemachine.py.
//
// Rule, at each bar close (Calculate.OnBarClose; 60-min bars; platform clock):
//   if flat and ToTime(Time[0]) >= EntryHour:EntryMinute and Time[0].Date != date of the last entry:
//       stop/target = Close[0] -/+ StopAtrMult/TargetAtrMult * ATR(AtrPeriod)[0]
//       (FallbackStopTicks/FallbackTargetTicks from the fill while fewer than AtrPeriod bars exist)
//       EnterLong(); remember Time[0].Date
// The time test is a plain >= on the bar-close clock, so it also passes on the evening bars
// (18:00-23:00 Central): a calendar date with no entry yet enters on the first bar of the
// evening session. An entry submitted on a session's last bar is dropped by NinjaTrader (exit
// on session close) but still uses up the date. MaxBarsInTrade is not implemented: in the keyed
// build it never binds (534 of 1,219 measured trades are held longer than 5 bars).
// The entry signal is named "BuyOpen", the label the keyed build's trades carry in the Strategy
// Analyzer's Trades tab, so the two builds' trade exports can be compared byte for byte.
//
// License: BSD Zero Clause (see LICENSE in this directory).

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy120aIndep : Strategy
	{
		private ATR atr;
		private DateTime lastEntryDate = DateTime.MinValue;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description                                 = "Independent source for the published Strategy 120a rule: one long entry per calendar day at the first bar close at or after the entry time; ATR stop and target set from the signal bar's close; exit on session close.";
				Name                                        = "Strategy120aIndep";
				Calculate                                   = Calculate.OnBarClose;
				EntriesPerDirection                         = 1;
				EntryHandling                               = EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy                = true;
				ExitOnSessionCloseSeconds                   = 30;
				IsFillLimitOnTouch                          = false;
				MaximumBarsLookBack                         = MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution                         = OrderFillResolution.Standard;
				Slippage                                    = 2;
				StartBehavior                               = StartBehavior.WaitUntilFlat;
				TimeInForce                                 = TimeInForce.Gtc;
				TraceOrders                                 = false;
				RealtimeErrorHandling                       = RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling                          = StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade                         = 0;
				IsInstantiatedOnEachOptimizationIteration   = true;

				EntryHour           = 8;
				EntryMinute         = 30;
				AtrPeriod           = 14;
				StopAtrMult         = 4.0;
				TargetAtrMult       = 1.5;
				FallbackStopTicks   = 640;
				FallbackTargetTicks = 240;
				EnableLong          = true;
			}
			else if (State == State.DataLoaded)
			{
				atr = ATR(AtrPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (!EnableLong || CurrentBar < BarsRequiredToTrade)
				return;
			if (Position.MarketPosition != MarketPosition.Flat)
				return;
			if (ToTime(Time[0]) < ToTime(EntryHour, EntryMinute, 0))
				return;
			if (Time[0].Date == lastEntryDate)
				return;

			if (CurrentBar < AtrPeriod)
			{
				SetStopLoss(CalculationMode.Ticks, FallbackStopTicks);
				SetProfitTarget(CalculationMode.Ticks, FallbackTargetTicks);
			}
			else
			{
				double a = atr[0];
				SetStopLoss(CalculationMode.Price, Instrument.MasterInstrument.RoundToTickSize(Close[0] - StopAtrMult * a));
				SetProfitTarget(CalculationMode.Price, Instrument.MasterInstrument.RoundToTickSize(Close[0] + TargetAtrMult * a));
			}
			EnterLong("BuyOpen");
			lastEntryDate = Time[0].Date;
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryHour", Order = 1, GroupName = "Parameters")]
		public int EntryHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryMinute", Order = 2, GroupName = "Parameters")]
		public int EntryMinute { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AtrPeriod", Order = 3, GroupName = "Parameters")]
		public int AtrPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "StopAtrMult", Order = 4, GroupName = "Parameters")]
		public double StopAtrMult { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "TargetAtrMult", Order = 5, GroupName = "Parameters")]
		public double TargetAtrMult { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FallbackStopTicks", Order = 6, GroupName = "Parameters")]
		public int FallbackStopTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FallbackTargetTicks", Order = 7, GroupName = "Parameters")]
		public int FallbackTargetTicks { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "EnableLong", Order = 8, GroupName = "Parameters")]
		public bool EnableLong { get; set; }
		#endregion
	}
}
