// Generated per-future strategy: Strategy4EnhancedOptimized_ZB
// not recommended, not in the basket
// Future: ZB (CBOT)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy4EnhancedOptimized (independent-strategies/optimized/Strategy4EnhancedOptimized.cs)
// Source SHA-256: 231d3a319c64bbe4a227de66aceee89876d0170f190c40760f471faae2defbcc
// Source set SHA-256: 0f6a352855eb0d92f1d0a104b16629a2a683f95bcaec5fe54f370198ee60c948
// Bar series: "55 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ZB 03-27
// Installed DLL SHA-256: f9a4bdff3b7baf8e3b821b73c930067b2fbf20a33686c9366e10fce74a361b68
// Finalist or screening score: -0.10996875197924716
// Sessions: 1961
// Trades: 292
// Net P&L (USD): -8015.5399999999945
// Net USD/day: -4.087475777664454
// Annual return on 3× initial margin (%): -8.436067944074058
// Full-history in-sample Sharpe: -0.25514937465447524
// 2024 onward in-sample Sharpe: 0.03521187069598092
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): -0.6498706527102978
// Max drawdown USD: 17100.12000000003
// Calmar: -0.060236062435318614
// Gross win rate (%): 43.1506849315068500
// Net win rate (%): 39.7260273972602700
// Trades/year: 37.52371239163692
// Average holding time (min): 603.2191780821918
// Worst day USD: -2383.24
// Worst day date: 2019-08-07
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
// NQ and MNQ: 55-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 55-minute bars, and set StopLossTicks = 8, TakeProfitTicks = 16, TrailActivationTicks = 6, TrailStepTicks = 2.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 4 Enhanced (not the author's settings).
// Replica source: Strategy4EnhancedIndep.cs
// New settings (replica defaults):
//   AdxRiseBars (2)
//   CrossoverBars (1)

