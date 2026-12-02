// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 6-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 6-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ DollarsPerPoint = 0.2, MiddleTierEquityThreshold = 5000, UpperTierEquityThreshold = 10000; MES DollarsPerPoint = 0.2, MiddleTierEquityThreshold = 5000, UpperTierEquityThreshold = 10000 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Claude37 (Strategy 101; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Claude/Claude37.cs
// Archive: downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/src/Strategies/Claude37.cs
// RsiSmoothing replaces 1 (RSI smoothing argument).
// LongRsiThreshold replaces 40 (strict lower RSI threshold for longs).
// ShortRsiThreshold replaces 60 (strict upper RSI threshold for shorts).
// PriceMomentumLookback replaces 1 (bars back for the comparison close).
// VolumeLookback replaces 1 (bars back for the comparison volume).
// StopLookback replaces 1 (bars back for the low or high used by the stop).
// TargetRiskMultiple replaces 1.5 (entry-close to stop distance multiplier for the target).
// DailyLossCutoffFraction replaces 0.75 (fraction of the computed daily loss limit that blocks entry).
// LowerTierMaxContracts replaces 5 (contract cap below the first scaling threshold).
// MiddleTierMaxContracts replaces 10 (contract cap between the scaling thresholds).
// UpperTierMaxContracts replaces 20 (contract cap at or above the second scaling threshold).
// DollarsPerPoint replaces 2 (risk per contract and execution P&L per point).
// MiddleTierEquityThreshold replaces 50000 in the first sizing-tier comparison.
// UpperTierEquityThreshold replaces 100000 in the second sizing-tier comparison.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

// MNQ Intraday Trading Strategy - Technical Implementation
// For use with NinjaTrader or similar platforms that support custom indicators
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

