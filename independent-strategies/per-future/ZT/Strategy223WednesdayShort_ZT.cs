// Generated per-future strategy: Strategy223WednesdayShort_ZT
// not recommended, not in the basket
// Future: ZT (CBOT)
// Study: "Six published rules addendum" (2026-12-13)
// Source: Strategy223WednesdayShort (independent-strategies/published-rules/Strategy223WednesdayShort.cs)
// Source SHA-256: d1f077e4b7e9ce13b2e9be1519e1bb774e3425d49fbfc4a84086fff3b1e88fa3
// Source set SHA-256: 75eca5554142f330222711bd200d68844b171d3299a3b633b6829ab4080661a8
// Bar series: "1 Minute (<Use instrument settings>)"
// Statistics are from the verified full-history screening grid.
// NinjaTrader's continuous futures prices are back-adjusted for every market. Absolute price levels are shifted, which can affect percentage-of-price filters. The study excludes any session with a minute low at or below zero and any trade entered in one. On CL this removes 218 sessions from 2020-03-06 through 2021-01-08, when NinjaTrader could refuse stops or targets at non-positive prices.
// The author published these rules. This study screened settings on data through December 2026.
// Fill resolution Standard
// Tick Replay off
// Analyzer slippage 0 ticks
// Limit fills require trade-through
// Analyzer commissions off
// Trading hours <Use instrument settings>
// Instrument ZT 03-27
// Installed DLL SHA-256: 95d82e680ce5c4c8af7b6ed5a651a64f92167210640076a7d19b67cf8e40e59e
// Finalist or screening score: -0.6002873710988792
// Sessions: 1961
// Trades: 390
// Net P&L (USD): -6130.512500000001
// Net USD/day: -3.126217491075982
// Annual return on 3× initial margin (%): -19.894111306847158
// Full-history in-sample Sharpe: -0.9059050136543915
// 2024 onward in-sample Sharpe: -0.16447464839747036
// 2025–2026 in-sample Sharpe (full-history run slice): -0.3723904381481736
// 2025–2026 holdout Sharpe (pre-2025 selection): n/a
// Conditional 2021–2024 walk-forward Sharpe (fixed grid): n/a
// Max drawdown USD: 7281.817500000021
// Calmar: -0.10818821094474632
// Gross win rate (%): 50.7692307692307700
// Net win rate (%): 37.1794871794871800
// Trades/year: 50.117287098419176
// Average holding time (min): 149.77179487179487
// Worst day USD: -902.1175
// Worst day date: 2023-12-13
// Capacity contracts: 1

// SPDX-License-Identifier: 0BSD
// Independent implementation of the published Strategy 223 calendar signal.
// Source: content/strategy-descriptions/2026-12-06-array-strategies-the-most-asked-about/index.md
// lines 91, 104 and 126 describe the schedule and exits.
// Use one-minute bars. Signals use each completed bar's UTC timestamp.
// Historical market orders use NinjaTrader's next-open fill convention.
// A missing boundary is handled on the next received bar. Session close may exit earlier.
// The chart instrument and OrderQuantity specify this independent deployment.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;

