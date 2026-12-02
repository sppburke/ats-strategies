// Strategy 112 (108v2): independent reimplementation from the author's post, the licensed build's parameter panel and the trade lists it made in the Strategy Analyzer.
// Strategy112Indep.md beside this file says what was measured and what the records do not decide.
// 2026-12-02: after its first exit on session close the class stops entering in real time too (until 2026-12-01 only on historical bars); the licensed build did the same in NinjaTrader's Playback (Strategy112Indep.md).

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy112Indep : Strategy
    {
        private const string LongSignal = "PolarLong";
        private const string ShortSignal = "PolarShort";
        private const string SessionCloseSignal = "Exit on session close";

        private Series<double> ranges;
        private Series<double> bodySigns;
        private Series<double> magnitude;
        private Series<double> direction;
        private SMA shortRangeMean;
        private SMA referenceRangeMean;
        private SMA averageRange;
        private SMA averageVolume;
        private SMA averageObv;
        private SMA regime;
        private SMA barStructure;
        private OBV obv;
        private int bufferBars;
        private int firstEligibleBar;
        private int processedTrades;
        private int lastLossBar;
        private bool historicalSessionExit;
        private DateTime entryDate;
        private bool stopAtBreakeven;
        private double adaptiveMagnitude;
        private int batchTrades;
        private int batchWins;
        private Queue<double> recentProfits;
        private struct RotationSample
        {
            public int Features;
            public bool Won;
        }
        private Queue<RotationSample> rotationHistory;
        private int[] activeInWins;
        private int[] activeInNonWins;
        private int rotationWins;
        private double[] rotationWeights;
        private double energyWeightSquares;
        private int longEntryFeatures;
        private int shortEntryFeatures;
        private int filledEntryFeatures;
        private Order lastEntryOrder;
        private int entriesToday;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy112Indep";
                Description = "Independent reconstruction of the April 2026 Strategy 112 entry gate and measured optional settings.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 2;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;

                CompressionLookback = 50;
                CompressionThreshold = 0.4;
                ATRLookback = 14;
                ATRAvgLookback = 50;
                VolumeLookback = 20;
                ROCPeriod = 20;
                OBVSmaPeriod = 100;
                BarStructureLookback = 5;
                MagnitudeThreshold = 0.3;
                DirectionThreshold = 0.2;
                AdaptiveEnabled = false;
                AdaptiveWindow = 20;
                AdaptiveMinWinRate = 0.3;
                EnableRotation = false;
                RotationWindow = 50;
                ErrorCorrectionMode = false;
                ErrorBufferSize = 30;
                StateSmoothBars = 5;
                EnableLongs = true;
                EnableShorts = true;
                LongStopTicks = 25;
                ShortStopTicks = 50;
                LongLimitOffsetTicks = 12;
                ShortLimitOffsetTicks = 6;
                LongCancelBars = 10;
                ShortCancelBars = 3;
                MaxHoldMinutes = 240;
                BreakevenMinutes = 0;
                Contracts = 1;
                MaxDailyTrades = 100;
                ProfitTargetTicks = 330;
                BreakevenAtMFETicks = 0;
                CooldownBarsAfterLoss = 10;
                EnableSessionFilter = false;
                SessionStartHour = 13;
                SessionEndHour = 17;
                EnableRegimeFilter = true;
                RegimePeriod = 500;
                RegimeTrendFollow = false;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                ranges = new Series<double>(this, MaximumBarsLookBack.Infinite);
                bodySigns = new Series<double>(this, MaximumBarsLookBack.Infinite);
                magnitude = new Series<double>(this, MaximumBarsLookBack.Infinite);
                direction = new Series<double>(this, MaximumBarsLookBack.Infinite);

                // The keyed build's windows live in buffers of `bufferBars` values that start at bar BarsRequiredToTrade:
                // a longer range or volume window is cut to the buffer, and a rate of change that does not fit is zero.
                bufferBars = Math.Max(CompressionLookback, Math.Max(ATRAvgLookback, OBVSmaPeriod));
                shortRangeMean = SMA(ranges, Math.Min(ATRLookback, bufferBars));
                referenceRangeMean = SMA(ranges, ATRAvgLookback);
                averageRange = SMA(ranges, CompressionLookback);
                averageVolume = SMA(Volume, Math.Min(VolumeLookback, bufferBars));
                obv = OBV();
                averageObv = SMA(obv, OBVSmaPeriod);
                regime = SMA(Close, RegimePeriod);
                barStructure = SMA(bodySigns, BarStructureLookback);

                firstEligibleBar = (int)Math.Min(int.MaxValue, (long)bufferBars + BarsRequiredToTrade);
                processedTrades = 0;
                lastLossBar = -1;
                historicalSessionExit = false;
                entryDate = DateTime.MinValue;
                stopAtBreakeven = false;
                adaptiveMagnitude = MagnitudeThreshold;
                batchTrades = 0;
                batchWins = 0;
                recentProfits = new Queue<double>();
                rotationHistory = new Queue<RotationSample>();
                activeInWins = new int[6];
                activeInNonWins = new int[6];
                rotationWins = 0;
                rotationWeights = new double[] { 1, 1, 1, 0.5, 0.3, 0.2 };
                energyWeightSquares = 3.0;
                lastEntryOrder = null;
                entriesToday = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;

            UpdateClosedTrades();
            // The daily count starts again on the first bar of a calendar date; an entry counts when it fills, so one decided
            // on a date's last bar counts for that date.
            if (Time[0].Date != entryDate)
            {
                entryDate = Time[0].Date;
                entriesToday = 0;
            }

            // Advance custom series from bar zero even while entry is gated or a position is open.
            ranges[0] = High[0] - Low[0];
            double rangeMean = averageRange[0];
            double rangeRatio = rangeMean > 0 ? ranges[0] / rangeMean : 1.0;
            double compression = UnitInterval(1.0 - rangeRatio / CompressionThreshold);

            // Both ATR panel windows are current-inclusive means of high minus low.
            double referenceMean = referenceRangeMean[0];
            double shortMean = shortRangeMean[0];
            double rangeExpansion = referenceMean > 0 ? shortMean / referenceMean : 1.0;
            double volumeMean = averageVolume[0];
            double relativeVolume = volumeMean > 0 ? Volume[0] / volumeMean : 1.0;
            double expansion = UnitInterval((rangeExpansion - 0.8) / 1.2);
            double surge = UnitInterval((relativeVolume - 0.8) / 1.2);
            double weightedCompression = compression * rotationWeights[0];
            double weightedExpansion = expansion * rotationWeights[1];
            double weightedSurge = surge * rotationWeights[2];
            double rawMagnitude = Math.Sqrt((weightedCompression * weightedCompression
                + weightedExpansion * weightedExpansion + weightedSurge * weightedSurge) / energyWeightSquares);

            // Both states start on the bar before the first eligible one, with that bar's raw value.
            double alpha = 2.0 / (StateSmoothBars + 1.0);
            magnitude[0] = CurrentBar < firstEligibleBar ? rawMagnitude
                : alpha * rawMagnitude + (1.0 - alpha) * magnitude[1];

            double referenceClose = ROCPeriod < bufferBars ? Close[Math.Min(CurrentBar, ROCPeriod)] : 0.0;
            double roc = referenceClose > 0 ? 100.0 * (Close[0] - referenceClose) / referenceClose : 0.0;
            roc = Math.Max(-1.0, Math.Min(1.0, roc));
            bodySigns[0] = Math.Sign(Close[0] - Open[0]);
            double flow = Math.Sign(obv[0] - averageObv[0]);
            double body = barStructure[0];
            double rawDirection = rotationWeights[3] * roc + rotationWeights[4] * flow + rotationWeights[5] * body;
            direction[0] = CurrentBar < firstEligibleBar ? rawDirection
                : alpha * rawDirection + (1.0 - alpha) * direction[1];
            double energy = magnitude[0];
            double signedDirection = direction[0];

            // A capped calendar date also suppresses a new MFE stop adjustment.
            if (entriesToday >= MaxDailyTrades)
                return;
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                UpdateBreakevenStop();
                return;
            }

            if (CurrentBar < firstEligibleBar || Bars.IsLastBarOfSession
                || historicalSessionExit)
                return;
            if (lastLossBar >= 0 && CurrentBar - lastLossBar < CooldownBarsAfterLoss)
                return;
            if (EnableSessionFilter && !InSessionWindow(Time[0].Hour))
                return;
            double cutoff = AdaptiveEnabled ? adaptiveMagnitude : MagnitudeThreshold;
            if (energy <= cutoff || energy <= magnitude[1]
                || Math.Abs(signedDirection) < DirectionThreshold)
                return;

            bool isLong = signedDirection > 0;
            // The filter's window of closes starts at bar BarsRequiredToTrade and acts once it holds RegimePeriod of them.
            if (EnableRegimeFilter && CurrentBar >= (long)RegimePeriod + BarsRequiredToTrade - 1)
            {
                double gap = Close[0] - regime[0];
                if (gap != 0 && (gap > 0) != (isLong == RegimeTrendFollow))
                    return;
            }

            stopAtBreakeven = false;
            // The managed limit is called once for the current decision. It receives another bar of
            // life only when the next decision supplies a fresh quote, like the open predecessor.
            if (isLong && EnableLongs)
            {
                if (EnableRotation)
                    longEntryFeatures = FeatureMask(compression, expansion, surge, roc, flow, body, 1);
                SetStopLoss(LongSignal, CalculationMode.Ticks, LongStopTicks, false);
                if (ProfitTargetTicks > 0)
                    SetProfitTarget(LongSignal, CalculationMode.Ticks, ProfitTargetTicks);
                if (LongLimitOffsetTicks > 0)
                    EnterLongLimit(Contracts, Close[0] - LongLimitOffsetTicks * TickSize, LongSignal);
                else
                    EnterLong(Contracts, LongSignal);
            }
            else if (!isLong && EnableShorts)
            {
                if (EnableRotation)
                    shortEntryFeatures = FeatureMask(compression, expansion, surge, roc, flow, body, -1);
                SetStopLoss(ShortSignal, CalculationMode.Ticks, ShortStopTicks, false);
                if (ProfitTargetTicks > 0)
                    SetProfitTarget(ShortSignal, CalculationMode.Ticks, ProfitTargetTicks);
                if (ShortLimitOffsetTicks > 0)
                    EnterShortLimit(Contracts, Close[0] + ShortLimitOffsetTicks * TickSize, ShortSignal);
                else
                    EnterShort(Contracts, ShortSignal);
            }
        }

        private static double UnitInterval(double value)
        {
            return Math.Max(0.0, Math.Min(1.0, value));
        }

        // Record the six unweighted components of the decision as binary observations.
        private static int FeatureMask(double compression, double expansion, double surge,
            double roc, double flow, double body, int side)
        {
            return (compression > 0.1 ? 1 : 0) | (expansion > 0.1 ? 2 : 0)
                | (surge > 0.1 ? 4 : 0) | (side * roc > 0 ? 8 : 0)
                | (side * flow > 0 ? 16 : 0) | (side * body > 0 ? 32 : 0);
        }

        private void CountRotationSample(RotationSample sample, int change)
        {
            int[] counts = sample.Won ? activeInWins : activeInNonWins;
            if (sample.Won)
                rotationWins += change;
            for (int j = 0; j < counts.Length; j++)
                if ((sample.Features & (1 << j)) != 0)
                    counts[j] += change;
        }

        private void UpdateRotation(bool won)
        {
            if (rotationHistory.Count == RotationWindow)
                CountRotationSample(rotationHistory.Dequeue(), -1);
            RotationSample sample = new RotationSample { Features = filledEntryFeatures, Won = won };
            rotationHistory.Enqueue(sample);
            CountRotationSample(sample, 1);

            // Rotation follows the retained count even when adaptation is disabled.
            int count = rotationHistory.Count;
            int nonWins = count - rotationWins;
            if (count % AdaptiveWindow != 0 || rotationWins < 3 || nonWins < 3)
                return;
            for (int j = 0; j < rotationWeights.Length; j++)
            {
                double activeAmongWins = (double)activeInWins[j] / rotationWins;
                double activeAmongNonWins = (double)activeInNonWins[j] / nonWins;
                rotationWeights[j] = Math.Max(0.01, 0.5 + activeAmongWins - activeAmongNonWins);
            }
            ShareOut(0);
            ShareOut(3);
            energyWeightSquares = rotationWeights[0] * rotationWeights[0]
                + rotationWeights[1] * rotationWeights[1] + rotationWeights[2] * rotationWeights[2];
        }

        // The three weights of a group become shares of their sum, at least five per cent each, and are brought back to a sum of one.
        private void ShareOut(int first)
        {
            for (int pass = 0; pass < 2; pass++)
            {
                double sum = rotationWeights[first] + rotationWeights[first + 1] + rotationWeights[first + 2];
                for (int j = first; j < first + 3; j++)
                {
                    rotationWeights[j] /= sum;
                    if (pass == 0)
                        rotationWeights[j] = Math.Max(0.05, rotationWeights[j]);
                }
            }
        }

        // Average win over average loss of the last ErrorBufferSize closed trades; NaN (every comparison false) without a losing trade.
        private double PayoffRatio()
        {
            double won = 0.0, lost = 0.0;
            int wins = 0, losses = 0;
            foreach (double profit in recentProfits)
            {
                if (profit > 0)
                {
                    won += profit;
                    wins++;
                }
                else if (profit < 0)
                {
                    lost -= profit;
                    losses++;
                }
            }
            if (losses == 0)
                return double.NaN;
            return wins > 0 ? (won / wins) / (lost / losses) : 0.0;
        }

        private void UpdateClosedTrades()
        {
            var trades = SystemPerformance.AllTrades;
            while (processedTrades < trades.Count)
            {
                Trade trade = trades[processedTrades++];
                if (EnableRotation)
                    UpdateRotation(trade.ProfitCurrency > 0);
                if (AdaptiveEnabled)
                {
                    if (recentProfits.Count == ErrorBufferSize)
                        recentProfits.Dequeue();
                    recentProfits.Enqueue(trade.ProfitCurrency);
                    batchTrades++;
                    if (trade.ProfitCurrency > 0)
                        batchWins++;
                    if (batchTrades == AdaptiveWindow)
                    {
                        double winFraction = (double)batchWins / batchTrades;
                        double payoff = ErrorCorrectionMode ? PayoffRatio() : double.NaN;
                        if (payoff < 0.8)
                            adaptiveMagnitude = Math.Min(3.0 * MagnitudeThreshold, adaptiveMagnitude * 1.15);
                        else if (winFraction < AdaptiveMinWinRate)
                            adaptiveMagnitude = Math.Min(3.0 * MagnitudeThreshold, adaptiveMagnitude * 1.10);
                        else if (payoff > 1.5 && winFraction > 0.4)
                            adaptiveMagnitude = Math.Max(0.5 * MagnitudeThreshold, adaptiveMagnitude * 0.90);
                        else if (winFraction > 0.50)
                            adaptiveMagnitude = Math.Max(0.5 * MagnitudeThreshold, adaptiveMagnitude * 0.95);
                        batchTrades = 0;
                        batchWins = 0;
                    }
                }

                if (trade.ProfitCurrency < 0)
                {
                    int exitBar = Bars.GetBar(trade.Exit.Time);
                    lastLossBar = exitBar >= 0 ? Math.Min(CurrentBar, exitBar) : CurrentBar;
                }

                if (trade.Exit.Name == SessionCloseSignal)
                    historicalSessionExit = true;
            }
        }

        private bool InSessionWindow(int hour)
        {
            if (SessionStartHour < SessionEndHour)
                return hour >= SessionStartHour && hour < SessionEndHour;
            return hour >= SessionStartHour || hour < SessionEndHour;
        }

        private void UpdateBreakevenStop()
        {
            if (BreakevenAtMFETicks <= 0 || stopAtBreakeven)
                return;
            bool isLong = Position.MarketPosition == MarketPosition.Long;
            double entry = Position.AveragePrice;
            double excursion = isLong ? High[0] - entry : entry - Low[0];
            if (excursion < BreakevenAtMFETicks * TickSize)
                return;
            SetStopLoss(isLong ? LongSignal : ShortSignal, CalculationMode.Price, entry, false);
            stopAtBreakeven = true;
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price, int quantity,
            MarketPosition marketPosition, string orderId, DateTime time)
        {
            Order order = execution.Order;
            if (order == null || (order.Name != LongSignal && order.Name != ShortSignal)
                || order == lastEntryOrder)
                return;

            lastEntryOrder = order;
            if (EnableRotation)
                filledEntryFeatures = order.Name == LongSignal ? longEntryFeatures : shortEntryFeatures;
            entriesToday++;
        }

        #region Parameters
        [NinjaScriptProperty]
        [Range(5, 500)]
        [Display(Name = "CompressionLookback", Order = 1, GroupName = "Parameters")]
        public int CompressionLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0.05, 1.0)]
        [Display(Name = "CompressionThreshold", Order = 2, GroupName = "Parameters")]
        public double CompressionThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(2, 100)]
        [Display(Name = "ATRLookback", Order = 3, GroupName = "Parameters")]
        public int ATRLookback { get; set; }

        [NinjaScriptProperty]
        [Range(10, 500)]
        [Display(Name = "ATRAvgLookback", Order = 4, GroupName = "Parameters")]
        public int ATRAvgLookback { get; set; }

        [NinjaScriptProperty]
        [Range(5, 100)]
        [Display(Name = "VolumeLookback", Order = 5, GroupName = "Parameters")]
        public int VolumeLookback { get; set; }

        [NinjaScriptProperty]
        [Range(2, 100)]
        [Display(Name = "ROCPeriod", Order = 6, GroupName = "Parameters")]
        public int ROCPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(10, 500)]
        [Display(Name = "OBVSmaPeriod", Order = 7, GroupName = "Parameters")]
        public int OBVSmaPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(2, 20)]
        [Display(Name = "BarStructureLookback", Order = 8, GroupName = "Parameters")]
        public int BarStructureLookback { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 10.0)]
        [Display(Name = "MagnitudeThreshold", Order = 9, GroupName = "Parameters")]
        public double MagnitudeThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, 1.0)]
        [Display(Name = "DirectionThreshold", Order = 10, GroupName = "Parameters")]
        public double DirectionThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "AdaptiveEnabled", Description = "Adjust the magnitude cutoff after each complete batch of closed trades.", Order = 11, GroupName = "Parameters")]
        public bool AdaptiveEnabled { get; set; }

        [NinjaScriptProperty]
        [Range(5, 100)]
        [Display(Name = "AdaptiveWindow", Description = "Closed trades in a batch; after each complete batch the magnitude cutoff is set again.", Order = 12, GroupName = "Parameters")]
        public int AdaptiveWindow { get; set; }

        [NinjaScriptProperty]
        [Range(0.1, 1.0)]
        [Display(Name = "AdaptiveMinWinRate", Description = "Share of winners in the batch below which the cutoff is raised by a tenth (to at most three times MagnitudeThreshold). Above one half it is lowered by a twentieth (to at least half).", Order = 13, GroupName = "Parameters")]
        public double AdaptiveMinWinRate { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableRotation", Description = "Weigh the three energy and the three direction components by how often they were active in winning and in other trades.", Order = 14, GroupName = "Parameters")]
        public bool EnableRotation { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RotationWindow", Description = "Closed trades the weights are taken from. They are set again when the number kept is a multiple of AdaptiveWindow and holds at least three winners and three others.", Order = 15, GroupName = "Parameters")]
        public int RotationWindow { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "ErrorCorrectionMode", Description = "With AdaptiveEnabled: raise the cutoff by 15% when the average win of the buffer is below 0.8 average losses; lower it by a tenth when it is above 1.5 and more than 40% of the batch won.", Order = 16, GroupName = "Parameters")]
        public bool ErrorCorrectionMode { get; set; }

        [NinjaScriptProperty]
        [Range(5, int.MaxValue)]
        [Display(Name = "ErrorBufferSize", Description = "Closed trades in the buffer of the error correction (fewer until it is full).", Order = 17, GroupName = "Parameters")]
        public int ErrorBufferSize { get; set; }

        [NinjaScriptProperty]
        [Range(2, 50)]
        [Display(Name = "StateSmoothBars", Order = 18, GroupName = "Parameters")]
        public int StateSmoothBars { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableLongs", Order = 19, GroupName = "Parameters")]
        public bool EnableLongs { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableShorts", Order = 20, GroupName = "Parameters")]
        public bool EnableShorts { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LongStopTicks", Order = 21, GroupName = "Parameters")]
        public int LongStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ShortStopTicks", Order = 22, GroupName = "Parameters")]
        public int ShortStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "LongLimitOffsetTicks", Order = 23, GroupName = "Parameters")]
        public int LongLimitOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ShortLimitOffsetTicks", Order = 24, GroupName = "Parameters")]
        public int ShortLimitOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "LongCancelBars", Description = "Inactive. The historical managed long limit works for the next bar and can be requoted.", Order = 25, GroupName = "Parameters")]
        public int LongCancelBars { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ShortCancelBars", Description = "Inactive. The historical managed short limit works for the next bar and can be requoted.", Order = 26, GroupName = "Parameters")]
        public int ShortCancelBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxHoldMinutes", Description = "Inactive. The four-minute setting left the captured trades unchanged.", Order = 27, GroupName = "Parameters")]
        public int MaxHoldMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "BreakevenMinutes", Description = "Inactive. The six-minute setting left the captured trades unchanged.", Order = 28, GroupName = "Parameters")]
        public int BreakevenMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Contracts", Order = 29, GroupName = "Parameters")]
        public int Contracts { get; set; }

        [NinjaScriptProperty]
        [Range(1, 100)]
        [Display(Name = "MaxDailyTrades", Order = 30, GroupName = "Parameters")]
        public int MaxDailyTrades { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "ProfitTargetTicks", Order = 31, GroupName = "Parameters")]
        public int ProfitTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "BreakevenAtMFETicks", Description = "After a completed bar reaches this favorable distance, move the protective stop to the average entry price. Zero disables.", Order = 32, GroupName = "Parameters")]
        public int BreakevenAtMFETicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "CooldownBarsAfterLoss", Order = 33, GroupName = "Parameters")]
        public int CooldownBarsAfterLoss { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableSessionFilter", Order = 34, GroupName = "Parameters")]
        public bool EnableSessionFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionStartHour", Order = 35, GroupName = "Parameters")]
        public int SessionStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 24)]
        [Display(Name = "SessionEndHour", Order = 36, GroupName = "Parameters")]
        public int SessionEndHour { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableRegimeFilter", Order = 37, GroupName = "Parameters")]
        public bool EnableRegimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(20, int.MaxValue)]
        [Display(Name = "RegimePeriod", Order = 38, GroupName = "Parameters")]
        public int RegimePeriod { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "RegimeTrendFollow", Order = 39, GroupName = "Parameters")]
        public bool RegimeTrendFollow { get; set; }

        #endregion
    }
}
