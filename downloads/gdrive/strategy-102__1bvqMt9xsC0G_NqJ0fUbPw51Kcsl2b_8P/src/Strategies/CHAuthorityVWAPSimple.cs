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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class CHAuthorityVWAP_Simple_Fixed : Strategy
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
                Name                        = "CHAuthorityVWAP_Simple_Fixed";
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
            switch (Mode)
            {
                case Mode3.AuthorityA: // k=5, z=1.0, vol>=0.90
                    KBars = 5; ZThrATR = 1.0; VolPctMin = 0.90; StopATR = 0.8; TimeStopMin = 60; break;
                case Mode3.AuthorityB: // k=8, z=1.0, vol>=0.90
                    KBars = 8; ZThrATR = 1.0; VolPctMin = 0.90; StopATR = 0.8; TimeStopMin = 60; break;
                case Mode3.AuthorityC: // k=8, z=1.0, vol>=0.70
                    KBars = 8; ZThrATR = 1.0; VolPctMin = 0.70; StopATR = 0.8; TimeStopMin = 60; break;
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
                case SessionProfile.RTH:         return InWin(new TimeSpan(9,30,0),  new TimeSpan(16,0,0));
                case SessionProfile.PowerHours:  return InWin(new TimeSpan(10,0,0), new TimeSpan(12,0,0)) || InWin(new TimeSpan(13,30,0), new TimeSpan(15,30,0));
                case SessionProfile.EuropeOpen:  return InWin(new TimeSpan(3,0,0),  new TimeSpan(6,0,0));
                case SessionProfile.AsiaOvernight:return InWin(new TimeSpan(18,0,0), new TimeSpan(8,30,0)); // crosses midnight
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
                double volPct = SessionVolumePercentile(120);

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
