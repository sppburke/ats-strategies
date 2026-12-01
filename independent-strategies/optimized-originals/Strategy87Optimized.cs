// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-11-30; none of the candidates compared on the four markets beat them) ----
// NQ and MNQ: 82-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 82-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy87 (Strategy 87; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them).
// Reference: boxsrc/Strategies/ATS/Strategy87/Strategy87.cs
// Download: downloads/gdrive/strategy87__18hHXRh45Ezk28tJkCwvnH-WlquycvgnV/src/Strategies/Strategy87.cs
// New settings and the literals they replace:
//   VolumeLowRatio replaces 0.8
//   VolumeHighRatio replaces 1.2
//   LiquidityAtrLowRatio replaces 0.8
//   LiquidityAtrHighRatio replaces 1.2
//   SupportAtrPeriod replaces 14
//   PhaseWarmupBars replaces 50
//   PhaseFastPeriod replaces 20
//   PhaseSlowPeriod replaces 50
//   PhaseVolumePeriod replaces 50
//   PatternWarmupBars replaces 100
//   DoubleBottomWarmupBars replaces 40
//   BottomLowPeriod replaces 20
//   BottomSeparationBars replaces 20
//   BottomPeakPeriod replaces 20
//   BottomPeakOffsetBars replaces 10
//   BottomToleranceFraction replaces 0.005
//   ConfluenceWarmupBars replaces 50
//   MacdFastPeriod replaces 12
//   MacdSlowPeriod replaces 26
//   MacdSmoothPeriod replaces 9
//   MacdDiffThreshold replaces 0
//   StochDPeriod replaces 14
//   StochKPeriod replaces 3
//   StochSmoothPeriod replaces 3
//   StochOversoldLevel replaces 20
//   MinVolatilityRatio replaces 0.5
//   MaxVolatilityRatio replaces 1.5
//   RiskRewardLowerRatio replaces 1
//   RiskRewardUpperRatio replaces 2
//   NewsWarmupBars replaces 1
//   FirstNewsHour replaces 8
//   FirstNewsMinute replaces 30
//   SecondNewsHour replaces 10
//   SecondNewsMinute replaces 0
//   MinutesBeforeNews replaces 15
//   MinutesAfterNews replaces 15
//   HistoryWarmupBars replaces 200
//   HistoryLookbackBars replaces 100
//   HistoricalReturnOlderOffset replaces 10
//   HistoricalReturnRecentOffset replaces 1
//   HistoricalGainThresholdPoints replaces 0
//   HistoricalLowSuccessRate replaces 0.5
//   HistoricalHighSuccessRate replaces 0.7
//   VwapWarmupBars replaces 20
//   VwapAtrPeriod replaces 14
//   VwapOuterAtrMultiple replaces 2
//   LowFactorScore replaces 1
//   MediumFactorScore replaces 2
//   HighFactorScore replaces 3
//   HistoryFirstBarsAgo replaces 1 (most recent eligible historical bar)
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;  // Added for Brushes
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;  // Added if needed
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;  // Added for Draw
using NinjaTrader.NinjaScript.Indicators;
#endregion

