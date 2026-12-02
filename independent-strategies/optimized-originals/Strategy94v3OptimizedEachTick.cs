// ---- OPTIMIZED EACH-TICK VARIANT (2026-12-01) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were chosen on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 90-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 90-minute bars, and set SL = 100, TP = 4, LongMacdUpperBound = 1, LongMacdLowerBound = -5, ShortMacdLowerBound = 1, ShortMacdUpperBound = -5 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed.
// The bar-close variant is Strategy94v3Optimized.cs; how both were made: README.md beside this file.
// Each-tick study of Strategy94v3. ScenarioFive forces OnEachTick in Configure. MaxEntriesPerBar defaults to 0 (unlimited).
// OPTIMIZED version of the author's open-source ATS class Strategy94v3 (Strategy 94; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_94v3/Strategy94v3.cs
// Download: downloads/gdrive/strategy-94v3__1tgX9nrgsA0HYkOc--W4YxzYkAsDjcJxC/src/Strategies/Strategy94v3.cs
// Each setting replaces the reference literal shown.
//   FastMacdPeriod (the author's literal: 8)
//   SlowMacdPeriod (the author's literal: 17)
//   MacdSmoothingPeriod (the author's literal: 9)
//   AtrPeriod (the author's literal: 14)
//   FastTrendPeriod (the author's literal: 20)
//   SlowTrendPeriod (the author's literal: 50)
//   CrossLookbackBars (the author's literal: 1)
//   MomentumReferenceBarsAgo (the author's literal: 1)
//   EnhancedLongMomentumMultiplier (the author's literal: 1.2)
//   StrongShortMomentumMultiplier (the author's literal: 0.8)
//   QuickReversalRecentBarsAgo (the author's literal: 1)
//   QuickReversalEarlierBarsAgo (the author's literal: 2)
//   QuickReversalMacdThreshold (the author's literal: 0)
//   LongMacdUpperBound (the author's literal: 6)
//   LongMacdLowerBound (the author's literal: -26)
//   ShortMacdLowerBound (the author's literal: 6)
//   ShortMacdUpperBound (the author's literal: -26)
//   OtherPresetExitMinutes (the author's literal: 21)
//   TimedExitMinutes (the author's literal: 5)
//   LongRangeLookbackBars (the author's literal: 5)
//   ShortRangeLookbackBars (the author's literal: 2)
//   RangeRatioThreshold (the author's literal: 0.7)
//   RecentTrueRangeBars (the author's literal: 3)
//   UnfilteredTimeStopMultiplier (the author's literal: 1.0)
//   OptimalTimeStopMultiplier (the author's literal: 1.0)
//   HighRiskTimeStopMultiplier (the author's literal: 0.6)
//   OtherTimeStopMultiplier (the author's literal: 0.8)
//   CycleResetGapDays (the author's literal: 3)
//   MorningOptimalStartHour (the author's literal: 6)
//   MorningOptimalStartMinute (the author's literal: 30)
//   MorningOptimalEndHour (the author's literal: 10)
//   MorningOptimalEndMinute (the author's literal: 30)
//   EveningOptimalStartHour (the author's literal: 20)
//   EveningOptimalStartMinute (the author's literal: 0)
//   EveningOptimalEndHour (the author's literal: 22)
//   EveningOptimalEndMinute (the author's literal: 30)
//   AfternoonRiskStartHour (the author's literal: 15)
//   AfternoonRiskStartMinute (the author's literal: 0)
//   AfternoonRiskEndHour (the author's literal: 16)
//   AfternoonRiskEndMinute (the author's literal: 0)
//   MorningRiskStartHour (the author's literal: 4)
//   MorningRiskStartMinute (the author's literal: 0)
//   MorningRiskEndHour (the author's literal: 6)
//   MorningRiskEndMinute (the author's literal: 0)
//   OvernightRiskStartHour (the author's literal: 23)
//   OvernightRiskStartMinute (the author's literal: 0)
//   OvernightRiskEndHour (the author's literal: 2)
//   OvernightRiskEndMinute (the author's literal: 0)
//   FridayRiskStartHour (the author's literal: 12)
//   FridayRiskStartMinute (the author's literal: 0)
//   MondayRiskEndHour (the author's literal: 7)
//   MondayRiskEndMinute (the author's literal: 0)
//   ClosingBlackoutStartHour (the author's literal: 15)
//   ClosingBlackoutStartMinute (the author's literal: 45)
//   ClosingBlackoutEndHour (the author's literal: 16)
//   ClosingBlackoutEndMinute (the author's literal: 0)
//   EnhancedLongMorningStartHour (the author's literal: 6)
//   EnhancedLongMorningStartMinute (the author's literal: 30)
//   EnhancedLongMorningEndHour (the author's literal: 12)
//   EnhancedLongMorningEndMinute (the author's literal: 30)
//   EnhancedLongEveningStartHour (the author's literal: 18)
//   EnhancedLongEveningStartMinute (the author's literal: 0)
//   EnhancedLongEveningEndHour (the author's literal: 22)
//   EnhancedLongEveningEndMinute (the author's literal: 0)
//   StrongShortMorningStartHour (the author's literal: 6)
//   StrongShortMorningStartMinute (the author's literal: 30)
//   StrongShortMorningEndHour (the author's literal: 12)
//   StrongShortMorningEndMinute (the author's literal: 30)
//   StrongShortEveningStartHour (the author's literal: 20)
//   StrongShortEveningStartMinute (the author's literal: 30)
//   StrongShortEveningEndHour (the author's literal: 23)
//   StrongShortEveningEndMinute (the author's literal: 30)
//   LongValueMorningStartHour (the author's literal: 7)
//   LongValueMorningStartMinute (the author's literal: 30)
//   LongValueMorningEndHour (the author's literal: 11)
//   LongValueMorningEndMinute (the author's literal: 0)
//   LongValueEveningStartHour (the author's literal: 20)
//   LongValueEveningStartMinute (the author's literal: 0)
//   LongValueEveningEndHour (the author's literal: 22)
//   LongValueEveningEndMinute (the author's literal: 0)
//   ShortMomentumMorningStartHour (the author's literal: 8)
//   ShortMomentumMorningStartMinute (the author's literal: 0)
//   ShortMomentumMorningEndHour (the author's literal: 10)
//   ShortMomentumMorningEndMinute (the author's literal: 30)
//   ShortMomentumEveningStartHour (the author's literal: 18)
//   ShortMomentumEveningStartMinute (the author's literal: 0)
//   ShortMomentumEveningEndHour (the author's literal: 21)
//   ShortMomentumEveningEndMinute (the author's literal: 0)
//   ShortMomentumBlackoutStartHour (the author's literal: 22)
//   ShortMomentumBlackoutStartMinute (the author's literal: 0)
//   ShortMomentumBlackoutEndHour (the author's literal: 6)
//   ShortMomentumBlackoutEndMinute (the author's literal: 0)
//   HighRiskQualityThreshold (the author's literal: 0.9)
//   OffHoursQualityThreshold (the author's literal: 0.9)
//   UnratedSignalQuality (the author's literal: 0.5)
//   LossStreakQualityThreshold (the author's literal: 0.9)
//   SingleLossQualityThreshold (the author's literal: 0.8)
//   ClusterQualityThreshold (the author's literal: 0.9)
//   MinimumWinRate (the author's literal: 0.5)
//   QualityLossStreakLength (the author's literal: 2)
//   SingleLossCount (the author's literal: 1)
//   WinRateWarmupTrades (the author's literal: 10)
//   RepeatSignalDelayMinutes (the author's literal: 30)
//   UnfavoredSequenceDelayMinutes (the author's literal: 15)
//   ClusterRegimeSizeFactor (the author's literal: 0.7)
//   NormalRegimeSizeFactor (the author's literal: 1.0)
//   AtrAveragePeriod (the author's literal: 14)
//   StrongMomentumStopMultiplier (the author's literal: 0.7)
//   ValueOrQuickStopMultiplier (the author's literal: 0.8)
//   ReversalOrRetracementStopMultiplier (the author's literal: 1.1)
//   ClusterStopMultiplier (the author's literal: 0.8)
//   HighAtrStopThreshold (the author's literal: 1.3)
//   HighAtrStopMultiplier (the author's literal: 1.1)
//   LossStreakStopMultiplier (the author's literal: 0.9)
//   StopLossStreakLength (the author's literal: 2)
//   EarlyExitTimeDivisor (the author's literal: 2)
//   ScaleOutProfitThresholdTicks (the author's literal: 0)
//   MinimumPositionSize (the author's literal: 1)
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
using PerfUnit = NinjaTrader.Cbi.PerformanceUnit;
#endregion

