// specification replica, unverified: the keyed build produced no trades to compare
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.BarsTypes;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy132Indep : Strategy
    {
        public enum TradeDirection { Long, Short, Both }

        private const string LongEntry = "Long";
        private const string ShortEntry = "Short";
        private VolumetricBarsType volumetricBars;
        private TimeZoneInfo centralTimeZone;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy132Indep";
                Description = "Unverified Strategy 132 deployment on NQ 5-minute Order Flow Volumetric. Entry signal unspecified.";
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
                UseCentralClock = true;
            }
            else if (State == State.Configure)
            {
                if (EnableTimeFilter && (!IsClockTime(StartTime) || !IsClockTime(EndTime)))
                    throw new ArgumentException("Window times must be valid HHMMSS values.");
            }
            else if (State == State.DataLoaded)
            {
                volumetricBars = Bars.BarsSeries.BarsType as VolumetricBarsType;
                if (volumetricBars == null)
                    Print(Name + ": use a primary Order Flow Volumetric series. The documented series is NQ, Minute 5.");
                else
                    Print(Name + ": the published sources leave the entry signal unspecified.");
                if (UseCentralClock && EnableTimeFilter)
                    centralTimeZone = TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || volumetricBars == null)
                return;

            MarketPosition position = Position.MarketPosition;
            if (EnableTimeFilter && !InWindow(WindowTime()))
            {
                if (FlattenAtWindowEnd && position == MarketPosition.Long)
                    ExitLong("Window end", LongEntry);
                else if (FlattenAtWindowEnd && position == MarketPosition.Short)
                    ExitShort("Window end", ShortEntry);
                return;
            }

            if (CurrentBar < BarsRequiredToTrade)
                return;

            MarketPosition desired = PublishedEntrySignal(volumetricBars);
            if (desired == MarketPosition.Long && position != desired && Direction != TradeDirection.Short)
                EnterLong(Quantity, LongEntry);
            else if (desired == MarketPosition.Short && position != desired && Direction != TradeDirection.Long)
                EnterShort(Quantity, ShortEntry);
        }

        // No published predicate is available. Flat signals that there is no entry instruction.
        // This hook allows the window and order handling to be tested with predetermined signals.
        protected virtual MarketPosition PublishedEntrySignal(VolumetricBarsType primaryBars)
        {
            return MarketPosition.Flat;
        }

        private int WindowTime()
        {
            if (!UseCentralClock)
                return ToTime(Time[0]);
            DateTime stamp = DateTime.SpecifyKind(Time[0], DateTimeKind.Unspecified);
            return ToTime(TimeZoneInfo.ConvertTime(stamp, NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo,
                centralTimeZone));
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
        [Display(Name = "UseCentralClock", GroupName = "Deployment", Order = 6)]
        public bool UseCentralClock { get; set; }
    }
}
