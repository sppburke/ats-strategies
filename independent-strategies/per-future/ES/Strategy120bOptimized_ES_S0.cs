// Generated per-future strategy: Strategy120bOptimized_ES_S0
// Future: ES (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy120bOptimized (independent-strategies/optimized/Strategy120bOptimized.cs)
// Source SHA-256: 27f1c15888f08dd5c54a7b953b3583fb6f1ff04b501e8d7f37b4a08144b6f7e5
// Source set SHA-256: 347f1e95a3ea7dc0c0f55420f7c0b41813fc3d9462832462e06b27889eef4a6c
// Bar series: "80 Minute (<Use instrument settings>)"
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The pre-2025 holdout remains optimistic, especially on equity futures. The Optimized base classes inherit November study defaults optimized on NQ and ES using data through 2026. Some strategy sources were published in 2025–2026.
// Fill resolution Standard (additional bar series)
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ES 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: 0.41378802784103874
// Sessions: 1968
// Trades: 1258
// Net P&L (USD): 21546.380000000005
// Net USD/day: 10.948363821138214
// Annual return on 3× initial margin (%): 3.2891491961002486
// Full-history in-sample Sharpe: 0.16679488980881524
// 2024 onward in-sample Sharpe: 0.6607811658732622
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.05945773428494215
// Max drawdown USD: 39490.799999999865
// Calmar: 0.06986406157704679
// Gross win rate (%): 55.6438791732909300
// Net win rate (%): 54.4515103338632700
// Trades/year: 161.08536585365854
// Average holding time (min): 276.97535771065185
// Worst day USD: -10092.64
// Worst day date: 2025-04-08
// Capacity contracts: 0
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
// NQ and MNQ: 80-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 80-minute bars, and set FallbackStopTicks = 128, FallbackTargetTicks = 48.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 120b (not the author's settings).
// Source replica: Strategy120bIndep.cs (with the base class of Strategy120bIndep.cs merged in, so that no other strategy file is needed).
// Needs the open indicator DoubleStochasticsinput.cs of the folder above.
// New settings: none (every number of the rule was a setting of the replica already).

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy120bOptimized_ES_S0 : Strategy
    {
        private const string LongSignal = "BuyOpen";
        private const string ShortSignal = "SellOpen";
        private ATR atr;
        private DoubleStochasticsinput dailyStoch;
        private SessionIterator primarySession;
        private DateTime tradingDay;
        private DateTime previousBarDate;
        private DateTime lastDecisionDate;
        private int completedSessions;

        private enum BadDayAction { Off, Skip, Flip }
        private BadDayAction FilterAction { get { return EnableDStochFilter ? BadDayAction.Skip : BadDayAction.Off; } }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy120bOptimized_ES_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 120b (not the author's settings): skip an opening trade when daily DoubleStochastics does not confirm its direction.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 2;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 0;
                IsInstantiatedOnEachOptimizationIteration = true;

                EntryHour = 9;
                EntryMinute = 30;
                AtrPeriod = 8;
                StopAtrMult = 6d;
                TargetAtrMult = 2.25d;
                FallbackStopTicks = 128;
                FallbackTargetTicks = 48;
                EnableLong = true;
                EnableShort = false;
                MaxBarsInTrade = 5;
                DStochPeriod = 6;
                EnableDStochFilter = true;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 80-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                EntryHour = 9; AtrPeriod = 8; StopAtrMult = 6d; TargetAtrMult = 2.25d; DStochPeriod = 6;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Day, 1);
            }
            else if (State == State.DataLoaded)
            {
                atr = ATR(BarsArray[0], AtrPeriod);
                dailyStoch = DoubleStochasticsinput(Closes[1], DStochPeriod);
                primarySession = new SessionIterator(BarsArray[0]);
                tradingDay = DateTime.MinValue;
                previousBarDate = DateTime.MinValue;
                lastDecisionDate = DateTime.MinValue;
                completedSessions = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;

            DateTime now = Time[0];
            BadDayAction action = FilterAction;
            if (action != BadDayAction.Off)
                TrackPrimarySession(now);

            if (CurrentBar < BarsRequiredToTrade)
                return;

            MarketPosition position = Position.MarketPosition;
            if (position != MarketPosition.Flat)
            {
                ExitAfterMaxBars(position);
                return;
            }

            if ((!EnableLong && !EnableShort) || lastDecisionDate == now.Date
                || ToTime(now) < ToTime(EntryHour, EntryMinute, 0))
                return;

            bool goLong = EnableLong;
            if (action != BadDayAction.Off)
            {
                if (completedSessions < (long)DStochPeriod + 2 || CurrentBars[1] < 1)
                    return;

                // Daily bars can be labelled with the current trading day. Only earlier
                // trading days are eligible, even during a Sunday evening session.
                int prior = Times[1][0].Date < tradingDay ? 0 : 1;
                if (CurrentBars[1] <= prior || Times[1][prior].Date >= tradingDay)
                    return;
                // K is the indicator's only plot. The indexer updates the hosted indicator.
                double k = dailyStoch[prior];
                double previousK = dailyStoch[prior + 1];
                bool badDay = goLong ? k <= previousK : k >= previousK;

                lastDecisionDate = now.Date;
                if (badDay && action == BadDayAction.Skip)
                    return;
                if (badDay)
                    goLong = !goLong;
            }

            SubmitEntry(goLong);
            lastDecisionDate = now.Date;
        }

        private void TrackPrimarySession(DateTime now)
        {
            DateTime day = primarySession.GetTradingDay(now).Date;
            if (day != tradingDay)
            {
                if (tradingDay != DateTime.MinValue)
                {
                    ++completedSessions;
                    // Arm on the finishing date of the warmup. The next attempt is on
                    // an unused calendar date, which can be Sunday evening.
                    if (completedSessions == (long)DStochPeriod + 2)
                        lastDecisionDate = previousBarDate;
                }
                tradingDay = day;
            }
            previousBarDate = now.Date;
        }

        private void SubmitEntry(bool goLong)
        {
            string signal = goLong ? LongSignal : ShortSignal;
            if (CurrentBar < AtrPeriod)
            {
                SetStopLoss(signal, CalculationMode.Ticks, FallbackStopTicks, false);
                SetProfitTarget(signal, CalculationMode.Ticks, FallbackTargetTicks);
            }
            else
            {
                int direction = goLong ? 1 : -1;
                double a = atr[0];
                double stop = Instrument.MasterInstrument.RoundToTickSize(Close[0] - direction * StopAtrMult * a);
                double target = Instrument.MasterInstrument.RoundToTickSize(Close[0] + direction * TargetAtrMult * a);
                SetStopLoss(signal, CalculationMode.Price, stop, false);
                SetProfitTarget(signal, CalculationMode.Price, target);
            }
            if (goLong)
                EnterLong(0, DefaultQuantity, signal);
            else
                EnterShort(0, DefaultQuantity, signal);
        }

        private void ExitAfterMaxBars(MarketPosition position)
        {
            if (MaxBarsInTrade == 0)
                return;

            string signal = position == MarketPosition.Long ? LongSignal : ShortSignal;
            if (BarsSinceEntryExecution(0, signal, 0) < MaxBarsInTrade)
                return;
            if (position == MarketPosition.Long)
                ExitLong(0, Position.Quantity, "TimeExit", signal);
            else
                ExitShort(0, Position.Quantity, "TimeExit", signal);
        }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EntryHour", Order = 1, GroupName = "Parameters")]
        public int EntryHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntryMinute", Order = 2, GroupName = "Parameters")]
        public int EntryMinute { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 3, GroupName = "Parameters")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "StopAtrMult", Order = 4, GroupName = "Parameters")]
        public double StopAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "TargetAtrMult", Order = 5, GroupName = "Parameters")]
        public double TargetAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackStopTicks", Order = 6, GroupName = "Parameters")]
        public int FallbackStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackTargetTicks", Order = 7, GroupName = "Parameters")]
        public int FallbackTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableLong", Order = 8, GroupName = "Parameters")]
        public bool EnableLong { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableShort", Order = 9, GroupName = "Parameters")]
        public bool EnableShort { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxBarsInTrade", Order = 10, GroupName = "Parameters")]
        public int MaxBarsInTrade { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableDStochFilter", Order = 11, GroupName = "Parameters")]
        public bool EnableDStochFilter { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DStochPeriod", Order = 12, GroupName = "Parameters")]
        public int DStochPeriod { get; set; }
    }
}
