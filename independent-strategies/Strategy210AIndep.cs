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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy210AIndep : Strategy
    {
        private const int AtrPeriod = 14;
        protected virtual double MinimumStopDistance { get { return 1.0; } }
        protected virtual int EntryQuantity { get { return 1; } }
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
                Name = "Strategy210AIndep";
                Description = "Independent ATS 210A flow replay candidate for a US Central platform clock.";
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

                Window = 8;
                LaminarRe = 99;
                TurbulentRe = 199;
                MinFlowAtr = 0.55;
                MaxFlowAtr = 1.5;
                StopAtrMult = 1;
                TargetAtrMult = 4;
                DailyLossLimit = 1000;
                MaxTradesPerDay = 6;
                StartTime = 93500;
                EndTime = 155500;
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
            if (!AllowEntry(displacement))
                return;

            // A qualifying attempt consumes a slot even when the historical target blocks it.
            entriesSubmittedToday++;
            if (HistoricalTargetBlocksEntry())
                return;

            string signal = displacement > 0 ? LongSignal : ShortSignal;
            double stopDistance = Math.Max(MinimumStopDistance, StopAtrMult * signalAtr);
            stopTicks = Math.Max(1, Math.Round(stopDistance / TickSize, MidpointRounding.AwayFromZero));
            targetTicks = Math.Max(1, Math.Round(TargetAtrMult * signalAtr / TickSize, MidpointRounding.AwayFromZero));
            SetStopLoss(signal, CalculationMode.Ticks, stopTicks, false);
            SetProfitTarget(signal, CalculationMode.Ticks, targetTicks);
            if (displacement > 0)
                EnterLong(EntryQuantity, signal);
            else
                EnterShort(EntryQuantity, signal);
        }

        protected virtual bool AllowEntry(double displacement)
        {
            return true;
        }

        private void SubmitFlowBreak(bool goingLong)
        {
            if (State == State.Historical && Position.Quantity == EntryQuantity)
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
