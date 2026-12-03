// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ, ES, MNQ and MES: 2-minute bars of any kind, the defaults of this class (hours on the US Central clock).
// How they were chosen, and the results: README.md beside this file, section "Strategy 132".
// OPTIMIZED version of the independent replica of ATS Strategy 132 (not the author's settings).
// Replica source: replica/Strategy132/Strategy132Indep.cs
// New setting (replica default):
//   MinSizeDifference (default 1)
// WEAK EVIDENCE: searched on 60 sessions (2026-09-03 to 2026-11-30), the only days with quote sizes; 32 NQ and 60 ES trades at the chosen settings, on ES one in every session.
//
// Independent open-source replica of the keyed Strategy 132 (Strategy132_Enhanced_LIC).
//
// Rule, found on 2026-11-30 from the keyed build's own executions in NinjaTrader's Market Replay and the Level 1 quote records of the same
// replay files (never from the compiled build): when a bar closes, compare the size shown at the best ask with the size shown at the best bid.
//     ask size - bid size >= MinSizeDifference : go long       bid size - ask size >= MinSizeDifference : go short       otherwise : no instruction
// With both directions enabled, an opposite instruction reverses the position inside the window. At the optimized defaults, the class
// buys when the ask size exceeds the bid size by at least 5 contracts between 10:45 (inclusive) and 12:45 (exclusive) Central.
// It ignores short instructions and flattens on the first bar close outside the window. The bar period sets how often the sizes are compared.
//
// Quote sizes exist in real time and in Market Replay. On historical data (the Strategy Analyzer, Playback's Historical mode) NinjaTrader has no quote sizes
// and the strategy makes no trades, like the keyed build.
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy132Optimized : Strategy
    {
        public enum TradeDirection { Both, Long, Short }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy132Optimized";
                Description = "Optimized version of the independent replica of Strategy 132: at the bar close, an excess of at least MinSizeDifference contracts at the ask calls for long and at the bid for short. Direction filters these signals (default: long only). Quote sizes exist in real time and in Market Replay only.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                BarsRequiredToTrade = 20;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 0;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                TimeInForce = TimeInForce.Gtc;
                IsInstantiatedOnEachOptimizationIteration = true;

                EnableTimeFilter = true;
                StartTime = 104500;
                EndTime = 124500;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDirection.Long;
                MinSizeDifference = 5;
            }
            else if (State == State.Configure)
            {
                if (EnableTimeFilter && (!IsClockTime(StartTime) || !IsClockTime(EndTime)))
                    throw new ArgumentException("Window times must be valid HHMMSS values.");
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade)
                return;

            MarketPosition position = Position.MarketPosition;
            if (EnableTimeFilter && !InWindow(ToTime(Time[0])))
            {
                if (FlattenAtWindowEnd && position == MarketPosition.Long)
                    ExitLong();
                else if (FlattenAtWindowEnd && position == MarketPosition.Short)
                    ExitShort();
                return;
            }

            // The sizes shown at the best quotes when the bar closes; none on historical data.
            if (State != State.Realtime)
                return;
            long ask = GetCurrentAskVolume(), bid = GetCurrentBidVolume();
            if (ask - bid >= MinSizeDifference && position != MarketPosition.Long && Direction != TradeDirection.Short)
                EnterLong(Quantity);
            else if (bid - ask >= MinSizeDifference && position != MarketPosition.Short && Direction != TradeDirection.Long)
                EnterShort(Quantity);
        }

        private static bool IsClockTime(int value)
        {
            return value >= 0 && value <= 235959 && value / 100 % 100 < 60 && value % 100 < 60;
        }

        private bool InWindow(int now)
        {
            return StartTime <= EndTime
                ? now >= StartTime && now < EndTime
                : now >= StartTime || now < EndTime;
        }

        [NinjaScriptProperty]
        [Display(Name = "EnableTimeFilter", GroupName = "Deployment", Order = 0)]
        public bool EnableTimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "StartTime", GroupName = "Deployment", Order = 1)]
        public int StartTime { get; set; }

        [NinjaScriptProperty]
        [Range(0, 235959)]
        [Display(Name = "EndTime", GroupName = "Deployment", Order = 2)]
        public int EndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenAtWindowEnd", GroupName = "Deployment", Order = 3)]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", GroupName = "Deployment", Order = 4)]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Direction", GroupName = "Deployment", Order = 5)]
        public TradeDirection Direction { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MinSizeDifference", Description = "Contracts by which one side must exceed the other to count as an instruction (replica: 1).", GroupName = "0. Optimized version", Order = 0)]
        public int MinSizeDifference { get; set; }
    }
}
