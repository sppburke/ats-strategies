// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 5-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 5-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class CHAuthorityVWAP_Retest_v2 (Strategy 102; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_102/CHAuthorityVWAPRetest.cs
// Archive: downloads/gdrive/strategy-102__1bvqMt9xsC0G_NqJ0fUbPw51Kcsl2b_8P/src/Strategies/CHAuthorityVWAPRetest.cs
// Settings and the source literals they replace:
//   AtrPeriod (14): ATR length.
//   VwapSlopeLookback (1): bars back in the VWAP slope comparison.
//   PresetStopAtr (0.8): VWAP stop distance in ATRs.
//   PresetTimeStopBars (60): bars before the time exit.
//   PresetVolumeLookback (120): bars in the session volume rank.
//   PresetRecentCrossBars (30): maximum bars since the qualifying cross.
//   RetestAMinVolumePercentile (0.90): RetestA minimum volume rank.
//   RetestAToleranceAtr (0.20): RetestA maximum distance from VWAP in ATRs.
//   RetestAConfirmPriorBars (1): RetestA prior closes checked in addition to the current close.
//   RetestBMinVolumePercentile (0.80): RetestB minimum volume rank.
//   RetestBToleranceAtr (0.20): RetestB maximum distance from VWAP in ATRs.
//   RetestBConfirmPriorBars (1): RetestB prior closes checked in addition to the current close.
//   RetestCMinVolumePercentile (0.80): RetestC minimum volume rank.
//   RetestCToleranceAtr (0.30): RetestC maximum distance from VWAP in ATRs.
//   RetestCConfirmPriorBars (0): RetestC prior closes checked in addition to the current close.
//   RthStartHour (9): RthStart hour on the platform clock.
//   RthStartMinute (30): RthStart minute on the platform clock.
//   RthEndHour (16): RthEnd hour on the platform clock.
//   RthEndMinute (0): RthEnd minute on the platform clock.
//   PowerMorningStartHour (10): PowerMorningStart hour on the platform clock.
//   PowerMorningStartMinute (0): PowerMorningStart minute on the platform clock.
//   PowerMorningEndHour (12): PowerMorningEnd hour on the platform clock.
//   PowerMorningEndMinute (0): PowerMorningEnd minute on the platform clock.
//   PowerAfternoonStartHour (13): PowerAfternoonStart hour on the platform clock.
//   PowerAfternoonStartMinute (30): PowerAfternoonStart minute on the platform clock.
//   PowerAfternoonEndHour (15): PowerAfternoonEnd hour on the platform clock.
//   PowerAfternoonEndMinute (30): PowerAfternoonEnd minute on the platform clock.
//   EuropeStartHour (3): EuropeStart hour on the platform clock.
//   EuropeStartMinute (0): EuropeStart minute on the platform clock.
//   EuropeEndHour (6): EuropeEnd hour on the platform clock.
//   EuropeEndMinute (0): EuropeEnd minute on the platform clock.
//   AsiaStartHour (18): AsiaStart hour on the platform clock.
//   AsiaStartMinute (0): AsiaStart minute on the platform clock.
//   AsiaEndHour (8): AsiaEnd hour on the platform clock.
//   AsiaEndMinute (30): AsiaEnd minute on the platform clock.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

