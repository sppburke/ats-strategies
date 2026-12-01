// OPTIMIZED version of the independent replica of ATS Strategy 120a (June) (not the author's settings).
// Source replica: Strategy120aIndep.cs
// New settings:
//   EntrySecond (default 0)

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy120aOptimized : Strategy
	{
		private ATR atr;
		private DateTime lastEntryDate = DateTime.MinValue;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				EntrySecond = 0;

				Description                                 = "OPTIMIZED version of the independent replica of ATS Strategy 120a (June) (not the author's settings).";
				Name                                        = "Strategy120aOptimized";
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
			if (ToTime(Time[0]) < ToTime(EntryHour, EntryMinute, EntrySecond))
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
		[Range(0, 59)]
		[Display(Name = "EntrySecond", Order = 1, GroupName = "0. Optimized version")]
		public int EntrySecond { get; set; }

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
