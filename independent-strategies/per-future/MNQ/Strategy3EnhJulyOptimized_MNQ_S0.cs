// Generated per-future strategy: Strategy3EnhJulyOptimized_MNQ_S0
// Future: MNQ (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy3EnhJulyOptimized (independent-strategies/optimized/Strategy3EnhJulyOptimized.cs)
// Source SHA-256: 1315389fa4719dbc840b326a54a352f54c727aab09298142520916cb4786a8a4
// Source set SHA-256: ec5fffb1d8978c75666de28e20edda0c8b2502b4b03db94e2768654608b1d63e
// Bar series: "47 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution High (Minute/1)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument MNQ 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.47322693597975307
// Sessions: 1965
// Trades: 2654
// Net P&L (USD): 16170.479999999996
// Net USD/day: 8.229251908396945
// Annual return on 3× initial margin (%): 14.89499081649224
// Full-history in-sample Sharpe: 0.4134833452108165
// 2024 onward in-sample Sharpe: 0.5329705267486897
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.696160973105501
// Max drawdown USD: 10147.560000000029
// Calmar: 0.20436158849181718
// Gross win rate (%): 44.34815373021853700
// Net win rate (%): 43.74529012810851600
// Trades/year: 340.36030534351147
// Average holding time (min): 283.21439336850034
// Worst day USD: -1509.76
// Worst day date: 2025-04-04
// Capacity contracts: 1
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
// NQ and MNQ: 47-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 47-minute bars, and set StopLossTicks = 24, TakeProfitTicks = 48.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 3 Enhanced (July) (not the author's settings).
// Replica source: Strategy3EnhJulyIndep.cs
// New settings: none. The replica already exposes the PFE lengths, window and brackets.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy3EnhJulyOptimized_MNQ_S0 : Strategy
    {
        public enum TradeDir { Long, Short, Both }

        private const string LongSignal = "L";
        private const string ShortSignal = "S";
        private PFE pfe;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy3EnhJulyOptimized_MNQ_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 3 Enhanced (July) (not the author's settings).";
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
                DefaultQuantity = 1;

                EnableTimeFilter = true;
                StartTime = 90000;
                EndTime = 113000;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDir.Both;
                UseStopLoss = false;
                StopLossTicks = 120;
                UseTakeProfit = false;
                TakeProfitTicks = 240;
                PFEPeriod = 14;
                PFESmoothing = 10;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 47-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StartTime = 90000; EndTime = 113000; StopLossTicks = 120; TakeProfitTicks = 240;
            }
            else if (State == State.Configure)
            {
                if (UseStopLoss)
                {
                    SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                    SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                }

                if (UseTakeProfit)
                {
                    SetProfitTarget(LongSignal, CalculationMode.Ticks, TakeProfitTicks);
                    SetProfitTarget(ShortSignal, CalculationMode.Ticks, TakeProfitTicks);
                }
            }
            else if (State == State.DataLoaded)
            {
                pfe = PFE(Close, PFEPeriod, PFESmoothing);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(1, BarsRequiredToTrade))
                return;

            if (EnableTimeFilter && !InWindow(ToTime(Time[0])))
            {
                // The July oracle holds outside the gate with FlattenAtWindowEnd=true.
                // The public flag preserves the panel value while the window gates orders.
                return;
            }

            // Managed opposite entries close the old trade under NT's "Close position" label.
            if (IsRising(pfe))
            {
                if (Direction != TradeDir.Short && Position.MarketPosition != MarketPosition.Long)
                    EnterLong(Quantity, LongSignal);
            }
            else if (Direction != TradeDir.Long && Position.MarketPosition != MarketPosition.Short)
            {
                EnterShort(Quantity, ShortSignal);
            }
        }

        private bool InWindow(int now)
        {
            if (StartTime <= EndTime)
                return now >= StartTime && now < EndTime;

            return now >= StartTime || now < EndTime;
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
        [Display(Name = "FlattenAtWindowEnd", Description = "Preserves the July panel value. The measured July trades hold through the window end.", Order = 4, GroupName = "Parameters")]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", Order = 5, GroupName = "Parameters")]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Direction", Order = 6, GroupName = "Parameters")]
        public TradeDir Direction { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseStopLoss", Order = 7, GroupName = "Parameters")]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", Order = 8, GroupName = "Parameters")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTakeProfit", Order = 9, GroupName = "Parameters")]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", Order = 10, GroupName = "Parameters")]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PFEPeriod", Order = 11, GroupName = "Parameters")]
        public int PFEPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PFESmoothing", Order = 12, GroupName = "Parameters")]
        public int PFESmoothing { get; set; }
    }
}
