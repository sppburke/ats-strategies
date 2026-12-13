// Generated per-future strategy: Strategy182PortfolioAcceleration_FGBL
// not recommended, not in the basket
// Future: FGBL (Eurex)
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
// Instrument FGBL 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -1.8515451850841513
// Sessions: 1935
// Trades: 730
// Net P&L (USD): -20451.550000000003
// Net USD/day: -10.569276485788116
// Annual return on 3× initial margin (%): -40.84068085369811
// Full-history in-sample Sharpe: -1.285017230677691
// 2024 onward in-sample Sharpe: -1.9767363528092197
// 2025–2026 in-sample Sharpe (full-history run slice): -1.9527707603963407
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 21769.885000000028
// Calmar: -0.1223459689575118
// Gross win rate (%): 48.90410958904109500
// Net win rate (%): 40.4109589041095900
// Trades/year: 95.06976744186046
// Average holding time (min): 113.0958904109589
// Worst day USD: -1714.1299999999999
// Worst day date: 2025-03-04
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
    public class Strategy182PortfolioAcceleration_FGBL : PublishedPortfolioCsvStrategyBase
    {
        protected override string ReferenceInstrument { get { return "NQ"; } }
        protected override void SetRuleDefaults() { ComparisonHours = 4;  Name = "Strategy182PortfolioAcceleration_FGBL"; ContractsPerEntry = 1; MaxContracts = 1; InputCsvPath = "C:\\ats\\inputs\\published-rules\\seven_hourly.csv"; }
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
