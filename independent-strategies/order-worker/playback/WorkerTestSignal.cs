#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

// Test helper for AtsOrderWorker: makes every kind of signal change on a simulated account, by a fixed timetable; no alpha.
namespace NinjaTrader.NinjaScript.Strategies
{
	public class WorkerTestSignal : Strategy
	{
		[NinjaScriptProperty]
		[Range(0, 2)]
		[Display(Name = "Plan", Description = "0: long, flat, short, flat every step; 1: reversals; 2: brackets (target and stop)", GroupName = "Parameters", Order = 1)]
		public int Plan { get; set; }

		[NinjaScriptProperty]
		[Range(1, 60)]
		[Display(Name = "StepBars", GroupName = "Parameters", Order = 2)]
		public int StepBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 1000)]
		[Display(Name = "BracketTicks", GroupName = "Parameters", Order = 3)]
		public int BracketTicks { get; set; }

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Name = "WorkerTestSignal";
				Calculate = Calculate.OnBarClose;
				EntriesPerDirection = 1;
				EntryHandling = EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy = true;
				ExitOnSessionCloseSeconds = 30;
				BarsRequiredToTrade = 2;
				StartBehavior = StartBehavior.WaitUntilFlat;
				Plan = 0;
				StepBars = 3;
				BracketTicks = 40;
			}
			else if (State == State.Configure && Plan == 2)
			{
				SetStopLoss(CalculationMode.Ticks, BracketTicks);
				SetProfitTarget(CalculationMode.Ticks, BracketTicks);
			}
		}

		protected override void OnBarUpdate()
		{
			if (State != State.Realtime || CurrentBar < BarsRequiredToTrade)
				return;
			int minute = Time[0].Hour * 60 + Time[0].Minute;
			if (minute % StepBars != 0)
				return;
			int k = (minute / StepBars) % 4;
			if (Plan == 0)
			{
				if (k == 0) EnterLong(1, "L");
				else if (k == 1) ExitLong("XL", "L");
				else if (k == 2) EnterShort(1, "S");
				else ExitShort("XS", "S");
			}
			else if (Plan == 1)
			{
				if (k % 2 == 0) EnterLong(1, "L");
				else EnterShort(1, "S");
			}
			else if (Position.MarketPosition == MarketPosition.Flat)
			{
				if (k % 2 == 0) EnterLong(1, "L");
				else EnterShort(1, "S");
			}
		}
	}
}
