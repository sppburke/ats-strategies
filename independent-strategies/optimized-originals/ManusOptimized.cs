// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 22-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 22-minute bars, and set InitialStopTicks = 8, VwapMaxDistancePoints = 5, MaxDailyLoss = 500, MaxDailyProfit = 500.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Manus (Strategy 101; not the author's settings).
// Reference: boxsrc/Strategies/ATS/AI_Created_Strategies_Grok_Manus_OpenAI3/Manus.cs
// Download: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/Manus.cs
// EntryStartHour replaces 9 (entry window start hour).
// EntryStartMinute replaces 30 (entry window start minute).
// EntryStartSecond replaces 0 (entry window start second).
// SessionEndHour replaces 15 (entry cutoff and exit hour).
// SessionEndMinute replaces 0 (entry cutoff and exit minute).
// SessionEndSecond replaces 0 (entry cutoff and exit second).
// InitialStopTicks replaces 40 (configured stop before the price-based stop).
// MaxHoldingMinutes replaces 50 (elapsed minutes from entry submission to the timed exit).
// MaxConsecutiveLosses replaces 3 (loss streak that suspends the bar logic).
// MinEntrySpacingMinutes replaces 10 (minimum minutes between entry submissions).
// RsiSmoothing replaces 1 (RSI smoothing argument).
// RsiLowerThreshold replaces 30 (lower RSI boundary for both entry setups).
// RsiUpperThreshold replaces 70 (upper RSI boundary for both entry setups).
// MinAtrPoints replaces 0 (exclusive lower bound on ATR).
// MacdDiffThreshold replaces 0 (MACD difference threshold for the trend entries).
// VolumeLookbackBars replaces 1 (volume comparison lookback).
// MomentumLookbackBars replaces 1 (closing-price momentum comparison lookback).
// EmaSlopeLookbackBars replaces 1 (slow EMA slope comparison lookback).
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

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
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class ManusOptimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }
        private static class Draw
        {
            internal static void Diamond(params object[] a) { }
            internal static void Line(params object[] a) { }
            internal static void TriangleDown(params object[] a) { }
        }

        #region Variables
        
        // Strategy parameters
        private int bollingerPeriod = 20;
        private double bollingerStdDev = 2.0;
        private int emaPeriod1 = 8;
        private int emaPeriod2 = 21;
        private int emaPeriod3 = 55;
        private int rsiPeriod = 14;
        private int atrPeriod = 14;
        private int macdFast = 12;
        private int macdSlow = 26;
        private int macdSignal = 9;
        private int vwapMaxDistancePoints = 20;
        
        // Risk management variables
        private double initialRisk = 1.5;      // ATR multiplier for stop loss
        private double target1Multiplier = 1.0; // ATR multiplier for first target
        private double target2Multiplier = 2.0; // ATR multiplier for second target
        private int maxTradesPerDay = 5;
        private double maxDailyLoss = 1000;    // For $50K account
        private double maxDailyProfit = 1125;  // 75% of recommended best day for $50K account
        private bool useTrailingStop = true;
        private double trailTriggerMultiplier = 1.0; // ATR multiplier to trigger trailing stop
        private double trailStopMultiplier = 0.75;   // ATR multiplier for trailing stop distance
        
        // Trade management variables
        private bool inPosition = false;
        private bool longPosition = false;
        private double entryPrice = 0;
        private double stopLossPrice = 0;
        private double target1Price = 0;
        private double target2Price = 0;
        private int tradeCount = 0;
        private double dailyPnL = 0;
        private DateTime lastTradeTime = DateTime.MinValue;
        private int consecutiveLosses = 0;
        private double tickSize = 0.25;
        private double tickValue = 0.50;       // $0.50 per tick for MNQ
        private bool target1Hit = false;
        private bool stopMovedToBreakeven = false;
        
        // Strategy state variables
        private DateTime currentTradeDate = DateTime.MinValue;
        private List<double> dailyPnLList = new List<double>();
        private List<double> tradeResults = new List<double>();
        
        // Indicators
        private EMA ema1;
        private EMA ema2;
        private EMA ema3;
        private RSI rsi;
        private ATR atr;
        private MACD macd;
        private VWAPx vwap;
        
        // Custom Bollinger Bands variables
        private double upperBand;
        private double lowerBand;
        private double middleBand;
        private SMA sma;
        private StdDev stdDev;
        
        #endregion
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"OPTIMIZED version of the author's open-source ATS class Manus (Strategy 101; not the author's settings). Manus - Adaptive Volatility Strategy for TopStep Trader Evaluation";
                Name = "ManusOptimized";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 600; // Exit 10 minutes before session close
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 60;
                
                // Strategy parameters
                BollingerPeriod = 20;
                BollingerStdDev = 2.0;
                EmaPeriod1 = 8;
                EmaPeriod2 = 21;
                EmaPeriod3 = 55;
                RsiPeriod = 14;
                AtrPeriod = 14;
                MacdFast = 12;
                MacdSlow = 26;
                MacdSignal = 9;
                VwapMaxDistancePoints = 20;
                
                // Risk parameters
                InitialRisk = 1.5;
                Target1Multiplier = 1.0;
                Target2Multiplier = 2.0;
                MaxTradesPerDay = 5;
                MaxDailyLoss = 1000;
                MaxDailyProfit = 1125;
                UseTrailingStop = true;
                TrailTriggerMultiplier = 1.0;
                TrailStopMultiplier = 0.75;
                
                // Optimized settings
                EntryStartHour = 9;
                EntryStartMinute = 30;
                EntryStartSecond = 0;
                SessionEndHour = 15;
                SessionEndMinute = 0;
                SessionEndSecond = 0;
                InitialStopTicks = 40;
                MaxHoldingMinutes = 50;
                MaxConsecutiveLosses = 3;
                MinEntrySpacingMinutes = 10;
                RsiSmoothing = 1;
                RsiLowerThreshold = 30;
                RsiUpperThreshold = 70;
                MinAtrPoints = 0;
                MacdDiffThreshold = 0;
                VolumeLookbackBars = 1;
                MomentumLookbackBars = 1;
                EmaSlopeLookbackBars = 1;

                // Default quantity
                DefaultQuantity = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 22-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                EntryStartHour = 11; SessionEndHour = 16; MaxConsecutiveLosses = 100000; RsiLowerThreshold = 50; InitialRisk = 2.25;
                Target1Multiplier = 1.875; UseTrailingStop = false;
            }
            else if (State == State.Configure)
            {
                // Add indicators
                // Using custom Bollinger Bands implementation to avoid type conversion issues
                sma = SMA(BollingerPeriod);
                stdDev = StdDev(BollingerPeriod);
                
                ema1 = EMA(EmaPeriod1);
                ema2 = EMA(EmaPeriod2);
                ema3 = EMA(EmaPeriod3);
                rsi = RSI(RsiPeriod, RsiSmoothing);
                atr = ATR(AtrPeriod);
                macd = MACD(MacdFast, MacdSlow, MacdSignal);
                vwap = VWAPx();
                vwap.NumDeviations = 0;
                
                // Add indicators to chart
                AddChartIndicator(sma);
                AddChartIndicator(ema1);
                AddChartIndicator(ema2);
                AddChartIndicator(ema3);
                AddChartIndicator(rsi);
                AddChartIndicator(atr);
                AddChartIndicator(macd);
                AddChartIndicator(vwap);
                
                // Set up session times for TopStep trading hours
                // Trading hours: 9:30 AM - 3:10 PM CT (10:30 AM - 4:10 PM ET)
                SetStopLoss(CalculationMode.Ticks, InitialStopTicks);  // Default stop loss, will be adjusted dynamically
            }
            else if (State == State.Realtime)
            {
                // Reset daily tracking variables when transitioning to real-time
                inPosition = false;
                entryPrice = 0;
                stopLossPrice = 0;
                target1Price = 0;
                target2Price = 0;
                tradeCount = 0;
                dailyPnL = 0;
                consecutiveLosses = 0;
                currentTradeDate = DateTime.MinValue;
                target1Hit = false;
                stopMovedToBreakeven = false;
            }
        }

        protected override void OnBarUpdate()
        {
            // Wait for enough bars to calculate all indicators
            if (CurrentBar < BarsRequiredToTrade)
                return;
                
            // Calculate Bollinger Bands manually
            middleBand = sma[0];
            upperBand = middleBand + (stdDev[0] * BollingerStdDev);
            lowerBand = middleBand - (stdDev[0] * BollingerStdDev);
                
            // Check if we're in a new trading day
            DateTime currentDate = Time[0].Date;
            if (currentDate != currentTradeDate)
            {
                // Reset daily tracking variables
                tradeCount = 0;
                dailyPnL = 0;
                currentTradeDate = currentDate;
                
                // Log new trading day
                Print(string.Format("{0}: New trading day started", Time[0]));
            }
            
            // Check trading hours (9:30 AM - 3:00 PM CT)
            DateTime currentTime = Time[0];
            bool withinTradingHours = IsWithinTradingHours(currentTime);
            
            // Exit all positions 10 minutes before session close
            if (inPosition && IsNearSessionClose(currentTime))
            {
                ExitPosition("End of session exit");
                return;
            }
            
            // Don't enter new positions if outside trading hours or near session close
            if (!withinTradingHours || IsNearSessionClose(currentTime))
                return;
                
            // Don't enter new positions if we've reached the maximum trades per day
            if (tradeCount >= MaxTradesPerDay)
                return;
                
            // Don't enter new positions if we've hit daily loss or profit limits
            if (dailyPnL <= -MaxDailyLoss || dailyPnL >= MaxDailyProfit)
                return;
                
            // Don't enter new positions if we've had too many consecutive losses
            if (consecutiveLosses >= MaxConsecutiveLosses)
                return;
                
            // Check for exit conditions if in a position
            if (inPosition)
            {
                CheckExitConditions();
            }
            // Check for entry conditions if not in a position
            else
            {
                CheckEntryConditions();
            }
            
            // Draw Bollinger Bands on chart
            Draw.Line(this, "UpperBand" + CurrentBar, false, 1, upperBand, 0, upperBand, Brushes.DodgerBlue, DashStyleHelper.Dash, 1);
            Draw.Line(this, "MiddleBand" + CurrentBar, false, 1, middleBand, 0, middleBand, Brushes.DodgerBlue, DashStyleHelper.Solid, 1);
            Draw.Line(this, "LowerBand" + CurrentBar, false, 1, lowerBand, 0, lowerBand, Brushes.DodgerBlue, DashStyleHelper.Dash, 1);
        }
        
        private void CheckEntryConditions()
        {
            // Mean Reversion Setup
            bool meanReversionLong = 
                Close[0] <= lowerBand &&
                rsi[0] < RsiLowerThreshold &&
                Math.Abs(Close[0] - vwap[0]) < VwapMaxDistancePoints &&
                !double.IsNaN(atr[0]) &&
                atr[0] > MinAtrPoints &&
                Volume[0] > Volume[VolumeLookbackBars]; // Volume confirmation
                
            bool meanReversionShort = 
                Close[0] >= upperBand &&
                rsi[0] > RsiUpperThreshold &&
                Math.Abs(Close[0] - vwap[0]) < VwapMaxDistancePoints &&
                !double.IsNaN(atr[0]) &&
                atr[0] > MinAtrPoints &&
                Volume[0] > Volume[VolumeLookbackBars]; // Volume confirmation
                
            // Trend Following Setup
            bool trendFollowingLong = 
                ema1[0] > ema2[0] &&
                Close[0] > vwap[0] &&
                rsi[0] >= RsiLowerThreshold && rsi[0] <= RsiUpperThreshold &&
                Close[0] >= ema2[0] &&
                macd.Diff[0] > MacdDiffThreshold &&
                !double.IsNaN(atr[0]) &&
                atr[0] > MinAtrPoints &&
                Close[0] > Close[MomentumLookbackBars] && // Momentum confirmation
                Volume[0] > Volume[VolumeLookbackBars]; // Volume confirmation
                
            bool trendFollowingShort = 
                ema1[0] < ema2[0] &&
                Close[0] < vwap[0] &&
                rsi[0] >= RsiLowerThreshold && rsi[0] <= RsiUpperThreshold &&
                Close[0] <= ema2[0] &&
                macd.Diff[0] < MacdDiffThreshold &&
                !double.IsNaN(atr[0]) &&
                atr[0] > MinAtrPoints &&
                Close[0] < Close[MomentumLookbackBars] && // Momentum confirmation
                Volume[0] > Volume[VolumeLookbackBars]; // Volume confirmation
                
            // Check for minimum time between trades (10 minutes)
            bool timeElapsed = (Time[0] - lastTradeTime).TotalMinutes >= MinEntrySpacingMinutes || lastTradeTime == DateTime.MinValue;
            
            // Check for higher timeframe trend alignment (using EMA3 direction)
            bool higherTimeframeBullish = ema3[0] > ema3[EmaSlopeLookbackBars];
            bool higherTimeframeBearish = ema3[0] < ema3[EmaSlopeLookbackBars];
            
            // Enter long position
            if ((meanReversionLong || (trendFollowingLong && higherTimeframeBullish)) && timeElapsed)
            {
                EnterLong(DefaultQuantity, "Long Entry");
                inPosition = true;
                longPosition = true;
                entryPrice = Close[0];
                
                // Set stop loss and targets based on ATR
                double atrValue = atr[0];
                stopLossPrice = entryPrice - (atrValue * InitialRisk);
                target1Price = entryPrice + (atrValue * Target1Multiplier);
                target2Price = entryPrice + (atrValue * Target2Multiplier);
                
                // Set stop loss and targets
                SetStopLoss(CalculationMode.Price, stopLossPrice);
                SetProfitTarget(CalculationMode.Price, target1Price);
                
                // Reset trade management flags
                target1Hit = false;
                stopMovedToBreakeven = false;
                
                // Update trade tracking
                tradeCount++;
                lastTradeTime = Time[0];
                
                // Log entry
                Print(string.Format("{0}: Long Entry at {1}, Stop: {2}, Target1: {3}, Target2: {4}, Setup: {5}", 
                    Time[0], entryPrice, stopLossPrice, target1Price, target2Price, 
                    meanReversionLong ? "Mean Reversion" : "Trend Following"));
                
                // Draw entry markers on chart
                Draw.Diamond(this, "Entry" + CurrentBar, false, 0, entryPrice, Brushes.Green);
                Draw.Line(this, "StopLine" + CurrentBar, false, 0, stopLossPrice, 5, stopLossPrice, Brushes.Red, DashStyleHelper.Solid, 2);
                Draw.Line(this, "Target1Line" + CurrentBar, false, 0, target1Price, 5, target1Price, Brushes.Green, DashStyleHelper.Dash, 1);
                Draw.Line(this, "Target2Line" + CurrentBar, false, 0, target2Price, 5, target2Price, Brushes.Green, DashStyleHelper.Dash, 1);
            }
            // Enter short position
            else if ((meanReversionShort || (trendFollowingShort && higherTimeframeBearish)) && timeElapsed)
            {
                EnterShort(DefaultQuantity, "Short Entry");
                inPosition = true;
                longPosition = false;
                entryPrice = Close[0];
                
                // Set stop loss and targets based on ATR
                double atrValue = atr[0];
                stopLossPrice = entryPrice + (atrValue * InitialRisk);
                target1Price = entryPrice - (atrValue * Target1Multiplier);
                target2Price = entryPrice - (atrValue * Target2Multiplier);
                
                // Set stop loss and targets
                SetStopLoss(CalculationMode.Price, stopLossPrice);
                SetProfitTarget(CalculationMode.Price, target1Price);
                
                // Reset trade management flags
                target1Hit = false;
                stopMovedToBreakeven = false;
                
                // Update trade tracking
                tradeCount++;
                lastTradeTime = Time[0];
                
                // Log entry
                Print(string.Format("{0}: Short Entry at {1}, Stop: {2}, Target1: {3}, Target2: {4}, Setup: {5}", 
                    Time[0], entryPrice, stopLossPrice, target1Price, target2Price, 
                    meanReversionShort ? "Mean Reversion" : "Trend Following"));
                
                // Draw entry markers on chart
                Draw.Diamond(this, "Entry" + CurrentBar, false, 0, entryPrice, Brushes.Red);
                Draw.Line(this, "StopLine" + CurrentBar, false, 0, stopLossPrice, 5, stopLossPrice, Brushes.Red, DashStyleHelper.Solid, 2);
                Draw.Line(this, "Target1Line" + CurrentBar, false, 0, target1Price, 5, target1Price, Brushes.Green, DashStyleHelper.Dash, 1);
                Draw.Line(this, "Target2Line" + CurrentBar, false, 0, target2Price, 5, target2Price, Brushes.Green, DashStyleHelper.Dash, 1);
            }
        }
        
        private void CheckExitConditions()
        {
            // Time-based exit (50 minutes)
            bool timeExit = (Time[0] - lastTradeTime).TotalMinutes >= MaxHoldingMinutes;
            
            // Exit if time limit reached
            if (timeExit)
            {
                ExitPosition("Time exit");
                return;
            }
            
            // Check for target 1 hit
            if (!target1Hit)
            {
                if ((longPosition && High[0] >= target1Price) || (!longPosition && Low[0] <= target1Price))
                {
                    target1Hit = true;
                    
                    // For partial exits, we would handle scaling out here
                    // Since NT8 strategy doesn't easily support partial exits in backtest,
                    // we'll just note that target 1 was hit and adjust our trailing stop
                    
                    Print(string.Format("{0}: Target 1 hit at {1}", Time[0], target1Price));
                }
            }
            
            // Check for trailing stop conditions
            if (UseTrailingStop)
            {
                if (longPosition)
                {
                    // Move stop to breakeven after TrailTriggerMultiplier × ATR in profit
                    if (!stopMovedToBreakeven && Close[0] >= entryPrice + (atr[0] * TrailTriggerMultiplier))
                    {
                        stopLossPrice = entryPrice;
                        SetStopLoss(CalculationMode.Price, stopLossPrice);
                        stopMovedToBreakeven = true;
                        
                        Print(string.Format("{0}: Moving stop to breakeven at {1}", Time[0], stopLossPrice));
                        Draw.Line(this, "BEStopLine" + CurrentBar, false, 0, stopLossPrice, 5, stopLossPrice, Brushes.Orange, DashStyleHelper.Solid, 2);
                    }
                    
                    // Trail stop behind price action after target 1 hit
                    if (target1Hit)
                    {
                        double newStop = Math.Max(stopLossPrice, Close[0] - (atr[0] * TrailStopMultiplier));
                        if (newStop > stopLossPrice)
                        {
                            stopLossPrice = newStop;
                            SetStopLoss(CalculationMode.Price, stopLossPrice);
                            
                            Print(string.Format("{0}: Trailing stop to {1}", Time[0], stopLossPrice));
                            Draw.Line(this, "TrailStopLine" + CurrentBar, false, 0, stopLossPrice, 5, stopLossPrice, Brushes.Purple, DashStyleHelper.Solid, 2);
                        }
                    }
                }
                else // Short position
                {
                    // Move stop to breakeven after TrailTriggerMultiplier × ATR in profit
                    if (!stopMovedToBreakeven && Close[0] <= entryPrice - (atr[0] * TrailTriggerMultiplier))
                    {
                        stopLossPrice = entryPrice;
                        SetStopLoss(CalculationMode.Price, stopLossPrice);
                        stopMovedToBreakeven = true;
                        
                        Print(string.Format("{0}: Moving stop to breakeven at {1}", Time[0], stopLossPrice));
                        Draw.Line(this, "BEStopLine" + CurrentBar, false, 0, stopLossPrice, 5, stopLossPrice, Brushes.Orange, DashStyleHelper.Solid, 2);
                    }
                    
                    // Trail stop behind price action after target 1 hit
                    if (target1Hit)
                    {
                        double newStop = Math.Min(stopLossPrice, Close[0] + (atr[0] * TrailStopMultiplier));
                        if (newStop < stopLossPrice)
                        {
                            stopLossPrice = newStop;
                            SetStopLoss(CalculationMode.Price, stopLossPrice);
                            
                            Print(string.Format("{0}: Trailing stop to {1}", Time[0], stopLossPrice));
                            Draw.Line(this, "TrailStopLine" + CurrentBar, false, 0, stopLossPrice, 5, stopLossPrice, Brushes.Purple, DashStyleHelper.Solid, 2);
                        }
                    }
                }
            }
            
            // Check for target 2 hit (for full exit)
            if ((longPosition && High[0] >= target2Price) || (!longPosition && Low[0] <= target2Price))
            {
                ExitPosition("Target 2 hit");
            }
        }
        
        private void ExitPosition(string reason)
        {
            if (longPosition)
            {
                ExitLong(reason);
            }
            else
            {
                ExitShort(reason);
            }
            
            // Calculate P&L
            double pnl = 0;
            if (longPosition)
            {
                pnl = (Close[0] - entryPrice) * DefaultQuantity * (1 / tickSize) * tickValue;
            }
            else
            {
                pnl = (entryPrice - Close[0]) * DefaultQuantity * (1 / tickSize) * tickValue;
            }
            
            // Update daily P&L
            dailyPnL += pnl;
            tradeResults.Add(pnl);
            
            // Update consecutive losses
            if (pnl < 0)
            {
                consecutiveLosses++;
            }
            else
            {
                consecutiveLosses = 0;
            }
            
            // Log exit
            Print(string.Format("{0}: {1} Exit at {2}, P&L: ${3:F2}, Daily P&L: ${4:F2}", 
                Time[0], reason, Close[0], pnl, dailyPnL));
            
            // Draw exit marker on chart
            Brush exitColor = pnl >= 0 ? Brushes.Green : Brushes.Red;
            Draw.TriangleDown(this, "Exit" + CurrentBar, false, 0, Close[0], exitColor);
            
            // Reset position flags
            inPosition = false;
            target1Hit = false;
            stopMovedToBreakeven = false;
        }
        
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            // Handle executions
            if (execution.Order.OrderState == OrderState.Filled || execution.Order.OrderState == OrderState.PartFilled)
            {
                // Log execution details
                Print(string.Format("{0}: Order {1} {2} at {3}, Quantity: {4}", 
                    time, execution.Order.Name, execution.Order.OrderState, price, quantity));
            }
        }
        
        private bool IsWithinTradingHours(DateTime time)
        {
            // Check if time is between 9:30 AM and 3:00 PM CT
            TimeSpan timeOfDay = time.TimeOfDay;
            TimeSpan startTime = new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond); // 9:30 AM CT
            TimeSpan endTime = new TimeSpan(SessionEndHour, SessionEndMinute, SessionEndSecond);   // 3:00 PM CT
            
            return timeOfDay >= startTime && timeOfDay <= endTime;
        }
        
        private bool IsNearSessionClose(DateTime time)
        {
            // Check if time is after 3:00 PM CT (10 minutes before 3:10 PM close)
            TimeSpan timeOfDay = time.TimeOfDay;
            TimeSpan endTime = new TimeSpan(SessionEndHour, SessionEndMinute, SessionEndSecond);   // 3:00 PM CT
            
            return timeOfDay >= endTime;
        }
        
        #region Properties

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EntryStartHour", Order = 1, GroupName = "0. Optimized version")]
        public int EntryStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntryStartMinute", Order = 2, GroupName = "0. Optimized version")]
        public int EntryStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntryStartSecond", Order = 3, GroupName = "0. Optimized version")]
        public int EntryStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionEndHour", Order = 4, GroupName = "0. Optimized version")]
        public int SessionEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionEndMinute", Order = 5, GroupName = "0. Optimized version")]
        public int SessionEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionEndSecond", Order = 6, GroupName = "0. Optimized version")]
        public int SessionEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "InitialStopTicks", Order = 7, GroupName = "0. Optimized version")]
        public int InitialStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxHoldingMinutes", Order = 8, GroupName = "0. Optimized version")]
        public int MaxHoldingMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxConsecutiveLosses", Order = 9, GroupName = "0. Optimized version")]
        public int MaxConsecutiveLosses { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MinEntrySpacingMinutes", Order = 10, GroupName = "0. Optimized version")]
        public int MinEntrySpacingMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RsiSmoothing", Order = 11, GroupName = "0. Optimized version")]
        public int RsiSmoothing { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "RsiLowerThreshold", Order = 12, GroupName = "0. Optimized version")]
        public int RsiLowerThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "RsiUpperThreshold", Order = 13, GroupName = "0. Optimized version")]
        public int RsiUpperThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MinAtrPoints", Order = 14, GroupName = "0. Optimized version")]
        public int MinAtrPoints { get; set; }

        [NinjaScriptProperty]
        [Range(int.MinValue, int.MaxValue)]
        [Display(Name = "MacdDiffThreshold", Order = 15, GroupName = "0. Optimized version")]
        public int MacdDiffThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, 60)]
        [Display(Name = "VolumeLookbackBars", Order = 16, GroupName = "0. Optimized version")]
        public int VolumeLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, 60)]
        [Display(Name = "MomentumLookbackBars", Order = 17, GroupName = "0. Optimized version")]
        public int MomentumLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, 60)]
        [Display(Name = "EmaSlopeLookbackBars", Order = 18, GroupName = "0. Optimized version")]
        public int EmaSlopeLookbackBars { get; set; }
        
        [NinjaScriptProperty]
        [Range(10, 50)]
        [Display(Name = "Bollinger Period", Description = "Period for Bollinger Bands", Order = 1, GroupName = "Strategy Parameters")]
        public int BollingerPeriod
        {
            get { return bollingerPeriod; }
            set { bollingerPeriod = value; }
        }
        
        [NinjaScriptProperty]
        [Range(1.0, 3.0)]
        [Display(Name = "Bollinger StdDev", Description = "Standard deviation for Bollinger Bands", Order = 2, GroupName = "Strategy Parameters")]
        public double BollingerStdDev
        {
            get { return bollingerStdDev; }
            set { bollingerStdDev = value; }
        }
        
        [NinjaScriptProperty]
        [Range(5, 20)]
        [Display(Name = "EMA Period 1", Description = "Period for first EMA", Order = 3, GroupName = "Strategy Parameters")]
        public int EmaPeriod1
        {
            get { return emaPeriod1; }
            set { emaPeriod1 = value; }
        }
        
        [NinjaScriptProperty]
        [Range(15, 30)]
        [Display(Name = "EMA Period 2", Description = "Period for second EMA", Order = 4, GroupName = "Strategy Parameters")]
        public int EmaPeriod2
        {
            get { return emaPeriod2; }
            set { emaPeriod2 = value; }
        }
        
        [NinjaScriptProperty]
        [Range(40, 70)]
        [Display(Name = "EMA Period 3", Description = "Period for third EMA", Order = 5, GroupName = "Strategy Parameters")]
        public int EmaPeriod3
        {
            get { return emaPeriod3; }
            set { emaPeriod3 = value; }
        }
        
        [NinjaScriptProperty]
        [Range(7, 21)]
        [Display(Name = "RSI Period", Description = "Period for RSI", Order = 6, GroupName = "Strategy Parameters")]
        public int RsiPeriod
        {
            get { return rsiPeriod; }
            set { rsiPeriod = value; }
        }
        
        [NinjaScriptProperty]
        [Range(7, 21)]
        [Display(Name = "ATR Period", Description = "Period for ATR", Order = 7, GroupName = "Strategy Parameters")]
        public int AtrPeriod
        {
            get { return atrPeriod; }
            set { atrPeriod = value; }
        }
        
        [NinjaScriptProperty]
        [Range(8, 16)]
        [Display(Name = "MACD Fast", Description = "Fast period for MACD", Order = 8, GroupName = "Strategy Parameters")]
        public int MacdFast
        {
            get { return macdFast; }
            set { macdFast = value; }
        }
        
        [NinjaScriptProperty]
        [Range(20, 32)]
        [Display(Name = "MACD Slow", Description = "Slow period for MACD", Order = 9, GroupName = "Strategy Parameters")]
        public int MacdSlow
        {
            get { return macdSlow; }
            set { macdSlow = value; }
        }
        
        [NinjaScriptProperty]
        [Range(5, 12)]
        [Display(Name = "MACD Signal", Description = "Signal period for MACD", Order = 10, GroupName = "Strategy Parameters")]
        public int MacdSignal
        {
            get { return macdSignal; }
            set { macdSignal = value; }
        }
        
        [NinjaScriptProperty]
        [Range(5, 50)]
        [Display(Name = "VWAP Max Distance", Description = "Maximum distance from VWAP in points", Order = 11, GroupName = "Strategy Parameters")]
        public int VwapMaxDistancePoints
        {
            get { return vwapMaxDistancePoints; }
            set { vwapMaxDistancePoints = value; }
        }
        
        [NinjaScriptProperty]
        [Range(0.5, 3.0)]
        [Display(Name = "Initial Risk", Description = "ATR multiplier for stop loss", Order = 1, GroupName = "Risk Parameters")]
        public double InitialRisk
        {
            get { return initialRisk; }
            set { initialRisk = value; }
        }
        
        [NinjaScriptProperty]
        [Range(0.5, 2.0)]
        [Display(Name = "Target 1 Multiplier", Description = "ATR multiplier for first target", Order = 2, GroupName = "Risk Parameters")]
        public double Target1Multiplier
        {
            get { return target1Multiplier; }
            set { target1Multiplier = value; }
        }
        
        [NinjaScriptProperty]
        [Range(1.0, 4.0)]
        [Display(Name = "Target 2 Multiplier", Description = "ATR multiplier for second target", Order = 3, GroupName = "Risk Parameters")]
        public double Target2Multiplier
        {
            get { return target2Multiplier; }
            set { target2Multiplier = value; }
        }
        
        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Max Trades Per Day", Description = "Maximum number of trades per day", Order = 4, GroupName = "Risk Parameters")]
        public int MaxTradesPerDay
        {
            get { return maxTradesPerDay; }
            set { maxTradesPerDay = value; }
        }
        
        [NinjaScriptProperty]
        [Range(500, 3000)]
        [Display(Name = "Max Daily Loss", Description = "Maximum daily loss in dollars", Order = 5, GroupName = "Risk Parameters")]
        public double MaxDailyLoss
        {
            get { return maxDailyLoss; }
            set { maxDailyLoss = value; }
        }
        
        [NinjaScriptProperty]
        [Range(500, 3000)]
        [Display(Name = "Max Daily Profit", Description = "Maximum daily profit in dollars", Order = 6, GroupName = "Risk Parameters")]
        public double MaxDailyProfit
        {
            get { return maxDailyProfit; }
            set { maxDailyProfit = value; }
        }
        
        [NinjaScriptProperty]
        [Display(Name = "Use Trailing Stop", Description = "Whether to use trailing stops", Order = 7, GroupName = "Risk Parameters")]
        public bool UseTrailingStop
        {
            get { return useTrailingStop; }
            set { useTrailingStop = value; }
        }
        
        [NinjaScriptProperty]
        [Range(0.5, 2.0)]
        [Display(Name = "Trail Trigger Multiplier", Description = "ATR multiplier to trigger trailing stop", Order = 8, GroupName = "Risk Parameters")]
        public double TrailTriggerMultiplier
        {
            get { return trailTriggerMultiplier; }
            set { trailTriggerMultiplier = value; }
        }
        
        [NinjaScriptProperty]
        [Range(0.25, 1.5)]
        [Display(Name = "Trail Stop Multiplier", Description = "ATR multiplier for trailing stop distance", Order = 9, GroupName = "Risk Parameters")]
        public double TrailStopMultiplier
        {
            get { return trailStopMultiplier; }
            set { trailStopMultiplier = value; }
        }
        
        #endregion
    }
}
