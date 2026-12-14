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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy223WednesdayShort : Strategy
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
                Name = "Strategy223WednesdayShort";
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
                StartHourUtc = 19;
                StartMinuteUtc = 0;
                DurationMinutes = 60;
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
