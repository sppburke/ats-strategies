// Generated per-future strategy: Strategy5EnhancedOptimized_MES_S0
// Future: MES (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy5EnhancedOptimized (independent-strategies/optimized/Strategy5EnhancedOptimized.cs)
// Source SHA-256: a4a8907cbacafe5239eef4f378e10ee1a608f058c6930b1476c695e70cccfc7f
// Source set SHA-256: fd65ea95fe37a747d3581751e3931082b184161a98ec2e5f9bb03e1089ecffe7
// Bar series: "22 Minute (<Use instrument settings>)"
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
// Finalist or screening score: 0.5168386504054405
// Sessions: 1958
// Trades: 1142
// Net P&L (USD): 3290.5400000000004
// Net USD/day: 1.6805617977528091
// Annual return on 3× initial margin (%): 5.0488078185739145
// Full-history in-sample Sharpe: 0.33121504239906985
// 2024 onward in-sample Sharpe: 0.7024622584118112
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.4066260027650996
// Max drawdown USD: 2058.1799999999994
// Calmar: 0.20576508033005275
// Gross win rate (%): 26.619964973730300
// Net win rate (%): 24.95621716287215500
// Trades/year: 146.9785495403473
// Average holding time (min): 184.638353765324
// Worst day USD: -44.38
// Worst day date: 2019-05-10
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
// NQ and MNQ: 22-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 22-minute bars, and set StopLossTicks = 32, TakeProfitTicks = 64, TrailActivationTicks = 6, TrailStepTicks = 2.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 5 Enhanced (not the author's settings).
// Replica source: Strategy5EnhancedIndep.cs
// New settings (replica defaults):
//   ExitCrossoverBars (1)
//   MinimumTrailGapTicks (1)

