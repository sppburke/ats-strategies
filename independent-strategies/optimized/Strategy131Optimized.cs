// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 16-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 16-minute bars, and set InitialStopTicks = 50, TrailTriggerTicks = 40, TrailDistanceTicks = 15.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 131 (not the author's settings).
// Replica source: Strategy131Indep.cs
// New settings (replica defaults):
//   ForceChangeBars (default 1)
//   SlopeComparisonBarsAgo (default 2)
//   ForceLevelThreshold (default 0.0)
//   ForceSlopeThreshold (default 0.0)
//   MacdLevelThreshold (default 0.0)
//   MacdSlopeThreshold (default 0.0)
//   ImpulseThresholdPoints (default 0.0)
//   OppositeDeltaThresholdPoints (default 0.0)
//   ForceReversalThreshold (default 0.0)
//   MacdReversalThreshold (default 0.0)

// Independent ATS Strategy 131 candidate.
// FINDINGS_R4.md records the matched probes and the residual delta-disabled entries.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public enum Strategy131Direction
    {
        Both,
        Long,
        Short
    }

    public class Strategy131Optimized : Strategy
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
                Name = "Strategy131Optimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 131 (not the author's settings).";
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

                ForceChangeBars = 1;
                SlopeComparisonBarsAgo = 2;
                ForceLevelThreshold = 0.0;
                ForceSlopeThreshold = 0.0;
                MacdLevelThreshold = 0.0;
                MacdSlopeThreshold = 0.0;
                ImpulseThresholdPoints = 0.0;
                OppositeDeltaThresholdPoints = 0.0;
                ForceReversalThreshold = 0.0;
                MacdReversalThreshold = 0.0;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 16-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StartTime = 83000; EndTime = 223000; FlattenAtWindowEnd = false; InitialStopTicks = 250; TrailDistanceTicks = 75;
                ForceChangeBars = 2; SlopeComparisonBarsAgo = 5;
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
            rawForce[0] = CurrentBar < ForceChangeBars ? 0.0 : (Close[0] - Close[ForceChangeBars]) * Volume[0];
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

            if (CurrentBar < Math.Max(BarsRequiredToTrade, SlopeComparisonBarsAgo))
                return;

            double forceSlope = force[1] - force[SlopeComparisonBarsAgo];
            double macdLevel = macd[1];
            double macdSlope = macdLevel - macd[SlopeComparisonBarsAgo];
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                ManagePosition(inside, forceSlope, macdSlope);
                return;
            }

            trackedPosition = MarketPosition.Flat;
            if (!inside || adx[1] < AdxThreshold)
                return;

            double impulse = Close[1] - Close[SlopeComparisonBarsAgo];
            if (Direction != Strategy131Direction.Short
                && force[1] > ForceLevelThreshold && forceSlope > ForceSlopeThreshold
                && macdLevel > MacdLevelThreshold && macdSlope > MacdSlopeThreshold
                && impulse > ImpulseThresholdPoints
                && (!RequireOppositeDelta || laggedWindowDelta < -OppositeDeltaThresholdPoints))
            {
                SetStopLoss(LongEntry, CalculationMode.Ticks, InitialStopTicks, false);
                EnterLong(Quantity, LongEntry);
            }
            else if (Direction != Strategy131Direction.Long
                && force[1] < -ForceLevelThreshold && forceSlope < -ForceSlopeThreshold
                && macdLevel < -MacdLevelThreshold && macdSlope < -MacdSlopeThreshold
                && impulse < -ImpulseThresholdPoints
                && (!RequireOppositeDelta || laggedWindowDelta > OppositeDeltaThresholdPoints))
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
                ? forceSlope < -ForceReversalThreshold || macdSlope < -MacdReversalThreshold
                : forceSlope > ForceReversalThreshold || macdSlope > MacdReversalThreshold;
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

        [NinjaScriptProperty]
        [Range(1, 255)]
        [Display(Name = "ForceChangeBars", Order = 1, GroupName = "0. Optimized version")]
        public int ForceChangeBars { get; set; }

        [NinjaScriptProperty]
        [Range(2, 255)]
        [Display(Name = "SlopeComparisonBarsAgo", Order = 2, GroupName = "0. Optimized version")]
        public int SlopeComparisonBarsAgo { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ForceLevelThreshold", Order = 3, GroupName = "0. Optimized version")]
        public double ForceLevelThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ForceSlopeThreshold", Order = 4, GroupName = "0. Optimized version")]
        public double ForceSlopeThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MacdLevelThreshold", Order = 5, GroupName = "0. Optimized version")]
        public double MacdLevelThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MacdSlopeThreshold", Order = 6, GroupName = "0. Optimized version")]
        public double MacdSlopeThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ImpulseThresholdPoints", Order = 7, GroupName = "0. Optimized version")]
        public double ImpulseThresholdPoints { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "OppositeDeltaThresholdPoints", Order = 8, GroupName = "0. Optimized version")]
        public double OppositeDeltaThresholdPoints { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ForceReversalThreshold", Order = 9, GroupName = "0. Optimized version")]
        public double ForceReversalThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MacdReversalThreshold", Order = 10, GroupName = "0. Optimized version")]
        public double MacdReversalThreshold { get; set; }

        #endregion
    }
}
