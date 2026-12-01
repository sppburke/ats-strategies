// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 135-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 135-minute bars, and set StopLossTicks = 24, TakeProfitTicks = 32, DailyLossLimit = 250.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 3 Enhanced (February) (not the author's settings).
// Replica source: Strategy3EnhancedIndep.cs
// New settings and replica defaults:
//   SessionStartTime (default 20000)
//   FirstShortStartTime (default 40000)
//   BothDirectionsStartTime (default 83000)
//   SecondLongStartTime (default 120000)
//   SecondShortStartTime (default 140000)
//   SessionEndTime (default 160000)

using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy3EnhancedOptimized : Strategy
    {
        private const string LongSignal = "L";
        private const string ShortSignal = "S";
        private PFE efficiency;
        private DateTime tradingDate;
        private Order lastEntryOrder;
        private int entryCount;
        private int tradeCursor;
        private int consecutiveWins;
        private double grossProfit;
        private double grossLoss;
        private double dayStartNetProfit;
        private bool dailyLossHalted;
        private MarketPosition suppressedDirection;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy3EnhancedOptimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 3 Enhanced (February) (not the author's settings).";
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
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;
                IncludeCommission = false;
                SetOrderQuantity = SetOrderQuantity.Strategy;

                PFEPeriod = 14;
                PFESmoothing = 10;
                UseStopLoss = true;
                StopLossTicks = 40;
                UseTakeProfit = true;
                TakeProfitTicks = 80;
                MaxDailyTrades = 20;
                DailyLossLimit = 1000;
                UseSessionFilter = true;
                UseVolExpansionFilter = false;
                VolExpansionThreshold = 1.3;
                UseThinAirFilter = false;
                ThinAirPriceMoveMult = 1.2;
                ThinAirVolumeRatio = 0.8;
                UseTrendCompression = false;
                TrendCompPFEMin = 0.5;
                TrendCompATRMax = 1;
                UseStopCascade = false;
                CascadeBarRangeMult = 2;
                CascadeRetracementMin = 0.5;
                UseWinStreakPause = true;
                WinStreakPauseAfter = 3;
                ShowSessionBackground = true;
                ShowVolRegimeOnBars = true;
                ShowEntryArrows = true;
                ShowStatusOverlay = true;
                ShowColorLegend = true;
                ShowBarLabels = true;

                SessionStartTime = 20000;
                FirstShortStartTime = 40000;
                BothDirectionsStartTime = 83000;
                SecondLongStartTime = 120000;
                SecondShortStartTime = 140000;
                SessionEndTime = 160000;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 135-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StopLossTicks = 120; TakeProfitTicks = 160; MaxDailyTrades = 3; DailyLossLimit = 500; SessionStartTime = 10000;
                FirstShortStartTime = 50000; SecondLongStartTime = 110000; SessionEndTime = 150000;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
                if (UseStopLoss)
                    SetStopLoss(CalculationMode.Ticks, StopLossTicks);
                if (UseTakeProfit)
                    SetProfitTarget(CalculationMode.Ticks, TakeProfitTicks);
            }
            else if (State == State.DataLoaded)
            {
                efficiency = PFE(Close, PFEPeriod, PFESmoothing);
                tradingDate = DateTime.MinValue;
                lastEntryOrder = null;
                entryCount = 0;
                tradeCursor = 0;
                consecutiveWins = 0;
                grossProfit = 0;
                grossLoss = 0;
                dayStartNetProfit = 0;
                dailyLossHalted = false;
                suppressedDirection = MarketPosition.Flat;
            }
        }

        private void StartDate(DateTime time)
        {
            if (time.Date <= tradingDate)
                return;

            tradingDate = time.Date;
            entryCount = 0;
            dayStartNetProfit = grossProfit + grossLoss;
            dailyLossHalted = false;
            consecutiveWins = 0;
            suppressedDirection = MarketPosition.Flat;
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            Order order = execution.Order;
            if (order == null || (order.Name != LongSignal && order.Name != ShortSignal)
                || ReferenceEquals(order, lastEntryOrder))
                return;

            StartDate(time);
            if (time.Date == tradingDate)
                entryCount++;
            lastEntryOrder = order;
        }

        private void ReadClosedTrades(DateTime barTime, MarketPosition signal, bool sessionAllows)
        {
            var trades = SystemPerformance.AllTrades;
            Trade reversal = null;
            Trade sameBarStop = null;
            while (tradeCursor < trades.Count)
            {
                var trade = trades[tradeCursor++];
                double pnl = trade.ProfitCurrency;
                if (pnl > 0)
                    grossProfit += pnl;
                else
                    grossLoss += pnl;

                if (trade.Exit.Time.Date < tradingDate)
                {
                    // A closed trade first exposed after the date reset belongs to the baseline.
                    dayStartNetProfit = grossProfit + grossLoss;
                    continue;
                }

                if (State == State.Realtime)
                    consecutiveWins = pnl > 0 ? consecutiveWins + 1 : 0;
                else if (UseTakeProfit && trade.Exit.Time == barTime)
                {
                    if (trade.Exit.Name == "Close position")
                        reversal = trade;
                    else if (trade.Exit.Name == "Stop loss" && trade.Entry.Time == barTime)
                        sameBarStop = trade;
                }
            }

            // Measure the day against the prior net of lifetime winners and losers.
            // Once tripped, the halt lasts through the date even if an open trade recovers.
            if ((grossProfit + grossLoss) - dayStartNetProfit <= -DailyLossLimit)
                dailyLossHalted = true;

            if (!sessionAllows || reversal == null || sameBarStop == null
                || reversal.Entry.Name == sameBarStop.Entry.Name)
                return;

            // Compare order levels on the instrument's tick grid. The new stop fills
            // on touch. An old target at that price needs penetration to compete.
            bool oldLong = reversal.Entry.Name == LongSignal;
            int direction = oldLong ? 1 : -1;
            double oldEntry = direction * Math.Round(reversal.Entry.Price / TickSize);
            double oldTarget = oldEntry + TakeProfitTicks;
            double favorable = direction * Math.Round((oldLong ? High[0] : Low[0]) / TickSize);
            if (favorable <= oldTarget)
                return;

            double adverse = direction * Math.Round((oldLong ? Low[0] : High[0]) / TickSize);
            double newStop = direction * Math.Round(sameBarStop.Exit.Price / TickSize);
            bool oldStopReachable = adverse <= oldEntry - StopLossTicks;
            if (oldStopReachable || oldTarget >= newStop)
                suppressedDirection = signal;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(1, BarsRequiredToTrade))
                return;

            DateTime barTime = Time[0];
            StartDate(barTime);
            bool longSignal = IsRising(efficiency);
            MarketPosition signal = longSignal ? MarketPosition.Long : MarketPosition.Short;
            bool sessionAllows = !UseSessionFilter || SessionAllows(ToTime(barTime), longSignal);
            ReadClosedTrades(barTime, signal, sessionAllows);

            if (!sessionAllows || Position.MarketPosition == signal
                || (State == State.Historical && suppressedDirection == signal)
                || entryCount >= MaxDailyTrades || dailyLossHalted
                || (UseWinStreakPause && consecutiveWins >= WinStreakPauseAfter))
                return;

            suppressedDirection = MarketPosition.Flat;
            if (longSignal)
                EnterLong(DefaultQuantity, LongSignal);
            else
                EnterShort(DefaultQuantity, ShortSignal);
        }

        private bool SessionAllows(int time, bool longSignal)
        {
            if (time < SessionStartTime || time >= SessionEndTime)
                return false;
            if (time < FirstShortStartTime)
                return longSignal;
            if (time < BothDirectionsStartTime)
                return !longSignal;
            if (time < SecondLongStartTime)
                return true;
            if (time < SecondShortStartTime)
                return longSignal;
            return !longSignal;
        }

        #region Parameters

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PFEPeriod", Order = 1, GroupName = "PFE")]
        public int PFEPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PFESmoothing", Order = 2, GroupName = "PFE")]
        public int PFESmoothing { get; set; }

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
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 5, GroupName = "Risk")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "DailyLossLimit", Order = 6, GroupName = "Risk")]
        public double DailyLossLimit { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseWinStreakPause", Order = 7, GroupName = "Risk")]
        public bool UseWinStreakPause { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "WinStreakPauseAfter", Order = 8, GroupName = "Risk")]
        public int WinStreakPauseAfter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSessionFilter", Order = 1, GroupName = "Sessions")]
        public bool UseSessionFilter { get; set; }

        // The audited defaults leave the four optional filters off. The post describes their
        // behavior qualitatively. Keep their fields available for existing panel presets.
        [NinjaScriptProperty]
        [Description("Archived setting. This edition implements the audited filters-off rule.")]
        [Display(Name = "UseVolExpansionFilter", Order = 1, GroupName = "Regime settings")]
        public bool UseVolExpansionFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "VolExpansionThreshold", Order = 2, GroupName = "Regime settings")]
        public double VolExpansionThreshold { get; set; }

        [NinjaScriptProperty]
        [Description("Archived setting. This edition implements the audited filters-off rule.")]
        [Display(Name = "UseThinAirFilter", Order = 3, GroupName = "Regime settings")]
        public bool UseThinAirFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ThinAirPriceMoveMult", Order = 4, GroupName = "Regime settings")]
        public double ThinAirPriceMoveMult { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ThinAirVolumeRatio", Order = 5, GroupName = "Regime settings")]
        public double ThinAirVolumeRatio { get; set; }

        [NinjaScriptProperty]
        [Description("Archived setting. This edition implements the audited filters-off rule.")]
        [Display(Name = "UseTrendCompression", Order = 6, GroupName = "Regime settings")]
        public bool UseTrendCompression { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TrendCompPFEMin", Order = 7, GroupName = "Regime settings")]
        public double TrendCompPFEMin { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TrendCompATRMax", Order = 8, GroupName = "Regime settings")]
        public double TrendCompATRMax { get; set; }

        [NinjaScriptProperty]
        [Description("Archived setting. This edition implements the audited filters-off rule.")]
        [Display(Name = "UseStopCascade", Order = 9, GroupName = "Regime settings")]
        public bool UseStopCascade { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "CascadeBarRangeMult", Order = 10, GroupName = "Regime settings")]
        public double CascadeBarRangeMult { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "CascadeRetracementMin", Order = 11, GroupName = "Regime settings")]
        public double CascadeRetracementMin { get; set; }

        // These properties preserve the chart panel fields. Trade replay uses NT's execution markers.
        [NinjaScriptProperty]
        [Display(Name = "ShowSessionBackground", Order = 1, GroupName = "Chart settings")]
        public bool ShowSessionBackground { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowVolRegimeOnBars", Order = 2, GroupName = "Chart settings")]
        public bool ShowVolRegimeOnBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowEntryArrows", Order = 3, GroupName = "Chart settings")]
        public bool ShowEntryArrows { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowStatusOverlay", Order = 4, GroupName = "Chart settings")]
        public bool ShowStatusOverlay { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowColorLegend", Order = 5, GroupName = "Chart settings")]
        public bool ShowColorLegend { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowBarLabels", Order = 6, GroupName = "Chart settings")]
        public bool ShowBarLabels { get; set; }


        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionStartTime", Order = 1, GroupName = "0. Optimized version")]
        public int SessionStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "FirstShortStartTime", Order = 2, GroupName = "0. Optimized version")]
        public int FirstShortStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "BothDirectionsStartTime", Order = 3, GroupName = "0. Optimized version")]
        public int BothDirectionsStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SecondLongStartTime", Order = 4, GroupName = "0. Optimized version")]
        public int SecondLongStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SecondShortStartTime", Order = 5, GroupName = "0. Optimized version")]
        public int SecondShortStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "SessionEndTime", Order = 6, GroupName = "0. Optimized version")]
        public int SessionEndTime { get; set; }
        #endregion
    }
}
