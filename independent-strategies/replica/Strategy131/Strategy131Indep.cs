// Independent ATS Strategy 131 candidate for Minute and minute-based Volumetric bars.
// FINDINGS_R3.md records the tested entry readings and the remaining extra trades.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.BarsTypes;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public enum Strategy131Direction
    {
        Both,
        LongOnly,
        ShortOnly
    }

    public class Strategy131Indep : Strategy
    {
        private const string LongEntry = "FMA_Long";
        private const string ShortEntry = "FMA_Short";
        private const string LongReversal = "FMA_RevExitLong";
        private const string ShortReversal = "FMA_RevExitShort";

        private Series<double> rawForce;
        private EMA force;
        private MACD macd;
        private ADX adx;
        private VolumetricBarsType volumetric;
        private MarketPosition trackedPosition;
        private double bestClose;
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
                volumetric = Bars.BarsSeries.BarsType as VolumetricBarsType;
                trackedPosition = MarketPosition.Flat;
            }
        }

        protected override void OnBarUpdate()
        {
            rawForce[0] = CurrentBar == 0 ? 0.0 : (Close[0] - Close[1]) * Volume[0];
            force.Update();

            if (CurrentBar < Math.Max(BarsRequiredToTrade, 2))
                return;

            double forceSlope = force[1] - force[2];
            bool inside = InWindow(Time[0]);
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                ManagePosition(inside, forceSlope);
                return;
            }

            trackedPosition = MarketPosition.Flat;
            if (!inside || !EntryWindowAllows() || adx[1] < AdxThreshold)
                return;

            double macdLevel = macd[1];
            double macdSlope = macdLevel - macd[2];
            double impulse = Close[1] - Close[2];
            if (Direction != Strategy131Direction.ShortOnly
                && force[1] > 0 && forceSlope > 0 && macdLevel > 0 && macdSlope > 0
                && impulse > 0 && AllowsDelta(1))
            {
                SetStopLoss(LongEntry, CalculationMode.Ticks, InitialStopTicks, false);
                EnterLong(Quantity, LongEntry);
            }
            else if (Direction != Strategy131Direction.LongOnly
                && force[1] < 0 && forceSlope < 0 && macdLevel < 0 && macdSlope < 0
                && impulse < 0 && AllowsDelta(-1))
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

        private bool EntryWindowAllows()
        {
            if (!EnableTimeFilter || StartTime == EndTime)
                return true;

            bool minute = BarsPeriod.BarsPeriodType == BarsPeriodType.Minute;
            bool volumetricMinute = volumetric != null
                && BarsPeriod.BaseBarsPeriodType == BarsPeriodType.Minute;
            if (!minute && !volumetricMinute)
                return true;

            // Use the base minute interval for Volumetric. Value is ticks per level there.
            int minutes = volumetricMinute ? BarsPeriod.BaseBarsPeriodValue : BarsPeriod.Value;
            TimeSpan period = TimeSpan.FromMinutes(minutes);
            if (Time[0] - Time[1] != period)
                return false;

            return !InWindow(Time[1])
                || (Time[1] - Time[2] == period && !InWindow(Time[2]));
        }

        private bool AllowsDelta(int side)
        {
            if (!RequireOppositeDelta || volumetric == null)
                return true;

            if (BarsPeriod.BaseBarsPeriodType != BarsPeriodType.Minute)
            {
                long setupDelta = volumetric.Volumes[CurrentBar - 1].BarDelta;
                return side > 0 ? setupDelta < 0 : setupDelta > 0;
            }

            // A partial reading consistent with the observed entries. On the
            // submission bar, require running delta to have reached the opposite sign.
            var delta = volumetric.Volumes[CurrentBar];
            return side > 0 ? delta.MinSeenDelta < 0 : delta.MaxSeenDelta > 0;
        }

        private void ManagePosition(bool inside, double forceSlope)
        {
            MarketPosition marketPosition = Position.MarketPosition;
            bool isLong = marketPosition == MarketPosition.Long;
            bool windowExit = FlattenAtWindowEnd && !inside && InWindow(Time[1]);
            bool reversal = isLong ? forceSlope < 0 : forceSlope > 0;
            if (windowExit || reversal)
            {
                if (isLong)
                    ExitLong(windowExit ? "FMA_WindowExitLong" : LongReversal, LongEntry);
                else
                    ExitShort(windowExit ? "FMA_WindowExitShort" : ShortReversal, ShortEntry);
                return;
            }

            double fillPrice = Position.AveragePrice;
            int side = isLong ? 1 : -1;
            if (trackedPosition != marketPosition)
            {
                trackedPosition = marketPosition;
                bestClose = fillPrice;
                stopPrice = fillPrice - side * InitialStopTicks * TickSize;
            }

            if ((Close[0] - bestClose) * side > 0)
                bestClose = Close[0];

            if ((bestClose - fillPrice) * side < TrailTriggerTicks * TickSize)
                return;

            double proposed = Instrument.MasterInstrument.RoundToTickSize(
                bestClose - side * TrailDistanceTicks * TickSize);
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