// -------------------------------------------------------------
// NinjaTrader 8 Strategy: CHAuthorityVWAP_Retest_v2
// Purpose: Minimal RETEST/CONTINUATION variant of the
//          Chase-Hughes "Authority" (VWAP) idea, with:
//          • Three hard-coded modes + Custom fallback
//          • Direction selector (EnableLongs/EnableShorts)
//          • Session selector (multiple built-in profiles)
//
// Entry (retest/continuation):
//   • Price is NEAR VWAP within tolATR * ATR(14)
//   • 'ConfirmBars' consecutive closes on the AUTHORITY side
//   • Session volume percentile >= VolPctMin
//   • Require a RECENT VWAP CROSS within RecentCrossBars (presets ON)
//   • Slope alignment ON (longs need nonnegative VWAP slope, shorts nonpositive)
// Exits (conservative):
//   • STOP first at VWAP ± StopATR * ATR(14)
//   • Exit on return to VWAPx (touch/close-back)
//   • Time stop after TimeStopMin minutes
// -------------------------------------------------------------
#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui.NinjaScript;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.Strategies;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class CHAuthorityVWAP_Retest_v2Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

        public enum ModeR { RetestA, RetestB, RetestC, Custom }
        public enum SessionProfile { AllHours, RTH, PowerHours, EuropeOpen, AsiaOvernight }

        [NinjaScriptProperty]
        [Display(Name = "Mode", GroupName = "Presets", Order = 0)]
        public ModeR Mode { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Apply Preset on Start", GroupName = "Presets", Order = 1)]
        public bool ApplyPresetOnStart { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Use Market Exit On Touch", GroupName = "Execution", Order = 0)]
        public bool UseMarketExitOnTouch { get; set; }

        [NinjaScriptProperty]
        [Range(0, 10)]
        [Display(Name = "Min Hold Bars", GroupName = "Execution", Order = 1)]
        public int MinHoldBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Enable Longs", GroupName = "Direction", Order = 0)]
        public bool EnableLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Enable Shorts", GroupName = "Direction", Order = 1)]
        public bool EnableShorts { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Session", GroupName = "Session", Order = 0)]
        public SessionProfile Session { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Debug Reasons", GroupName = "Diagnostics", Order = 0)]
        public bool DebugReasons { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 120)]
        [Display(Name = "VwapSlopeLookback", Order = 2, GroupName = "0. Optimized version")]
        public int VwapSlopeLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "PresetStopAtr", Order = 3, GroupName = "0. Optimized version")]
        public double PresetStopAtr { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PresetTimeStopBars", Order = 4, GroupName = "0. Optimized version")]
        public int PresetTimeStopBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PresetVolumeLookback", Order = 5, GroupName = "0. Optimized version")]
        public int PresetVolumeLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0, 999999)]
        [Display(Name = "PresetRecentCrossBars", Order = 6, GroupName = "0. Optimized version")]
        public int PresetRecentCrossBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "RetestAMinVolumePercentile", Order = 7, GroupName = "0. Optimized version")]
        public double RetestAMinVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RetestAToleranceAtr", Order = 8, GroupName = "0. Optimized version")]
        public double RetestAToleranceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0, 120)]
        [Display(Name = "RetestAConfirmPriorBars", Order = 9, GroupName = "0. Optimized version")]
        public int RetestAConfirmPriorBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "RetestBMinVolumePercentile", Order = 10, GroupName = "0. Optimized version")]
        public double RetestBMinVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RetestBToleranceAtr", Order = 11, GroupName = "0. Optimized version")]
        public double RetestBToleranceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0, 120)]
        [Display(Name = "RetestBConfirmPriorBars", Order = 12, GroupName = "0. Optimized version")]
        public int RetestBConfirmPriorBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "RetestCMinVolumePercentile", Order = 13, GroupName = "0. Optimized version")]
        public double RetestCMinVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RetestCToleranceAtr", Order = 14, GroupName = "0. Optimized version")]
        public double RetestCToleranceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0, 120)]
        [Display(Name = "RetestCConfirmPriorBars", Order = 15, GroupName = "0. Optimized version")]
        public int RetestCConfirmPriorBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "RthStartHour", Order = 16, GroupName = "0. Optimized version")]
        public int RthStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthStartMinute", Order = 17, GroupName = "0. Optimized version")]
        public int RthStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "RthEndHour", Order = 18, GroupName = "0. Optimized version")]
        public int RthEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthEndMinute", Order = 19, GroupName = "0. Optimized version")]
        public int RthEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerMorningStartHour", Order = 20, GroupName = "0. Optimized version")]
        public int PowerMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningStartMinute", Order = 21, GroupName = "0. Optimized version")]
        public int PowerMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerMorningEndHour", Order = 22, GroupName = "0. Optimized version")]
        public int PowerMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningEndMinute", Order = 23, GroupName = "0. Optimized version")]
        public int PowerMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerAfternoonStartHour", Order = 24, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonStartMinute", Order = 25, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerAfternoonEndHour", Order = 26, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonEndMinute", Order = 27, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EuropeStartHour", Order = 28, GroupName = "0. Optimized version")]
        public int EuropeStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeStartMinute", Order = 29, GroupName = "0. Optimized version")]
        public int EuropeStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EuropeEndHour", Order = 30, GroupName = "0. Optimized version")]
        public int EuropeEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeEndMinute", Order = 31, GroupName = "0. Optimized version")]
        public int EuropeEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AsiaStartHour", Order = 32, GroupName = "0. Optimized version")]
        public int AsiaStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaStartMinute", Order = 33, GroupName = "0. Optimized version")]
        public int AsiaStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AsiaEndHour", Order = 34, GroupName = "0. Optimized version")]
        public int AsiaEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaEndMinute", Order = 35, GroupName = "0. Optimized version")]
        public int AsiaEndMinute { get; set; }

        // ---------- Backing fields for Custom (hidden by default) ----------
        [Browsable(false)] private double VolPctMin = 0.90;   // 0..1
        [Browsable(false)] private int    VolPctLookback = 120;
        [Browsable(false)] private double RetestTolATR = 0.20; // ATRs
        [Browsable(false)] private int    ConfirmBars = 1;     // 0..n
        [Browsable(false)] private bool   RequireRecentCross = true;
        [Browsable(false)] private int    RecentCrossBars = 30;
        [Browsable(false)] private bool   SlopeAlign = true;   // ON for presets
        [Browsable(false)] private double StopATR = 0.8;       // ATRs
        [Browsable(false)] private int    TimeStopMin = 60;    // minutes/bars on 1-min

        // ---------- Internals ----------
        private Series<double> typical;     // Typical price
        private Series<double> vwapSeries;  // Session VWAP
        private ATR atr14;                  // ATR(14)
        private double cumPV, cumVol;       // Session accumulators
        private int sessionBars;            // Bars since session start
        private int barsSinceEntryLocal;    // For MinHold & time stop
        private int barsSinceCrossUp;       // reset to 0 on cross-up
        private int barsSinceCrossDn;       // reset to 0 on cross-down

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name                        = "CHAuthorityVWAP_Retest_v2Optimized";
                Description                 = "OPTIMIZED version of the author's open-source ATS class CHAuthorityVWAP_Retest_v2 (Strategy 102; not the author's settings).";
                Calculate                   = Calculate.OnBarClose;
                EntriesPerDirection         = 1;
                EntryHandling               = EntryHandling.AllEntries;
                IsUnmanaged                 = false;
                IsInstantiatedOnEachOptimizationIteration = true;

                // Conservative EOD handling
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds    = 10;

                // Minimal UI defaults
                Mode               = ModeR.RetestA;
                ApplyPresetOnStart = true;
                UseMarketExitOnTouch = true;
                MinHoldBars        = 1;
                EnableLongs        = true;
                EnableShorts       = true;
                Session            = SessionProfile.AllHours;
                DebugReasons       = false;

                Slippage = 1; // 1 tick for market orders

                AtrPeriod = 14;
                VwapSlopeLookback = 1;
                PresetStopAtr = 0.8;
                PresetTimeStopBars = 60;
                PresetVolumeLookback = 120;
                PresetRecentCrossBars = 30;
                RetestAMinVolumePercentile = 0.90;
                RetestAToleranceAtr = 0.20;
                RetestAConfirmPriorBars = 1;
                RetestBMinVolumePercentile = 0.80;
                RetestBToleranceAtr = 0.20;
                RetestBConfirmPriorBars = 1;
                RetestCMinVolumePercentile = 0.80;
                RetestCToleranceAtr = 0.30;
                RetestCConfirmPriorBars = 0;
                RthStartHour = 9;
                RthStartMinute = 30;
                RthEndHour = 16;
                RthEndMinute = 0;
                PowerMorningStartHour = 10;
                PowerMorningStartMinute = 0;
                PowerMorningEndHour = 12;
                PowerMorningEndMinute = 0;
                PowerAfternoonStartHour = 13;
                PowerAfternoonStartMinute = 30;
                PowerAfternoonEndHour = 15;
                PowerAfternoonEndMinute = 30;
                EuropeStartHour = 3;
                EuropeStartMinute = 0;
                EuropeEndHour = 6;
                EuropeEndMinute = 0;
                AsiaStartHour = 18;
                AsiaStartMinute = 0;
                AsiaEndHour = 8;
                AsiaEndMinute = 30;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 5-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                Mode = ModeR.RetestB; MinHoldBars = 4; Session = SessionProfile.AsiaOvernight; PresetTimeStopBars = 113;
                AsiaStartHour = 20; AsiaEndHour = 10;
            }
            else if (State == State.Configure)
            {
                BarsRequiredToTrade = Math.Max(BarsRequiredToTrade, 120);
                if (ApplyPresetOnStart) ApplyMode();
            }
            else if (State == State.DataLoaded)
            {
                typical    = new Series<double>(this);
                vwapSeries = new Series<double>(this);
                atr14      = ATR(AtrPeriod);
                ResetSessionAccumulators();
            }
            else if (State == State.Terminated)
            {
                if (DebugReasons)
                    Print($"[{Name}] terminated.");
            }
        }

        private void ApplyMode()
        {
            // All presets share StopATR=0.8, TimeStopMin=60, SlopeAlign=true, VolPctLookback=120
            StopATR = PresetStopAtr; TimeStopMin = PresetTimeStopBars; SlopeAlign = true; VolPctLookback = PresetVolumeLookback; RequireRecentCross = true; RecentCrossBars = PresetRecentCrossBars;
            switch (Mode)
            {
                case ModeR.RetestA: // Retest A
                    VolPctMin = RetestAMinVolumePercentile; RetestTolATR = RetestAToleranceAtr; ConfirmBars = RetestAConfirmPriorBars; break;
                case ModeR.RetestB: // Retest B
                    VolPctMin = RetestBMinVolumePercentile; RetestTolATR = RetestBToleranceAtr; ConfirmBars = RetestBConfirmPriorBars; break;
                case ModeR.RetestC: // Retest C
                    VolPctMin = RetestCMinVolumePercentile; RetestTolATR = RetestCToleranceAtr; ConfirmBars = RetestCConfirmPriorBars; break;
                case ModeR.Custom:
                default:
                    // keep whatever custom fields currently hold
                    break;
            }
        }

        private void ResetSessionAccumulators()
        {
            cumPV = 0; cumVol = 0; sessionBars = 0; barsSinceEntryLocal = 0;
            barsSinceCrossUp = 1000000; barsSinceCrossDn = 1000000; // big number
        }

        private double SessionVolumePercentile(int lookback)
        {
            int n = Math.Min(lookback, sessionBars + 1);
            if (n <= 1) return 0.0;
            int count = 0; double v0 = Volume[0];
            for (int i = 0; i < n; i++) if (Volume[i] <= v0) count++;
            return (double)count / n;
        }

        // ---- Session filter ----
        private bool InSelectedSession(DateTime t)
        {
            TimeSpan ts = t.TimeOfDay;
            bool InWin(TimeSpan a, TimeSpan b)
            {
                if (a <= b) return ts >= a && ts <= b;
                return ts >= a || ts <= b; // crosses midnight
            }
            switch (Session)
            {
                case SessionProfile.RTH:         return InWin(new TimeSpan(RthStartHour, RthStartMinute, 0),  new TimeSpan(RthEndHour, RthEndMinute, 0));
                case SessionProfile.PowerHours:  return InWin(new TimeSpan(PowerMorningStartHour, PowerMorningStartMinute, 0), new TimeSpan(PowerMorningEndHour, PowerMorningEndMinute, 0)) || InWin(new TimeSpan(PowerAfternoonStartHour, PowerAfternoonStartMinute, 0), new TimeSpan(PowerAfternoonEndHour, PowerAfternoonEndMinute, 0));
                case SessionProfile.EuropeOpen:  return InWin(new TimeSpan(EuropeStartHour, EuropeStartMinute, 0),  new TimeSpan(EuropeEndHour, EuropeEndMinute, 0));
                case SessionProfile.AsiaOvernight:return InWin(new TimeSpan(AsiaStartHour, AsiaStartMinute, 0), new TimeSpan(AsiaEndHour, AsiaEndMinute, 0));
                case SessionProfile.AllHours:
                default: return true;
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < BarsRequiredToTrade) return;

            if (Bars.IsFirstBarOfSession) ResetSessionAccumulators();

            // Build session VWAP
            double tp = (High[0] + Low[0] + Close[0]) / 3.0;
            typical[0] = tp;
            double vol = Math.Max(Volume[0], 0);
            cumPV  += tp * vol;
            cumVol += vol;
            double vwap = cumVol > 0 ? cumPV / cumVol : Close[0];
            vwapSeries[0] = vwap;

            double atrv = Math.Max(1e-9, atr14[0]);

            // Detect VWAP crosses to maintain recent-cross counters
            bool crossUp = Close[0] > vwap && Close[1] <= vwapSeries[1];
            bool crossDn = Close[0] < vwap && Close[1] >= vwapSeries[1];
            if (crossUp) barsSinceCrossUp = 0; else barsSinceCrossUp = Math.Min(barsSinceCrossUp + 1, 1000000);
            if (crossDn) barsSinceCrossDn = 0; else barsSinceCrossDn = Math.Min(barsSinceCrossDn + 1, 1000000);

            // ---------- Entry logic (RETEST/CONTINUATION) ----------
            if (Position.MarketPosition == MarketPosition.Flat && InSelectedSession(Time[0]))
            {
                // Near authority within tolerance
                bool near = Math.Abs(Close[0] - vwap) <= (RetestTolATR * atrv);

                // ConfirmBars consecutive closes on authority side (including current bar)
                bool aboveConf = true; bool belowConf = true;
                for (int c = 0; c <= ConfirmBars; c++)
                {
                    if (CurrentBar < c) { aboveConf = false; belowConf = false; break; }
                    if (Close[c] < vwapSeries[c]) aboveConf = false;
                    if (Close[c] > vwapSeries[c]) belowConf = false;
                }

                // Volume percentile gate (session-based)
                double volPct = SessionVolumePercentile(VolPctLookback);

                // Slope alignment (1-bar slope)
                double slope = vwapSeries[0] - vwapSeries[VwapSlopeLookback];
                if (SlopeAlign)
                {
                    if (aboveConf && slope < 0) aboveConf = false;
                    if (belowConf && slope > 0) belowConf = false;
                }

                // Recent cross requirement
                if (RequireRecentCross)
                {
                    if (aboveConf && barsSinceCrossUp > RecentCrossBars) aboveConf = false;
                    if (belowConf && barsSinceCrossDn > RecentCrossBars) belowConf = false;
                }

                bool longSig  = EnableLongs  && near && aboveConf && (volPct >= VolPctMin);
                bool shortSig = EnableShorts && near && belowConf && (volPct >= VolPctMin);

                if (longSig)
                {
                    EnterLong(1, "LRet");
                    barsSinceEntryLocal = 0;
                    if (DebugReasons) Print($"{Time[0]:yyyy-MM-dd HH:mm} LONG-RETEST | tolATR={RetestTolATR:F2} conf={ConfirmBars} volPct={volPct:F2} slopeOK={(slope>=0)} recUp={(barsSinceCrossUp<=RecentCrossBars)}");
                }
                else if (shortSig)
                {
                    EnterShort(1, "SRet");
                    barsSinceEntryLocal = 0;
                    if (DebugReasons) Print($"{Time[0]:yyyy-MM-dd HH:mm} SHORT-RETEST | tolATR={RetestTolATR:F2} conf={ConfirmBars} volPct={volPct:F2} slopeOK={(slope<=0)} recDn={(barsSinceCrossDn<=RecentCrossBars)}");
                }
            }
            else if (Position.MarketPosition != MarketPosition.Flat)
            {
                // ---------- Exit logic ----------
                barsSinceEntryLocal++;
                if (barsSinceEntryLocal < MinHoldBars) { sessionBars++; return; }

                double stopLong  = vwapSeries[0] - StopATR * atrv;
                double stopShort = vwapSeries[0] + StopATR * atrv;

                if (UseMarketExitOnTouch)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        bool stopHit   = Low[0]  <= stopLong;
                        bool vwapHit   = Low[0]  <= vwapSeries[0];
                        bool timeStop  = barsSinceEntryLocal >= TimeStopMin;
                        if (stopHit || vwapHit || timeStop) ExitLong();
                    }
                    else if (Position.MarketPosition == MarketPosition.Short)
                    {
                        bool stopHit   = High[0] >= stopShort;
                        bool vwapHit   = High[0] >= vwapSeries[0];
                        bool timeStop  = barsSinceEntryLocal >= TimeStopMin;
                        if (stopHit || vwapHit || timeStop) ExitShort();
                    }
                }
                else
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        ExitLongStopMarket(0, true, 1, stopLong,  "LXStop",  "LRet");
                        ExitLongLimit(     0, true, 1, vwapSeries[0], "LXToVWAP", "LRet");
                        if (barsSinceEntryLocal >= TimeStopMin) ExitLong();
                    }
                    else if (Position.MarketPosition == MarketPosition.Short)
                    {
                        ExitShortStopMarket(0, true, 1, stopShort, "SXStop",  "SRet");
                        ExitShortLimit(     0, true, 1, vwapSeries[0], "SXToVWAP", "SRet");
                        if (barsSinceEntryLocal >= TimeStopMin) ExitShort();
                    }
                }
            }

            sessionBars++;
        }
    }
}
