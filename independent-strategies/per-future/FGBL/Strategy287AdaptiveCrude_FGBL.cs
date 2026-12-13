// Generated per-future strategy: Strategy287AdaptiveCrude_FGBL
// not recommended, not in the basket
// Future: FGBL (Eurex)
// Study: "Six published rules addendum (CSV inputs 2023-05-15 to 2026-11-13)" (2026-12-13)
// Source: Strategy287AdaptiveCrude (independent-strategies/published-rules/Strategy287AdaptiveCrude.cs)
// Source SHA-256: cf47b09ecb7bbf3041d8adfeaa4545a4ff50487812ab33b46767e287bbe623a5
// Source set SHA-256: 9ba02a2fa863c98a2610bc9e2e12c853b49cded8d4bef8653b3789554cc8a75f
// Bar series: "60 Minute (<Use instrument settings>)"
// Statistics are from the verified full-history screening grid.
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The author published these rules. This study screened settings on data through December 2026.
// Set InputCsvPath to the location of cl_example_hourly.csv (SHA-256 83c63ac0326d2f15c2def62491a6f3e753aa66fd4a08925df32824301e85248b). Its recorded coverage is 2023-05-15 to 2026-11-13.
// Fill resolution Standard
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument FGBL 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -0.7212550767451095
// Sessions: 1935
// Trades: 1400
// Net P&L (USD): -16061.599999999999
// Net USD/day: -8.300568475452195
// Annual return on 3× initial margin (%): -32.07417919911975
// Full-history in-sample Sharpe: -0.4980393028523788
// 2024 onward in-sample Sharpe: -0.47715274312525685
// 2025–2026 in-sample Sharpe (full-history run slice): -0.6063495150461904
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 17547.67999999998
// Calmar: -0.11920340784730264
// Gross win rate (%): 47.1428571428571400
// Net win rate (%): 41.8571428571428600
// Trades/year: 182.32558139534885
// Average holding time (min): 289.62857142857143
// Worst day USD: -1936.4299999999998
// Worst day date: 2023-08-23
// Capacity contracts: 0

// SPDX-License-Identifier: 0BSD
// Independent adaptive CL rule, Dec 6 array article line 105.
// The selected settings define the lookbacks, noise multipliers, sample-deviation window and training length for this future.
// Fitness is gross points of the chart instrument from an issued signal times the FOLLOWING bar's
// close-minus-open, not portfolio/CL-strategy P&L. No commissions/slippage are
// deducted from this selection score; actual Analyzer execution has its own costs. The input signal remains CL-book P&L.
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy287AdaptiveCrude_FGBL : PublishedPortfolioCsvStrategyBase
    {
        private const int CandidateCount = 25;
        private double[] scores;
        private Queue<double[]> rewards;
        private int[] issuedSignals;
        private DateTime issuedAt;

        protected override string ReferenceInstrument { get { return "CL"; } }
        protected override void SetRuleDefaults()
        {
            LookbackBaseHours = 4;
            NoiseWindowHours = 168;
            NoiseStart = 0d;
            NoiseStep = 0.75d;
            TrainingBars = 144;
            MinimumTrainingBars = 24;
            Name = "Strategy287AdaptiveCrude_FGBL";
            ContractsPerEntry = 1;
            MaxContracts = 1;
            InputCsvPath = "C:\\ats\\inputs\\published-rules\\cl_example_hourly.csv";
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
