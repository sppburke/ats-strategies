// Generated per-future strategy: Strategy185PortfolioMomentum36_MNQ
// not recommended, not in the basket
// Future: MNQ (CME)
// Study: "Six published rules addendum (CSV inputs 2023-05-15 to 2026-11-13)" (2026-12-13)
// Source: Strategy185PortfolioMomentum36 (independent-strategies/published-rules/Strategy185PortfolioMomentum36.cs)
// Source SHA-256: 528cbac148447f1e51a680292e3752b3264ac4b65c266088348cdb11c0a3bcf1
// Source set SHA-256: 428fc07a1c39648a775a06d9cd9b9260dc6ab42d177af26de4ab22909daca287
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
// Instrument MNQ 12-26
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.26327284020739
// Sessions: 1965
// Trades: 478
// Net P&L (USD): 3656.359999999996
// Net USD/day: 1.8607430025445273
// Annual return on 3× initial margin (%): 3.3679549785652325
// Full-history in-sample Sharpe: 0.14820413614242559
// 2024 onward in-sample Sharpe: 0.23743363550761135
// 2025–2026 in-sample Sharpe (full-history run slice): 0.6071583601224818
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 5387.120000000009
// Calmar: 0.08704228542175042
// Gross win rate (%): 47.6987447698744800
// Net win rate (%): 47.0711297071129700
// Trades/year: 61.300763358778624
// Average holding time (min): 522.6778242677824
// Worst day USD: -1769.88
// Worst day date: 2026-07-30
// Capacity contracts: 2

// SPDX-License-Identifier: 0BSD
// Independent portfolio momentum rule from the December 6 array article, line 101. This file uses the lookback selected for its future.
// Noise estimation and execution defaults are independent assumptions.

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy185PortfolioMomentum36_MNQ : Strategy184PortfolioMomentum8
    {
        protected override void SetRuleDefaults()
        {
            base.SetRuleDefaults();
            LookbackHours = 42;
            Name = "Strategy185PortfolioMomentum36_MNQ";
            ContractsPerEntry = 1;
            MaxContracts = 1;
            InputCsvPath = "C:\\ats\\inputs\\published-rules\\seven_hourly.csv";
            NoiseWindowHours = 120;
            NoiseMultiplier = 1.5d;
        }
    }
}
