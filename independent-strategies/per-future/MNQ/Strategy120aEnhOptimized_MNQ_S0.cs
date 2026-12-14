// Generated per-future strategy: Strategy120aEnhOptimized_MNQ_S0
// Future: MNQ (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy120aEnhOptimized (independent-strategies/optimized/Strategy120aEnhOptimized.cs)
// Source SHA-256: 3f27e0fb97c43f4f1251d783bb6269a27d95db2ff5b3d1d0df94203c0657ddb1
// Source set SHA-256: 3a8f79c0f90889199393c3aad6daf0177c7ecee0f7c0428f244d301a2e13c6f5
// Bar series: "60 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument MNQ 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.3096496263641982
// Sessions: 1965
// Trades: 1958
// Net P&L (USD): 7537.959999999992
// Net USD/day: 3.8361119592875275
// Annual return on 3× initial margin (%): 6.943383559120429
// Full-history in-sample Sharpe: 0.2123190134114813
// 2024 onward in-sample Sharpe: 0.40698023931691507
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.010529338431008296
// Max drawdown USD: 10251.24000000006
// Calmar: 0.09430080787694477
// Gross win rate (%): 57.660878447395300
// Net win rate (%): 57.2522982635342200
// Trades/year: 251.1022900763359
// Average holding time (min): 300.16445352400405
// Worst day USD: -1754.88
// Worst day date: 2026-11-05
// Capacity contracts: 1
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
// OPTIMIZED version of the independent replica of ATS Strategy 120a Enhanced (July) (not the author's settings).
// Source replica: Strategy120aEnhIndep.cs
// New settings:
//   EntrySecond (default 0)

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy120aEnhOptimized_MNQ_S0 : Strategy
    {
        private const string EntrySignal = "BuyOpen";
        private ATR atr;
        private DateTime lastEntryDate;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                EntrySecond = 0;

                Name = "Strategy120aEnhOptimized_MNQ_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 120a Enhanced (July) (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 0;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 2;
                IncludeCommission = false;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                DefaultQuantity = 1;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IsInstantiatedOnEachOptimizationIteration = true;

                AtrPeriod = 8;
                StopAtrMult = 4d;
                TargetAtrMult = 2.25d;
                MaxBarsInTrade = 5;
                EntryHour = 8;
                EntryMinute = 30;
                EnableLong = true;
                EnableShort = false;
                FallbackStopTicks = 640;
                FallbackTargetTicks = 240;
                EnableRegimeFilter = false;
                RegimeEmaPeriod = 50;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 60-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                AtrPeriod = 8; TargetAtrMult = 2.25d;
            }
            else if (State == State.DataLoaded)
            {
                atr = ATR(AtrPeriod);
                lastEntryDate = DateTime.MinValue;
            }
        }

        protected override void OnBarUpdate()
        {
            if (!EnableLong || CurrentBar < 1 || CurrentBar < BarsRequiredToTrade)
                return;
            if (Position.MarketPosition != MarketPosition.Flat)
                return;

            DateTime date = Time[0].Date;
            if (date == lastEntryDate || Time[1].Date != date)
                return;

            int entryTime = ToTime(EntryHour, EntryMinute, EntrySecond);
            if (ToTime(Time[1]) >= entryTime || ToTime(Time[0]) < entryTime)
                return;

            if (CurrentBar < AtrPeriod)
            {
                SetStopLoss(CalculationMode.Ticks, FallbackStopTicks);
                SetProfitTarget(CalculationMode.Ticks, FallbackTargetTicks);
            }
            else
            {
                double range = atr[0];
                double stop = Instrument.MasterInstrument.RoundToTickSize(Close[0] - StopAtrMult * range);
                double target = Instrument.MasterInstrument.RoundToTickSize(Close[0] + TargetAtrMult * range);
                SetStopLoss(CalculationMode.Price, stop);
                SetProfitTarget(CalculationMode.Price, target);
            }

            EnterLong(EntrySignal);
            lastEntryDate = date;
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntrySecond", Order = 1, GroupName = "0. Optimized version")]
        public int EntrySecond { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "Parameters")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "StopAtrMult", Order = 2, GroupName = "Parameters")]
        public double StopAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "TargetAtrMult", Order = 3, GroupName = "Parameters")]
        public double TargetAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxBarsInTrade", Description = "Recorded panel value. The tested configuration exits through its bracket or session close.", Order = 4, GroupName = "Parameters")]
        public int MaxBarsInTrade { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EntryHour", Order = 5, GroupName = "Parameters")]
        public int EntryHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntryMinute", Order = 6, GroupName = "Parameters")]
        public int EntryMinute { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableLong", Order = 7, GroupName = "Parameters")]
        public bool EnableLong { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableShort", Description = "Recorded panel setting. Short behavior is unverified.", Order = 8, GroupName = "Parameters")]
        public bool EnableShort { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackStopTicks", Order = 9, GroupName = "Parameters")]
        public int FallbackStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackTargetTicks", Order = 10, GroupName = "Parameters")]
        public int FallbackTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableRegimeFilter", Description = "Recorded panel setting. Enabled regime-filter behavior is unverified.", Order = 11, GroupName = "Parameters")]
        public bool EnableRegimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RegimeEmaPeriod", Order = 12, GroupName = "Parameters")]
        public int RegimeEmaPeriod { get; set; }
        #endregion
    }
}
