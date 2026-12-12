// Generated per-future strategy: Strategy4455Optimized_CL
// not recommended, not in the basket
// Future: CL (NYMEX)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy4455Optimized (independent-strategies/optimized/Strategy4455Optimized.cs)
// Source SHA-256: 03c20d2d6538a0edf572faee02cc0d2423189fcb39afbfcd51a9f8606324fe81
// Source set SHA-256: b1d31a58b65d59d8762992997a066ec2b53a24c811de4cbb17d5b18b99b2c2f2
// Bar series: "22 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument CL 01-27
// Installed DLL SHA-256: f9a4bdff3b7baf8e3b821b73c930067b2fbf20a33686c9366e10fce74a361b68
// Finalist or screening score: 1.7966404042814177
// Sessions: 1747
// Trades: 239
// Net P&L (USD): 9734.18
// Net USD/day: 5.571940469376074
// Annual return on 3× initial margin (%): 5.4803661605317595
// Full-history in-sample Sharpe: 0.7141100260683504
// 2024 onward in-sample Sharpe: 2.879170782494485
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): -0.381057712083623
// Max drawdown USD: 3215.38
// Calmar: 0.4366914636163597
// Gross win rate (%): 96.2343096234309600
// Net win rate (%): 96.2343096234309600
// Trades/year: 34.47510017172296
// Average holding time (min): 185.07112970711296
// Worst day USD: -3215.38
// Worst day date: 2019-05-31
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
// NQ and MNQ: 22-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 22-minute bars, and set StopLossTicks = 8, TakeProfitTicks = 16, TrailActivationTicks = 6, TrailStepTicks = 2.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 4455 (not the author's settings).
// Replica source: Strategy4455Indep.cs
// New settings (replica defaults):
//   AdxRiseBars (2)
//   ExitCrossoverBars (1)