// This namespace holds Strategies in this folder and is required. Do not change it.
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy87Optimized : Strategy
    {
        // Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
        private new void Print(object value) { }
        private static class Draw
        {
            internal static void Text(params object[] a) { }
        }

        // Parameters
        private double TotalWeight;    // Sum of all factor weights

        // Adjustable Parameters for Weights
        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Liquidity", Order = 1, GroupName = "Weights")]
        public double WeightLiquidity { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Price Level", Order = 2, GroupName = "Weights")]
        public double WeightPriceLevel { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Market Phase", Order = 3, GroupName = "Weights")]
        public double WeightMarketPhase { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Pattern Recognition", Order = 4, GroupName = "Weights")]
        public double WeightPatternRecognition { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Technical Confluence", Order = 5, GroupName = "Weights")]
        public double WeightTechnicalConfluence { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Risk-Reward Ratio", Order = 6, GroupName = "Weights")]
        public double WeightRiskRewardRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight External Factors", Order = 7, GroupName = "Weights")]
        public double WeightExternalFactors { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Historical Performance", Order = 8, GroupName = "Weights")]
        public double WeightHistoricalPerformance { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Weight Competitive Landscape", Order = 9, GroupName = "Weights")]
        public double WeightCompetitiveLandscape { get; set; }

        // Adjustable Parameters for Strategy Settings
        [NinjaScriptProperty]
        [Display(Name = "Volume Period", Order = 10, GroupName = "Parameters")]
        public int VolumePeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ATR Period", Order = 11, GroupName = "Parameters")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ATR SMA Period", Order = 12, GroupName = "Parameters")]
        public int AtrSmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Price Level Lookback Period", Order = 13, GroupName = "Parameters")]
        public int PriceLevelLookbackPeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Higher Timeframe Period", Order = 14, GroupName = "Parameters")]
        public int HigherTimeframePeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Score Threshold", Order = 15, GroupName = "Parameters")]
        public double ScoreThreshold { get; set; }

        // Adjustable Parameters for ATR Multipliers
        [NinjaScriptProperty]
        [Display(Name = "Min Stop Loss ATR Multiplier", Order = 16, GroupName = "Risk Management")]
        public double MinStopLossATRMulitplier { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Max Stop Loss ATR Multiplier", Order = 17, GroupName = "Risk Management")]
        public double MaxStopLossATRMulitplier { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Min Take Profit ATR Multiplier", Order = 18, GroupName = "Risk Management")]
        public double MinTakeProfitATRMulitplier { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Max Take Profit ATR Multiplier", Order = 19, GroupName = "Risk Management")]
        public double MaxTakeProfitATRMulitplier { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Long Term ATR Period", Order = 20, GroupName = "Risk Management")]
        public int LongTermATRPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "VolumeLowRatio", Order = 1, GroupName = "0. Optimized version")]
        public double VolumeLowRatio { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, double.MaxValue)]
        [Display(Name = "VolumeHighRatio", Order = 2, GroupName = "0. Optimized version")]
        public double VolumeHighRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "LiquidityAtrLowRatio", Order = 3, GroupName = "0. Optimized version")]
        public double LiquidityAtrLowRatio { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, double.MaxValue)]
        [Display(Name = "LiquidityAtrHighRatio", Order = 4, GroupName = "0. Optimized version")]
        public double LiquidityAtrHighRatio { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SupportAtrPeriod", Order = 5, GroupName = "0. Optimized version")]
        public int SupportAtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "PhaseWarmupBars", Order = 6, GroupName = "0. Optimized version")]
        public int PhaseWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PhaseFastPeriod", Order = 7, GroupName = "0. Optimized version")]
        public int PhaseFastPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PhaseSlowPeriod", Order = 8, GroupName = "0. Optimized version")]
        public int PhaseSlowPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PhaseVolumePeriod", Order = 9, GroupName = "0. Optimized version")]
        public int PhaseVolumePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "PatternWarmupBars", Order = 10, GroupName = "0. Optimized version")]
        public int PatternWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(40, int.MaxValue)]
        [Display(Name = "DoubleBottomWarmupBars", Order = 11, GroupName = "0. Optimized version")]
        public int DoubleBottomWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BottomLowPeriod", Order = 12, GroupName = "0. Optimized version")]
        public int BottomLowPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 40)]
        [Display(Name = "BottomSeparationBars", Order = 13, GroupName = "0. Optimized version")]
        public int BottomSeparationBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "BottomPeakPeriod", Order = 14, GroupName = "0. Optimized version")]
        public int BottomPeakPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 40)]
        [Display(Name = "BottomPeakOffsetBars", Order = 15, GroupName = "0. Optimized version")]
        public int BottomPeakOffsetBars { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "BottomToleranceFraction", Order = 16, GroupName = "0. Optimized version")]
        public double BottomToleranceFraction { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ConfluenceWarmupBars", Order = 17, GroupName = "0. Optimized version")]
        public int ConfluenceWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdFastPeriod", Order = 18, GroupName = "0. Optimized version")]
        public int MacdFastPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSlowPeriod", Order = 19, GroupName = "0. Optimized version")]
        public int MacdSlowPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MacdSmoothPeriod", Order = 20, GroupName = "0. Optimized version")]
        public int MacdSmoothPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(double.MinValue, double.MaxValue)]
        [Display(Name = "MacdDiffThreshold", Order = 21, GroupName = "0. Optimized version")]
        public double MacdDiffThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StochDPeriod", Order = 22, GroupName = "0. Optimized version")]
        public int StochDPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StochKPeriod", Order = 23, GroupName = "0. Optimized version")]
        public int StochKPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StochSmoothPeriod", Order = 24, GroupName = "0. Optimized version")]
        public int StochSmoothPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 100)]
        [Display(Name = "StochOversoldLevel", Order = 25, GroupName = "0. Optimized version")]
        public int StochOversoldLevel { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 0.99)]
        [Display(Name = "MinVolatilityRatio", Order = 26, GroupName = "0. Optimized version")]
        public double MinVolatilityRatio { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, double.MaxValue)]
        [Display(Name = "MaxVolatilityRatio", Order = 27, GroupName = "0. Optimized version")]
        public double MaxVolatilityRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RiskRewardLowerRatio", Order = 28, GroupName = "0. Optimized version")]
        public double RiskRewardLowerRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RiskRewardUpperRatio", Order = 29, GroupName = "0. Optimized version")]
        public double RiskRewardUpperRatio { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "NewsWarmupBars", Order = 30, GroupName = "0. Optimized version")]
        public int NewsWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "FirstNewsHour", Order = 31, GroupName = "0. Optimized version")]
        public int FirstNewsHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "FirstNewsMinute", Order = 32, GroupName = "0. Optimized version")]
        public int FirstNewsMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SecondNewsHour", Order = 33, GroupName = "0. Optimized version")]
        public int SecondNewsHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SecondNewsMinute", Order = 34, GroupName = "0. Optimized version")]
        public int SecondNewsMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 1440)]
        [Display(Name = "MinutesBeforeNews", Order = 35, GroupName = "0. Optimized version")]
        public int MinutesBeforeNews { get; set; }

        [NinjaScriptProperty]
        [Range(0, 1440)]
        [Display(Name = "MinutesAfterNews", Order = 36, GroupName = "0. Optimized version")]
        public int MinutesAfterNews { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "HistoryWarmupBars", Order = 37, GroupName = "0. Optimized version")]
        public int HistoryWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "HistoryLookbackBars", Order = 38, GroupName = "0. Optimized version")]
        public int HistoryLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "HistoricalReturnOlderOffset", Order = 39, GroupName = "0. Optimized version")]
        public int HistoricalReturnOlderOffset { get; set; }

        [NinjaScriptProperty]
        [Range(0, 1)]
        [Display(Name = "HistoricalReturnRecentOffset", Order = 40, GroupName = "0. Optimized version")]
        public int HistoricalReturnRecentOffset { get; set; }

        [NinjaScriptProperty]
        [Range(double.MinValue, double.MaxValue)]
        [Display(Name = "HistoricalGainThresholdPoints", Order = 41, GroupName = "0. Optimized version")]
        public double HistoricalGainThresholdPoints { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "HistoricalLowSuccessRate", Order = 42, GroupName = "0. Optimized version")]
        public double HistoricalLowSuccessRate { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "HistoricalHighSuccessRate", Order = 43, GroupName = "0. Optimized version")]
        public double HistoricalHighSuccessRate { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "VwapWarmupBars", Order = 44, GroupName = "0. Optimized version")]
        public int VwapWarmupBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VwapAtrPeriod", Order = 45, GroupName = "0. Optimized version")]
        public int VwapAtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1.0, double.MaxValue)]
        [Display(Name = "VwapOuterAtrMultiple", Order = 46, GroupName = "0. Optimized version")]
        public double VwapOuterAtrMultiple { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LowFactorScore", Order = 47, GroupName = "0. Optimized version")]
        public int LowFactorScore { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MediumFactorScore", Order = 48, GroupName = "0. Optimized version")]
        public int MediumFactorScore { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "HighFactorScore", Order = 49, GroupName = "0. Optimized version")]
        public int HighFactorScore { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "HistoryFirstBarsAgo", Order = 50, GroupName = "0. Optimized version")]
        public int HistoryFirstBarsAgo { get; set; }

        // Variables
        private int TechnicalConfluenceScore = 0;

        // Variables for Stop Loss and Take Profit
        private double stopLossPrice = 0;
        private double takeProfitPrice = 0;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description                                 = "OPTIMIZED version of the author's open-source ATS class Strategy87 (Strategy 87; the author's reference settings are its defaults: none of the candidates compared on the four markets beat them). Long-only strategy with dynamic ATR multipliers based on market volatility.";
                Name                                        = "Strategy87Optimized";
                Calculate                                   = Calculate.OnBarClose;
                EntriesPerDirection                         = 1;
                EntryHandling                               = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy                = true;
                ExitOnSessionCloseSeconds                   = 30;
                IsFillLimitOnTouch                          = false;
                MaximumBarsLookBack                         = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution                         = OrderFillResolution.Standard;
                Slippage                                    = 0;
                StartBehavior                               = StartBehavior.WaitUntilFlat;
                TimeInForce                                 = TimeInForce.Gtc;
                TraceOrders                                 = false;
                RealtimeErrorHandling                       = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling                          = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade                         = 20;
                IsInstantiatedOnEachOptimizationIteration   = true;

                // Initialize adjustable weights (default to 1)
                WeightLiquidity              = 4.81;
                WeightPriceLevel             = 2.56;
                WeightMarketPhase            = 5.38;
                WeightPatternRecognition     = 1.51;
                WeightTechnicalConfluence    = 5.35;
                WeightRiskRewardRatio        = 6.14;
                WeightExternalFactors        = 7.25;
                WeightHistoricalPerformance  = 1.19;
                WeightCompetitiveLandscape   = 8.75;

                // Initialize adjustable parameters
                VolumePeriod                = 73;
                AtrPeriod                   = 14;
                AtrSmaPeriod                = 14;
                PriceLevelLookbackPeriod    = 100;
                HigherTimeframePeriod       = 60;
                ScoreThreshold              = 110; // Default threshold, adjust as needed

                // Initialize ATR Multipliers
                MinStopLossATRMulitplier    = 1.5; // Minimum multiplier for stop loss
                MaxStopLossATRMulitplier    = 0.5; // Maximum multiplier for stop loss
                MinTakeProfitATRMulitplier  = 1.5; // Minimum multiplier for take profit
                MaxTakeProfitATRMulitplier  = 2.0; // Maximum multiplier for take profit

                // Initialize Long Term ATR Period
                LongTermATRPeriod           = 99; // Period for long-term ATR calculation

                VolumeLowRatio = 0.8;
                VolumeHighRatio = 1.2;
                LiquidityAtrLowRatio = 0.8;
                LiquidityAtrHighRatio = 1.2;
                SupportAtrPeriod = 14;
                PhaseWarmupBars = 50;
                PhaseFastPeriod = 20;
                PhaseSlowPeriod = 50;
                PhaseVolumePeriod = 50;
                PatternWarmupBars = 100;
                DoubleBottomWarmupBars = 40;
                BottomLowPeriod = 20;
                BottomSeparationBars = 20;
                BottomPeakPeriod = 20;
                BottomPeakOffsetBars = 10;
                BottomToleranceFraction = 0.005;
                ConfluenceWarmupBars = 50;
                MacdFastPeriod = 12;
                MacdSlowPeriod = 26;
                MacdSmoothPeriod = 9;
                MacdDiffThreshold = 0;
                StochDPeriod = 14;
                StochKPeriod = 3;
                StochSmoothPeriod = 3;
                StochOversoldLevel = 20;
                MinVolatilityRatio = 0.5;
                MaxVolatilityRatio = 1.5;
                RiskRewardLowerRatio = 1;
                RiskRewardUpperRatio = 2;
                NewsWarmupBars = 1;
                FirstNewsHour = 8;
                FirstNewsMinute = 30;
                SecondNewsHour = 10;
                SecondNewsMinute = 0;
                MinutesBeforeNews = 15;
                MinutesAfterNews = 15;
                HistoryWarmupBars = 200;
                HistoryLookbackBars = 100;
                HistoricalReturnOlderOffset = 10;
                HistoricalReturnRecentOffset = 1;
                HistoricalGainThresholdPoints = 0;
                HistoricalLowSuccessRate = 0.5;
                HistoricalHighSuccessRate = 0.7;
                VwapWarmupBars = 20;
                VwapAtrPeriod = 14;
                VwapOuterAtrMultiple = 2;
                LowFactorScore = 1;
                MediumFactorScore = 2;
                HighFactorScore = 3;
                HistoryFirstBarsAgo = 1;
                // ---- OPTIMIZED DEFAULTS (2026-11-30: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
                FirstNewsHour = 7; SecondNewsHour = 9;
            }
            else if (State == State.Configure)
            {
                // Calculate Total Weight
                TotalWeight = WeightLiquidity + WeightPriceLevel + WeightMarketPhase + WeightPatternRecognition +
                              WeightTechnicalConfluence + WeightRiskRewardRatio + WeightExternalFactors +
                              WeightHistoricalPerformance + WeightCompetitiveLandscape;

                // Add a secondary data series with variable timeframe
                AddDataSeries(Data.BarsPeriodType.Minute, HigherTimeframePeriod);

                // Clear any previous stop loss or profit target
                SetStopLoss(CalculationMode.Price, 0);
                SetProfitTarget(CalculationMode.Price, 0);

                // Enable TraceOrders for debugging
                TraceOrders = false;
            }
        }

        protected override void OnBarUpdate()
        {
            // Handle the higher timeframe bars
            if (BarsInProgress == 1)
            {
                // Call EvaluateTechnicalConfluence() here
                int technicalConfluenceScore = EvaluateTechnicalConfluence();

                // Store the score
                TechnicalConfluenceScore = technicalConfluenceScore;

                return;
            }

            // For the primary data series (high-frequency data)
            if (BarsInProgress == 0)
            {
                if (CurrentBar < BarsRequiredToTrade || CurrentBar < PriceLevelLookbackPeriod)
                    return;

                double totalScore = 0;

                // Factor 1: Liquidity
                int liquidityScore = EvaluateLiquidity();
                totalScore += liquidityScore * WeightLiquidity;

                // Factor 2: Price Level
                int priceLevelScore = EvaluatePriceLevel();
                totalScore += priceLevelScore * WeightPriceLevel;

                // Factor 3: Market Phase
                int marketPhaseScore = EvaluateMarketPhase();
                totalScore += marketPhaseScore * WeightMarketPhase;

                // Factor 4: Pattern Recognition
                int patternRecognitionScore = EvaluatePatternRecognition();
                totalScore += patternRecognitionScore * WeightPatternRecognition;

                // Factor 5: Technical Confluence (use the stored score)
                totalScore += TechnicalConfluenceScore * WeightTechnicalConfluence;

                // Factor 6: Risk-Reward Ratio
                int riskRewardScore = EvaluateRiskRewardRatio();
                totalScore += riskRewardScore * WeightRiskRewardRatio;

                // Factor 7: External Factors
                int externalFactorsScore = EvaluateExternalFactors();
                totalScore += externalFactorsScore * WeightExternalFactors;

                // Factor 8: Historical Performance
                int historicalPerformanceScore = EvaluateHistoricalPerformance();
                totalScore += historicalPerformanceScore * WeightHistoricalPerformance;

                // Factor 9: Competitive Landscape
                int competitiveLandscapeScore = EvaluateCompetitiveLandscape();
                totalScore += competitiveLandscapeScore * WeightCompetitiveLandscape;

                // Logging individual scores for debugging
                Print($"Bar {CurrentBar}: Liquidity Score = {liquidityScore}, Price Level Score = {priceLevelScore}, Market Phase Score = {marketPhaseScore}, Pattern Recognition Score = {patternRecognitionScore}, Technical Confluence Score = {TechnicalConfluenceScore}, Risk-Reward Score = {riskRewardScore}, External Factors Score = {externalFactorsScore}, Historical Performance Score = {historicalPerformanceScore}, Competitive Landscape Score = {competitiveLandscapeScore}");
                Print($"Bar {CurrentBar}: Total Weighted Score = {totalScore:F2}");

                // Draw total score on the chart
                Draw.Text(this, $"TotalScore_{CurrentBar}", $"Score: {totalScore:F2}", 0, High[0] + TickSize * 10, Brushes.Black);

                // Optionally, draw individual scores
                Draw.Text(this, $"Scores_{CurrentBar}", $"Liq:{liquidityScore}, PL:{priceLevelScore}, MP:{marketPhaseScore}, PR:{patternRecognitionScore}, TC:{TechnicalConfluenceScore}, RR:{riskRewardScore}, EF:{externalFactorsScore}, HP:{historicalPerformanceScore}, CL:{competitiveLandscapeScore}", 0, Low[0] - TickSize * 10, Brushes.Blue);

                // Decision Making
                if (totalScore >= ScoreThreshold)
                {
                    // Prepare to enter a long position
                    if (Position.MarketPosition == MarketPosition.Flat)
                    {
                        // Calculate stop loss and take profit
                        riskRewardScore = EvaluateRiskRewardRatio();

                        // Verify stop loss and take profit prices
                        if (takeProfitPrice <= Close[0] || stopLossPrice >= Close[0])
                        {
                            Print($"Error: Invalid stop loss or take profit price on Bar {CurrentBar}");
                            return;
                        }

                        string entrySignalName = "LongEntry_" + CurrentBar;

                        // Set Stop Loss and Take Profit associated with the entry signal
                        SetStopLoss(entrySignalName, CalculationMode.Price, stopLossPrice, false);
                        SetProfitTarget(entrySignalName, CalculationMode.Price, takeProfitPrice);

                        // Enter Long Position with entry signal name
                        EnterLong(entrySignalName);

                        // Log entry
                        Print($"Bar {CurrentBar}: Entering Long Position at {Close[0]}, Stop Loss: {stopLossPrice:F2}, Take Profit: {takeProfitPrice:F2}");
                    }
                }
                else
                {
                    // Exit Position if criteria are not met
                    if (Position.MarketPosition == MarketPosition.Long)
                    {
                        ExitLong();
                        // Reset Stop Loss and Take Profit
                        SetStopLoss("", CalculationMode.Price, 0, false);
                        SetProfitTarget("", CalculationMode.Price, 0);

                        // Log exit
                        Print($"Bar {CurrentBar}: Exiting Long Position at {Close[0]}");
                    }
                }
            }
        }

        // Factor Evaluation Methods

        // Factor 1: Liquidity (modified to control logging)
        private int EvaluateLiquidity(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data for calculations
            if (CurrentBar - idx < Math.Max(VolumePeriod, AtrPeriod) + AtrSmaPeriod)
                return 0;

            // Calculate current and average volume
            double currentVolume = Volume[idx];
            double averageVolume = SMA(Volume, VolumePeriod)[idx];

            // Calculate current and average ATR
            double currentATR = ATR(AtrPeriod)[idx];
            double averageATR = SMA(ATR(AtrPeriod), AtrSmaPeriod)[idx];

            // Determine Volume Score
            int volumeScore = 0;
            if (currentVolume < averageVolume * VolumeLowRatio)
                volumeScore = LowFactorScore; // Low Opportunity
            else if (currentVolume <= averageVolume * VolumeHighRatio)
                volumeScore = MediumFactorScore; // Medium Opportunity
            else
                volumeScore = HighFactorScore; // High Opportunity

            // Determine Execution Speed Score
            int executionSpeedScore = 0;
            if (currentATR < averageATR * LiquidityAtrLowRatio)
                executionSpeedScore = LowFactorScore; // Slow
            else if (currentATR <= averageATR * LiquidityAtrHighRatio)
                executionSpeedScore = MediumFactorScore; // Steady
            else
                executionSpeedScore = HighFactorScore; // Rapid

            // Combine scores (average)
            int liquidityScore = (int)Math.Round((volumeScore + executionSpeedScore) / 2.0);

            // Logging for debugging (only when index is 0 and log is true)
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Liquidity Score = {liquidityScore}");

            return liquidityScore;
        }

        // Factor 2: Price Level (modified to control logging)
        private int EvaluatePriceLevel(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data for calculations
            if (CurrentBar - idx < PriceLevelLookbackPeriod)
                return 0;

            double currentPrice = Close[idx];
            double highestHigh = MAX(High, PriceLevelLookbackPeriod)[idx];
            double lowestLow = MIN(Low, PriceLevelLookbackPeriod)[idx];

            // Calculate distance to support and resistance levels
            double distanceToResistance = highestHigh - currentPrice;
            double distanceToSupport = currentPrice - lowestLow;

            double averageTrueRange = ATR(SupportAtrPeriod)[idx];

            // Determine if price is near support
            bool nearSupport = distanceToSupport <= averageTrueRange;

            int priceLevelScore;

            // Scoring
            if (!nearSupport)
                priceLevelScore = LowFactorScore; // Low Opportunity
            else
                priceLevelScore = HighFactorScore; // High Opportunity

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Price Level Score = {priceLevelScore}");

            return priceLevelScore;
        }

        // Factor 3: Market Phase (modified to control logging)
        private int EvaluateMarketPhase(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data for calculations
            if (CurrentBar - idx < PhaseWarmupBars)
                return 0;

            double shortTermMA = SMA(Close, PhaseFastPeriod)[idx];
            double longTermMA = SMA(Close, PhaseSlowPeriod)[idx];
            double currentVolume = Volume[idx];
            double averageVolume = SMA(Volume, PhaseVolumePeriod)[idx];

            int marketPhaseScore;

            if (shortTermMA > longTermMA && currentVolume > averageVolume)
                marketPhaseScore = HighFactorScore; // Advancing Phase (High Opportunity)
            else if (shortTermMA < longTermMA && currentVolume > averageVolume)
                marketPhaseScore = LowFactorScore; // Declining Phase (Low Opportunity)
            else
                marketPhaseScore = MediumFactorScore; // Accumulation/Distribution Phase (Medium Opportunity)

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Market Phase Score = {marketPhaseScore}");

            return marketPhaseScore;
        }

        // Factor 4: Pattern Recognition (modified to control logging)
        private int EvaluatePatternRecognition(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data for calculations
            if (CurrentBar - idx < PatternWarmupBars)
                return 0;

            bool doubleBottomDetected = DetectDoubleBottom(idx);

            int patternScore;

            if (!doubleBottomDetected)
                patternScore = LowFactorScore; // No clear pattern
            else if (doubleBottomDetected && !IsPatternConfirmedLong(idx))
                patternScore = MediumFactorScore; // Emerging pattern, needs confirmation
            else
                patternScore = HighFactorScore; // Clear pattern confirmed

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Pattern Recognition Score = {patternScore}");

            return patternScore;
        }

        private bool DetectDoubleBottom(int idx)
        {
            // Simplified pattern detection logic

            if (CurrentBar - idx < DoubleBottomWarmupBars)
                return false;

            double recentLow1 = MIN(Low, BottomLowPeriod)[idx + BottomSeparationBars];
            double recentLow2 = MIN(Low, BottomLowPeriod)[idx];
            double recentHigh = MAX(High, BottomPeakPeriod)[idx + BottomPeakOffsetBars];

            double tolerance = Instrument.MasterInstrument.RoundToTickSize(recentLow1 * BottomToleranceFraction); // 0.5% tolerance

            bool lowsAreSimilar = Math.Abs(recentLow1 - recentLow2) <= tolerance;

            bool highIsAboveLows = recentHigh > recentLow1 && recentHigh > recentLow2;

            return lowsAreSimilar && highIsAboveLows;
        }

        private bool IsPatternConfirmedLong(int idx)
        {
            double recentHigh = MAX(High, BottomPeakPeriod)[idx + BottomPeakOffsetBars];
            bool priceAboveRecentHigh = Close[idx] > recentHigh;

            return priceAboveRecentHigh;
        }

        // Factor 5: Technical Confluence (modified to control logging)
        private int EvaluateTechnicalConfluence()
        {
            // Ensure we're on the higher timeframe
            if (BarsInProgress != 1)
                return 0;

            // Ensure enough data
            if (CurrentBars[1] < ConfluenceWarmupBars)
                return 0;

            int indicatorsAligned = 0;

            // MACD on higher timeframe
            var macd = MACD(BarsArray[1], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
            bool macdBullish = macd.Diff[0] > MacdDiffThreshold;

            // Double Stochastic on higher timeframe
            var stoch1 = Stochastics(BarsArray[1], StochDPeriod, StochKPeriod, StochSmoothPeriod);
            var stoch2 = Stochastics(stoch1.K, StochDPeriod, StochKPeriod, StochSmoothPeriod);
            bool stochBullish = stoch2.K[0] < StochOversoldLevel;

            if (macdBullish)
                indicatorsAligned++;

            if (stochBullish)
                indicatorsAligned++;

            int confluenceScore;

            if (indicatorsAligned == 0)
                confluenceScore = LowFactorScore; // Low Opportunity
            else if (indicatorsAligned == 1)
                confluenceScore = MediumFactorScore; // Medium Opportunity
            else
                confluenceScore = HighFactorScore; // High Opportunity

            // Logging for debugging
            Print($"Bar {CurrentBar}: Technical Confluence Score = {confluenceScore}");

            return confluenceScore;
        }

        // Factor 6: Risk-Reward Ratio (modified to control logging)
        private int EvaluateRiskRewardRatio(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data
            if (CurrentBar - idx < Math.Max(AtrPeriod, LongTermATRPeriod))
                return 0;

            // Calculate current (short-term) ATR
            double shortTermATR = ATR(AtrPeriod)[idx];

            // Calculate long-term ATR
            double longTermATR = ATR(LongTermATRPeriod)[idx];

            if (longTermATR == 0)
                return LowFactorScore; // Avoid division by zero

            // Calculate Volatility Ratio
            double volatilityRatio = shortTermATR / longTermATR;

            // Define minimum and maximum volatility ratios (for clamping)
            double minVolatilityRatio = MinVolatilityRatio;
            double maxVolatilityRatio = MaxVolatilityRatio;

            // Clamp the volatility ratio
            double volatilityRatioClamped = Math.Max(minVolatilityRatio, Math.Min(volatilityRatio, maxVolatilityRatio));

            // Calculate scale (0 to 1)
            double volatilityScale = (volatilityRatioClamped - minVolatilityRatio) / (maxVolatilityRatio - minVolatilityRatio);

            // Calculate dynamic ATR multipliers
            double dynamicStopLossATRMultiplier = MinStopLossATRMulitplier + volatilityScale * (MaxStopLossATRMulitplier - MinStopLossATRMulitplier);
            double dynamicTakeProfitATRMultiplier = MinTakeProfitATRMulitplier + volatilityScale * (MaxTakeProfitATRMulitplier - MinTakeProfitATRMulitplier);

            // Define stop loss and take profit levels using dynamic ATR multipliers
            stopLossPrice = Close[idx] - (dynamicStopLossATRMultiplier * shortTermATR);
            takeProfitPrice = Close[idx] + (dynamicTakeProfitATRMultiplier * shortTermATR);

            // Validate stop loss and take profit prices
            if (stopLossPrice >= Close[idx])
            {
                stopLossPrice = Close[idx] - (MinStopLossATRMulitplier * shortTermATR);
            }

            if (takeProfitPrice <= Close[idx])
            {
                takeProfitPrice = Close[idx] + (MinTakeProfitATRMulitplier * shortTermATR);
            }

            // Ensure that stop loss and take profit levels are within reasonable market prices
            if (stopLossPrice <= 0 || takeProfitPrice <= 0)
            {
                if (log && index == 0)
                    Print($"Error: Invalid stop loss or take profit price calculated at Bar {CurrentBar}");
                return LowFactorScore; // Low Opportunity due to invalid levels
            }

            double risk = Close[idx] - stopLossPrice;
            double reward = takeProfitPrice - Close[idx];

            if (risk <= 0 || reward <= 0)
                return LowFactorScore; // Invalid risk or reward, low opportunity

            double riskRewardRatio = reward / risk;

            int riskRewardScore;

            if (riskRewardRatio < RiskRewardLowerRatio)
                riskRewardScore = LowFactorScore; // Low Opportunity
            else if (riskRewardRatio >= RiskRewardLowerRatio && riskRewardRatio <= RiskRewardUpperRatio)
                riskRewardScore = MediumFactorScore; // Medium Opportunity
            else
                riskRewardScore = HighFactorScore; // High Opportunity

            // Logging for debugging
            if (log && index == 0)
            {
                Print($"Bar {CurrentBar}: Risk-Reward Score = {riskRewardScore}");
                Print($"Volatility Ratio = {volatilityRatio:F2}, Dynamic Stop Loss ATR Multiplier = {dynamicStopLossATRMultiplier:F2}, Dynamic Take Profit ATR Multiplier = {dynamicTakeProfitATRMultiplier:F2}");
                Print($"Stop Loss = {stopLossPrice:F2}, Take Profit = {takeProfitPrice:F2}");
            }

            return riskRewardScore;
        }

        // Factor 7: External Factors (modified to accept index and control logging)
        private int EvaluateExternalFactors(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure we have the necessary data
            if (CurrentBar - idx < NewsWarmupBars)
                return 0;

            // Get the bar time for the specified index
            DateTime barTime = Time[idx];

            // Define times of major news releases (adjust based on your timezone and needs)
            DateTime newsTime1 = barTime.Date.AddHours(FirstNewsHour).AddMinutes(FirstNewsMinute);
            DateTime newsTime2 = barTime.Date.AddHours(SecondNewsHour).AddMinutes(SecondNewsMinute);

            // Check if the bar is within a certain time window around news releases
            TimeSpan timeBeforeNews = TimeSpan.FromMinutes(MinutesBeforeNews);
            TimeSpan timeAfterNews = TimeSpan.FromMinutes(MinutesAfterNews);

            bool isNearNewsTime = (barTime >= newsTime1 - timeBeforeNews && barTime <= newsTime1 + timeAfterNews) ||
                                  (barTime >= newsTime2 - timeBeforeNews && barTime <= newsTime2 + timeAfterNews);

            int externalFactorsScore;

            if (isNearNewsTime)
                externalFactorsScore = LowFactorScore; // Low Opportunity
            else
                externalFactorsScore = HighFactorScore; // High Opportunity

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: External Factors Score = {externalFactorsScore}");

            return externalFactorsScore;
        }

        // Factor 8: Historical Performance (corrected to control logging)
        private int EvaluateHistoricalPerformance()
        {
            // Ensure enough data
            if (CurrentBar < HistoryWarmupBars)
                return 0;

            int lookbackPeriod = HistoryLookbackBars; // Number of bars to look back
            int favorableOutcomes = 0;
            int totalOccurrences = 0;

            // Define a threshold similar to the ScoreThreshold
            double historicalScoreThreshold = ScoreThreshold;

            for (int i = HistoryFirstBarsAgo; i <= lookbackPeriod; i++)
            {
                // Ensure we have enough data for the index
                if (CurrentBar - i < 0)
                    continue;

                // Calculate total weighted score at each bar in the past
                double pastTotalScore = 0;

                pastTotalScore += EvaluateLiquidity(i, log: false) * WeightLiquidity;
                pastTotalScore += EvaluatePriceLevel(i, log: false) * WeightPriceLevel;
                pastTotalScore += EvaluateMarketPhase(i, log: false) * WeightMarketPhase;
                pastTotalScore += EvaluatePatternRecognition(i, log: false) * WeightPatternRecognition;
                pastTotalScore += TechnicalConfluenceScore * WeightTechnicalConfluence;
                pastTotalScore += EvaluateRiskRewardRatio(i, log: false) * WeightRiskRewardRatio;
                pastTotalScore += EvaluateExternalFactors(i, log: false) * WeightExternalFactors;
                pastTotalScore += EvaluateCompetitiveLandscape(i, log: false) * WeightCompetitiveLandscape;

                if (pastTotalScore >= historicalScoreThreshold)
                {
                    totalOccurrences++;

                    // Ensure we have enough future data
                    if (CurrentBar - i - HistoricalReturnOlderOffset < 0)
                        continue;

                    // Measure the price change over the next 10 bars
                    double futureReturn = Close[i - HistoricalReturnRecentOffset] - Close[i + HistoricalReturnOlderOffset];

                    if (futureReturn > HistoricalGainThresholdPoints)
                        favorableOutcomes++;
                }
            }

            if (totalOccurrences == 0)
                return LowFactorScore; // Low Opportunity due to lack of data

            double successRate = (double)favorableOutcomes / totalOccurrences;

            int historicalPerformanceScore;

            if (successRate < HistoricalLowSuccessRate)
                historicalPerformanceScore = LowFactorScore; // Low Opportunity
            else if (successRate >= HistoricalLowSuccessRate && successRate <= HistoricalHighSuccessRate)
                historicalPerformanceScore = MediumFactorScore; // Medium Opportunity
            else
                historicalPerformanceScore = HighFactorScore; // High Opportunity

            // Logging for debugging
            Print($"Bar {CurrentBar}: Historical Performance Score = {historicalPerformanceScore}");

            return historicalPerformanceScore;
        }

        // Factor 9: Competitive Landscape (modified to control logging)
        private int EvaluateCompetitiveLandscape(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data
            if (CurrentBar - idx < VwapWarmupBars)
                return 0;

            double currentPrice = Close[idx];
            double vwapValue = VWAPx()[idx];
            double atrValue = ATR(VwapAtrPeriod)[idx];
            double proximityThreshold = atrValue;

            int competitiveScore;

            double distanceToVWAP = Math.Abs(currentPrice - vwapValue);

            if (distanceToVWAP <= proximityThreshold)
            {
                competitiveScore = HighFactorScore; // High Opportunity (price near VWAP)
            }
            else if (distanceToVWAP <= proximityThreshold * VwapOuterAtrMultiple)
            {
                competitiveScore = MediumFactorScore; // Medium Opportunity
            }
            else
            {
                competitiveScore = LowFactorScore; // Low Opportunity (price far from VWAP)
            }

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Competitive Landscape Score = {competitiveScore}");

            return competitiveScore;
        }
    }
}
