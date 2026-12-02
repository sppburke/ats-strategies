// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 34-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 34-minute bars, and set DrawdownMeanPnl = -40, HighEdgeMeanPnl = 60, LowEdgeMeanPnl = 20.
// On the micros the settings in account currency are one tenth: MNQ DrawdownMeanPnl = -20, HighEdgeMeanPnl = 30, LowEdgeMeanPnl = 10; MES DrawdownMeanPnl = -4, HighEdgeMeanPnl = 6, LowEdgeMeanPnl = 2 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy104_Enhanced (Strategy 104; not the author's settings).
// Reference: boxsrc/Strategies/ATS/W4_ForwardTest_Package_v4/Strategy104_Enhanced.cs
// Archive: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy104_Enhanced.cs
// New settings and reference literals:
//   PfePeriod = 14
//   PfeSmooth = 10
//   AtrPeriod = 14
//   PerformanceWindowTrades = 20
//   MinimumPerformanceTrades = 5
//   DrawdownMeanPnl = -200
//   DrawdownSharpe = -0.05
//   HighEdgeMeanPnl = 300
//   HighEdgeSharpe = 0.1
//   LowEdgeMeanPnl = 100
//   LowEdgeSharpe = 0.05
//   LowEdgeWinRate = 0.42
//   LossWindowTrades = 10
//   MinimumLossesForState = 3
//   LossAverageCount = 5
//   IsolatedLossGapHours = 50
//   HighEdgeUsCloseProfitFactor = 3.56
//   HighEdgeEuropeanProfitFactor = 1.91
//   HighEdgeUsOpenProfitFactor = 1.84
//   NeutralOvernightProfitFactor = 2.50
//   LowEdgeOvernightProfitFactor = 1.74
//   LowEdgeEuropeanProfitFactor = 1.53
//   EuropeanStartHour = 2
//   UsPremarketStartHour = 7
//   UsOpenStartHour = 9.5
//   UsAfternoonStartHour = 12
//   UsCloseStartHour = 16
//   AsianStartHour = 18
//   TopSizeProfitFactor = 3.0
//   MiddleSizeProfitFactor = 2.0
//   BaseSizeProfitFactor = 1.5
//   TopSizeMultiplier = 2.0
//   MiddleSizeMultiplier = 1.5
//   BaseSizeMultiplier = 1.0
//   BelowBaseSizeMultiplier = 0.5
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	/// <summary>
	/// Strategy 106: Dual-Layer HMM
	/// Layer 1: Performance States (High Edge, Neutral, Low Edge, Drawdown)
	/// Layer 2: Loss States (Steady, Severe Accumulation, Isolated, Trap)
	/// </summary>
	public class Strategy104_EnhancedOptimized : Strategy
	{
		// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
		private new void Print(object value) { }

		public enum TradeDir { Long, Short, Both }

		#region Variables
		private PFE PFE1;
		private ATR ATR1;
		
		private string currentSession = "";
		
		// LAYER 1: Performance States (from all trades)
		private int currentPerformanceState = -1;
		private List<double> recentPnL = new List<double>();
		private List<bool> recentWins = new List<bool>();
		
		// LAYER 2: Loss States (from recent losses only)
		private int currentLossState = -1;
		private List<double> recentLosses = new List<double>();  // Magnitudes
		private List<DateTime> recentLossTimes = new List<DateTime>();
		
		// Profit Factor Matrix
		private Dictionary<string, double> profitFactorMatrix;
		
		private readonly string[] performanceStateNames = { "Low Edge", "Neutral", "High Edge", "Outlier", "Drawdown" };
		private readonly string[] lossStateNames = { "Steady Loss", "Severe Accumulation", "Isolated Loss", "Loss Trap" };
		
		// User configurable
		private bool usePerformanceHMM = true;
		private bool useLossHMM = true;
		private bool useProfitFactorMatrix = true;
		private double minProfitFactorThreshold = 1.5;
		private bool visualizeStates = true;
		
		// Loss state thresholds (from HMM analysis)
		private double lossState1_MinAvgLoss = 2000;  // Severe accumulation threshold
		private double lossState3_MaxTimeGap = 10;    // Loss trap - rapid losses
		private int lossState3_MinCount = 3;          // Need 3+ recent losses for trap detection
		#endregion
		
		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Description = "OPTIMIZED version of the author's open-source ATS class Strategy104_Enhanced (Strategy 104; not the author's settings).";
				Name = "Strategy104_EnhancedOptimized";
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
				
				UsePerformanceHMM = true;
				UseLossHMM = true;
				UseProfitFactorMatrix = true;
				MinProfitFactorThreshold = 1.5;
				VisualizeStates = true;
				DisconnectDelaySeconds = 8000;
				ConnectionLossHandling = ConnectionLossHandling.Recalculate;

				// ---- Enhanced: TIME GATE + DIRECTION (size = native PF-scaled DefaultQuantity) ----
				EnableTimeFilter   = true;
				StartTime          = 3000;    // 00:30 CT
				EndTime            = 10000;   // 01:00 CT
				FlattenAtWindowEnd = true;
				Direction          = TradeDir.Both;

				PfePeriod = 14;
				PfeSmooth = 10;
				AtrPeriod = 14;
				PerformanceWindowTrades = 20;
				MinimumPerformanceTrades = 5;
				DrawdownMeanPnl = -200;
				DrawdownSharpe = -0.05;
				HighEdgeMeanPnl = 300;
				HighEdgeSharpe = 0.1;
				LowEdgeMeanPnl = 100;
				LowEdgeSharpe = 0.05;
				LowEdgeWinRate = 0.42;
				LossWindowTrades = 10;
				MinimumLossesForState = 3;
				LossAverageCount = 5;
				IsolatedLossGapHours = 50;
				HighEdgeUsCloseProfitFactor = 3.56;
				HighEdgeEuropeanProfitFactor = 1.91;
				HighEdgeUsOpenProfitFactor = 1.84;
				NeutralOvernightProfitFactor = 2.50;
				LowEdgeOvernightProfitFactor = 1.74;
				LowEdgeEuropeanProfitFactor = 1.53;
				EuropeanStartHour = 2;
				UsPremarketStartHour = 7;
				UsOpenStartHour = 9.5;
				UsAfternoonStartHour = 12;
				UsCloseStartHour = 16;
				AsianStartHour = 18;
				TopSizeProfitFactor = 3.0;
				MiddleSizeProfitFactor = 2.0;
				BaseSizeProfitFactor = 1.5;
				TopSizeMultiplier = 2.0;
				MiddleSizeMultiplier = 1.5;
				BaseSizeMultiplier = 1.0;
				BelowBaseSizeMultiplier = 0.5;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 34-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				EuropeanStartHour = 3; TopSizeMultiplier = 1; MiddleSizeMultiplier = 1; BelowBaseSizeMultiplier = 1;
				StartTime = 13000; EndTime = 50000;
			}
			else if (State == State.Configure)
			{
				InitializeProfitFactorMatrix();
			}
			else if (State == State.DataLoaded)
			{
				PFE1 = PFE(Close, PfePeriod, PfeSmooth);
				ATR1 = ATR(Close, AtrPeriod);
				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
			}
		}
		
		private void InitializeProfitFactorMatrix()
		{
			profitFactorMatrix = new Dictionary<string, double>
			{
				["2_US_Close"] = HighEdgeUsCloseProfitFactor,
				["2_European"] = HighEdgeEuropeanProfitFactor,
				["2_US_Open"] = HighEdgeUsOpenProfitFactor,
				["1_Overnight"] = NeutralOvernightProfitFactor,
				["0_Overnight"] = LowEdgeOvernightProfitFactor,
				["0_European"] = LowEdgeEuropeanProfitFactor,
			};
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
			if (BarsInProgress != 0) 
				return;
			if (CurrentBars[0] < BarsRequiredToTrade)
				return;
			
			UpdateSessionContext();
			
			// LAYER 1: Detect Performance State
			if (usePerformanceHMM)
				DetectPerformanceState();
			
			// LAYER 2: Detect Loss State
			if (useLossHMM)
				DetectLossState();
			
			// Visual feedback (performance state)
			if (visualizeStates)
			{
				if (currentPerformanceState == 2)
					BackBrushAll = System.Windows.Media.Brushes.LightGreen;
				else if (currentPerformanceState == 1)
					BackBrushAll = System.Windows.Media.Brushes.LightBlue;
				else if (currentPerformanceState == 0)
					BackBrushAll = System.Windows.Media.Brushes.LightCoral;
				else if (currentPerformanceState == 4)
					BackBrushAll = System.Windows.Media.Brushes.Orange;
			}
			
			// TIME GATE: outside the window, flatten and take no new entries (before HMM entry gates).
			if (!InSession())
			{
				if (FlattenAtWindowEnd && Position.MarketPosition != MarketPosition.Flat)
				{
					if (Position.MarketPosition == MarketPosition.Long) ExitLong();
					else                                                ExitShort();
				}
				return;
			}

			// Check State × Session combination
			string stateSessionKey = $"{currentPerformanceState}_{currentSession}";
			bool shouldTrade = false;
			double expectedPF = 0.0;
			
			if (useProfitFactorMatrix && profitFactorMatrix.ContainsKey(stateSessionKey))
			{
				expectedPF = profitFactorMatrix[stateSessionKey];
				shouldTrade = expectedPF >= minProfitFactorThreshold;
			}
			
			if (!shouldTrade)
			{
				if (Position.MarketPosition != MarketPosition.Flat)
				{
					ExitLong();
					ExitShort();
				}
				return;
			}
			
			// === LAYER 2: LOSS STATE FILTER ===
			if (useLossHMM && currentLossState != -1)
			{
				// LOSS STATE 1: Severe Accumulation
				// Large losses building on each other
				if (currentLossState == 1)
				{
					Print(string.Format("{0}: SKIP | Loss State {1} (Severe Accumulation) | Performance State {2}", 
						Time[0], currentLossState, currentPerformanceState));
					return;
				}
				
				// LOSS STATE 3: Loss Trap
				// Once in, stays in - 100% self-transition
				if (currentLossState == 3)
				{
					Print(string.Format("{0}: SKIP | Loss State {1} (Loss Trap - 100% persistence) | Performance State {2}", 
						Time[0], currentLossState, currentPerformanceState));
					return;
				}
			}
			
			// Calculate position size
			int quantity = CalculatePositionSize(expectedPF);
			
			// Trade based on PFE
			if (IsRising(PFE1) && Direction != TradeDir.Short)
			{
				if (Position.MarketPosition != MarketPosition.Long)
				{
					EnterLong(quantity, string.Format("Long_P{0}_L{1}_{2}", 
						currentPerformanceState, currentLossState, currentSession));
					
					Print(string.Format("{0}: LONG | Perf State {1} | Loss State {2} | {3} | PF {4:F2}", 
						Time[0], 
						currentPerformanceState, 
						currentLossState == -1 ? "N/A" : currentLossState.ToString(),
						currentSession, 
						expectedPF));
				}
			}
			else if (Direction != TradeDir.Long && !IsRising(PFE1))
			{
				if (Position.MarketPosition != MarketPosition.Short)
				{
					EnterShort(quantity, string.Format("Short_P{0}_L{1}_{2}", 
						currentPerformanceState, currentLossState, currentSession));
					
					Print(string.Format("{0}: SHORT | Perf State {1} | Loss State {2} | {3} | PF {4:F2}", 
						Time[0], 
						currentPerformanceState, 
						currentLossState == -1 ? "N/A" : currentLossState.ToString(),
						currentSession, 
						expectedPF));
				}
			}
		}
		
		#region Layer 1: Performance State Detection
		private void DetectPerformanceState()
		{
			if (recentPnL.Count < MinimumPerformanceTrades)
			{
				currentPerformanceState = 1;  // Default to Neutral
				return;
			}
			
			double rollingMeanPnL = recentPnL.Average();
			double rollingStdPnL = Math.Sqrt(recentPnL.Average(x => Math.Pow(x - rollingMeanPnL, 2)));
			double rollingWinRate = recentWins.Count(x => x) / (double)recentWins.Count;
			double rollingSharpe = rollingStdPnL > 0 ? rollingMeanPnL / rollingStdPnL : 0;
			
			int previousState = currentPerformanceState;
			
			// State detection heuristics
			if (rollingMeanPnL < DrawdownMeanPnl && rollingSharpe < DrawdownSharpe)
				currentPerformanceState = 4;  // Drawdown
			else if (rollingMeanPnL > HighEdgeMeanPnl && rollingSharpe > HighEdgeSharpe)
				currentPerformanceState = 2;  // High Edge
			else if (rollingMeanPnL < LowEdgeMeanPnl && rollingSharpe < LowEdgeSharpe && rollingWinRate < LowEdgeWinRate)
				currentPerformanceState = 0;  // Low Edge
			else
				currentPerformanceState = 1;  // Neutral
			
			if (previousState != currentPerformanceState && previousState != -1)
			{
				Print(string.Format("{0}: PERFORMANCE STATE CHANGE {1} → {2}",
					Time[0],
					performanceStateNames[previousState],
					performanceStateNames[currentPerformanceState]));
			}
		}
		
		private void UpdatePerformanceStats(double pnl, bool isWin)
		{
			recentPnL.Add(pnl);
			recentWins.Add(isWin);
			
			if (recentPnL.Count > PerformanceWindowTrades)
			{
				recentPnL.RemoveAt(0);
				recentWins.RemoveAt(0);
			}
		}
		#endregion
		
		#region Layer 2: Loss State Detection
		private void DetectLossState()
		{
			if (recentLosses.Count < MinimumLossesForState)
			{
				currentLossState = -1;  // Not enough loss history
				return;
			}
			
			// Calculate features from recent losses
			double avgLossMagnitude = recentLosses.Average();
			double rolling5LossAvg = recentLosses.Take(Math.Min(LossAverageCount, recentLosses.Count)).Average();
			
			// Time gaps between losses
			double avgTimeGap = 0;
			if (recentLossTimes.Count > 1)
			{
				List<double> gaps = new List<double>();
				for (int i = 1; i < recentLossTimes.Count; i++)
				{
					gaps.Add((recentLossTimes[i] - recentLossTimes[i-1]).TotalHours);
				}
				avgTimeGap = gaps.Average();
			}
			
			int previousLossState = currentLossState;
			
			// Loss state classification (based on HMM findings)
			
			// STATE 3: Loss Trap (100% self-transition)
			// Rapid losses in tight succession
			if (recentLosses.Count >= lossState3_MinCount && avgTimeGap < lossState3_MaxTimeGap)
			{
				currentLossState = 3;  // Loss Trap
			}
			// STATE 1: Severe Accumulation
			// Large losses building (avg > $2000)
			else if (rolling5LossAvg > lossState1_MinAvgLoss)
			{
				currentLossState = 1;  // Severe Accumulation
			}
			// STATE 2: Isolated Losses
			// Long gaps between losses (> 50 hours)
			else if (avgTimeGap > IsolatedLossGapHours)
			{
				currentLossState = 2;  // Isolated
			}
			// STATE 0: Steady Loss Stream
			// Regular losses at moderate intervals
			else
			{
				currentLossState = 0;  // Steady
			}
			
			if (previousLossState != currentLossState && previousLossState != -1)
			{
				Print(string.Format("{0}: LOSS STATE CHANGE {1} → {2} | Avg Loss: ${3:F0} | Time Gap: {4:F1}h",
					Time[0],
					lossStateNames[previousLossState],
					lossStateNames[currentLossState],
					avgLossMagnitude,
					avgTimeGap));
			}
		}
		
		private void UpdateLossStats(double lossMagnitude, DateTime lossTime)
		{
			recentLosses.Add(lossMagnitude);
			recentLossTimes.Add(lossTime);
			
			if (recentLosses.Count > LossWindowTrades)
			{
				recentLosses.RemoveAt(0);
				recentLossTimes.RemoveAt(0);
			}
		}
		#endregion
		
		#region Session & Position Sizing
		private void UpdateSessionContext()
		{
			DateTime currentTime = Time[0];
			double timeDecimal = currentTime.Hour + currentTime.Minute / 60.0;
			
			if (timeDecimal >= 0 && timeDecimal < EuropeanStartHour)
				currentSession = "Overnight";
			else if (timeDecimal >= EuropeanStartHour && timeDecimal < UsPremarketStartHour)
				currentSession = "European";
			else if (timeDecimal >= UsPremarketStartHour && timeDecimal < UsOpenStartHour)
				currentSession = "US_PreMarket";
			else if (timeDecimal >= UsOpenStartHour && timeDecimal < UsAfternoonStartHour)
				currentSession = "US_Open";
			else if (timeDecimal >= UsAfternoonStartHour && timeDecimal < UsCloseStartHour)
				currentSession = "US_Afternoon";
			else if (timeDecimal >= UsCloseStartHour && timeDecimal < AsianStartHour)
				currentSession = "US_Close";
			else if (timeDecimal >= AsianStartHour && timeDecimal < 24)
				currentSession = "Asian";
		}
		
		private int CalculatePositionSize(double profitFactor)
		{
			double baseQuantity = DefaultQuantity;
			double multiplier = 1.0;
			
			if (profitFactor >= TopSizeProfitFactor)
				multiplier = TopSizeMultiplier;
			else if (profitFactor >= MiddleSizeProfitFactor)
				multiplier = MiddleSizeMultiplier;
			else if (profitFactor >= BaseSizeProfitFactor)
				multiplier = BaseSizeMultiplier;
			else
				multiplier = BelowBaseSizeMultiplier;
			
			return Convert.ToInt32(baseQuantity * multiplier);
		}
		#endregion
		
		#region Order Management
		protected override void OnExecutionUpdate(Execution execution, string executionId, 
			double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
		{
			if (execution.Order != null && execution.Order.OrderState == OrderState.Filled)
			{
				if (Position.MarketPosition == MarketPosition.Flat && SystemPerformance.AllTrades.Count > 0)
				{
					Trade lastTrade = SystemPerformance.AllTrades[SystemPerformance.AllTrades.Count - 1];
					double pnl = lastTrade.ProfitCurrency;
					bool isWin = pnl > 0;
					
					// Update Layer 1 (performance state)
					UpdatePerformanceStats(pnl, isWin);
					
					// Update Layer 2 (loss state) - only on losses
					if (!isWin)
					{
						UpdateLossStats(Math.Abs(pnl), Time[0]);
					}
					
					Print(string.Format("{0}: Trade closed | P&L: ${1:F0} | Perf State: {2} | Loss State: {3}",
						Time[0], pnl, currentPerformanceState, 
						currentLossState == -1 ? "N/A" : currentLossState.ToString()));
				}
			}
		}
		#endregion
		
		#region Optimized version
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
		public int PfePeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
		public int PfeSmooth { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "AtrPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int AtrPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PerformanceWindowTrades", Order = 4, GroupName = "0. Optimized version")]
		public int PerformanceWindowTrades { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MinimumPerformanceTrades", Order = 5, GroupName = "0. Optimized version")]
		public int MinimumPerformanceTrades { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, 0)]
		[Display(Name = "DrawdownMeanPnl", Order = 6, GroupName = "0. Optimized version")]
		public int DrawdownMeanPnl { get; set; }

		[NinjaScriptProperty]
		[Range(double.MinValue, 0.0)]
		[Display(Name = "DrawdownSharpe", Order = 7, GroupName = "0. Optimized version")]
		public double DrawdownSharpe { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "HighEdgeMeanPnl", Order = 8, GroupName = "0. Optimized version")]
		public int HighEdgeMeanPnl { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "HighEdgeSharpe", Order = 9, GroupName = "0. Optimized version")]
		public double HighEdgeSharpe { get; set; }

		[NinjaScriptProperty]
		[Range(int.MinValue, int.MaxValue)]
		[Display(Name = "LowEdgeMeanPnl", Order = 10, GroupName = "0. Optimized version")]
		public int LowEdgeMeanPnl { get; set; }

		[NinjaScriptProperty]
		[Range(double.MinValue, double.MaxValue)]
		[Display(Name = "LowEdgeSharpe", Order = 11, GroupName = "0. Optimized version")]
		public double LowEdgeSharpe { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 1.0)]
		[Display(Name = "LowEdgeWinRate", Order = 12, GroupName = "0. Optimized version")]
		public double LowEdgeWinRate { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LossWindowTrades", Order = 13, GroupName = "0. Optimized version")]
		public int LossWindowTrades { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MinimumLossesForState", Order = 14, GroupName = "0. Optimized version")]
		public int MinimumLossesForState { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LossAverageCount", Order = 15, GroupName = "0. Optimized version")]
		public int LossAverageCount { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "IsolatedLossGapHours", Order = 16, GroupName = "0. Optimized version")]
		public int IsolatedLossGapHours { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "HighEdgeUsCloseProfitFactor", Order = 17, GroupName = "0. Optimized version")]
		public double HighEdgeUsCloseProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "HighEdgeEuropeanProfitFactor", Order = 18, GroupName = "0. Optimized version")]
		public double HighEdgeEuropeanProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "HighEdgeUsOpenProfitFactor", Order = 19, GroupName = "0. Optimized version")]
		public double HighEdgeUsOpenProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "NeutralOvernightProfitFactor", Order = 20, GroupName = "0. Optimized version")]
		public double NeutralOvernightProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "LowEdgeOvernightProfitFactor", Order = 21, GroupName = "0. Optimized version")]
		public double LowEdgeOvernightProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "LowEdgeEuropeanProfitFactor", Order = 22, GroupName = "0. Optimized version")]
		public double LowEdgeEuropeanProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0, 24)]
		[Display(Name = "EuropeanStartHour", Order = 23, GroupName = "0. Optimized version")]
		public int EuropeanStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 24)]
		[Display(Name = "UsPremarketStartHour", Order = 24, GroupName = "0. Optimized version")]
		public int UsPremarketStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, 24.0)]
		[Display(Name = "UsOpenStartHour", Order = 25, GroupName = "0. Optimized version")]
		public double UsOpenStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 24)]
		[Display(Name = "UsAfternoonStartHour", Order = 26, GroupName = "0. Optimized version")]
		public int UsAfternoonStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 24)]
		[Display(Name = "UsCloseStartHour", Order = 27, GroupName = "0. Optimized version")]
		public int UsCloseStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 24)]
		[Display(Name = "AsianStartHour", Order = 28, GroupName = "0. Optimized version")]
		public int AsianStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "TopSizeProfitFactor", Order = 29, GroupName = "0. Optimized version")]
		public double TopSizeProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "MiddleSizeProfitFactor", Order = 30, GroupName = "0. Optimized version")]
		public double MiddleSizeProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "BaseSizeProfitFactor", Order = 31, GroupName = "0. Optimized version")]
		public double BaseSizeProfitFactor { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "TopSizeMultiplier", Order = 32, GroupName = "0. Optimized version")]
		public double TopSizeMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "MiddleSizeMultiplier", Order = 33, GroupName = "0. Optimized version")]
		public double MiddleSizeMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "BaseSizeMultiplier", Order = 34, GroupName = "0. Optimized version")]
		public double BaseSizeMultiplier { get; set; }

		[NinjaScriptProperty]
		[Range(0.0, double.MaxValue)]
		[Display(Name = "BelowBaseSizeMultiplier", Order = 35, GroupName = "0. Optimized version")]
		public double BelowBaseSizeMultiplier { get; set; }

		#endregion

		#region Properties
		[NinjaScriptProperty]
		[Display(Name = "Enable Time Filter", Order = 1, GroupName = "0. Enhanced")]
		public bool EnableTimeFilter { get; set; }

		[NinjaScriptProperty][Range(0, 235959)]
		[Display(Name = "Start Time (HHMMSS, CT)", Order = 2, GroupName = "0. Enhanced")]
		public int StartTime { get; set; }

		[NinjaScriptProperty][Range(0, 235959)]
		[Display(Name = "End Time (HHMMSS, CT)", Order = 3, GroupName = "0. Enhanced")]
		public int EndTime { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Flatten At Window End", Order = 4, GroupName = "0. Enhanced")]
		public bool FlattenAtWindowEnd { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Direction (Long/Short/Both)", Order = 5, GroupName = "0. Enhanced")]
		public TradeDir Direction { get; set; }

		[NinjaScriptProperty]
		[Display(Name="Use Performance HMM", Order=1, GroupName="HMM Layers")]
		public bool UsePerformanceHMM
		{ get { return usePerformanceHMM; } set { usePerformanceHMM = value; } }
		
		[NinjaScriptProperty]
		[Display(Name="Use Loss HMM", Order=2, GroupName="HMM Layers")]
		public bool UseLossHMM
		{ get { return useLossHMM; } set { useLossHMM = value; } }
		
		[NinjaScriptProperty]
		[Display(Name="Use Profit Factor Matrix", Order=3, GroupName="HMM Layers")]
		public bool UseProfitFactorMatrix
		{ get { return useProfitFactorMatrix; } set { useProfitFactorMatrix = value; } }
		
		[NinjaScriptProperty]
		[Range(1.0, 5.0)]
		[Display(Name="Min Profit Factor Threshold", Order=4, GroupName="HMM Layers")]
		public double MinProfitFactorThreshold
		{ get { return minProfitFactorThreshold; } set { minProfitFactorThreshold = value; } }
		
		[NinjaScriptProperty]
		[Display(Name="Visualize States", Order=5, GroupName="Display")]
		public bool VisualizeStates
		{ get { return visualizeStates; } set { visualizeStates = value; } }
		#endregion
	}
}
