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
namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy87 : Strategy
    {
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

        // Variables
        private int TechnicalConfluenceScore = 0;

        // Variables for Stop Loss and Take Profit
        private double stopLossPrice = 0;
        private double takeProfitPrice = 0;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description                                 = "Long-only strategy with dynamic ATR multipliers based on market volatility.";
                Name                                        = "Strategy87";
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
                TraceOrders = true;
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
            if (currentVolume < averageVolume * 0.8)
                volumeScore = 1; // Low Opportunity
            else if (currentVolume <= averageVolume * 1.2)
                volumeScore = 2; // Medium Opportunity
            else
                volumeScore = 3; // High Opportunity

            // Determine Execution Speed Score
            int executionSpeedScore = 0;
            if (currentATR < averageATR * 0.8)
                executionSpeedScore = 1; // Slow
            else if (currentATR <= averageATR * 1.2)
                executionSpeedScore = 2; // Steady
            else
                executionSpeedScore = 3; // Rapid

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

            double averageTrueRange = ATR(14)[idx];

            // Determine if price is near support
            bool nearSupport = distanceToSupport <= averageTrueRange;

            int priceLevelScore;

            // Scoring
            if (!nearSupport)
                priceLevelScore = 1; // Low Opportunity
            else
                priceLevelScore = 3; // High Opportunity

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
            if (CurrentBar - idx < 50)
                return 0;

            double shortTermMA = SMA(Close, 20)[idx];
            double longTermMA = SMA(Close, 50)[idx];
            double currentVolume = Volume[idx];
            double averageVolume = SMA(Volume, 50)[idx];

            int marketPhaseScore;

            if (shortTermMA > longTermMA && currentVolume > averageVolume)
                marketPhaseScore = 3; // Advancing Phase (High Opportunity)
            else if (shortTermMA < longTermMA && currentVolume > averageVolume)
                marketPhaseScore = 1; // Declining Phase (Low Opportunity)
            else
                marketPhaseScore = 2; // Accumulation/Distribution Phase (Medium Opportunity)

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
            if (CurrentBar - idx < 100)
                return 0;

            bool doubleBottomDetected = DetectDoubleBottom(idx);

            int patternScore;

            if (!doubleBottomDetected)
                patternScore = 1; // No clear pattern
            else if (doubleBottomDetected && !IsPatternConfirmedLong(idx))
                patternScore = 2; // Emerging pattern, needs confirmation
            else
                patternScore = 3; // Clear pattern confirmed

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Pattern Recognition Score = {patternScore}");

            return patternScore;
        }

        private bool DetectDoubleBottom(int idx)
        {
            // Simplified pattern detection logic

            if (CurrentBar - idx < 40)
                return false;

            double recentLow1 = MIN(Low, 20)[idx + 20];
            double recentLow2 = MIN(Low, 20)[idx];
            double recentHigh = MAX(High, 20)[idx + 10];

            double tolerance = Instrument.MasterInstrument.RoundToTickSize(recentLow1 * 0.005); // 0.5% tolerance

            bool lowsAreSimilar = Math.Abs(recentLow1 - recentLow2) <= tolerance;

            bool highIsAboveLows = recentHigh > recentLow1 && recentHigh > recentLow2;

            return lowsAreSimilar && highIsAboveLows;
        }

        private bool IsPatternConfirmedLong(int idx)
        {
            double recentHigh = MAX(High, 20)[idx + 10];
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
            if (CurrentBars[1] < 50)
                return 0;

            int indicatorsAligned = 0;

            // MACD on higher timeframe
            var macd = MACD(BarsArray[1], 12, 26, 9);
            bool macdBullish = macd.Diff[0] > 0;

            // Double Stochastic on higher timeframe
            var stoch1 = Stochastics(BarsArray[1], 14, 3, 3);
            var stoch2 = Stochastics(stoch1.K, 14, 3, 3);
            bool stochBullish = stoch2.K[0] < 20;

            if (macdBullish)
                indicatorsAligned++;

            if (stochBullish)
                indicatorsAligned++;

            int confluenceScore;

            if (indicatorsAligned == 0)
                confluenceScore = 1; // Low Opportunity
            else if (indicatorsAligned == 1)
                confluenceScore = 2; // Medium Opportunity
            else
                confluenceScore = 3; // High Opportunity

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
                return 1; // Avoid division by zero

            // Calculate Volatility Ratio
            double volatilityRatio = shortTermATR / longTermATR;

            // Define minimum and maximum volatility ratios (for clamping)
            double minVolatilityRatio = 0.5;
            double maxVolatilityRatio = 1.5;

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
                return 1; // Low Opportunity due to invalid levels
            }

            double risk = Close[idx] - stopLossPrice;
            double reward = takeProfitPrice - Close[idx];

            if (risk <= 0 || reward <= 0)
                return 1; // Invalid risk or reward, low opportunity

            double riskRewardRatio = reward / risk;

            int riskRewardScore;

            if (riskRewardRatio < 1)
                riskRewardScore = 1; // Low Opportunity
            else if (riskRewardRatio >= 1 && riskRewardRatio <= 2)
                riskRewardScore = 2; // Medium Opportunity
            else
                riskRewardScore = 3; // High Opportunity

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
            if (CurrentBar - idx < 1)
                return 0;

            // Get the bar time for the specified index
            DateTime barTime = Time[idx];

            // Define times of major news releases (adjust based on your timezone and needs)
            DateTime newsTime1 = barTime.Date.AddHours(8).AddMinutes(30);
            DateTime newsTime2 = barTime.Date.AddHours(10).AddMinutes(0);

            // Check if the bar is within a certain time window around news releases
            TimeSpan timeBeforeNews = TimeSpan.FromMinutes(15);
            TimeSpan timeAfterNews = TimeSpan.FromMinutes(15);

            bool isNearNewsTime = (barTime >= newsTime1 - timeBeforeNews && barTime <= newsTime1 + timeAfterNews) ||
                                  (barTime >= newsTime2 - timeBeforeNews && barTime <= newsTime2 + timeAfterNews);

            int externalFactorsScore;

            if (isNearNewsTime)
                externalFactorsScore = 1; // Low Opportunity
            else
                externalFactorsScore = 3; // High Opportunity

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: External Factors Score = {externalFactorsScore}");

            return externalFactorsScore;
        }

        // Factor 8: Historical Performance (corrected to control logging)
        private int EvaluateHistoricalPerformance()
        {
            // Ensure enough data
            if (CurrentBar < 200)
                return 0;

            int lookbackPeriod = 100; // Number of bars to look back
            int favorableOutcomes = 0;
            int totalOccurrences = 0;

            // Define a threshold similar to the ScoreThreshold
            double historicalScoreThreshold = ScoreThreshold;

            for (int i = 1; i <= lookbackPeriod; i++)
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
                    if (CurrentBar - i - 10 < 0)
                        continue;

                    // Measure the price change over the next 10 bars
                    double futureReturn = Close[i - 1] - Close[i + 10];

                    if (futureReturn > 0)
                        favorableOutcomes++;
                }
            }

            if (totalOccurrences == 0)
                return 1; // Low Opportunity due to lack of data

            double successRate = (double)favorableOutcomes / totalOccurrences;

            int historicalPerformanceScore;

            if (successRate < 0.5)
                historicalPerformanceScore = 1; // Low Opportunity
            else if (successRate >= 0.5 && successRate <= 0.7)
                historicalPerformanceScore = 2; // Medium Opportunity
            else
                historicalPerformanceScore = 3; // High Opportunity

            // Logging for debugging
            Print($"Bar {CurrentBar}: Historical Performance Score = {historicalPerformanceScore}");

            return historicalPerformanceScore;
        }

        // Factor 9: Competitive Landscape (modified to control logging)
        private int EvaluateCompetitiveLandscape(int index = 0, bool log = true)
        {
            int idx = index;

            // Ensure enough data
            if (CurrentBar - idx < 20)
                return 0;

            double currentPrice = Close[idx];
            double vwapValue = VWAP()[idx];
            double atrValue = ATR(14)[idx];
            double proximityThreshold = atrValue;

            int competitiveScore;

            double distanceToVWAP = Math.Abs(currentPrice - vwapValue);

            if (distanceToVWAP <= proximityThreshold)
            {
                competitiveScore = 3; // High Opportunity (price near VWAP)
            }
            else if (distanceToVWAP <= proximityThreshold * 2)
            {
                competitiveScore = 2; // Medium Opportunity
            }
            else
            {
                competitiveScore = 1; // Low Opportunity (price far from VWAP)
            }

            // Logging for debugging
            if (log && index == 0)
                Print($"Bar {CurrentBar}: Competitive Landscape Score = {competitiveScore}");

            return competitiveScore;
        }
    }
}
