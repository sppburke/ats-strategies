// Independent open-source replica of the keyed Strategy 132 (Strategy132_Enhanced_LIC).
//
// Rule, found on 2026-11-30 from the keyed build's own executions in NinjaTrader's Market Replay and the Level 1 quote records of the same
// replay files (never from the compiled build): when a bar closes, compare the size shown at the best ask with the size shown at the best bid.
//     ask size > bid size : go long       bid size > ask size : go short       equal : no instruction
// The strategy is always in the market on the last instruction: it enters when flat and reverses on the opposite instruction. Nothing in the
// bar itself is used, so the bar type and period only set how often the sizes are compared.
//
// Quote sizes exist in real time and in Market Replay. On historical data (the Strategy Analyzer, Playback's Historical mode) NinjaTrader has no quote sizes
// and the strategy makes no trades, like the keyed build.
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy132Indep : Strategy
    {
        public enum TradeDirection { Both, Long, Short }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy132Indep";
                Description = "Strategy 132: at the bar close, long when the best ask shows more contracts than the best bid, short when the best bid shows more. NQ, 5-minute Order Flow Volumetric bars, 09:45 to 11:45 Central.";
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
                StartTime = 94500;
                EndTime = 114500;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDirection.Both;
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
            if (ask > bid && position != MarketPosition.Long && Direction != TradeDirection.Short)
                EnterLong(Quantity);
            else if (bid > ask && position != MarketPosition.Short && Direction != TradeDirection.Long)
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
    }
}
