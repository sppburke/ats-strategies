// Strategy134Indep - independent NinjaTrader 8 source for the July 2026 ATS Strategy 134.
// Specification sources (no build internals):
//   * July debut post, content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md
//     lines 62-70 and 89: Strategy 134 is the early-evening deployment; mechanics were withheld.
//   * The target's Strategy Analyzer panel and Analyzer settings: 17:30-22:45 Central, time
//     filter and window flatten on, quantity 1, both directions, Swing strength 5.
//   * Archived standard @Swing.cs, lines 129-202 and 340-368, and the open WyckoffStrategy.cs,
//     lines 50-55 and 74-91, supplied the Swing level semantics and bounce/rejection candidates.
//   * Open Wave 4 Strategy49_A_Enhanced.cs, lines 95-121, supplied the half-open time wrapper.
// Audit trade rows select the two-close reclaim and strict adverse close readings and establish
// the signal names. See Strategy134Indep.md and FINDINGS.md for the local replay and its scope.

using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy134Indep : Strategy
    {
        public enum TradeDir { Long, Short, Both }

        private const string LongEntry = "BounceOffSupport";
        private const string ShortEntry = "RejectionFromResistance";
        private const string LongExit = "ExitLong";
        private const string ShortExit = "ExitShort";

        private Swing swing;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy134Indep";
                Description = "Independent Strategy 134 using closes back across confirmed swing levels.";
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

                EnableTimeFilter = true;
                StartTime = 173000;
                EndTime = 224500;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDir.Both;
                SwingStrength = 5;
            }
            else if (State == State.DataLoaded)
            {
                swing = Swing(SwingStrength);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade || CurrentBar < 1)
                return;

            if (EnableTimeFilter && !IsInWindow(ToTime(Time[0])))
            {
                if (FlattenAtWindowEnd && Position.MarketPosition == MarketPosition.Long)
                    ExitLong(LongExit, LongEntry);
                else if (FlattenAtWindowEnd && Position.MarketPosition == MarketPosition.Short)
                    ExitShort(ShortExit, ShortEntry);
                return;
            }

            double support = swing.SwingLow[0];
            double resistance = swing.SwingHigh[0];
            double close = Close[0];

            if (Position.MarketPosition == MarketPosition.Long)
            {
                if (support != 0 && close < support)
                    ExitLong(LongExit, LongEntry);
                return;
            }

            if (Position.MarketPosition == MarketPosition.Short)
            {
                if (resistance != 0 && close > resistance)
                    ExitShort(ShortExit, ShortEntry);
                return;
            }

            if (support == 0 || resistance == 0)
                return;

            double previousClose = Close[1];
            if (Direction != TradeDir.Short && previousClose <= support && close > support)
                EnterLong(Quantity, LongEntry);
            else if (Direction != TradeDir.Long && previousClose >= resistance && close < resistance)
                EnterShort(Quantity, ShortEntry);
        }

        private bool IsInWindow(int now)
        {
            if (StartTime <= EndTime)
                return now >= StartTime && now < EndTime;

            return now >= StartTime || now < EndTime;
        }

        #region Properties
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
        [Range(1, int.MaxValue)]
        [Display(Name = "SwingStrength", Order = 7, GroupName = "Parameters")]
        public int SwingStrength { get; set; }
        #endregion
    }
}
