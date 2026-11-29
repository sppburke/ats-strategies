// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 21-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 21-minute bars, the same settings.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 134 (not the author's settings).
// Replica source: Strategy134Indep.cs
// New settings and replica defaults:
//   PriorCloseBarsAgo (default 1)

using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy134Optimized : Strategy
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
                Name = "Strategy134Optimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 134 (not the author's settings).";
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

                PriorCloseBarsAgo = 1;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 21-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StartTime = 83000; EndTime = 104500; SwingStrength = 7; PriorCloseBarsAgo = 2;
            }
            else if (State == State.DataLoaded)
            {
                swing = Swing(SwingStrength);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade || CurrentBar < PriorCloseBarsAgo)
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

            double previousClose = Close[PriorCloseBarsAgo];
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

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PriorCloseBarsAgo", Order = 1, GroupName = "0. Optimized version")]
        public int PriorCloseBarsAgo { get; set; }
        #endregion
    }
}
