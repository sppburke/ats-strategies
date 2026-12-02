// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 42-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 42-minute bars, and set TrailingDrawdownDollars = 400, RiskPerTradePoints = 5, DailyLossLimit = 200.
// On the micros the settings in account currency are one tenth: MNQ TrailingDrawdownDollars = 200; MES TrailingDrawdownDollars = 40 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy101 (Strategy 101; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy_101/Strategy101.cs
// Archive: downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/src/Strategies/Strategy101.cs
//   RsiSmoothing replaces 1 (RSI smoothing period).
//   TrailingDrawdownDollars replaces 2000 (cash-balance drawdown in dollars).
//   WindowStartHour replaces 9 (opening hour).
//   WindowStartMinute replaces 30 (opening minute).
//   WindowStartSecond replaces 0 (opening second).
//   WindowEndHour replaces 15 (ending hour).
//   WindowEndMinute replaces 50 (ending minute).
//   WindowEndSecond replaces 0 (ending second).
//   LongRsiLower replaces 40 (exclusive long RSI lower bound).
//   LongRsiUpper replaces 70 (exclusive long RSI upper bound).
//   ShortRsiUpper replaces 60 (exclusive short RSI upper bound).
//   ShortRsiLower replaces 30 (exclusive short RSI lower bound).
//   VolumeLookbackBars replaces 1 (volume comparison offset).
//   MomentumLookbackBars replaces 1 (close comparison offset).
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using NinjaTrader.Cbi;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
using System.Windows.Media;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy101Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }
        private static class Draw
        {
            internal static void ArrowDown(params object[] a) { }
            internal static void ArrowUp(params object[] a) { }
            internal static void Diamond(params object[] a) { }
        }

        #region Variables
        // Technical indicators
        private EMA ema8;
        private EMA ema21;
        private EMA ema55;
        private RSI rsi;
        private VWAPx vwap;
        
        // Risk management tracking
        private double dailyPnL = 0;
        private double sessionStartBalance = 0;
        private double sessionHighBalance = 0;
        private double maximumLossLimit = 0;
        private int dailyTradeCount = 0;
        private int consecutiveLosses = 0;
        private DateTime currentTradingDay = DateTime.MinValue;
        private double largestDailyProfit = 0;
        private double totalProfit = 0;
        private bool tradingHalted = false;
        
        // Position tracking
        private double entryPrice = 0;
        private double stopPrice = 0;
        private double targetPrice = 0;
        private bool breakEvenMoved = false;
        private DateTime lastTradeTime = DateTime.MinValue;
        
        // Constants
        private double pointValue = 20.0; // $20 per point for NQ
        #endregion

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class Strategy101 (Strategy 101; not the author's settings). Strategy 101 - TraderChoice Pro: Hybrid strategy combining Claude37's entries with GROK3's configurable risk management";
                Name = "Strategy101Optimized";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 600; // 10 minutes before session close
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 1;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 60;
                
                // Default risk management parameters (fully configurable)
                RiskPerTradePoints = 10;
                RewardToRiskRatio = 2.0;
                DailyLossLimit = 600;
                MaxDailyTrades = 4;
                ConsistencyTarget = 40.0;
                MaxConsecutiveLosses = 3;
                MinTimeBetweenTrades = 15;
                TrailingStopTrigger = 1.0;
                TrailingStopDistance = 0.75;
                
                // Technical indicator parameters
                EMA8Period = 8;
                EMA21Period = 21;
                EMA55Period = 55;
                RSIPeriod = 14;
                VolumeThreshold = 1.2;
                
                DefaultQuantity = 1;

                RsiSmoothing = 1;
                TrailingDrawdownDollars = 2000;
                WindowStartHour = 9;
                WindowStartMinute = 30;
                WindowStartSecond = 0;
                WindowEndHour = 15;
                WindowEndMinute = 50;
                WindowEndSecond = 0;
                LongRsiLower = 40;
                LongRsiUpper = 70;
                ShortRsiUpper = 60;
                ShortRsiLower = 30;
                VolumeLookbackBars = 1;
                MomentumLookbackBars = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 42-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                WindowEndHour = 14; RewardToRiskRatio = 2.5; MaxDailyTrades = 3;
            }
            else if (State == State.Configure)
            {
                // Initialize indicators
                ema8 = EMA(EMA8Period);
                ema21 = EMA(EMA21Period);
                ema55 = EMA(EMA55Period);
                rsi = RSI(RSIPeriod, RsiSmoothing);
                vwap = VWAPx();
                vwap.NumDeviations = 0;
                
                // Add indicators to chart for visualization
                AddChartIndicator(ema8);
                AddChartIndicator(ema21);
                AddChartIndicator(ema55);
                AddChartIndicator(vwap);
            }
            else if (State == State.Realtime)
            {
                // Initialize session tracking
                sessionStartBalance = Account.Get(AccountItem.CashValue, Currency.UsDollar);
                sessionHighBalance = sessionStartBalance;
                maximumLossLimit = sessionStartBalance - TrailingDrawdownDollars; // $2000 trailing drawdown
                Print($"Session initialized - Start Balance: ${sessionStartBalance:F2}, MLL: ${maximumLossLimit:F2}");
            }
        }

        protected override void OnBarUpdate()
        {
            // Wait for enough bars
            if (CurrentBar < BarsRequiredToTrade)
                return;
            
            // Check if new trading day
            if (Time[0].Date != currentTradingDay.Date)
            {
                ResetDailyTracking();
            }
            
            // Update session risk tracking
            UpdateRiskTracking();
            
            // Check if trading should be halted
            if (ShouldHaltTrading())
            {
                if (Position.MarketPosition != MarketPosition.Flat)
                {
                    FlattenPosition("Risk management halt");
                }
                return;
            }
            
            // Only trade during RTH (9:30 AM - 3:50 PM ET)
            if (!IsWithinTradingHours())
                return;
            
            // Manage existing positions
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                ManagePosition();
            }
            // Look for new entries
            else
            {
                CheckForEntry();
            }
        }
        
        private void ResetDailyTracking()
        {
            dailyPnL = 0;
            dailyTradeCount = 0;
            currentTradingDay = Time[0].Date;
            tradingHalted = false;
            consecutiveLosses = 0;
            
            Print($"New trading day: {currentTradingDay:yyyy-MM-dd}");
        }
        
        private void UpdateRiskTracking()
        {
            double currentBalance = Account.Get(AccountItem.CashValue, Currency.UsDollar);
            
            // Update session high balance for MLL calculation
            if (currentBalance > sessionHighBalance)
            {
                sessionHighBalance = currentBalance;
                maximumLossLimit = sessionHighBalance - TrailingDrawdownDollars; // $2000 trailing drawdown
            }
            
            // Update total profit for consistency calculation
            totalProfit = currentBalance - sessionStartBalance;
        }
        
        private bool ShouldHaltTrading()
        {
            double currentBalance = Account.Get(AccountItem.CashValue, Currency.UsDollar);
            
            // Check Maximum Loss Limit (trailing $2000 drawdown)
            if (currentBalance <= maximumLossLimit)
            {
                if (!tradingHalted)
                {
                    Print($"TRADING HALTED: Maximum Loss Limit breached. Balance: ${currentBalance:F2}, MLL: ${maximumLossLimit:F2}");
                    tradingHalted = true;
                }
                return true;
            }
            
            // Check daily loss limit
            if (dailyPnL <= -DailyLossLimit)
            {
                if (!tradingHalted)
                {
                    Print($"TRADING HALTED: Daily loss limit reached. Daily P&L: ${dailyPnL:F2}");
                    tradingHalted = true;
                }
                return true;
            }
            
            // Check max daily trades
            if (dailyTradeCount >= MaxDailyTrades)
            {
                if (!tradingHalted)
                {
                    Print($"TRADING HALTED: Maximum daily trades reached. Count: {dailyTradeCount}");
                    tradingHalted = true;
                }
                return true;
            }
            
            // Check consecutive losses
            if (consecutiveLosses >= MaxConsecutiveLosses)
            {
                if (!tradingHalted)
                {
                    Print($"TRADING HALTED: Maximum consecutive losses reached. Count: {consecutiveLosses}");
                    tradingHalted = true;
                }
                return true;
            }
            
            // Check consistency target (prevent single large winning day)
            if (dailyPnL > 0 && totalProfit > 0)
            {
                double consistencyRatio = (dailyPnL / totalProfit) * 100;
                if (consistencyRatio > ConsistencyTarget)
                {
                    if (!tradingHalted)
                    {
                        Print($"TRADING HALTED: Consistency target exceeded. Daily profit is {consistencyRatio:F1}% of total profit");
                        tradingHalted = true;
                    }
                    return true;
                }
            }
            
            return false;
        }
        
        private bool IsWithinTradingHours()
        {
            TimeSpan currentTime = Time[0].TimeOfDay;
            TimeSpan marketOpen = new TimeSpan(WindowStartHour, WindowStartMinute, WindowStartSecond);   // 9:30 AM ET
            TimeSpan marketClose = new TimeSpan(WindowEndHour, WindowEndMinute, WindowEndSecond); // 3:50 PM ET (10 min before close)
            
            return currentTime >= marketOpen && currentTime <= marketClose;
        }
        
        private void CheckForEntry()
        {
            // Check minimum time between trades
            if ((Time[0] - lastTradeTime).TotalMinutes < MinTimeBetweenTrades && lastTradeTime != DateTime.MinValue)
                return;
            
            // Claude37's sophisticated entry logic
            bool longSetup = CheckLongEntry();
            bool shortSetup = CheckShortEntry();
            
            if (longSetup)
            {
                EnterLongPosition();
            }
            else if (shortSetup)
            {
                EnterShortPosition();
            }
        }
        
        private bool CheckLongEntry()
        {
            // Multi-timeframe EMA alignment (bullish)
            bool emaAlignment = ema8[0] > ema21[0] && ema21[0] > ema55[0];
            
            // Price above VWAP
            bool aboveVWAP = Close[0] > vwap[0];
            
            // RSI confirmation (not overbought, showing strength)
            bool rsiConfirm = rsi[0] > LongRsiLower && rsi[0] < LongRsiUpper;
            
            // Volume confirmation
            bool volumeConfirm = Volume[0] > (Volume[VolumeLookbackBars] * VolumeThreshold);
            
            // Price momentum
            bool priceUp = Close[0] > Close[MomentumLookbackBars];
            
            // All conditions must be true
            return emaAlignment && aboveVWAP && rsiConfirm && volumeConfirm && priceUp;
        }
        
        private bool CheckShortEntry()
        {
            // Multi-timeframe EMA alignment (bearish)
            bool emaAlignment = ema8[0] < ema21[0] && ema21[0] < ema55[0];
            
            // Price below VWAP
            bool belowVWAP = Close[0] < vwap[0];
            
            // RSI confirmation (not oversold, showing weakness)
            bool rsiConfirm = rsi[0] < ShortRsiUpper && rsi[0] > ShortRsiLower;
            
            // Volume confirmation
            bool volumeConfirm = Volume[0] > (Volume[VolumeLookbackBars] * VolumeThreshold);
            
            // Price momentum
            bool priceDown = Close[0] < Close[MomentumLookbackBars];
            
            // All conditions must be true
            return emaAlignment && belowVWAP && rsiConfirm && volumeConfirm && priceDown;
        }
        
        private void EnterLongPosition()
        {
            entryPrice = Close[0];
            stopPrice = entryPrice - (RiskPerTradePoints * Instrument.MasterInstrument.TickSize);
            targetPrice = entryPrice + (RiskPerTradePoints * RewardToRiskRatio * Instrument.MasterInstrument.TickSize);
            
            EnterLong(DefaultQuantity, "Long Entry");
            SetStopLoss(CalculationMode.Price, stopPrice);
            SetProfitTarget(CalculationMode.Price, targetPrice);
            
            breakEvenMoved = false;
            dailyTradeCount++;
            lastTradeTime = Time[0];
            
            Print($"LONG ENTRY: Price: {entryPrice}, Stop: {stopPrice}, Target: {targetPrice}, Risk: {RiskPerTradePoints} pts, Reward: {RiskPerTradePoints * RewardToRiskRatio} pts");
            
            // Draw entry on chart
            Draw.ArrowUp(this, "LongEntry" + CurrentBar, false, 0, Low[0] - 2, Brushes.Green);
        }
        
        private void EnterShortPosition()
        {
            entryPrice = Close[0];
            stopPrice = entryPrice + (RiskPerTradePoints * Instrument.MasterInstrument.TickSize);
            targetPrice = entryPrice - (RiskPerTradePoints * RewardToRiskRatio * Instrument.MasterInstrument.TickSize);
            
            EnterShort(DefaultQuantity, "Short Entry");
            SetStopLoss(CalculationMode.Price, stopPrice);
            SetProfitTarget(CalculationMode.Price, targetPrice);
            
            breakEvenMoved = false;
            dailyTradeCount++;
            lastTradeTime = Time[0];
            
            Print($"SHORT ENTRY: Price: {entryPrice}, Stop: {stopPrice}, Target: {targetPrice}, Risk: {RiskPerTradePoints} pts, Reward: {RiskPerTradePoints * RewardToRiskRatio} pts");
            
            // Draw entry on chart
            Draw.ArrowDown(this, "ShortEntry" + CurrentBar, false, 0, High[0] + 2, Brushes.Red);
        }
        
        private void ManagePosition()
        {
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ManageLongPosition();
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ManageShortPosition();
            }
        }
        
        private void ManageLongPosition()
        {
            double profitPoints = (Close[0] - entryPrice) / Instrument.MasterInstrument.TickSize;
            
            // Move stop to breakeven after TrailingStopTrigger ratio achieved
            if (!breakEvenMoved && profitPoints >= (RiskPerTradePoints * TrailingStopTrigger))
            {
                SetStopLoss(CalculationMode.Price, entryPrice);
                breakEvenMoved = true;
                Print($"LONG: Stop moved to breakeven at {entryPrice}");
            }
            
            // Implement trailing stop after breakeven move
            if (breakEvenMoved && profitPoints > (RiskPerTradePoints * TrailingStopTrigger))
            {
                double newStop = Close[0] - (RiskPerTradePoints * TrailingStopDistance * Instrument.MasterInstrument.TickSize);
                if (newStop > entryPrice) // Only trail if above breakeven
                {
                    SetStopLoss(CalculationMode.Price, newStop);
                }
            }
        }
        
        private void ManageShortPosition()
        {
            double profitPoints = (entryPrice - Close[0]) / Instrument.MasterInstrument.TickSize;
            
            // Move stop to breakeven after TrailingStopTrigger ratio achieved
            if (!breakEvenMoved && profitPoints >= (RiskPerTradePoints * TrailingStopTrigger))
            {
                SetStopLoss(CalculationMode.Price, entryPrice);
                breakEvenMoved = true;
                Print($"SHORT: Stop moved to breakeven at {entryPrice}");
            }
            
            // Implement trailing stop after breakeven move
            if (breakEvenMoved && profitPoints > (RiskPerTradePoints * TrailingStopTrigger))
            {
                double newStop = Close[0] + (RiskPerTradePoints * TrailingStopDistance * Instrument.MasterInstrument.TickSize);
                if (newStop < entryPrice) // Only trail if below breakeven
                {
                    SetStopLoss(CalculationMode.Price, newStop);
                }
            }
        }
        
        private void FlattenPosition(string reason)
        {
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ExitLong(reason, "Long Entry");
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ExitShort(reason, "Short Entry");
            }
            
            Print($"Position flattened: {reason}");
        }
        
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            // Track trade results for risk management
            if (execution.Order.OrderState == OrderState.Filled)
            {
                if (execution.Order.Name.Contains("Entry"))
                {
                    Print($"Entry filled: {execution.Order.Name} at {price}");
                }
                else if (execution.Order.Name.Contains("Stop") || execution.Order.Name.Contains("Target") || execution.Order.Name.Contains("Exit"))
                {
                    // Calculate trade P&L
                    double tradePnL = 0;
                    
                    if (marketPosition == MarketPosition.Flat) // Trade is closed
                    {
                        if (execution.Order.Name.Contains("Long") || Position.MarketPosition == MarketPosition.Flat)
                        {
                            tradePnL = (price - entryPrice) * quantity * pointValue;
                        }
                        else
                        {
                            tradePnL = (entryPrice - price) * quantity * pointValue;
                        }
                        
                        // Update daily P&L
                        dailyPnL += tradePnL;
                        
                        // Update consecutive losses
                        if (tradePnL < 0)
                        {
                            consecutiveLosses++;
                        }
                        else
                        {
                            consecutiveLosses = 0;
                        }
                        
                        // Update largest daily profit
                        if (dailyPnL > largestDailyProfit)
                        {
                            largestDailyProfit = dailyPnL;
                        }
                        
                        Print($"Trade closed: P&L: ${tradePnL:F2}, Daily P&L: ${dailyPnL:F2}, Consecutive Losses: {consecutiveLosses}");
                        
                        // Draw exit on chart
                        Brush exitColor = tradePnL >= 0 ? Brushes.Green : Brushes.Red;
                        Draw.Diamond(this, "Exit" + CurrentBar, false, 0, price, exitColor);
                    }
                }
            }
        }
        
        #region Properties

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RsiSmoothing", Order = 1, GroupName = "0. Optimized version")]
        public int RsiSmoothing { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailingDrawdownDollars", Order = 2, GroupName = "0. Optimized version")]
        public int TrailingDrawdownDollars { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "WindowStartHour", Order = 3, GroupName = "0. Optimized version")]
        public int WindowStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "WindowStartMinute", Order = 4, GroupName = "0. Optimized version")]
        public int WindowStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "WindowStartSecond", Order = 5, GroupName = "0. Optimized version")]
        public int WindowStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "WindowEndHour", Order = 6, GroupName = "0. Optimized version")]
        public int WindowEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "WindowEndMinute", Order = 7, GroupName = "0. Optimized version")]
        public int WindowEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "WindowEndSecond", Order = 8, GroupName = "0. Optimized version")]
        public int WindowEndSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "LongRsiLower", Order = 9, GroupName = "0. Optimized version")]
        public int LongRsiLower { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "LongRsiUpper", Order = 10, GroupName = "0. Optimized version")]
        public int LongRsiUpper { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ShortRsiUpper", Order = 11, GroupName = "0. Optimized version")]
        public int ShortRsiUpper { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ShortRsiLower", Order = 12, GroupName = "0. Optimized version")]
        public int ShortRsiLower { get; set; }

        [NinjaScriptProperty]
        [Range(1, 60)]
        [Display(Name = "VolumeLookbackBars", Order = 13, GroupName = "0. Optimized version")]
        public int VolumeLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, 60)]
        [Display(Name = "MomentumLookbackBars", Order = 14, GroupName = "0. Optimized version")]
        public int MomentumLookbackBars { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 25)]
        [Display(Name = "Risk Per Trade (Points)", Description = "Points to risk per trade", Order = 1, GroupName = "Risk Management")]
        public int RiskPerTradePoints { get; set; }
        
        [NinjaScriptProperty]
        [Range(1.0, 5.0)]
        [Display(Name = "Reward to Risk Ratio", Description = "Reward to risk ratio (2.0 = 2:1)", Order = 2, GroupName = "Risk Management")]
        public double RewardToRiskRatio { get; set; }
        
        [NinjaScriptProperty]
        [Range(200, 2000)]
        [Display(Name = "Daily Loss Limit ($)", Description = "Maximum daily loss in dollars", Order = 3, GroupName = "Risk Management")]
        public double DailyLossLimit { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Max Daily Trades", Description = "Maximum number of trades per day", Order = 4, GroupName = "Risk Management")]
        public int MaxDailyTrades { get; set; }
        
        [NinjaScriptProperty]
        [Range(25.0, 50.0)]
        [Display(Name = "Consistency Target (%)", Description = "Maximum daily profit as % of total profit", Order = 5, GroupName = "Risk Management")]
        public double ConsistencyTarget { get; set; }
        
        [NinjaScriptProperty]
        [Range(2, 5)]
        [Display(Name = "Max Consecutive Losses", Description = "Stop trading after this many consecutive losses", Order = 6, GroupName = "Risk Management")]
        public int MaxConsecutiveLosses { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 60)]
        [Display(Name = "Min Time Between Trades (min)", Description = "Minimum minutes between trades", Order = 7, GroupName = "Risk Management")]
        public int MinTimeBetweenTrades { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.5, 2.0)]
        [Display(Name = "Trailing Stop Trigger", Description = "Ratio to trigger breakeven move", Order = 8, GroupName = "Risk Management")]
        public double TrailingStopTrigger { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.25, 1.5)]
        [Display(Name = "Trailing Stop Distance", Description = "Distance for trailing stop as ratio of risk", Order = 9, GroupName = "Risk Management")]
        public double TrailingStopDistance { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 15)]
        [Display(Name = "EMA 8 Period", Description = "Fast EMA period", Order = 1, GroupName = "Technical Indicators")]
        public int EMA8Period { get; set; }
        
        [NinjaScriptProperty]
        [Range(15, 30)]
        [Display(Name = "EMA 21 Period", Description = "Medium EMA period", Order = 2, GroupName = "Technical Indicators")]
        public int EMA21Period { get; set; }
        
        [NinjaScriptProperty]
        [Range(40, 70)]
        [Display(Name = "EMA 55 Period", Description = "Slow EMA period", Order = 3, GroupName = "Technical Indicators")]
        public int EMA55Period { get; set; }
        
        [NinjaScriptProperty]
        [Range(10, 20)]
        [Display(Name = "RSI Period", Description = "RSI calculation period", Order = 4, GroupName = "Technical Indicators")]
        public int RSIPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(1.0, 2.0)]
        [Display(Name = "Volume Threshold", Description = "Volume multiplier for confirmation", Order = 5, GroupName = "Technical Indicators")]
        public double VolumeThreshold { get; set; }
        
        #endregion
    }
}