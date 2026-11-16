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

// ================================================================================================
// ENHANCED build of Strategy104  (roster: "(account)", Core)
//
// Base logic UNCHANGED — dual-layer HMM (performance-state x session profit-factor matrix + loss-state
// filter) gating a PFE(14,10) rising->long / not-rising->short signal, with PF-scaled dynamic sizing.
// All HMM/session state runs every bar; only the ENTRY is window-gated. Added: 1) TIME GATE (our gate;
// base had no clock filter) 2) DIRECTION enum (base had none). SIZE stays native (PF-scaled off
// DefaultQuantity). Diagnostic Print()s kept. (Base class comment mislabels it "Strategy 106"; the
// class/Name are 104 — that is the Strategy 104 account.)
//
//   >>> POINT WINDOW: roster window was a degenerate 00:45-00:45; bracketed to 00:30-01:00 CT so the
//       gate has width and reliably includes the Strategy 104 33-min bar-close cluster near 00:45.
//
//   ROSTER STATS : n=278, winN=26, window PF 2.50, PF-2d 2.50, window net +$9,300.
//   WINDOW       : 00:30-01:00 CT (native Central clock; bracketed point window).
//   INSTRUMENT   : NQ            DATA SERIES: 33-Minute
//   TIMEZONE     : CENTRAL; requires NT8 timezone = US Central.
// ================================================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
	/// <summary>
	/// Strategy 106: Dual-Layer HMM
	/// Layer 1: Performance States (High Edge, Neutral, Low Edge, Drawdown)
	/// Layer 2: Loss States (Steady, Severe Accumulation, Isolated, Trap)
	/// </summary>
	public class Strategy104_Enhanced : Strategy
	{
		public enum TradeDir { Long, Short, Both }

		#region Variables
		private PFE PFE1;
		private ATR ATR1;
		
		private string currentSession = "";
		
		// LAYER 1: Performance States (from all trades)
		private int currentPerformanceState = -1;
		private List<double> recentPnL = new List<double>();
		private List<bool> recentWins = new List<bool>();
		private const int ROLLING_WINDOW = 20;
		
		// LAYER 2: Loss States (from recent losses only)
		private int currentLossState = -1;
		private List<double> recentLosses = new List<double>();  // Magnitudes
		private List<DateTime> recentLossTimes = new List<DateTime>();
		private const int LOSS_WINDOW = 10;  // Last 10 losses
		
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
				Description = "Strategy 104 — Q3/Q4 forward-test Enhanced build";
				Name = "Strategy104_Enhanced";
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
			}
			else if (State == State.Configure)
			{
				InitializeProfitFactorMatrix();
			}
			else if (State == State.DataLoaded)
			{
				PFE1 = PFE(Close, 14, 10);
				ATR1 = ATR(Close, 14);
				if (Instrument != null && Instrument.MasterInstrument.Name != "NQ")
					Print($"[{Name}] WARNING: intended instrument is NQ but applied to {Instrument.MasterInstrument.Name}.");
			}
		}
		
		private void InitializeProfitFactorMatrix()
		{
			profitFactorMatrix = new Dictionary<string, double>
			{
				["2_US_Close"] = 3.56,
				["2_European"] = 1.91,
				["2_US_Open"] = 1.84,
				["1_Overnight"] = 2.50,
				["0_Overnight"] = 1.74,
				["0_European"] = 1.53,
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
			if (recentPnL.Count < 5)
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
			if (rollingMeanPnL < -200 && rollingSharpe < -0.05)
				currentPerformanceState = 4;  // Drawdown
			else if (rollingMeanPnL > 300 && rollingSharpe > 0.1)
				currentPerformanceState = 2;  // High Edge
			else if (rollingMeanPnL < 100 && rollingSharpe < 0.05 && rollingWinRate < 0.42)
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
			
			if (recentPnL.Count > ROLLING_WINDOW)
			{
				recentPnL.RemoveAt(0);
				recentWins.RemoveAt(0);
			}
		}
		#endregion
		
		#region Layer 2: Loss State Detection
		private void DetectLossState()
		{
			if (recentLosses.Count < 3)
			{
				currentLossState = -1;  // Not enough loss history
				return;
			}
			
			// Calculate features from recent losses
			double avgLossMagnitude = recentLosses.Average();
			double rolling5LossAvg = recentLosses.Take(Math.Min(5, recentLosses.Count)).Average();
			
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
			else if (avgTimeGap > 50)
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
			
			if (recentLosses.Count > LOSS_WINDOW)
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
			
			if (timeDecimal >= 0 && timeDecimal < 2)
				currentSession = "Overnight";
			else if (timeDecimal >= 2 && timeDecimal < 7)
				currentSession = "European";
			else if (timeDecimal >= 7 && timeDecimal < 9.5)
				currentSession = "US_PreMarket";
			else if (timeDecimal >= 9.5 && timeDecimal < 12)
				currentSession = "US_Open";
			else if (timeDecimal >= 12 && timeDecimal < 16)
				currentSession = "US_Afternoon";
			else if (timeDecimal >= 16 && timeDecimal < 18)
				currentSession = "US_Close";
			else if (timeDecimal >= 18 && timeDecimal < 24)
				currentSession = "Asian";
		}
		
		private int CalculatePositionSize(double profitFactor)
		{
			double baseQuantity = DefaultQuantity;
			double multiplier = 1.0;
			
			if (profitFactor >= 3.0)
				multiplier = 2.0;
			else if (profitFactor >= 2.0)
				multiplier = 1.5;
			else if (profitFactor >= 1.5)
				multiplier = 1.0;
			else
				multiplier = 0.5;
			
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
