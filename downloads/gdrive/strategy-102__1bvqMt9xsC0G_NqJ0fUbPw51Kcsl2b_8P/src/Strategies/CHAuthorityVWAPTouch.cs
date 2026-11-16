// -------------------------------------------------------------
// NinjaTrader 8 Strategy: CHAuthorityVWAP_Touch
// Purpose: Minimal "VWAP Touch & Reverse" entry variant to
//          complement CHAuthorityVWAP_Simple_Fixed (Cross & Go)
//          and CHAuthorityVWAP_Retest_v2 (Come Back & Go).
//
// Entry idea (long):
//   • Price remains ABOVE VWAP (authority intact)
//   • Current bar "touches" or comes NEAR VWAP within TolATR * ATR(14)
//   • Optional rejection wick: lower wick >= WickFrac * bar range
//   • Optional ConfirmBars of closes >= VWAP (compliance)
//   • Volume percentile within session >= VolPctMin
//   • Optional VWAP slope alignment (>= 0 for longs)
//   → Enter NEXT BAR in the authority direction (long).
// Short is symmetric.
//
// Exits (conservative but purpose-fit):
//   • STOP first at VWAP ± StopATR * ATR(14) (inside authority)
//   • PROFIT when price moves away from VWAP by TargetATR * ATR(14)
//     (directional distance from VWAP, measured each bar vs entry ATR)
//   • TIME stop after TimeStopMin minutes (bars on 1-min)
//
// Visible parameters kept tiny:
//   - Mode: TouchA / TouchB / TouchC / Custom (hard-wired presets)
//   - Apply Preset on Start (bool)
//   - Enable Longs / Enable Shorts
//   - Session (AllHours / RTH / PowerHours / EuropeOpen / AsiaOvernight)
//   - Use Market Exit On Touch (bool)
//   - Min Hold Bars (int)
//   - Debug Reasons (bool)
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
    public class CHAuthorityVWAP_Touch : Strategy
    {
        public enum ModeT { TouchA, TouchB, TouchC, Custom }
        public enum SessionProfile { AllHours, RTH, PowerHours, EuropeOpen, AsiaOvernight }

        [NinjaScriptProperty]
        [Display(Name = "Mode", GroupName = "Presets", Order = 0)]
        public ModeT Mode { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Apply Preset on Start", GroupName = "Presets", Order = 1)]
        public bool ApplyPresetOnStart { get; set; }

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
        [Display(Name = "Use Market Exit On Touch", GroupName = "Execution", Order = 0)]
        public bool UseMarketExitOnTouch { get; set; }

        [NinjaScriptProperty]
        [Range(0, 10)]
        [Display(Name = "Min Hold Bars", GroupName = "Execution", Order = 1)]
        public int MinHoldBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Debug Reasons", GroupName = "Diagnostics", Order = 0)]
        public bool DebugReasons { get; set; }

        // ---------- Backing fields (hidden in UI; set by Mode presets) ----------
        [Browsable(false)] private double VolPctMin = 0.90;   // 0..1
        [Browsable(false)] private int    VolPctLookback = 120;
        [Browsable(false)] private double TolATR = 0.20;       // Near-VWAP tolerance in ATRs
        [Browsable(false)] private int    ConfirmBars = 1;     // closes on authority side
        [Browsable(false)] private double WickFrac = 0.40;     // 0..1 minimal wick ratio
        [Browsable(false)] private bool   UseWickFilter = true;
        [Browsable(false)] private bool   SlopeAlign = true;   // longs need slope >= 0 (shorts <= 0)
        [Browsable(false)] private double StopATR = 0.60;      // Stop distance from VWAP
        [Browsable(false)] private double TargetATR = 1.00;    // Profit distance away from VWAP
        [Browsable(false)] private int    TimeStopMin = 60;    // time stop in minutes (bars)

        // ---------- Internals ----------
        private Series<double> vwapSeries;  // Session VWAP
        private ATR atr14;                  // ATR(14)
        private double cumPV, cumVol;       // Session accumulators
        private int sessionBars;            // bars since session start
        private int barsSinceEntryLocal;    // track holding time
        private double atrAtEntry;          // ATR snapshot at entry

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name                        = "CHAuthorityVWAP_Touch";
                Calculate                   = Calculate.OnBarClose;
                EntriesPerDirection         = 1;
                EntryHandling               = EntryHandling.AllEntries;
                IsUnmanaged                 = false;
                IsInstantiatedOnEachOptimizationIteration = true;

                // EOD behavior
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds    = 10;

                // Defaults
                Mode               = ModeT.TouchA;
                ApplyPresetOnStart = true;
                EnableLongs        = true;
                EnableShorts       = true;
                Session            = SessionProfile.AllHours;
                UseMarketExitOnTouch = true;
                MinHoldBars        = 1;
                DebugReasons       = false;

                Slippage = 1; // 1 tick market slippage
            }
            else if (State == State.Configure)
            {
                BarsRequiredToTrade = Math.Max(BarsRequiredToTrade, 120);
                if (ApplyPresetOnStart) ApplyMode();
            }
            else if (State == State.DataLoaded)
            {
                vwapSeries = new Series<double>(this);
                atr14      = ATR(14);
                ResetSessionAccumulators();
            }
        }

        private void ApplyMode()
        {
            switch (Mode)
            {
                case ModeT.TouchA:
                    VolPctMin=0.90; TolATR=0.20; ConfirmBars=1; UseWickFilter=true; WickFrac=0.40; SlopeAlign=true; StopATR=0.50; TargetATR=0.80; TimeStopMin=45; break;
                case ModeT.TouchB:
                    VolPctMin=0.80; TolATR=0.25; ConfirmBars=0; UseWickFilter=true; WickFrac=0.30; SlopeAlign=true; StopATR=0.60; TargetATR=1.00; TimeStopMin=60; break;
                case ModeT.TouchC:
                    VolPctMin=0.70; TolATR=0.30; ConfirmBars=0; UseWickFilter=false;                 SlopeAlign=false;StopATR=0.70; TargetATR=1.20; TimeStopMin=60; break;
                case ModeT.Custom:
                default:
                    break; // keep custom fields as-is
            }
        }

        private void ResetSessionAccumulators()
        {
            cumPV = 0; cumVol = 0; sessionBars = 0; barsSinceEntryLocal = 0; atrAtEntry = double.NaN;
        }

        // --- Utilities ---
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
                case SessionProfile.RTH:          return InWin(new TimeSpan(9,30,0),  new TimeSpan(16,0,0));
                case SessionProfile.PowerHours:   return InWin(new TimeSpan(10,0,0), new TimeSpan(12,0,0)) || InWin(new TimeSpan(13,30,0), new TimeSpan(15,30,0));
                case SessionProfile.EuropeOpen:   return InWin(new TimeSpan(3,0,0),  new TimeSpan(6,0,0));
                case SessionProfile.AsiaOvernight:return InWin(new TimeSpan(18,0,0), new TimeSpan(8,30,0));
                case SessionProfile.AllHours:
                default: return true;
            }
        }

        private double SessionVolumePercentile(int lookback)
        {
            int n = Math.Min(lookback, sessionBars + 1);
            if (n <= 1) return 0.0;
            int count = 0; double v0 = Volume[0];
            for (int i = 0; i < n; i++) if (Volume[i] <= v0) count++;
            return (double)count / n;
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < BarsRequiredToTrade) return;

            if (Bars.IsFirstBarOfSession) ResetSessionAccumulators();

            // Build session VWAP from typical price * volume
            double tp = (High[0] + Low[0] + Close[0]) / 3.0;
            double vol = Math.Max(Volume[0], 0);
            cumPV  += tp * vol;
            cumVol += vol;
            double vwapNow = cumVol > 0 ? cumPV / cumVol : Close[0];
            vwapSeries[0] = vwapNow;

            double atrv = Math.Max(1e-9, atr14[0]);

            if (Position.MarketPosition == MarketPosition.Flat && InSelectedSession(Time[0]))
            {
                // Touch or near-VWAP condition (no cross required)
                bool above = Close[0] >= vwapNow;
                bool below = Close[0] <= vwapNow;
                bool near  = Math.Abs(Close[0] - vwapNow) <= (TolATR * atrv) || Low[0] <= vwapNow && High[0] >= vwapNow; // touches intrabar counts as near

                // ConfirmBars of closes on authority side
                bool aboveConf = above; bool belowConf = below;
                for (int c = 1; c <= ConfirmBars; c++)
                {
                    if (CurrentBar < c) { aboveConf = belowConf = false; break; }
                    if (Close[c] < vwapSeries[c]) aboveConf = false;
                    if (Close[c] > vwapSeries[c]) belowConf = false;
                }

                // Wick rejection filter
                bool wickOKLong = true, wickOKShort = true;
                if (UseWickFilter)
                {
                    double range = Math.Max(1e-9, High[0] - Low[0]);
                    double lowerWick = Math.Min(Open[0], Close[0]) - Low[0];
                    double upperWick = High[0] - Math.Max(Open[0], Close[0]);
                    wickOKLong  = (lowerWick / range) >= WickFrac;
                    wickOKShort = (upperWick / range) >= WickFrac;
                }

                // Slope alignment (1-bar VWAP slope)
                double slope = vwapSeries[0] - vwapSeries[1];
                if (SlopeAlign)
                {
                    if (aboveConf && slope < 0) aboveConf = false;
                    if (belowConf && slope > 0) belowConf = false;
                }

                double volPct = SessionVolumePercentile(VolPctLookback);

                bool longSig  = EnableLongs  && near && aboveConf && wickOKLong  && (volPct >= VolPctMin);
                bool shortSig = EnableShorts && near && belowConf && wickOKShort && (volPct >= VolPctMin);

                if (longSig)
                {
                    atrAtEntry = atrv;
                    EnterLong(1, "LTouch");
                    barsSinceEntryLocal = 0;
                    if (DebugReasons) Print($"{Time[0]:yyyy-MM-dd HH:mm} LONG-TOUCH | tolATR={TolATR:F2} wickOK={wickOKLong} conf={ConfirmBars} volPct={volPct:F2} slopeOK={(slope>=0)}");
                }
                else if (shortSig)
                {
                    atrAtEntry = atrv;
                    EnterShort(1, "STouch");
                    barsSinceEntryLocal = 0;
                    if (DebugReasons) Print($"{Time[0]:yyyy-MM-dd HH:mm} SHORT-TOUCH | tolATR={TolATR:F2} wickOK={wickOKShort} conf={ConfirmBars} volPct={volPct:F2} slopeOK={(slope<=0)}");
                }
            }
            else if (Position.MarketPosition != MarketPosition.Flat)
            {
                barsSinceEntryLocal++;
                if (barsSinceEntryLocal < MinHoldBars) { sessionBars++; return; }

                // Profit = move away from VWAP by TargetATR * atrAtEntry
                double vwapTouch = vwapSeries[0];
                double stopLong  = vwapTouch - StopATR   * (double.IsNaN(atrAtEntry) ? atrv : atrAtEntry);
                double stopShort = vwapTouch + StopATR   * (double.IsNaN(atrAtEntry) ? atrv : atrAtEntry);
                double tgtLong   = vwapTouch + TargetATR * (double.IsNaN(atrAtEntry) ? atrv : atrAtEntry);
                double tgtShort  = vwapTouch - TargetATR * (double.IsNaN(atrAtEntry) ? atrv : atrAtEntry);

                if (UseMarketExitOnTouch)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        bool stopHit = Low[0]  <= stopLong;
                        bool tgtHit  = High[0] >= tgtLong;
                        bool timeOut = barsSinceEntryLocal >= TimeStopMin;
                        if (stopHit || tgtHit || timeOut) ExitLong();
                    }
                    else if (Position.MarketPosition == MarketPosition.Short)
                    {
                        bool stopHit = High[0] >= stopShort;
                        bool tgtHit  = Low[0]  <= tgtShort;
                        bool timeOut = barsSinceEntryLocal >= TimeStopMin;
                        if (stopHit || tgtHit || timeOut) ExitShort();
                    }
                }
                else
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        ExitLongStopMarket(0, true, 1, stopLong,  "LXStop",  "LTouch");
                        ExitLongLimit(     0, true, 1, tgtLong,   "LXTarget","LTouch");
                        if (barsSinceEntryLocal >= TimeStopMin) ExitLong();
                    }
                    else if (Position.MarketPosition == MarketPosition.Short)
                    {
                        ExitShortStopMarket(0, true, 1, stopShort, "SXStop",  "STouch");
                        ExitShortLimit(     0, true, 1, tgtShort,  "SXTarget","STouch");
                        if (barsSinceEntryLocal >= TimeStopMin) ExitShort();
                    }
                }
            }

            sessionBars++;
        }
    }
}
