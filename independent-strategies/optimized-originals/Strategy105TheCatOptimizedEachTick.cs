// ---- EACH-TICK VARIANT: THE AUTHOR'S SETTINGS STAND (2026-12-02; no searched set passed the rule written before the search) ----
// The author's class acts inside the bar (Calculate.OnEachTick); this variant keeps that mode. Its settings were searched on the tick
// history (NQ from 2025-11-21, ES to 2026-11-13) with a simulator of the class, so they rest on about twelve months.
// Chart on NQ: 1-minute bars, the defaults of this class (MNQ: the same; README.md shows what the micro's own ticks give).
// Chart on ES: 1-minute bars, and set EntryOffsetTicks = 1, MinChannelWidthTicks = 2, TargetUpdateTicks = 1, StopUpdateTicks = 1 (MES: the same).
// MaxEntriesPerBar (0 = no limit, the author's behaviour) was added; nothing else of the author's rules is changed, but for one safety setting (ExitWhenStopIsPassed, on by default): where the class would move a stop to a price the market has already passed, it closes the position at the market.
// The bar-close variant is Strategy105TheCatOptimized.cs; how both were made: README.md beside this file.
// Each-tick study variant of Strategy105TheCat with an optional limit on entry submissions per primary bar.
// ExitWhenStopIsPassed is on by default and checks a new or amended stop against the current bid/ask.
// A passed stop retires working ladder and exit orders, then closes the remaining position at market once.
// Description = "Each-tick version of the author's open-source ATS class Strategy105TheCat (Strategy 105; the author's documented settings)."
// Reference: boxsrc/Strategies/ATS/Strategy105/Strategy105TheCat.cs
// Archive: downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Strategy105TheCat.cs
// New settings and the reference expressions they parameterize:
//   AtrPeriod (the author's literal: 14) replaces the literal in (ATR(14))
//   VolatilityAveragePeriod (the author's literal: 20) replaces the literal in (SMA(atr, 20))
//   MinChannelWidthTicks (the author's literal: 10) replaces the literal in (channelWidth < tickSize * 10)
//   MaxTrendDistanceWidths (the author's literal: 2) replaces the literal in (distanceToMA > channelWidth * 2)
//   SecondScaleDistanceMultiplier (the author's literal: 2) replaces the literal in (2 * scaleDistance)
//   ThirdScaleDistanceMultiplier (the author's literal: 3) replaces the literal in (3 * scaleDistance)
//   TargetUpdateTicks (the author's literal: 2) replaces the literal in (Math.Abs(targetPrice - currentTargetPrice) >= tickSize * 2)
//   StopUpdateTicks (the author's literal: 2) replaces the literal in (Math.Abs(stopPrice - currentStopPrice) >= tickSize * 2)

#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.Strategies;
#endregion

