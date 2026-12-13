// Generated per-future strategy: Strategy182PortfolioAcceleration_ZT
// not recommended, not in the basket
// Future: ZT (CBOT)
// Study: "Six published rules addendum (CSV inputs 2023-05-15 to 2026-11-13)" (2026-12-13)
// Source: Strategy182PortfolioAcceleration (independent-strategies/published-rules/Strategy182PortfolioAcceleration.cs)
// Source SHA-256: e200972da842cb35bf739dba335f666ea40308b0f3c47e3459a8972c30a18b89
// Source set SHA-256: 3ffd850c0ec45729079e24c5da1b1b075fce691f48767ce2afb0d66cbf00f801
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
// Instrument ZT 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -3.5965632505845675
// Sessions: 1961
// Trades: 1210
// Net P&L (USD): -26859.050000000003
// Net USD/day: -13.696608873023969
// Annual return on 3× initial margin (%): -87.1602382828798
// Full-history in-sample Sharpe: -3.1154975334418418
// 2024 onward in-sample Sharpe: -4.632198773248405
// 2025–2026 in-sample Sharpe (full-history run slice): -4.919979800186543
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 27437.115000000238
// Calmar: -0.12579840978185974
// Gross win rate (%): 43.7190082644628100
// Net win rate (%): 29.42148760330578500
// Trades/year: 155.49209586945437
// Average holding time (min): 146.21900826446281
// Worst day USD: -909.4775
// Worst day date: 2023-12-13
// Capacity contracts: 0

// SPDX-License-Identifier: 0BSD
// Independent rule from the Dec 6 array article, line 102. Missing deployment
// details are explicit choices in PublishedPortfolioCsvStrategyBase.cs.
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy182PortfolioAcceleration_ZT : PublishedPortfolioCsvStrategyBase
    {
        protected override string ReferenceInstrument { get { return "NQ"; } }
        protected override void SetRuleDefaults() { ComparisonHours = 6;  Name = "Strategy182PortfolioAcceleration_ZT"; ContractsPerEntry = 1; MaxContracts = 1; InputCsvPath = "C:\\ats\\inputs\\published-rules\\seven_hourly.csv"; }
        protected override bool RuleSettingsValid() { return ComparisonHours >= 1 && ComparisonHours <= 8760; }

        protected override bool TryGetRuleSignal(int row, DateTime utcHourEnd, bool allowNewPosition, out int signal)
        {
            signal = 0;
            double recent;
            double prior;
            // Requiring the full 2H window prevents either half from crossing a gap.
            double full;
            if (!TrySum(row, ComparisonHours * 2, false, out full)
                || !TrySum(row, ComparisonHours, false, out recent)
                || !TrySum(row - ComparisonHours, ComparisonHours, false, out prior))
                return false;
            if (recent > 0 && prior > 0 && recent > prior)
                signal = 1;
            else if (recent < 0 && prior < 0 && recent < prior)
                signal = -1;
            return true;
        }

        [NinjaScriptProperty]
        [Range(1, 8760)]
        [Display(Name = "ComparisonHours", GroupName = "Rule", Order = 0)]
        public int ComparisonHours { get; set; }
    }
}
