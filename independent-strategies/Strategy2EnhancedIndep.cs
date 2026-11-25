// Strategy2EnhancedIndep — independent NinjaTrader 8 strategy for the defaults
// of Strategy2_Enhanced_LIC, the January 2026 ATS Strategy 2 Enhanced edition.
//
// Specification sources (published/open material and UI-visible settings only):
//   * content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md
//     lines 47–51 and 69–135, and the original Strategy 2 post, lines 54–79.
//   * The open Strategy2.cs, lines 40–57, 64–66 and 70–90, and the open
//     @ADXR.cs, lines 47–60. MACD, ADX and ADXR are standard NT8 indicators.
//   * Strategy Analyzer parameter panel and historical order labels.
// No build internals were opened. See FINDINGS.md and analysis/ for the
// replay, alternative readings and limits of optional-control coverage.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public enum Strategy2EnhancedRegimeMode
    {
        TimeOnly,
        VolatilityOnly,
        TimeAndVolatility,
        Adaptive
    }

    public class Strategy2EnhancedIndep : Strategy
    {
        private const string LongSignal = "LongEntry";
        private const string ShortSignal = "ShortEntry";

        private MACD macd;
        private ADX adx;
        private ADXR adxr;

        private double sessionStartProfit;
        private bool dailyLocked;
        private readonly HashSet<string> sessionEntryOrders = new HashSet<string>();

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy2EnhancedIndep";
                Description = "Independent NQ baseline of ATS Strategy 2 Enhanced, using MACD direction and ADX/ADXR crossovers.";

                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 20;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 0;
                IncludeCommission = false;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                DefaultQuantity = 1;
                TimeInForce = TimeInForce.Gtc;
                StartBehavior = StartBehavior.WaitUntilFlat;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                TraceOrders = false;
                IsInstantiatedOnEachOptimizationIteration = true;

                EnableLong = true;
                EnableShort = true;
                UseHMMFilter = false;
                HMMMode = Strategy2EnhancedRegimeMode.TimeAndVolatility;
                MinRegimeScore = 0;
                UseAdaptiveDirection = false;
                LongBiasThreshold = 0.55;
                UseWeekFilter = false;
                TradeWeek1 = true;
                TradeWeek2 = true;
                TradeWeek3 = true;
                TradeWeek4 = true;
                TradeWeek5 = true;
                UseSessionFilter = false;
                SessionStartTime = DateTime.Today.Add(new TimeSpan(8, 30, 0));
                SessionEndTime = DateTime.Today.Add(new TimeSpan(15, 0, 0));
                UseStopLoss = false;
                StopLossTicks = 40;
                UseTakeProfit = false;
                TakeProfitTicks = 80;
                UseTrailingStop = false;
                TrailTriggerTicks = 30;
                TrailStepTicks = 20;
                UseDailyProfitTarget = false;
                DailyProfitTarget = 1000;
                UseDailyStopLoss = false;
                DailyStopLoss = 500;
                UseMaxDailyTrades = false;
                MaxDailyTrades = 10;
                UseDrawdownLimit = false;
                MaxDrawdownPercent = 5;
            }
            else if (State == State.Configure)
            {
                if (UseHMMFilter || UseAdaptiveDirection || UseTrailingStop || UseDrawdownLimit)
                    throw new InvalidOperationException(
                        "Strategy2EnhancedIndep supports the observed baseline with UseHMMFilter, " +
                        "UseAdaptiveDirection, UseTrailingStop and UseDrawdownLimit disabled.");

                if (UseDailyProfitTarget || UseDailyStopLoss)
                    IncludeTradeHistoryInBacktest = true;
                if (UseStopLoss)
                    SetStopLoss(CalculationMode.Ticks, StopLossTicks);
                if (UseTakeProfit)
                    SetProfitTarget(CalculationMode.Ticks, TakeProfitTicks);
            }
            else if (State == State.DataLoaded)
            {
                macd = MACD(Close, 12, 26, 9);
                adx = ADX(Close, 14);
                adxr = ADXR(Close, 10, 14);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;
            if (DailyLimitReached() || CurrentBar < Math.Max(1, BarsRequiredToTrade))
                return;
            if (IsExitOnSessionCloseStrategy && Bars.IsLastBarOfSession)
                return;
            if (UseSessionFilter && !InEntrySession(Time[0]))
                return;
            if (UseWeekFilter && !InEnabledWeek(Time[0].Day))
                return;

            double momentum = macd.Default[0] - macd.Avg[0];
            if (EnableLong && Position.MarketPosition != MarketPosition.Long
                && momentum >= 0 && CrossAbove(adx, adxr, 1))
                EnterLong(DefaultQuantity, LongSignal);
            else if (EnableShort && Position.MarketPosition != MarketPosition.Short
                && momentum <= 0 && CrossBelow(adx, adxr, 1))
                EnterShort(DefaultQuantity, ShortSignal);
        }

        private bool InEntrySession(DateTime stamp)
        {
            int time = ToTime(stamp);
            int start = ToTime(SessionStartTime);
            int end = ToTime(SessionEndTime);

            return start <= end ? time >= start && time <= end : time >= start || time <= end;
        }

        private bool InEnabledWeek(int day)
        {
            if (day <= 7)
                return TradeWeek1;
            if (day <= 14)
                return TradeWeek2;
            if (day <= 21)
                return TradeWeek3;
            if (day <= 28)
                return TradeWeek4;
            return TradeWeek5;
        }

        private bool DailyLimitReached()
        {
            if (!UseDailyProfitTarget && !UseDailyStopLoss && !UseMaxDailyTrades)
                return false;

            if (Bars.IsFirstBarOfSession)
            {
                sessionEntryOrders.Clear();
                dailyLocked = false;
                if (UseDailyProfitTarget || UseDailyStopLoss)
                    sessionStartProfit = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            }

            if (dailyLocked || (UseMaxDailyTrades && sessionEntryOrders.Count >= MaxDailyTrades))
                return true;

            if (UseDailyProfitTarget || UseDailyStopLoss)
            {
                double realized = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit
                    - sessionStartProfit;
                dailyLocked = (UseDailyProfitTarget && realized >= DailyProfitTarget)
                    || (UseDailyStopLoss && realized <= -DailyStopLoss);
            }
            return dailyLocked;
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (UseMaxDailyTrades && execution.Order != null
                && (execution.Order.Name == LongSignal || execution.Order.Name == ShortSignal))
                sessionEntryOrders.Add(orderId);
        }

        #region Parameters
        [NinjaScriptProperty, Display(Name = "EnableLong", Order = 1, GroupName = "1. Direction")]
        public bool EnableLong { get; set; }

        [NinjaScriptProperty, Display(Name = "EnableShort", Order = 2, GroupName = "1. Direction")]
        public bool EnableShort { get; set; }

        [NinjaScriptProperty, Display(Name = "UseHMMFilter", Order = 1, GroupName = "2. Regime")]
        public bool UseHMMFilter { get; set; }

        [NinjaScriptProperty, Display(Name = "HMMMode", Order = 2, GroupName = "2. Regime")]
        public Strategy2EnhancedRegimeMode HMMMode { get; set; }

        [NinjaScriptProperty, Display(Name = "MinRegimeScore", Order = 3, GroupName = "2. Regime")]
        public int MinRegimeScore { get; set; }

        [NinjaScriptProperty, Display(Name = "UseAdaptiveDirection", Order = 4, GroupName = "2. Regime")]
        public bool UseAdaptiveDirection { get; set; }

        [NinjaScriptProperty, Display(Name = "LongBiasThreshold", Order = 5, GroupName = "2. Regime")]
        public double LongBiasThreshold { get; set; }

        [NinjaScriptProperty, Display(Name = "UseWeekFilter", Order = 1, GroupName = "3. Week of month")]
        public bool UseWeekFilter { get; set; }

        [NinjaScriptProperty, Display(Name = "TradeWeek1", Order = 2, GroupName = "3. Week of month")]
        public bool TradeWeek1 { get; set; }

        [NinjaScriptProperty, Display(Name = "TradeWeek2", Order = 3, GroupName = "3. Week of month")]
        public bool TradeWeek2 { get; set; }

        [NinjaScriptProperty, Display(Name = "TradeWeek3", Order = 4, GroupName = "3. Week of month")]
        public bool TradeWeek3 { get; set; }

        [NinjaScriptProperty, Display(Name = "TradeWeek4", Order = 5, GroupName = "3. Week of month")]
        public bool TradeWeek4 { get; set; }

        [NinjaScriptProperty, Display(Name = "TradeWeek5", Order = 6, GroupName = "3. Week of month")]
        public bool TradeWeek5 { get; set; }

        [NinjaScriptProperty, Display(Name = "UseSessionFilter", Order = 1, GroupName = "4. Session")]
        public bool UseSessionFilter { get; set; }

        [NinjaScriptProperty, Display(Name = "SessionStartTime", Order = 2, GroupName = "4. Session")]
        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
        public DateTime SessionStartTime { get; set; }

        [NinjaScriptProperty, Display(Name = "SessionEndTime", Order = 3, GroupName = "4. Session")]
        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]
        public DateTime SessionEndTime { get; set; }

        [NinjaScriptProperty, Display(Name = "UseStopLoss", Order = 1, GroupName = "5. Trade risk")]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty, Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", Order = 2, GroupName = "5. Trade risk")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty, Display(Name = "UseTakeProfit", Order = 3, GroupName = "5. Trade risk")]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty, Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", Order = 4, GroupName = "5. Trade risk")]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty, Display(Name = "UseTrailingStop", Order = 5, GroupName = "5. Trade risk")]
        public bool UseTrailingStop { get; set; }

        [NinjaScriptProperty, Display(Name = "TrailTriggerTicks", Order = 6, GroupName = "5. Trade risk")]
        public int TrailTriggerTicks { get; set; }

        [NinjaScriptProperty, Display(Name = "TrailStepTicks", Order = 7, GroupName = "5. Trade risk")]
        public int TrailStepTicks { get; set; }

        [NinjaScriptProperty, Display(Name = "UseDailyProfitTarget", Order = 1, GroupName = "6. Daily limits")]
        public bool UseDailyProfitTarget { get; set; }

        [NinjaScriptProperty, Range(0.0, double.MaxValue)]
        [Display(Name = "DailyProfitTarget", Order = 2, GroupName = "6. Daily limits")]
        public double DailyProfitTarget { get; set; }

        [NinjaScriptProperty, Display(Name = "UseDailyStopLoss", Order = 3, GroupName = "6. Daily limits")]
        public bool UseDailyStopLoss { get; set; }

        [NinjaScriptProperty, Range(0.0, double.MaxValue)]
        [Display(Name = "DailyStopLoss", Order = 4, GroupName = "6. Daily limits")]
        public double DailyStopLoss { get; set; }

        [NinjaScriptProperty, Display(Name = "UseMaxDailyTrades", Order = 5, GroupName = "6. Daily limits")]
        public bool UseMaxDailyTrades { get; set; }

        [NinjaScriptProperty, Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 6, GroupName = "6. Daily limits")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty, Display(Name = "UseDrawdownLimit", Order = 7, GroupName = "6. Daily limits")]
        public bool UseDrawdownLimit { get; set; }

        [NinjaScriptProperty, Display(Name = "MaxDrawdownPercent", Order = 8, GroupName = "6. Daily limits")]
        public double MaxDrawdownPercent { get; set; }
        #endregion
    }
}
