// Independent ATS Strategy 131 candidate.
// FINDINGS_R4.md records the matched probes and the residual delta-disabled entries.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public enum Strategy131Direction
    {
        Both,
        Long,
        Short
    }

    public class Strategy131Indep : Strategy
    {
        private const string LongEntry = "FMA_Long";
        private const string ShortEntry = "FMA_Short";
        private const string LongReversal = "FMA_RevExitLong";
        private const string ShortReversal = "FMA_RevExitShort";
        private const string WindowExit = "FMA_WinClose";

        private Series<double> rawForce;
        private EMA force;
        private MACD macd;
        private ADX adx;
        private bool hasWindowClose;
        private double lastWindowClose;
        private double windowDelta;
        private MarketPosition trackedPosition;
        private bool trailArmed;
        private double bestExtreme;
        private double stopPrice;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy131Indep";
                Description = "Independent Force, MACD and ADX strategy for the ATS 131 overnight window.";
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
                BarsRequiredToTrade = 40;
                IsInstantiatedOnEachOptimizationIteration = true;

                EnableTimeFilter = true;
                StartTime = 213000;
                EndTime = 13000;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = Strategy131Direction.Both;
                InitialStopTicks = 200;
                TrailTriggerTicks = 200;
                TrailDistanceTicks = 200;
                ForcePeriod = 14;
                MacdFast = 12;
                MacdSlow = 26;
                MacdSignal = 9;
                AdxPeriod = 14;
                AdxThreshold = 30;
                RequireOppositeDelta = true;
            }
            else if (State == State.DataLoaded)
            {
                rawForce = new Series<double>(this);
                force = EMA(rawForce, ForcePeriod);
                macd = MACD(MacdFast, MacdSlow, MacdSignal);
                adx = ADX(AdxPeriod);
                hasWindowClose = false;
                windowDelta = 0;
                trackedPosition = MarketPosition.Flat;
            }
        }

        protected override void OnBarUpdate()
        {
            rawForce[0] = CurrentBar == 0 ? 0.0 : (Close[0] - Close[1]) * Volume[0];
            force.Update();

            bool inside = InWindow(Time[0]);
            double laggedWindowDelta = windowDelta;
            if (inside)
            {
                // Only closes accepted by the clock feed this history. Keep
                // the previous observations across closed windows and sessions.
                if (hasWindowClose)
                    windowDelta = Close[0] - lastWindowClose;
                lastWindowClose = Close[0];
                hasWindowClose = true;
            }

            if (CurrentBar < Math.Max(BarsRequiredToTrade, 2))
                return;

            double forceSlope = force[1] - force[2];
            double macdLevel = macd[1];
            double macdSlope = macdLevel - macd[2];
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                ManagePosition(inside, forceSlope, macdSlope);
                return;
            }

            trackedPosition = MarketPosition.Flat;
            if (!inside || adx[1] < AdxThreshold)
                return;

            double impulse = Close[1] - Close[2];
            if (Direction != Strategy131Direction.Short
                && force[1] > 0 && forceSlope > 0 && macdLevel > 0 && macdSlope > 0
                && impulse > 0 && (!RequireOppositeDelta || laggedWindowDelta < 0))
            {
                SetStopLoss(LongEntry, CalculationMode.Ticks, InitialStopTicks, false);
                EnterLong(Quantity, LongEntry);
            }
            else if (Direction != Strategy131Direction.Long
                && force[1] < 0 && forceSlope < 0 && macdLevel < 0 && macdSlope < 0
                && impulse < 0 && (!RequireOppositeDelta || laggedWindowDelta > 0))
            {
                SetStopLoss(ShortEntry, CalculationMode.Ticks, InitialStopTicks, false);
                EnterShort(Quantity, ShortEntry);
            }
        }

        private bool InWindow(DateTime stamp)
        {
            if (!EnableTimeFilter || StartTime == EndTime)
                return true;

            int now = ToTime(stamp);
            return StartTime < EndTime
                ? now >= StartTime && now < EndTime
                : now >= StartTime || now < EndTime;
        }

        private void ManagePosition(bool inside, double forceSlope, double macdSlope)
        {
            MarketPosition marketPosition = Position.MarketPosition;
            bool isLong = marketPosition == MarketPosition.Long;
            bool windowExit = FlattenAtWindowEnd && !inside && InWindow(Time[1]);
            bool reversal = isLong
                ? forceSlope < 0 || macdSlope < 0
                : forceSlope > 0 || macdSlope > 0;
            if (windowExit || reversal)
            {
                if (isLong)
                    ExitLong(windowExit ? WindowExit : LongReversal, LongEntry);
                else
                    ExitShort(windowExit ? WindowExit : ShortReversal, ShortEntry);
                return;
            }

            double fillPrice = Position.AveragePrice;
            int side = isLong ? 1 : -1;
            if (trackedPosition != marketPosition)
            {
                trackedPosition = marketPosition;
                trailArmed = false;
                bestExtreme = fillPrice;
                stopPrice = fillPrice - side * InitialStopTicks * TickSize;
            }

            double favorableExtreme = isLong ? High[0] : Low[0];
            if ((favorableExtreme - bestExtreme) * side > 0)
                bestExtreme = favorableExtreme;

            if (!trailArmed)
                trailArmed = (Close[0] - fillPrice) * side >= TrailTriggerTicks * TickSize;
            if (!trailArmed)
                return;

            double proposed = Instrument.MasterInstrument.RoundToTickSize(
                bestExtreme - side * TrailDistanceTicks * TickSize);
            if ((proposed - stopPrice) * side <= 0)
                return;

            stopPrice = proposed;
            SetStopLoss(isLong ? LongEntry : ShortEntry, CalculationMode.Price, stopPrice, false);
        }

        #region Parameters
        [NinjaScriptProperty]
        [Display(Name = "EnableTimeFilter", GroupName = "Parameters", Order = 1)]
        public bool EnableTimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "StartTime", GroupName = "Parameters", Order = 2)]
        public int StartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "EndTime", GroupName = "Parameters", Order = 3)]
        public int EndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenAtWindowEnd", GroupName = "Parameters", Order = 4)]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", GroupName = "Parameters", Order = 5)]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Direction", GroupName = "Parameters", Order = 6)]
        public Strategy131Direction Direction { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "InitialStopTicks", GroupName = "Parameters", Order = 7)]
        public int InitialStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TrailTriggerTicks", GroupName = "Parameters", Order = 8)]
        public int TrailTriggerTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailDistanceTicks", GroupName = "Parameters", Order = 9)]
        public int TrailDistanceTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ForcePeriod", GroupName = "Parameters", Order = 10)]
        public int ForcePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdFast", GroupName = "Parameters", Order = 11)]
        public int MacdFast { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSlow", GroupName = "Parameters", Order = 12)]
        public int MacdSlow { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSignal", GroupName = "Parameters", Order = 13)]
        public int MacdSignal { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AdxPeriod", GroupName = "Parameters", Order = 14)]
        public int AdxPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "AdxThreshold", GroupName = "Parameters", Order = 15)]
        public double AdxThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "RequireOppositeDelta", GroupName = "Parameters", Order = 16)]
        public bool RequireOppositeDelta { get; set; }
        #endregion
    }
}