// Independent NinjaTrader 8 implementation of the June 2026 Strategy 4 Enhanced rule.
//
// Published and visible specification sources
//   content/newsletter/2021-01-14-automated-trading-strategy-4/index.md:45-67
//   content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:84-86,125-149,231-252
//   The Strategy Analyzer's visible parameters and the three recorded trade exports.
//
// The signal comes from the posts and panel. Fixed readings of the signal and order
// handling were measured against the exports. No build internals were opened.
// See Strategy4EnhancedIndep.md and FINDINGS.md for the replay and optional-control semantics.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy4EnhancedOptimized_ZB : Strategy
    {
        private const string LongSignal = "Long";
        private const string ShortSignal = "Short";
        private const string TrailingExit = "Trail stop";

        private MACD macd;
        private ADX adx;
        private SessionIterator sessions;
        private string lastEntryOrder;
        private double activeTrail;
        private DateTime entryCountDay;
        private readonly HashSet<string> entryOrdersToday = new HashSet<string>();
        private DateTime pnlDay;
        private double dailyPnl;
        private double cumulativePnl;
        private double peakPnl;
        private int processedTrades;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy4EnhancedOptimized_ZB";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 4 Enhanced (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 30;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 2;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                DefaultQuantity = 1;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                IncludeCommission = false;
                TimeInForce = TimeInForce.Gtc;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IncludeTradeHistoryInBacktest = true;
                IsInstantiatedOnEachOptimizationIteration = true;

                MACDFast = 12;
                MACDSlow = 26;
                MACDSmooth = 9;
                ADXPeriod = 14;
                ADXThreshold = 25d;
                AllowLongs = true;
                AllowShorts = true;
                UseSessionFilter = true;
                SessionStartTime = System.DateTime.Today.Add(new System.TimeSpan(0, 50, 0));
                SessionEndTime = System.DateTime.Today.Add(new System.TimeSpan(7, 20, 0));
                UseWeekFilter = false;
                TradeWeek1 = true;
                TradeWeek2 = true;
                TradeWeek3 = true;
                TradeWeek4 = true;
                TradeWeek5 = true;
                UseStopLoss = false;
                StopLossTicks = 1;
                UseTakeProfit = false;
                TakeProfitTicks = 1;
                UseTrailingStop = false;
                TrailActivationTicks = 1;
                TrailStepTicks = 1;
                UseDailyProfitTarget = false;
                DailyProfitTarget = 2000d;
                UseDailyStopLoss = false;
                DailyStopLoss = 1000d;
                UseMaxDailyTrades = true;
                MaxDailyTrades = 10;
                UseDrawdownLimit = false;
                MaxDrawdownPercent = 5d;

                AdxRiseBars = 3;
                CrossoverBars = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 55-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                UseSessionFilter = true; SessionStartTime = System.DateTime.Today.Add(new System.TimeSpan(0, 50, 0)); SessionEndTime = System.DateTime.Today.Add(new System.TimeSpan(7, 20, 0)); UseStopLoss = false;
                UseTakeProfit = false; UseMaxDailyTrades = true; AdxRiseBars = 3; CrossoverBars = 1;
            }
            else if (State == State.Configure)
            {
                if (UseStopLoss)
                {
                    SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                    SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                }
                if (UseTakeProfit)
                {
                    SetProfitTarget(LongSignal, CalculationMode.Ticks, TakeProfitTicks);
                    SetProfitTarget(ShortSignal, CalculationMode.Ticks, TakeProfitTicks);
                }
            }
            else if (State == State.DataLoaded)
            {
                macd = MACD(Close, MACDFast, MACDSlow, MACDSmooth);
                adx = ADX(ADXPeriod);
                sessions = new SessionIterator(Bars);
                lastEntryOrder = null;
                activeTrail = double.NaN;
                entryCountDay = DateTime.MinValue;
                entryOrdersToday.Clear();
                pnlDay = DateTime.MinValue;
                dailyPnl = cumulativePnl = peakPnl = 0;
                processedTrades = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(BarsRequiredToTrade, AdxRiseBars))
                return;

            MarketPosition side = Position.MarketPosition;
            if (UseTrailingStop && side != MarketPosition.Flat)
                UpdateTrailingStop(side);

            DateTime stamp = Time[0];
            if (!CanEnterAt(stamp) || RiskLimitReached(stamp))
                return;

            if (adx[0] <= ADXThreshold || adx[0] <= adx[AdxRiseBars])
                return;

            if (AllowLongs && side != MarketPosition.Long && CrossAbove(macd.Default, macd.Avg, CrossoverBars))
            {
                if (UseStopLoss && UseTrailingStop)
                    SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                EnterLong(DefaultQuantity, LongSignal);
            }
            else if (AllowShorts && side != MarketPosition.Short && CrossBelow(macd.Default, macd.Avg, CrossoverBars))
            {
                if (UseStopLoss && UseTrailingStop)
                    SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                EnterShort(DefaultQuantity, ShortSignal);
            }
        }

        private bool CanEnterAt(DateTime stamp)
        {
            if (UseSessionFilter)
            {
                TimeSpan now = stamp.TimeOfDay;
                TimeSpan start = SessionStartTime.TimeOfDay;
                TimeSpan end = SessionEndTime.TimeOfDay;
                bool inWindow = start <= end ? now >= start && now < end : now >= start || now < end;
                if (!inWindow)
                    return false;
            }

            if (!UseWeekFilter)
                return true;
            switch ((stamp.Day - 1) / 7)
            {
                case 0: return TradeWeek1;
                case 1: return TradeWeek2;
                case 2: return TradeWeek3;
                case 3: return TradeWeek4;
                default: return TradeWeek5;
            }
        }

        private bool RiskLimitReached(DateTime stamp)
        {
            bool useDailyPnl = UseDailyProfitTarget || UseDailyStopLoss;
            if (!useDailyPnl && !UseMaxDailyTrades && !UseDrawdownLimit)
                return false;

            DateTime day = sessions.GetTradingDay(stamp).Date;
            if (pnlDay != day)
            {
                pnlDay = day;
                dailyPnl = 0;
            }

            while (processedTrades < SystemPerformance.AllTrades.Count)
            {
                Trade trade = SystemPerformance.AllTrades[processedTrades++];
                if (useDailyPnl && sessions.GetTradingDay(trade.Exit.Time).Date == day)
                    dailyPnl += trade.ProfitCurrency;
                cumulativePnl += trade.ProfitCurrency;
                peakPnl = Math.Max(peakPnl, cumulativePnl);
            }

            return (UseDailyProfitTarget && dailyPnl >= DailyProfitTarget)
                || (UseDailyStopLoss && dailyPnl <= -DailyStopLoss)
                || (UseMaxDailyTrades && entryCountDay == day && entryOrdersToday.Count >= MaxDailyTrades)
                || (UseDrawdownLimit && peakPnl > 0
                    && (peakPnl - cumulativePnl) / peakPnl * 100 >= MaxDrawdownPercent);
        }

        private void UpdateTrailingStop(MarketPosition side)
        {
            bool isLong = side == MarketPosition.Long;
            int direction = isLong ? 1 : -1;
            double entryPrice = Position.AveragePrice;
            double favorableTicks = direction * (Close[0] - entryPrice) / TickSize;
            string signal = isLong ? LongSignal : ShortSignal;
            if (favorableTicks >= TrailActivationTicks)
            {
                double reachedStep = TrailActivationTicks
                    + Math.Floor((favorableTicks - TrailActivationTicks) / TrailStepTicks) * TrailStepTicks;
                double proposed = Instrument.MasterInstrument.RoundToTickSize(
                    entryPrice + direction * (reachedStep - TrailStepTicks) * TickSize);

                if (double.IsNaN(activeTrail) || direction * (proposed - activeTrail) > 0)
                {
                    double initialStop = entryPrice - direction * StopLossTicks * TickSize;
                    if (!UseStopLoss || direction * (proposed - initialStop) > 0)
                    {
                        activeTrail = proposed;
                        if (UseStopLoss)
                            SetStopLoss(signal, CalculationMode.Price, activeTrail, false);
                    }
                }
            }

            if (!UseStopLoss && !double.IsNaN(activeTrail))
            {
                if (isLong)
                    ExitLongStopMarket(0, true, Position.Quantity, activeTrail, TrailingExit, signal);
                else
                    ExitShortStopMarket(0, true, Position.Quantity, activeTrail, TrailingExit, signal);
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order == null)
                return;

            string name = execution.Order.Name;
            if (name != LongSignal && name != ShortSignal)
                return;

            if (UseTrailingStop && lastEntryOrder != orderId)
            {
                lastEntryOrder = orderId;
                activeTrail = double.NaN;
            }

            if (UseMaxDailyTrades)
            {
                DateTime day = sessions.GetTradingDay(time).Date;
                if (day > entryCountDay)
                {
                    entryCountDay = day;
                    entryOrdersToday.Clear();
                }
                if (day == entryCountDay)
                    entryOrdersToday.Add(orderId);
            }
        }

        #region Parameters
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDFast", Order = 1, GroupName = "Signal")]
        public int MACDFast { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSlow", Order = 2, GroupName = "Signal")]
        public int MACDSlow { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSmooth", Order = 3, GroupName = "Signal")]
        public int MACDSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ADXPeriod", Order = 4, GroupName = "Signal")]
        public int ADXPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "ADXThreshold", Order = 5, GroupName = "Signal")]
        public double ADXThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowLongs", Order = 6, GroupName = "Signal")]
        public bool AllowLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowShorts", Order = 7, GroupName = "Signal")]
        public bool AllowShorts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSessionFilter", Order = 1, GroupName = "Schedule")]
        public bool UseSessionFilter { get; set; }

        [NinjaScriptProperty]
        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
        [Display(Name = "SessionStartTime", Order = 2, GroupName = "Schedule")]
        public DateTime SessionStartTime { get; set; }

        [NinjaScriptProperty]
        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
        [Display(Name = "SessionEndTime", Order = 3, GroupName = "Schedule")]
        public DateTime SessionEndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseWeekFilter", Order = 4, GroupName = "Schedule")]
        public bool UseWeekFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek1", Order = 5, GroupName = "Schedule")]
        public bool TradeWeek1 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek2", Order = 6, GroupName = "Schedule")]
        public bool TradeWeek2 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek3", Order = 7, GroupName = "Schedule")]
        public bool TradeWeek3 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek4", Order = 8, GroupName = "Schedule")]
        public bool TradeWeek4 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek5", Order = 9, GroupName = "Schedule")]
        public bool TradeWeek5 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseStopLoss", Order = 1, GroupName = "Risk")]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", Order = 2, GroupName = "Risk")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTakeProfit", Order = 3, GroupName = "Risk")]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", Order = 4, GroupName = "Risk")]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTrailingStop", Order = 5, GroupName = "Risk")]
        public bool UseTrailingStop { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailActivationTicks", Order = 6, GroupName = "Risk")]
        public int TrailActivationTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailStepTicks", Order = 7, GroupName = "Risk")]
        public int TrailStepTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyProfitTarget", Order = 8, GroupName = "Risk")]
        public bool UseDailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyProfitTarget", Order = 9, GroupName = "Risk")]
        public double DailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyStopLoss", Order = 10, GroupName = "Risk")]
        public bool UseDailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyStopLoss", Order = 11, GroupName = "Risk")]
        public double DailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMaxDailyTrades", Order = 12, GroupName = "Risk")]
        public bool UseMaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 13, GroupName = "Risk")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDrawdownLimit", Order = 14, GroupName = "Risk")]
        public bool UseDrawdownLimit { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 100.0)]
        [Display(Name = "MaxDrawdownPercent", Order = 15, GroupName = "Risk")]
        public double MaxDrawdownPercent { get; set; }

        [NinjaScriptProperty]
        [Range(1, 255)]
        [Display(Name = "AdxRiseBars", Order = 1, GroupName = "0. Optimized version")]
        public int AdxRiseBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossoverBars", Order = 2, GroupName = "0. Optimized version")]
        public int CrossoverBars { get; set; }
        #endregion
    }
}
