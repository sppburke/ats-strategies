// Generated per-future strategy: Strategy115Optimized_MES_S0
// Future: MES (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy115Optimized (independent-strategies/optimized/Strategy115Optimized.cs)
// Source SHA-256: b286efc3aebfaf33eb42536fe9f8db5257d8ab4bf0e3346e02941565ae49eca1
// Source set SHA-256: 532301198487150d50fa6e708825ffe62cd7e7206fe59dd5bc18325cebce536c
// Bar series: "60 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument MES 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.5879188293860503
// Sessions: 1958
// Trades: 2727
// Net P&L (USD): 4535.740000000009
// Net USD/day: 2.3165168539325887
// Annual return on 3× initial margin (%): 6.959368241996295
// Full-history in-sample Sharpe: 0.2932299580715582
// 2024 onward in-sample Sharpe: 0.8826077007005424
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.3210886170724049
// Max drawdown USD: 4086.4300000000094
// Calmar: 0.1428538472923826
// Gross win rate (%): 48.58819215254858700
// Net win rate (%): 46.1312797946461300
// Trades/year: 350.97242083758937
// Average holding time (min): 128.8929226255959
// Worst day USD: -814.38
// Worst day date: 2026-11-20
// Capacity contracts: 9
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
// NQ and MNQ: 60-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 60-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 115 (not the author's settings).
// Replica source: Strategy115Indep.cs
// New settings and replica defaults:
//   PfePeriod (default 14)
//   PfeSmooth (default 10)

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy115Optimized_MES_S0 : Strategy
    {
        public enum TradeDir { Long, Short, Both }

        private PFE efficiency;
        private SessionIterator sessions;
        private DateTime sessionEnd;
        private bool pnlCapReached;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy115Optimized_MES_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 115 (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 20;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IsInstantiatedOnEachOptimizationIteration = true;

                EnableTimeFilter = true;
                StartTime = 83000;
                EndTime = 120000;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDir.Both;
                Maxpnl = 50000000d;
                Minpnl = -50000000d;

                PfePeriod = 20;
                PfeSmooth = 10;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 60-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StartTime = 83000; EndTime = 120000; PfePeriod = 20;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                efficiency = PFE(Close, PfePeriod, PfeSmooth);
                sessions = new SessionIterator(Bars);
                sessionEnd = DateTime.MinValue;
                pnlCapReached = false;
            }
        }

        private bool InWindow(int now)
        {
            if (!EnableTimeFilter)
                return true;

            return StartTime <= EndTime
                ? now >= StartTime && now < EndTime
                : now >= StartTime || now < EndTime;
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(1, BarsRequiredToTrade))
                return;

            double realizedProfit = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            pnlCapReached |= realizedProfit >= Maxpnl || realizedProfit <= Minpnl;

            // The native session-close order handles the historical terminal bar.
            // A reversal submitted on the preceding bar can still fill at its open.
            if (State == State.Historical && IsExitOnSessionCloseStrategy)
            {
                if (Time[0] > sessionEnd)
                {
                    sessions.GetNextSession(Time[0], true);
                    sessionEnd = sessions.ActualSessionEnd;
                }

                if (Time[0] >= sessionEnd)
                    return;
            }

            MarketPosition position = Position.MarketPosition;
            if (!InWindow(ToTime(Time[0])))
            {
                if (FlattenAtWindowEnd && position == MarketPosition.Long)
                    ExitLong();
                else if (FlattenAtWindowEnd && position == MarketPosition.Short)
                    ExitShort();

                return;
            }

            if (pnlCapReached)
                return;

            if (IsRising(efficiency))
            {
                if (Direction != TradeDir.Short && position != MarketPosition.Long)
                    EnterLong(Quantity, "Buy");
            }
            else if (Direction != TradeDir.Long && position != MarketPosition.Short)
            {
                EnterShort(Quantity, "Sell short");
            }
        }

        [NinjaScriptProperty]
        [Display(Name = "EnableTimeFilter", Order = 1, GroupName = "Parameters")]
        public bool EnableTimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "StartTime", Order = 2, GroupName = "Parameters")]
        public int StartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "EndTime", Order = 3, GroupName = "Parameters")]
        public int EndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenAtWindowEnd", Order = 4, GroupName = "Parameters")]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", Order = 5, GroupName = "Parameters")]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Direction", Order = 6, GroupName = "Parameters")]
        public TradeDir Direction { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Maxpnl", Order = 7, GroupName = "Parameters")]
        public double Maxpnl { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Minpnl", Order = 8, GroupName = "Parameters")]
        public double Minpnl { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PfePeriod", Order = 1, GroupName = "0. Optimized version")]
        public int PfePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PfeSmooth", Order = 2, GroupName = "0. Optimized version")]
        public int PfeSmooth { get; set; }
    }
}
