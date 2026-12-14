// Generated per-future strategy: Strategy131Optimized_MNQ_S0
// Future: MNQ (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy131Optimized (independent-strategies/optimized/Strategy131Optimized.cs)
// Source SHA-256: 334fadd163705d7b6e56c56385c61871208f6db6110cdec0420a11a31064bb93
// Source set SHA-256: b7f7ce0aed220f608365a87e4b9c3394a08467d4205d97caf793b6b98eab877f
// Bar series: "16 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument MNQ 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.6386542216478246
// Sessions: 1965
// Trades: 1808
// Net P&L (USD): 3139.9600000000046
// Net USD/day: 1.5979440203562365
// Annual return on 3× initial margin (%): 2.892287388138945
// Full-history in-sample Sharpe: 0.3389272159770663
// 2024 onward in-sample Sharpe: 0.938381227318583
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.2614367653764582
// Max drawdown USD: 3802.300000000002
// Calmar: 0.10590481895951698
// Gross win rate (%): 50.7743362831858400
// Net win rate (%): 48.06415929203539700
// Trades/year: 231.86564885496182
// Average holding time (min): 28.319137168141594
// Worst day USD: -422.52
// Worst day date: 2022-01-24
// Capacity contracts: 1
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
    






    public class Strategy131Optimized_MNQ_S0 : Strategy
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
                Name = "Strategy131Optimized_MNQ_S0";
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
                StartTime = 83000;
                EndTime = 223000;
                FlattenAtWindowEnd = false;
                Quantity = 1;
                Direction = Strategy131Direction.Both;
                InitialStopTicks = 250;
                TrailTriggerTicks = 200;
                TrailDistanceTicks = 75;
                ForcePeriod = 14;
                MacdFast = 12;
                MacdSlow = 26;
                MacdSignal = 9;
                AdxPeriod = 14;
                AdxThreshold = 30d;
                RequireOppositeDelta = true;

                ForceChangeBars = 2;
                SlopeComparisonBarsAgo = 5;
                ForceLevelThreshold = 0d;
                ForceSlopeThreshold = 0d;
                MacdLevelThreshold = 0d;
                MacdSlopeThreshold = 0d;
                ImpulseThresholdPoints = 0d;
                OppositeDeltaThresholdPoints = 0d;
                ForceReversalThreshold = 0d;
                MacdReversalThreshold = 0d;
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
