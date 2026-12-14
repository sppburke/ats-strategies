// Generated per-future strategy: Strategy120aOptimized_MES_S0
// Future: MES (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy120aOptimized (independent-strategies/optimized/Strategy120aOptimized.cs)
// Source SHA-256: 17d41319c35f5be7bb8328255da4714006dc394af4627e8855361b21e84bb470
// Source set SHA-256: 5ec5ff37e980605d947804729b08b38a64679c2ff8d98d14499f913d8646da8a
// Bar series: "60 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument MES 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.6508031458626313
// Sessions: 1958
// Trades: 2345
// Net P&L (USD): 8835.150000000005
// Net USD/day: 4.5123340143003094
// Annual return on 3× initial margin (%): 13.556125863315243
// Full-history in-sample Sharpe: 0.4060407450789909
// 2024 onward in-sample Sharpe: 0.8955655466462716
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.03243987985277758
// Max drawdown USD: 5604.010000000026
// Calmar: 0.20290973278128924
// Gross win rate (%): 55.6929637526652500
// Net win rate (%): 54.4989339019189800
// Trades/year: 301.80796731358527
// Average holding time (min): 466.8554371002132
// Worst day USD: -866.26
// Worst day date: 2026-11-16
// Capacity contracts: 0
// The walk-forward and holdout figures test settings chosen on pre-2025 results from grids scaled with 2025–2026 volatility and are therefore optimistic.
//
// Distance scale relative to NQ. Factor = 2024-12-31 ratio ÷ 2026-12-08 ratio.
//
// | Future | Factor |
// | --- | ---: |
// | CL | 1.568 |
// | ES | 1.086 |
// | FESX | 1.319 |
// | FGBL | 2.716 |
// | FGBM | 2.581 |
// | FGBS | 2.415 |
// | MES | 1.092 |
// | MNQ | 1.002 |
// | NG | 1.465 |
// | NQ | 1.000 |
// | TN | 2.281 |
// | UB | 2.448 |
// | ZB | 2.210 |
// | ZC | 1.926 |
// | ZF | 2.266 |
// | ZN | 2.210 |
// | ZQ | 1.700 |
// | ZT | 2.320 |

// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 60-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 60-minute bars, and set FallbackStopTicks = 128, FallbackTargetTicks = 48.
// How they were chosen, and the results: README.md beside this file.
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
	public class Strategy120aOptimized_MES_S0 : Strategy
	{
		private ATR atr;
		private DateTime lastEntryDate = DateTime.MinValue;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				EntrySecond = 0;

				Description                                 = "OPTIMIZED version of the independent replica of ATS Strategy 120a (June) (not the author's settings).";
				Name                                        = "Strategy120aOptimized_MES_S0";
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
				AtrPeriod           = 8;
				StopAtrMult         = 3d;
				TargetAtrMult       = 2.25d;
				FallbackStopTicks   = 128;
				FallbackTargetTicks = 48;
				EnableLong          = true;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 60-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				AtrPeriod = 8; StopAtrMult = 3d; TargetAtrMult = 2.25d;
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
