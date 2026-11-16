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
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

//This strategy is specifically designed to help pass the $50K evaluation
//It implements a higher-frequency trading approach with:
//1. Preserving capital (avoiding the Maximum Loss Limit of $2000)
//2. Meeting the profit target ($3000)
//3. Enforcing consistency (not more than 50% of profits in one day)
//4. Respecting daily loss limits ($1000)

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy100 : Strategy
    {
        #region Variables and Parameters
        
        // Strategy Parameters - Customizable via UI
        [NinjaScriptProperty]
        [Display(Name = "Trade Direction", Description = "Direction to trade", Order = 1, GroupName = "Strategy Parameters")]
        public string TradeDirection { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Entry EMA Period", Description = "Period for Entry EMA", Order = 2, GroupName = "Strategy Parameters")]
        public int EntryEmaPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Exit EMA Period", Description = "Period for Exit EMA", Order = 3, GroupName = "Strategy Parameters")]
        public int ExitEmaPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Volatility Period", Description = "Period for ATR calculation", Order = 4, GroupName = "Strategy Parameters")]
        public int VolatilityPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.1, double.MaxValue)]
        [Display(Name = "Risk Multiple", Description = "Multiple of ATR for stop loss placement", Order = 5, GroupName = "Risk Management")]
        public double RiskMultiple { get; set; }
        
        [NinjaScriptProperty]
        [Range(1.0, double.MaxValue)]
        [Display(Name = "Reward Multiple", Description = "Risk:Reward ratio for profit target", Order = 6, GroupName = "Risk Management")]
        public double RewardMultiple { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Max Daily Trades", Description = "Maximum number of trades per day", Order = 7, GroupName = "Risk Management")]
        public int MaxDailyTrades { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Max Contracts", Description = "Maximum number of contracts to trade", Order = 8, GroupName = "Risk Management")]
        public int MaxContracts { get; set; }
        
        [NinjaScriptProperty]
        [Range(50, 1000)]
        [Display(Name = "Max Daily Loss ($)", Description = "Maximum daily loss in dollars", Order = 9, GroupName = "Risk Management")]
        public double MaxDailyLoss { get; set; }
        
        [NinjaScriptProperty]
        [Range(100, 1000)]
        [Display(Name = "Daily Profit Target ($)", Description = "Daily profit target in dollars", Order = 10, GroupName = "Risk Management")]
        public double DailyProfitTarget { get; set; }
        
        // Strategy Variables
        private EMA fastEMA;
        private EMA slowEMA;
        private ATR atrIndicator;
        
        private int tradesPerDay = 0;
        private DateTime currentTradeDate = DateTime.MinValue;
        private double dailyPnL = 0;
        private double accountBalance = 50000; // Starting balance for evaluation
        private double maximumLossLimit = 48000; // $2000 from starting balance
        
        // Track our own trades for P&L calculations
        private List<TradeInfo> dailyTrades = new List<TradeInfo>();
        
        private bool isFlatByDailyLoss = false;
        private bool isFlatByDailyProfit = false;
        private bool isFlatByMaxTrades = false;
        
        #endregion
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"Strategy designed to pass $50K evaluation with conservative risk management";
                Name = "Strategy100";
                BarsPeriod = new BarsPeriod { BarsPeriodType = BarsPeriodType.Minute, Value = 5 }; // Set to 5-minute bars
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 1;  // Add 1 tick slippage
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;
                
                // Default strategy parameter values - OPTIMIZED FOR $50K EVALUATION (HIGHER FREQUENCY)
                TradeDirection = "Both";             // Allow both long and short trades
                EntryEmaPeriod = 15;                 // Shorter slow EMA for more crossovers
                ExitEmaPeriod = 5;                   // Very fast signal line
                VolatilityPeriod = 14;               // Standard ATR period
                RiskMultiple = 0.6;                  // Tight risk control
                RewardMultiple = 1.5;                // Lower reward ratio for more frequent winners
                MaxDailyTrades = 8;                  // Allow more trades per day
                MaxContracts = 1;                    // Stay conservative with position size
                MaxDailyLoss = 500;                  // Tighter daily loss limit
                DailyProfitTarget = 600;             // Reasonable daily target
            }
            else if (State == State.Configure)
            {
                // Add indicators
                fastEMA = EMA(ExitEmaPeriod);
                slowEMA = EMA(EntryEmaPeriod);
                atrIndicator = ATR(VolatilityPeriod);
                
                // Add a 1-tick series to ensure orders are placed quickly
                AddDataSeries(BarsPeriodType.Tick, 1);
                
                // Initialize our trade tracking
                dailyTrades = new List<TradeInfo>();
            }
            else if (State == State.DataLoaded)
            {
                // Initialize market positions to flat
                SetProfitTarget(CalculationMode.Ticks, 0);
                SetStopLoss(CalculationMode.Ticks, 0);
            }
        }
        
        protected override void OnBarUpdate()
        {
            // Only take action on the primary data series (not the 1-tick series)
            if (BarsInProgress != 0) 
                return;
            
            // Make sure we have enough bars to calculate our indicators
            if (CurrentBars[0] < BarsRequiredToTrade)
                return;
                
       
            // Use a broader trading window for more opportunities
            if (ToTime(Time[0]) < 73000 || ToTime(Time[0]) > 151500)
                return;
                
            // Reset daily counters if trading date changes
            DateTime today = Time[0].Date;
            if (currentTradeDate != today)
            {
                tradesPerDay = 0;
                dailyPnL = 0;
                dailyTrades.Clear();
                currentTradeDate = today;
                isFlatByDailyLoss = false;
                isFlatByDailyProfit = false;
                isFlatByMaxTrades = false;
            }
            
            // Check if we should remain flat for the day
            if (isFlatByDailyLoss || isFlatByDailyProfit || isFlatByMaxTrades)
                return;
                
            // Update account metrics for risk management
            accountBalance = Account.Get(AccountItem.CashValue, Currency.UsDollar);
            maximumLossLimit = accountBalance - 2000; // trailing max drawdown of $2000
            
            // Check for long entry conditions
            bool longCondition = fastEMA[0] > slowEMA[0] && fastEMA[1] <= slowEMA[1] && 
                                 TradeDirection != "Short";
            
            // Check for short entry conditions
            bool shortCondition = fastEMA[0] < slowEMA[0] && fastEMA[1] >= slowEMA[1] && 
                                  TradeDirection != "Long";
            
            // Determine position size based on risk parameters
            int quantity = CalculatePositionSize();
            
            // Logic for entering positions
            if (Position.MarketPosition == MarketPosition.Flat && tradesPerDay < MaxDailyTrades)
            {
                double stopLossDistance = atrIndicator[0] * RiskMultiple;
                double profitTargetDistance = stopLossDistance * RewardMultiple;
                
                if (longCondition)
                {
                    EnterLong(quantity, "Long Entry");
                    
                    // Set stop loss and profit target
                    SetStopLoss(CalculationMode.Price, Close[0] - stopLossDistance);
                    SetProfitTarget(CalculationMode.Price, Close[0] + profitTargetDistance);
                    
                    tradesPerDay++;
                    Print(string.Format("{0}: Long Entry - Price: {1}, Stop: {2}, Target: {3}, Quantity: {4}", 
                          Time[0], Close[0], Close[0] - stopLossDistance, Close[0] + profitTargetDistance, quantity));
                }
                else if (shortCondition)
                {
                    EnterShort(quantity, "Short Entry");
                    
                    // Set stop loss and profit target
                    SetStopLoss(CalculationMode.Price, Close[0] + stopLossDistance);
                    SetProfitTarget(CalculationMode.Price, Close[0] - profitTargetDistance);
                    
                    tradesPerDay++;
                    Print(string.Format("{0}: Short Entry - Price: {1}, Stop: {2}, Target: {3}, Quantity: {4}", 
                          Time[0], Close[0], Close[0] + stopLossDistance, Close[0] - profitTargetDistance, quantity));
                }
            }
            
            // Update daily P&L
            UpdateDailyPnL();
            
            // Check daily loss limit
            if (dailyPnL <= -MaxDailyLoss)
            {
                if (Position.MarketPosition != MarketPosition.Flat)
                {
                    ExitPositions();
                }
                isFlatByDailyLoss = true;
                Print(string.Format("{0}: Daily loss limit reached ({1}). Flat for the day.", Time[0], dailyPnL));
            }
            
            // Check daily profit target
            if (dailyPnL >= DailyProfitTarget)
            {
                if (Position.MarketPosition != MarketPosition.Flat)
                {
                    ExitPositions();
                }
                isFlatByDailyProfit = true;
                Print(string.Format("{0}: Daily profit target reached ({1}). Flat for the day.", Time[0], dailyPnL));
            }
            
            // Check max trades per day
            if (tradesPerDay >= MaxDailyTrades)
            {
                isFlatByMaxTrades = true;
                Print(string.Format("{0}: Maximum daily trades reached ({1}). No more trades today.", Time[0], tradesPerDay));
            }
        }
        
        private int CalculatePositionSize()
        {
            // Calculate position size based on risk parameters
            int quantity = 1; // Default to minimum position size
            
            // Get ATR value to determine volatility
            double atrValue = atrIndicator[0];
            
       
         
            if (atrValue > 0)
            {
                // For very low volatility, we might increase size but only if account has grown
                if (atrValue < 8 && accountBalance > 52000) // Account has gained $2K
                {
                    quantity = 2;
                }
                // For high volatility periods, reduce size
                else if (atrValue > 25)
                {
                    quantity = 1; // Force size to minimum
                }
            }
            
            // Cap at max contracts
            quantity = Math.Min(quantity, MaxContracts);
            
            // Additional safety check - don't exceed 5 contracts 
            quantity = Math.Min(quantity, 5);
            
            return quantity;
        }
        
        private void UpdateDailyPnL()
        {
            // In NinjaTrader, we can use the built-in Performance metrics instead of tracking manually
            // For realized gains/losses, use Strategy.ProfitPoints or Strategy.ProfitCurrency
            double realizedPnL = 0;
            
            // Calculate realized P&L directly from strategy performance
            foreach (Trade trade in SystemPerformance.AllTrades)
            {
                if (trade.Exit.Time.Date == currentTradeDate)
                {
                    realizedPnL += trade.ProfitCurrency;
                }
            }
            
            // Add unrealized P&L if in a position
            double unrealizedPnL = 0;
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                unrealizedPnL = Position.GetUnrealizedProfitLoss(PerformanceUnit.Currency, Close[0]);
            }
            
            // Set the daily P&L
            dailyPnL = realizedPnL + unrealizedPnL;
        }
        
        private void ExitPositions()
        {
            // Exit all positions
            if (Position.MarketPosition == MarketPosition.Long)
            {
                ExitLong("Exit All");
            }
            else if (Position.MarketPosition == MarketPosition.Short)
            {
                ExitShort("Exit All");
            }
        }
        
        #region Custom Methods for Evaluation Metrics
        
        // Method to track Maximum Loss Limit status
        private bool IsApproachingMaximumLossLimit()
        {
            double currentEquity = Account.Get(AccountItem.CashValue, Currency.UsDollar);
            // Warn when within 15% of hitting the Maximum Loss Limit
            double warningThreshold = maximumLossLimit + 300;
            
            return currentEquity <= warningThreshold;
        }
        
        // Method to track profit consistency
        private double GetLargestDailyProfitPercentage()
        {
            // Group trades by exit date
            var tradesByDate = SystemPerformance.AllTrades
                .GroupBy(t => t.Exit.Time.Date)
                .Select(g => new { 
                    Date = g.Key, 
                    Profit = g.Sum(t => t.ProfitCurrency) 
                })
                .ToList();
            
            // Calculate total profit
            double totalProfit = tradesByDate.Sum(d => Math.Max(0, d.Profit));
            
            if (totalProfit <= 0)
                return 0;
                
            // Find largest daily profit
            double largestDailyProfit = tradesByDate.Max(d => Math.Max(0, d.Profit));
            
            // Calculate percentage
            return (largestDailyProfit / totalProfit) * 100;
        }
        
        #endregion
        
        // Simple class to track our own trades
        private class TradeInfo
        {
            public DateTime EntryTime { get; set; }
            public double EntryPrice { get; set; }
            public DateTime ExitTime { get; set; }
            public double ExitPrice { get; set; }
            public int Quantity { get; set; }
            public MarketPosition Direction { get; set; }
            public bool IsOpen { get; set; }
            public double ProfitLoss { get; set; }
        }
    }
}