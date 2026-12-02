// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 124-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 124-minute bars, and set LimitOffsetTicks = 1, StopOffsetTicks = 2, Target1Pct = 15.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 133 (not the author's settings).
// Replica source: Strategy133Indep.cs
// New settings (replica defaults):
//   IceBypassThresholdPct (default 100.0)

// Strategy133Indep — independent NinjaTrader 8 strategy for the July 2026 Strategy 133.
//
// Specification sources:
//   content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:62-69,89,115
//   Strategy133_Enhanced_LIC's Strategy Analyzer panel and trade exports, 2026-11-17
//   Analysis and fixed readings: Strategy133Indep.md and FINDINGS.md alongside this file.
//
// The strategy was written from the published material and Analyzer-visible behavior.
// No protected build internals were inspected. Bollinger is a standard NT8 indicator.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public enum Strategy133Direction
    {
        Both,
        LongOnly,
        ShortOnly
    }

    public class Strategy133Optimized : Strategy
    {
        private const string LongSignal = "IceLong";
        private const string ShortSignal = "IceShort";
        private const string MidBandSignal = "MidBandExit";
        private const string FlattenSignal = "Flatten";

        private Bollinger bollinger;
        private Series<double> bandwidth;
        private int iceBars;
        private int midExitBar = -2;
        private int midExitSide;
        private double midExitTarget;
        private int allowedSideAfterOverlap;
        private int sessionEntries;
        private double sessionStartingPnl;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy133Optimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 133 (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 50;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IncludeCommission = false;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                DefaultQuantity = 1;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                IsInstantiatedOnEachOptimizationIteration = true;

                Direction = Strategy133Direction.Both;
                BollingerPeriod = 20;
                BollingerStdDev = 1.5;
                BandwidthLookback = 100;
                IceThresholdPct = 100;
                UseKeltnerSqueeze = false;
                KeltnerPeriod = 20;
                KeltnerMultiplier = 1.5;
                IceMinBars = 1;
                UseKeltnerUpper = false;
                UseKeltnerLower = false;
                UseRSIFilter = false;
                RSIPeriod = 14;
                RSIOverbought = 70;
                RSIOversold = 30;
                UseDailyBias = false;
                UseFrostDepth = false;
                FrostATRPeriod = 14;
                FrostThreshold = 35;
                UseSonar = false;
                SonarLookback = 20;
                SonarMinPings = 2;
                UseIceIntegrity = false;
                IntegrityLookback = 8;
                UseWickFilter = false;
                MinWickPct = 40;
                TradingStartTime = 2145;
                TradingEndTime = 0;
                FlattenTime = 1500;
                UseSeasonalFilter = false;
                SeasonalThresholdPct = 40;
                OrderQuantity = 1;
                LimitOffsetTicks = 4;
                ReentryBars = 2;
                StopOffsetTicks = 16;
                Target1Pct = 40;
                UseMidBandExit = true;
                UseTrailOnRunner = false;
                TrailStopTicks = 16;
                MaxDailyLoss = 0;
                MaxDailyTrades = 0;
                ShowIceBackground = true;
                ShowHoleMarkers = true;
                ShowFillArrows = true;
                ShowBollingerBands = true;
                EnableAlerts = true;

                IceBypassThresholdPct = 100.0;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 124-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                TradingStartTime = 1145; TradingEndTime = 1600; FlattenTime = 1400; StopOffsetTicks = 8; Target1Pct = 75;
            }
            else if (State == State.Configure)
            {
                ValidateSupportedSettings();
                SetStopLoss(LongSignal, CalculationMode.Ticks, StopOffsetTicks, false);
                SetStopLoss(ShortSignal, CalculationMode.Ticks, StopOffsetTicks, false);
                SetProfitTarget(LongSignal, CalculationMode.Ticks, Target1Pct);
                SetProfitTarget(ShortSignal, CalculationMode.Ticks, Target1Pct);
            }
            else if (State == State.DataLoaded)
            {
                bollinger = Bollinger(BollingerStdDev, BollingerPeriod);
                bandwidth = new Series<double>(this, MaximumBarsLookBack.Infinite);
                if (ShowBollingerBands)
                    AddChartIndicator(bollinger);
            }
        }

        protected override void OnBarUpdate()
        {
            double middle = bollinger.Middle[0];
            bandwidth[0] = middle == 0 ? 0 : (bollinger.Upper[0] - bollinger.Lower[0]) / Math.Abs(middle);

            if (Bars.IsFirstBarOfSession)
            {
                allowedSideAfterOverlap = 0;
                sessionEntries = 0;
                if (MaxDailyLoss > 0)
                    sessionStartingPnl = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            }

            long firstSignalBar = Math.Max(BarsRequiredToTrade, (long)BollingerPeriod + BandwidthLookback - 2);
            if (CurrentBar < firstSignalBar)
                return;

            bool insideWindow = AllowsTrading(ToTime(Time[0]));
            if (!insideWindow)
                allowedSideAfterOverlap = 0;

            bool ice = IceThresholdPct >= IceBypassThresholdPct || BandwidthQualifies();
            if (!ice)
                iceBars = 0;
            else if (iceBars < IceMinBars)
                iceBars++;
            if (ShowIceBackground && ChartControl != null)
                BackBrush = iceBars >= IceMinBars && insideWindow ? Brushes.AliceBlue : null;

            MarketPosition side = Position.MarketPosition;
            if (side != MarketPosition.Flat)
            {
                if (!insideWindow)
                    ExitPosition(side, FlattenSignal);
                else if (UseMidBandExit && (side == MarketPosition.Long ? Close[0] >= middle : Close[0] <= middle))
                {
                    midExitBar = CurrentBar;
                    midExitSide = side == MarketPosition.Long ? 1 : -1;
                    midExitTarget = Instrument.MasterInstrument.RoundToTickSize(
                        Position.AveragePrice + midExitSide * Target1Pct * TickSize);
                    ExitPosition(side, MidBandSignal);
                }
                return;
            }

            if (!insideWindow || iceBars < IceMinBars)
                return;

            double offset = LimitOffsetTicks * TickSize;
            bool lowerHole = Low[0] <= bollinger.Lower[0] + offset;
            bool upperHole = High[0] >= bollinger.Upper[0] - offset;
            if (lowerHole == upperHole)
                return;

            int signal = lowerHole ? 1 : -1;
            // A queued mid-band exit and a target can compete in the same historical bar.
            // An opposing attempt in that bar leaves the original direction eligible for re-entry.
            if (midExitBar == CurrentBar - 1 && signal == -midExitSide
                && (midExitSide == 1 ? High[0] > midExitTarget : Low[0] < midExitTarget))
                allowedSideAfterOverlap = midExitSide;

            if ((allowedSideAfterOverlap != 0 && signal != allowedSideAfterOverlap)
                || (signal == 1 && Direction == Strategy133Direction.ShortOnly)
                || (signal == -1 && Direction == Strategy133Direction.LongOnly)
                || (MaxDailyTrades > 0 && sessionEntries >= MaxDailyTrades)
                || (MaxDailyLoss > 0
                    && SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit - sessionStartingPnl <= -MaxDailyLoss))
                return;

            allowedSideAfterOverlap = 0;
            if (ShowHoleMarkers && ChartControl != null)
                Draw.Dot(this, "Hole" + CurrentBar, false, 0, lowerHole ? Low[0] : High[0], Brushes.SteelBlue);
            if (signal == 1)
                EnterLong(OrderQuantity, LongSignal);
            else
                EnterShort(OrderQuantity, ShortSignal);
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order == null
                || (execution.Order.Name != LongSignal && execution.Order.Name != ShortSignal))
                return;

            if (execution.Order.Filled == quantity)
                sessionEntries++;

            if (ShowFillArrows && ChartControl != null)
            {
                if (execution.Order.Name == LongSignal)
                    Draw.ArrowUp(this, "Fill" + executionId, false, time, price, Brushes.DodgerBlue);
                else
                    Draw.ArrowDown(this, "Fill" + executionId, false, time, price, Brushes.OrangeRed);
            }

            if (EnableAlerts && State == State.Realtime)
                Alert("Fill" + executionId, Priority.Medium, execution.Order.Name + " filled",
                    NinjaTrader.Core.Globals.InstallDir + @"\sounds\Alert1.wav", 0, Brushes.Black, Brushes.White);
        }

        private void ExitPosition(MarketPosition side, string signal)
        {
            if (side == MarketPosition.Long)
                ExitLong(signal, LongSignal);
            else
                ExitShort(signal, ShortSignal);
        }

        private bool AllowsTrading(int hhmmss)
        {
            int start = TradingStartTime * 100;
            int end = TradingEndTime * 100;
            int cutoff = FlattenTime * 100;
            return InsideWindow(hhmmss, start, end)
                && (!InsideWindow(cutoff, start, end) || ClockOrder(hhmmss, start) < ClockOrder(cutoff, start));
        }

        private static bool InsideWindow(int time, int start, int end)
        {
            return start <= end ? time >= start && time <= end : time >= start || time <= end;
        }

        private static int ClockOrder(int time, int start)
        {
            return time < start ? time + 240000 : time;
        }

        private bool BandwidthQualifies()
        {
            double min = bandwidth[0];
            double max = bandwidth[0];
            for (int barsAgo = 1; barsAgo < BandwidthLookback; barsAgo++)
            {
                min = Math.Min(min, bandwidth[barsAgo]);
                max = Math.Max(max, bandwidth[barsAgo]);
            }
            return bandwidth[0] <= min + (max - min) * (IceThresholdPct / 100.0);
        }

        private void ValidateSupportedSettings()
        {
            if (TradingStartTime % 100 >= 60 || TradingEndTime % 100 >= 60 || FlattenTime % 100 >= 60)
                throw new ArgumentException("TradingStartTime, TradingEndTime and FlattenTime use HHMM.");

            if (UseKeltnerSqueeze || UseKeltnerUpper || UseKeltnerLower || UseRSIFilter
                || UseDailyBias || UseFrostDepth || UseSonar || UseIceIntegrity || UseWickFilter
                || UseSeasonalFilter || UseTrailOnRunner || ReentryBars != 2)
                throw new ArgumentException("Strategy133Indep requires the audited settings for optional filters, runner trailing and ReentryBars.");
        }

        #region Properties
        [NinjaScriptProperty]
        [Display(Name = "Direction", Order = 1, GroupName = "Bands and direction")]
        public Strategy133Direction Direction { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BollingerPeriod", Order = 2, GroupName = "Bands and direction")]
        public int BollingerPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "BollingerStdDev", Order = 3, GroupName = "Bands and direction")]
        public double BollingerStdDev { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BandwidthLookback", Order = 4, GroupName = "Bands and direction")]
        public int BandwidthLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "IceThresholdPct", Order = 5, GroupName = "Bands and direction")]
        public double IceThresholdPct { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseKeltnerSqueeze", Order = 6, GroupName = "Bands and direction")]
        public bool UseKeltnerSqueeze { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "KeltnerPeriod", Order = 7, GroupName = "Bands and direction")]
        public int KeltnerPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "KeltnerMultiplier", Order = 8, GroupName = "Bands and direction")]
        public double KeltnerMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "IceMinBars", Order = 9, GroupName = "Bands and direction")]
        public int IceMinBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseKeltnerUpper", Order = 10, GroupName = "Bands and direction")]
        public bool UseKeltnerUpper { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseKeltnerLower", Order = 11, GroupName = "Bands and direction")]
        public bool UseKeltnerLower { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseRSIFilter", Order = 12, GroupName = "Optional filters")]
        public bool UseRSIFilter { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSIPeriod", Order = 13, GroupName = "Optional filters")]
        public int RSIPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "RSIOverbought", Order = 14, GroupName = "Optional filters")]
        public double RSIOverbought { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "RSIOversold", Order = 15, GroupName = "Optional filters")]
        public double RSIOversold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseDailyBias", Order = 16, GroupName = "Optional filters")]
        public bool UseDailyBias { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseFrostDepth", Order = 17, GroupName = "Optional filters")]
        public bool UseFrostDepth { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FrostATRPeriod", Order = 18, GroupName = "Optional filters")]
        public int FrostATRPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "FrostThreshold", Order = 19, GroupName = "Optional filters")]
        public double FrostThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSonar", Order = 20, GroupName = "Optional filters")]
        public bool UseSonar { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SonarLookback", Order = 21, GroupName = "Optional filters")]
        public int SonarLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SonarMinPings", Order = 22, GroupName = "Optional filters")]
        public int SonarMinPings { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseIceIntegrity", Order = 23, GroupName = "Optional filters")]
        public bool UseIceIntegrity { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "IntegrityLookback", Order = 24, GroupName = "Optional filters")]
        public int IntegrityLookback { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseWickFilter", Order = 25, GroupName = "Optional filters")]
        public bool UseWickFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "MinWickPct", Order = 26, GroupName = "Optional filters")]
        public double MinWickPct { get; set; }

        [NinjaScriptProperty]
        [Range(0, 2359)]
        [Display(Name = "TradingStartTime", Order = 27, GroupName = "Schedule")]
        public int TradingStartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 2359)]
        [Display(Name = "TradingEndTime", Order = 28, GroupName = "Schedule")]
        public int TradingEndTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 2359)]
        [Display(Name = "FlattenTime", Order = 29, GroupName = "Schedule")]
        public int FlattenTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseSeasonalFilter", Order = 30, GroupName = "Optional filters")]
        public bool UseSeasonalFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "SeasonalThresholdPct", Order = 31, GroupName = "Optional filters")]
        public double SeasonalThresholdPct { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "OrderQuantity", Order = 32, GroupName = "Orders")]
        public int OrderQuantity { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "LimitOffsetTicks", Order = 33, GroupName = "Orders")]
        public int LimitOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ReentryBars", Order = 34, GroupName = "Orders")]
        public int ReentryBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopOffsetTicks", Order = 35, GroupName = "Orders")]
        public int StopOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, double.MaxValue)]
        [Display(Name = "Target1Pct", Order = 36, GroupName = "Orders")]
        public double Target1Pct { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseMidBandExit", Order = 37, GroupName = "Orders")]
        public bool UseMidBandExit { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTrailOnRunner", Order = 38, GroupName = "Orders")]
        public bool UseTrailOnRunner { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailStopTicks", Order = 39, GroupName = "Orders")]
        public int TrailStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MaxDailyLoss", Order = 40, GroupName = "Orders")]
        public double MaxDailyLoss { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxDailyTrades", Order = 41, GroupName = "Orders")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowIceBackground", Order = 42, GroupName = "Display")]
        public bool ShowIceBackground { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowHoleMarkers", Order = 43, GroupName = "Display")]
        public bool ShowHoleMarkers { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowFillArrows", Order = 44, GroupName = "Display")]
        public bool ShowFillArrows { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ShowBollingerBands", Order = 45, GroupName = "Display")]
        public bool ShowBollingerBands { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableAlerts", Order = 46, GroupName = "Display")]
        public bool EnableAlerts { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "IceBypassThresholdPct", Order = 1, GroupName = "0. Optimized version")]
        public double IceBypassThresholdPct { get; set; }

        #endregion
    }
}
