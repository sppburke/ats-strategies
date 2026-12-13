// Generated per-future strategy: Strategy184PortfolioMomentum8_ZB
// not recommended, not in the basket
// Future: ZB (CBOT)
// Study: "Six published rules addendum (CSV inputs 2023-05-15 to 2026-11-13)" (2026-12-13)
// Source: Strategy184PortfolioMomentum8 (independent-strategies/published-rules/Strategy184PortfolioMomentum8.cs)
// Source SHA-256: 38beb644e3f5bbdcc878a981c307db49f756b755fdd37bbbd01213005ef0d9a4
// Source set SHA-256: 61aa5f4f6a567f833f69e865ea267db33b365c25a5bb9257da97c4fc8bd5528f
// Bar series: "60 Minute (<Use instrument settings>)"
// Statistics are from the verified full-history screening grid.
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The author published these rules. This study screened settings on data through December 2026.
// Set InputCsvPath to the location of seven_hourly.csv (SHA-256 c175f86049be1c74ae1e745c45bd26a1db701a12f05dd1cc4d42644930852f61). Its recorded coverage is 2023-05-15 to 2026-11-13.
// Fill resolution Standard
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ZB 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -2.6259180855752446
// Sessions: 1961
// Trades: 645
// Net P&L (USD): -56126.149999999994
// Net USD/day: -28.621188169301373
// Annual return on 3× initial margin (%): -59.07075690961463
// Full-history in-sample Sharpe: -1.9761063176895792
// 2024 onward in-sample Sharpe: -3.047465701840734
// 2025–2026 in-sample Sharpe (full-history run slice): -3.0988900812451354
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 56336.66000000037
// Calmar: -0.12802568378501492
// Gross win rate (%): 42.79069767441860400
// Net win rate (%): 33.0232558139534900
// Trades/year: 82.88628250892401
// Average holding time (min): 209.7674418604651
// Worst day USD: -3695.74
// Worst day date: 2024-11-06
// Capacity contracts: 0

// SPDX-License-Identifier: 0BSD
// Independent portfolio momentum rule from the December 6 array article, line 101. This file uses the lookback and
// sample-deviation window selected for its future. The publication leaves the noise-estimation window and convention open.
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy184PortfolioMomentum8_ZB : PublishedPortfolioCsvStrategyBase
    {
        protected override string ReferenceInstrument { get { return "NQ"; } }
        protected override void SetRuleDefaults() { LookbackHours = 6; NoiseWindowHours = 168; NoiseMultiplier = 1.5d;  Name = "Strategy184PortfolioMomentum8_ZB"; ContractsPerEntry = 1; MaxContracts = 1; InputCsvPath = "C:\\ats\\inputs\\published-rules\\seven_hourly.csv"; }
        protected override bool RuleSettingsValid()
        {
            return LookbackHours >= 1 && LookbackHours <= 8760
                && NoiseWindowHours >= 2 && NoiseWindowHours <= 8760
                && Finite(NoiseMultiplier) && NoiseMultiplier >= 0 && NoiseMultiplier <= 100;
        }
        protected override bool TryGetRuleSignal(int row, DateTime utcHourEnd, bool allowNewPosition, out int signal)
        {
            signal = 0;
            double total;
            double noise;
            if (!TrySum(row, LookbackHours, false, out total) || !TrySampleDeviation(row, NoiseWindowHours, false, out noise))
                return false;
            signal = MomentumDirection(total, noise, LookbackHours, NoiseMultiplier);
            return true;
        }
        [NinjaScriptProperty]
        [Range(1, 8760)]
        [Display(Name = "LookbackHours", GroupName = "Rule", Order = 0)]
        public int LookbackHours { get; set; }
        [NinjaScriptProperty]
        [Range(2, 8760)]
        [Display(Name = "NoiseWindowHours", GroupName = "Rule", Order = 1)]
        public int NoiseWindowHours { get; set; }
        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "NoiseMultiplier", GroupName = "Rule", Order = 2)]
        public double NoiseMultiplier { get; set; }
    }
}
