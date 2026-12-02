// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 181-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 181-minute bars, and set EmaStrength = 0.12.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy92 (Strategy 92; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy92/Strategy92.cs
// Archive: downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/src/Strategies/Strategy92.cs
// The reference uses the author's session VWAP installed as VWAPx.
// New settings and their original literals
//   RsiSmoothing (the author's literal: 1) - RSI smoothing argument
//   PriceEmaPeriod (the author's literal: 20) - period of the separately constructed price EMA
//   VolumeEmaPeriod (the author's literal: 20) - volume average for the entry test
//   SarAcceleration (the author's literal: 0.02) - initial parabolic SAR acceleration
//   SarAccelerationMax (the author's literal: 0.2) - maximum parabolic SAR acceleration
//   SarAccelerationStep (the author's literal: 0.02) - parabolic SAR acceleration increment
//   StochSmoothing (the author's literal: 3) - stochastic smoothing argument
//   AtrPeriod (the author's literal: 14) - ATR lookback for the excursion exit
//   WarmupExtraBars (the author's literal: 5) - bars added to the larger of BollingerPeriod and EmaPeriod
//   EmaSlopeBarsAgo (the author's literal: 1) - earlier EMA in the current slope and later EMA in the prior trend test
//   EmaTrendBarsAgo (the author's literal: 2) - older EMA in the prior trend test
// The deviation bands of the indicator VWAPx are switched off in this copy (NumDeviations = 0): it would paint seven regions on every bar. The VWAP value is the same; no order changes.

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

