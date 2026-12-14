// Generated per-future strategy: Strategy130Optimized_MNQ_S0
// Future: MNQ (CME)
// Study: "Per-future optimization of ATS, NinjaBot and OrderFlox (full-history finalist figures are in-sample)" (2026-12-08)
// Source: Strategy130Optimized (independent-strategies/optimized/Strategy130Optimized.cs)
// Source SHA-256: 5e526ce8539aaa429f78ec9914349d12a3add137417c3edf4fa694f1fca610b7
// Source set SHA-256: ff9e2cd40a5e3938da62a16d3f4636a0753982c3963bc68531f5ad7f4f8bce40
// Bar series: "7 Minute (<Use instrument settings>)"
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
// Finalist or screening score: 0.606546700167363
// Sessions: 1965
// Trades: 203
// Net P&L (USD): 1294.3600000000001
// Net USD/day: 0.6587073791348601
// Annual return on 3× initial margin (%): 1.1922639472195569
// Full-history in-sample Sharpe: 0.43561714021161485
// 2024 onward in-sample Sharpe: 0.7774762601231111
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): 0.48198631185343166
// Max drawdown USD: 508.5600000000002
// Calmar: 0.32640054180821276
// Gross win rate (%): 47.2906403940886700
// Net win rate (%): 47.2906403940886700
// Trades/year: 26.03358778625954
// Average holding time (min): 66.79310344827586
// Worst day USD: -59.38
// Worst day date: 2019-05-14
// Capacity contracts: 2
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
// NQ and MNQ: 7-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 7-minute bars, and set MACDThreshold = 0.4, StopLossTicks = 23, TrailActivationTicks = 30, TrailDistanceTicks = 15, DailyLossFloorTicks = 8, DailyProfitCeilingTicks = 50.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 130 (not the author's settings).
// Replica source: Strategy130Indep.cs
// New settings (replica defaults):
//   CrossoverLookbackBars (default 1)
//   SessionStartSecond (default 0)
//   SessionEndSecond (default 0)

