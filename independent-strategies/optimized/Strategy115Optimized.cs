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
    public class Strategy115Optimized : Strategy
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
                Name = "Strategy115Optimized";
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
                StartTime = 123000;
                EndTime = 160000;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDir.Both;
                Maxpnl = 50000000;
                Minpnl = -50000000;

                PfePeriod = 14;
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