//This namespace holds Strategies in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy94v3OptimizedEachTick : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

        private int entriesThisBar;
        private int PreviousCrossupBid;
        private int PreviouscrossdownBid;
        private int PreviouscrossaboveMACDbid;
        private int PreviouscrossdownMACD;
        private int PreviouscrossaboveMACD;
        
        // Track entry times for time-based exits
        private Dictionary<string, DateTime> entryTimes;
        
        // Cycle tracking variables
        private DateTime lastTradingDay = DateTime.MinValue;
        private int consecutiveTradingDays = 0;
        private int totalTradesInDay = 0;
        private int winningTradesInDay = 0;
        private double totalProfitInDay = 0;
        private int cycleDay = 0;  // 0=Reset, 1=Day1, 2=Day2, 3=Day3
        private bool newTradingDay = false;
        
        // Trade tracking for current day
        private List<DateTime> todaysTradeEntries = new List<DateTime>();
        private double todaysProfit = 0;
        private bool hadTradesToday = false;

        private MACD MACD1;
        private ATR ATR1;
        private SMA SMA20;
        private SMA SMA50;

        // New variables for enhanced strategy
        private bool IsOptimalTimeWindow = false;
        private bool IsHighRiskTimeWindow = false;
        private double MAEMultiplier = 1.0;
        private bool IsRangeMarket = true;
        private bool IsVolatilityCluster = false;
        private int ConsecutiveLosses = 0;
        private List<bool> RecentTradeResults = new List<bool>();
        private string LastSignalType = "";
        private DateTime LastSignalTime = DateTime.MinValue;
        private int TradesInLastHour = 0;
        private int TotalTrades = 0;
        private int WinningTrades = 0;
        private int ConsecutiveWins = 0;

        // Signal quality ratings based on historical performance
        private Dictionary<string, double> SignalQualityRating = new Dictionary<string, double>()
        {
            {"LongEnhancedMomentum", 1.0},
            {"ShortStrongMomentum", 1.0},
            {"LongValue", 0.9},
            {"ShortMomentumContinuation", 0.8},
            {"LongMomentum", 0.7},
            {"ShortMomentum", 0.6},
            {"LongRetracement", 0.6},
            {"LongQuickReversal", 0.7},
            {"ShortValue", 0.7},
            {"LongReversal", 0.6}
        };
        
        #region Strategy Properties

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxEntriesPerBar", Order = 0, GroupName = "0. Optimized version")]
        public int MaxEntriesPerBar { get; set; }

        [NinjaScriptProperty]
        [Display(Name="Scenario", Order=1, GroupName="Strategy Presets")]
        public ScenarioType SelectedScenario { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="SL", Order=2, GroupName="Risk Parameters")]
        public int SL { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name="TP", Order=3, GroupName="Risk Parameters")]
        public int TP { get; set; }

        [NinjaScriptProperty]
        [Range(-100, int.MaxValue)]
        [Display(Name="Limitlong", Order=4, GroupName="Entry Parameters")]
        public int Limitlong { get; set; }

        [NinjaScriptProperty]
        [Range(-100, int.MaxValue)]
        [Display(Name="Limitshort", Order=5, GroupName="Entry Parameters")]
        public int Limitshort { get; set; }

        #endregion
        
        #region Optimized Settings

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FastMacdPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int FastMacdPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SlowMacdPeriod", Order = 2, GroupName = "0. Optimized version")]
        public int SlowMacdPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSmoothingPeriod", Order = 3, GroupName = "0. Optimized version")]
        public int MacdSmoothingPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 4, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FastTrendPeriod", Order = 5, GroupName = "0. Optimized version")]
        public int FastTrendPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SlowTrendPeriod", Order = 6, GroupName = "0. Optimized version")]
        public int SlowTrendPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CrossLookbackBars", Order = 7, GroupName = "0. Optimized version")]
        public int CrossLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "MomentumReferenceBarsAgo", Order = 8, GroupName = "0. Optimized version")]
        public int MomentumReferenceBarsAgo { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "EnhancedLongMomentumMultiplier", Order = 9, GroupName = "0. Optimized version")]
        public double EnhancedLongMomentumMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "StrongShortMomentumMultiplier", Order = 10, GroupName = "0. Optimized version")]
        public double StrongShortMomentumMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "QuickReversalRecentBarsAgo", Order = 11, GroupName = "0. Optimized version")]
        public int QuickReversalRecentBarsAgo { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "QuickReversalEarlierBarsAgo", Order = 12, GroupName = "0. Optimized version")]
        public int QuickReversalEarlierBarsAgo { get; set; }

        [NinjaScriptProperty]
        [Range(int.MinValue, int.MaxValue)]
        [Display(Name = "QuickReversalMacdThreshold", Order = 13, GroupName = "0. Optimized version")]
        public int QuickReversalMacdThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(int.MinValue, int.MaxValue)]
        [Display(Name = "LongMacdUpperBound", Order = 14, GroupName = "0. Optimized version")]
        public int LongMacdUpperBound { get; set; }

        [NinjaScriptProperty]
        [Range(int.MinValue, int.MaxValue)]
        [Display(Name = "LongMacdLowerBound", Order = 15, GroupName = "0. Optimized version")]
        public int LongMacdLowerBound { get; set; }

        [NinjaScriptProperty]
        [Range(int.MinValue, int.MaxValue)]
        [Display(Name = "ShortMacdLowerBound", Order = 16, GroupName = "0. Optimized version")]
        public int ShortMacdLowerBound { get; set; }

        [NinjaScriptProperty]
        [Range(int.MinValue, int.MaxValue)]
        [Display(Name = "ShortMacdUpperBound", Order = 17, GroupName = "0. Optimized version")]
        public int ShortMacdUpperBound { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "OtherPresetExitMinutes", Order = 18, GroupName = "0. Optimized version")]
        public int OtherPresetExitMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TimedExitMinutes", Order = 19, GroupName = "0. Optimized version")]
        public int TimedExitMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LongRangeLookbackBars", Order = 20, GroupName = "0. Optimized version")]
        public int LongRangeLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ShortRangeLookbackBars", Order = 21, GroupName = "0. Optimized version")]
        public int ShortRangeLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "RangeRatioThreshold", Order = 22, GroupName = "0. Optimized version")]
        public double RangeRatioThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RecentTrueRangeBars", Order = 23, GroupName = "0. Optimized version")]
        public int RecentTrueRangeBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "UnfilteredTimeStopMultiplier", Order = 24, GroupName = "0. Optimized version")]
        public double UnfilteredTimeStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "OptimalTimeStopMultiplier", Order = 25, GroupName = "0. Optimized version")]
        public double OptimalTimeStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "HighRiskTimeStopMultiplier", Order = 26, GroupName = "0. Optimized version")]
        public double HighRiskTimeStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "OtherTimeStopMultiplier", Order = 27, GroupName = "0. Optimized version")]
        public double OtherTimeStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "CycleResetGapDays", Order = 28, GroupName = "0. Optimized version")]
        public int CycleResetGapDays { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "MorningOptimalStartHour", Order = 29, GroupName = "0. Optimized version")]
        public int MorningOptimalStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "MorningOptimalStartMinute", Order = 30, GroupName = "0. Optimized version")]
        public int MorningOptimalStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "MorningOptimalEndHour", Order = 31, GroupName = "0. Optimized version")]
        public int MorningOptimalEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "MorningOptimalEndMinute", Order = 32, GroupName = "0. Optimized version")]
        public int MorningOptimalEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EveningOptimalStartHour", Order = 33, GroupName = "0. Optimized version")]
        public int EveningOptimalStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EveningOptimalStartMinute", Order = 34, GroupName = "0. Optimized version")]
        public int EveningOptimalStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EveningOptimalEndHour", Order = 35, GroupName = "0. Optimized version")]
        public int EveningOptimalEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EveningOptimalEndMinute", Order = 36, GroupName = "0. Optimized version")]
        public int EveningOptimalEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AfternoonRiskStartHour", Order = 37, GroupName = "0. Optimized version")]
        public int AfternoonRiskStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AfternoonRiskStartMinute", Order = 38, GroupName = "0. Optimized version")]
        public int AfternoonRiskStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "AfternoonRiskEndHour", Order = 39, GroupName = "0. Optimized version")]
        public int AfternoonRiskEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "AfternoonRiskEndMinute", Order = 40, GroupName = "0. Optimized version")]
        public int AfternoonRiskEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "MorningRiskStartHour", Order = 41, GroupName = "0. Optimized version")]
        public int MorningRiskStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "MorningRiskStartMinute", Order = 42, GroupName = "0. Optimized version")]
        public int MorningRiskStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "MorningRiskEndHour", Order = 43, GroupName = "0. Optimized version")]
        public int MorningRiskEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "MorningRiskEndMinute", Order = 44, GroupName = "0. Optimized version")]
        public int MorningRiskEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "OvernightRiskStartHour", Order = 45, GroupName = "0. Optimized version")]
        public int OvernightRiskStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "OvernightRiskStartMinute", Order = 46, GroupName = "0. Optimized version")]
        public int OvernightRiskStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "OvernightRiskEndHour", Order = 47, GroupName = "0. Optimized version")]
        public int OvernightRiskEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "OvernightRiskEndMinute", Order = 48, GroupName = "0. Optimized version")]
        public int OvernightRiskEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "FridayRiskStartHour", Order = 49, GroupName = "0. Optimized version")]
        public int FridayRiskStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "FridayRiskStartMinute", Order = 50, GroupName = "0. Optimized version")]
        public int FridayRiskStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "MondayRiskEndHour", Order = 51, GroupName = "0. Optimized version")]
        public int MondayRiskEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "MondayRiskEndMinute", Order = 52, GroupName = "0. Optimized version")]
        public int MondayRiskEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ClosingBlackoutStartHour", Order = 53, GroupName = "0. Optimized version")]
        public int ClosingBlackoutStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ClosingBlackoutStartMinute", Order = 54, GroupName = "0. Optimized version")]
        public int ClosingBlackoutStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ClosingBlackoutEndHour", Order = 55, GroupName = "0. Optimized version")]
        public int ClosingBlackoutEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ClosingBlackoutEndMinute", Order = 56, GroupName = "0. Optimized version")]
        public int ClosingBlackoutEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EnhancedLongMorningStartHour", Order = 57, GroupName = "0. Optimized version")]
        public int EnhancedLongMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EnhancedLongMorningStartMinute", Order = 58, GroupName = "0. Optimized version")]
        public int EnhancedLongMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EnhancedLongMorningEndHour", Order = 59, GroupName = "0. Optimized version")]
        public int EnhancedLongMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EnhancedLongMorningEndMinute", Order = 60, GroupName = "0. Optimized version")]
        public int EnhancedLongMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EnhancedLongEveningStartHour", Order = 61, GroupName = "0. Optimized version")]
        public int EnhancedLongEveningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EnhancedLongEveningStartMinute", Order = 62, GroupName = "0. Optimized version")]
        public int EnhancedLongEveningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EnhancedLongEveningEndHour", Order = 63, GroupName = "0. Optimized version")]
        public int EnhancedLongEveningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EnhancedLongEveningEndMinute", Order = 64, GroupName = "0. Optimized version")]
        public int EnhancedLongEveningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "StrongShortMorningStartHour", Order = 65, GroupName = "0. Optimized version")]
        public int StrongShortMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "StrongShortMorningStartMinute", Order = 66, GroupName = "0. Optimized version")]
        public int StrongShortMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "StrongShortMorningEndHour", Order = 67, GroupName = "0. Optimized version")]
        public int StrongShortMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "StrongShortMorningEndMinute", Order = 68, GroupName = "0. Optimized version")]
        public int StrongShortMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "StrongShortEveningStartHour", Order = 69, GroupName = "0. Optimized version")]
        public int StrongShortEveningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "StrongShortEveningStartMinute", Order = 70, GroupName = "0. Optimized version")]
        public int StrongShortEveningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "StrongShortEveningEndHour", Order = 71, GroupName = "0. Optimized version")]
        public int StrongShortEveningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "StrongShortEveningEndMinute", Order = 72, GroupName = "0. Optimized version")]
        public int StrongShortEveningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "LongValueMorningStartHour", Order = 73, GroupName = "0. Optimized version")]
        public int LongValueMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "LongValueMorningStartMinute", Order = 74, GroupName = "0. Optimized version")]
        public int LongValueMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "LongValueMorningEndHour", Order = 75, GroupName = "0. Optimized version")]
        public int LongValueMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "LongValueMorningEndMinute", Order = 76, GroupName = "0. Optimized version")]
        public int LongValueMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "LongValueEveningStartHour", Order = 77, GroupName = "0. Optimized version")]
        public int LongValueEveningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "LongValueEveningStartMinute", Order = 78, GroupName = "0. Optimized version")]
        public int LongValueEveningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "LongValueEveningEndHour", Order = 79, GroupName = "0. Optimized version")]
        public int LongValueEveningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "LongValueEveningEndMinute", Order = 80, GroupName = "0. Optimized version")]
        public int LongValueEveningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ShortMomentumMorningStartHour", Order = 81, GroupName = "0. Optimized version")]
        public int ShortMomentumMorningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ShortMomentumMorningStartMinute", Order = 82, GroupName = "0. Optimized version")]
        public int ShortMomentumMorningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ShortMomentumMorningEndHour", Order = 83, GroupName = "0. Optimized version")]
        public int ShortMomentumMorningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ShortMomentumMorningEndMinute", Order = 84, GroupName = "0. Optimized version")]
        public int ShortMomentumMorningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ShortMomentumEveningStartHour", Order = 85, GroupName = "0. Optimized version")]
        public int ShortMomentumEveningStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ShortMomentumEveningStartMinute", Order = 86, GroupName = "0. Optimized version")]
        public int ShortMomentumEveningStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ShortMomentumEveningEndHour", Order = 87, GroupName = "0. Optimized version")]
        public int ShortMomentumEveningEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ShortMomentumEveningEndMinute", Order = 88, GroupName = "0. Optimized version")]
        public int ShortMomentumEveningEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ShortMomentumBlackoutStartHour", Order = 89, GroupName = "0. Optimized version")]
        public int ShortMomentumBlackoutStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ShortMomentumBlackoutStartMinute", Order = 90, GroupName = "0. Optimized version")]
        public int ShortMomentumBlackoutStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "ShortMomentumBlackoutEndHour", Order = 91, GroupName = "0. Optimized version")]
        public int ShortMomentumBlackoutEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "ShortMomentumBlackoutEndMinute", Order = 92, GroupName = "0. Optimized version")]
        public int ShortMomentumBlackoutEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "HighRiskQualityThreshold", Order = 93, GroupName = "0. Optimized version")]
        public double HighRiskQualityThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "OffHoursQualityThreshold", Order = 94, GroupName = "0. Optimized version")]
        public double OffHoursQualityThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "UnratedSignalQuality", Order = 95, GroupName = "0. Optimized version")]
        public double UnratedSignalQuality { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "LossStreakQualityThreshold", Order = 96, GroupName = "0. Optimized version")]
        public double LossStreakQualityThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "SingleLossQualityThreshold", Order = 97, GroupName = "0. Optimized version")]
        public double SingleLossQualityThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "ClusterQualityThreshold", Order = 98, GroupName = "0. Optimized version")]
        public double ClusterQualityThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "MinimumWinRate", Order = 99, GroupName = "0. Optimized version")]
        public double MinimumWinRate { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "QualityLossStreakLength", Order = 100, GroupName = "0. Optimized version")]
        public int QualityLossStreakLength { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SingleLossCount", Order = 101, GroupName = "0. Optimized version")]
        public int SingleLossCount { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "WinRateWarmupTrades", Order = 102, GroupName = "0. Optimized version")]
        public int WinRateWarmupTrades { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "RepeatSignalDelayMinutes", Order = 103, GroupName = "0. Optimized version")]
        public int RepeatSignalDelayMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "UnfavoredSequenceDelayMinutes", Order = 104, GroupName = "0. Optimized version")]
        public int UnfavoredSequenceDelayMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ClusterRegimeSizeFactor", Order = 105, GroupName = "0. Optimized version")]
        public double ClusterRegimeSizeFactor { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "NormalRegimeSizeFactor", Order = 106, GroupName = "0. Optimized version")]
        public double NormalRegimeSizeFactor { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrAveragePeriod", Order = 107, GroupName = "0. Optimized version")]
        public int AtrAveragePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "StrongMomentumStopMultiplier", Order = 108, GroupName = "0. Optimized version")]
        public double StrongMomentumStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ValueOrQuickStopMultiplier", Order = 109, GroupName = "0. Optimized version")]
        public double ValueOrQuickStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ReversalOrRetracementStopMultiplier", Order = 110, GroupName = "0. Optimized version")]
        public double ReversalOrRetracementStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "ClusterStopMultiplier", Order = 111, GroupName = "0. Optimized version")]
        public double ClusterStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "HighAtrStopThreshold", Order = 112, GroupName = "0. Optimized version")]
        public double HighAtrStopThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "HighAtrStopMultiplier", Order = 113, GroupName = "0. Optimized version")]
        public double HighAtrStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "LossStreakStopMultiplier", Order = 114, GroupName = "0. Optimized version")]
        public double LossStreakStopMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossStreakLength", Order = 115, GroupName = "0. Optimized version")]
        public int StopLossStreakLength { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "EarlyExitTimeDivisor", Order = 116, GroupName = "0. Optimized version")]
        public int EarlyExitTimeDivisor { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ScaleOutProfitThresholdTicks", Order = 117, GroupName = "0. Optimized version")]
        public int ScaleOutProfitThresholdTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinimumPositionSize", Order = 118, GroupName = "0. Optimized version")]
        public int MinimumPositionSize { get; set; }

        #endregion

        #region Internal Scenario-Controlled Properties
        
        // These are controlled by scenario selection and not user-configurable
        private int MACDtop;
        private int MACDbottom;
        private int MACDtopShort;
        private int MACDbottomShort;
        private bool EnableTimeExit;
        private int TimeExitMinutes;
        private int ScaleOutPercentage;
        private bool EnableTimeFiltering;
        private bool EnableSignalQuality;
        private bool EnableAdaptiveStops;
        private bool EnableRangeFilter;
        private bool EnableTrendFilter;
        private bool EnableEarlyPartialExit;
        private bool EnableCycleOptimization;
        
        // Position size variables that need to be fields, not constants
        private int Day1PositionSize = 5;
        private int Day2PositionSize = 8;
        private int Day3PositionSize = 10;
        private int ResetPositionSize = 5;
        private int MaxTradesPerHour = 5;
        private double VolatilityThreshold = 1.5;
        private int EarlyExitProfitTicks = 50;
        
        #endregion
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"OPTIMIZED version of the author's open-source ATS class Strategy94v3 (Strategy 94; not the author's settings). Enhanced version of Strategy94 with 6 preset scenarios including Scenario 5 for 5-minute exits and Scenario 6 for 5-minute exits without cycle optimization";
                Name = "Strategy94v3OptimizedEachTick";
                MaxEntriesPerBar = 0;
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
                
                // Default scenario type
                SelectedScenario = ScenarioType.Default;
                
                // Default standard parameters (user-configurable)
                SL = 500;
                TP = 20;
                Limitlong = 0;
                Limitshort = 0;
                
                FastMacdPeriod = 8;
                SlowMacdPeriod = 17;
                MacdSmoothingPeriod = 9;
                AtrPeriod = 14;
                FastTrendPeriod = 20;
                SlowTrendPeriod = 50;
                CrossLookbackBars = 1;
                MomentumReferenceBarsAgo = 1;
                EnhancedLongMomentumMultiplier = 1.2;
                StrongShortMomentumMultiplier = 0.8;
                QuickReversalRecentBarsAgo = 1;
                QuickReversalEarlierBarsAgo = 2;
                QuickReversalMacdThreshold = 0;
                LongMacdUpperBound = 6;
                LongMacdLowerBound = -26;
                ShortMacdLowerBound = 6;
                ShortMacdUpperBound = -26;
                OtherPresetExitMinutes = 21;
                TimedExitMinutes = 5;
                LongRangeLookbackBars = 5;
                ShortRangeLookbackBars = 2;
                RangeRatioThreshold = 0.7;
                RecentTrueRangeBars = 3;
                UnfilteredTimeStopMultiplier = 1.0;
                OptimalTimeStopMultiplier = 1.0;
                HighRiskTimeStopMultiplier = 0.6;
                OtherTimeStopMultiplier = 0.8;
                CycleResetGapDays = 3;
                MorningOptimalStartHour = 6;
                MorningOptimalStartMinute = 30;
                MorningOptimalEndHour = 10;
                MorningOptimalEndMinute = 30;
                EveningOptimalStartHour = 20;
                EveningOptimalStartMinute = 0;
                EveningOptimalEndHour = 22;
                EveningOptimalEndMinute = 30;
                AfternoonRiskStartHour = 15;
                AfternoonRiskStartMinute = 0;
                AfternoonRiskEndHour = 16;
                AfternoonRiskEndMinute = 0;
                MorningRiskStartHour = 4;
                MorningRiskStartMinute = 0;
                MorningRiskEndHour = 6;
                MorningRiskEndMinute = 0;
                OvernightRiskStartHour = 23;
                OvernightRiskStartMinute = 0;
                OvernightRiskEndHour = 2;
                OvernightRiskEndMinute = 0;
                FridayRiskStartHour = 12;
                FridayRiskStartMinute = 0;
                MondayRiskEndHour = 7;
                MondayRiskEndMinute = 0;
                ClosingBlackoutStartHour = 15;
                ClosingBlackoutStartMinute = 45;
                ClosingBlackoutEndHour = 16;
                ClosingBlackoutEndMinute = 0;
                EnhancedLongMorningStartHour = 6;
                EnhancedLongMorningStartMinute = 30;
                EnhancedLongMorningEndHour = 12;
                EnhancedLongMorningEndMinute = 30;
                EnhancedLongEveningStartHour = 18;
                EnhancedLongEveningStartMinute = 0;
                EnhancedLongEveningEndHour = 22;
                EnhancedLongEveningEndMinute = 0;
                StrongShortMorningStartHour = 6;
                StrongShortMorningStartMinute = 30;
                StrongShortMorningEndHour = 12;
                StrongShortMorningEndMinute = 30;
                StrongShortEveningStartHour = 20;
                StrongShortEveningStartMinute = 30;
                StrongShortEveningEndHour = 23;
                StrongShortEveningEndMinute = 30;
                LongValueMorningStartHour = 7;
                LongValueMorningStartMinute = 30;
                LongValueMorningEndHour = 11;
                LongValueMorningEndMinute = 0;
                LongValueEveningStartHour = 20;
                LongValueEveningStartMinute = 0;
                LongValueEveningEndHour = 22;
                LongValueEveningEndMinute = 0;
                ShortMomentumMorningStartHour = 8;
                ShortMomentumMorningStartMinute = 0;
                ShortMomentumMorningEndHour = 10;
                ShortMomentumMorningEndMinute = 30;
                ShortMomentumEveningStartHour = 18;
                ShortMomentumEveningStartMinute = 0;
                ShortMomentumEveningEndHour = 21;
                ShortMomentumEveningEndMinute = 0;
                ShortMomentumBlackoutStartHour = 22;
                ShortMomentumBlackoutStartMinute = 0;
                ShortMomentumBlackoutEndHour = 6;
                ShortMomentumBlackoutEndMinute = 0;
                HighRiskQualityThreshold = 0.9;
                OffHoursQualityThreshold = 0.9;
                UnratedSignalQuality = 0.5;
                LossStreakQualityThreshold = 0.9;
                SingleLossQualityThreshold = 0.8;
                ClusterQualityThreshold = 0.9;
                MinimumWinRate = 0.5;
                QualityLossStreakLength = 2;
                SingleLossCount = 1;
                WinRateWarmupTrades = 10;
                RepeatSignalDelayMinutes = 30;
                UnfavoredSequenceDelayMinutes = 15;
                ClusterRegimeSizeFactor = 0.7;
                NormalRegimeSizeFactor = 1.0;
                AtrAveragePeriod = 14;
                StrongMomentumStopMultiplier = 0.7;
                ValueOrQuickStopMultiplier = 0.8;
                ReversalOrRetracementStopMultiplier = 1.1;
                ClusterStopMultiplier = 0.8;
                HighAtrStopThreshold = 1.3;
                HighAtrStopMultiplier = 1.1;
                LossStreakStopMultiplier = 0.9;
                StopLossStreakLength = 2;
                EarlyExitTimeDivisor = 2;
                ScaleOutProfitThresholdTicks = 0;
                MinimumPositionSize = 1;

                // Initialize reference points
                PreviousCrossupBid = 1;
                PreviouscrossdownBid = 1;
                PreviouscrossaboveMACDbid = 1;
                PreviouscrossdownMACD = 1;
                PreviouscrossaboveMACD = 1;
                // ---- OPTIMIZED DEFAULTS (each-tick variant, chosen 2026-12-01 on the tick history). The lines above are the values this class started from. ----
                SelectedScenario = ScenarioType.ScenarioFive; TimedExitMinutes = 175; MorningOptimalStartHour = 5; MorningOptimalEndHour = 9;
                EveningOptimalStartHour = 19; EveningOptimalEndHour = 21; AfternoonRiskStartHour = 14; AfternoonRiskEndHour = 15;
                MorningRiskStartHour = 3; MorningRiskEndHour = 5; OvernightRiskStartHour = 22; OvernightRiskEndHour = 1;
                FridayRiskStartHour = 11; MondayRiskEndHour = 6; ClosingBlackoutStartHour = 14; ClosingBlackoutEndHour = 15;
                EnhancedLongMorningStartHour = 5; EnhancedLongMorningEndHour = 11; EnhancedLongEveningStartHour = 17;
                EnhancedLongEveningEndHour = 21; StrongShortMorningStartHour = 5; StrongShortMorningEndHour = 11; StrongShortEveningStartHour = 19;
                StrongShortEveningEndHour = 22; LongValueMorningStartHour = 6; LongValueMorningEndHour = 10; LongValueEveningStartHour = 19;
                LongValueEveningEndHour = 21; ShortMomentumMorningStartHour = 7; ShortMomentumMorningEndHour = 9; ShortMomentumEveningStartHour = 17;
                ShortMomentumEveningEndHour = 20; ShortMomentumBlackoutStartHour = 21; ShortMomentumBlackoutEndHour = 5;
                ClusterRegimeSizeFactor = 0; NormalRegimeSizeFactor = 0; MinimumPositionSize = 5;
            }
            else if (State == State.Configure)
            {
                // Apply preset parameters if a scenario is selected
                ApplyScenarioParameters();
                
                // CRITICAL: Force OnEachTick for Scenario 5 AFTER parameters are applied
                if (SelectedScenario == ScenarioType.ScenarioFive)
                {
                    Calculate = Calculate.OnEachTick;
                }
                
                // If primary series is not already 15 minutes, add a 15-minute series
                if (BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 15)
                {
                    AddDataSeries(BarsPeriodType.Minute, 15);
                }
                
                // Set up profit target and stop loss
                SetProfitTarget("", CalculationMode.Ticks, TP);
                SetStopLoss("", CalculationMode.Ticks, SL, false);
            }
            else if (State == State.DataLoaded)
            {
                // Initialize indicators
                MACD1 = MACD(FastMacdPeriod, SlowMacdPeriod, MacdSmoothingPeriod);
                ATR1 = ATR(AtrPeriod);
                SMA20 = SMA(FastTrendPeriod);
                SMA50 = SMA(SlowTrendPeriod);
                
                // Initialize entry times tracking
                entryTimes = new Dictionary<string, DateTime>();
                
                // Initialize cycle tracking
                todaysTradeEntries = new List<DateTime>();
                RecentTradeResults = new List<bool>();
                lastTradingDay = DateTime.MinValue;
                consecutiveTradingDays = 0;
                cycleDay = 0;
            }
            else if (State == State.Historical)
            {
                // Reset all tracking variables for historical processing
                cycleDay = 0;
                consecutiveTradingDays = 0;
                totalTradesInDay = 0;
                winningTradesInDay = 0;
                totalProfitInDay = 0;
                hadTradesToday = false;
                ConsecutiveLosses = 0;
                ConsecutiveWins = 0;
                TradesInLastHour = 0;
                TotalTrades = 0;
                WinningTrades = 0;
                RecentTradeResults.Clear();
            }
        }

        protected override void OnBarUpdate()
        {
            // Ensure we only run on the primary barsInProgress
            if (BarsInProgress != 0) 
                return;

            if (IsFirstTickOfBar)
                entriesThisBar = 0;

            // Safety checks to avoid index errors
            if (CurrentBars[0] < BarsRequiredToTrade)
                return;

            // Check for a new trading day
            CheckForNewTradingDay();
            
            // Update cycle day if needed
            if (newTradingDay)
            {
                UpdateCycleDay();
                newTradingDay = false;
                // Reset trades in last hour when a new day begins
                TradesInLastHour = 0;
            }
            
            // Check if it's a new hour
            DateTime currentTime = Time[0];
            DateTime previousTime = Time[1];
            if (currentTime.Hour != previousTime.Hour)
            {
                TradesInLastHour = 0;
            }
            
            // Apply new time and market regime filters
            EvaluateTimeWindow();
            UpdateMarketRegime();
            
            // --- Update reference points for CrossAbove / CrossBelow ---
            
            // Set 1: Update long crossover up reference point
            if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
            {
                PreviousCrossupBid = Convert.ToInt32(GetCurrentBid());
                PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
            }
            
            // Set 2: Update long crossover down reference point
            if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
            {
                PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid());
                PreviouscrossdownMACD = Convert.ToInt32(MACD1.Default[0]);
            }
            
            // Check for time-based exits if enabled
            if (EnableTimeExit)
                CheckTimeBasedExits();
            
            // Check if we've reached the max trades per hour
            if (TradesInLastHour >= MaxTradesPerHour)
                return;
                
            // Trend detection for entry filtering
            bool isUptrend = EnableTrendFilter ? Close[0] > SMA20[0] && SMA20[0] > SMA50[0] : true;
            bool isDowntrend = EnableTrendFilter ? Close[0] < SMA20[0] && SMA20[0] < SMA50[0] : true;
                
            // ---------------- LONG SIGNALS ----------------
            
            // Set 5: Long Retracement Entry
            if (((GetCurrentBid() + (Limitlong * TickSize)) > PreviouscrossdownBid)
                 && CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                 && MACD1.Default[0] < PreviouscrossdownMACD
                 && MACD1.Avg[0] < MACDtop
                 && MACD1.Avg[0] > MACDbottom
                 && (isUptrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("LongRetracement"))
                {
                    EnterLongWithEnhancedRisk("LongRetracement");
                }
            }
            
            // Set 6: Long Momentum Continuation
            if (((GetCurrentBid() + (Limitlong * TickSize)) < PreviousCrossupBid)
                 && CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                 && MACD1.Default[0] > PreviouscrossaboveMACD
                 && MACD1.Avg[0] < MACDtop
                 && MACD1.Avg[0] > MACDbottom
                 && (isUptrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("LongMomentum"))
                {
                    EnterLongWithEnhancedRisk("LongMomentum");
                }
            }
            
            // Set 7: Long Value Entry
            if (((GetCurrentBid() + (Limitlong * TickSize)) >= PreviousCrossupBid)
                 && CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                 && MACD1.Default[0] < PreviouscrossaboveMACD
                 && MACD1.Avg[0] < MACDtop
                 && MACD1.Avg[0] > MACDbottom
                 && (isUptrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("LongValue"))
                {
                    EnterLongWithEnhancedRisk("LongValue");
                }
            }
            
            // Set 8: Long Reversal Entry
            if (((GetCurrentBid() + (Limitlong * TickSize)) < PreviouscrossdownBid)
                 && CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                 && MACD1.Default[0] > PreviouscrossdownMACD
                 && MACD1.Avg[0] > MACDbottom
                 && MACD1.Avg[0] < MACDtop
                 && (isUptrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("LongReversal"))
                {
                    EnterLongWithEnhancedRisk("LongReversal");
                }
            }
            
            // Set 11: Enhanced Long Momentum Entry (New)
            if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                && (MACD1.Default[0] > MACD1.Default[MomentumReferenceBarsAgo] * EnhancedLongMomentumMultiplier)
                && (MACD1.Avg[0] < MACDtop)
                && (MACD1.Avg[0] > MACDbottom)
                && (isUptrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("LongEnhancedMomentum"))
                {
                    EnterLongWithEnhancedRisk("LongEnhancedMomentum");
                }
            }
            
            // Set 12: Quick Long Reversal Entry (New)
            if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                && (MACD1.Default[QuickReversalRecentBarsAgo] <= MACD1.Default[QuickReversalEarlierBarsAgo])
                && (MACD1.Default[0] > QuickReversalMacdThreshold)
                && (MACD1.Avg[0] < MACDtop)
                && (MACD1.Avg[0] > MACDbottom)
                && (isUptrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("LongQuickReversal"))
                {
                    EnterLongWithEnhancedRisk("LongQuickReversal");
                }
            }
            
            // ---------------- SHORT SIGNALS ----------------
            
            // Set 9: Short Momentum Entry
            if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                && MACD1.Avg[0] > MACDtopShort
                && MACD1.Avg[0] < MACDbottomShort
                && (isDowntrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("ShortMomentum"))
                {
                    EnterShortWithEnhancedRisk("ShortMomentum");
                }
            }
            
            // Set 10: Strong Short Momentum Entry
            if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                && (MACD1.Default[0] < MACD1.Default[MomentumReferenceBarsAgo] * StrongShortMomentumMultiplier)
                && MACD1.Avg[0] > MACDtopShort
                && (isDowntrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("ShortStrongMomentum"))
                {
                    EnterShortWithEnhancedRisk("ShortStrongMomentum");
                }
            }

            // Set 13: Short Value Entry
            if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                && MACD1.Default[0] > PreviouscrossdownMACD
                && MACD1.Avg[0] > MACDtopShort
                && MACD1.Avg[0] < MACDbottomShort
                && (isDowntrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("ShortValue"))
                {
                    EnterShortWithEnhancedRisk("ShortValue");
                }
            }

            // Set 14: Short Momentum Continuation
            if (((GetCurrentBid() + (Limitshort * TickSize)) > PreviouscrossdownBid)
                && CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
                && MACD1.Default[0] < PreviouscrossdownMACD
                && MACD1.Avg[0] > MACDtopShort
                && MACD1.Avg[0] < MACDbottomShort
                && (isDowntrend || IsVolatilityCluster))
            {
                if (ShouldTakeTrade("ShortMomentumContinuation"))
                {
                    EnterShortWithEnhancedRisk("ShortMomentumContinuation");
                }
            }
        }

        #region Scenario Enum and Preset Configurations

        public enum ScenarioType
        {
            Default = 0,
            ScenarioOne = 1,
            ScenarioTwo = 2,
            ScenarioThree = 3,
            ScenarioFour = 4,
            ScenarioFive = 5,
            ScenarioSix = 6
        }
        
        /// <summary>
        /// Applies preset parameters based on the selected scenario
        /// </summary>
        private void ApplyScenarioParameters()
        {
            // Only apply preset parameters if a scenario is explicitly selected (not Default)
            if (SelectedScenario == ScenarioType.Default)
                return;
                
            switch (SelectedScenario)
            {
                case ScenarioType.ScenarioOne:
                    // Based on optimization chart - Range + Trend, Signal Quality
                    BarsRequiredToTrade = 69;
                    MACDtop = LongMacdUpperBound;
                    MACDbottom = LongMacdLowerBound;
                    MACDtopShort = ShortMacdLowerBound;
                    MACDbottomShort = ShortMacdUpperBound;
                    EnableTimeExit = false;
                    TimeExitMinutes = OtherPresetExitMinutes;
                    ScaleOutPercentage = 50;
                    EnableTimeFiltering = false;
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = false;
                    EnableRangeFilter = true;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = true;
                    EnableCycleOptimization = true;
                    break;
                    
                case ScenarioType.ScenarioTwo:
                    // Based on optimization chart - Adaptive Stops, Signal Quality
                    BarsRequiredToTrade = 62;
                    MACDtop = LongMacdUpperBound;
                    MACDbottom = LongMacdLowerBound;
                    MACDtopShort = ShortMacdLowerBound;
                    MACDbottomShort = ShortMacdUpperBound;
                    EnableTimeExit = false;
                    TimeExitMinutes = OtherPresetExitMinutes;
                    ScaleOutPercentage = 50;
                    EnableTimeFiltering = false;
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = true;
                    EnableRangeFilter = true;
                    EnableTrendFilter = false;
                    EnableEarlyPartialExit = false;
                    EnableCycleOptimization = true;
                    break;
                    
                case ScenarioType.ScenarioThree:
                    BarsRequiredToTrade = 62;
                    MACDtop = LongMacdUpperBound;
                    MACDbottom = LongMacdLowerBound;
                    MACDtopShort = ShortMacdLowerBound;
                    MACDbottomShort = ShortMacdUpperBound;
                    EnableTimeExit = false;
                    TimeExitMinutes = OtherPresetExitMinutes;
                    ScaleOutPercentage = 50;
                    EnableTimeFiltering = true;
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = false;
                    EnableRangeFilter = false;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = true;
                    EnableCycleOptimization = true;
                    break;
                    
                case ScenarioType.ScenarioFour:
                    BarsRequiredToTrade = 62;
                    MACDtop = LongMacdUpperBound;
                    MACDbottom = LongMacdLowerBound;
                    MACDtopShort = ShortMacdLowerBound;
                    MACDbottomShort = ShortMacdUpperBound;
                    EnableTimeExit = false;
                    TimeExitMinutes = OtherPresetExitMinutes;
                    ScaleOutPercentage = 50;
                    EnableTimeFiltering = false;
                    EnableSignalQuality = false;
                    EnableAdaptiveStops = false;
                    EnableRangeFilter = false;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = false;
                    EnableCycleOptimization = true;
                    break;

                case ScenarioType.ScenarioFive:
                    // Based on Scenario 3 with 5-minute time exit
                    BarsRequiredToTrade = 62;
                    MACDtop = LongMacdUpperBound;
                    MACDbottom = LongMacdLowerBound;
                    MACDtopShort = ShortMacdLowerBound;
                    MACDbottomShort = ShortMacdUpperBound;
                    EnableTimeExit = true;
                    TimeExitMinutes = TimedExitMinutes;
                    ScaleOutPercentage = 100;
                    EnableTimeFiltering = true;
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = false;
                    EnableRangeFilter = false;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = true;
                    EnableCycleOptimization = true;
                    break;

                case ScenarioType.ScenarioSix:
                    // Based on Scenario 5 but without cycle optimization
                    BarsRequiredToTrade = 62;
                    MACDtop = LongMacdUpperBound;
                    MACDbottom = LongMacdLowerBound;
                    MACDtopShort = ShortMacdLowerBound;
                    MACDbottomShort = ShortMacdUpperBound;
                    EnableTimeExit = true;
                    TimeExitMinutes = TimedExitMinutes;
                    ScaleOutPercentage = 100;
                    EnableTimeFiltering = true;
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = false;
                    EnableRangeFilter = false;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = true;
                    EnableCycleOptimization = false;  // Key difference from Scenario 5
                    break;
            }
        }

        #endregion

        #region Market Regime Methods
        
        /// <summary>
        /// Updates market regime detection (volatility, range, etc.)
        /// </summary>
        private void UpdateMarketRegime()
        {
            // Skip if range filtering is disabled
            if (!EnableRangeFilter)
            {
                IsRangeMarket = true;
                IsVolatilityCluster = false;
                return;
            }
            
            // Simple range detection (look at recent high-low range)
            double fiveDayRange = 0;
            double twoDayRange = 0;
            
            // Calculate the ranges using direct comparison instead of Maximum/Minimum functions
            double highestHigh5 = High[0];
            double lowestLow5 = Low[0];
            
            for (int i = 0; i < LongRangeLookbackBars && i < CurrentBars[0]; i++)
            {
                if (High[i] > highestHigh5) highestHigh5 = High[i];
                if (Low[i] < lowestLow5) lowestLow5 = Low[i];
            }
            
            double highestHigh2 = High[0];
            double lowestLow2 = Low[0];
            
            for (int i = 0; i < ShortRangeLookbackBars && i < CurrentBars[0]; i++)
            {
                if (High[i] > highestHigh2) highestHigh2 = High[i];
                if (Low[i] < lowestLow2) lowestLow2 = Low[i];
            }
            
            fiveDayRange = highestHigh5 - lowestLow5;
            twoDayRange = highestHigh2 - lowestLow2;
            
            // If recent range is expanding significantly, market may be breaking out
            IsRangeMarket = (twoDayRange / fiveDayRange < RangeRatioThreshold); // Relaxed threshold from 0.6 to 0.7
            
            // Detect volatility clusters (consecutive large moves)
            double avgTrueRange = ATR1[0];
            double recentATR = 0;
            
            // Calculate recent ATR manually
            double sum = 0;
            for (int i = 0; i < RecentTrueRangeBars && i < CurrentBars[0]; i++)
            {
                sum += Math.Max(High[i] - Low[i], Math.Max(Math.Abs(High[i] - Close[i+1]), Math.Abs(Low[i] - Close[i+1])));
            }
            recentATR = sum / RecentTrueRangeBars;
            
            IsVolatilityCluster = (recentATR > avgTrueRange * VolatilityThreshold);
            
            // Update lookback of recent trade results (maintain last 10 trades)
            while (RecentTradeResults.Count > 10)
                RecentTradeResults.RemoveAt(0);
        }
        
        /// <summary>
        /// Evaluates current time window for optimal trading
        /// </summary>
        private void EvaluateTimeWindow()
        {
            // Skip if time filtering is disabled
            if (!EnableTimeFiltering)
            {
                IsOptimalTimeWindow = true;
                IsHighRiskTimeWindow = false;
                MAEMultiplier = UnfilteredTimeStopMultiplier;
                return;
            }
            
            // Get current time (assumes Eastern Time)
            DateTime currentTime = Time[0];
            TimeSpan timeOfDay = currentTime.TimeOfDay;
            DayOfWeek day = currentTime.DayOfWeek;
            
            // Updated optimal windows for better performance
            IsOptimalTimeWindow = (timeOfDay >= new TimeSpan(MorningOptimalStartHour, MorningOptimalStartMinute, 0) && timeOfDay <= new TimeSpan(MorningOptimalEndHour, MorningOptimalEndMinute, 0)) || 
                                 (timeOfDay >= new TimeSpan(EveningOptimalStartHour, EveningOptimalStartMinute, 0) && timeOfDay <= new TimeSpan(EveningOptimalEndHour, EveningOptimalEndMinute, 0));
            
            // High-risk windows (3:00PM-4:00PM, 4:00AM-6:00AM, 11:00PM-2:00AM ET)
            IsHighRiskTimeWindow = (timeOfDay >= new TimeSpan(AfternoonRiskStartHour, AfternoonRiskStartMinute, 0) && timeOfDay <= new TimeSpan(AfternoonRiskEndHour, AfternoonRiskEndMinute, 0)) ||
                                   (timeOfDay >= new TimeSpan(MorningRiskStartHour, MorningRiskStartMinute, 0) && timeOfDay <= new TimeSpan(MorningRiskEndHour, MorningRiskEndMinute, 0)) ||
                                   (timeOfDay >= new TimeSpan(OvernightRiskStartHour, OvernightRiskStartMinute, 0) || timeOfDay <= new TimeSpan(OvernightRiskEndHour, OvernightRiskEndMinute, 0));
            
            // Friday afternoon adjustment
            if (day == DayOfWeek.Friday && timeOfDay >= new TimeSpan(FridayRiskStartHour, FridayRiskStartMinute, 0))
                IsHighRiskTimeWindow = true;
            
            // Monday morning adjustment
            if (day == DayOfWeek.Monday && timeOfDay <= new TimeSpan(MondayRiskEndHour, MondayRiskEndMinute, 0))
                IsHighRiskTimeWindow = true;
            
            // Set MAE multiplier based on time window
            if (IsOptimalTimeWindow) 
                MAEMultiplier = OptimalTimeStopMultiplier;
            else if (IsHighRiskTimeWindow)
                MAEMultiplier = HighRiskTimeStopMultiplier; // Adjusted from 0.4 to 0.6 - less aggressive
            else
                MAEMultiplier = OtherTimeStopMultiplier; // Adjusted from 0.7 to 0.8 - less aggressive
        }
        
        #endregion

        #region Day Cycle Methods

        /// <summary>
        /// Checks if a new trading day has begun
        /// </summary>
        private void CheckForNewTradingDay()
        {
            // Only check once per day
            if (Time[0].Date == lastTradingDay.Date)
                return;
                
            // New day detected
            newTradingDay = true;
            
            // If we had trades the previous day, update consecutive days
            if (hadTradesToday)
            {
                // If last trade was more than 3 days ago, reset consecutive days counter
                if ((Time[0].Date - lastTradingDay.Date).TotalDays > CycleResetGapDays)
                {
                    consecutiveTradingDays = 1; // Start a new streak
                }
                else
                {
                    consecutiveTradingDays++;
                }
            }
            
            // Reset today's tracking
            todaysTradeEntries.Clear();
            todaysProfit = 0;
            totalTradesInDay = 0;
            winningTradesInDay = 0;
            totalProfitInDay = 0;
            hadTradesToday = false;
            
            // Update last trading day
            lastTradingDay = Time[0].Date;
        }
        
        /// <summary>
        /// Updates the cycle day based on consecutive trading days
        /// </summary>
        private void UpdateCycleDay()
        {
            // Simple sequential model
            if (consecutiveTradingDays == 1)
            {
                cycleDay = 1; // Day 1 of cycle
                Print("Starting new cycle: Day 1");
            }
            else if (consecutiveTradingDays == 2)
            {
                cycleDay = 2; // Day 2 of cycle
                Print("Continuing cycle: Day 2");
            }
            else if (consecutiveTradingDays == 3)
            {
                cycleDay = 3; // Day 3 of cycle
                Print("Peak cycle: Day 3");
            }
            else if (consecutiveTradingDays > 3)
            {
                cycleDay = 0; // Reset period
                Print("Cycle complete: Reset period");
                consecutiveTradingDays = 0; // Reset counter for next cycle
            }
        }
        
        #endregion

        #region Entry Methods
        
        /// <summary>
        /// Enhanced trade decision logic to filter signals based on time, quality, and market conditions
        /// </summary>
        private bool ShouldTakeTrade(string signalName)
        {
            // Skip filtering if disabled
            if (!EnableTimeFiltering && !EnableSignalQuality && !EnableRangeFilter && !EnableTrendFilter)
                return true;
                
            // Basic time window filtering
            if (EnableTimeFiltering)
            {
                // Always avoid trading too close to session close
                TimeSpan timeOfDay = Time[0].TimeOfDay;
                if (timeOfDay >= new TimeSpan(ClosingBlackoutStartHour, ClosingBlackoutStartMinute, 0) && timeOfDay <= new TimeSpan(ClosingBlackoutEndHour, ClosingBlackoutEndMinute, 0))
                    return false;
                    
                // Filter by high-risk time windows
                if (IsHighRiskTimeWindow)
                {
                    // For lower quality signals, avoid high-risk times entirely
                    if (!SignalQualityRating.ContainsKey(signalName) || SignalQualityRating[signalName] < HighRiskQualityThreshold) // Increased threshold from 0.8 to 0.9
                        return false;
                }
            }
            
            // Signal-specific optimal time windows
            if (EnableTimeFiltering)
            {
                TimeSpan timeOfDay = Time[0].TimeOfDay;
                bool isOptimalTime = false;
                
                // LongEnhancedMomentum optimal times
                if (signalName == "LongEnhancedMomentum")
                {
                    isOptimalTime = (timeOfDay >= new TimeSpan(EnhancedLongMorningStartHour, EnhancedLongMorningStartMinute, 0) && timeOfDay <= new TimeSpan(EnhancedLongMorningEndHour, EnhancedLongMorningEndMinute, 0)) ||
                                    (timeOfDay >= new TimeSpan(EnhancedLongEveningStartHour, EnhancedLongEveningStartMinute, 0) && timeOfDay <= new TimeSpan(EnhancedLongEveningEndHour, EnhancedLongEveningEndMinute, 0));
                }
                // ShortStrongMomentum optimal times
                else if (signalName == "ShortStrongMomentum")
                {
                    isOptimalTime = (timeOfDay >= new TimeSpan(StrongShortMorningStartHour, StrongShortMorningStartMinute, 0) && timeOfDay <= new TimeSpan(StrongShortMorningEndHour, StrongShortMorningEndMinute, 0)) ||
                                    (timeOfDay >= new TimeSpan(StrongShortEveningStartHour, StrongShortEveningStartMinute, 0) && timeOfDay <= new TimeSpan(StrongShortEveningEndHour, StrongShortEveningEndMinute, 0));
                }
                // LongValue optimal times
                else if (signalName == "LongValue")
                {
                    isOptimalTime = (timeOfDay >= new TimeSpan(LongValueMorningStartHour, LongValueMorningStartMinute, 0) && timeOfDay <= new TimeSpan(LongValueMorningEndHour, LongValueMorningEndMinute, 0)) ||
                                    (timeOfDay >= new TimeSpan(LongValueEveningStartHour, LongValueEveningStartMinute, 0) && timeOfDay <= new TimeSpan(LongValueEveningEndHour, LongValueEveningEndMinute, 0));
                }
                // ShortMomentum optimal times
                else if (signalName == "ShortMomentum")
                {
                    isOptimalTime = (timeOfDay >= new TimeSpan(ShortMomentumMorningStartHour, ShortMomentumMorningStartMinute, 0) && timeOfDay <= new TimeSpan(ShortMomentumMorningEndHour, ShortMomentumMorningEndMinute, 0)) ||
                                    (timeOfDay >= new TimeSpan(ShortMomentumEveningStartHour, ShortMomentumEveningStartMinute, 0) && timeOfDay <= new TimeSpan(ShortMomentumEveningEndHour, ShortMomentumEveningEndMinute, 0));
                    
                    // Avoid ShortMomentum during late night hours (highest risk of large MAEs)
                    if ((timeOfDay >= new TimeSpan(ShortMomentumBlackoutStartHour, ShortMomentumBlackoutStartMinute, 0)) || (timeOfDay <= new TimeSpan(ShortMomentumBlackoutEndHour, ShortMomentumBlackoutEndMinute, 0)))
                        return false;
                }
                
                // For non-optimal times, be more selective
                if (!isOptimalTime && !IsOptimalTimeWindow)
                {
                    // Only take highest quality signals in non-optimal times
                    if (!SignalQualityRating.ContainsKey(signalName) || SignalQualityRating[signalName] < OffHoursQualityThreshold)
                        return false;
                }
            }
            
            // Signal quality filtering
            if (EnableSignalQuality)
            {
                // Don't take lower quality signals when we've had consecutive losses
                double qualityRating = SignalQualityRating.ContainsKey(signalName) ? SignalQualityRating[signalName] : UnratedSignalQuality;
                
                // More selective filtering when consecutive losses
                if (ConsecutiveLosses >= QualityLossStreakLength && qualityRating < LossStreakQualityThreshold)
                    return false;
                else if (ConsecutiveLosses == SingleLossCount && qualityRating < SingleLossQualityThreshold)
                    return false;
                    
                // After a volatility cluster, only take highest quality signals
                if (IsVolatilityCluster && qualityRating < ClusterQualityThreshold)
                    return false;
                    
                // Be more selective when win rate is poor
                if (TotalTrades > WinRateWarmupTrades)
                {
                    double winRate = (double)WinningTrades / TotalTrades;
                    if (winRate < MinimumWinRate && !signalName.Contains("Enhanced") && !signalName.Contains("Strong"))
                        return false; // Only take best signals when win rate is below 50%
                }
            }
            
            // Range market filtering
            if (EnableRangeFilter)
            {
                // During range breakouts, be more selective
                if (!IsRangeMarket)
                {
                    // Only allow strong momentum signals during breakouts
                    if (signalName != "LongEnhancedMomentum" && signalName != "ShortStrongMomentum")
                        return false;
                }
            }
            
            // Trend filter check
            if (EnableTrendFilter)
            {
                bool isUptrend = Close[0] > SMA20[0] && SMA20[0] > SMA50[0];
                bool isDowntrend = Close[0] < SMA20[0] && SMA20[0] < SMA50[0];
                
                // Apply trend filter for directional trades, except in volatility clusters
                if (!IsVolatilityCluster)
                {
                    // For long trades, check uptrend
                    if (signalName.StartsWith("Long") && !isUptrend)
                        return false;
                    
                    // For short trades, check downtrend
                    if (signalName.StartsWith("Short") && !isDowntrend)
                        return false;
                }
            }
            
            // Signal sequence check
            if (!string.IsNullOrEmpty(LastSignalType))
            {
                TimeSpan timeSinceLastSignal = Time[0] - LastSignalTime;
                
                // If last trade was very recent, be more selective
                if (timeSinceLastSignal.TotalMinutes < RepeatSignalDelayMinutes)
                {
                    // Avoid taking the same signal type repeatedly in a short time
                    if (signalName == LastSignalType)
                        return false;
                        
                    // Check for favorable sequences
                    bool favorableSequence = 
                        (LastSignalType == "ShortStrongMomentum" && signalName == "LongEnhancedMomentum") ||
                        (LastSignalType == "LongEnhancedMomentum" && signalName == "ShortStrongMomentum") ||
                        (LastSignalType == "LongValue" && signalName == "ShortMomentumContinuation");
                        
                    // If not a favorable sequence and very close timing, skip this trade
                    if (!favorableSequence && timeSinceLastSignal.TotalMinutes < UnfavoredSequenceDelayMinutes)
                        return false;
                }
            }
            
            // We passed all filters
            return true;
        }
        
        /// <summary>
        /// Enter long position with enhanced risk management
        /// </summary>
        private void EnterLongWithEnhancedRisk(string signalName)
        {
            int quantity = GetEnhancedPositionSize(signalName);
            
            // Use adaptive stop loss if enabled
            int stopLoss = EnableAdaptiveStops ? GetAdaptiveStopLoss(signalName) : SL;
            
            // Enter the trade
            if (MaxEntriesPerBar > 0 && Position.MarketPosition != MarketPosition.Long)
            {
                if (entriesThisBar >= MaxEntriesPerBar)
                    return;
                entriesThisBar++;
            }
            EnterLong(quantity, signalName);
            
            // Apply custom stop loss for this entry
            SetStopLoss(signalName, CalculationMode.Ticks, stopLoss, false);
            
            // Track entry
            totalTradesInDay++;
            todaysTradeEntries.Add(Time[0]);
            hadTradesToday = true;
            entryTimes[signalName] = Time[0];
            TradesInLastHour++;
            TotalTrades++;
            
            // Update signal tracking
            LastSignalType = signalName;
            LastSignalTime = Time[0];
            
            // Log entry with custom stop
            if (EnableAdaptiveStops)
            {
                Print(string.Format("{0}: Entered {1} with {2} contracts and adaptive stop loss of {3} ticks", 
                    Time[0], signalName, quantity, stopLoss));
            }
        }
        
        /// <summary>
        /// Enter short position with enhanced risk management
        /// </summary>
        private void EnterShortWithEnhancedRisk(string signalName)
        {
            int quantity = GetEnhancedPositionSize(signalName);
            
            // Use adaptive stop loss if enabled
            int stopLoss = EnableAdaptiveStops ? GetAdaptiveStopLoss(signalName) : SL;
            
            // Enter the trade
            if (MaxEntriesPerBar > 0 && Position.MarketPosition != MarketPosition.Short)
            {
                if (entriesThisBar >= MaxEntriesPerBar)
                    return;
                entriesThisBar++;
            }
            EnterShort(quantity, signalName);
            
            // Apply custom stop loss for this entry
            SetStopLoss(signalName, CalculationMode.Ticks, stopLoss, false);
            
            // Track entry
            totalTradesInDay++;
            todaysTradeEntries.Add(Time[0]);
            hadTradesToday = true;
            entryTimes[signalName] = Time[0];
            TradesInLastHour++;
            TotalTrades++;
            
            // Update signal tracking
            LastSignalType = signalName;
            LastSignalTime = Time[0];
            
            // Log entry with custom stop
            if (EnableAdaptiveStops)
            {
                Print(string.Format("{0}: Entered {1} with {2} contracts and adaptive stop loss of {3} ticks", 
                    Time[0], signalName, quantity, stopLoss));
            }
        }
        
        /// <summary>
        /// Determine position size based on cycle day, signal quality, and market conditions
        /// </summary>
        private int GetEnhancedPositionSize(string signalName)
        {
            // Get base size from cycle settings (always enabled)
            int baseSize = GetCycleBasedQuantity();
            
            // If signal quality enhancement is disabled, just use the base size
            if (!EnableSignalQuality)
                return baseSize;
                
            // Get signal quality factor (default to 0.5 if signal not known)
            double qualityFactor = UnratedSignalQuality;
            if (SignalQualityRating.ContainsKey(signalName))
                qualityFactor = SignalQualityRating[signalName];
            
            // Apply time window factor
            double timeFactor = IsOptimalTimeWindow ? 1.0 : (IsHighRiskTimeWindow ? 0.5 : 0.75);
            
            // Consider recent performance
            double recentPerformanceFactor = 1.0;
            if (ConsecutiveLosses > 0)
                recentPerformanceFactor = Math.Max(0.6, 1.0 - (ConsecutiveLosses * 0.1));
            else if (ConsecutiveWins >= 2)
                recentPerformanceFactor = Math.Min(1.2, 1.0 + (ConsecutiveWins * 0.05));
            
            // Consider market volatility
            double volatilityFactor = IsVolatilityCluster ? ClusterRegimeSizeFactor : NormalRegimeSizeFactor;
            
            // Add ATR-based size adjustment
            double currentATR = ATR1[0];
            double averageATR = 0;
            for (int i = 0; i < AtrAveragePeriod && i < CurrentBars[0]; i++) 
                averageATR += ATR1[i];
            averageATR /= AtrAveragePeriod;

            double volatilityRatio = currentATR / averageATR;
            double volatilityAdjustment = 1.0;
            if (volatilityRatio > 1.5)
                volatilityAdjustment = 0.7; // Reduce size in high volatility
            else if (volatilityRatio < 0.7)
                volatilityAdjustment = 1.2; // Increase size in low volatility
            
            // Calculate final position size
            int finalSize = (int)(baseSize * qualityFactor * timeFactor * recentPerformanceFactor * volatilityFactor * volatilityAdjustment);
            
            // Ensure minimum position size of 1
            return Math.Max(MinimumPositionSize, finalSize);
        }

        /// <summary>
        /// Determine base position size from cycle day
        /// </summary>
        private int GetCycleBasedQuantity()
        {
            // Check if cycle optimization is enabled
            if (!EnableCycleOptimization)
                return Day1PositionSize; // Use constant position size
                
            switch (cycleDay)
            {
                case 1: return Day1PositionSize;
                case 2: return Day2PositionSize;
                case 3: return Day3PositionSize;
                default: return ResetPositionSize; // Reset period
            }
        }
        
        /// <summary>
        /// Calculate adaptive stop loss based on signal type, time, and market conditions
        /// </summary>
        private int GetAdaptiveStopLoss(string signalName)
        {
            int baseStopLoss = SL;
            
            // Adjust based on signal type (adjusted to be less aggressive)
            if (signalName == "LongEnhancedMomentum" || signalName == "ShortStrongMomentum")
                baseStopLoss = (int)(baseStopLoss * StrongMomentumStopMultiplier); // Safer signals get tighter stops, but not too tight
            else if (signalName.Contains("Value") || signalName.Contains("Quick"))
                baseStopLoss = (int)(baseStopLoss * ValueOrQuickStopMultiplier); // Value signals get moderately tight stops
            else if (signalName.Contains("Retracement") || signalName.Contains("Reversal"))
                baseStopLoss = (int)(baseStopLoss * ReversalOrRetracementStopMultiplier); // Wider stop for riskier signals but not as wide as before
            
            // Apply time window factor
            baseStopLoss = (int)(baseStopLoss * MAEMultiplier);
            
            // Market regime adjustment
            if (IsVolatilityCluster)
                baseStopLoss = (int)(baseStopLoss * ClusterStopMultiplier); // Adjusted from 0.7 to 0.8 - less aggressive
                
            // Adjust stop loss based on current volatility
            double currentATR = ATR1[0];
            double averageATR = 0;
            for (int i = 0; i < AtrAveragePeriod && i < CurrentBars[0]; i++) 
                averageATR += ATR1[i];
            averageATR /= AtrAveragePeriod;
            
            if (currentATR > averageATR * HighAtrStopThreshold)
                baseStopLoss = (int)(baseStopLoss * HighAtrStopMultiplier); // Wider stops in higher volatility
            
            // Apply consecutive loss adjustment
            if (ConsecutiveLosses >= StopLossStreakLength)
                baseStopLoss = (int)(baseStopLoss * LossStreakStopMultiplier); // Tighter stops after multiple losses
            
            return baseStopLoss;
        }
        
        /// <summary>
        /// Checks for time-based exits on active positions
        /// </summary>
        private void CheckTimeBasedExits()
        {
            // Skip if feature is disabled
            if (!EnableTimeExit)
                return;
                
            // Check active positions
            foreach (var entry in entryTimes.ToList())
            {
                string signalName = entry.Key;
                DateTime entryTime = entry.Value;
                
                // Calculate time in trade
                TimeSpan timeInTrade = Time[0] - entryTime;
                
                // Early partial exit if in profit - new feature
                if (EnableEarlyPartialExit && 
                    timeInTrade.TotalMinutes >= TimeExitMinutes / EarlyExitTimeDivisor && 
                    (int)Position.GetUnrealizedProfitLoss(PerfUnit.Ticks) >= EarlyExitProfitTicks)
                {
                    // Take partial profits early if meeting profit threshold
                    int scaleQuantity = (int)(Position.Quantity * 0.4); // Take 40% off early
                    if (scaleQuantity >= 1)
                    {
                        if (Position.MarketPosition == MarketPosition.Long)
                            ExitLong(scaleQuantity, "EarlyExit-" + signalName, signalName);
                        else
                            ExitShort(scaleQuantity, "EarlyExit-" + signalName, signalName);
                        
                        Print(string.Format("{0}: Early partial exit from {1} with {2} contracts at {3} ticks profit", 
                            Time[0], signalName, scaleQuantity, (int)Position.GetUnrealizedProfitLoss(PerfUnit.Ticks)));
                    }
                }
                
                // Exit after specified minutes
                if (timeInTrade.TotalMinutes >= TimeExitMinutes)
                {
                    // First check if we're in profit
                    int currentProfitTicks = (int)Position.GetUnrealizedProfitLoss(PerfUnit.Ticks);
                    
                    // Only use scale out if we're in profit
                    if (ScaleOutPercentage > 0 && ScaleOutPercentage < 100 && currentProfitTicks > ScaleOutProfitThresholdTicks)
                    {
                        int scaleQuantity = (int)(Position.Quantity * ScaleOutPercentage / 100.0);
                        if (scaleQuantity >= 1)
                        {
                            if (Position.MarketPosition == MarketPosition.Long)
                                ExitLong(scaleQuantity, "TimeExit-" + signalName, signalName);
                            else
                                ExitShort(scaleQuantity, "TimeExit-" + signalName, signalName);
                        }
                    }
                    else
                    {
                        // Full exit
                        if (Position.MarketPosition == MarketPosition.Long)
                            ExitLong("TimeExit-" + signalName, signalName);
                        else
                            ExitShort("TimeExit-" + signalName, signalName);
                    }
                    
                    // Remove from tracking
                    entryTimes.Remove(signalName);
                }
            }
        }
        
        /// <summary>
        /// Tracks trade outcomes for strategy adaptation
        /// </summary>
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            // Call base handler
            base.OnExecutionUpdate(execution, executionId, price, quantity, marketPosition, orderId, time);
            
            // Track trade results (simplified method - in a real strategy you might want to track by signal)
            if (execution.Order.OrderType == OrderType.StopMarket && execution.Order.Name.StartsWith("Stop loss"))
            {
                // Stop loss hit
                ConsecutiveLosses++;
                ConsecutiveWins = 0;
                RecentTradeResults.Add(false);
            }
            else if (execution.Order.OrderType == OrderType.Limit && execution.Order.Name.StartsWith("Profit target"))
            {
                // Profit target hit
                ConsecutiveLosses = 0;
                ConsecutiveWins++;
                WinningTrades++;
                RecentTradeResults.Add(true);
            }
        }
        
        #endregion
    }
}