// Strategy130Indep - independent NinjaTrader 8 strategy for the July 2026 ATS Strategy 130.
//
// Specification sources:
//   * content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:62-66,89
//     describes a 90-minute midday deployment and withholds the engine mechanics.
//   * The public-facing Analyzer parameter panel and settings recorded in the November 17 audits.
//   * The two Analyzer trade exports, used to score fixed readings of the panel and to verify
//     full replays on local bars. See Strategy130Indep.md, FINDINGS.md and analysis/.
//
// Defaults and trade behavior were reconstructed with no inspection of build internals.
// The independent uses only standard NT8 MACD, SMA, managed stops, and trade performance.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    






    public class Strategy130Optimized_MNQ_S0 : Strategy
    {
        private const string LongSignal = "MACDLong";
        private const string ShortSignal = "MACDShort";
        private const string CatchupSignal = "TrailCatchup";

        private MACD macd;
        private SMA trend;
        private MarketPosition managedSide;
        private double favorableExtreme;
        private double workingStop;
        private bool catchupPending;

        private DateTime accountingDate;
        private double netClosedTicks;
        private double grossLossTicks;
        private int tradesRead;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy130Optimized_MNQ_S0";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 130 (not the author's settings).";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                BarsRequiredToTrade = 200;
                OrderFillResolution = OrderFillResolution.Standard;
                IncludeCommission = false;
                Slippage = 0;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                TimeInForce = TimeInForce.Gtc;
                StartBehavior = StartBehavior.WaitUntilFlat;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                IsInstantiatedOnEachOptimizationIteration = true;

                Direction = Strategy130TradeDirection.Both;
                Quantity = 1;
                MACDFast = 12;
                MACDSlow = 26;
                MACDSmooth = 9;
                MACDThreshold = 2d;
                TrendFilterPeriod = 200;
                SessionStartHour = 12;
                SessionStartMinute = 0;
                SessionEndHour = 12;
                SessionEndMinute = 30;
                StopLossTicks = 113;
                TrailActivationTicks = 150;
                TrailDistanceTicks = 75;
                DailyLossFloorTicks = 38;
                DailyProfitCeilingTicks = 250;

                CrossoverLookbackBars = 1;
                SessionStartSecond = 0;
                SessionEndSecond = 0;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 7-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                SessionEndHour = 12; StopLossTicks = 113; TrailActivationTicks = 150; TrailDistanceTicks = 75; DailyLossFloorTicks = 38;
                DailyProfitCeilingTicks = 250;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                macd = MACD(Close, MACDFast, MACDSlow, MACDSmooth);
                trend = SMA(Close, TrendFilterPeriod);
                accountingDate = DateTime.MinValue;
                netClosedTicks = grossLossTicks = 0;
                tradesRead = 0;
                managedSide = MarketPosition.Flat;
                catchupPending = false;
            }
        }

        protected override void OnBarUpdate()
        {
            if (CurrentBar < Math.Max(CrossoverLookbackBars, Math.Max(BarsRequiredToTrade, TrendFilterPeriod)))
                return;

            if (Position.MarketPosition != MarketPosition.Flat)
            {
                ManageStop();
                return;
            }

            managedSide = MarketPosition.Flat;
            catchupPending = false;

            int now = ToTime(Time[0]);
            if (now < ToTime(SessionStartHour, SessionStartMinute, SessionStartSecond)
                || now > ToTime(SessionEndHour, SessionEndMinute, SessionEndSecond))
                return;

            UpdateClosedTicks(Time[0].Date);
            if (grossLossTicks >= DailyLossFloorTicks || netClosedTicks >= DailyProfitCeilingTicks)
                return;

            double macdLine = macd.Default[0];
            double signalLine = macd.Avg[0];
            if (Direction != Strategy130TradeDirection.ShortOnly
                && Close[0] > trend[0] && macdLine > MACDThreshold
                && macd.Default[CrossoverLookbackBars] <= macd.Avg[CrossoverLookbackBars] && macdLine > signalLine)
            {
                SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                EnterLong(Quantity, LongSignal);
            }
            else if (Direction != Strategy130TradeDirection.LongOnly
                && Close[0] < trend[0] && macdLine < -MACDThreshold
                && macd.Default[CrossoverLookbackBars] >= macd.Avg[CrossoverLookbackBars] && macdLine < signalLine)
            {
                SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                EnterShort(Quantity, ShortSignal);
            }
        }

        private void ManageStop()
        {
            if (catchupPending)
                return;

            MarketPosition side = Position.MarketPosition;
            bool isLong = side == MarketPosition.Long;
            int direction = isLong ? 1 : -1;
            double entry = Position.AveragePrice;

            if (managedSide != side)
            {
                managedSide = side;
                favorableExtreme = entry;
                workingStop = entry - direction * StopLossTicks * TickSize;
            }

            favorableExtreme = isLong ? Math.Max(favorableExtreme, High[0])
                                      : Math.Min(favorableExtreme, Low[0]);
            if (direction * (favorableExtreme - entry) < TrailActivationTicks * TickSize)
                return;

            double proposed = Instrument.MasterInstrument.RoundToTickSize(
                favorableExtreme - direction * TrailDistanceTicks * TickSize);
            if (direction * (proposed - workingStop) <= 0)
                return;

            if (direction * (proposed - Close[0]) >= 0)
            {
                catchupPending = true;
                if (isLong)
                    ExitLong(CatchupSignal, LongSignal);
                else
                    ExitShort(CatchupSignal, ShortSignal);
                return;
            }

            workingStop = proposed;
            SetStopLoss(isLong ? LongSignal : ShortSignal, CalculationMode.Price, workingStop, false);
        }

        private void UpdateClosedTicks(DateTime date)
        {
            if (accountingDate != date)
            {
                accountingDate = date;
                netClosedTicks = grossLossTicks = 0;
            }

            var trades = SystemPerformance.AllTrades;
            while (tradesRead < trades.Count)
            {
                Trade trade = trades[tradesRead++];
                if (trade.Exit.Time.Date != date)
                    continue;

                int direction = trade.Entry.MarketPosition == MarketPosition.Long ? 1 : -1;
                double ticks = Math.Round(direction * (trade.Exit.Price - trade.Entry.Price) / TickSize)
                               * trade.Quantity;
                netClosedTicks += ticks;
                if (ticks < 0)
                    grossLossTicks -= ticks;
            }
        }

        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice,
            int quantity, int filled, double averageFillPrice, OrderState orderState, DateTime time,
            ErrorCode error, string comment)
        {
            if (order.Name == CatchupSignal
                && (orderState == OrderState.Cancelled || orderState == OrderState.Rejected))
                catchupPending = false;
        }

        #region Parameters

        [NinjaScriptProperty]
        [Display(Name = "Direction", GroupName = "Parameters", Order = 1)]
        public Strategy130TradeDirection Direction { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", GroupName = "Parameters", Order = 2)]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDFast", GroupName = "Parameters", Order = 3)]
        public int MACDFast { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSlow", GroupName = "Parameters", Order = 4)]
        public int MACDSlow { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MACDSmooth", GroupName = "Parameters", Order = 5)]
        public int MACDSmooth { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, double.MaxValue)]
        [Display(Name = "MACDThreshold", GroupName = "Parameters", Order = 6)]
        public double MACDThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrendFilterPeriod", GroupName = "Parameters", Order = 7)]
        public int TrendFilterPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionStartHour", GroupName = "Parameters", Order = 8)]
        public int SessionStartHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionStartMinute", GroupName = "Parameters", Order = 9)]
        public int SessionStartMinute { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "SessionEndHour", GroupName = "Parameters", Order = 10)]
        public int SessionEndHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionEndMinute", GroupName = "Parameters", Order = 11)]
        public int SessionEndMinute { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", GroupName = "Parameters", Order = 12)]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "TrailActivationTicks", GroupName = "Parameters", Order = 13)]
        public int TrailActivationTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailDistanceTicks", GroupName = "Parameters", Order = 14)]
        public int TrailDistanceTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DailyLossFloorTicks", GroupName = "Parameters", Order = 15)]
        public int DailyLossFloorTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DailyProfitCeilingTicks", GroupName = "Parameters", Order = 16)]
        public int DailyProfitCeilingTicks { get; set; }


        [NinjaScriptProperty]
        [Range(1, 255)]
        [Display(Name = "CrossoverLookbackBars", Order = 1, GroupName = "0. Optimized version")]
        public int CrossoverLookbackBars { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionStartSecond", Order = 2, GroupName = "0. Optimized version")]
        public int SessionStartSecond { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "SessionEndSecond", Order = 3, GroupName = "0. Optimized version")]
        public int SessionEndSecond { get; set; }

        #endregion
    }
}
