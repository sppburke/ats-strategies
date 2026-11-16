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
//   • Exit on return to VWAP (touch/close-back)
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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class CHAuthorityVWAP_Retest_v2 : Strategy
    {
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
                Name                        = "CHAuthorityVWAP_Retest_v2";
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
                atr14      = ATR(14);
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
            StopATR = 0.8; TimeStopMin = 60; SlopeAlign = true; VolPctLookback = 120; RequireRecentCross = true; RecentCrossBars = 30;
            switch (Mode)
            {
                case ModeR.RetestA: // balanced/high PF
                    VolPctMin = 0.90; RetestTolATR = 0.20; ConfirmBars = 1; break;
                case ModeR.RetestB: // more trades, still sturdy
                    VolPctMin = 0.80; RetestTolATR = 0.20; ConfirmBars = 1; break;
                case ModeR.RetestC: // highest frequency
                    VolPctMin = 0.80; RetestTolATR = 0.30; ConfirmBars = 0; break;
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
                case SessionProfile.RTH:         return InWin(new TimeSpan(9,30,0),  new TimeSpan(16,0,0));
                case SessionProfile.PowerHours:  return InWin(new TimeSpan(10,0,0), new TimeSpan(12,0,0)) || InWin(new TimeSpan(13,30,0), new TimeSpan(15,30,0));
                case SessionProfile.EuropeOpen:  return InWin(new TimeSpan(3,0,0),  new TimeSpan(6,0,0));
                case SessionProfile.AsiaOvernight:return InWin(new TimeSpan(18,0,0), new TimeSpan(8,30,0));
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
                double slope = vwapSeries[0] - vwapSeries[1];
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
