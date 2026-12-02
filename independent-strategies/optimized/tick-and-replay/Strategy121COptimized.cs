// OPTIMIZED version of the independent replica of ATS Strategy 121C (not the author's settings).
// ---- OPTIMIZED DEFAULTS ----
// NQ and MNQ: Order Flow Volumetric, base Minute 15, BidAsk, 1 tick per level.
// ES and MES: same bars and defaults; set StopTicks = 12 and TargetTicks = 32.
// Use instrument trading hours and a US Central clock. Select the primary bars on the chart or in Analyzer.
// Replica: Strategy121CIndep.cs + Strategy121IndepBase.cs; base Minute 5.
// Replica StartTime = 94500, EndTime = 121500, CloseLocMax = 0.34, StopTicks = 30,
// TargetTicks = 160, MaxBarsInTrade = 20. New MinBarDelta and MinDeltaSl both replace literal 0.
// Selection and execution assumptions are in ../_report.md and ../result_Strategy121C.json.
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.BarsTypes;

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public enum Strategy121COptimizedDirection
    {
        Long
    }

    public class Strategy121COptimized : Strategy
    {
        private const string EntrySignal = "ExhFade";
        private VolumetricBarsType volumetric;
        private int barsInTrade;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy121COptimized";
                Description = "OPTIMIZED version of the independent replica of ATS Strategy 121C (not the author's settings).";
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
                StartTime = 84500;
                EndTime = 121500;
                FlattenAtWindowEnd = true;
                Quantity = 1;
                Direction = Strategy121COptimizedDirection.Long;
                StopTicks = 60;
                TargetTicks = 160;
                MaxBarsInTrade = 20;
                CloseLocMax = 0.2;
                MinBarDelta = 30;
                MinDeltaSl = 0;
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
            if (!inWindow || Direction != Strategy121COptimizedDirection.Long)
                return;
            if (IsExitOnSessionCloseStrategy && Bars.IsLastBarOfSession)
                return;

            double range = High[0] - Low[0];
            if (range <= 0 || (Close[0] - Low[0]) / range > CloseLocMax)
                return;

            var volume = volumetric.Volumes[CurrentBar];
            if (volume.BarDelta > MinBarDelta && volume.DeltaSl > MinDeltaSl)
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
        public Strategy121COptimizedDirection Direction { get; set; }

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

        [NinjaScriptProperty]
        [Display(Name = "MinBarDelta", GroupName = "Parameters", Order = 10)]
        public int MinBarDelta { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "MinDeltaSl", GroupName = "Parameters", Order = 11)]
        public int MinDeltaSl { get; set; }
    }
}
