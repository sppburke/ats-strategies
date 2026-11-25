// Strategy115Indep - independent NinjaTrader 8 source for ATS Strategy 115.
// Specification from the Wave 3 guide (lines 263-288), July Q3/Q4 Forward Test
// table (line 11), July 16 update (line 93), and the visible Strategy Analyzer panel.
// Direction follows a fixed reading from the open Strategy3.cs (lines 62, 75-83):
// PFE(Close, 14, 10) rising selects long, otherwise short. The first-round
// NQ, ES, YM and RTY samples match this reading on entry and reversal decisions.
// The time-window wrapper follows open Strategy1_Enhanced.cs (lines 78-112).
// P&L caps follow the documented cumulative latch. Binding behavior is unverified.
// No compiled build internals were opened. Only the standard NinjaTrader PFE is required.
// NinjaTrader's primary bars drive PFE and the decision window. The NG replay
// in FINDINGS_R2.md explains the effect of sparse historical input on both.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy115Indep : Strategy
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
                Name = "Strategy115Indep";
                Description = "ATS Strategy 115 candidate. Trade the slope of PFE within a platform-clock window.";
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
                StartTime = 123000;
                EndTime = 160000;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDir.Both;
                Maxpnl = 50000000;
                Minpnl = -50000000;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
            }
            else if (State == State.DataLoaded)
            {
                efficiency = PFE(Close, 14, 10);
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
    }
}
