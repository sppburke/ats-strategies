// Generated per-future strategy: Strategy134Optimized_ZF
// not recommended, not in the basket
// Future: ZF (CBOT)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy134Optimized (independent-strategies/optimized/Strategy134Optimized.cs)
// Source SHA-256: f21a2653930db6de19e715f4a02d48b3bd5e29be9e41cf2e56bad5106cb4dc10
// Source set SHA-256: eaf6ea53dd9a94286a00bb8358bd2121c96a10fff8c7736f6a97162f1c4b7111
// Bar series: "21 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ZF 03-27
// Installed DLL SHA-256: f9a4bdff3b7baf8e3b821b73c930067b2fbf20a33686c9366e10fce74a361b68
// Finalist or screening score: 0.28211798740801713
// Sessions: 1960
// Trades: 237
// Net P&L (USD): 823.1524999999992
// Net USD/day: 0.4199757653061221
// Annual return on 3× initial margin (%): 2.5656701298701274
// Full-history in-sample Sharpe: 0.13948295091895416
// 2024 onward in-sample Sharpe: 0.4247530238970801
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): -1.0198655613972851
// Max drawdown USD: 1704.3300000000002
// Calmar: 0.06209706621202628
// Gross win rate (%): 46.83544303797468300
// Net win rate (%): 42.61603375527426300
// Trades/year: 30.47142857142857
// Average holding time (min): 252.8987341772152
// Worst day USD: -417.7425
// Worst day date: 2023-08-10
// Capacity contracts: 6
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
// NQ and MNQ: 21-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 21-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 134 (not the author's settings).
// Replica source: Strategy134Indep.cs
// New settings and replica defaults:
//   PriorCloseBarsAgo (default 1)

using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy134Optimized_ZF : Strategy
    {
        public enum TradeDir { Long, Short, Both }

        private const string LongEntry = "BounceOffSupport";
        private const string ShortEntry = "RejectionFromResistance";
        private const string LongExit = "ExitLong";
        private const string ShortExit = "ExitShort";

        private Swing swing;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy134Optimized_ZF";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 134 (not the author's settings).";
                Calculate = Calculate.OnBarClose;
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
                BarsRequiredToTrade = 20;
                IsInstantiatedOnEachOptimizationIteration = true;

                EnableTimeFilter = true;
                StartTime = 102000;
                EndTime = 113500;
                FlattenAtWindowEnd = false;
                Quantity = 1;
                Direction = TradeDir.Both;
                SwingStrength = 6;

                PriorCloseBarsAgo = 2;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 21-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StartTime = 102000; EndTime = 113500; SwingStrength = 6; PriorCloseBarsAgo = 2;
            }
            else if (State == State.DataLoaded)
            {
                swing = Swing(SwingStrength);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade || CurrentBar < PriorCloseBarsAgo)
                return;

            if (EnableTimeFilter && !IsInWindow(ToTime(Time[0])))
            {
                if (FlattenAtWindowEnd && Position.MarketPosition == MarketPosition.Long)
                    ExitLong(LongExit, LongEntry);
                else if (FlattenAtWindowEnd && Position.MarketPosition == MarketPosition.Short)
                    ExitShort(ShortExit, ShortEntry);
                return;
            }

            double support = swing.SwingLow[0];
            double resistance = swing.SwingHigh[0];
            double close = Close[0];

            if (Position.MarketPosition == MarketPosition.Long)
            {
                if (support != 0 && close < support)
                    ExitLong(LongExit, LongEntry);
                return;
            }

            if (Position.MarketPosition == MarketPosition.Short)
            {
                if (resistance != 0 && close > resistance)
                    ExitShort(ShortExit, ShortEntry);
                return;
            }

            if (support == 0 || resistance == 0)
                return;

            double previousClose = Close[PriorCloseBarsAgo];
            if (Direction != TradeDir.Short && previousClose <= support && close > support)
                EnterLong(Quantity, LongEntry);
            else if (Direction != TradeDir.Long && previousClose >= resistance && close < resistance)
                EnterShort(Quantity, ShortEntry);
        }

        private bool IsInWindow(int now)
        {
            if (StartTime <= EndTime)
                return now >= StartTime && now < EndTime;

            return now >= StartTime || now < EndTime;
        }

        #region Properties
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
        [Range(1, int.MaxValue)]
        [Display(Name = "SwingStrength", Order = 7, GroupName = "Parameters")]
        public int SwingStrength { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PriorCloseBarsAgo", Order = 1, GroupName = "0. Optimized version")]
        public int PriorCloseBarsAgo { get; set; }
        #endregion
    }
}
