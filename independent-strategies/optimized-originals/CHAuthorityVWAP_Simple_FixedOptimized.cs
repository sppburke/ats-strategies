// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 7-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 7-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class CHAuthorityVWAP_Simple_Fixed (Strategy 102; not the author's settings).
// Compiled reference: boxsrc/Strategies/ATS/Strategy_102/CHAuthorityVWAPSimple.cs
// Archive source: downloads/gdrive/strategy-102__1bvqMt9xsC0G_NqJ0fUbPw51Kcsl2b_8P/src/Strategies/CHAuthorityVWAPSimple.cs
// New settings and the literals they replace:
//   AuthorityAMomentumBars (the author's literal: 5): AuthorityA momentum lookback.
//   AuthorityBCMomentumBars (the author's literal: 8): AuthorityB and AuthorityC momentum lookback.
//   EntryDistanceAtr (the author's literal: 1.0): minimum close-to-VWAP distance in ATRs for each preset.
//   AuthorityABVolumePercentile (the author's literal: 0.90): minimum volume percentile for AuthorityA and AuthorityB.
//   AuthorityCVolumePercentile (the author's literal: 0.70): minimum volume percentile for AuthorityC.
//   StopDistanceAtr (the author's literal: 0.8): stop distance from VWAP in ATRs for each preset.
//   TimeStopBars (the author's literal: 60): held bars before a time exit for each preset.
//   AtrPeriod (the author's literal: 14): ATR period.
//   VolumeRankLookback (the author's literal: 120): maximum volume observations within the session.
//   RthStartHour (the author's literal: 9): RthStart hour.
//   RthStartMinute (the author's literal: 30): RthStart minute.
//   RthStartSecond (the author's literal: 0): RthStart second.
//   RthEndHour (the author's literal: 16): RthEnd hour.
//   RthEndMinute (the author's literal: 0): RthEnd minute.
//   RthEndSecond (the author's literal: 0): RthEnd second.
//   PowerMorningStartHour (the author's literal: 10): PowerMorningStart hour.
//   PowerMorningStartMinute (the author's literal: 0): PowerMorningStart minute.
//   PowerMorningStartSecond (the author's literal: 0): PowerMorningStart second.
//   PowerMorningEndHour (the author's literal: 12): PowerMorningEnd hour.
//   PowerMorningEndMinute (the author's literal: 0): PowerMorningEnd minute.
//   PowerMorningEndSecond (the author's literal: 0): PowerMorningEnd second.
//   PowerAfternoonStartHour (the author's literal: 13): PowerAfternoonStart hour.
//   PowerAfternoonStartMinute (the author's literal: 30): PowerAfternoonStart minute.
//   PowerAfternoonStartSecond (the author's literal: 0): PowerAfternoonStart second.
//   PowerAfternoonEndHour (the author's literal: 15): PowerAfternoonEnd hour.
//   PowerAfternoonEndMinute (the author's literal: 30): PowerAfternoonEnd minute.
//   PowerAfternoonEndSecond (the author's literal: 0): PowerAfternoonEnd second.
//   EuropeStartHour (the author's literal: 3): EuropeStart hour.
//   EuropeStartMinute (the author's literal: 0): EuropeStart minute.
//   EuropeStartSecond (the author's literal: 0): EuropeStart second.
//   EuropeEndHour (the author's literal: 6): EuropeEnd hour.
//   EuropeEndMinute (the author's literal: 0): EuropeEnd minute.
//   EuropeEndSecond (the author's literal: 0): EuropeEnd second.
//   AsiaStartHour (the author's literal: 18): AsiaStart hour.
//   AsiaStartMinute (the author's literal: 0): AsiaStart minute.
//   AsiaStartSecond (the author's literal: 0): AsiaStart second.
//   AsiaEndHour (the author's literal: 8): AsiaEnd hour.
//   AsiaEndMinute (the author's literal: 30): AsiaEnd minute.
//   AsiaEndSecond (the author's literal: 0): AsiaEnd second.

