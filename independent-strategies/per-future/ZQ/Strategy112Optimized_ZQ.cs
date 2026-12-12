// Generated per-future strategy: Strategy112Optimized_ZQ
// not recommended, not in the basket
// Future: ZQ (CBOT)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy112Optimized (independent-strategies/optimized/Strategy112Optimized.cs)
// Source SHA-256: a6beb67d37c9f44382c4cb2c2e76d0c0415440949e2cbb52f68408be1ba08d5c
// Source set SHA-256: 661acdb5059095ca7a54db06a994413322b22b65ac3e2311f3cdb2dcae4155f2
// Bar series: "8 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ZQ 12-26
// Installed DLL SHA-256: f9a4bdff3b7baf8e3b821b73c930067b2fbf20a33686c9366e10fce74a361b68
// Finalist or screening score: -0.8893373939334918
// Sessions: 1951
// Trades: 173
// Net P&L (USD): -983.5025
// Net USD/day: -0.5041017426960533
// Annual return on 3× initial margin (%): -17.143541047153228
// Full-history in-sample Sharpe: -1.182988157300831
// 2024 onward in-sample Sharpe: -0.5956866305661526
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): -1.6647650046498605
// Max drawdown USD: 1078.0575
// Calmar: -0.1178356805266931
// Gross win rate (%): 49.1329479768786100
// Net win rate (%): 49.1329479768786100
// Trades/year: 22.345463864684778
// Average holding time (min): 17.87861271676301
// Worst day USD: -75.405
// Worst day date: 2023-03-14
// Capacity contracts: 0
// The walk-forward and holdout figures test settings chosen on pre-2025 results from grids scaled with 2025–2026 volatility and are therefore optimistic.
//
// Distance scale relative to NQ. Factor = 2024-12-31 ratio ÷ 2026-12-08 ratio.
//
// | Future | Factor |
// | --- | ---: |
// | CL | 1.568 |
// | ES | 1.086 |
// | FESX | 1.319 |
// | FGBL | 2.716 |
// | FGBM | 2.581 |
// | FGBS | 2.415 |
// | MES | 1.092 |
// | MNQ | 1.002 |
// | NG | 1.465 |
// | NQ | 1.000 |
// | TN | 2.281 |
// | UB | 2.448 |
// | ZB | 2.210 |
// | ZC | 1.926 |
// | ZF | 2.266 |
// | ZN | 2.210 |
// | ZQ | 1.700 |
// | ZT | 2.320 |

// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 8-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 8-minute bars, and set LongStopTicks = 10, ShortStopTicks = 19, LongLimitOffsetTicks = 2, ShortLimitOffsetTicks = 1, ProfitTargetTicks = 98.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 112 (not the author's settings).
// Source: Strategy112Indep.cs.
// New settings: SignalRampStart, SignalRampWidth, RocDirectionWeight, ObvDirectionWeight,
// BarStructureDirectionWeight, RocClipPercent, HaltAfterSessionExit.

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy112Optimized_ZQ : Strategy
    {
        private const string LongSignal = "PolarLong";
        private const string ShortSignal = "PolarShort";
        private const string SessionCloseSignal = "Exit on session close";

        // Running mean of the last `period` values, with the arithmetic of NinjaTrader's SMA on closed bars.
        private sealed class RunningMean
        {
            private readonly double[] window;
            private double sum;
            private int slot;
            private int count;

            public RunningMean(int period)
            {
                window = new double[period];
            }

            public double Add(double value)
            {
                sum = sum + value - (count >= window.Length ? window[slot] : 0);
                window[slot] = value;
                if (++slot == window.Length)
                    slot = 0;
                if (count < window.Length)
                    count++;
                return sum / count;
            }
        }

        private RunningMean shortRangeMean;
        private RunningMean referenceRangeMean;
        private RunningMean averageRange;
        private RunningMean averageVolume;
        private RunningMean averageObv;
        private RunningMean regime;
        private RunningMean barStructure;
        private int computedBars;               // bars taken into the running sums
        private double obv;
        private double lastRange;
        private double lastRangeMean;
        private double lastShortMean;
        private double lastReferenceMean;
        private double lastVolumeMean;
        private double lastObvMean;
        private double lastRegime;
        private double lastBody;
        private double magnitude;
        private double previousMagnitude;
        private double direction;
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
                Name = "Strategy112Optimized_ZQ";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 112 (not the author's settings).";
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
                CompressionThreshold = 0.4d;
                ATRLookback = 14;
                ATRAvgLookback = 50;
                VolumeLookback = 20;
                ROCPeriod = 20;
                OBVSmaPeriod = 100;
                BarStructureLookback = 5;
                MagnitudeThreshold = 0.5d;
                DirectionThreshold = 0.2d;
                AdaptiveEnabled = false;
                AdaptiveWindow = 20;
                AdaptiveMinWinRate = 0.3d;
                EnableRotation = false;
                RotationWindow = 50;
                ErrorCorrectionMode = false;
                ErrorBufferSize = 30;
                StateSmoothBars = 5;
                EnableLongs = true;
                EnableShorts = true;
                LongStopTicks = 1;
                ShortStopTicks = 1;
                LongLimitOffsetTicks = 1;
                ShortLimitOffsetTicks = 1;
                LongCancelBars = 10;
                ShortCancelBars = 3;
                MaxHoldMinutes = 240;
                BreakevenMinutes = 0;
                Contracts = 1;
                MaxDailyTrades = 100;
                ProfitTargetTicks = 1;
                BreakevenAtMFETicks = 0;
                CooldownBarsAfterLoss = 10;
                EnableSessionFilter = false;
                SessionStartHour = 12;
                SessionEndHour = 16;
                EnableRegimeFilter = true;
                RegimePeriod = 500;
                RegimeTrendFollow = false;

                SignalRampStart = 0.8d;
                SignalRampWidth = 1.2d;
                RocDirectionWeight = 0.5d;
                ObvDirectionWeight = 0.3d;
                BarStructureDirectionWeight = 0.2d;
                RocClipPercent = 1d;
                HaltAfterSessionExit = false;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 8-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                MagnitudeThreshold = 0.5d; DirectionThreshold = 0.2d; LongStopTicks = 1; ShortStopTicks = 1; ProfitTargetTicks = 1;
                HaltAfterSessionExit = false;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                // The keyed build's windows live in buffers of `bufferBars` values that start at bar BarsRequiredToTrade:
                // a longer range or volume window is cut to the buffer, and a rate of change that does not fit is zero.
                bufferBars = Math.Max(CompressionLookback, Math.Max(ATRAvgLookback, OBVSmaPeriod));
                ResetSums();
                magnitude = 0.0;
                previousMagnitude = 0.0;
                direction = 0.0;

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
                rotationWeights = new double[] { 1, 1, 1, RocDirectionWeight, ObvDirectionWeight, BarStructureDirectionWeight };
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

            // Advance the sums from bar zero even while entry is gated or a position is open.
            AdvanceSums();
            double rangeMean = lastRangeMean;
            double rangeRatio = rangeMean > 0 ? lastRange / rangeMean : 1.0;
            double compression = UnitInterval(1.0 - rangeRatio / CompressionThreshold);

            // Both ATR panel windows are current-inclusive means of high minus low.
            double referenceMean = lastReferenceMean;
            double shortMean = lastShortMean;
            double rangeExpansion = referenceMean > 0 ? shortMean / referenceMean : 1.0;
            double volumeMean = lastVolumeMean;
            double relativeVolume = volumeMean > 0 ? Volume[0] / volumeMean : 1.0;
            double expansion = UnitInterval((rangeExpansion - SignalRampStart) / SignalRampWidth);
            double surge = UnitInterval((relativeVolume - SignalRampStart) / SignalRampWidth);
            double weightedCompression = compression * rotationWeights[0];
            double weightedExpansion = expansion * rotationWeights[1];
            double weightedSurge = surge * rotationWeights[2];
            double rawMagnitude = Math.Sqrt((weightedCompression * weightedCompression
                + weightedExpansion * weightedExpansion + weightedSurge * weightedSurge) / energyWeightSquares);

            // Both states start on the bar before the first eligible one, with that bar's raw value.
            double alpha = 2.0 / (StateSmoothBars + 1.0);
            previousMagnitude = magnitude;
            magnitude = CurrentBar < firstEligibleBar ? rawMagnitude
                : alpha * rawMagnitude + (1.0 - alpha) * previousMagnitude;

            double referenceClose = ROCPeriod < bufferBars ? Close[Math.Min(CurrentBar, ROCPeriod)] : 0.0;
            double roc = referenceClose > 0 ? 100.0 * (Close[0] - referenceClose) / referenceClose : 0.0;
            roc = Math.Max(-RocClipPercent, Math.Min(RocClipPercent, roc));
            double flow = Math.Sign(obv - lastObvMean);
            double body = lastBody;
            double rawDirection = rotationWeights[3] * roc + rotationWeights[4] * flow + rotationWeights[5] * body;
            direction = CurrentBar < firstEligibleBar ? rawDirection
                : alpha * rawDirection + (1.0 - alpha) * direction;
            double energy = magnitude;
            double signedDirection = direction;

            // A capped calendar date also suppresses a new MFE stop adjustment.
            if (entriesToday >= MaxDailyTrades)
                return;
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                UpdateBreakevenStop();
                return;
            }

            if (CurrentBar < firstEligibleBar || Bars.IsLastBarOfSession
                || (HaltAfterSessionExit && historicalSessionExit))
                return;
            if (lastLossBar >= 0 && CurrentBar - lastLossBar < CooldownBarsAfterLoss)
                return;
            if (EnableSessionFilter && !InSessionWindow(Time[0].Hour))
                return;
            double cutoff = AdaptiveEnabled ? adaptiveMagnitude : MagnitudeThreshold;
            if (energy <= cutoff || energy <= previousMagnitude
                || Math.Abs(signedDirection) < DirectionThreshold)
                return;

            bool isLong = signedDirection > 0;
            // The filter's window of closes starts at bar BarsRequiredToTrade and acts once it holds RegimePeriod of them.
            if (EnableRegimeFilter && CurrentBar >= (long)RegimePeriod + BarsRequiredToTrade - 1)
            {
                double gap = Close[0] - lastRegime;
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

        private void ResetSums()
        {
            shortRangeMean = new RunningMean(Math.Min(ATRLookback, bufferBars));
            referenceRangeMean = new RunningMean(ATRAvgLookback);
            averageRange = new RunningMean(CompressionLookback);
            averageVolume = new RunningMean(Math.Min(VolumeLookback, bufferBars));
            averageObv = new RunningMean(OBVSmaPeriod);
            regime = new RunningMean(RegimePeriod);
            barStructure = new RunningMean(BarStructureLookback);
            obv = 0.0;
            computedBars = 0;
        }

        // The sums take every bar once. Bars types that remove their last bar start them again.
        private void AdvanceSums()
        {
            if (computedBars > CurrentBar)
                ResetSums();
            while (computedBars <= CurrentBar)
            {
                int ago = CurrentBar - computedBars;
                double close = Close[ago];
                lastRange = High[ago] - Low[ago];
                lastRangeMean = averageRange.Add(lastRange);
                lastReferenceMean = referenceRangeMean.Add(lastRange);
                lastShortMean = shortRangeMean.Add(lastRange);
                double volume = Volume[ago];
                lastVolumeMean = averageVolume.Add(volume);
                if (computedBars > 0)
                {
                    double before = Close[ago + 1];
                    obv = close > before ? obv + volume : close < before ? obv - volume : obv;
                }
                lastObvMean = averageObv.Add(obv);
                lastRegime = regime.Add(close);
                lastBody = barStructure.Add(Math.Sign(close - Open[ago]));
                computedBars++;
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

        #region Optimized version
        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "SignalRampStart", Order = 1, GroupName = "0. Optimized version")]
        public double SignalRampStart { get; set; }

        [NinjaScriptProperty]
        [Range(double.Epsilon, double.MaxValue)]
        [Display(Name = "SignalRampWidth", Order = 2, GroupName = "0. Optimized version")]
        public double SignalRampWidth { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "RocDirectionWeight", Order = 3, GroupName = "0. Optimized version")]
        public double RocDirectionWeight { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "ObvDirectionWeight", Order = 4, GroupName = "0. Optimized version")]
        public double ObvDirectionWeight { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "BarStructureDirectionWeight", Order = 5, GroupName = "0. Optimized version")]
        public double BarStructureDirectionWeight { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "RocClipPercent", Order = 6, GroupName = "0. Optimized version")]
        public double RocClipPercent { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "HaltAfterSessionExit", Order = 7, GroupName = "0. Optimized version")]
        public bool HaltAfterSessionExit { get; set; }
        #endregion
    }
}
