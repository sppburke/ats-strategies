// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 90-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 90-minute bars, and set SL = 175, TP = 10, MACDtop = 1, MACDbottom = -5, MACDtopShort = 1, MACDbottomShort = -5, EarlyExitProfitTicks = 20.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy94 (Strategy 94; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_94/Strategy94.cs
// Archive: downloads/gdrive/strategy-94__1WjpvGnw7NXQDmNywpUTklvSdnZzvmVXv/src/Strategies/Strategy94.cs
// New settings and the literals they replace:
//   MacdFastPeriod = 8
//   MacdSlowPeriod = 17
//   MacdSignalPeriod = 9
//   AtrPeriod = 14
//   FastTrendSmaPeriod = 20
//   SlowTrendSmaPeriod = 50
//   CrossLookbackBars = 1
//   MomentumLookbackBars = 1
//   MomentumMultiplier = 1.2
//   ReversalRecentBarsAgo = 1
//   ReversalEarlierBarsAgo = 2
//   ReversalMacdThreshold = 0
//   LongRangeBars = 5
//   ShortRangeBars = 2
//   RecentTrueRangeBars = 3
//   RangeRatioThreshold = 0.7
//   AtrAveragePeriod = 14
//   OptimalMorningStartHour = 6
//   OptimalMorningStartMinute = 30
//   OptimalMorningEndHour = 10
//   OptimalMorningEndMinute = 30
//   OptimalEveningStartHour = 20
//   OptimalEveningStartMinute = 0
//   OptimalEveningEndHour = 22
//   OptimalEveningEndMinute = 30
//   AfternoonRiskStartHour = 15
//   AfternoonRiskStartMinute = 0
//   AfternoonRiskEndHour = 16
//   AfternoonRiskEndMinute = 0
//   MorningRiskStartHour = 4
//   MorningRiskStartMinute = 0
//   MorningRiskEndHour = 6
//   MorningRiskEndMinute = 0
//   OvernightRiskStartHour = 23
//   OvernightRiskStartMinute = 0
//   OvernightRiskEndHour = 2
//   OvernightRiskEndMinute = 0
//   FridayRiskStartHour = 12
//   FridayRiskStartMinute = 0
//   MondayRiskEndHour = 7
//   MondayRiskEndMinute = 0
//   CloseBlackoutStartHour = 15
//   CloseBlackoutStartMinute = 45
//   CloseBlackoutEndHour = 16
//   CloseBlackoutEndMinute = 0
//   StrongMomentumMorningStartHour = 6
//   StrongMomentumMorningStartMinute = 30
//   StrongMomentumMorningEndHour = 12
//   StrongMomentumMorningEndMinute = 30
//   EnhancedLongEveningStartHour = 18
//   EnhancedLongEveningStartMinute = 0
//   EnhancedLongEveningEndHour = 22
//   EnhancedLongEveningEndMinute = 0
//   StrongShortEveningStartHour = 20
//   StrongShortEveningStartMinute = 30
//   StrongShortEveningEndHour = 23
//   StrongShortEveningEndMinute = 30
//   LongValueMorningStartHour = 7
//   LongValueMorningStartMinute = 30
//   LongValueMorningEndHour = 11
//   LongValueMorningEndMinute = 0
//   LongValueEveningStartHour = 20
//   LongValueEveningStartMinute = 0
//   LongValueEveningEndHour = 22
//   LongValueEveningEndMinute = 0
//   ShortMomentumMorningStartHour = 8
//   ShortMomentumMorningStartMinute = 0
//   ShortMomentumMorningEndHour = 10
//   ShortMomentumMorningEndMinute = 30
//   ShortMomentumEveningStartHour = 18
//   ShortMomentumEveningStartMinute = 0
//   ShortMomentumEveningEndHour = 21
//   ShortMomentumEveningEndMinute = 0
//   ShortMomentumBlackoutStartHour = 22
//   ShortMomentumBlackoutStartMinute = 0
//   ShortMomentumBlackoutEndHour = 6
//   ShortMomentumBlackoutEndMinute = 0
//   OptimalTimeStopMultiplier = 1.0
//   HighRiskStopMultiplier = 0.6
//   OrdinaryTimeStopMultiplier = 0.8
//   StrongSignalStopMultiplier = 0.7
//   ValueQuickStopMultiplier = 0.8
//   RetracementReversalStopMultiplier = 1.1
//   VolatilityClusterStopMultiplier = 0.8
//   HighAtrStopThreshold = 1.3
//   HighAtrStopMultiplier = 1.1
//   StopTighteningLossCount = 2
//   LossStreakStopMultiplier = 0.9
//   HighRiskQualityThreshold = 0.9
//   OutsideWindowQualityThreshold = 0.9
//   UnratedSignalQuality = 0.5
//   LossStreakQualityThreshold = 0.9
//   SingleLossQualityThreshold = 0.8
//   ClusterQualityThreshold = 0.9
//   MinimumWinRate = 0.5
//   QualityLossStreakCount = 2
//   SingleLossCount = 1
//   WinRateMinimumEntries = 10
//   RepeatSignalWaitMinutes = 30
//   OtherSequenceWaitMinutes = 15
//   EarlyExitTimeDivisor = 2
//   ScaleOutProfitThresholdTicks = 0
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
	public class Strategy94Optimized : Strategy
	{
		// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
		private new void Print(object value) { }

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
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Risk Parameters")]
		public int SL { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Risk Parameters")]
		public int TP { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitlong", Order=3, GroupName="Entry Parameters")]
		public int Limitlong { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitshort", Order=4, GroupName="Entry Parameters")]
		public int Limitshort { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=5, GroupName="Long Signal Parameters")]
		public int MACDtop { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=6, GroupName="Long Signal Parameters")]
		public int MACDbottom { get; set; }
		
		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtopShort", Order=7, GroupName="Short Signal Parameters")]
		public int MACDtopShort { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottomShort", Order=8, GroupName="Short Signal Parameters")]
		public int MACDbottomShort { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Time Exit", Order=9, GroupName="Time-Based Exit")]
		public bool EnableTimeExit { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Time Exit Minutes", Order=10, GroupName="Time-Based Exit")]
		public int TimeExitMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name="Scale Out Percentage", Order=11, GroupName="Time-Based Exit")]
		public int ScaleOutPercentage { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Cycle Optimization", Order=12, GroupName="3-Day Cycle")]
		public bool EnableCycleOptimization { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Day 1 Position Size", Order=13, GroupName="3-Day Cycle")]
		public int Day1PositionSize { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Day 2 Position Size", Order=14, GroupName="3-Day Cycle")]
		public int Day2PositionSize { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Day 3 Position Size", Order=15, GroupName="3-Day Cycle")]
		public int Day3PositionSize { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Reset Position Size", Order=16, GroupName="3-Day Cycle")]
		public int ResetPositionSize { get; set; }
		
		// New enhanced strategy parameters
		[NinjaScriptProperty]
		[Display(Name="Enable Time Filtering", Order=1, GroupName="Enhanced Strategy")]
		public bool EnableTimeFiltering { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Signal Quality", Order=2, GroupName="Enhanced Strategy")]
		public bool EnableSignalQuality { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Adaptive Stops", Order=3, GroupName="Enhanced Strategy")]
		public bool EnableAdaptiveStops { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, 5)]
		[Display(Name="Max Trades Per Hour", Order=4, GroupName="Enhanced Strategy")]
		public int MaxTradesPerHour { get; set; }
		
		[NinjaScriptProperty]
		[Range(1.0, 3.0)]
		[Display(Name="Volatility Threshold", Order=5, GroupName="Enhanced Strategy")]
		public double VolatilityThreshold { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Range Filter", Order=6, GroupName="Enhanced Strategy")]
		public bool EnableRangeFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name="Enable Trend Filter", Order=7, GroupName="Enhanced Strategy")]
        public bool EnableTrendFilter { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name="Enable Early Partial Exit", Order=8, GroupName="Enhanced Strategy")]
        public bool EnableEarlyPartialExit { get; set; }
        
        [NinjaScriptProperty]
        [Range(20, 80)]
        [Display(Name="Early Exit Profit Ticks", Order=9, GroupName="Enhanced Strategy")]
        public int EarlyExitProfitTicks { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AtrPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int AtrPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FastTrendSmaPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int FastTrendSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SlowTrendSmaPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int SlowTrendSmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 20)]
		[Display(Name = "CrossLookbackBars", Order = 7, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 20)]
		[Display(Name = "MomentumLookbackBars", Order = 8, GroupName = "0. Optimized version")]
		public int MomentumLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "MomentumMultiplier", Order = 9, GroupName = "0. Optimized version")]
		public double MomentumMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(1, 20)]
		[Display(Name = "ReversalRecentBarsAgo", Order = 10, GroupName = "0. Optimized version")]
		public int ReversalRecentBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, 20)]
		[Display(Name = "ReversalEarlierBarsAgo", Order = 11, GroupName = "0. Optimized version")]
		public int ReversalEarlierBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "ReversalMacdThreshold", Order = 12, GroupName = "0. Optimized version")]
		public int ReversalMacdThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongRangeBars", Order = 13, GroupName = "0. Optimized version")]
		public int LongRangeBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortRangeBars", Order = 14, GroupName = "0. Optimized version")]
		public int ShortRangeBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RecentTrueRangeBars", Order = 15, GroupName = "0. Optimized version")]
		public int RecentTrueRangeBars { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "RangeRatioThreshold", Order = 16, GroupName = "0. Optimized version")]
		public double RangeRatioThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AtrAveragePeriod", Order = 17, GroupName = "0. Optimized version")]
		public int AtrAveragePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "OptimalMorningStartHour", Order = 18, GroupName = "0. Optimized version")]
		public int OptimalMorningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "OptimalMorningStartMinute", Order = 19, GroupName = "0. Optimized version")]
		public int OptimalMorningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "OptimalMorningEndHour", Order = 20, GroupName = "0. Optimized version")]
		public int OptimalMorningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "OptimalMorningEndMinute", Order = 21, GroupName = "0. Optimized version")]
		public int OptimalMorningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "OptimalEveningStartHour", Order = 22, GroupName = "0. Optimized version")]
		public int OptimalEveningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "OptimalEveningStartMinute", Order = 23, GroupName = "0. Optimized version")]
		public int OptimalEveningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "OptimalEveningEndHour", Order = 24, GroupName = "0. Optimized version")]
		public int OptimalEveningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "OptimalEveningEndMinute", Order = 25, GroupName = "0. Optimized version")]
		public int OptimalEveningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "AfternoonRiskStartHour", Order = 26, GroupName = "0. Optimized version")]
		public int AfternoonRiskStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "AfternoonRiskStartMinute", Order = 27, GroupName = "0. Optimized version")]
		public int AfternoonRiskStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "AfternoonRiskEndHour", Order = 28, GroupName = "0. Optimized version")]
		public int AfternoonRiskEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "AfternoonRiskEndMinute", Order = 29, GroupName = "0. Optimized version")]
		public int AfternoonRiskEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "MorningRiskStartHour", Order = 30, GroupName = "0. Optimized version")]
		public int MorningRiskStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "MorningRiskStartMinute", Order = 31, GroupName = "0. Optimized version")]
		public int MorningRiskStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "MorningRiskEndHour", Order = 32, GroupName = "0. Optimized version")]
		public int MorningRiskEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "MorningRiskEndMinute", Order = 33, GroupName = "0. Optimized version")]
		public int MorningRiskEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "OvernightRiskStartHour", Order = 34, GroupName = "0. Optimized version")]
		public int OvernightRiskStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "OvernightRiskStartMinute", Order = 35, GroupName = "0. Optimized version")]
		public int OvernightRiskStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "OvernightRiskEndHour", Order = 36, GroupName = "0. Optimized version")]
		public int OvernightRiskEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "OvernightRiskEndMinute", Order = 37, GroupName = "0. Optimized version")]
		public int OvernightRiskEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "FridayRiskStartHour", Order = 38, GroupName = "0. Optimized version")]
		public int FridayRiskStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "FridayRiskStartMinute", Order = 39, GroupName = "0. Optimized version")]
		public int FridayRiskStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "MondayRiskEndHour", Order = 40, GroupName = "0. Optimized version")]
		public int MondayRiskEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "MondayRiskEndMinute", Order = 41, GroupName = "0. Optimized version")]
		public int MondayRiskEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "CloseBlackoutStartHour", Order = 42, GroupName = "0. Optimized version")]
		public int CloseBlackoutStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "CloseBlackoutStartMinute", Order = 43, GroupName = "0. Optimized version")]
		public int CloseBlackoutStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "CloseBlackoutEndHour", Order = 44, GroupName = "0. Optimized version")]
		public int CloseBlackoutEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "CloseBlackoutEndMinute", Order = 45, GroupName = "0. Optimized version")]
		public int CloseBlackoutEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "StrongMomentumMorningStartHour", Order = 46, GroupName = "0. Optimized version")]
		public int StrongMomentumMorningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "StrongMomentumMorningStartMinute", Order = 47, GroupName = "0. Optimized version")]
		public int StrongMomentumMorningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "StrongMomentumMorningEndHour", Order = 48, GroupName = "0. Optimized version")]
		public int StrongMomentumMorningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "StrongMomentumMorningEndMinute", Order = 49, GroupName = "0. Optimized version")]
		public int StrongMomentumMorningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EnhancedLongEveningStartHour", Order = 50, GroupName = "0. Optimized version")]
		public int EnhancedLongEveningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EnhancedLongEveningStartMinute", Order = 51, GroupName = "0. Optimized version")]
		public int EnhancedLongEveningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EnhancedLongEveningEndHour", Order = 52, GroupName = "0. Optimized version")]
		public int EnhancedLongEveningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EnhancedLongEveningEndMinute", Order = 53, GroupName = "0. Optimized version")]
		public int EnhancedLongEveningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "StrongShortEveningStartHour", Order = 54, GroupName = "0. Optimized version")]
		public int StrongShortEveningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "StrongShortEveningStartMinute", Order = 55, GroupName = "0. Optimized version")]
		public int StrongShortEveningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "StrongShortEveningEndHour", Order = 56, GroupName = "0. Optimized version")]
		public int StrongShortEveningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "StrongShortEveningEndMinute", Order = 57, GroupName = "0. Optimized version")]
		public int StrongShortEveningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "LongValueMorningStartHour", Order = 58, GroupName = "0. Optimized version")]
		public int LongValueMorningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "LongValueMorningStartMinute", Order = 59, GroupName = "0. Optimized version")]
		public int LongValueMorningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "LongValueMorningEndHour", Order = 60, GroupName = "0. Optimized version")]
		public int LongValueMorningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "LongValueMorningEndMinute", Order = 61, GroupName = "0. Optimized version")]
		public int LongValueMorningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "LongValueEveningStartHour", Order = 62, GroupName = "0. Optimized version")]
		public int LongValueEveningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "LongValueEveningStartMinute", Order = 63, GroupName = "0. Optimized version")]
		public int LongValueEveningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "LongValueEveningEndHour", Order = 64, GroupName = "0. Optimized version")]
		public int LongValueEveningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "LongValueEveningEndMinute", Order = 65, GroupName = "0. Optimized version")]
		public int LongValueEveningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortMomentumMorningStartHour", Order = 66, GroupName = "0. Optimized version")]
		public int ShortMomentumMorningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortMomentumMorningStartMinute", Order = 67, GroupName = "0. Optimized version")]
		public int ShortMomentumMorningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortMomentumMorningEndHour", Order = 68, GroupName = "0. Optimized version")]
		public int ShortMomentumMorningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortMomentumMorningEndMinute", Order = 69, GroupName = "0. Optimized version")]
		public int ShortMomentumMorningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortMomentumEveningStartHour", Order = 70, GroupName = "0. Optimized version")]
		public int ShortMomentumEveningStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortMomentumEveningStartMinute", Order = 71, GroupName = "0. Optimized version")]
		public int ShortMomentumEveningStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortMomentumEveningEndHour", Order = 72, GroupName = "0. Optimized version")]
		public int ShortMomentumEveningEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortMomentumEveningEndMinute", Order = 73, GroupName = "0. Optimized version")]
		public int ShortMomentumEveningEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortMomentumBlackoutStartHour", Order = 74, GroupName = "0. Optimized version")]
		public int ShortMomentumBlackoutStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortMomentumBlackoutStartMinute", Order = 75, GroupName = "0. Optimized version")]
		public int ShortMomentumBlackoutStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "ShortMomentumBlackoutEndHour", Order = 76, GroupName = "0. Optimized version")]
		public int ShortMomentumBlackoutEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "ShortMomentumBlackoutEndMinute", Order = 77, GroupName = "0. Optimized version")]
		public int ShortMomentumBlackoutEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "OptimalTimeStopMultiplier", Order = 78, GroupName = "0. Optimized version")]
		public double OptimalTimeStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "HighRiskStopMultiplier", Order = 79, GroupName = "0. Optimized version")]
		public double HighRiskStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "OrdinaryTimeStopMultiplier", Order = 80, GroupName = "0. Optimized version")]
		public double OrdinaryTimeStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "StrongSignalStopMultiplier", Order = 81, GroupName = "0. Optimized version")]
		public double StrongSignalStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "ValueQuickStopMultiplier", Order = 82, GroupName = "0. Optimized version")]
		public double ValueQuickStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "RetracementReversalStopMultiplier", Order = 83, GroupName = "0. Optimized version")]
		public double RetracementReversalStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "VolatilityClusterStopMultiplier", Order = 84, GroupName = "0. Optimized version")]
		public double VolatilityClusterStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "HighAtrStopThreshold", Order = 85, GroupName = "0. Optimized version")]
		public double HighAtrStopThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "HighAtrStopMultiplier", Order = 86, GroupName = "0. Optimized version")]
		public double HighAtrStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "StopTighteningLossCount", Order = 87, GroupName = "0. Optimized version")]
		public int StopTighteningLossCount { get; set; }

		[NinjaScriptProperty]
		[Range(0.01, double.MaxValue)]
		[Display(Name = "LossStreakStopMultiplier", Order = 88, GroupName = "0. Optimized version")]
		public double LossStreakStopMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "HighRiskQualityThreshold", Order = 89, GroupName = "0. Optimized version")]
		public double HighRiskQualityThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "OutsideWindowQualityThreshold", Order = 90, GroupName = "0. Optimized version")]
		public double OutsideWindowQualityThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "UnratedSignalQuality", Order = 91, GroupName = "0. Optimized version")]
		public double UnratedSignalQuality { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "LossStreakQualityThreshold", Order = 92, GroupName = "0. Optimized version")]
		public double LossStreakQualityThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "SingleLossQualityThreshold", Order = 93, GroupName = "0. Optimized version")]
		public double SingleLossQualityThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "ClusterQualityThreshold", Order = 94, GroupName = "0. Optimized version")]
		public double ClusterQualityThreshold { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "MinimumWinRate", Order = 95, GroupName = "0. Optimized version")]
		public double MinimumWinRate { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "QualityLossStreakCount", Order = 96, GroupName = "0. Optimized version")]
		public int QualityLossStreakCount { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SingleLossCount", Order = 97, GroupName = "0. Optimized version")]
		public int SingleLossCount { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "WinRateMinimumEntries", Order = 98, GroupName = "0. Optimized version")]
		public int WinRateMinimumEntries { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RepeatSignalWaitMinutes", Order = 99, GroupName = "0. Optimized version")]
		public int RepeatSignalWaitMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "OtherSequenceWaitMinutes", Order = 100, GroupName = "0. Optimized version")]
		public int OtherSequenceWaitMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EarlyExitTimeDivisor", Order = 101, GroupName = "0. Optimized version")]
		public int EarlyExitTimeDivisor { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "ScaleOutProfitThresholdTicks", Order = 102, GroupName = "0. Optimized version")]
		public int ScaleOutProfitThresholdTicks { get; set; }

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
            
            for (int i = 0; i < LongRangeBars && i < CurrentBars[0]; i++)
            {
                if (High[i] > highestHigh5) highestHigh5 = High[i];
                if (Low[i] < lowestLow5) lowestLow5 = Low[i];
            }
            
            double highestHigh2 = High[0];
            double lowestLow2 = Low[0];
            
            for (int i = 0; i < ShortRangeBars && i < CurrentBars[0]; i++)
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
                MAEMultiplier = 1.0;
                return;
            }
            
            // Get current time (assumes Eastern Time)
            DateTime currentTime = Time[0];
            TimeSpan timeOfDay = currentTime.TimeOfDay;
            DayOfWeek day = currentTime.DayOfWeek;
            
            // Updated optimal windows for better performance
            IsOptimalTimeWindow = (timeOfDay >= new TimeSpan(OptimalMorningStartHour, OptimalMorningStartMinute, 0) && timeOfDay <= new TimeSpan(OptimalMorningEndHour, OptimalMorningEndMinute, 0)) || 
                                 (timeOfDay >= new TimeSpan(OptimalEveningStartHour, OptimalEveningStartMinute, 0) && timeOfDay <= new TimeSpan(OptimalEveningEndHour, OptimalEveningEndMinute, 0));
            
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
                MAEMultiplier = HighRiskStopMultiplier; // Adjusted from 0.4 to 0.6 - less aggressive
            else
                MAEMultiplier = OrdinaryTimeStopMultiplier; // Adjusted from 0.7 to 0.8 - less aggressive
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
				if ((Time[0].Date - lastTradingDay.Date).TotalDays > 3)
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
				if (timeOfDay >= new TimeSpan(CloseBlackoutStartHour, CloseBlackoutStartMinute, 0) && timeOfDay <= new TimeSpan(CloseBlackoutEndHour, CloseBlackoutEndMinute, 0))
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
					isOptimalTime = (timeOfDay >= new TimeSpan(StrongMomentumMorningStartHour, StrongMomentumMorningStartMinute, 0) && timeOfDay <= new TimeSpan(StrongMomentumMorningEndHour, StrongMomentumMorningEndMinute, 0)) ||
								  (timeOfDay >= new TimeSpan(EnhancedLongEveningStartHour, EnhancedLongEveningStartMinute, 0) && timeOfDay <= new TimeSpan(EnhancedLongEveningEndHour, EnhancedLongEveningEndMinute, 0));
				}
				// ShortStrongMomentum optimal times
				else if (signalName == "ShortStrongMomentum")
				{
					isOptimalTime = (timeOfDay >= new TimeSpan(StrongMomentumMorningStartHour, StrongMomentumMorningStartMinute, 0) && timeOfDay <= new TimeSpan(StrongMomentumMorningEndHour, StrongMomentumMorningEndMinute, 0)) ||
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
					if (!SignalQualityRating.ContainsKey(signalName) || SignalQualityRating[signalName] < OutsideWindowQualityThreshold)
						return false;
				}
			}
			
			// Signal quality filtering
			if (EnableSignalQuality)
			{
				// Don't take lower quality signals when we've had consecutive losses
				double qualityRating = SignalQualityRating.ContainsKey(signalName) ? SignalQualityRating[signalName] : UnratedSignalQuality;
				
				// More selective filtering when consecutive losses
				if (ConsecutiveLosses >= QualityLossStreakCount && qualityRating < LossStreakQualityThreshold)
					return false;
				else if (ConsecutiveLosses == SingleLossCount && qualityRating < SingleLossQualityThreshold)
					return false;
					
				// After a volatility cluster, only take highest quality signals
				if (IsVolatilityCluster && qualityRating < ClusterQualityThreshold)
					return false;
					
				// Be more selective when win rate is poor
                if (TotalTrades > WinRateMinimumEntries)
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
				if (timeSinceLastSignal.TotalMinutes < RepeatSignalWaitMinutes)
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
					if (!favorableSequence && timeSinceLastSignal.TotalMinutes < OtherSequenceWaitMinutes)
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
			// Get base size from cycle settings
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
			double volatilityFactor = IsVolatilityCluster ? 0.7 : 1.0;
            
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
			return Math.Max(1, finalSize);
		}

		/// <summary>
		/// Determine base position size from cycle day
		/// </summary>
		private int GetCycleBasedQuantity()
		{
			if (!EnableCycleOptimization)
				return Convert.ToInt32(DefaultQuantity);
				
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
                baseStopLoss = (int)(baseStopLoss * StrongSignalStopMultiplier); // Safer signals get tighter stops, but not too tight
			else if (signalName.Contains("Value") || signalName.Contains("Quick"))
				baseStopLoss = (int)(baseStopLoss * ValueQuickStopMultiplier); // Value signals get moderately tight stops
            else if (signalName.Contains("Retracement") || signalName.Contains("Reversal"))
				baseStopLoss = (int)(baseStopLoss * RetracementReversalStopMultiplier); // Wider stop for riskier signals but not as wide as before
			
			// Apply time window factor
			baseStopLoss = (int)(baseStopLoss * MAEMultiplier);
			
			// Market regime adjustment
			if (IsVolatilityCluster)
				baseStopLoss = (int)(baseStopLoss * VolatilityClusterStopMultiplier); // Adjusted from 0.7 to 0.8 - less aggressive
                
            // Adjust stop loss based on current volatility
            double currentATR = ATR1[0];
            double averageATR = 0;
            for (int i = 0; i < AtrAveragePeriod && i < CurrentBars[0]; i++) 
                averageATR += ATR1[i];
            averageATR /= AtrAveragePeriod;
            
            if (currentATR > averageATR * HighAtrStopThreshold)
                baseStopLoss = (int)(baseStopLoss * HighAtrStopMultiplier); // Wider stops in higher volatility
            
            // Apply consecutive loss adjustment
            if (ConsecutiveLosses >= StopTighteningLossCount)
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
		
		#region Core Methods

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description                         = @"OPTIMIZED version of the author's open-source ATS class Strategy94 (Strategy 94; not the author's settings). Enhanced version of Strategy44 with 3-day cycle optimization and MAE reduction";
				Name                                = "Strategy94Optimized";
				Calculate                           = Calculate.OnBarClose;
				EntriesPerDirection                 = 1;
				EntryHandling                       = EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy        = true;
				ExitOnSessionCloseSeconds           = 30;
				IsFillLimitOnTouch                  = false;
				MaximumBarsLookBack                 = MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution                 = OrderFillResolution.Standard;
				Slippage                            = 0;
				StartBehavior                       = StartBehavior.WaitUntilFlat;
				TimeInForce                         = TimeInForce.Gtc;
				TraceOrders                         = false;
				RealtimeErrorHandling               = RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling                  = StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade                 = 20;
				IsInstantiatedOnEachOptimizationIteration = true;

				MacdFastPeriod = 8;
				MacdSlowPeriod = 17;
				MacdSignalPeriod = 9;
				AtrPeriod = 14;
				FastTrendSmaPeriod = 20;
				SlowTrendSmaPeriod = 50;
				CrossLookbackBars = 1;
				MomentumLookbackBars = 1;
				MomentumMultiplier = 1.2;
				ReversalRecentBarsAgo = 1;
				ReversalEarlierBarsAgo = 2;
				ReversalMacdThreshold = 0;
				LongRangeBars = 5;
				ShortRangeBars = 2;
				RecentTrueRangeBars = 3;
				RangeRatioThreshold = 0.7;
				AtrAveragePeriod = 14;
				OptimalMorningStartHour = 6;
				OptimalMorningStartMinute = 30;
				OptimalMorningEndHour = 10;
				OptimalMorningEndMinute = 30;
				OptimalEveningStartHour = 20;
				OptimalEveningStartMinute = 0;
				OptimalEveningEndHour = 22;
				OptimalEveningEndMinute = 30;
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
				CloseBlackoutStartHour = 15;
				CloseBlackoutStartMinute = 45;
				CloseBlackoutEndHour = 16;
				CloseBlackoutEndMinute = 0;
				StrongMomentumMorningStartHour = 6;
				StrongMomentumMorningStartMinute = 30;
				StrongMomentumMorningEndHour = 12;
				StrongMomentumMorningEndMinute = 30;
				EnhancedLongEveningStartHour = 18;
				EnhancedLongEveningStartMinute = 0;
				EnhancedLongEveningEndHour = 22;
				EnhancedLongEveningEndMinute = 0;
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
				OptimalTimeStopMultiplier = 1.0;
				HighRiskStopMultiplier = 0.6;
				OrdinaryTimeStopMultiplier = 0.8;
				StrongSignalStopMultiplier = 0.7;
				ValueQuickStopMultiplier = 0.8;
				RetracementReversalStopMultiplier = 1.1;
				VolatilityClusterStopMultiplier = 0.8;
				HighAtrStopThreshold = 1.3;
				HighAtrStopMultiplier = 1.1;
				StopTighteningLossCount = 2;
				LossStreakStopMultiplier = 0.9;
				HighRiskQualityThreshold = 0.9;
				OutsideWindowQualityThreshold = 0.9;
				UnratedSignalQuality = 0.5;
				LossStreakQualityThreshold = 0.9;
				SingleLossQualityThreshold = 0.8;
				ClusterQualityThreshold = 0.9;
				MinimumWinRate = 0.5;
				QualityLossStreakCount = 2;
				SingleLossCount = 1;
				WinRateMinimumEntries = 10;
				RepeatSignalWaitMinutes = 30;
				OtherSequenceWaitMinutes = 15;
				EarlyExitTimeDivisor = 2;
				ScaleOutProfitThresholdTicks = 0;
				
				// Standard parameters
				SL                    = 500;
				TP                    = 20;
				Limitlong            = 0;
				Limitshort           = 0;
				
				// Long signal parameters (asymmetric window)
				MACDtop              = 6;
				MACDbottom           = -26;
				
				// Short signal parameters (complementary asymmetric window)
				MACDtopShort         = 26;
				MACDbottomShort      = -6;
				
				// Time-based exit parameters
				EnableTimeExit       = true;
				TimeExitMinutes      = 5;
				ScaleOutPercentage   = 50;
				
				// Cycle optimization parameters
				EnableCycleOptimization = true;
				Day1PositionSize        = 5;
				Day2PositionSize        = 8;
				Day3PositionSize        = 10;
				ResetPositionSize       = 5;
				
				// New parameters for enhanced strategy
				EnableTimeFiltering  = true;
				EnableSignalQuality  = true;
				EnableAdaptiveStops  = true;
				MaxTradesPerHour     = 2;
				VolatilityThreshold  = 1.5;
				EnableRangeFilter    = true;
                EnableTrendFilter    = true;
                EnableEarlyPartialExit = true;
                EarlyExitProfitTicks = 21;
				
				// Initialize reference points
				PreviousCrossupBid        = 1;
				PreviouscrossdownBid      = 1;
				PreviouscrossaboveMACDbid = 1;
				PreviouscrossdownMACD     = 1;
				PreviouscrossaboveMACD    = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 90-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SL = 875; TP = 46; MACDtopShort = 6; MACDbottomShort = -26; TimeExitMinutes = 21; Day1PositionSize = 1;
				Day2PositionSize = 1; Day3PositionSize = 1; ResetPositionSize = 1; EnableAdaptiveStops = false; MaxTradesPerHour = 5;
				EnableRangeFilter = false; EarlyExitProfitTicks = 50; OptimalMorningStartHour = 5; OptimalMorningEndHour = 9;
				OptimalEveningStartHour = 19; OptimalEveningEndHour = 21; AfternoonRiskStartHour = 14; AfternoonRiskEndHour = 15;
				MorningRiskStartHour = 3; MorningRiskEndHour = 5; OvernightRiskStartHour = 22; OvernightRiskEndHour = 1;
				FridayRiskStartHour = 11; MondayRiskEndHour = 6; CloseBlackoutStartHour = 14; CloseBlackoutEndHour = 15;
				StrongMomentumMorningStartHour = 5; StrongMomentumMorningEndHour = 11; EnhancedLongEveningStartHour = 17;
				EnhancedLongEveningEndHour = 21; StrongShortEveningStartHour = 19; StrongShortEveningEndHour = 22; LongValueMorningStartHour = 6;
				LongValueMorningEndHour = 10; LongValueEveningStartHour = 19; LongValueEveningEndHour = 21; ShortMomentumMorningStartHour = 7;
				ShortMomentumMorningEndHour = 9; ShortMomentumEveningStartHour = 17; ShortMomentumEveningEndHour = 20;
				ShortMomentumBlackoutStartHour = 21; ShortMomentumBlackoutEndHour = 5;
			}
			else if (State == State.Configure)
			{
                // If primary series is not already 15 minutes, add a 15-minute series
                if (BarsPeriod == null || BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 15)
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
				MACD1 = MACD(MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				ATR1 = ATR(AtrPeriod);
                SMA20 = SMA(FastTrendSmaPeriod);
                SMA50 = SMA(SlowTrendSmaPeriod);
				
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
				PreviousCrossupBid     = Convert.ToInt32(GetCurrentBid());
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			// Set 2: Update long crossover down reference point
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossdownBid  = Convert.ToInt32(GetCurrentBid());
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
				&& (MACD1.Default[0] > MACD1.Default[MomentumLookbackBars] * MomentumMultiplier)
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
				&& (MACD1.Default[ReversalRecentBarsAgo] <= MACD1.Default[ReversalEarlierBarsAgo])
				&& (MACD1.Default[0] > ReversalMacdThreshold)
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
			
			// Set 9: Short Value Entry
			if (((GetCurrentBid() + (Limitshort * TickSize)) > PreviousCrossupBid)
				 && CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
				 && MACD1.Default[0] < PreviouscrossaboveMACD
				 && MACD1.Avg[0] < MACDtopShort
				 && MACD1.Avg[0] > MACDbottomShort
                 && (isDowntrend || IsVolatilityCluster))
			{
				if (ShouldTakeTrade("ShortValue"))
				{
					EnterShortWithEnhancedRisk("ShortValue");
				}
			}
			
			// Set 10: Short Momentum Entry
			if (((GetCurrentBid() + (Limitshort * TickSize)) > PreviousCrossupBid)
				 && CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
				 && MACD1.Default[0] > PreviouscrossaboveMACD
				 && MACD1.Avg[0] > MACDbottomShort
				 && MACD1.Avg[0] < MACDtopShort
                 && (isDowntrend || IsVolatilityCluster))
			{
				if (ShouldTakeTrade("ShortMomentum"))
				{
					EnterShortWithEnhancedRisk("ShortMomentum");
				}
			}
			
			// Set 13: Short Momentum Continuation (New)
			if (((GetCurrentBid() + (Limitshort * TickSize)) < PreviouscrossdownBid)
				 && CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
				 && MACD1.Default[0] < PreviouscrossdownMACD
				 && MACD1.Avg[0] < MACDtopShort
				 && MACD1.Avg[0] > MACDbottomShort
                 && (isDowntrend || IsVolatilityCluster))
			{
				if (ShouldTakeTrade("ShortMomentumContinuation"))
				{
					EnterShortWithEnhancedRisk("ShortMomentumContinuation");
				}
			}
			
			// Set 14: Rapid Short Entry on Strong Momentum (New)
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars)
				&& (MACD1.Default[0] < MACD1.Default[MomentumLookbackBars] * MomentumMultiplier)  // Accelerating downside momentum
				&& (MACD1.Avg[0] < MACDtopShort)
				&& (MACD1.Avg[0] > MACDbottomShort)
                && (isDowntrend || IsVolatilityCluster))
			{
				if (ShouldTakeTrade("ShortStrongMomentum"))
				{
					EnterShortWithEnhancedRisk("ShortStrongMomentum");
				}
			}
		}
		
		#endregion
	}
}