//This namespace holds Strategies in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy92Optimized : Strategy
    {
        // Entry indicators
        private VWAPx vwap;
        private RSI rsi2;
        private Bollinger bbands;
        private EMA ema20;
        private EMA volumeAvg;
        
        // Exit indicators (completely different from entry)
        private CCI cci;
        private ParabolicSAR psar;
        private Stochastics stoch;
        private ATR atr;
        private EMA linRegSlope; // Using EMA slope instead of LinearRegression
        
        // State flags
        private bool longPosition = false;
        private bool shortPosition = false;
        private double entryPrice = 0;
        private DateTime entryTime;
        private double maxFavorableExcursion = 0;
        private double maxAdverseExcursion = 0;
        
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"OPTIMIZED version of the author's open-source ATS class Strategy92 (Strategy 92; not the author's settings). Asymmetric Entry/Exit Strategy for NQ Futures";
                Name = "Strategy92Optimized";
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
                
                // Entry parameters
                RsiPeriod = 2;
                RsiOversold = 20;
                RsiOverbought = 80;
                BollingerPeriod = 20;
                BollingerStdDev = 2.0;
                VolumeMultiplier = 1.5;
                MinVwapDistance = 0.0;
                MaxVwapDistance = 0.5;
                
                // Exit parameters
                CciPeriod = 14;
                CciExitLong = 100;
                CciExitShort = -100;
                StochKPeriod = 14;
                StochDPeriod = 3;
                StochOverbought = 80;
                StochOversold = 20;
                AtrMultiplier = 2.0;
                EmaPeriod = 20;
                EmaStrength = 0.5;
                
                // Risk parameters
                StopLossPercent = 0.5;
                TakeProfitPercent = 1.0;
                TimeBasedExitMinutes = 60;
                EnableLong = true;
                EnableShort = true;
                TradesPerDay = 5;
                
                // MFE/MAE tracking
                TrackMfeMae = true;
                MfeTarget = 0.8;

                RsiSmoothing = 1;
                PriceEmaPeriod = 20;
                VolumeEmaPeriod = 20;
                SarAcceleration = 0.02;
                SarAccelerationMax = 0.2;
                SarAccelerationStep = 0.02;
                StochSmoothing = 3;
                AtrPeriod = 14;
                WarmupExtraBars = 5;
                EmaSlopeBarsAgo = 1;
                EmaTrendBarsAgo = 2;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 181-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                VolumeEmaPeriod = 16; RsiPeriod = 7; RsiOversold = 40; RsiOverbought = 60; BollingerPeriod = 12; BollingerStdDev = 1;
                MinVwapDistance = 0.5; MaxVwapDistance = 1.4; VolumeMultiplier = 1.2; CciExitLong = 124; CciExitShort = -169;
                StochKPeriod = 8; StochDPeriod = 7; EmaPeriod = 10; EmaStrength = 0.6; StopLossPercent = 0.4; TakeProfitPercent = 1.7;
                TimeBasedExitMinutes = 45; TradesPerDay = 14; MfeTarget = 0.225;
            }
            else if (State == State.Configure)
            {
                // Configure entry indicators
                vwap = VWAPx();
                vwap.NumDeviations = 0;
                rsi2 = RSI(RsiPeriod, RsiSmoothing);
                bbands = Bollinger(BollingerPeriod, Convert.ToInt32(BollingerStdDev)); // Fix: Convert double to int
                ema20 = EMA(PriceEmaPeriod);
                volumeAvg = EMA(Volume, VolumeEmaPeriod);
                
                // Configure completely different exit indicators
                cci = CCI(CciPeriod);
                psar = ParabolicSAR(SarAcceleration, SarAccelerationMax, SarAccelerationStep);
                stoch = Stochastics(StochKPeriod, StochDPeriod, StochSmoothing);
                atr = ATR(AtrPeriod);
                linRegSlope = EMA(EmaPeriod); // Using EMA to track trend direction
                
                // Add indicators to chart
                AddChartIndicator(vwap);
                AddChartIndicator(rsi2);
                AddChartIndicator(bbands);
                AddChartIndicator(psar);
                AddChartIndicator(stoch);
            }
            else if (State == State.DataLoaded)
            {
                // Set profit targets and stop losses
                SetProfitTarget(CalculationMode.Percent, TakeProfitPercent / 100);
                SetStopLoss(CalculationMode.Percent, StopLossPercent / 100);
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < BarsRequiredToTrade || CurrentBar < Math.Max(BollingerPeriod, EmaPeriod) + WarmupExtraBars)
                return;

            // Check if we're in a position
            longPosition = Position.MarketPosition == MarketPosition.Long;
            shortPosition = Position.MarketPosition == MarketPosition.Short;
            
            // Trade limit per day check
            bool canTrade = true;
            if (TradesPerDay > 0)
            {
                int tradesOnCurrentDay = CalculateTradesOnCurrentDay();
                if (tradesOnCurrentDay >= TradesPerDay)
                    canTrade = false;
            }
            
            // Track MFE/MAE for existing positions
            if (longPosition || shortPosition)
            {
                TrackExcursions();
            }
            
            // ---- ENTRY LOGIC ---- (Optimized for low MAE, high MFE)
            // Uses: VWAP, RSI(2), Bollinger Bands, EMA20, Volume
            if (Position.MarketPosition == MarketPosition.Flat && canTrade)
            {
                // Calculate VWAP distance
                double vwapDistance = ((Close[0] / vwap[0]) - 1) * 100;
                
                // Long entry logic
                if (EnableLong && 
                    // RSI oversold condition - good for low MAE entries
                    rsi2[0] < RsiOversold &&
                    // Price testing bottom Bollinger Band - support level
                    Close[0] <= bbands.Lower[0] &&
                    // Price within acceptable VWAP distance range
                    vwapDistance < 0 && Math.Abs(vwapDistance) >= MinVwapDistance && Math.Abs(vwapDistance) <= MaxVwapDistance &&
                    // Volume confirmation
                    Volume[0] > volumeAvg[0] * VolumeMultiplier)
                {
                    EnterLong();
                    entryPrice = Close[0];
                    entryTime = Time[0];
                    maxFavorableExcursion = 0;
                    maxAdverseExcursion = 0;
                }
                
                // Short entry logic
                if (EnableShort && 
                    // RSI overbought condition - good for low MAE entries
                    rsi2[0] > RsiOverbought &&
                    // Price testing top Bollinger Band - resistance level
                    Close[0] >= bbands.Upper[0] &&
                    // Price within acceptable VWAP distance range 
                    vwapDistance > 0 && vwapDistance >= MinVwapDistance && vwapDistance <= MaxVwapDistance &&
                    // Volume confirmation
                    Volume[0] > volumeAvg[0] * VolumeMultiplier)
                {
                    EnterShort();
                    entryPrice = Close[0];
                    entryTime = Time[0];
                    maxFavorableExcursion = 0;
                    maxAdverseExcursion = 0;
                }
            }
            
            // ---- EXIT LOGIC ---- (Completely different indicators, optimized for high MFE, low ETD)
            // Uses: CCI, Parabolic SAR, Stochastics, ATR, Trend strength
            else if (longPosition)
            {
                bool exitSignal = false;
                string exitReason = "";
                
                // CCI exit (momentum extreme)
                if (cci[0] > CciExitLong)
                {
                    exitSignal = true;
                    exitReason = "CCI Exit";
                }
                
                // Parabolic SAR exit (trend reversal)
                if (psar[0] > Close[0])
                {
                    exitSignal = true;
                    exitReason = "PSAR Exit";
                }
                
                // Stochastic exit (overbought)
                if (stoch.K[0] > StochOverbought && stoch.K[0] < stoch.D[0])
                {
                    exitSignal = true;
                    exitReason = "Stoch Exit";
                }
                
                // EMA slope weakening (trend losing momentum)
                double emaSlope = linRegSlope[0] - linRegSlope[EmaSlopeBarsAgo];
                if (emaSlope < EmaStrength && linRegSlope[EmaSlopeBarsAgo] > linRegSlope[EmaTrendBarsAgo])
                {
                    exitSignal = true; 
                    exitReason = "Trend Weakening";
                }
                
                // ATR-based trailing stop
                double trailPrice = Close[0] - (atr[0] * AtrMultiplier);
                double pctMove = (Close[0] / entryPrice - 1) * 100;
                
                // Once we've achieved target MFE, activate the trail stop
                if (TrackMfeMae && maxFavorableExcursion >= MfeTarget)
                {
                    if (Low[0] <= trailPrice)
                    {
                        exitSignal = true;
                        exitReason = "Trail Stop";
                    }
                }
                
                // Time-based exit
                bool timeExit = false;
                if (TimeBasedExitMinutes > 0)
                {
                    TimeSpan timeInPosition = Time[0] - entryTime;
                    
                    if (timeInPosition.TotalMinutes >= TimeBasedExitMinutes)
                    {
                        timeExit = true;
                    }
                }
                
                // Execute exit
                if (exitSignal)
                {
                    ExitLong(exitReason);
                }
                else if (timeExit)
                {
                    ExitLong("Time Exit");
                }
            }
            else if (shortPosition)
            {
                bool exitSignal = false;
                string exitReason = "";
                
                // CCI exit (momentum extreme)
                if (cci[0] < CciExitShort)
                {
                    exitSignal = true;
                    exitReason = "CCI Exit";
                }
                
                // Parabolic SAR exit (trend reversal)
                if (psar[0] < Close[0])
                {
                    exitSignal = true;
                    exitReason = "PSAR Exit";
                }
                
                // Stochastic exit (oversold)
                if (stoch.K[0] < StochOversold && stoch.K[0] > stoch.D[0])
                {
                    exitSignal = true;
                    exitReason = "Stoch Exit";
                }
                
                // EMA slope weakening (trend losing momentum)
                double emaSlope = linRegSlope[0] - linRegSlope[EmaSlopeBarsAgo];
                if (emaSlope > -EmaStrength && linRegSlope[EmaSlopeBarsAgo] < linRegSlope[EmaTrendBarsAgo])
                {
                    exitSignal = true;
                    exitReason = "Trend Weakening";
                }
                
                // ATR-based trailing stop
                double trailPrice = Close[0] + (atr[0] * AtrMultiplier);
                double pctMove = (entryPrice / Close[0] - 1) * 100;
                
                // Once we've achieved target MFE, activate the trail stop
                if (TrackMfeMae && maxFavorableExcursion >= MfeTarget)
                {
                    if (High[0] >= trailPrice)
                    {
                        exitSignal = true;
                        exitReason = "Trail Stop";
                    }
                }
                
                // Time-based exit
                bool timeExit = false;
                if (TimeBasedExitMinutes > 0)
                {
                    TimeSpan timeInPosition = Time[0] - entryTime;
                    
                    if (timeInPosition.TotalMinutes >= TimeBasedExitMinutes)
                    {
                        timeExit = true;
                    }
                }
                
                // Execute exit
                if (exitSignal)
                {
                    ExitShort(exitReason);
                }
                else if (timeExit)
                {
                    ExitShort("Time Exit");
                }
            }
        }
        
        // Helper method to track Maximum Favorable Excursion and Maximum Adverse Excursion
        private void TrackExcursions()
        {
            if (longPosition)
            {
                // Track MFE (maximum profit seen during trade)
                double currentMfe = (High[0] / entryPrice - 1) * 100;
                maxFavorableExcursion = Math.Max(maxFavorableExcursion, currentMfe);
                
                // Track MAE (maximum loss seen during trade)
                double currentMae = (Low[0] / entryPrice - 1) * 100;
                maxAdverseExcursion = Math.Min(maxAdverseExcursion, currentMae);
            }
            else if (shortPosition)
            {
                // Track MFE (maximum profit seen during trade)
                double currentMfe = (entryPrice / Low[0] - 1) * 100;
                maxFavorableExcursion = Math.Max(maxFavorableExcursion, currentMfe);
                
                // Track MAE (maximum loss seen during trade)
                double currentMae = (entryPrice / High[0] - 1) * 100;
                maxAdverseExcursion = Math.Min(maxAdverseExcursion, currentMae);
            }
        }
        
        // Helper method to count trades on the current day
        private int CalculateTradesOnCurrentDay()
        {
            int count = 0;
            DateTime currentDay = Time[0].Date;
            
            // Go through recent executions
            for (int i = 0; i < SystemPerformance.AllTrades.Count; i++)
            {
                Trade trade = SystemPerformance.AllTrades[i];
                if (trade.Entry.Time.Date == currentDay)
                    count++;
            }
            
            return count;
        }
        
        #region Properties
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RsiSmoothing", Order = 1, GroupName = "0. Optimized version")]
        public int RsiSmoothing { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PriceEmaPeriod", Order = 2, GroupName = "0. Optimized version")]
        public int PriceEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VolumeEmaPeriod", Order = 3, GroupName = "0. Optimized version")]
        public int VolumeEmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "SarAcceleration", Order = 4, GroupName = "0. Optimized version")]
        public double SarAcceleration { get; set; }

        [NinjaScriptProperty]
        [Range(0.001, double.MaxValue)]
        [Display(Name = "SarAccelerationMax", Order = 5, GroupName = "0. Optimized version")]
        public double SarAccelerationMax { get; set; }

        [NinjaScriptProperty]
        [Range(0.001, double.MaxValue)]
        [Display(Name = "SarAccelerationStep", Order = 6, GroupName = "0. Optimized version")]
        public double SarAccelerationStep { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StochSmoothing", Order = 7, GroupName = "0. Optimized version")]
        public int StochSmoothing { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 8, GroupName = "0. Optimized version")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 256)]
        [Display(Name = "WarmupExtraBars", Order = 9, GroupName = "0. Optimized version")]
        public int WarmupExtraBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "EmaSlopeBarsAgo", Order = 10, GroupName = "0. Optimized version")]
        public int EmaSlopeBarsAgo { get; set; }

        [NinjaScriptProperty]
        [Range(2, 10)]
        [Display(Name = "EmaTrendBarsAgo", Order = 11, GroupName = "0. Optimized version")]
        public int EmaTrendBarsAgo { get; set; }

        // Entry Parameters
        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "RSI Period", Description = "Period for RSI calculation", Order = 1, GroupName = "Entry Parameters")]
        public int RsiPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, 40)]
        [Display(Name = "RSI Oversold Level", Description = "RSI level to consider oversold for long entries", Order = 2, GroupName = "Entry Parameters")]
        public int RsiOversold { get; set; }
        
        [NinjaScriptProperty]
        [Range(60, 99)]
        [Display(Name = "RSI Overbought Level", Description = "RSI level to consider overbought for short entries", Order = 3, GroupName = "Entry Parameters")]
        public int RsiOverbought { get; set; }
        
        [NinjaScriptProperty]
        [Range(10, 50)]
        [Display(Name = "Bollinger Period", Description = "Period for Bollinger Bands", Order = 4, GroupName = "Entry Parameters")]
        public int BollingerPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(1.0, 3.0)]
        [Display(Name = "Bollinger Std Dev", Description = "Standard deviations for Bollinger Bands", Order = 5, GroupName = "Entry Parameters")]
        public double BollingerStdDev { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.0, 5.0)]
        [Display(Name = "Min VWAP Distance %", Description = "Minimum distance from VWAP to consider entry", Order = 6, GroupName = "Entry Parameters")]
        public double MinVwapDistance { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.1, 10.0)]
        [Display(Name = "Max VWAP Distance %", Description = "Maximum distance from VWAP to consider entry", Order = 7, GroupName = "Entry Parameters")]
        public double MaxVwapDistance { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.1, 5.0)]
        [Display(Name = "Volume Multiplier", Description = "Multiple of average volume required for entry", Order = 8, GroupName = "Entry Parameters")]
        public double VolumeMultiplier { get; set; }
        
        // Exit Parameters - Completely Different from Entry
        [NinjaScriptProperty]
        [Range(5, 30)]
        [Display(Name = "CCI Period", Description = "Period for CCI calculation", Order = 1, GroupName = "Exit Parameters")]
        public int CciPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(50, 200)]
        [Display(Name = "CCI Exit Long Level", Description = "CCI level to exit long positions", Order = 2, GroupName = "Exit Parameters")]
        public int CciExitLong { get; set; }
        
        [NinjaScriptProperty]
        [Range(-200, -50)]
        [Display(Name = "CCI Exit Short Level", Description = "CCI level to exit short positions", Order = 3, GroupName = "Exit Parameters")]
        public int CciExitShort { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 30)]
        [Display(Name = "Stochastic K Period", Description = "Period for Stochastic %K", Order = 4, GroupName = "Exit Parameters")]
        public int StochKPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Stochastic D Period", Description = "Period for Stochastic %D", Order = 5, GroupName = "Exit Parameters")]
        public int StochDPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(60, 95)]
        [Display(Name = "Stochastic Overbought", Description = "Stochastic level to consider overbought", Order = 6, GroupName = "Exit Parameters")]
        public int StochOverbought { get; set; }
        
        [NinjaScriptProperty]
        [Range(5, 40)]
        [Display(Name = "Stochastic Oversold", Description = "Stochastic level to consider oversold", Order = 7, GroupName = "Exit Parameters")]
        public int StochOversold { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.5, 5.0)]
        [Display(Name = "ATR Multiplier", Description = "Multiplier for ATR trailing stop", Order = 8, GroupName = "Exit Parameters")]
        public double AtrMultiplier { get; set; }
        
        [NinjaScriptProperty]
        [Range(10, 50)]
        [Display(Name = "EMA Period", Description = "Period for EMA slope calculation", Order = 9, GroupName = "Exit Parameters")]
        public int EmaPeriod { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.1, 2.0)]
        [Display(Name = "EMA Strength", Description = "Minimum slope change to trigger exit", Order = 10, GroupName = "Exit Parameters")]
        public double EmaStrength { get; set; }
        
        // Risk Parameters
        [NinjaScriptProperty]
        [Range(0.1, 2.0)]
        [Display(Name = "Stop Loss %", Description = "Stop loss percentage", Order = 1, GroupName = "Risk Parameters")]
        public double StopLossPercent { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.2, 5.0)]
        [Display(Name = "Take Profit %", Description = "Take profit percentage", Order = 2, GroupName = "Risk Parameters")]
        public double TakeProfitPercent { get; set; }
        
        [NinjaScriptProperty]
        [Range(0, 240)]
        [Display(Name = "Time-Based Exit (Minutes)", Description = "Minutes before forced exit (0 = disabled)", Order = 3, GroupName = "Risk Parameters")]
        public int TimeBasedExitMinutes { get; set; }
        
        [NinjaScriptProperty]
        [Range(0, 20)]
        [Display(Name = "Max Trades Per Day", Description = "Maximum trades per day (0 = unlimited)", Order = 4, GroupName = "Risk Parameters")]
        public int TradesPerDay { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Enable Long Trades", Description = "Enable long entries", Order = 5, GroupName = "Risk Parameters")]
        public bool EnableLong { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Enable Short Trades", Description = "Enable short entries", Order = 6, GroupName = "Risk Parameters")]
        public bool EnableShort { get; set; }
        
        [NinjaScriptProperty]
        [Display(Name = "Track MFE/MAE", Description = "Track Maximum Favorable/Adverse Excursion for adaptive exits", Order = 7, GroupName = "Risk Parameters")]
        public bool TrackMfeMae { get; set; }
        
        [NinjaScriptProperty]
        [Range(0.2, 3.0)]
        [Display(Name = "MFE Target %", Description = "MFE target to activate trailing stop", Order = 8, GroupName = "Risk Parameters")]
        public double MfeTarget { get; set; }
        #endregion
    }
}