// Strategy4455Indep - independent NinjaTrader 8 source for the June 2026 Strategy 4455.
// Specification: June 11 post lines 125-151 and 231-252; original Strategy 4 post
// lines 45-67; open Strategy5.cs lines 65-105; and the 4455 Strategy Analyzer panel.
// Only published text, open source, UI-visible settings and trade exports were used.
// No build internals were opened. See FINDINGS.md and analysis/replay.py for measurements.
// Uses standard NT8 MACD, ADX and RSS and the verbatim open DoubleStochasticsinput.cs.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy4455Optimized_CL : Strategy
    {
        private const string LongSignal = "Long";
        private const string ShortSignal = "Short";
        private const string MacdExitSignal = "MACD Exit";
        private const string TrailSignal = "Trail stop";

        private MACD macd;
        private ADX adx;
        private DoubleStochasticsinput doubleStochastics;

        private SessionIterator sessionIterator;
        private DateTime tradeDay;
        private int tradeDayBar = -1;
        private double dayOpeningProfit;
        private double peakProfit;
        private int dayEntries;
        private Order lastCountedEntry;
        private MarketPosition trailSide;
        private double trailPrice;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy4455Optimized_CL";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 4455 (not the author's settings).";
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
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 50;
                IsInstantiatedOnEachOptimizationIteration = true;
                IncludeCommission = false;
                IncludeTradeHistoryInBacktest = true;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                DefaultQuantity = 1;

                MACDFast = 12;
                MACDSlow = 26;
                MACDSmooth = 9;
                CrossoverBars = 2;
                UseMACDExit = false;
                UseDailyProfitTarget = false;
                DailyProfitTarget = 2000d;
                UseDailyStopLoss = false;
                DailyStopLoss = 1000d;
                UseMaxDailyTrades = true;
                MaxDailyTrades = 10;
                UseDrawdownLimit = false;
                MaxDrawdownPercent = 5d;
                ADXPeriod = 14;
                ADXThreshold = 25d;
                RSSPeriod = 10;
                RSSSmooth = 40;
                RSSSignal = 5;
                DSPeriod = 10;
                DSUpperThreshold = 90d;
                DSLowerThreshold = 10d;
                UseADXFilter = true;
                UseDoubleStochFilter = true;
                RequireAllFilters = true;
                AllowLongs = true;
                AllowShorts = true;
                UseSessionFilter = true;
                SessionStartTime = System.DateTime.MinValue.Add(new System.TimeSpan(17, 0, 0));
                SessionEndTime = System.DateTime.MinValue.Add(new System.TimeSpan(21, 30, 0));
                UseWeekFilter = false;
                TradeWeek1 = true;
                TradeWeek2 = true;
                TradeWeek3 = true;
                TradeWeek4 = true;
                TradeWeek5 = true;
                UseStopLoss = false;
                StopLossTicks = 5;
                UseTakeProfit = true;
                TakeProfitTicks = 11;
                UseTrailingStop = false;
                TrailActivationTicks = 4;
                TrailStepTicks = 1;

                AdxRiseBars = 4;
                ExitCrossoverBars = 2;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 22-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                UseMACDExit = false; UseMaxDailyTrades = true; UseSessionFilter = true; SessionStartTime = System.DateTime.MinValue.Add(new System.TimeSpan(17, 0, 0)); SessionEndTime = System.DateTime.MinValue.Add(new System.TimeSpan(21, 30, 0)); UseStopLoss = false;
                UseTakeProfit = true; UseTrailingStop = false; AdxRiseBars = 4; ExitCrossoverBars = 2;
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
                if (UseADXFilter)
                    adx = ADX(Close, ADXPeriod);
                if (UseDoubleStochFilter)
                    doubleStochastics = DoubleStochasticsinput(RSS(Close, RSSPeriod, RSSSmooth, RSSSignal), DSPeriod);
                if (UseDailyProfitTarget || UseDailyStopLoss || UseMaxDailyTrades)
                    sessionIterator = new SessionIterator(Bars);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(BarsRequiredToTrade, Math.Max(CrossoverBars, AdxRiseBars)))
                return;

            MarketPosition side = Position.MarketPosition;
            if (UseTrailingStop && side != trailSide)
            {
                trailSide = side;
                trailPrice = double.NaN;
            }

            if (RiskAllowsEntry() && IsWithinEntryWindow())
            {
                bool trend = UseADXFilter && adx[0] > ADXThreshold && adx[0] > adx[AdxRiseBars];
                double momentum = UseDoubleStochFilter ? doubleStochastics[0] : 0;
                if (AllowLongs && side != MarketPosition.Long
                    && CrossAbove(macd.Default, macd.Avg, CrossoverBars)
                    && FiltersPass(trend, momentum >= DSUpperThreshold))
                {
                    if (UseStopLoss && UseTrailingStop)
                        SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                    EnterLong(DefaultQuantity, LongSignal);
                    return;
                }
                if (AllowShorts && side != MarketPosition.Short
                    && CrossBelow(macd.Default, macd.Avg, CrossoverBars)
                    && FiltersPass(trend, momentum <= DSLowerThreshold))
                {
                    if (UseStopLoss && UseTrailingStop)
                        SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                    EnterShort(DefaultQuantity, ShortSignal);
                    return;
                }
            }

            // An admissible opposite entry takes precedence and uses NT's managed reversal.
            if (UseMACDExit && side == MarketPosition.Long && CrossBelow(macd.Default, macd.Avg, ExitCrossoverBars))
                ExitLong(MacdExitSignal, LongSignal);
            else if (UseMACDExit && side == MarketPosition.Short && CrossAbove(macd.Default, macd.Avg, ExitCrossoverBars))
                ExitShort(MacdExitSignal, ShortSignal);
            else if (UseTrailingStop && side != MarketPosition.Flat)
                UpdateTrail(side);
        }

        private bool FiltersPass(bool trend, bool momentum)
        {
            if (UseADXFilter && UseDoubleStochFilter)
                return RequireAllFilters ? trend && momentum : trend || momentum;
            if (UseADXFilter)
                return trend;
            return !UseDoubleStochFilter || momentum;
        }

        private bool IsWithinEntryWindow()
        {
            if (UseSessionFilter)
            {
                int now = ToTime(Time[0]);
                int start = ToTime(SessionStartTime);
                int end = ToTime(SessionEndTime);
                bool within = start <= end ? now >= start && now <= end : now >= start || now <= end;
                if (!within)
                    return false;
            }

            if (!UseWeekFilter)
                return true;
            switch ((Time[0].Day - 1) / 7)
            {
                case 0: return TradeWeek1;
                case 1: return TradeWeek2;
                case 2: return TradeWeek3;
                case 3: return TradeWeek4;
                default: return TradeWeek5;
            }
        }

        private bool RiskAllowsEntry()
        {
            if (sessionIterator == null && !UseDrawdownLimit)
                return true;

            double realized = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            peakProfit = Math.Max(peakProfit, realized);
            if (sessionIterator != null)
            {
                UpdateTradeDay(Time[0], realized);
                double dayProfit = realized - dayOpeningProfit;
                if ((UseDailyProfitTarget && dayProfit >= DailyProfitTarget)
                    || (UseDailyStopLoss && dayProfit <= -DailyStopLoss)
                    || (UseMaxDailyTrades && dayEntries >= MaxDailyTrades))
                    return false;
            }
            return !UseDrawdownLimit || peakProfit <= 0
                || (peakProfit - realized) * 100 < MaxDrawdownPercent * peakProfit;
        }

        private void UpdateTradeDay(DateTime time, double realized)
        {
            // In a back-test the trading day changes with the first bar of a session only, and SessionIterator.GetTradingDay is slow (it holds a lock of the platform).
            bool known = State == State.Historical && tradeDayBar >= 0 && CurrentBar - tradeDayBar <= 1
                && !(CurrentBar > tradeDayBar && Bars.IsFirstBarOfSession);
            tradeDayBar = CurrentBar;
            if (known)
                return;
            DateTime day = sessionIterator.GetTradingDay(time);
            if (day == tradeDay)
                return;
            tradeDay = day;
            dayOpeningProfit = realized;
            dayEntries = 0;
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (!UseMaxDailyTrades || sessionIterator == null || execution.Order == null)
                return;
            Order order = execution.Order;
            if (order == lastCountedEntry || (order.Name != LongSignal && order.Name != ShortSignal))
                return;
            UpdateTradeDay(time, SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit);
            dayEntries++;
            lastCountedEntry = order;
        }

        private void UpdateTrail(MarketPosition side)
        {
            bool isLong = side == MarketPosition.Long;
            int direction = isLong ? 1 : -1;
            double favorableTicks = (Close[0] - Position.AveragePrice) * direction / TickSize;
            if (favorableTicks < TrailActivationTicks)
                return;
            double lockedTicks = Math.Floor((favorableTicks - TrailActivationTicks) / TrailStepTicks) * TrailStepTicks;
            double next = Instrument.MasterInstrument.RoundToTickSize(Position.AveragePrice + direction * lockedTicks * TickSize);
            if (!double.IsNaN(trailPrice) && direction * (next - trailPrice) <= 0)
                return;
            trailPrice = next;
            if (UseStopLoss)
                SetStopLoss(isLong ? LongSignal : ShortSignal, CalculationMode.Price, next, false);
            else if (isLong)
                ExitLongStopMarket(0, true, Position.Quantity, next, TrailSignal, LongSignal);
            else
                ExitShortStopMarket(0, true, Position.Quantity, next, TrailSignal, ShortSignal);
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDFast", Order = 1, GroupName = "MACD")]
        public int MACDFast { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSlow", Order = 2, GroupName = "MACD")]
        public int MACDSlow { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSmooth", Order = 3, GroupName = "MACD")]
        public int MACDSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossoverBars", Order = 4, GroupName = "MACD")]
        public int CrossoverBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMACDExit", Order = 5, GroupName = "MACD")]
        public bool UseMACDExit { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyProfitTarget", Order = 1, GroupName = "Daily limits")]
        public bool UseDailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyProfitTarget", Order = 2, GroupName = "Daily limits")]
        public double DailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyStopLoss", Order = 3, GroupName = "Daily limits")]
        public bool UseDailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyStopLoss", Order = 4, GroupName = "Daily limits")]
        public double DailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMaxDailyTrades", Order = 5, GroupName = "Daily limits")]
        public bool UseMaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 6, GroupName = "Daily limits")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDrawdownLimit", Order = 7, GroupName = "Daily limits")]
        public bool UseDrawdownLimit { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 100.0)]
        [Display(Name = "MaxDrawdownPercent", Order = 8, GroupName = "Daily limits")]
        public double MaxDrawdownPercent { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ADXPeriod", Order = 1, GroupName = "ADX")]
        public int ADXPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "ADXThreshold", Order = 2, GroupName = "ADX")]
        public double ADXThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSSPeriod", Order = 1, GroupName = "Momentum")]
        public int RSSPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSSSmooth", Order = 2, GroupName = "Momentum")]
        public int RSSSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSSSignal", Order = 3, GroupName = "Momentum")]
        public int RSSSignal { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DSPeriod", Order = 4, GroupName = "Momentum")]
        public int DSPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "DSUpperThreshold", Order = 5, GroupName = "Momentum")]
        public double DSUpperThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "DSLowerThreshold", Order = 6, GroupName = "Momentum")]
        public double DSLowerThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseADXFilter", Order = 1, GroupName = "Entry filters")]
        public bool UseADXFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDoubleStochFilter", Order = 2, GroupName = "Entry filters")]
        public bool UseDoubleStochFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "RequireAllFilters", Order = 3, GroupName = "Entry filters")]
        public bool RequireAllFilters { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowLongs", Order = 4, GroupName = "Entry filters")]
        public bool AllowLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AllowShorts", Order = 5, GroupName = "Entry filters")]
        public bool AllowShorts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSessionFilter", Order = 1, GroupName = "Session")]
        public bool UseSessionFilter { get; set; }

        [NinjaScriptProperty]
        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
        [Display(Name = "SessionStartTime", Order = 2, GroupName = "Session")]
        public DateTime SessionStartTime { get; set; }

        [NinjaScriptProperty]
        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
        [Display(Name = "SessionEndTime", Order = 3, GroupName = "Session")]
        public DateTime SessionEndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseWeekFilter", Order = 1, GroupName = "Week of month")]
        public bool UseWeekFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek1", Order = 2, GroupName = "Week of month")]
        public bool TradeWeek1 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek2", Order = 3, GroupName = "Week of month")]
        public bool TradeWeek2 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek3", Order = 4, GroupName = "Week of month")]
        public bool TradeWeek3 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek4", Order = 5, GroupName = "Week of month")]
        public bool TradeWeek4 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TradeWeek5", Order = 6, GroupName = "Week of month")]
        public bool TradeWeek5 { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseStopLoss", Order = 1, GroupName = "Protection")]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", Order = 2, GroupName = "Protection")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTakeProfit", Order = 3, GroupName = "Protection")]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", Order = 4, GroupName = "Protection")]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTrailingStop", Order = 5, GroupName = "Protection")]
        public bool UseTrailingStop { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailActivationTicks", Order = 6, GroupName = "Protection")]
        public int TrailActivationTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailStepTicks", Order = 7, GroupName = "Protection")]
        public int TrailStepTicks { get; set; }


        [NinjaScriptProperty]
        [Range(1, 255)]
        [Display(Name = "AdxRiseBars", Order = 1, GroupName = "0. Optimized version")]
        public int AdxRiseBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ExitCrossoverBars", Order = 2, GroupName = "0. Optimized version")]
        public int ExitCrossoverBars { get; set; }
        #endregion
    }
}