// =====================================================================================
// Channel Mean Reversion Strategy - Optimized for Win Rate
// =====================================================================================

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy105TheCatOptimizedEachTick : Strategy
    {
        #region Parameters
        
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VolatilityAveragePeriod", Order = 2, GroupName = "0. Optimized version")]
        public int VolatilityAveragePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinChannelWidthTicks", Order = 3, GroupName = "0. Optimized version")]
        public int MinChannelWidthTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxTrendDistanceWidths", Order = 4, GroupName = "0. Optimized version")]
        public int MaxTrendDistanceWidths { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SecondScaleDistanceMultiplier", Order = 5, GroupName = "0. Optimized version")]
        public int SecondScaleDistanceMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ThirdScaleDistanceMultiplier", Order = 6, GroupName = "0. Optimized version")]
        public int ThirdScaleDistanceMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TargetUpdateTicks", Order = 7, GroupName = "0. Optimized version")]
        public int TargetUpdateTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopUpdateTicks", Order = 8, GroupName = "0. Optimized version")]
        public int StopUpdateTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxEntriesPerBar", Order = 9, GroupName = "0. Optimized version")]
        public int MaxEntriesPerBar { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ExitWhenStopIsPassed", Order = 10, GroupName = "0. Optimized version")]
        public bool ExitWhenStopIsPassed { get; set; }

        // ============= CHANNEL SETTINGS =============
        [NinjaScriptProperty]
        [Display(Name="Channel Type", Description="Type of channel to use", Order=1, GroupName="1. Channel Settings")]
        public ChannelType SelectedChannelType { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 200)]
        [Display(Name="Channel Period", Description="Lookback period for channel calculation", Order=2, GroupName="1. Channel Settings")]
        public int ChannelPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.5, 5.0)]
        [Display(Name="Channel Multiplier", Description="Multiplier for ATR/StdDev based channels (Keltner/Bollinger)", Order=3, GroupName="1. Channel Settings")]
        public double ChannelMultiplier { get; set; }
        
        // ============= ENTRY SETTINGS =============
        [NinjaScriptProperty]
        [Range(0, 20)]
        [Display(Name="Entry Offset (ticks)", Description="Offset from channel boundary for limit orders", Order=1, GroupName="2. Entry Settings")]
        public int EntryOffsetTicks { get; set; }
        
        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name="Min Distance to Middle (%)", Description="Minimum distance from middle to place entry (0-100%)", Order=2, GroupName="2. Entry Settings")]
        public double MinDistanceToMiddlePct { get; set; }
        
        // ============= SCALING SETTINGS =============
        [NinjaScriptProperty]
        [Range(1, 5)]
        [Display(Name="Base Quantity", Description="Base contract quantity for first entry", Order=1, GroupName="3. Position Scaling")]
        public int BaseQuantity { get; set; }
        
        [NinjaScriptProperty]
        [Range(0, 3)]
        [Display(Name="Number of Scale Levels", Description="Additional scaling entries (0-3)", Order=2, GroupName="3. Position Scaling")]
        public int ScaleLevels { get; set; }
        
        [NinjaScriptProperty]
        [Range(1.0, 5.0)]
        [Display(Name="Scale Quantity Multiplier", Description="Multiply quantity at each scale level", Order=3, GroupName="3. Position Scaling")]
        public double ScaleQtyMultiplier { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 100)]
        [Display(Name="Scale Distance (%)", Description="Distance between scale levels as % of channel width", Order=4, GroupName="3. Position Scaling")]
        public double ScaleDistancePct { get; set; }
        
        // ============= RISK MANAGEMENT =============
        [NinjaScriptProperty]
        [Display(Name="Stop Loss Type", Description="Type of stop loss to use", Order=1, GroupName="4. Risk Management")]
        public StopLossType SelectedStopType { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.1, 10.0)]
        [Display(Name="Stop Loss Multiplier", Description="Multiplier for ATR/Channel based stops", Order=2, GroupName="4. Risk Management")]
        public double StopLossMultiplier { get; set; }
        
        [NinjaScriptProperty]
        [Range(10, 500)]
        [Display(Name="Fixed Stop (ticks)", Description="Fixed stop distance in ticks", Order=3, GroupName="4. Risk Management")]
        public int FixedStopTicks { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name="Use Trailing Stop", Description="Enable trailing stop once in profit", Order=4, GroupName="4. Risk Management")]
        public bool UseTrailingStop { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.5, 5.0)]
        [Display(Name="Trail Trigger (x ATR)", Description="Profit in ATR to activate trailing", Order=5, GroupName="4. Risk Management")]
        public double TrailTriggerATR { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.5, 5.0)]
        [Display(Name="Trail Distance (x ATR)", Description="Trailing stop distance in ATR", Order=6, GroupName="4. Risk Management")]
        public double TrailDistanceATR { get; set; }
        
        // ============= TARGET SETTINGS =============
        [NinjaScriptProperty]
        [Display(Name="Target Type", Description="Where to place profit target", Order=1, GroupName="5. Profit Target")]
        public TargetType SelectedTargetType { get; set; }
        
        [NinjaScriptProperty]
        [Range(-20, 20)]
        [Display(Name="Target Offset (ticks)", Description="Offset from target level", Order=2, GroupName="5. Profit Target")]
        public int TargetOffsetTicks { get; set; }
        
        [NinjaScriptProperty]
        [Range(10, 100)]
        [Display(Name="Partial Target (%)", Description="Percentage to exit at middle", Order=3, GroupName="5. Profit Target")]
        public double PartialTargetPct { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name="Use Partial Targets", Description="Take partial profit at middle, rest at opposite", Order=4, GroupName="5. Profit Target")]
        public bool UsePartialTargets { get; set; }
        
        // ============= FILTERS =============
        [NinjaScriptProperty]
        [Display(Name="Use Trend Filter", Description="Only trade in direction of trend", Order=1, GroupName="6. Filters")]
        public bool UseTrendFilter { get; set; }
        
        [NinjaScriptProperty]
        [Range(20, 200)]
        [Display(Name="Trend MA Period", Description="Moving average period for trend", Order=2, GroupName="6. Filters")]
        public int TrendMAPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name="Use Volatility Filter", Description="Only trade when volatility is sufficient", Order=3, GroupName="6. Filters")]
        public bool UseVolatilityFilter { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.1, 5.0)]
        [Display(Name="Min ATR Multiplier", Description="Minimum ATR as multiple of average", Order=4, GroupName="6. Filters")]
        public double MinATRMultiplier { get; set; }
        
        // ============= ADVANCED =============
        [NinjaScriptProperty]
        [Display(Name="Verbose Logging", Description="Enable detailed debug logs", Order=1, GroupName="7. Advanced")]
        public bool VerboseLogging { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name="Use Tick Series", Description="Add tick series for intrabar order management", Order=2, GroupName="7. Advanced")]
        public bool UseTickSeries { get; set; }
        
        #endregion
        
        #region Fields
        
        // Indicators
        private DonchianChannel donchian;
        private Bollinger bollinger;
        private KeltnerChannel keltner;
        private SMA sma;
        private EMA emaFast;
        private EMA emaSlow;
        private ATR atr;
        private SMA atrMA;
        
        // Channel values
        private double upperChannel;
        private double middleChannel;
        private double lowerChannel;
        private double channelWidth;
        
        // Order management
        private Order primaryTarget;
        private Order secondaryTarget;
        private Order stopLoss;
        private double currentStopPrice = double.NaN;
        private double currentTargetPrice = double.NaN;
        private bool trailingActive = false;
        
        private const string PassedStopSignal = "PassedStop";
        private sealed class TrackedOrder
        {
            public OrderState State = OrderState.Initialized;
            public int Filled;
            public int Executed;
            public bool CancelRequested;
        }
        private readonly Dictionary<Order, TrackedOrder> passedStopOrders = new Dictionary<Order, TrackedOrder>();
        private volatile bool passedStopPending;
        private bool servicingPassedStop;
        private bool passedStopMarketSubmitted;

        private int entriesThisBar;

        // Position tracking
        private MarketPosition lastPosition = MarketPosition.Flat;
        private int lastPositionQty = 0;
        private double entryPrice = 0;
        
        // State
        private double tickSize;
        private bool isRealtime = false;
        
        #endregion
        
        #region Enums
        
        public enum ChannelType
        {
            Donchian,
            Bollinger,
            Keltner,
            LinearRegression
        }
        
        public enum StopLossType
        {
            ATRBased,
            ChannelBased,
            FixedTicks,
            OppositeChannelEdge
        }
        
        public enum TargetType
        {
            ChannelMiddle,
            OppositeChannelEdge,
            ATRTarget
        }
        
        #endregion
        
        #region State Management
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy105TheCatOptimizedEachTick";
                Description = "Each-tick version of the author's open-source ATS class Strategy105TheCat (Strategy 105; the author's documented settings).";
                Calculate = Calculate.OnEachTick;
                EntriesPerDirection = 10;
                EntryHandling = EntryHandling.AllEntries;
                IsUnmanaged = false;
                BarsRequiredToTrade = 50;
                StopTargetHandling = StopTargetHandling.ByStrategyPosition;
                
                // Default parameters optimized for NQ 1-minute
                SelectedChannelType = ChannelType.Keltner;
                ChannelPeriod = 20;
                ChannelMultiplier = 2.0;
                
                EntryOffsetTicks = 2;
                MinDistanceToMiddlePct = 30.0;
                
                BaseQuantity = 1;
                ScaleLevels = 2;
                ScaleQtyMultiplier = 1.5;
                ScaleDistancePct = 20.0;
                
                SelectedStopType = StopLossType.ChannelBased;
                StopLossMultiplier = 1.5;
                FixedStopTicks = 50;
                UseTrailingStop = true;
                TrailTriggerATR = 2.0;
                TrailDistanceATR = 1.5;
                
                SelectedTargetType = TargetType.ChannelMiddle;
                TargetOffsetTicks = 0;
                PartialTargetPct = 50.0;
                UsePartialTargets = true;
                
                UseTrendFilter = false;
                TrendMAPeriod = 50;
                UseVolatilityFilter = false;
                MinATRMultiplier = 0.8;
                
                VerboseLogging = false;
                UseTickSeries = false;

                AtrPeriod = 14;
                VolatilityAveragePeriod = 20;
                MinChannelWidthTicks = 10;
                MaxTrendDistanceWidths = 2;
                SecondScaleDistanceMultiplier = 2;
                ThirdScaleDistanceMultiplier = 3;
                TargetUpdateTicks = 2;
                StopUpdateTicks = 2;
                ExitWhenStopIsPassed = true;
                MaxEntriesPerBar = 0;
                // ---- OPTIMIZED DEFAULTS (each-tick variant: the author's documented settings (2026-12-02; no searched set passed the rule written before the search)). The lines above are the values this class started from. ----
                SelectedChannelType = ChannelType.LinearRegression; ChannelPeriod = 30; ChannelMultiplier = 5; MinDistanceToMiddlePct = 63;
                SelectedStopType = StopLossType.ATRBased; StopLossMultiplier = 3.9; TrailDistanceATR = 3; SelectedTargetType = TargetType.OppositeChannelEdge;
                PartialTargetPct = 56;
            }
            else if (State == State.Configure)
            {
                if (UseTickSeries)
                    AddDataSeries(BarsPeriodType.Tick, 1);
            }
            else if (State == State.DataLoaded)
            {
                // Initialize indicators
                donchian = DonchianChannel(ChannelPeriod);
                bollinger = Bollinger(ChannelMultiplier, ChannelPeriod);
                keltner = KeltnerChannel(ChannelMultiplier, ChannelPeriod);
                sma = SMA(ChannelPeriod);
                emaFast = EMA(ChannelPeriod);
                emaSlow = EMA(TrendMAPeriod);
                atr = ATR(AtrPeriod);
                atrMA = SMA(atr, VolatilityAveragePeriod);
                
                tickSize = Instrument.MasterInstrument.TickSize;
            }
            else if (State == State.Transition)
            {
                isRealtime = false;
                ResetState();
            }
            else if (State == State.Realtime)
            {
                if (ExitWhenStopIsPassed)
                    MapPassedStopOrdersToRealtime();
                isRealtime = true;
            }
        }
        
        private void ResetState()
        {
            lastPosition = MarketPosition.Flat;
            lastPositionQty = 0;
            entryPrice = 0;
            primaryTarget = null;
            secondaryTarget = null;
            stopLoss = null;
            currentStopPrice = double.NaN;
            currentTargetPrice = double.NaN;
            trailingActive = false;
        }
        
        #endregion
        
        #region Order Tracking
        
        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice, int quantity, 
            int filled, double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error, string nativeError)
        {
            if (order == null) return;
            
            if (ExitWhenStopIsPassed)
                TrackPassedStopOrder(order, orderState, filled, 0, error != ErrorCode.NoError);

            // Track our managed orders
            if (order.Name == "PT1")
                primaryTarget = order;
            else if (order.Name == "PT2")
                secondaryTarget = order;
            else if (order.Name == "SL")
                stopLoss = order;
            
            // Clean up filled/cancelled orders
            if (orderState == OrderState.Filled || orderState == OrderState.Cancelled || orderState == OrderState.Rejected)
            {
                if (order == primaryTarget) primaryTarget = null;
                if (order == secondaryTarget) secondaryTarget = null;
                if (order == stopLoss) stopLoss = null;
            }
        }
        
        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity, 
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (execution.Order == null) return;
            
            if (ExitWhenStopIsPassed)
                TrackPassedStopOrder(execution.Order, null, 0, quantity, false);

            // Track entry price
            if (execution.Order.Name.StartsWith("L") || execution.Order.Name.StartsWith("S"))
            {
                if (execution.Order.OrderState == OrderState.Filled)
                {
                    entryPrice = Position.AveragePrice;
                    trailingActive = false;
                    
                    if (VerboseLogging)
                        Print(string.Format("{0} Entry filled: {1} @ {2:F2}", Time[0], execution.Order.Name, price));
                }
            }
        }
        
        #endregion
        
        #region OnBarUpdate
        
        protected override void OnBarUpdate()
        {
            if (BarsInProgress == 0 && IsFirstTickOfBar)
                entriesThisBar = 0;

            if (ExitWhenStopIsPassed && passedStopPending)
            {
                ServicePassedStopExit();
                if (passedStopPending)
                    return;
            }

            // Handle auxiliary tick series
            if (BarsInProgress == 1)
            {
                if (CurrentBars[0] >= BarsRequiredToTrade)
                    ManageActivePosition(false);
                return;
            }
            
            // Wait for enough bars
            int minBars = Math.Max(BarsRequiredToTrade, Math.Max(ChannelPeriod, TrendMAPeriod));
            if (CurrentBars[0] < minBars) return;
            
            // Update channel values
            UpdateChannelValues();
            
            // Check if position changed
            bool positionChanged = (Position.MarketPosition != lastPosition) || (Position.Quantity != lastPositionQty);
            
            // Manage active positions
            ManageActivePosition(positionChanged);
            
            // Place new entries on first tick when flat
            if (IsFirstTickOfBar && Position.MarketPosition == MarketPosition.Flat)
            {
                if (PassesFilters())
                    PlaceEntryOrders();
            }
            
            // Update state
            lastPosition = Position.MarketPosition;
            lastPositionQty = Position.Quantity;
        }
        
        #endregion
        
        #region Channel Calculations
        
        private void UpdateChannelValues()
        {
            switch (SelectedChannelType)
            {
                case ChannelType.Donchian:
                    upperChannel = donchian.Upper[0];
                    lowerChannel = donchian.Lower[0];
                    middleChannel = (upperChannel + lowerChannel) / 2.0;
                    break;
                    
                case ChannelType.Bollinger:
                    upperChannel = bollinger.Upper[0];
                    lowerChannel = bollinger.Lower[0];
                    middleChannel = bollinger.Middle[0];
                    break;
                    
                case ChannelType.Keltner:
                    upperChannel = keltner.Upper[0];
                    lowerChannel = keltner.Lower[0];
                    middleChannel = (upperChannel + lowerChannel) / 2.0;
                    break;
                    
                case ChannelType.LinearRegression:
                    // Use SMA as approximation for middle, calculate upper/lower from ATR
                    middleChannel = sma[0];
                    double atrVal = atr[0] * ChannelMultiplier;
                    upperChannel = middleChannel + atrVal;
                    lowerChannel = middleChannel - atrVal;
                    break;
            }
            
            channelWidth = upperChannel - lowerChannel;
        }
        
        #endregion
        
        #region Filters
        
        private bool PassesFilters()
        {
            // Validate channel
            if (double.IsNaN(upperChannel) || double.IsNaN(lowerChannel) || double.IsNaN(middleChannel))
                return false;
            
            if (channelWidth < tickSize * MinChannelWidthTicks)
                return false;
            
            // Trend filter
            if (UseTrendFilter)
            {
                double trendMA = emaSlow[0];
                if (double.IsNaN(trendMA))
                    return false;
                
                // For mean reversion, we want price away from trend
                // Allow both long and short if not too far from MA
                double distanceToMA = Math.Abs(Close[0] - trendMA);
                if (distanceToMA > channelWidth * MaxTrendDistanceWidths)
                    return false;
            }
            
            // Volatility filter
            if (UseVolatilityFilter)
            {
                double currentATR = atr[0];
                double avgATR = atrMA[0];
                
                if (double.IsNaN(currentATR) || double.IsNaN(avgATR) || avgATR == 0)
                    return false;
                
                if (currentATR < avgATR * MinATRMultiplier)
                    return false;
            }
            
            return true;
        }
        
        #endregion
        
        #region Entry Logic
        
        private bool TryCountEntry(MarketPosition direction)
        {
            if (ExitWhenStopIsPassed && passedStopPending)
                return false;
            if (MaxEntriesPerBar == 0)
                return true;
            if (entriesThisBar >= MaxEntriesPerBar)
                return false;
            if (Position.MarketPosition != direction)
                entriesThisBar++;
            return true;
        }

        private void PlaceEntryOrders()
        {
            double currentPrice = Close[0];
            
            // Calculate minimum distance from middle
            double minDistance = channelWidth * (MinDistanceToMiddlePct / 100.0);
            double distanceToMiddle = Math.Abs(currentPrice - middleChannel);
            
            // Determine bias based on position relative to middle
            bool biasLong = currentPrice < middleChannel && (middleChannel - currentPrice) >= minDistance;
            bool biasShort = currentPrice > middleChannel && (currentPrice - middleChannel) >= minDistance;
            
            if (!biasLong && !biasShort)
                return;
            
            // Calculate quantities for scaling
            int qty1 = BaseQuantity;
            int qty2 = Math.Max(1, (int)Math.Round(BaseQuantity * ScaleQtyMultiplier));
            int qty3 = Math.Max(1, (int)Math.Round(BaseQuantity * Math.Pow(ScaleQtyMultiplier, 2)));
            int qty4 = Math.Max(1, (int)Math.Round(BaseQuantity * Math.Pow(ScaleQtyMultiplier, 3)));
            
            // Calculate scale distance
            double scaleDistance = channelWidth * (ScaleDistancePct / 100.0);
            
            if (biasLong)
            {
                // Entry 1: At lower channel
                double entry1 = RoundToTick(lowerChannel - EntryOffsetTicks * tickSize);
                entry1 = Math.Max(tickSize, entry1);
                if (TryCountEntry(MarketPosition.Long))
                    EnterLongLimit(0, false, qty1, entry1, "L1");
                
                if (ScaleLevels >= 1)
                {
                    double entry2 = RoundToTick(entry1 - scaleDistance);
                    entry2 = Math.Max(tickSize, entry2);
                    if (TryCountEntry(MarketPosition.Long))
                        EnterLongLimit(0, false, qty2, entry2, "L2");
                }
                
                if (ScaleLevels >= 2)
                {
                    double entry3 = RoundToTick(entry1 - SecondScaleDistanceMultiplier * scaleDistance);
                    entry3 = Math.Max(tickSize, entry3);
                    if (TryCountEntry(MarketPosition.Long))
                        EnterLongLimit(0, false, qty3, entry3, "L3");
                }
                
                if (ScaleLevels >= 3)
                {
                    double entry4 = RoundToTick(entry1 - ThirdScaleDistanceMultiplier * scaleDistance);
                    entry4 = Math.Max(tickSize, entry4);
                    if (TryCountEntry(MarketPosition.Long))
                        EnterLongLimit(0, false, qty4, entry4, "L4");
                }
                
                if (VerboseLogging)
                    Print(string.Format("{0} Placing LONG entries at lower channel: {1:F2}", Time[0], entry1));
            }
            else if (biasShort)
            {
                // Entry 1: At upper channel
                double entry1 = RoundToTick(upperChannel + EntryOffsetTicks * tickSize);
                if (TryCountEntry(MarketPosition.Short))
                    EnterShortLimit(0, false, qty1, entry1, "S1");
                
                if (ScaleLevels >= 1)
                {
                    double entry2 = RoundToTick(entry1 + scaleDistance);
                    if (TryCountEntry(MarketPosition.Short))
                        EnterShortLimit(0, false, qty2, entry2, "S2");
                }
                
                if (ScaleLevels >= 2)
                {
                    double entry3 = RoundToTick(entry1 + SecondScaleDistanceMultiplier * scaleDistance);
                    if (TryCountEntry(MarketPosition.Short))
                        EnterShortLimit(0, false, qty3, entry3, "S3");
                }
                
                if (ScaleLevels >= 3)
                {
                    double entry4 = RoundToTick(entry1 + ThirdScaleDistanceMultiplier * scaleDistance);
                    if (TryCountEntry(MarketPosition.Short))
                        EnterShortLimit(0, false, qty4, entry4, "S4");
                }
                
                if (VerboseLogging)
                    Print(string.Format("{0} Placing SHORT entries at upper channel: {1:F2}", Time[0], entry1));
            }
        }
        
        #endregion
        
        #region Position Management
        
        private void ManageActivePosition(bool forceUpdate)
        {
            // Exit if flat
            if (Position.MarketPosition == MarketPosition.Flat || Position.Quantity <= 0)
            {
                CancelAllOrders();
                trailingActive = false;
                return;
            }
            
            // Calculate target
            double targetPrice = CalculateTargetPrice();
            
            // Calculate stop
            double stopPrice = CalculateStopPrice();
            
            // Check if we need to update
            bool shouldUpdate = forceUpdate || IsFirstTickOfBar ||
                               Math.Abs(targetPrice - currentTargetPrice) >= tickSize * TargetUpdateTicks ||
                               Math.Abs(stopPrice - currentStopPrice) >= tickSize * StopUpdateTicks;
            
            if (!shouldUpdate) return;
            
            if (ExitWhenStopIsPassed && BeginPassedStopExit(stopPrice))
                return;

            // Update/create targets
            if (UsePartialTargets && ScaleLevels > 0)
            {
                int partialQty = Math.Max(1, (int)Math.Round(Position.Quantity * PartialTargetPct / 100.0));
                int remainingQty = Position.Quantity - partialQty;
                
                // Primary target at middle
                if (primaryTarget == null)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        ExitLongLimit(0, true, partialQty, targetPrice, "PT1", null);
                    else
                        ExitShortLimit(0, true, partialQty, targetPrice, "PT1", null);
                }
                else if (primaryTarget.LimitPrice != targetPrice || primaryTarget.Quantity != partialQty)
                {
                    ChangeOrder(primaryTarget, partialQty, targetPrice, 0);
                }
                
                // Secondary target at opposite channel
                double secondaryTarget = Position.MarketPosition == MarketPosition.Long ? 
                    RoundToTick(upperChannel + TargetOffsetTicks * tickSize) : 
                    RoundToTick(lowerChannel - TargetOffsetTicks * tickSize);
                
                if (this.secondaryTarget == null && remainingQty > 0)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        ExitLongLimit(0, true, remainingQty, secondaryTarget, "PT2", null);
                    else
                        ExitShortLimit(0, true, remainingQty, secondaryTarget, "PT2", null);
                }
            }
            else
            {
                // Single target
                if (primaryTarget == null)
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        ExitLongLimit(0, true, Position.Quantity, targetPrice, "PT1", null);
                    else
                        ExitShortLimit(0, true, Position.Quantity, targetPrice, "PT1", null);
                }
                else if (primaryTarget.LimitPrice != targetPrice || primaryTarget.Quantity != Position.Quantity)
                {
                    ChangeOrder(primaryTarget, Position.Quantity, targetPrice, 0);
                }
            }
            
            // Target submissions can produce synchronous executions or a new quote.
            if (ExitWhenStopIsPassed && BeginPassedStopExit(stopPrice))
                return;

            // Update/create stop loss
            if (stopLoss == null)
            {
                if (Position.MarketPosition == MarketPosition.Long)
                    ExitLongStopMarket(0, true, Position.Quantity, stopPrice, "SL", null);
                else
                    ExitShortStopMarket(0, true, Position.Quantity, stopPrice, "SL", null);
            }
            else if (stopLoss.StopPrice != stopPrice || stopLoss.Quantity != Position.Quantity)
            {
                ChangeOrder(stopLoss, Position.Quantity, 0, stopPrice);
            }
            
            currentTargetPrice = targetPrice;
            currentStopPrice = stopPrice;
        }
        
        private bool BeginPassedStopExit(double stopPrice)
        {
            MarketPosition side = Position.MarketPosition;
            if (passedStopPending || side == MarketPosition.Flat)
                return true;
            if (stopLoss != null && stopLoss.StopPrice == stopPrice && stopLoss.Quantity == Position.Quantity)
                return false;

            // CalculateStopPrice already rounded the proposed price to the instrument's tick.
            double quote = side == MarketPosition.Long ? GetCurrentBid(0) : GetCurrentAsk(0);
            bool passed = side == MarketPosition.Long ? stopPrice >= quote : stopPrice <= quote;
            if (quote == 0 || !passed)
                return false;

            passedStopPending = true;
            ServicePassedStopExit();
            return true;
        }

        private void TrackPassedStopOrder(Order order, OrderState? state, int filled, int executionQty, bool orderError)
        {
            lock (passedStopOrders)
            {
                TrackedOrder tracked;
                if (!passedStopOrders.TryGetValue(order, out tracked))
                {
                    tracked = new TrackedOrder();
                    passedStopOrders.Add(order, tracked);
                }
                if (state.HasValue)
                {
                    tracked.State = state.Value;
                    tracked.Filled = filled;
                    if (orderError)
                        tracked.CancelRequested = false;
                }
                tracked.Executed += executionQty;
                // A terminal order update can precede the execution that changes Position.
                if ((tracked.State == OrderState.Filled || tracked.State == OrderState.Cancelled ||
                     tracked.State == OrderState.Rejected) && tracked.Executed >= tracked.Filled)
                {
                    passedStopOrders.Remove(order);
                    if (order.Name == PassedStopSignal)
                        passedStopMarketSubmitted = false;
                }
            }
            if (passedStopPending)
                TriggerCustomEvent(ignored => ServicePassedStopExit(), null);
        }

        private void MapPassedStopOrdersToRealtime()
        {
            lock (passedStopOrders)
            {
                foreach (var item in new List<KeyValuePair<Order, TrackedOrder>>(passedStopOrders))
                {
                    if (!item.Key.IsBacktestOrder)
                        continue;
                    Order live = GetRealtimeOrder(item.Key);
                    passedStopOrders.Remove(item.Key);
                    if (live != null && !passedStopOrders.ContainsKey(live))
                        passedStopOrders.Add(live, item.Value);
                    if (live == null && item.Key.Name == PassedStopSignal)
                        passedStopMarketSubmitted = false;
                }
            }
        }

        private bool CanCancelForPassedStop(OrderState state)
        {
            return state == OrderState.Accepted || state == OrderState.Working ||
                   state == OrderState.PartFilled || state == OrderState.TriggerPending;
        }

        private void ServicePassedStopExit()
        {
            lock (passedStopOrders)
            {
                if (!passedStopPending || servicingPassedStop)
                    return;
                servicingPassedStop = true;
            }
            try
            {
                // This strategy's non-market orders are its L/S rungs, PT1, PT2 and SL.
                // Leave a working market exit (including a session close) to finish.
                List<Order> orders;
                lock (passedStopOrders)
                    orders = new List<Order>(passedStopOrders.Keys);
                foreach (Order order in orders)
                {
                    lock (passedStopOrders)
                    {
                        TrackedOrder tracked;
                        if (!passedStopOrders.TryGetValue(order, out tracked) || tracked.CancelRequested ||
                            order.OrderType == OrderType.Market || !CanCancelForPassedStop(tracked.State) ||
                            !CanCancelForPassedStop(order.OrderState))
                            continue;
                        tracked.CancelRequested = true;
                    }
                    CancelOrder(order);
                }

                MarketPosition side;
                int remaining;
                lock (passedStopOrders)
                {
                    if (passedStopOrders.Count != 0 || passedStopMarketSubmitted)
                        return;
                    side = Position.MarketPosition;
                    remaining = Position.Quantity;
                    if (side == MarketPosition.Flat || remaining == 0)
                    {
                        passedStopPending = false;
                        return;
                    }
                    passedStopMarketSubmitted = true;
                }

                // Empty fromEntrySignal covers all filled rungs, including fills during cancellation.
                Order exit = side == MarketPosition.Long
                    ? ExitLong(0, remaining, PassedStopSignal, string.Empty)
                    : ExitShort(0, remaining, PassedStopSignal, string.Empty);
                if (exit == null)
                {
                    lock (passedStopOrders)
                        passedStopMarketSubmitted = false;
                }
            }
            finally
            {
                lock (passedStopOrders)
                    servicingPassedStop = false;
            }
        }

        private double CalculateTargetPrice()
        {
            double target = 0;
            
            switch (SelectedTargetType)
            {
                case TargetType.ChannelMiddle:
                    target = middleChannel;
                    break;
                    
                case TargetType.OppositeChannelEdge:
                    target = Position.MarketPosition == MarketPosition.Long ? upperChannel : lowerChannel;
                    break;
                    
                case TargetType.ATRTarget:
                    double atrTarget = atr[0] * ChannelMultiplier;
                    target = Position.MarketPosition == MarketPosition.Long ? 
                        entryPrice + atrTarget : entryPrice - atrTarget;
                    break;
            }
            
            // Apply offset
            if (Position.MarketPosition == MarketPosition.Long)
                target -= TargetOffsetTicks * tickSize;
            else
                target += TargetOffsetTicks * tickSize;
            
            return RoundToTick(target);
        }
        
        private double CalculateStopPrice()
        {
            double stop = 0;
            double atrValue = atr[0];
            
            // Handle trailing stop
            if (UseTrailingStop && !trailingActive)
            {
                double profitDistance = Position.MarketPosition == MarketPosition.Long ?
                    Close[0] - entryPrice : entryPrice - Close[0];
                
                if (profitDistance >= atrValue * TrailTriggerATR)
                {
                    trailingActive = true;
                    if (VerboseLogging)
                        Print(string.Format("{0} Trailing stop activated", Time[0]));
                }
            }
            
            if (UseTrailingStop && trailingActive)
            {
                double trailDistance = atrValue * TrailDistanceATR;
                if (Position.MarketPosition == MarketPosition.Long)
                    stop = Close[0] - trailDistance;
                else
                    stop = Close[0] + trailDistance;
                
                // Don't move stop against us
                if (!double.IsNaN(currentStopPrice))
                {
                    if (Position.MarketPosition == MarketPosition.Long)
                        stop = Math.Max(stop, currentStopPrice);
                    else
                        stop = Math.Min(stop, currentStopPrice);
                }
            }
            else
            {
                // Initial stop based on selected type
                switch (SelectedStopType)
                {
                    case StopLossType.ATRBased:
                        double atrStop = atrValue * StopLossMultiplier;
                        stop = Position.MarketPosition == MarketPosition.Long ?
                            entryPrice - atrStop : entryPrice + atrStop;
                        break;
                        
                    case StopLossType.ChannelBased:
                        double channelStop = channelWidth * StopLossMultiplier;
                        stop = Position.MarketPosition == MarketPosition.Long ?
                            lowerChannel - channelStop : upperChannel + channelStop;
                        break;
                        
                    case StopLossType.FixedTicks:
                        stop = Position.MarketPosition == MarketPosition.Long ?
                            entryPrice - FixedStopTicks * tickSize : 
                            entryPrice + FixedStopTicks * tickSize;
                        break;
                        
                    case StopLossType.OppositeChannelEdge:
                        stop = Position.MarketPosition == MarketPosition.Long ? lowerChannel : upperChannel;
                        break;
                }
            }
            
            return RoundToTick(stop);
        }
        
        private void CancelAllOrders()
        {
            if (primaryTarget != null && IsOrderActive(primaryTarget))
                CancelOrder(primaryTarget);
            if (secondaryTarget != null && IsOrderActive(secondaryTarget))
                CancelOrder(secondaryTarget);
            if (stopLoss != null && IsOrderActive(stopLoss))
                CancelOrder(stopLoss);
                
            primaryTarget = null;
            secondaryTarget = null;
            stopLoss = null;
            currentStopPrice = double.NaN;
            currentTargetPrice = double.NaN;
        }
        
        private bool IsOrderActive(Order order)
        {
            return order != null && 
                   (order.OrderState == OrderState.Submitted || 
                    order.OrderState == OrderState.Accepted || 
                    order.OrderState == OrderState.Working || 
                    order.OrderState == OrderState.ChangeSubmitted);
        }
        
        #endregion
        
        #region Helper Methods
        
        private double RoundToTick(double price)
        {
            return Instrument.MasterInstrument.RoundToTickSize(price);
        }
        
        #endregion
    }
}