using NinjaTrader.NinjaScript.Strategies;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy223WednesdayShort_ZT : Strategy
    {
        private const string EntryName = "CalendarShort";
        private const string ExitName = "CalendarExit";
        private TimeZoneInfo platformTimeZone;
        private Order entryOrder;
        private Order exitOrder;
        private bool reportedClockProblem;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy223WednesdayShort_ZT";
                Description = "Weekly UTC short window from the published Strategy 223 rule. Use one-minute bars.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                BarsRequiredToTrade = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                OrderFillResolution = OrderFillResolution.Standard;
                TimeInForce = TimeInForce.Day;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                IsInstantiatedOnEachOptimizationIteration = true;
                TradingDayUtc = DayOfWeek.Wednesday;
                StartHourUtc = 18;
                StartMinuteUtc = 8;
                DurationMinutes = 150;
                OrderQuantity = 1;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                if (BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 1)
                    throw new InvalidOperationException(Name + " requires one-minute bars.");
                if (!Enum.IsDefined(typeof(DayOfWeek), TradingDayUtc)
                    || StartHourUtc < 0 || StartHourUtc > 23
                    || StartMinuteUtc < 0 || StartMinuteUtc > 59
                    || DurationMinutes < 1 || DurationMinutes > 1440 || OrderQuantity < 1)
                    throw new InvalidOperationException(Name + " has invalid calendar parameters.");
                platformTimeZone = NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo;
                entryOrder = null;
                exitOrder = null;
                reportedClockProblem = false;
            }
            else if (State == State.Realtime)
            {
                if (IsActive(entryOrder))
                    entryOrder = GetRealtimeOrder(entryOrder);
                if (IsActive(exitOrder))
                    exitOrder = GetRealtimeOrder(exitOrder);
            }
        }

        private bool WindowIsOpen(DateTime platformTime)
        {
            DateTime localTime = DateTime.SpecifyKind(platformTime, DateTimeKind.Unspecified);
            if (platformTimeZone.IsInvalidTime(localTime) || platformTimeZone.IsAmbiguousTime(localTime))
            {
                if (!reportedClockProblem)
                {
                    Print(Name + " encountered an ambiguous or invalid platform timestamp. The calendar signal is flat.");
                    reportedClockProblem = true;
                }
                return false;
            }

            DateTime utcTime = TimeZoneInfo.ConvertTimeToUtc(localTime, platformTimeZone);
            int daysSinceWindowDay = ((int)utcTime.DayOfWeek - (int)TradingDayUtc + 7) % 7;
            DateTime windowStart = utcTime.Date.AddDays(-daysSinceWindowDay)
                .AddHours(StartHourUtc).AddMinutes(StartMinuteUtc);
            if (utcTime < windowStart)
                windowStart = windowStart.AddDays(-7);
            return utcTime < windowStart.AddMinutes(DurationMinutes);
        }

        private static bool IsActive(Order order)
        {
            return order != null && order.OrderState != OrderState.Filled
                && order.OrderState != OrderState.Cancelled && order.OrderState != OrderState.Rejected;
        }

        private void Flatten()
        {
            if (IsActive(entryOrder) && entryOrder.OrderState != OrderState.CancelPending
                && entryOrder.OrderState != OrderState.CancelSubmitted)
                CancelOrder(entryOrder);
            if (Position.MarketPosition == MarketPosition.Short && !IsActive(exitOrder))
                ExitShort(ExitName, EntryName);
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade)
                return;
            if (!WindowIsOpen(Time[0]))
            {
                Flatten();
                return;
            }
            // Native session handling owns this close. A fresh order here could fill next session.
            if (Bars.IsLastBarOfSession)
                return;
            if (Position.MarketPosition == MarketPosition.Flat && !IsActive(entryOrder) && !IsActive(exitOrder))
                EnterShort(OrderQuantity, EntryName);
        }

        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice, int quantity,
            int filled, double averageFillPrice, OrderState orderState, DateTime time, ErrorCode error,
            string nativeError)
        {
            if (order.Name == EntryName)
                entryOrder = order;
            else if (order.Name == ExitName)
                exitOrder = order;
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            // A gap can carry a historical next-open fill beyond the window. Close that fill immediately.
            // Rechecking after exit executions also handles a residual quantity from a late partial entry.
            if (platformTimeZone != null && !WindowIsOpen(time))
                Flatten();
        }

        [NinjaScriptProperty]
        [Display(Name = "Trading day UTC", GroupName = "Calendar", Order = 0)]
        public DayOfWeek TradingDayUtc { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "Start hour UTC", GroupName = "Calendar", Order = 1)]
        public int StartHourUtc { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "Start minute UTC", GroupName = "Calendar", Order = 2)]
        public int StartMinuteUtc { get; set; }

        [NinjaScriptProperty]
        [Range(1, 1440)]
        [Display(Name = "Duration minutes", GroupName = "Calendar", Order = 3)]
        public int DurationMinutes { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Order quantity", GroupName = "Orders", Order = 0)]
        public int OrderQuantity { get; set; }
    }
}