// Strategy5EnhancedIndep - independent NinjaTrader 8 strategy for the June 2026 ATS release.
//
// Specification: the January 2021 Strategy 5 post (lines 59-75), its open Strategy5.cs
// (lines 65-104), the June 2026 Enhanced 4/5/4455 post (lines 70-86, 125-149, 231-252),
// and the Strategy Analyzer's visible parameter panel for Strategy5_Enhanced_LIC.
// Reuses standard NT8 MACD and RSS and the author's open DoubleStochasticsinput.cs verbatim.
// Trade exports measure fixed readings of these rules. No build internals were opened.
// See Strategy5EnhancedIndep.md and FINDINGS.md for tested defaults and optional controls.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy5EnhancedOptimized_MES_S0 : Strategy
    {
        private const string LongSignal = "Long";
        private const string ShortSignal = "Short";
        private const string MacdExitSignal = "MACD Exit";
        private const string TrailSignal = "Trail stop";

        private MACD macd;
        private DoubleStochasticsinput doubleStochastics;
        private SessionIterator sessionIterator;
        private DateTime riskDay;
        private HashSet<string> dailyEntryOrders;
        private int closedTradesRead;
        private double dailyRealized;
        private double cumulativeReturn;
        private double peakReturn;
        private double trailingStop = double.NaN;

        private bool TrackDailyRisk
        {
            get { return UseDailyProfitTarget || UseDailyStopLoss || UseMaxDailyTrades; }
        }

        private bool TrailWithoutInitialStop
        {
            get { return UseTrailingStop && !UseStopLoss; }
        }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy5EnhancedOptimized_MES_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 5 Enhanced (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 2;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 50;
                DefaultQuantity = 1;
                IncludeTradeHistoryInBacktest = true;
                IsInstantiatedOnEachOptimizationIteration = true;

                MACDFast = 12;
                MACDSlow = 26;
                MACDSmooth = 9;
                RSSPeriod = 10;
                RSSSmooth = 40;
                RSSSignal = 5;
                DSPeriod = 10;
                DSUpperThreshold = 90;
                DSLowerThreshold = 10;
                CrossoverBars = 2;
                AllowLongs = true;
                AllowShorts = true;
                UseSessionFilter = true;
                SessionStartTime = 23000;
                SessionEndTime = 100000;
                UseWeekFilter = false;
                TradeWeek1 = true;
                TradeWeek2 = true;
                TradeWeek3 = true;
                TradeWeek4 = true;
                TradeWeek5 = true;
                UseStopLoss = true;
                StopLossTicks = 32;
                UseTakeProfit = false;
                TakeProfitTicks = 64;
                UseTrailingStop = false;
                TrailActivationTicks = 6;
                TrailStepTicks = 2;
                UseMACDExit = true;
                UseDailyProfitTarget = false;
                DailyProfitTarget = 2000d;
                UseDailyStopLoss = false;
                DailyStopLoss = 1000d;
                UseMaxDailyTrades = true;
                MaxDailyTrades = 1;
                UseDrawdownLimit = false;
                MaxDrawdownPercent = 5d;

                ExitCrossoverBars = 1;
                MinimumTrailGapTicks = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 22-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                UseSessionFilter = true; SessionStartTime = 23000; SessionEndTime = 100000; StopLossTicks = 32; UseTakeProfit = false;
                TakeProfitTicks = 64; UseMaxDailyTrades = true; MaxDailyTrades = 1;
            }
            else if (State == State.Configure)
            {
                if (UseStopLoss)
                {
                    SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                    SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                }

                if (UseTakeProfit && !TrailWithoutInitialStop)
                {
                    SetProfitTarget(LongSignal, CalculationMode.Ticks, TakeProfitTicks);
                    SetProfitTarget(ShortSignal, CalculationMode.Ticks, TakeProfitTicks);
                }
            }
            else if (State == State.DataLoaded)
            {
                macd = MACD(Close, MACDFast, MACDSlow, MACDSmooth);
                doubleStochastics = DoubleStochasticsinput(RSS(Close, RSSPeriod, RSSSmooth, RSSSignal), DSPeriod);
                if (TrackDailyRisk)
                {
                    sessionIterator = new SessionIterator(Bars);
                    dailyEntryOrders = new HashSet<string>();
                }
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(BarsRequiredToTrade, CrossoverBars))
                return;

            if (TrackDailyRisk || UseDrawdownLimit)
                UpdateRisk(Time[0]);

            MarketPosition side = Position.MarketPosition;
            if (EntriesAllowed())
            {
                if (AllowLongs && side != MarketPosition.Long && doubleStochastics[0] >= DSUpperThreshold
                    && CrossAbove(macd.Default, macd.Avg, CrossoverBars))
                {
                    SubmitEntry(true);
                    return;
                }

                if (AllowShorts && side != MarketPosition.Short && doubleStochastics[0] <= DSLowerThreshold
                    && CrossBelow(macd.Default, macd.Avg, CrossoverBars))
                {
                    SubmitEntry(false);
                    return;
                }
            }

            if (UseMACDExit)
            {
                if (side == MarketPosition.Long && CrossBelow(macd.Default, macd.Avg, ExitCrossoverBars))
                {
                    ExitLong(MacdExitSignal, LongSignal);
                    return;
                }

                if (side == MarketPosition.Short && CrossAbove(macd.Default, macd.Avg, ExitCrossoverBars))
                {
                    ExitShort(MacdExitSignal, ShortSignal);
                    return;
                }
            }

            if (UseTrailingStop && side != MarketPosition.Flat)
                UpdateTrail(side);
        }

        private void SubmitEntry(bool isLong)
        {
            if (TrailWithoutInitialStop && Position.MarketPosition != MarketPosition.Flat
                && (UseTakeProfit || !double.IsNaN(trailingStop)))
            {
                // Explicit resting Exit orders can block a managed reversal. Flatten with a
                // market order, then let the ordinary entry rule evaluate the new flat state.
                if (Position.MarketPosition == MarketPosition.Long)
                    ExitLong("Close position", LongSignal);
                else
                    ExitShort("Close position", ShortSignal);
                return;
            }

            string signal = isLong ? LongSignal : ShortSignal;
            trailingStop = double.NaN;
            if (UseStopLoss && UseTrailingStop)
                SetStopLoss(signal, CalculationMode.Ticks, StopLossTicks, false);

            if (isLong)
                EnterLong(DefaultQuantity, signal);
            else
                EnterShort(DefaultQuantity, signal);
        }

        private bool EntriesAllowed()
        {
            if (UseSessionFilter)
            {
                int now = ToTime(Time[0]);
                bool within = SessionStartTime <= SessionEndTime
                    ? now >= SessionStartTime && now < SessionEndTime
                    : now >= SessionStartTime || now < SessionEndTime;
                if (!within)
                    return false;
            }

            return (!UseWeekFilter || TradeThisWeek(Time[0].Day))
                && (!UseDailyProfitTarget || dailyRealized < DailyProfitTarget)
                && (!UseDailyStopLoss || dailyRealized > -DailyStopLoss)
                && (!UseMaxDailyTrades || dailyEntryOrders.Count < MaxDailyTrades)
                && (!UseDrawdownLimit || (peakReturn - cumulativeReturn) * 100 < MaxDrawdownPercent);
        }

        private bool TradeThisWeek(int day)
        {
            switch ((day - 1) / 7)
            {
                case 0: return TradeWeek1;
                case 1: return TradeWeek2;
                case 2: return TradeWeek3;
                case 3: return TradeWeek4;
                default: return TradeWeek5;
            }
        }

        private void StartRiskDay(DateTime stamp)
        {
            DateTime day = sessionIterator.GetTradingDay(stamp);
            if (day == riskDay)
                return;

            riskDay = day;
            dailyRealized = 0;
            dailyEntryOrders.Clear();
        }

        private void UpdateRisk(DateTime stamp)
        {
            if (TrackDailyRisk)
                StartRiskDay(stamp);

            var closed = SystemPerformance.AllTrades;
            while (closedTradesRead < closed.Count)
            {
                Trade trade = closed[closedTradesRead++];
                if (TrackDailyRisk && sessionIterator.GetTradingDay(trade.Exit.Time) == riskDay)
                    dailyRealized += trade.ProfitCurrency;

                if (UseDrawdownLimit)
                {
                    double notional = Math.Abs(trade.Entry.Price * trade.Quantity * Instrument.MasterInstrument.PointValue);
                    if (notional > 0)
                        cumulativeReturn += trade.ProfitCurrency / notional;
                    peakReturn = Math.Max(peakReturn, cumulativeReturn);
                }
            }
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if ((!UseMaxDailyTrades && !(TrailWithoutInitialStop && UseTakeProfit)) || execution.Order == null)
                return;

            Order order = execution.Order;
            bool isLong = order.Name == LongSignal && order.OrderAction == OrderAction.Buy;
            bool isShort = order.Name == ShortSignal && order.OrderAction == OrderAction.SellShort;
            if (!isLong && !isShort)
                return;

            if (UseMaxDailyTrades)
            {
                StartRiskDay(time);
                dailyEntryOrders.Add(orderId);
            }

            if (TrailWithoutInitialStop && UseTakeProfit)
            {
                double ticks = TakeProfitTicks * TickSize;
                if (isLong)
                    ExitLongLimit(0, true, order.Filled, RoundPrice(order.AverageFillPrice + ticks), "Profit target", LongSignal);
                else
                    ExitShortLimit(0, true, order.Filled, RoundPrice(order.AverageFillPrice - ticks), "Profit target", ShortSignal);
            }
        }

        private void UpdateTrail(MarketPosition side)
        {
            bool isLong = side == MarketPosition.Long;
            int direction = isLong ? 1 : -1;
            double entry = Position.AveragePrice;
            double favorableTicks = direction * (Close[0] - entry) / TickSize;
            if (favorableTicks < TrailActivationTicks)
                return;

            double steps = Math.Floor((favorableTicks - TrailActivationTicks) / TrailStepTicks);
            double stop = RoundPrice(entry + direction * steps * TrailStepTicks * TickSize);
            if (direction * (Close[0] - stop) < MinimumTrailGapTicks * TickSize
                || (!double.IsNaN(trailingStop) && direction * (stop - trailingStop) <= 0))
                return;

            trailingStop = stop;
            if (UseStopLoss)
                SetStopLoss(isLong ? LongSignal : ShortSignal, CalculationMode.Price, stop, false);
            else if (isLong)
                ExitLongStopMarket(0, true, Position.Quantity, stop, TrailSignal, LongSignal);
            else
                ExitShortStopMarket(0, true, Position.Quantity, stop, TrailSignal, ShortSignal);
        }

        private double RoundPrice(double price)
        {
            return Instrument.MasterInstrument.RoundToTickSize(price);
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
        [Display(Name = "RSSPeriod", Order = 4, GroupName = "Signal")]
        public int RSSPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSSSmooth", Order = 5, GroupName = "Signal")]
        public int RSSSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSSSignal", Order = 6, GroupName = "Signal")]
        public int RSSSignal { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DSPeriod", Order = 7, GroupName = "Signal")]
        public int DSPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "DSUpperThreshold", Order = 8, GroupName = "Signal")]
        public int DSUpperThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "DSLowerThreshold", Order = 9, GroupName = "Signal")]
        public int DSLowerThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossoverBars", Order = 10, GroupName = "Signal")]
        public int CrossoverBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowLongs", Order = 1, GroupName = "Entry filters")]
        public bool AllowLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowShorts", Order = 2, GroupName = "Entry filters")]
        public bool AllowShorts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSessionFilter", Order = 3, GroupName = "Entry filters")]
        public bool UseSessionFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionStartTime", Description = "Platform time as HHMMSS", Order = 4, GroupName = "Entry filters")]
        public int SessionStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionEndTime", Description = "Platform time as HHMMSS", Order = 5, GroupName = "Entry filters")]
        public int SessionEndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseWeekFilter", Order = 6, GroupName = "Entry filters")]
        public bool UseWeekFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek1", Order = 7, GroupName = "Entry filters")]
        public bool TradeWeek1 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek2", Order = 8, GroupName = "Entry filters")]
        public bool TradeWeek2 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek3", Order = 9, GroupName = "Entry filters")]
        public bool TradeWeek3 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek4", Order = 10, GroupName = "Entry filters")]
        public bool TradeWeek4 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek5", Order = 11, GroupName = "Entry filters")]
        public bool TradeWeek5 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseStopLoss", Order = 1, GroupName = "Exits")]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", Order = 2, GroupName = "Exits")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTakeProfit", Order = 3, GroupName = "Exits")]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", Order = 4, GroupName = "Exits")]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTrailingStop", Order = 5, GroupName = "Exits")]
        public bool UseTrailingStop { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TrailActivationTicks", Order = 6, GroupName = "Exits")]
        public int TrailActivationTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailStepTicks", Order = 7, GroupName = "Exits")]
        public int TrailStepTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMACDExit", Order = 8, GroupName = "Exits")]
        public bool UseMACDExit { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyProfitTarget", Order = 1, GroupName = "Risk limits")]
        public bool UseDailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyProfitTarget", Order = 2, GroupName = "Risk limits")]
        public double DailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyStopLoss", Order = 3, GroupName = "Risk limits")]
        public bool UseDailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyStopLoss", Order = 4, GroupName = "Risk limits")]
        public double DailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMaxDailyTrades", Order = 5, GroupName = "Risk limits")]
        public bool UseMaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 6, GroupName = "Risk limits")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDrawdownLimit", Order = 7, GroupName = "Risk limits")]
        public bool UseDrawdownLimit { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "MaxDrawdownPercent", Order = 8, GroupName = "Risk limits")]
        public double MaxDrawdownPercent { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ExitCrossoverBars", Order = 1, GroupName = "0. Optimized version")]
        public int ExitCrossoverBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinimumTrailGapTicks", Order = 2, GroupName = "0. Optimized version")]
        public int MinimumTrailGapTicks { get; set; }
        #endregion
    }
}
