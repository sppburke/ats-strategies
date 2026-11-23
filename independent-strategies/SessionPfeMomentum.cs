// SPDX-License-Identifier: 0BSD
// An independent Strategy 3 session-matrix implementation for NinjaTrader 8.
// Use a US Central platform clock. Times below are signal bar close times.
using System;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class SessionPfeMomentum : Strategy
    {
        private const int PauseAfterWins = 3;
        private PFE efficiency;
        private int tradesRead;
        private int consecutiveWins;
        private DateTime windowStart;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "SessionPfeMomentum";
                Description = "PFE momentum with directional entry windows and a three-win pause. Use a US Central platform clock.";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 20;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                StartBehavior = StartBehavior.WaitUntilFlat;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                OrderFillResolution = OrderFillResolution.Standard;
                IsInstantiatedOnEachOptimizationIteration = true;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                efficiency = PFE(Close, 14, 10);
                tradesRead = 0;
                consecutiveWins = 0;
                windowStart = DateTime.MinValue;
            }
        }

        private static bool AllowsEntry(DateTime time, bool longSignal)
        {
            int hhmm = time.Hour * 100 + time.Minute;
            if (hhmm < 200 || hhmm >= 1600) return false;
            if (hhmm < 400) return longSignal;
            if (hhmm < 830) return !longSignal;
            if (hhmm < 1200) return true;
            if (hhmm < 1400) return longSignal;
            return !longSignal;
        }

        private void UpdateWinStreak(DateTime barTime)
        {
            DateTime start = barTime.Date.AddHours(2);
            if (barTime < start) start = start.AddDays(-1);
            if (start != windowStart)
            {
                windowStart = start;
                consecutiveWins = 0;
            }

            var trades = SystemPerformance.AllTrades;
            while (tradesRead < trades.Count)
            {
                var trade = trades[tradesRead++];
                if (trade.Exit.Time < windowStart || consecutiveWins >= PauseAfterWins)
                    continue;
                consecutiveWins = trade.ProfitCurrency > 0 ? consecutiveWins + 1 : 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(1, BarsRequiredToTrade))
                return;

            DateTime barTime = Time[0];
            UpdateWinStreak(barTime);
            bool longSignal = IsRising(efficiency);
            MarketPosition position = Position.MarketPosition;
            if (position == (longSignal ? MarketPosition.Long : MarketPosition.Short))
                return;

            bool mayEnter = consecutiveWins < PauseAfterWins && AllowsEntry(barTime, longSignal);
            // A managed reversal also opens the next position. If closing the old position
            // could complete the streak, exit first and reassess on the next signal bar.
            // Each contract can close separately and produce its own NT Trade record.
            bool exitFirst = position != MarketPosition.Flat
                && (!mayEnter || Position.Quantity >= PauseAfterWins - consecutiveWins);
            if (exitFirst)
            {
                if (position == MarketPosition.Long) ExitLong();
                else ExitShort();
            }
            else if (mayEnter)
            {
                if (longSignal) EnterLong();
                else EnterShort();
            }
        }
    }
}
