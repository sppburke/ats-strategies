// Generated per-future strategy: Strategy210AOptimized_NG_S0
// Future: NG (NYMEX)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy210AOptimized (independent-strategies/optimized/Strategy210AOptimized.cs)
// Source SHA-256: d48fdb089a5c9925e284393dee31d6133bc9880274e7313d3653096538fa2c34
// Source set SHA-256: 967665b5678bbd5c38cdd66891986aa06b02a84ad28ff05cfe46dd1c0c185de6
// Bar series: "60 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument NG 01-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.1572357246380199
// Sessions: 1959
// Trades: 2232
// Net P&L (USD): 18555.440000000035
// Net USD/day: 9.471893823379293
// Annual return on 3× initial margin (%): 21.599907728832413
// Full-history in-sample Sharpe: 0.22309848415356254
// 2024 onward in-sample Sharpe: 0.09137296512247726
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.2973295212714148
// Max drawdown USD: 17113.739999999965
// Calmar: 0.13947373534315624
// Gross win rate (%): 47.7598566308243700
// Net win rate (%): 44.93727598566308300
// Trades/year: 287.1179173047473
// Average holding time (min): 204.71505376344084
// Worst day USD: -3896.74
// Worst day date: 2022-08-18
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
// ES and MES: 60-minute bars, and set MinimumStopPoints = 0.2.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 210A (not the author's settings).
// Replica source: Strategy210AIndep.cs
// New settings (replica literal defaults):
//   AtrPeriod (14)
//   MinimumStopPoints (1.0)
//   MinimumStopTicks (1)
//   MinimumTargetTicks (1)