using System;
using System.Drawing;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.DrawingTools;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Claude37Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }

        // Strategy parameters
        private double riskPercentage = 0.005; // 0.5% risk per trade
        private double dailyLossLimitPercentage = 0.01; // 1% daily loss limit
        private double consistencyRatio = 0.4; // Largest day should be less than 40% of total profit
        private double accountSize = 50000; // Default account size - adjust based on TopStep plan
        
        // Technical indicators
        private EMA fastEMA;
        private EMA mediumEMA;
        private EMA slowEMA;
        private RSI rsi;
        private Bollinger bollinger;
        private VWAPx vwap;
        
        // Tracking variables
        private double dailyProfit = 0;
        private double totalProfit = 0;
        private double largestDailyProfit = 0;
        private double dailyLossLimit = 0;
        private DateTime currentTradingDay = DateTime.MinValue;
        
        // Time constraints for TopStep
        private DateTime marketCloseTime = DateTime.MinValue;
        private DateTime lastPositionCloseTime = DateTime.MinValue;
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "OPTIMIZED version of the author's open-source ATS class Claude37 (Strategy 101; not the author's settings).";
                Name = "Claude37Optimized";
                
                // General settings
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 1;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
                
                // Default timing parameters
                StartTime = DateTime.Parse("05:00", System.Globalization.CultureInfo.InvariantCulture);
                EndTime = DateTime.Parse("15:00", System.Globalization.CultureInfo.InvariantCulture);
                
                // Default parameters
                FastEmaPeriod = 10;
                MediumEmaPeriod = 20;
                SlowEmaPeriod = 50;
                RsiPeriod = 14;
                BollingerPeriod = 20;
                BollingerDeviation = 2.0;

                RsiSmoothing = 1;
                LongRsiThreshold = 40;
                ShortRsiThreshold = 60;
                PriceMomentumLookback = 1;
                VolumeLookback = 1;
                StopLookback = 1;
                TargetRiskMultiple = 1.5;
                DailyLossCutoffFraction = 0.75;
                LowerTierMaxContracts = 5;
                MiddleTierMaxContracts = 10;
                UpperTierMaxContracts = 20;
                DollarsPerPoint = 2;
                MiddleTierEquityThreshold = 50000;
                UpperTierEquityThreshold = 100000;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 6-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                LongRsiThreshold = 85; ShortRsiThreshold = 14; StopLookback = 3; TargetRiskMultiple = 2.5; LowerTierMaxContracts = 1;
                MiddleTierMaxContracts = 1; UpperTierMaxContracts = 1;
            }
            else if (State == State.Configure)
            {
                // Add technical indicators
                fastEMA = EMA(FastEmaPeriod);
                mediumEMA = EMA(MediumEmaPeriod);
                slowEMA = EMA(SlowEmaPeriod);
                rsi = RSI(RsiPeriod, RsiSmoothing);
                bollinger = Bollinger(BollingerPeriod, Convert.ToInt32(BollingerDeviation));
                vwap = VWAPx();
                vwap.NumDeviations = 0;
                
                // Calculate daily loss limit
                dailyLossLimit = accountSize * dailyLossLimitPercentage;
                
                // Set up market close time (15:08 CT - 2 minutes before TopStep cutoff)
                marketCloseTime = DateTime.Parse("15:08", System.Globalization.CultureInfo.InvariantCulture);
                lastPositionCloseTime = DateTime.Parse("15:00", System.Globalization.CultureInfo.InvariantCulture);
            }
        }
        
        protected override void OnBarUpdate()
        {
            // Check if it's a new trading day
            if (Time[0].Date != currentTradingDay.Date)
            {
                // Reset daily tracking
                dailyProfit = 0;
                currentTradingDay = Time[0].Date;
                
                // Log info for the new day
                Print("New trading day: " + currentTradingDay.ToShortDateString());
                Print("Daily loss limit: $" + dailyLossLimit.ToString("0.00"));
            }
            
            // Check if we're approaching market close time
            TimeSpan currentTimeOfDay = Time[0].TimeOfDay;
            TimeSpan closeTimeOfDay = marketCloseTime.TimeOfDay;
            
            if (currentTimeOfDay >= closeTimeOfDay && Position.MarketPosition != MarketPosition.Flat)
            {
                ExitLong("EOD Exit Long", "");
                ExitShort("EOD Exit Short", "");
                Print("Closing all positions for end of day: " + Time[0].ToString());
                return;
            }
            
            // Skip trading if we're at our daily loss limit or past the last position time
            if (dailyProfit <= -dailyLossLimit * DailyLossCutoffFraction || currentTimeOfDay >= lastPositionCloseTime.TimeOfDay)
                return;
            
            // Skip if we don't have enough bars for calculation
            if (CurrentBar < BarsRequiredToTrade)
                return;
            
            // Only consider trading during market hours
            if (ToTime(Time[0]) < ToTime(StartTime) || ToTime(Time[0]) > ToTime(EndTime))
                return;
            
            // Strategy Implementation
            // === Trend Continuation Setup ===
            if (Position.MarketPosition == MarketPosition.Flat)
            {
                // Long Entry Conditions
                bool longCondition = fastEMA[0] > mediumEMA[0] && // Uptrend
                                    mediumEMA[0] > slowEMA[0] && 
                                    Close[0] > fastEMA[0] &&
                                    rsi[0] > LongRsiThreshold && // RSI shows strength
                                    Close[0] > vwap[0] && // Above VWAP
                                    Close[0] > Close[PriceMomentumLookback] && // Current candle is up
                                    Volume[0] > Volume[VolumeLookback]; // Increasing volume
                
                // Short Entry Conditions
                bool shortCondition = fastEMA[0] < mediumEMA[0] && // Downtrend
                                     mediumEMA[0] < slowEMA[0] && 
                                     Close[0] < fastEMA[0] &&
                                     rsi[0] < ShortRsiThreshold && // RSI shows weakness
                                     Close[0] < vwap[0] && // Below VWAP
                                     Close[0] < Close[PriceMomentumLookback] && // Current candle is down
                                     Volume[0] > Volume[VolumeLookback]; // Increasing volume
                
                if (longCondition)
                {
                    // Calculate risk-based position size for long trade
                    double stopPrice = Math.Min(Low[StopLookback], slowEMA[0]);
                    double riskPerContract = Math.Abs(Close[0] - stopPrice) * DollarsPerPoint; // $2 per point for MNQ
                    
                    // Limit risk per trade to configured percentage of account
                    double riskAmount = accountSize * riskPercentage;
                    int contracts = (int)Math.Floor(riskAmount / riskPerContract);
                    
                    // Ensure we're trading at least 1 contract and not exceeding scaling plan
                    contracts = Math.Max(1, Math.Min(contracts, GetMaxContractsFromScalingPlan()));
                    
                    // Set stop loss and profit target
                    double profitTarget = Close[0] + (Close[0] - stopPrice) * TargetRiskMultiple; // 1.5:1 reward/risk
                    
                    // Entry with stop and target
                    EnterLong(contracts, "Long Entry");
                    SetStopLoss(CalculationMode.Price, stopPrice);
                    SetProfitTarget(CalculationMode.Price, profitTarget);
                    
                    Print("Long Entry - Contracts: " + contracts + 
                          ", Entry: " + Close[0] + 
                          ", Stop: " + stopPrice + 
                          ", Target: " + profitTarget);
                }
                else if (shortCondition)
                {
                    // Calculate risk-based position size for short trade
                    double stopPrice = Math.Max(High[StopLookback], slowEMA[0]);
                    double riskPerContract = Math.Abs(stopPrice - Close[0]) * DollarsPerPoint; // $2 per point for MNQ
                    
                    // Limit risk per trade to configured percentage of account
                    double riskAmount = accountSize * riskPercentage;
                    int contracts = (int)Math.Floor(riskAmount / riskPerContract);
                    
                    // Ensure we're trading at least 1 contract and not exceeding scaling plan
                    contracts = Math.Max(1, Math.Min(contracts, GetMaxContractsFromScalingPlan()));
                    
                    // Set stop loss and profit target
                    double profitTarget = Close[0] - (stopPrice - Close[0]) * TargetRiskMultiple; // 1.5:1 reward/risk
                    
                    // Entry with stop and target
                    EnterShort(contracts, "Short Entry");
                    SetStopLoss(CalculationMode.Price, stopPrice);
                    SetProfitTarget(CalculationMode.Price, profitTarget);
                    
                    Print("Short Entry - Contracts: " + contracts + 
                          ", Entry: " + Close[0] + 
                          ", Stop: " + stopPrice + 
                          ", Target: " + profitTarget);
                }
            }
            // Manage existing positions - trail stop after 1:1 reward is achieved
            else
            {
                // Implementation for trailing stops would go here
                // This requires more complex logic that tracks the position's entry price
                // and current price to determine when to adjust the stop
            }
        }
        
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            // Track profit/loss for the day
            if (execution.Order.OrderState == OrderState.Filled || execution.Order.OrderState == OrderState.PartFilled)
            {
                // Get the trade P&L (in a real implementation you'd need to calculate this based on execution details)
                double tradePnL = 0;
                
                // For filled orders, you can estimate the P&L based on the price difference
                // This is simplified and would need proper implementation in real code
                if (execution.Order.OrderAction == OrderAction.Buy)
                {
                    // For a buy, estimate P&L as the difference between current price and order price
                    // multiplied by the quantity and point value
                    tradePnL = (Close[0] - price) * quantity * DollarsPerPoint; // 2 is the point value for MNQ
                }
                else if (execution.Order.OrderAction == OrderAction.Sell)
                {
                    // For a sell, estimate P&L as the difference between order price and current price
                    // multiplied by the quantity and point value
                    tradePnL = (price - Close[0]) * quantity * DollarsPerPoint; // 2 is the point value for MNQ
                }
                
                dailyProfit += tradePnL;
                totalProfit += tradePnL;
                
                // Update largest daily profit
                if (dailyProfit > largestDailyProfit)
                    largestDailyProfit = dailyProfit;
                
                // Check consistency ratio for TopStep requirement
                if (largestDailyProfit > 0 && totalProfit > 0)
                {
                    double ratio = largestDailyProfit / totalProfit;
                    Print("Consistency ratio: " + ratio.ToString("0.00"));
                    
                    // If approaching consistency limit, consider reducing position size
                    if (ratio > consistencyRatio)
                        Print("WARNING: Approaching consistency limit, consider reducing position size");
                }
                
                // Print daily performance
                Print("Daily P&L: $" + dailyProfit.ToString("0.00") + 
                      ", Total P&L: $" + totalProfit.ToString("0.00") + 
                      ", Daily Loss Limit: $" + dailyLossLimit.ToString("0.00"));
            }
        }
        
        // Utility method to get max contracts based on account size (simulating TopStep scaling plan)
        private int GetMaxContractsFromScalingPlan()
        {
            // Simplified scaling plan - in real implementation, this would follow TopStep's rules
            // For MNQ, a common scale is:
            // < $50,000: max 5 contracts
            // $50,000-$100,000: max 10 contracts
            // > $100,000: max 20 contracts
            
            if (accountSize + totalProfit < MiddleTierEquityThreshold)
                return LowerTierMaxContracts;
            else if (accountSize + totalProfit < UpperTierEquityThreshold)
                return MiddleTierMaxContracts;
            else
                return UpperTierMaxContracts;
        }
        
        #region Properties
        [NinjaScriptProperty]
        [DisplayName("Fast EMA Period")]
        [Description("Period for fast EMA")]
        [Category("Parameters")]
        [DefaultValue(10)]
        public int FastEmaPeriod { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("Medium EMA Period")]
        [Description("Period for medium EMA")]
        [Category("Parameters")]
        [DefaultValue(20)]
        public int MediumEmaPeriod { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("Slow EMA Period")]
        [Description("Period for slow EMA")]
        [Category("Parameters")]
        [DefaultValue(50)]
        public int SlowEmaPeriod { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("RSI Period")]
        [Description("Period for RSI calculation")]
        [Category("Parameters")]
        [DefaultValue(14)]
        public int RsiPeriod { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("Bollinger Period")]
        [Description("Period for Bollinger Bands")]
        [Category("Parameters")]
        [DefaultValue(20)]
        public int BollingerPeriod { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("Bollinger Deviation")]
        [Description("Standard deviation for Bollinger Bands")]
        [Category("Parameters")]
        [DefaultValue(2.0)]
        public double BollingerDeviation { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("Start Time")]
        [Description("Session start time")]
        [Category("Time")]
        public DateTime StartTime { get; set; }
        
        [NinjaScriptProperty]
        [DisplayName("End Time")]
        [Description("Session end time")]
        [Category("Time")]
        public DateTime EndTime { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RsiSmoothing", Order = 1, GroupName = "0. Optimized version")]
        public int RsiSmoothing { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "LongRsiThreshold", Order = 2, GroupName = "0. Optimized version")]
        public int LongRsiThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "ShortRsiThreshold", Order = 3, GroupName = "0. Optimized version")]
        public int ShortRsiThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "PriceMomentumLookback", Order = 4, GroupName = "0. Optimized version")]
        public int PriceMomentumLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "VolumeLookback", Order = 5, GroupName = "0. Optimized version")]
        public int VolumeLookback { get; set; }

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "StopLookback", Order = 6, GroupName = "0. Optimized version")]
        public int StopLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "TargetRiskMultiple", Order = 7, GroupName = "0. Optimized version")]
        public double TargetRiskMultiple { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DailyLossCutoffFraction", Order = 8, GroupName = "0. Optimized version")]
        public double DailyLossCutoffFraction { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LowerTierMaxContracts", Order = 9, GroupName = "0. Optimized version")]
        public int LowerTierMaxContracts { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MiddleTierMaxContracts", Order = 10, GroupName = "0. Optimized version")]
        public int MiddleTierMaxContracts { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "UpperTierMaxContracts", Order = 11, GroupName = "0. Optimized version")]
        public int UpperTierMaxContracts { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "DollarsPerPoint", Order = 12, GroupName = "0. Optimized version")]
        public double DollarsPerPoint { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MiddleTierEquityThreshold", Order = 13, GroupName = "0. Optimized version")]
        public int MiddleTierEquityThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "UpperTierEquityThreshold", Order = 14, GroupName = "0. Optimized version")]
        public int UpperTierEquityThreshold { get; set; }
        #endregion
    }
}