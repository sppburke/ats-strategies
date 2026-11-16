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
// ================================================================================================
// ENHANCED build of Strategy94v2  (roster: "(account)", Satellite)
//
// Base logic UNCHANGED — the full Strategy94v2 scenario engine (MACD(8,17,9)+ATR+SMAs; retracement/
// momentum/value/reversal long sets + momentum short sets; enhanced-risk position sizing; adaptive
// stops; day-cycle optimization; signal-quality + range filters). SelectedScenario is baked to
// ScenarioType.Default CONFIRMED from the recorded instance (VPS db 2026-07-13); its 8 custom overrides
// are baked into SetDefaults (see W4 v4 FIX tags).
// "1000-tick" = the chart series (a chart setting, not forced from code). Added: TIME GATE (scenario time filter off)
// + DIRECTION enum (gated inside the two enhanced-risk helpers). SIZE stays native (enhanced-risk).
//
//   ROSTER STATS : n=1043, winN=87, window PF 1.47, PF-2d 1.46, window net +$7,695.
//   WINDOW       : 22:30-05:00 CT (native Central clock, OVERNIGHT — baked verbatim below).
//   INSTRUMENT   : NQ            DATA SERIES: 1000-Tick
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	public class Strategy94_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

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
		[Display(Name="Enable Time Filter", Order=100, GroupName="0. Enhanced")]
		public bool EnableTimeFilter { get; set; }

		[NinjaScriptProperty][Range(0, 235959)]
		[Display(Name="Start Time (HHMMSS, CT)", Order=101, GroupName="0. Enhanced")]
		public int StartTime { get; set; }

		[NinjaScriptProperty][Range(0, 235959)]
		[Display(Name="End Time (HHMMSS, CT)", Order=102, GroupName="0. Enhanced")]
		public int EndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Flatten At Window End", Order=103, GroupName="0. Enhanced")]
		public bool FlattenAtWindowEnd { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Direction (Long/Short/Both)", Order=104, GroupName="0. Enhanced")]
		public TradeDir Direction { get; set; }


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

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=6, GroupName="Long Signal Parameters")]
		public int MACDtop { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=7, GroupName="Long Signal Parameters")]
		public int MACDbottom { get; set; }
		
		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtopShort", Order=8, GroupName="Short Signal Parameters")]
		public int MACDtopShort { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottomShort", Order=9, GroupName="Short Signal Parameters")]
		public int MACDbottomShort { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Time Exit", Order=10, GroupName="Time-Based Exit")]
		public bool EnableTimeExit { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Time Exit Minutes", Order=11, GroupName="Time-Based Exit")]
		public int TimeExitMinutes { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name="Scale Out Percentage", Order=12, GroupName="Time-Based Exit")]
		public int ScaleOutPercentage { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Cycle Optimization", Order=13, GroupName="3-Day Cycle")]
		public bool EnableCycleOptimization { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Day 1 Position Size", Order=14, GroupName="3-Day Cycle")]
		public int Day1PositionSize { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Day 2 Position Size", Order=15, GroupName="3-Day Cycle")]
		public int Day2PositionSize { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Day 3 Position Size", Order=16, GroupName="3-Day Cycle")]
		public int Day3PositionSize { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Reset Position Size", Order=17, GroupName="3-Day Cycle")]
		public int ResetPositionSize { get; set; }
		
		// New enhanced strategy parameters
		[NinjaScriptProperty]
		[Display(Name="Enable Time Filtering", Order=18, GroupName="Enhanced Strategy")]
		public bool EnableTimeFiltering { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Signal Quality", Order=19, GroupName="Enhanced Strategy")]
		public bool EnableSignalQuality { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Adaptive Stops", Order=20, GroupName="Enhanced Strategy")]
		public bool EnableAdaptiveStops { get; set; }
		
		[NinjaScriptProperty]
		[Range(1, 5)]
		[Display(Name="Max Trades Per Hour", Order=21, GroupName="Enhanced Strategy")]
		public int MaxTradesPerHour { get; set; }
		
		[NinjaScriptProperty]
		[Range(1.0, 3.0)]
		[Display(Name="Volatility Threshold", Order=22, GroupName="Enhanced Strategy")]
		public double VolatilityThreshold { get; set; }
		
		[NinjaScriptProperty]
		[Display(Name="Enable Range Filter", Order=23, GroupName="Enhanced Strategy")]
		public bool EnableRangeFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name="Enable Trend Filter", Order=24, GroupName="Enhanced Strategy")]
        public bool EnableTrendFilter { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name="Enable Early Partial Exit", Order=25, GroupName="Enhanced Strategy")]
        public bool EnableEarlyPartialExit { get; set; }
        
        [NinjaScriptProperty]
        [Range(20, 80)]
        [Display(Name="Early Exit Profit Ticks", Order=26, GroupName="Enhanced Strategy")]
        public int EarlyExitProfitTicks { get; set; }

        #endregion
        
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "Strategy 94 — Q3/Q4 forward-test Enhanced build";
				Name = "Strategy94_Enhanced";
				Calculate = Calculate.OnBarClose;
				EntriesPerDirection = 1;
				EntryHandling = EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy = true;
				ExitOnSessionCloseSeconds = 30;
				IsFillLimitOnTouch = false;
				MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution = OrderFillResolution.Standard;
				Slippage = 0;
				StartBehavior = StartBehavior.WaitUntilFlatSynchronizeAccount;
				TimeInForce = TimeInForce.Gtc;
				TraceOrders = false;
				RealtimeErrorHandling = RealtimeErrorHandling.IgnoreAllErrors;
				StopTargetHandling = StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade = 20;
				IsInstantiatedOnEachOptimizationIteration = true;
				
				// Default scenario type
				SelectedScenario = ScenarioType.Default;
				
				// Default standard parameters (these will be overridden by the scenario presets)
				SL = 500;
				TP = 20;
				Limitlong = 0;
				Limitshort = 0;
				
				// Default long signal parameters
				MACDtop = 6;
				MACDbottom = -26;
				
				// Default short signal parameters
				MACDtopShort = 26;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				MACDbottomShort = -6;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				
				// Default time-based exit parameters
				EnableTimeExit = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				TimeExitMinutes = 5;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				ScaleOutPercentage = 50;
				
				// Default cycle optimization parameters
				EnableCycleOptimization = true;
				Day1PositionSize = 5;
				Day2PositionSize = 8;
				Day3PositionSize = 10;
				ResetPositionSize = 5;
				
				// Default parameters for enhanced strategy
				EnableTimeFiltering = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				EnableSignalQuality = true;
				EnableAdaptiveStops = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				MaxTradesPerHour = 2;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				VolatilityThreshold = 1.5;
				EnableRangeFilter = true;
                EnableTrendFilter = true;
                EnableEarlyPartialExit = true;
                EarlyExitProfitTicks = 21;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
				
				// Initialize reference points
				PreviousCrossupBid = 1;
				PreviouscrossdownBid = 1;
				PreviouscrossaboveMACDbid = 1;
				PreviouscrossdownMACD = 1;
				PreviouscrossaboveMACD = 1;
				DisconnectDelaySeconds = 8000;
				ConnectionLossHandling = ConnectionLossHandling.Recalculate;

				// ---- Enhanced: TIME GATE + DIRECTION (size = native enhanced-risk) ----
				EnableTimeFilter   = true;
				StartTime          = 223000;   // 22:30 CT
				EndTime            = 50000;    // 05:00 CT
				FlattenAtWindowEnd = true;
				Direction          = TradeDir.Both;
			}
			else if (State == State.Configure)
			{
				// Apply preset parameters if a scenario is selected
				ApplyScenarioParameters();
				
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
				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
				// Initialize indicators
				MACD1 = MACD(8, 17, 9);
				ATR1 = ATR(14);
                SMA20 = SMA(20);
                SMA50 = SMA(50);
				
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

		// Central-clock session gate; handles overnight windows where StartTime > EndTime.
		private bool InSession()
		{
			if (!EnableTimeFilter) return true;
			int now = ToTime(Time[0]);
			return StartTime <= EndTime
				? (now >= StartTime && now < EndTime)
				: (now >= StartTime || now < EndTime);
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
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1))
			{
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid());
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			// Set 2: Update long crossover down reference point
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1))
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
			
			// TIME GATE: outside the window, flatten and take no new entries.
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// Set 5: Long Retracement Entry
			if (((GetCurrentBid() + (Limitlong * TickSize)) > PreviouscrossdownBid)
				 && CrossAbove(MACD1.Default, MACD1.Avg, 1)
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
				 && CrossAbove(MACD1.Default, MACD1.Avg, 1)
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
				 && CrossAbove(MACD1.Default, MACD1.Avg, 1)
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
				 && CrossAbove(MACD1.Default, MACD1.Avg, 1)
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
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1)
				&& (MACD1.Default[0] > MACD1.Default[1] * 1.2)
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
			if (CrossAbove(MACD1.Default, MACD1.Avg, 1)
				&& (MACD1.Default[1] <= MACD1.Default[2])
				&& (MACD1.Default[0] > 0)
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
			
			// Add short entry patterns here similar to the long patterns above
			// For example:
			
			// Set 9: Short Momentum Entry
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1)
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
			if (CrossBelow(MACD1.Default, MACD1.Avg, 1)
				&& (MACD1.Default[0] < MACD1.Default[1] * 0.8)
				&& MACD1.Avg[0] > MACDtopShort
				&& (isDowntrend || IsVolatilityCluster))
			{
				if (ShouldTakeTrade("ShortStrongMomentum"))
				{
					EnterShortWithEnhancedRisk("ShortStrongMomentum");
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
            ScenarioFour = 4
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
                    // Scenario 1: 69/500/20/0/0/6/-26/6/-26/False/21/50/True/5/8/10/5/False/True/False/5/1.5/True/True/True/50
                    BarsRequiredToTrade = 69;
                    SL = 500;
                    TP = 20;
                    Limitlong = 0;
                    Limitshort = 0;
                    MACDtop = 6;
                    MACDbottom = -26;
                    MACDtopShort = 26;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MACDbottomShort = -6;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableTimeExit = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    TimeExitMinutes = 5;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    ScaleOutPercentage = 50;
                    EnableCycleOptimization = true;
                    Day1PositionSize = 5;
                    Day2PositionSize = 8;
                    Day3PositionSize = 10;
                    ResetPositionSize = 5;
                    EnableTimeFiltering = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MaxTradesPerHour = 2;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    VolatilityThreshold = 1.5;
                    EnableRangeFilter = true;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = true;
                    EarlyExitProfitTicks = 21;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    break;
                    
                case ScenarioType.ScenarioTwo:
                    // Scenario 2: 62/500/20/0/0/6/-26/6/-26/False/21/50/True/5/8/10/5/False/True/True/5/1.5/True/False/False/50
                    BarsRequiredToTrade = 62;
                    SL = 500;
                    TP = 20;
                    Limitlong = 0;
                    Limitshort = 0;
                    MACDtop = 6;
                    MACDbottom = -26;
                    MACDtopShort = 26;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MACDbottomShort = -6;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableTimeExit = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    TimeExitMinutes = 5;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    ScaleOutPercentage = 50;
                    EnableCycleOptimization = true;
                    Day1PositionSize = 5;
                    Day2PositionSize = 8;
                    Day3PositionSize = 10;
                    ResetPositionSize = 5;
                    EnableTimeFiltering = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = true;
                    MaxTradesPerHour = 2;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    VolatilityThreshold = 1.5;
                    EnableRangeFilter = true;
                    EnableTrendFilter = false;
                    EnableEarlyPartialExit = false;
                    EarlyExitProfitTicks = 21;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    break;
                    
                case ScenarioType.ScenarioThree:
                    // Scenario 3: 62/500/20/0/0/6/-26/6/-26/False/21/50/True/5/8/10/5/True/True/False/5/1.5/False/True/True/50
                    BarsRequiredToTrade = 62;
                    SL = 500;
                    TP = 20;
                    Limitlong = 0;
                    Limitshort = 0;
                    MACDtop = 6;
                    MACDbottom = -26;
                    MACDtopShort = 26;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MACDbottomShort = -6;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableTimeExit = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    TimeExitMinutes = 5;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    ScaleOutPercentage = 50;
                    EnableCycleOptimization = true;
                    Day1PositionSize = 5;
                    Day2PositionSize = 8;
                    Day3PositionSize = 10;
                    ResetPositionSize = 5;
                    EnableTimeFiltering = true;
                    EnableSignalQuality = true;
                    EnableAdaptiveStops = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MaxTradesPerHour = 2;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    VolatilityThreshold = 1.5;
                    EnableRangeFilter = false;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = true;
                    EarlyExitProfitTicks = 21;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    break;
                    
                case ScenarioType.ScenarioFour:
                    // Scenario 4: 62/500/20/0/0/6/-26/6/-26/False/21/50/True/5/8/10/5/False/False/False/5/1.5/False/True/False/50
                    BarsRequiredToTrade = 62;
                    SL = 500;
                    TP = 20;
                    Limitlong = 0;
                    Limitshort = 0;
                    MACDtop = 6;
                    MACDbottom = -26;
                    MACDtopShort = 26;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MACDbottomShort = -6;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableTimeExit = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    TimeExitMinutes = 5;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    ScaleOutPercentage = 50;
                    EnableCycleOptimization = true;
                    Day1PositionSize = 5;
                    Day2PositionSize = 8;
                    Day3PositionSize = 10;
                    ResetPositionSize = 5;
                    EnableTimeFiltering = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    EnableSignalQuality = false;
                    EnableAdaptiveStops = true;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    MaxTradesPerHour = 2;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
                    VolatilityThreshold = 1.5;
                    EnableRangeFilter = false;
                    EnableTrendFilter = true;
                    EnableEarlyPartialExit = false;
                    EarlyExitProfitTicks = 21;   // W4 v4 FIX 2026-07-13: matched to the RECORDED instance that earned the roster stats (VPS db audit)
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
            
            for (int i = 0; i < 5 && i < CurrentBars[0]; i++)
            {
                if (High[i] > highestHigh5) highestHigh5 = High[i];
                if (Low[i] < lowestLow5) lowestLow5 = Low[i];
            }
            
            double highestHigh2 = High[0];
            double lowestLow2 = Low[0];
            
            for (int i = 0; i < 2 && i < CurrentBars[0]; i++)
            {
                if (High[i] > highestHigh2) highestHigh2 = High[i];
                if (Low[i] < lowestLow2) lowestLow2 = Low[i];
            }
            
            fiveDayRange = highestHigh5 - lowestLow5;
            twoDayRange = highestHigh2 - lowestLow2;
            
            // If recent range is expanding significantly, market may be breaking out
            IsRangeMarket = (twoDayRange / fiveDayRange < 0.7); // Relaxed threshold from 0.6 to 0.7
            
            // Detect volatility clusters (consecutive large moves)
            double avgTrueRange = ATR1[0];
            double recentATR = 0;
            
            // Calculate recent ATR manually
            double sum = 0;
            for (int i = 0; i < 3 && i < CurrentBars[0]; i++)
            {
                sum += Math.Max(High[i] - Low[i], Math.Max(Math.Abs(High[i] - Close[i+1]), Math.Abs(Low[i] - Close[i+1])));
            }
            recentATR = sum / 3;
            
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
            IsOptimalTimeWindow = (timeOfDay >= new TimeSpan(6, 30, 0) && timeOfDay <= new TimeSpan(10, 30, 0)) || 
                                 (timeOfDay >= new TimeSpan(20, 0, 0) && timeOfDay <= new TimeSpan(22, 30, 0));
            
            // High-risk windows (3:00PM-4:00PM, 4:00AM-6:00AM, 11:00PM-2:00AM ET)
            IsHighRiskTimeWindow = (timeOfDay >= new TimeSpan(15, 0, 0) && timeOfDay <= new TimeSpan(16, 0, 0)) ||
                                  (timeOfDay >= new TimeSpan(4, 0, 0) && timeOfDay <= new TimeSpan(6, 0, 0)) ||
                                  (timeOfDay >= new TimeSpan(23, 0, 0) || timeOfDay <= new TimeSpan(2, 0, 0));
            
            // Friday afternoon adjustment
            if (day == DayOfWeek.Friday && timeOfDay >= new TimeSpan(12, 0, 0))
                IsHighRiskTimeWindow = true;
            
            // Monday morning adjustment
            if (day == DayOfWeek.Monday && timeOfDay <= new TimeSpan(7, 0, 0))
                IsHighRiskTimeWindow = true;
            
            // Set MAE multiplier based on time window
            if (IsOptimalTimeWindow) 
                MAEMultiplier = 1.0;
            else if (IsHighRiskTimeWindow)
                MAEMultiplier = 0.6; // Adjusted from 0.4 to 0.6 - less aggressive
            else
                MAEMultiplier = 0.8; // Adjusted from 0.7 to 0.8 - less aggressive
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
				if (timeOfDay >= new TimeSpan(15, 45, 0) && timeOfDay <= new TimeSpan(16, 0, 0))
					return false;
					
				// Filter by high-risk time windows
				if (IsHighRiskTimeWindow)
				{
					// For lower quality signals, avoid high-risk times entirely
					if (!SignalQualityRating.ContainsKey(signalName) || SignalQualityRating[signalName] < 0.9) // Increased threshold from 0.8 to 0.9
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
					isOptimalTime = (timeOfDay >= new TimeSpan(6, 30, 0) && timeOfDay <= new TimeSpan(12, 30, 0)) ||
								  (timeOfDay >= new TimeSpan(18, 0, 0) && timeOfDay <= new TimeSpan(22, 0, 0));
				}
				// ShortStrongMomentum optimal times
				else if (signalName == "ShortStrongMomentum")
				{
					isOptimalTime = (timeOfDay >= new TimeSpan(6, 30, 0) && timeOfDay <= new TimeSpan(12, 30, 0)) ||
								  (timeOfDay >= new TimeSpan(20, 30, 0) && timeOfDay <= new TimeSpan(23, 30, 0));
				}
				// LongValue optimal times
				else if (signalName == "LongValue")
				{
					isOptimalTime = (timeOfDay >= new TimeSpan(7, 30, 0) && timeOfDay <= new TimeSpan(11, 0, 0)) ||
								  (timeOfDay >= new TimeSpan(20, 0, 0) && timeOfDay <= new TimeSpan(22, 0, 0));
				}
				// ShortMomentum optimal times
				else if (signalName == "ShortMomentum")
				{
					isOptimalTime = (timeOfDay >= new TimeSpan(8, 0, 0) && timeOfDay <= new TimeSpan(10, 30, 0)) ||
								  (timeOfDay >= new TimeSpan(18, 0, 0) && timeOfDay <= new TimeSpan(21, 0, 0));
					
					// Avoid ShortMomentum during late night hours (highest risk of large MAEs)
					if ((timeOfDay >= new TimeSpan(22, 0, 0)) || (timeOfDay <= new TimeSpan(6, 0, 0)))
						return false;
				}
				
				// For non-optimal times, be more selective
				if (!isOptimalTime && !IsOptimalTimeWindow)
				{
					// Only take highest quality signals in non-optimal times
					if (!SignalQualityRating.ContainsKey(signalName) || SignalQualityRating[signalName] < 0.9)
						return false;
				}
			}
			
			// Signal quality filtering
			if (EnableSignalQuality)
			{
				// Don't take lower quality signals when we've had consecutive losses
				double qualityRating = SignalQualityRating.ContainsKey(signalName) ? SignalQualityRating[signalName] : 0.5;
				
				// More selective filtering when consecutive losses
				if (ConsecutiveLosses >= 2 && qualityRating < 0.9)
					return false;
				else if (ConsecutiveLosses == 1 && qualityRating < 0.8)
					return false;
					
				// After a volatility cluster, only take highest quality signals
				if (IsVolatilityCluster && qualityRating < 0.9)
					return false;
					
				// Be more selective when win rate is poor
                if (TotalTrades > 10)
                {
                    double winRate = (double)WinningTrades / TotalTrades;
                    if (winRate < 0.5 && !signalName.Contains("Enhanced") && !signalName.Contains("Strong"))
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
				if (timeSinceLastSignal.TotalMinutes < 30)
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
					if (!favorableSequence && timeSinceLastSignal.TotalMinutes < 15)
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
			if (Direction == TradeDir.Short) return;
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
			if (Direction == TradeDir.Long) return;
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
			double qualityFactor = 0.5;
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
            for (int i = 0; i < 14 && i < CurrentBars[0]; i++) 
                averageATR += ATR1[i];
            averageATR /= 14;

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
                baseStopLoss = (int)(baseStopLoss * 0.7); // Safer signals get tighter stops, but not too tight
			else if (signalName.Contains("Value") || signalName.Contains("Quick"))
				baseStopLoss = (int)(baseStopLoss * 0.8); // Value signals get moderately tight stops
            else if (signalName.Contains("Retracement") || signalName.Contains("Reversal"))
				baseStopLoss = (int)(baseStopLoss * 1.1); // Wider stop for riskier signals but not as wide as before
			
			// Apply time window factor
			baseStopLoss = (int)(baseStopLoss * MAEMultiplier);
			
			// Market regime adjustment
			if (IsVolatilityCluster)
				baseStopLoss = (int)(baseStopLoss * 0.8); // Adjusted from 0.7 to 0.8 - less aggressive
                
            // Adjust stop loss based on current volatility
            double currentATR = ATR1[0];
            double averageATR = 0;
            for (int i = 0; i < 14 && i < CurrentBars[0]; i++) 
                averageATR += ATR1[i];
            averageATR /= 14;
            
            if (currentATR > averageATR * 1.3)
                baseStopLoss = (int)(baseStopLoss * 1.1); // Wider stops in higher volatility
            
            // Apply consecutive loss adjustment
            if (ConsecutiveLosses >= 2)
                baseStopLoss = (int)(baseStopLoss * 0.9); // Tighter stops after multiple losses
			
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
                    timeInTrade.TotalMinutes >= TimeExitMinutes / 2 && 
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
                    if (ScaleOutPercentage > 0 && ScaleOutPercentage < 100 && currentProfitTicks > 0)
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