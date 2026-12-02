// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 3-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 3-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class CHAuthorityVWAP_Touch (Strategy 102; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy_102/CHAuthorityVWAPTouch.cs
// Archive source: downloads/gdrive/strategy-102__1bvqMt9xsC0G_NqJ0fUbPw51Kcsl2b_8P/src/Strategies/CHAuthorityVWAPTouch.cs
// New settings and reference literals:
//   AtrPeriod (the author's literal: 14)
//   SlopeLookbackBars (the author's literal: 1)
//   TouchAMinVolumePercentile (the author's literal: 0.90)
//   TouchAToleranceAtr (the author's literal: 0.20)
//   TouchAConfirmBars (the author's literal: 1)
//   TouchAUseWickFilter (the author's literal: true)
//   TouchAMinWickFraction (the author's literal: 0.40)
//   TouchAAlignSlope (the author's literal: true)
//   TouchAStopAtr (the author's literal: 0.50)
//   TouchATargetAtr (the author's literal: 0.80)
//   TouchATimeStopBars (the author's literal: 45)
//   TouchBMinVolumePercentile (the author's literal: 0.80)
//   TouchBToleranceAtr (the author's literal: 0.25)
//   TouchBConfirmBars (the author's literal: 0)
//   TouchBUseWickFilter (the author's literal: true)
//   TouchBMinWickFraction (the author's literal: 0.30)
//   TouchBAlignSlope (the author's literal: true)
//   TouchBStopAtr (the author's literal: 0.60)
//   TouchBTargetAtr (the author's literal: 1.00)
//   TouchBTimeStopBars (the author's literal: 60)
//   TouchCMinVolumePercentile (the author's literal: 0.70)
//   TouchCToleranceAtr (the author's literal: 0.30)
//   TouchCConfirmBars (the author's literal: 0)
//   TouchCUseWickFilter (the author's literal: false)
//   TouchCAlignSlope (the author's literal: false)
//   TouchCStopAtr (the author's literal: 0.70)
//   TouchCTargetAtr (the author's literal: 1.20)
//   TouchCTimeStopBars (the author's literal: 60)
//   RthStartHour (the author's literal: 9)
//   RthStartMinute (the author's literal: 30)
//   RthStartSecond (the author's literal: 0)
//   RthEndHour (the author's literal: 16)
//   RthEndMinute (the author's literal: 0)
//   RthEndSecond (the author's literal: 0)
//   PowerMorningStartHour (the author's literal: 10)
//   PowerMorningStartMinute (the author's literal: 0)
//   PowerMorningStartSecond (the author's literal: 0)
//   PowerMorningEndHour (the author's literal: 12)
//   PowerMorningEndMinute (the author's literal: 0)
//   PowerMorningEndSecond (the author's literal: 0)
//   PowerAfternoonStartHour (the author's literal: 13)
//   PowerAfternoonStartMinute (the author's literal: 30)
//   PowerAfternoonStartSecond (the author's literal: 0)
//   PowerAfternoonEndHour (the author's literal: 15)
//   PowerAfternoonEndMinute (the author's literal: 30)
//   PowerAfternoonEndSecond (the author's literal: 0)
//   EuropeStartHour (the author's literal: 3)
//   EuropeStartMinute (the author's literal: 0)
//   EuropeStartSecond (the author's literal: 0)
//   EuropeEndHour (the author's literal: 6)
//   EuropeEndMinute (the author's literal: 0)
//   EuropeEndSecond (the author's literal: 0)
//   AsiaStartHour (the author's literal: 18)
//   AsiaStartMinute (the author's literal: 0)
//   AsiaStartSecond (the author's literal: 0)
//   AsiaEndHour (the author's literal: 8)
//   AsiaEndMinute (the author's literal: 30)
//   AsiaEndSecond (the author's literal: 0)
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

