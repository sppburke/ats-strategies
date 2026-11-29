// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 60-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 60-minute bars, and set MinimumStopPoints = 0.2.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 210B (not the author's settings).
// Replica source: Strategy210BIndep.cs
// New settings (replica literal defaults):
//   AtrPeriod (14)
//   MinimumStopPoints (1.0)
//   MinimumStopTicks (1)
//   MinimumTargetTicks (1)

// Strategy210BIndep - independent NinjaTrader 8 source for ATS 210B (Ladder6).
// Specification sources (published or Analyzer-visible; no build internals were opened):
//   content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md
//   lines 92, 110-134, 160-169: close-to-close velocity, Reynolds flow, follow the flow,
//   NQ one-minute bars; the published comparison figure lists the bracket multiples.
//   Audit panel defaults and Analyzer settings from the 2026-11-17 Strategy210B runs.
//   Signal and fill conventions measured against the keyed trades with local NQ bars.
// See FINDINGS_R2.md for the native comparisons and historical replay.
// LaminarRe and TurbulentRe remain visible for panel parity. The default-window data
// did not identify their effect. Entries use the measured flow-activity band.

using System;
using System.Collections.Generic;
using System.Globalization;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy210BOptimized : Strategy
    {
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
        private HashSet<string> activeCalendarCells;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy210BOptimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 210B (not the author's settings). Independent ATS 210B flow replay candidate for a US Central platform clock.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 100;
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
                MinimumStopPoints = 1.0;
                MinimumStopTicks = 1;
                MinimumTargetTicks = 1;

                Window = 8;
                LaminarRe = 99;
                TurbulentRe = 198;
                MinFlowAtr = 0.55;
                MaxFlowAtr = 1.5;
                StopAtrMult = 1.5;
                TargetAtrMult = 6;
                DailyLossLimit = 1000;
                MaxTradesPerDay = 6;
                StartTime = 93500;
                EndTime = 155500;
                MaxPyramidContracts = 1;
                ReverseSignals = false;
                CalendarCells = string.Empty;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 60-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                AtrPeriod = 20; StopAtrMult = 2.25; TargetAtrMult = 9; DailyLossLimit = 50000000; StartTime = 20000;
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
                string[] cells = (CalendarCells ?? string.Empty).Split(
                    new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
                activeCalendarCells = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                foreach (string cell in cells)
                    activeCalendarCells.Add(cell.Trim());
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
            if (ReverseSignals)
                displacement = -displacement;
            MarketPosition position = Position.MarketPosition;
            if ((position == MarketPosition.Long && displacement < 0)
                || (position == MarketPosition.Short && displacement > 0))
            {
                SubmitFlowBreak(position == MarketPosition.Long);
                return;
            }

            if (Position.Quantity >= MaxPyramidContracts || displacement == 0)
                return;
            if (State == State.Historical && Bars.IsLastBarOfSession)
                return;
            int hhmmss = ToTime(time);
            if (hhmmss < StartTime || hhmmss > EndTime || entriesSubmittedToday >= MaxTradesPerDay
                || cumulative - realizedAtStart <= -DailyLossLimit
                || (activeCalendarCells.Count != 0
                    && !activeCalendarCells.Contains(time.DayOfWeek + ":" + time.ToString("HH", CultureInfo.InvariantCulture))))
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
            if (position == MarketPosition.Flat && HistoricalTargetBlocksEntry())
                return;

            string signal = displacement > 0 ? LongSignal : ShortSignal;
            if (position == MarketPosition.Flat)
            {
                double stopDistance = Math.Max(MinimumStopPoints, StopAtrMult * signalAtr);
                stopTicks = Math.Max(MinimumStopTicks, Math.Round(stopDistance / TickSize, MidpointRounding.AwayFromZero));
                targetTicks = Math.Max(MinimumTargetTicks, Math.Round(TargetAtrMult * signalAtr / TickSize, MidpointRounding.AwayFromZero));
                SetStopLoss(signal, CalculationMode.Ticks, stopTicks, false);
                SetProfitTarget(signal, CalculationMode.Ticks, targetTicks);
            }
            if (displacement > 0)
                EnterLong(1, signal);
            else
                EnterShort(1, signal);
        }

        private void SubmitFlowBreak(bool goingLong)
        {
            if (State == State.Historical && Position.Quantity == 1)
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

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxPyramidContracts", GroupName = "Parameters", Order = 11, Description = "Total position cap. Settings above the audited default of one use the independent add rule.")]
        public int MaxPyramidContracts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ReverseSignals", GroupName = "Parameters", Order = 12, Description = "Reverse the measured directional signal. The audited default is false.")]
        public bool ReverseSignals { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "CalendarCells", GroupName = "Parameters", Order = 13, Description = "Independent syntax: comma-separated weekday and Central hour, such as Monday:09,Tuesday:10.")]
        public string CalendarCells { get; set; }
    }
}
