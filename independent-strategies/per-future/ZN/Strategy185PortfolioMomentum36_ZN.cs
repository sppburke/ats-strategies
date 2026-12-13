// Generated per-future strategy: Strategy185PortfolioMomentum36_ZN
// not recommended, not in the basket
// Future: ZN (CBOT)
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
// Instrument ZN 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -1.7197570114268743
// Sessions: 1961
// Trades: 452
// Net P&L (USD): -19361.460000000006
// Net USD/day: -9.873258541560432
// Annual return on 3× initial margin (%): -40.21108933290067
// Full-history in-sample Sharpe: -1.3357654058261847
// 2024 onward in-sample Sharpe: -2.1743784834514086
// 2025–2026 in-sample Sharpe (full-history run slice): -2.8803463055925222
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 19820.774999999896
// Calmar: -0.12552794492007716
// Gross win rate (%): 44.6902654867256600
// Net win rate (%): 36.9469026548672600
// Trades/year: 58.084650688424276
// Average holding time (min): 468.58407079646014
// Worst day USD: -910.23
// Worst day date: 2024-08-05
// Capacity contracts: 0

// SPDX-License-Identifier: 0BSD
// Independent portfolio momentum rule from the December 6 array article, line 101. This file uses the lookback selected for its future.
// Noise estimation and execution defaults are independent assumptions.

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy185PortfolioMomentum36_ZN : Strategy184PortfolioMomentum8
    {
        protected override void SetRuleDefaults()
        {
            base.SetRuleDefaults();
            LookbackHours = 30;
            Name = "Strategy185PortfolioMomentum36_ZN";
            ContractsPerEntry = 1;
            MaxContracts = 1;
            InputCsvPath = "C:\\ats\\inputs\\published-rules\\seven_hourly.csv";
            NoiseWindowHours = 168;
            NoiseMultiplier = 1.5d;
        }
    }
}