// -------------------------------------------------------------
// NinjaTrader 8 Strategy: CHAuthorityVWAP_Touch
// Purpose: Minimal "VWAP Touch & Reverse" entry variant to
//          complement CHAuthorityVWAP_Simple_Fixed (Cross & Go)
//          and CHAuthorityVWAP_Retest_v2 (Come Back & Go).
//
// Entry idea (long):
//   • Price remains ABOVE VWAPx (authority intact)
//   • Current bar "touches" or comes NEAR VWAP within TolATR * ATR(14)
//   • Optional rejection wick: lower wick >= WickFrac * bar range
//   • Optional ConfirmBars of closes >= VWAPx (compliance)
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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class CHAuthorityVWAP_TouchOptimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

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

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 120)]
        [Display(Name = "SlopeLookbackBars", Order = 2, GroupName = "0. Optimized version")]
        public int SlopeLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "TouchAMinVolumePercentile", Order = 3, GroupName = "0. Optimized version")]
        public double TouchAMinVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchAToleranceAtr", Order = 4, GroupName = "0. Optimized version")]
        public double TouchAToleranceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0, 120)]
        [Display(Name = "TouchAConfirmBars", Order = 5, GroupName = "0. Optimized version")]
        public int TouchAConfirmBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TouchAUseWickFilter", Order = 6, GroupName = "0. Optimized version")]
        public bool TouchAUseWickFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "TouchAMinWickFraction", Order = 7, GroupName = "0. Optimized version")]
        public double TouchAMinWickFraction { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TouchAAlignSlope", Order = 8, GroupName = "0. Optimized version")]
        public bool TouchAAlignSlope { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchAStopAtr", Order = 9, GroupName = "0. Optimized version")]
        public double TouchAStopAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchATargetAtr", Order = 10, GroupName = "0. Optimized version")]
        public double TouchATargetAtr { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TouchATimeStopBars", Order = 11, GroupName = "0. Optimized version")]
        public int TouchATimeStopBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "TouchBMinVolumePercentile", Order = 12, GroupName = "0. Optimized version")]
        public double TouchBMinVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchBToleranceAtr", Order = 13, GroupName = "0. Optimized version")]
        public double TouchBToleranceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0, 120)]
        [Display(Name = "TouchBConfirmBars", Order = 14, GroupName = "0. Optimized version")]
        public int TouchBConfirmBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TouchBUseWickFilter", Order = 15, GroupName = "0. Optimized version")]
        public bool TouchBUseWickFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "TouchBMinWickFraction", Order = 16, GroupName = "0. Optimized version")]
        public double TouchBMinWickFraction { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TouchBAlignSlope", Order = 17, GroupName = "0. Optimized version")]
        public bool TouchBAlignSlope { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchBStopAtr", Order = 18, GroupName = "0. Optimized version")]
        public double TouchBStopAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchBTargetAtr", Order = 19, GroupName = "0. Optimized version")]
        public double TouchBTargetAtr { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TouchBTimeStopBars", Order = 20, GroupName = "0. Optimized version")]
        public int TouchBTimeStopBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "TouchCMinVolumePercentile", Order = 21, GroupName = "0. Optimized version")]
        public double TouchCMinVolumePercentile { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchCToleranceAtr", Order = 22, GroupName = "0. Optimized version")]
        public double TouchCToleranceAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0, 120)]
        [Display(Name = "TouchCConfirmBars", Order = 23, GroupName = "0. Optimized version")]
        public int TouchCConfirmBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TouchCUseWickFilter", Order = 24, GroupName = "0. Optimized version")]
        public bool TouchCUseWickFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "TouchCAlignSlope", Order = 25, GroupName = "0. Optimized version")]
        public bool TouchCAlignSlope { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchCStopAtr", Order = 26, GroupName = "0. Optimized version")]
        public double TouchCStopAtr { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "TouchCTargetAtr", Order = 27, GroupName = "0. Optimized version")]
        public double TouchCTargetAtr { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TouchCTimeStopBars", Order = 28, GroupName = "0. Optimized version")]
        public int TouchCTimeStopBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "RthStartHour", Order = 29, GroupName = "0. Optimized version")]
        public int RthStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthStartMinute", Order = 30, GroupName = "0. Optimized version")]
        public int RthStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthStartSecond", Order = 31, GroupName = "0. Optimized version")]
        public int RthStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "RthEndHour", Order = 32, GroupName = "0. Optimized version")]
        public int RthEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthEndMinute", Order = 33, GroupName = "0. Optimized version")]
        public int RthEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "RthEndSecond", Order = 34, GroupName = "0. Optimized version")]
        public int RthEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerMorningStartHour", Order = 35, GroupName = "0. Optimized version")]
        public int PowerMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningStartMinute", Order = 36, GroupName = "0. Optimized version")]
        public int PowerMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningStartSecond", Order = 37, GroupName = "0. Optimized version")]
        public int PowerMorningStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerMorningEndHour", Order = 38, GroupName = "0. Optimized version")]
        public int PowerMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningEndMinute", Order = 39, GroupName = "0. Optimized version")]
        public int PowerMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerMorningEndSecond", Order = 40, GroupName = "0. Optimized version")]
        public int PowerMorningEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerAfternoonStartHour", Order = 41, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonStartMinute", Order = 42, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonStartSecond", Order = 43, GroupName = "0. Optimized version")]
        public int PowerAfternoonStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "PowerAfternoonEndHour", Order = 44, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonEndMinute", Order = 45, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "PowerAfternoonEndSecond", Order = 46, GroupName = "0. Optimized version")]
        public int PowerAfternoonEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EuropeStartHour", Order = 47, GroupName = "0. Optimized version")]
        public int EuropeStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeStartMinute", Order = 48, GroupName = "0. Optimized version")]
        public int EuropeStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeStartSecond", Order = 49, GroupName = "0. Optimized version")]
        public int EuropeStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EuropeEndHour", Order = 50, GroupName = "0. Optimized version")]
        public int EuropeEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeEndMinute", Order = 51, GroupName = "0. Optimized version")]
        public int EuropeEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EuropeEndSecond", Order = 52, GroupName = "0. Optimized version")]
        public int EuropeEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AsiaStartHour", Order = 53, GroupName = "0. Optimized version")]
        public int AsiaStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaStartMinute", Order = 54, GroupName = "0. Optimized version")]
        public int AsiaStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaStartSecond", Order = 55, GroupName = "0. Optimized version")]
        public int AsiaStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AsiaEndHour", Order = 56, GroupName = "0. Optimized version")]
        public int AsiaEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaEndMinute", Order = 57, GroupName = "0. Optimized version")]
        public int AsiaEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AsiaEndSecond", Order = 58, GroupName = "0. Optimized version")]
        public int AsiaEndSecond { get; set; }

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
                Name                        = "CHAuthorityVWAP_TouchOptimized";
                Description                 = "OPTIMIZED version of the author's open-source ATS class CHAuthorityVWAP_Touch (Strategy 102; not the author's settings).";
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

                AtrPeriod = 14;
                SlopeLookbackBars = 1;
                TouchAMinVolumePercentile = 0.90;
                TouchAToleranceAtr = 0.20;
                TouchAConfirmBars = 1;
                TouchAUseWickFilter = true;
                TouchAMinWickFraction = 0.40;
                TouchAAlignSlope = true;
                TouchAStopAtr = 0.50;
                TouchATargetAtr = 0.80;
                TouchATimeStopBars = 45;
                TouchBMinVolumePercentile = 0.80;
                TouchBToleranceAtr = 0.25;
                TouchBConfirmBars = 0;
                TouchBUseWickFilter = true;
                TouchBMinWickFraction = 0.30;
                TouchBAlignSlope = true;
                TouchBStopAtr = 0.60;
                TouchBTargetAtr = 1.00;
                TouchBTimeStopBars = 60;
                TouchCMinVolumePercentile = 0.70;
                TouchCToleranceAtr = 0.30;
                TouchCConfirmBars = 0;
                TouchCUseWickFilter = false;
                TouchCAlignSlope = false;
                TouchCStopAtr = 0.70;
                TouchCTargetAtr = 1.20;
                TouchCTimeStopBars = 60;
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
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 3-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                Session = SessionProfile.RTH; TouchAStopAtr = 0.7; TouchATargetAtr = 1.4; TouchATimeStopBars = 22; RthEndHour = 14;
            }
            else if (State == State.Configure)
            {
                BarsRequiredToTrade = Math.Max(BarsRequiredToTrade, 120);
                if (ApplyPresetOnStart) ApplyMode();
            }
            else if (State == State.DataLoaded)
            {
                vwapSeries = new Series<double>(this);
                atr14      = ATR(AtrPeriod);
                ResetSessionAccumulators();
            }
        }

        private void ApplyMode()
        {
            switch (Mode)
            {
                case ModeT.TouchA:
                    VolPctMin=TouchAMinVolumePercentile; TolATR=TouchAToleranceAtr; ConfirmBars=TouchAConfirmBars; UseWickFilter=TouchAUseWickFilter; WickFrac=TouchAMinWickFraction; SlopeAlign=TouchAAlignSlope; StopATR=TouchAStopAtr; TargetATR=TouchATargetAtr; TimeStopMin=TouchATimeStopBars; break;
                case ModeT.TouchB:
                    VolPctMin=TouchBMinVolumePercentile; TolATR=TouchBToleranceAtr; ConfirmBars=TouchBConfirmBars; UseWickFilter=TouchBUseWickFilter; WickFrac=TouchBMinWickFraction; SlopeAlign=TouchBAlignSlope; StopATR=TouchBStopAtr; TargetATR=TouchBTargetAtr; TimeStopMin=TouchBTimeStopBars; break;
                case ModeT.TouchC:
                    VolPctMin=TouchCMinVolumePercentile; TolATR=TouchCToleranceAtr; ConfirmBars=TouchCConfirmBars; UseWickFilter=TouchCUseWickFilter;                 SlopeAlign=TouchCAlignSlope;StopATR=TouchCStopAtr; TargetATR=TouchCTargetAtr; TimeStopMin=TouchCTimeStopBars; break;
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
                case SessionProfile.RTH:          return InWin(new TimeSpan(RthStartHour, RthStartMinute, RthStartSecond),  new TimeSpan(RthEndHour, RthEndMinute, RthEndSecond));
                case SessionProfile.PowerHours:   return InWin(new TimeSpan(PowerMorningStartHour, PowerMorningStartMinute, PowerMorningStartSecond), new TimeSpan(PowerMorningEndHour, PowerMorningEndMinute, PowerMorningEndSecond)) || InWin(new TimeSpan(PowerAfternoonStartHour, PowerAfternoonStartMinute, PowerAfternoonStartSecond), new TimeSpan(PowerAfternoonEndHour, PowerAfternoonEndMinute, PowerAfternoonEndSecond));
                case SessionProfile.EuropeOpen:   return InWin(new TimeSpan(EuropeStartHour, EuropeStartMinute, EuropeStartSecond),  new TimeSpan(EuropeEndHour, EuropeEndMinute, EuropeEndSecond));
                case SessionProfile.AsiaOvernight:return InWin(new TimeSpan(AsiaStartHour, AsiaStartMinute, AsiaStartSecond), new TimeSpan(AsiaEndHour, AsiaEndMinute, AsiaEndSecond));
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
                double slope = vwapSeries[0] - vwapSeries[SlopeLookbackBars];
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
