// Independent Strategy 121 order-flow logic shared by the three deployments.
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.BarsTypes;

namespace NinjaTrader.NinjaScript.Strategies
{
    public enum Strategy121Direction
    {
        Long
    }

    public abstract class Strategy121IndepBase : Strategy
    {
        private const string EntrySignal = "ExhFade";
        private VolumetricBarsType volumetric;
        private int barsInTrade;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Long exhaustion fades on Order Flow Volumetric bars.";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 2;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 0;
                IncludeCommission = false;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                TimeInForce = TimeInForce.Gtc;
                IsExitOnSessionCloseStrategy = true;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IsInstantiatedOnEachOptimizationIteration = true;

                EnableTimeFilter = true;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = Strategy121Direction.Long;
                StopTicks = 30;
                TargetTicks = 160;
                MaxBarsInTrade = 20;
                CloseLocMax = 0.34;
            }
            else if (State == State.Configure)
            {
                IncludeTradeHistoryInBacktest = true;
                SetStopLoss(EntrySignal, CalculationMode.Ticks, StopTicks, false);
                SetProfitTarget(EntrySignal, CalculationMode.Ticks, TargetTicks);
            }
            else if (State == State.DataLoaded)
            {
                volumetric = Bars.BarsSeries.BarsType as VolumetricBarsType;
                barsInTrade = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBar < BarsRequiredToTrade || volumetric == null)
                return;

            bool inWindow = !EnableTimeFilter || IsInWindow(ToTime(Time[0]));
            if (Position.MarketPosition != MarketPosition.Flat)
            {
                if (Position.MarketPosition == MarketPosition.Long)
                    ManageLong(inWindow);
                return;
            }

            barsInTrade = 0;
            if (!inWindow || Direction != Strategy121Direction.Long)
                return;
            if (IsExitOnSessionCloseStrategy && Bars.IsLastBarOfSession)
                return;

            double range = High[0] - Low[0];
            if (range <= 0 || (Close[0] - Low[0]) / range > CloseLocMax)
                return;

            var volume = volumetric.Volumes[CurrentBar];
            if (volume.BarDelta > 0 && volume.DeltaSl > 0)
                EnterLong(Quantity, EntrySignal);
        }

        private bool IsInWindow(int now)
        {
            if (StartTime <= EndTime)
                return now >= StartTime && now < EndTime;
            return now >= StartTime || now < EndTime;
        }

        private void ManageLong(bool inWindow)
        {
            // The fill bar is the first held bar. The market exit fills on the next bar in Analyzer.
            ++barsInTrade;
            if (!inWindow && FlattenAtWindowEnd)
                ExitLong("WinExit", EntrySignal);
            else if (barsInTrade >= MaxBarsInTrade)
                ExitLong("TimeStop", EntrySignal);
        }

        [NinjaScriptProperty]
        [Display(Name = "EnableTimeFilter", GroupName = "Parameters", Order = 0)]
        public bool EnableTimeFilter { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "StartTime", GroupName = "Parameters", Order = 1)]
        public int StartTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EndTime", GroupName = "Parameters", Order = 2)]
        public int EndTime { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "FlattenAtWindowEnd", GroupName = "Parameters", Order = 3)]
        public bool FlattenAtWindowEnd { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Quantity", GroupName = "Parameters", Order = 4)]
        public int Quantity { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Direction", GroupName = "Parameters", Order = 5)]
        public Strategy121Direction Direction { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopTicks", GroupName = "Parameters", Order = 6)]
        public int StopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TargetTicks", GroupName = "Parameters", Order = 7)]
        public int TargetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "MaxBarsInTrade", GroupName = "Parameters", Order = 8)]
        public int MaxBarsInTrade { get; set; }

        [NinjaScriptProperty]
        [Range(0.0, 1.0)]
        [Display(Name = "CloseLocMax", GroupName = "Parameters", Order = 9)]
        public double CloseLocMax { get; set; }
    }
}
