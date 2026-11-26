// Strategy112Indep - independent partial reconstruction of the April 2026 ATS Strategy 112 (108v2).
//
// Specification: author's Strategy 112 post (2026-04-22, lines 146-155, 169-187), Strategy 108
// predecessor post (2026-03-27, lines 100-117) and open Strategy108.cs (execution and feature
// definitions), and the UI-visible parameter panel. Comparison uses the two saved keyed Analyzer
// trade exports, the changed panel probes and both NinjaTrader bar dumps.
//
// Standard NT8 indicators only. FINDINGS_R5.md records the formulas and replay results.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy112Indep : Strategy
    {
        private const string LongSignal = "PolarLong";
        private const string ShortSignal = "PolarShort";
        private const string SessionCloseSignal = "Exit on session close";

        private Series<double> ranges;
        private Series<double> trueRanges;
        private Series<double> bodySigns;
        private Series<double> magnitude;
        private Series<double> direction;
        private SMA atr;
        private SMA averageAtr;
        private SMA averageRange;
        private SMA averageVolume;
        private SMA averageObv;
        private SMA regime;
        private SMA barStructure;
        private EMA smoothDirection;
        private EMA smoothMagnitude;
        private OBV obv;
        private int firstEligibleBar;
        private int processedTrades;
        private int lastLossBar;
        private bool historicalSessionExit;
        private DateTime entryDate;
        private DateTime entryTime;
        private Order lastEntryOrder;
        private int entriesToday;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy112Indep";
                Description = "Independent approximation of the April 2026 ATS Strategy 112 compression coordinates and managed execution.";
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
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;

                CompressionLookback = 50;
                CompressionThreshold = 0.4;
                ATRLookback = 14;
                ATRAvgLookback = 50;
                VolumeLookback = 20;
                ROCPeriod = 20;
                OBVSmaPeriod = 100;
                BarStructureLookback = 5;
                MagnitudeThreshold = 0.3;
                DirectionThreshold = 0.2;
                AdaptiveEnabled = false;
                AdaptiveWindow = 20;
                AdaptiveMinWinRate = 0.3;
                EnableRotation = false;
                RotationWindow = 50;
                ErrorCorrectionMode = false;
                ErrorBufferSize = 30;
                StateSmoothBars = 5;
                EnableLongs = true;
                EnableShorts = true;
                LongStopTicks = 25;
                ShortStopTicks = 50;
                LongLimitOffsetTicks = 12;
                ShortLimitOffsetTicks = 6;
                LongCancelBars = 10;
                ShortCancelBars = 3;
                MaxHoldMinutes = 240;
                BreakevenMinutes = 0;
                Contracts = 1;
                MaxDailyTrades = 100;
                ProfitTargetTicks = 330;
                BreakevenAtMFETicks = 0;
                CooldownBarsAfterLoss = 10;
                EnableSessionFilter = false;
                SessionStartHour = 13;
                SessionEndHour = 17;
                EnableRegimeFilter = true;
                RegimePeriod = 500;
                RegimeTrendFollow = false;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                ranges = new Series<double>(this, MaximumBarsLookBack.Infinite);
                trueRanges = new Series<double>(this, MaximumBarsLookBack.Infinite);
                bodySigns = new Series<double>(this, MaximumBarsLookBack.Infinite);
                magnitude = new Series<double>(this, MaximumBarsLookBack.Infinite);
                direction = new Series<double>(this, MaximumBarsLookBack.Infinite);

                atr = SMA(trueRanges, ATRLookback);
                averageAtr = SMA(atr, ATRAvgLookback);
                averageRange = SMA(ranges, CompressionLookback);
                averageVolume = SMA(Volume, VolumeLookback);
                obv = OBV();
                averageObv = SMA(obv, OBVSmaPeriod);
                regime = SMA(Close, RegimePeriod);
                barStructure = SMA(bodySigns, BarStructureLookback);
                smoothDirection = EMA(direction, StateSmoothBars);
                smoothMagnitude = EMA(magnitude, StateSmoothBars);

                int coordinateLookback = Math.Max(CompressionLookback, ATRLookback);
                coordinateLookback = Math.Max(coordinateLookback, ATRAvgLookback);
                coordinateLookback = Math.Max(coordinateLookback, VolumeLookback);
                coordinateLookback = Math.Max(coordinateLookback, ROCPeriod);
                coordinateLookback = Math.Max(coordinateLookback, OBVSmaPeriod);
                coordinateLookback = Math.Max(coordinateLookback, BarStructureLookback);
                coordinateLookback = Math.Max(coordinateLookback, StateSmoothBars);
                firstEligibleBar = (int)Math.Min(int.MaxValue, (long)coordinateLookback + BarsRequiredToTrade);
                processedTrades = 0;
                lastLossBar = -1;
                historicalSessionExit = false;
                entryDate = DateTime.MinValue;
                entryTime = DateTime.MinValue;
                lastEntryOrder = null;
                entriesToday = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;

            UpdateClosedTrades();

            // Advance custom series from bar zero even while entry is gated or a position is open.
            ranges[0] = High[0] - Low[0];
            int prior = Math.Min(CurrentBar, 1);
            double previousClose = CurrentBar == 0 ? Open[0] : Close[1];
            trueRanges[0] = Math.Max(ranges[0], Math.Max(Math.Abs(High[0] - previousClose),
                Math.Abs(Low[0] - previousClose)));

            double rangeMean = averageRange[0];
            double rangeRatio = rangeMean > 0 ? ranges[0] / rangeMean : 1.0;
            double compression = Math.Sqrt(Math.Max(0.0, 1.0 - rangeRatio / CompressionThreshold));

            double atrMean = averageAtr[0];
            double atrExpansion = atrMean > 0 ? Math.Sqrt(Math.Max(0.0, atr[0] / atrMean - 1.0)) : 0.0;
            double volumeMean = averageVolume[0];
            double volumeSurge = volumeMean > 0 ? Math.Min(1.0, Math.Max(0.0, Volume[0] / volumeMean - 1.0)) : 0.0;
            magnitude[0] = Math.Min(1.0, 0.1 * compression + 0.2 * atrExpansion + 0.7 * volumeSurge);

            double referenceClose = Close[Math.Min(CurrentBar, ROCPeriod)];
            double roc = referenceClose > 0 ? 100.0 * (Close[0] - referenceClose) / referenceClose : 0.0;
            roc = Math.Max(-1.0, Math.Min(1.0, roc));
            bodySigns[0] = Math.Sign(Close[0] - Open[0]);
            double flow = Math.Sign(obv[0] - averageObv[0]);
            direction[0] = 0.5 * roc + 0.3 * flow + 0.2 * barStructure[0];
            double energy = smoothMagnitude[0];
            double signedDirection = smoothDirection[0];

            if (Position.MarketPosition != MarketPosition.Flat)
            {
                CheckTimeBreakeven();
                return;
            }

            if (CurrentBar < firstEligibleBar || Bars.IsLastBarOfSession
                || (State == State.Historical && historicalSessionExit))
                return;
            if (lastLossBar >= 0 && CurrentBar - lastLossBar < CooldownBarsAfterLoss)
                return;
            if (entryDate == Time[0].Date && entriesToday >= MaxDailyTrades)
                return;
            if (EnableSessionFilter && !InSessionWindow(Time[0].Hour))
                return;
            if (energy <= MagnitudeThreshold || energy <= smoothMagnitude[prior]
                || Math.Abs(signedDirection) <= DirectionThreshold)
                return;

            bool isLong = signedDirection > 0;
            if (EnableRegimeFilter && CurrentBar >= RegimePeriod)
            {
                double gap = Close[0] - regime[0];
                if (gap == 0 || (gap > 0) != (isLong == RegimeTrendFollow))
                    return;
            }

            // The managed limit is called once for the current decision. It receives another bar of
            // life only when the next decision supplies a fresh quote, like the open predecessor.
            if (isLong && EnableLongs)
            {
                SetStopLoss(LongSignal, CalculationMode.Ticks, LongStopTicks, false);
                if (ProfitTargetTicks > 0)
                    SetProfitTarget(LongSignal, CalculationMode.Ticks, ProfitTargetTicks);
                if (LongLimitOffsetTicks > 0)
                    EnterLongLimit(Contracts, Close[0] - LongLimitOffsetTicks * TickSize, LongSignal);
                else
                    EnterLong(Contracts, LongSignal);
            }
            else if (!isLong && EnableShorts)
            {
                SetStopLoss(ShortSignal, CalculationMode.Ticks, ShortStopTicks, false);
                if (ProfitTargetTicks > 0)
                    SetProfitTarget(ShortSignal, CalculationMode.Ticks, ProfitTargetTicks);
                if (ShortLimitOffsetTicks > 0)
                    EnterShortLimit(Contracts, Close[0] + ShortLimitOffsetTicks * TickSize, ShortSignal);
                else
                    EnterShort(Contracts, ShortSignal);
            }
        }

        private void UpdateClosedTrades()
        {
            var trades = SystemPerformance.AllTrades;
            while (processedTrades < trades.Count)
            {
                Trade trade = trades[processedTrades++];
                if (trade.ProfitCurrency < 0)
                {
                    int exitBar = Bars.GetBar(trade.Exit.Time);
                    lastLossBar = exitBar >= 0 ? Math.Min(CurrentBar, exitBar) : CurrentBar;
                }

                if (State == State.Historical && trade.Exit.Name == SessionCloseSignal)
                    historicalSessionExit = true;
            }
        }

        private bool InSessionWindow(int hour)
        {
            if (SessionStartHour < SessionEndHour)
                return hour >= SessionStartHour && hour < SessionEndHour;
            return hour >= SessionStartHour || hour < SessionEndHour;
        }

        private void CheckTimeBreakeven()
        {
            if (BreakevenMinutes == 0 || entryTime == DateTime.MinValue
                || (Time[0] - entryTime).TotalMinutes < BreakevenMinutes)
                return;

            if (Position.MarketPosition == MarketPosition.Long && Close[0] <= Position.AveragePrice)
                ExitLong("BEExit", LongSignal);
            else if (Position.MarketPosition == MarketPosition.Short && Close[0] >= Position.AveragePrice)
                ExitShort("BEExit", ShortSignal);
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            Order order = execution.Order;
            if (order == null || (order.Name != LongSignal && order.Name != ShortSignal)
                || order == lastEntryOrder)
                return;

            lastEntryOrder = order;
            entryTime = time;
            if (entryDate != time.Date)
            {
                entryDate = time.Date;
                entriesToday = 0;
            }
            entriesToday++;
        }

        #region Parameters
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CompressionLookback", Order = 1, GroupName = "Parameters")]
        public int CompressionLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0.05, 1.0)]
        [Display(Name = "CompressionThreshold", Order = 2, GroupName = "Parameters")]
        public double CompressionThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ATRLookback", Order = 3, GroupName = "Parameters")]
        public int ATRLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ATRAvgLookback", Order = 4, GroupName = "Parameters")]
        public int ATRAvgLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VolumeLookback", Order = 5, GroupName = "Parameters")]
        public int VolumeLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ROCPeriod", Order = 6, GroupName = "Parameters")]
        public int ROCPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "OBVSmaPeriod", Order = 7, GroupName = "Parameters")]
        public int OBVSmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BarStructureLookback", Order = 8, GroupName = "Parameters")]
        public int BarStructureLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "MagnitudeThreshold", Order = 9, GroupName = "Parameters")]
        public double MagnitudeThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 1.0)]
        [Display(Name = "DirectionThreshold", Order = 10, GroupName = "Parameters")]
        public double DirectionThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AdaptiveEnabled", Description = "Panel field. The independent does not implement this option.", Order = 11, GroupName = "Parameters")]
        public bool AdaptiveEnabled { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AdaptiveWindow", Description = "Panel field. The independent does not implement this option.", Order = 12, GroupName = "Parameters")]
        public int AdaptiveWindow { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "AdaptiveMinWinRate", Description = "Panel field. The independent does not implement this option.", Order = 13, GroupName = "Parameters")]
        public double AdaptiveMinWinRate { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableRotation", Description = "Panel field. The independent does not implement this option.", Order = 14, GroupName = "Parameters")]
        public bool EnableRotation { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RotationWindow", Description = "Panel field. The independent does not implement this option.", Order = 15, GroupName = "Parameters")]
        public int RotationWindow { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ErrorCorrectionMode", Description = "Panel field. The independent does not implement this option.", Order = 16, GroupName = "Parameters")]
        public bool ErrorCorrectionMode { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ErrorBufferSize", Description = "Panel field. The independent does not implement this option.", Order = 17, GroupName = "Parameters")]
        public int ErrorBufferSize { get; set; }

        [NinjaScriptProperty]
        [Range(2, int.MaxValue)]
        [Display(Name = "StateSmoothBars", Order = 18, GroupName = "Parameters")]
        public int StateSmoothBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableLongs", Order = 19, GroupName = "Parameters")]
        public bool EnableLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableShorts", Order = 20, GroupName = "Parameters")]
        public bool EnableShorts { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LongStopTicks", Order = 21, GroupName = "Parameters")]
        public int LongStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ShortStopTicks", Order = 22, GroupName = "Parameters")]
        public int ShortStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "LongLimitOffsetTicks", Order = 23, GroupName = "Parameters")]
        public int LongLimitOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ShortLimitOffsetTicks", Order = 24, GroupName = "Parameters")]
        public int ShortLimitOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LongCancelBars", Description = "Panel field. The independent uses next-bar managed limits.", Order = 25, GroupName = "Parameters")]
        public int LongCancelBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ShortCancelBars", Description = "Panel field. The independent uses next-bar managed limits.", Order = 26, GroupName = "Parameters")]
        public int ShortCancelBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxHoldMinutes", Description = "Panel field. Forced duration exit is inactive in the measured reading.", Order = 27, GroupName = "Parameters")]
        public int MaxHoldMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "BreakevenMinutes", Order = 28, GroupName = "Parameters")]
        public int BreakevenMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Contracts", Order = 29, GroupName = "Parameters")]
        public int Contracts { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 30, GroupName = "Parameters")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ProfitTargetTicks", Order = 31, GroupName = "Parameters")]
        public int ProfitTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "BreakevenAtMFETicks", Description = "Panel field. The independent does not implement this option.", Order = 32, GroupName = "Parameters")]
        public int BreakevenAtMFETicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "CooldownBarsAfterLoss", Order = 33, GroupName = "Parameters")]
        public int CooldownBarsAfterLoss { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableSessionFilter", Order = 34, GroupName = "Parameters")]
        public bool EnableSessionFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionStartHour", Order = 35, GroupName = "Parameters")]
        public int SessionStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 24)]
        [Display(Name = "SessionEndHour", Order = 36, GroupName = "Parameters")]
        public int SessionEndHour { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableRegimeFilter", Order = 37, GroupName = "Parameters")]
        public bool EnableRegimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RegimePeriod", Order = 38, GroupName = "Parameters")]
        public int RegimePeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "RegimeTrendFollow", Order = 39, GroupName = "Parameters")]
        public bool RegimeTrendFollow { get; set; }

        #endregion
    }
}
