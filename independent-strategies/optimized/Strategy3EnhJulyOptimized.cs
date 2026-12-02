// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 47-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 47-minute bars, and set StopLossTicks = 24, TakeProfitTicks = 48.
// How they were chosen, and the results: README.md beside this file.
// OPTIMIZED version of the independent replica of ATS Strategy 3 Enhanced (July) (not the author's settings).
// Replica source: Strategy3EnhJulyIndep.cs
// New settings: none. The replica already exposes the PFE lengths, window and brackets.

using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy3EnhJulyOptimized : Strategy
    {
        public enum TradeDir { Long, Short, Both }

        private const string LongSignal = "L";
        private const string ShortSignal = "S";
        private PFE pfe;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy3EnhJulyOptimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 3 Enhanced (July) (not the author's settings).";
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
                DefaultQuantity = 1;

                EnableTimeFilter = true;
                StartTime = 10000;
                EndTime = 13000;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = TradeDir.Both;
                UseStopLoss = false;
                StopLossTicks = 40;
                UseTakeProfit = false;
                TakeProfitTicks = 80;
                PFEPeriod = 14;
                PFESmoothing = 10;
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 47-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                StartTime = 90000; EndTime = 113000; StopLossTicks = 120; TakeProfitTicks = 240;
            }
            else if (State == State.Configure)
            {
                if (UseStopLoss)
                {
                    SetStopLoss(LongSignal, CalculationMode.Ticks, StopLossTicks, false);
                    SetStopLoss(ShortSignal, CalculationMode.Ticks, StopLossTicks, false);
                }

                if (UseTakeProfit)
                {
                    SetProfitTarget(LongSignal, CalculationMode.Ticks, TakeProfitTicks);
                    SetProfitTarget(ShortSignal, CalculationMode.Ticks, TakeProfitTicks);
                }
            }
            else if (State == State.DataLoaded)
            {
                pfe = PFE(Close, PFEPeriod, PFESmoothing);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < Math.Max(1, BarsRequiredToTrade))
                return;

            if (EnableTimeFilter && !InWindow(ToTime(Time[0])))
            {
                // The July oracle holds outside the gate with FlattenAtWindowEnd=true.
                // The public flag preserves the panel value while the window gates orders.
                return;
            }

            // Managed opposite entries close the old trade under NT's "Close position" label.
            if (IsRising(pfe))
            {
                if (Direction != TradeDir.Short && Position.MarketPosition != MarketPosition.Long)
                    EnterLong(Quantity, LongSignal);
            }
            else if (Direction != TradeDir.Long && Position.MarketPosition != MarketPosition.Short)
            {
                EnterShort(Quantity, ShortSignal);
            }
        }

        private bool InWindow(int now)
        {
            if (StartTime <= EndTime)
                return now >= StartTime && now < EndTime;

            return now >= StartTime || now < EndTime;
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
        [Display(Name = "FlattenAtWindowEnd", Description = "Preserves the July panel value. The measured July trades hold through the window end.", Order = 4, GroupName = "Parameters")]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", Order = 5, GroupName = "Parameters")]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Direction", Order = 6, GroupName = "Parameters")]
        public TradeDir Direction { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseStopLoss", Order = 7, GroupName = "Parameters")]
        public bool UseStopLoss { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopLossTicks", Order = 8, GroupName = "Parameters")]
        public int StopLossTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "UseTakeProfit", Order = 9, GroupName = "Parameters")]
        public bool UseTakeProfit { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TakeProfitTicks", Order = 10, GroupName = "Parameters")]
        public int TakeProfitTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PFEPeriod", Order = 11, GroupName = "Parameters")]
        public int PFEPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "PFESmoothing", Order = 12, GroupName = "Parameters")]
        public int PFESmoothing { get; set; }
    }
}