// -------------------------------------------------------------
// NinjaTrader 8 Strategy: CHAuthorityVWAP_Simple (Fixed + Direction & Sessions)
// Purpose: Minimal Chase-Hughes "Authority" (VWAP) momentum strategy
//          with three hard-coded modes + Custom.
//          Added:
//            • EnableLongs / EnableShorts (direction selector)
//            • Session selector with multiple built-in profiles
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
    public class CHAuthorityVWAP_Simple_FixedOptimized : Strategy
    {
        // ---------- User-visible, minimal ----------
        public enum Mode3 { AuthorityA, AuthorityB, AuthorityC, Custom }
        public enum SessionProfile { AllHours, RTH, PowerHours, EuropeOpen, AsiaOvernight }

        [NinjaScriptProperty]
        [Display(Name = "Mode", GroupName = "Presets", Order = 0)]
        public Mode3 Mode { get; set; }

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
        [Display(Name = "AuthorityAMomentumBars", Order = 1, GroupName = "0. Optimized version")]
        public int AuthorityAMomentumBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AuthorityBCMomentumBars", Order = 2, GroupName = "0. Optimized version")]
        public int AuthorityBCMomentumBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "EntryDistanceAtr", Order = 3, GroupName = "0. Optimized version")]
        public double EntryDistanceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "AuthorityABVolumePercentile", Order = 4, GroupName = "0. Optimized version")]
        public double AuthorityABVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "AuthorityCVolumePercentile", Order = 5, GroupName = "0. Optimized version")]
        public double AuthorityCVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "StopDistanceAtr", Order = 6, GroupName = "0. Optimized version")]
        public double StopDistanceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TimeStopBars", Order = 7, GroupName = "0. Optimized version")]
        public int TimeStopBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 8, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VolumeRankLookback", Order = 9, GroupName = "0. Optimized version")]
        public int VolumeRankLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "RthStartHour", Order = 10, GroupName = "0. Optimized version")]
        public int RthStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthStartMinute", Order = 11, GroupName = "0. Optimized version")]
        public int RthStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthStartSecond", Order = 12, GroupName = "0. Optimized version")]
        public int RthStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "RthEndHour", Order = 13, GroupName = "0. Optimized version")]
        public int RthEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthEndMinute", Order = 14, GroupName = "0. Optimized version")]
        public int RthEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthEndSecond", Order = 15, GroupName = "0. Optimized version")]
        public int RthEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerMorningStartHour", Order = 16, GroupName = "0. Optimized version")]
        public int PowerMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningStartMinute", Order = 17, GroupName = "0. Optimized version")]
        public int PowerMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningStartSecond", Order = 18, GroupName = "0. Optimized version")]
        public int PowerMorningStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerMorningEndHour", Order = 19, GroupName = "0. Optimized version")]
        public int PowerMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningEndMinute", Order = 20, GroupName = "0. Optimized version")]
        public int PowerMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningEndSecond", Order = 21, GroupName = "0. Optimized version")]
        public int PowerMorningEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerAfternoonStartHour", Order = 22, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonStartMinute", Order = 23, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonStartSecond", Order = 24, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerAfternoonEndHour", Order = 25, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonEndMinute", Order = 26, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonEndSecond", Order = 27, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EuropeStartHour", Order = 28, GroupName = "0. Optimized version")]
        public int EuropeStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeStartMinute", Order = 29, GroupName = "0. Optimized version")]
        public int EuropeStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeStartSecond", Order = 30, GroupName = "0. Optimized version")]
        public int EuropeStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EuropeEndHour", Order = 31, GroupName = "0. Optimized version")]
        public int EuropeEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeEndMinute", Order = 32, GroupName = "0. Optimized version")]
        public int EuropeEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeEndSecond", Order = 33, GroupName = "0. Optimized version")]
        public int EuropeEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AsiaStartHour", Order = 34, GroupName = "0. Optimized version")]
        public int AsiaStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaStartMinute", Order = 35, GroupName = "0. Optimized version")]
        public int AsiaStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaStartSecond", Order = 36, GroupName = "0. Optimized version")]
        public int AsiaStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AsiaEndHour", Order = 37, GroupName = "0. Optimized version")]
        public int AsiaEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaEndMinute", Order = 38, GroupName = "0. Optimized version")]
        public int AsiaEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaEndSecond", Order = 39, GroupName = "0. Optimized version")]
        public int AsiaEndSecond { get; set; }

        // ---------- Backing fields for Custom (hidden by default) ----------
        [Browsable(false)] private int    KBars = 5;        // 5 or 8
        [Browsable(false)] private double ZThrATR = 1.0;    // ATRs
        [Browsable(false)] private double VolPctMin = 0.90; // 0..1
        [Browsable(false)] private double StopATR = 0.8;    // ATRs
        [Browsable(false)] private int    TimeStopMin = 60; // minutes (bars on 1-min)

        // ---------- Internals ----------
        private Series<double> typical;     // Typical price
        private Series<double> vwapSeries;  // Session VWAP
        private ATR atr14;                  // ATR(14)
        private double cumPV, cumVol;       // Session accumulators
        private int sessionBars;            // Bars since session start
        private int barsSinceEntryLocal;    // For MinHold & time stop

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name                        = "CHAuthorityVWAP_Simple_FixedOptimized";
                Description                 = "OPTIMIZED version of the author's open-source ATS class CHAuthorityVWAP_Simple_Fixed (Strategy 102; not the author's settings).";
                Calculate                   = Calculate.OnBarClose;
                EntriesPerDirection         = 1;
                EntryHandling               = EntryHandling.AllEntries;
                IsUnmanaged                 = false;
                IsInstantiatedOnEachOptimizationIteration = true;

                // Conservative EOD handling
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds    = 10;

                // Minimal UI defaults
                Mode               = Mode3.AuthorityA;
                ApplyPresetOnStart = true;
                UseMarketExitOnTouch = true;
                MinHoldBars        = 1;
                EnableLongs        = true;
                EnableShorts       = true;
                Session            = SessionProfile.AllHours;
                DebugReasons       = false;

                AuthorityAMomentumBars = 5;
                AuthorityBCMomentumBars = 8;
                EntryDistanceAtr = 1.0;
                AuthorityABVolumePercentile = 0.90;
                AuthorityCVolumePercentile = 0.70;
                StopDistanceAtr = 0.8;
                TimeStopBars = 60;
                AtrPeriod = 14;
                VolumeRankLookback = 120;
                RthStartHour = 9;
                RthStartMinute = 30;
                RthStartSecond = 0;
                RthEndHour = 16;
                RthEndMinute = 0;
                RthEndSecond = 0;
                PowerMorningStartHour = 10;
                PowerMorningStartMinute = 0;
                PowerMorningStartSecond = 0;
                PowerMorningEndHour = 12;
                PowerMorningEndMinute = 0;
                PowerMorningEndSecond = 0;
                PowerAfternoonStartHour = 13;
                PowerAfternoonStartMinute = 30;
                PowerAfternoonStartSecond = 0;
                PowerAfternoonEndHour = 15;
                PowerAfternoonEndMinute = 30;
                PowerAfternoonEndSecond = 0;
                EuropeStartHour = 3;
                EuropeStartMinute = 0;
                EuropeStartSecond = 0;
                EuropeEndHour = 6;
                EuropeEndMinute = 0;
                EuropeEndSecond = 0;
                AsiaStartHour = 18;
                AsiaStartMinute = 0;
                AsiaStartSecond = 0;
                AsiaEndHour = 8;
                AsiaEndMinute = 30;
                AsiaEndSecond = 0;

                Slippage = 1; // 1 tick for market orders
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 7-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                Session = SessionProfile.RTH; EntryDistanceAtr = 1.4; RthStartHour = 8; RthEndHour = 22;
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
            switch (Mode)
            {
                case Mode3.AuthorityA: // k=5, z=1.0, vol>=0.90
                    KBars = AuthorityAMomentumBars; ZThrATR = EntryDistanceAtr; VolPctMin = AuthorityABVolumePercentile; StopATR = StopDistanceAtr; TimeStopMin = TimeStopBars; break;
                case Mode3.AuthorityB: // k=8, z=1.0, vol>=0.90
                    KBars = AuthorityBCMomentumBars; ZThrATR = EntryDistanceAtr; VolPctMin = AuthorityABVolumePercentile; StopATR = StopDistanceAtr; TimeStopMin = TimeStopBars; break;
                case Mode3.AuthorityC: // k=8, z=1.0, vol>=0.70
                    KBars = AuthorityBCMomentumBars; ZThrATR = EntryDistanceAtr; VolPctMin = AuthorityCVolumePercentile; StopATR = StopDistanceAtr; TimeStopMin = TimeStopBars; break;
                case Mode3.Custom:
                default:
                    // retain whatever the backing fields currently are
                    break;
            }
        }

        private void ResetSessionAccumulators()
        {
            cumPV = 0; cumVol = 0; sessionBars = 0; barsSinceEntryLocal = 0;
        }

        // Percentile of current bar volume vs last N bars in THIS session
        private double SessionVolumePercentile(int lookback)
        {
            int n = Math.Min(lookback, sessionBars + 1);
            if (n <= 1) return 0.0;
            int count = 0; double v0 = Volume[0];
            for (int i = 0; i < n; i++) if (Volume[i] <= v0) count++;
            return (double)count / n; // 0..1
        }

        // ---- Session filter ----
        private bool InSelectedSession(DateTime t)
        {
            TimeSpan ts = t.TimeOfDay;
            bool InWin(TimeSpan a, TimeSpan b)
            {
                // handle windows that may cross midnight
                if (a <= b) return ts >= a && ts <= b;
                return ts >= a || ts <= b;
            }
            switch (Session)
            {
                case SessionProfile.RTH:         return InWin(new TimeSpan(RthStartHour, RthStartMinute, RthStartSecond),  new TimeSpan(RthEndHour, RthEndMinute, RthEndSecond));
                case SessionProfile.PowerHours:  return InWin(new TimeSpan(PowerMorningStartHour, PowerMorningStartMinute, PowerMorningStartSecond), new TimeSpan(PowerMorningEndHour, PowerMorningEndMinute, PowerMorningEndSecond)) || InWin(new TimeSpan(PowerAfternoonStartHour, PowerAfternoonStartMinute, PowerAfternoonStartSecond), new TimeSpan(PowerAfternoonEndHour, PowerAfternoonEndMinute, PowerAfternoonEndSecond));
                case SessionProfile.EuropeOpen:  return InWin(new TimeSpan(EuropeStartHour, EuropeStartMinute, EuropeStartSecond),  new TimeSpan(EuropeEndHour, EuropeEndMinute, EuropeEndSecond));
                case SessionProfile.AsiaOvernight:return InWin(new TimeSpan(AsiaStartHour, AsiaStartMinute, AsiaStartSecond), new TimeSpan(AsiaEndHour, AsiaEndMinute, AsiaEndSecond)); // crosses midnight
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
            double vwapNow = cumVol > 0 ? cumPV / cumVol : Close[0];
            vwapSeries[0] = vwapNow;

            double atrv = Math.Max(1e-9, atr14[0]);

            // ---------- Entry logic (WITH authority) ----------
            if (Position.MarketPosition == MarketPosition.Flat && InSelectedSession(Time[0]))
            {
                // Cross signals (current close vs previous close relative to vwap)
                bool crossUp = Close[0] > vwapNow && Close[1] <= vwapSeries[1];
                bool crossDn = Close[0] < vwapNow && Close[1] >= vwapSeries[1];

                // Distance from authority in ATRs
                double zAtr = Math.Abs(Close[0] - vwapNow) / atrv;

                // k-bar momentum agreement (k back close)
                int k = Math.Min(KBars, CurrentBar);
                bool momUp = Close[0] > Close[k];
                bool momDn = Close[0] < Close[k];

                // Within-session volume percentile (lookback ~120 bars)
                double volPct = SessionVolumePercentile(VolumeRankLookback);

                bool longSig  = EnableLongs  && crossUp && (zAtr >= ZThrATR) && momUp && (volPct >= VolPctMin);
                bool shortSig = EnableShorts && crossDn && (zAtr >= ZThrATR) && momDn && (volPct >= VolPctMin);

                if (longSig)
                {
                    EnterLong(1, "LAuth");
                    barsSinceEntryLocal = 0;
                    if (DebugReasons) Print($"{Time[0]:yyyy-MM-dd HH:mm} LONG | zAtr={zAtr:F2} volPct={volPct:F2} k={KBars}");
                }
                else if (shortSig)
                {
                    EnterShort(1, "SAuth");
                    barsSinceEntryLocal = 0;
                    if (DebugReasons) Print($"{Time[0]:yyyy-MM-dd HH:mm} SHORT | zAtr={zAtr:F2} volPct={volPct:F2} k={KBars}");
                }
            }
            else if (Position.MarketPosition != MarketPosition.Flat)
            {
                // ---------- Exit logic ----------
                barsSinceEntryLocal++;
                if (barsSinceEntryLocal < MinHoldBars) { sessionBars++; return; }

                double vwapTouch = vwapSeries[0];
                double stopLong  = vwapTouch - StopATR * atrv;
                double stopShort = vwapTouch + StopATR * atrv;

                if (UseMarketExitOnTouch)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        bool stopHit   = Low[0]  <= stopLong;
                        bool vwapHit   = Low[0]  <= vwapTouch; // return to authority
                        bool timeStop  = barsSinceEntryLocal >= TimeStopMin;
                        if (stopHit || vwapHit || timeStop) ExitLong();
                    }
                    else if (Position.MarketPosition == MarketPosition.Short)
                    {
                        bool stopHit   = High[0] >= stopShort;
                        bool vwapHit   = High[0] >= vwapTouch;
                        bool timeStop  = barsSinceEntryLocal >= TimeStopMin;
                        if (stopHit || vwapHit || timeStop) ExitShort();
                    }
                }
                else
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        ExitLongStopMarket(0, true, 1, stopLong,  "LXStop",  "LAuth");
                        ExitLongLimit(     0, true, 1, vwapTouch, "LXToVWAP", "LAuth");
                        if (barsSinceEntryLocal >= TimeStopMin) ExitLong();
                    }
                    else if (Position.MarketPosition == MarketPosition.Short)
                    {
                        ExitShortStopMarket(0, true, 1, stopShort, "SXStop",  "SAuth");
                        ExitShortLimit(     0, true, 1, vwapTouch, "SXToVWAP", "SAuth");
                        if (barsSinceEntryLocal >= TimeStopMin) ExitShort();
                    }
                }
            }

            sessionBars++;
        }
    }
}