// Strategy210AIndep - independent NinjaTrader 8 source for ATS 210A (Robust).
// Specification sources (published or Analyzer-visible; no build internals were opened):
//   content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md
//   lines 92, 110-134, 160-169: close-to-close velocity, Reynolds flow, follow the flow,
//   NQ one-minute bars; the published comparison figure lists the bracket multiples.
//   Audit panel defaults and Analyzer settings from the 2026-11-17 Strategy210A runs.
//   Signal and fill conventions measured against the keyed trades with local NQ bars.
// See FINDINGS_R2.md for the native comparisons and historical replay.
// LaminarRe and TurbulentRe remain visible for panel parity. The default-window data
// did not identify their effect. Entries use the measured flow-activity band.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy210AOptimized_NG_S0 : Strategy
    {
        [NinjaScriptProperty]
        [System.ComponentModel.DataAnnotations.Range(1, 10000)]
        public int TradeQuantity { get; set; }
        private const string LongSignal = "NS_FlowLong";
        private const string ShortSignal = "NS_FlowShort";
        private const string FlowBreak = "NS_FlowBreak";
        private ATR atr;
        private DateTime currentDate;
        private int entriesSubmittedToday;
        private double realizedAtStart;
        private double stopTicks;
        private double targetTicks;
        private int flowExitSignalBar;
        private bool flowExitWasLong;
        private double flowExitStop;
        private double flowExitTarget;
        private int targetConflictBar;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy210AOptimized_NG_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 210A (not the author's settings). Independent ATS 210A flow replay candidate for a US Central platform clock.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                DefaultQuantity = 1;
                TimeInForce = TimeInForce.Gtc;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 40;
                IsInstantiatedOnEachOptimizationIteration = true;

                AtrPeriod = 14;
                MinimumStopPoints = 0.001d;
                MinimumStopTicks = 1;
                MinimumTargetTicks = 1;

                Window = 8;
                LaminarRe = 99;
                TurbulentRe = 199;
                MinFlowAtr = 0.55d;
                MaxFlowAtr = 1.5d;
                StopAtrMult = 1.5d;
                TargetAtrMult = 6d;
                DailyLossLimit = 50000000d;
                MaxTradesPerDay = 4;
                StartTime = 90500;
                EndTime = 152500;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 60-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                AtrPeriod = 14; StopAtrMult = 1.5d; TargetAtrMult = 6d; DailyLossLimit = 50000000d; MaxTradesPerDay = 4;
                TradeQuantity = 1;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                atr = ATR(AtrPeriod);
                currentDate = DateTime.MinValue;
                entriesSubmittedToday = 0;
                realizedAtStart = 0;
                flowExitSignalBar = -2;
                targetConflictBar = -2;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(Window, BarsRequiredToTrade))
                return;

            DateTime time = Time[0];
            double cumulative = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            if (time.Date != currentDate)
            {
                currentDate = time.Date;
                entriesSubmittedToday = 0;
                realizedAtStart = cumulative;
                targetConflictBar = -2;
            }

            double displacement = Close[0] - Close[Window];
            MarketPosition position = Position.MarketPosition;
            if ((position == MarketPosition.Long && displacement < 0)
                || (position == MarketPosition.Short && displacement > 0))
            {
                SubmitFlowBreak(position == MarketPosition.Long);
                return;
            }

            if (position != MarketPosition.Flat || displacement == 0)
                return;
            if (State == State.Historical && Bars.IsLastBarOfSession)
                return;
            int hhmmss = ToTime(time);
            if (hhmmss < StartTime || hhmmss > EndTime || entriesSubmittedToday >= MaxTradesPerDay
                || cumulative - realizedAtStart <= -DailyLossLimit)
                return;

            double signalAtr = atr[0];
            if (signalAtr <= 0)
                return;
            double path = 0;
            for (int barsAgo = 0; barsAgo < Window; barsAgo++)
                path += Math.Abs(Close[barsAgo] - Close[barsAgo + 1]);
            double flowAtr = path / (Window * signalAtr);
            if (flowAtr < MinFlowAtr || flowAtr > MaxFlowAtr)
                return;

            // A qualifying attempt consumes a slot even when the historical target blocks it.
            entriesSubmittedToday++;
            if (HistoricalTargetBlocksEntry())
                return;

            string signal = displacement > 0 ? LongSignal : ShortSignal;
            double stopDistance = Math.Max(MinimumStopPoints, StopAtrMult * signalAtr);
            stopTicks = Math.Max(MinimumStopTicks, Math.Round(stopDistance / TickSize, MidpointRounding.AwayFromZero));
            targetTicks = Math.Max(MinimumTargetTicks, Math.Round(TargetAtrMult * signalAtr / TickSize, MidpointRounding.AwayFromZero));
            SetStopLoss(signal, CalculationMode.Ticks, stopTicks, false);
            SetProfitTarget(signal, CalculationMode.Ticks, targetTicks);
            if (displacement > 0)
                EnterLong(TradeQuantity, signal);
            else
                EnterShort(TradeQuantity, signal);
        }

        private void SubmitFlowBreak(bool goingLong)
        {
            if (State == State.Historical && Position.Quantity == TradeQuantity)
            {
                flowExitSignalBar = CurrentBar;
                flowExitWasLong = goingLong;
                int side = goingLong ? 1 : -1;
                flowExitStop = Position.AveragePrice - side * stopTicks * TickSize;
                flowExitTarget = Position.AveragePrice + side * targetTicks * TickSize;
            }
            if (goingLong)
                ExitLong(FlowBreak, LongSignal);
            else
                ExitShort(FlowBreak, ShortSignal);
        }

        private bool HistoricalTargetBlocksEntry()
        {
            if (State != State.Historical)
                return false;

            // Include bars that cross both bracket prices after opening
            // on the safe side of the stop.
            if (CurrentBar == flowExitSignalBar + 1)
            {
                bool targetCrossed = flowExitWasLong
                    ? Open[0] > flowExitStop && High[0] > flowExitTarget
                    : Open[0] < flowExitStop && Low[0] < flowExitTarget;
                if (targetCrossed)
                    targetConflictBar = CurrentBar;
                return targetCrossed;
            }

            // On the following bar, a retry is blocked if it opens through
            // the same target. Each blocked attempt uses its own daily slot.
            if (CurrentBar != targetConflictBar + 1)
                return false;

            return flowExitWasLong ? Open[0] > flowExitTarget : Open[0] < flowExitTarget;
        }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MinimumStopPoints", Order = 2, GroupName = "0. Optimized version")]
        public double MinimumStopPoints { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinimumStopTicks", Order = 3, GroupName = "0. Optimized version")]
        public int MinimumStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinimumTargetTicks", Order = 4, GroupName = "0. Optimized version")]
        public int MinimumTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Window", GroupName = "Parameters", Order = 0)]
        public int Window { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "LaminarRe", GroupName = "Parameters", Order = 1, Description = "Retained from the audited panel. Its effect is undetermined from the default runs.")]
        public int LaminarRe { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TurbulentRe", GroupName = "Parameters", Order = 2, Description = "Retained from the audited panel. Its effect is undetermined from the default runs.")]
        public int TurbulentRe { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MinFlowAtr", GroupName = "Parameters", Order = 3)]
        public double MinFlowAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MaxFlowAtr", GroupName = "Parameters", Order = 4)]
        public double MaxFlowAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "StopAtrMult", GroupName = "Parameters", Order = 5)]
        public double StopAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TargetAtrMult", GroupName = "Parameters", Order = 6)]
        public double TargetAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "DailyLossLimit", GroupName = "Parameters", Order = 7)]
        public double DailyLossLimit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxTradesPerDay", GroupName = "Parameters", Order = 8)]
        public int MaxTradesPerDay { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "StartTime", GroupName = "Parameters", Order = 9)]
        public int StartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "EndTime", GroupName = "Parameters", Order = 10)]
        public int EndTime { get; set; }
    }
}
