// SPDX-License-Identifier: 0BSD
// Independent adaptive CL rule, Dec 6 array article line 105.
// Undisclosed choices are explicit: lookbacks 3,6,12,24,48; noise multipliers
// 0,.5,1,1.5,2; 168-hour sample SD; last 120 eligible forward bars, minimum 24.
// Fitness is gross points of the chart instrument from an issued signal times the FOLLOWING bar's
// close-minus-open, not portfolio/CL-strategy P&L. No commissions/slippage are
// deducted from this selection score; actual Analyzer execution has its own costs. The input signal remains CL-book P&L.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy287AdaptiveCrude : PublishedPortfolioCsvStrategyBase
    {
        private const int CandidateCount = 25;
        private double[] scores;
        private Queue<double[]> rewards;
        private int[] issuedSignals;
        private DateTime issuedAt;

        protected override string ReferenceInstrument { get { return "CL"; } }
        protected override void SetRuleDefaults()
        {
            LookbackBaseHours = 3;
            NoiseWindowHours = 168;
            NoiseStart = 0;
            NoiseStep = 0.5;
            TrainingBars = 120;
            MinimumTrainingBars = 24;
        }
        protected override bool RuleSettingsValid()
        {
            return LookbackBaseHours >= 1 && LookbackBaseHours <= 168
                && NoiseWindowHours >= 2 && NoiseWindowHours <= 8760
                && Finite(NoiseStart) && NoiseStart >= 0 && NoiseStart <= 100
                && Finite(NoiseStep) && NoiseStep >= 0.01 && NoiseStep <= 100
                && TrainingBars >= 1 && TrainingBars <= 8760
                && MinimumTrainingBars >= 1 && MinimumTrainingBars <= TrainingBars;
        }
        protected override void ResetRuleState()
        {
            scores = new double[CandidateCount];
            rewards = new Queue<double[]>();
            issuedSignals = null;
            issuedAt = DateTime.MinValue;
        }

        protected override bool TryGetRuleSignal(int row, DateTime utcHourEnd, bool allowNewPosition, out int signal)
        {
            signal = 0;
            double noise;
            double[] sums = new double[5];
            if (!TrySampleDeviation(row, NoiseWindowHours, true, out noise))
                return false;
            for (int i = 0; i < 5; ++i)
                if (!TrySum(row, LookbackBaseHours * (1 << i), true, out sums[i]))
                    return false;

            // Only a signal already issued at t-1 may earn the return of (t-1,t].
            // Session starts and skipped chart hours have no comparable forward
            // bar: discard that pending reward, preserving earlier valid scores.
            if (issuedSignals != null && !Bars.IsFirstBarOfSession
                && utcHourEnd - issuedAt == TimeSpan.FromHours(1))
            {
                double forwardReturn = Close[0] - Open[0];
                if (!Finite(forwardReturn))
                    return false;
                double[] reward = new double[CandidateCount];
                for (int i = 0; i < CandidateCount; ++i)
                {
                    reward[i] = issuedSignals[i] * forwardReturn;
                    scores[i] += reward[i];
                    if (!Finite(scores[i]))
                        return false;
                }
                rewards.Enqueue(reward);
                if (rewards.Count > TrainingBars)
                {
                    double[] expired = rewards.Dequeue();
                    for (int i = 0; i < CandidateCount; ++i)
                        scores[i] -= expired[i];
                }
            }

            int[] next = new int[CandidateCount];
            for (int lookback = 0; lookback < 5; ++lookback)
                for (int threshold = 0; threshold < 5; ++threshold)
                    next[lookback * 5 + threshold] = MomentumDirection(sums[lookback], noise,
                        LookbackBaseHours * (1 << lookback), NoiseStart + threshold * NoiseStep);

            if (rewards.Count >= MinimumTrainingBars)
            {
                int best = 0;
                for (int i = 1; i < CandidateCount; ++i)
                    if (scores[i] > scores[best])
                        best = i;
                // Ties use the smaller lookback, then the smaller noise multiplier.
                signal = next[best];
            }
            // No new position or candidate issuance on the terminal session bar.
            issuedSignals = allowNewPosition ? next : null;
            issuedAt = utcHourEnd;
            return true;
        }

        [NinjaScriptProperty]
        [Range(1, 168)]
        [Display(Name = "LookbackBaseHours", GroupName = "Rule", Order = 0)]
        public int LookbackBaseHours { get; set; }
        [NinjaScriptProperty]
        [Range(2, 8760)]
        [Display(Name = "NoiseWindowHours", GroupName = "Rule", Order = 1)]
        public int NoiseWindowHours { get; set; }
        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "NoiseStart", GroupName = "Rule", Order = 2)]
        public double NoiseStart { get; set; }
        [NinjaScriptProperty]
        [Range(0.01, 100.0)]
        [Display(Name = "NoiseStep", GroupName = "Rule", Order = 3)]
        public double NoiseStep { get; set; }
        [NinjaScriptProperty]
        [Range(1, 8760)]
        [Display(Name = "TrainingBars", GroupName = "Training", Order = 0)]
        public int TrainingBars { get; set; }
        [NinjaScriptProperty]
        [Range(1, 8760)]
        [Display(Name = "MinimumTrainingBars", GroupName = "Training", Order = 1)]
        public int MinimumTrainingBars { get; set; }
    }
}
