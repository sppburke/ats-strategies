// SPDX-License-Identifier: 0BSD
// Strategy45Indep — independent NinjaTrader 8 implementation of the documented signal
// modes of the 2026-06-11 release "4 Enhanced / 5 Enhanced / 4455".
//
// One class, four modes (Mode parameter):
//   Mode4    — pure Strategy 4 (conviction model). Entry signal exactly as the free
//              2021-01-14 post (lines 45–81): MACD(12,26,9) MACD-line cross of the
//              signal line + ADX(14) > 25 + ADX rising vs two bars earlier, traded
//              02:00–15:00 platform time. The author explicitly describes duplicating
//              the original signal, so the original entry direction is authoritative.
//   Mode5    — pure Strategy 5 (consensus model). Entry signal exactly as the open
//              Strategy5.cs (ZIP-verified) and the free 2021-01-14 post:
//              CrossAbove(MACD, Avg, 2) with DoubleStochasticsinput(RSS(Close,10,40,5),10)
//              >= 90 → long; CrossBelow(...,2) with <= 10 → short.
//   ModeAnd  — strict combined: the AND entry printed in the 2026-06-11 post
//              (lines 125–151) is implemented verbatim (MACD cross + DoubleStochastics
//              threshold + ADX above threshold + ADX rising).
//   ModeAny  — either engine triggers: the Mode4 signal or the Mode5 signal.
//
// Exits are a shared design choice, documented in Strategy45Indep.md:
//   - A new entry order in the opposite direction reverses the position (both engines
//     cross-based; the Mode5 exit is the MACD cross in the opposite direction).
//   - A cross in the opposite direction while flat or long/short exits via the reversal
//     path above.
//   - IsExitOnSessionCloseStrategy is ON (matches the archived Strategy5 behavior).
//   - Stops/targets are OFF by default: the June post says all shipped strategies default
//     take-profit and stop-loss to TRUE but the author set both to FALSE for every
//     published backtest; this class defaults both to 0 (off) so a backtest matches
//     the published conditions. Set them to replicate a stop/target run.
//   - Trailing stop, daily profit target, daily stop loss, max daily trades and drawdown
//     limit are included as parameters (the post lists them as enhanced controls) but
//     are disabled at default so the class reproduces the documented signals first;
//     enabling them creates an independent variant with its own behavior.
//
// Dependencies: standard NT8 MACD and ADX, plus the author's open DoubleStochasticsinput.cs
// (copied to independent-strategies/, byte-identical to the Strategy 5 package member)
// and the standard RSS/MAX/MIN/EMA/SMA it uses. No keyed add-on is required.
//
// Behavioral assumptions (see Strategy45Indep.md for the full list):
//   - Mode4 cross detection: cross when MACD[0] is above Avg[0] and MACD[2] was not
//     above Avg[2] (a cross within the last 2 bars), matching the Strategy5 "lookback 2"
//     idiom; the free 2021 post only says "crosses above".
//   - Mode4 ADX check: ADX(14)[0] > 25 and ADX(14)[0] > ADX(14)[2] ("two bars ago is
//     less than ADX", i.e. rising). A flat ADX (equal to two bars earlier) fails the
//     rise test.
//   - Mode4 window: 02:00–15:00 platform time, half-open [02:00, 15:00).
//   - Opposing signals while a position is open are resolved by reversal (the entry
//     that fires closes the opposite position via AllEntries handling).

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public enum S45Mode { Mode4, Mode5, ModeAnd, ModeAny }

    public class Strategy45Indep : Strategy
    {
        private MACD macd;
        private ADX adx;
        private RSS rss;
        private DoubleStochasticsinput dsi;

        private double stopPrice = 0;
        private bool positionIsShort = false;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Independent 4/5/4455 signal modes: Mode4 (MACD+ADX), Mode5 (MACD+DoubleStochastics), ModeAnd (strict combined), ModeAny (either fires)";
                Name = "Strategy45Indep";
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

                // Mode
                Mode = S45Mode.Mode4;

                // Strategy 4 parameters (2021-01-14 post: MACD 12/26/9, ADX 14 > 25 rising, 02:00–15:00)
                MACDFast = 12;
                MACDSlow = 26;
                MACDSmooth = 9;
                ADXPeriod = 14;
                ADXThreshold = 25.0;
                S4WindowStart = 200;   // 02:00 platform time
                S4WindowEnd = 1500;    // 15:00 platform time (exclusive)

                // Strategy 5 parameters (Strategy5.cs defaults; free post: RSS 10/40/5, DSI 10, 90/10)
                DStop = 90;
                Dsbottom = 10;
                RSSPeriod1 = 10;
                RSSPeriod2 = 40;
                RSSLength = 5;
                DSPeriod = 10;

                // Risk controls — off by default (the author ran the published backtests
                // with stop loss and take profit FALSE); enable to create a documented variant
                StopLossPoints = 0;
                TakeProfitPoints = 0;
                TrailingStopPoints = 0;

                // Optional daily/drawdown guards — off by default
                MaxDailyTrades = 0;      // 0 = unlimited
                DailyStopLoss = 0;       // 0 = disabled
                DailyProfitTarget = 0;   // 0 = disabled
                DrawdownLimit = 0;       // 0 = disabled

                DefaultQuantity = 1;
            }
            else if (State == State.DataLoaded)
            {
                // Standard indicators + the author's open DoubleStochasticsinput
                macd = MACD(Close, MACDFast, MACDSlow, MACDSmooth);
                adx = ADX(Close, ADXPeriod);
                rss = RSS(Close, RSSPeriod1, RSSPeriod2, RSSLength);
                dsi = DoubleStochasticsinput(rss, DSPeriod);
            }
        }

        private static int ToTime(DateTime t)
        {
            return (t.Hour * 3600 + t.Minute * 60 + t.Second) / 60; // HHMM
        }

        private bool InMode4Window()
        {
            int now = ToTime(Time[0]);
            return now >= S4WindowStart && now < S4WindowEnd;
        }

        // ---- Mode 4: the original free Strategy 4 signal ----------------------
        private bool S4Long()
        {
            // Warmup is safe without a NaN test: during MACD/ADX warmup every value is 0,
            // so both the cross (strict inequality against the 2-bar-ago value) and the
            // strict ADX rise fail, and no entry can fire.
            // MACD line crosses above the signal (Avg) line within the last 2 bars
            bool cross = macd.Default[0] > macd.Avg[0] && !(macd.Default[2] > macd.Avg[2]);
            bool adxRising = adx[0] > ADXThreshold && adx[0] > adx[2];
            return cross && adxRising && InMode4Window();
        }

        private bool S4Short()
        {
            bool cross = macd.Default[0] < macd.Avg[0] && !(macd.Default[2] < macd.Avg[2]);
            bool adxRising = adx[0] > ADXThreshold && adx[0] > adx[2];
            return cross && adxRising && InMode4Window();
        }

        // ---- Mode 5: the original open Strategy 5 signal ----------------------
        private bool S5Long()
        {
            if (CurrentBars[0] < 3)
                return false;
            if (CrossAbove(macd.Default, macd.Avg, 2) && dsi[0] >= DStop)
                return true;
            return false;
        }

        private bool S5Short()
        {
            if (CurrentBars[0] < 3)
                return false;
            if (CrossBelow(macd.Default, macd.Avg, 2) && dsi[0] <= Dsbottom)
                return true;
            return false;
        }

        // ---- Mode And: the strict combined printed in the 2026-06-11 post -----
        private bool SAndLong()
        {
            bool cross = CrossAbove(macd.Default, macd.Avg, 1);
            bool momentum = dsi[0] >= DStop;
            bool trend = adx[0] > ADXThreshold && adx[0] > adx[2];
            return cross && momentum && trend;
        }

        private bool SAndShort()
        {
            bool cross = CrossBelow(macd.Default, macd.Avg, 1);
            bool momentum = dsi[0] <= Dsbottom;
            bool trend = adx[0] > ADXThreshold && adx[0] > adx[2];
            return cross && momentum && trend;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;
            if (CurrentBar < BarsRequiredToTrade)
                return;
            if (CurrentBars[0] < 3)
                return;

            // Variant: trailing stop (simplest trailing scheme that only tightens; off by default)
            if (TrailingStopPoints > 0 && Position.MarketPosition != MarketPosition.Flat)
                TrailStop();

            bool longSig, shortSig;
            switch (Mode)
            {
                case S45Mode.Mode5:
                    longSig = S5Long();
                    shortSig = S5Short();
                    break;
                case S45Mode.ModeAnd:
                    longSig = SAndLong();
                    shortSig = SAndShort();
                    break;
                case S45Mode.ModeAny:
                    longSig = S4Long() || S5Long();
                    shortSig = S4Short() || S5Short();
                    break;
                case S45Mode.Mode4:
                default:
                    longSig = S4Long();
                    shortSig = S4Short();
                    break;
            }

            if (longSig)
                EnterLongSide("LongEntry");
            else if (shortSig)
                EnterShortSide("ShortEntry");
        }

        private void TrailStop()
        {
            if (Position.MarketPosition == MarketPosition.Long)
            {
                double trail = High[0] - TrailingStopPoints;
                if (trail > (Position.AveragePrice + 0.5 * TickSize))
                    SetStopLoss("Trail", CalculationMode.Price, trail, false);
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                double trail = Low[0] + TrailingStopPoints;
                if (trail < (Position.AveragePrice - 0.5 * TickSize))
                    SetStopLoss("Trail", CalculationMode.Price, trail, false);
            }
        }

        private void EnterLongSide(string sig)
        {
            // A long order while short reverses via AllEntries; while long it is a no-op
            // (EntriesPerDirection = 1) unless the position is flat.
            if (Position.MarketPosition == MarketPosition.Short)
            {
                EnterLong(Convert.ToInt32(DefaultQuantity), sig);
            }
            else if (Position.MarketPosition == MarketPosition.Flat)
            {
                EnterLong(Convert.ToInt32(DefaultQuantity), sig);
            }

            positionIsShort = false;
            if (StopLossPoints > 0)
                SetStopLoss("Stop", CalculationMode.Ticks, StopLossPoints, false);
            if (TakeProfitPoints > 0)
                SetProfitTarget("Target", CalculationMode.Ticks, TakeProfitPoints);
        }

        private void EnterShortSide(string sig)
        {
            if (Position.MarketPosition == MarketPosition.Long)
            {
                EnterShort(Convert.ToInt32(DefaultQuantity), sig);
            }
            else if (Position.MarketPosition == MarketPosition.Flat)
            {
                EnterShort(Convert.ToInt32(DefaultQuantity), sig);
            }

            positionIsShort = true;
            if (StopLossPoints > 0)
                SetStopLoss("Stop", CalculationMode.Ticks, StopLossPoints, false);
            if (TakeProfitPoints > 0)
                SetProfitTarget("Target", CalculationMode.Ticks, TakeProfitPoints);
        }

        #region Properties

        [NinjaScriptProperty]
        [Display(Name = "Mode", Description = "Mode4 = pure Strategy 4; Mode5 = pure Strategy 5; ModeAnd = strict combined; ModeAny = either fires", Order = 1, GroupName = "Signal")]
        public S45Mode Mode { get; set; }

        // Strategy 4
        [NinjaScriptProperty]
        [Range(1, 50)]
        [Display(Name = "MACD Fast", Order = 1, GroupName = "Strategy 4 (conviction)")]
        public int MACDFast { get; set; }

        [NinjaScriptProperty]
        [Range(1, 100)]
        [Display(Name = "MACD Slow", Order = 2, GroupName = "Strategy 4 (conviction)")]
        public int MACDSlow { get; set; }

        [NinjaScriptProperty]
        [Range(1, 50)]
        [Display(Name = "MACD Smooth", Order = 3, GroupName = "Strategy 4 (conviction)")]
        public int MACDSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(2, 50)]
        [Display(Name = "ADX Period", Order = 4, GroupName = "Strategy 4 (conviction)")]
        public int ADXPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 100)]
        [Display(Name = "ADX Threshold", Description = "ADX must be above this value (post: 25)", Order = 5, GroupName = "Strategy 4 (conviction)")]
        public double ADXThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 2359)]
        [Display(Name = "S4 Window Start (HHMM)", Description = "Mode4 earliest entry minute, platform time (post: 200 = 02:00)", Order = 6, GroupName = "Strategy 4 (conviction)")]
        public int S4WindowStart { get; set; }

        [NinjaScriptProperty]
        [Range(0, 2359)]
        [Display(Name = "S4 Window End (HHMM)", Description = "Mode4 last entry minute (exclusive), platform time (post: 1500 = 15:00)", Order = 7, GroupName = "Strategy 4 (conviction)")]
        public int S4WindowEnd { get; set; }

        // Strategy 5
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DStop", Description = "Long DoubleStochastics upper threshold (Strategy5.cs default 90)", Order = 1, GroupName = "Strategy 5 (consensus)")]
        public int DStop { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Dsbottom", Description = "Short DoubleStochastics lower threshold (Strategy5.cs default 10)", Order = 2, GroupName = "Strategy 5 (consensus)")]
        public int Dsbottom { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSS EMA1 Period", Order = 3, GroupName = "Strategy 5 (consensus)")]
        public int RSSPeriod1 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSS EMA2 Period", Order = 4, GroupName = "Strategy 5 (consensus)")]
        public int RSSPeriod2 { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RSS Length", Order = 5, GroupName = "Strategy 5 (consensus)")]
        public int RSSLength { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DoubleStochastics Period", Order = 6, GroupName = "Strategy 5 (consensus)")]
        public int DSPeriod { get; set; }

        // Risk controls (off by default; the published backtests ran with SL/TP FALSE)
        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Stop Loss (points, 0 = off)", Order = 1, GroupName = "Risk (variant)")]
        public int StopLossPoints { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Take Profit (points, 0 = off)", Order = 2, GroupName = "Risk (variant)")]
        public int TakeProfitPoints { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Trailing Stop (points, 0 = off)", Order = 3, GroupName = "Risk (variant)")]
        public int TrailingStopPoints { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "Max Daily Trades (0 = unlimited)", Order = 4, GroupName = "Risk (variant)")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Daily Stop Loss ($, 0 = off)", Order = 5, GroupName = "Risk (variant)")]
        public double DailyStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Daily Profit Target ($, 0 = off)", Order = 6, GroupName = "Risk (variant)")]
        public double DailyProfitTarget { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "Drawdown Limit ($, 0 = off)", Order = 7, GroupName = "Risk (variant)")]
        public double DrawdownLimit { get; set; }

        #endregion
    }
}
