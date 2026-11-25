// Independent NinjaScript for the July 2026 Strategy 120a Enhanced.
// Specification: the June author's description of one trade a day at the cash
// open on 60-minute bars (2026-06-21-automated-trading-strategy-120-this/index.md
// lines 3, 177-185), the July release identification (2026-07-11-the-best-of-the-best-the-licensed/index.md
// lines 95-108), and the Enhanced Strategy Analyzer panel.
// Strategy120aIndep.cs supplies the independently verified June bracket model.
// Fixed readings were compared with the licensee's historical trade exports.
// NinjaTrader's primary bars drive the clock crossing and ATR. The NG replay
// in FINDINGS_R2.md explains the effect of sparse historical input on both.

#region Using declarations
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy120aEnhIndep : Strategy
    {
        private const string EntrySignal = "BuyOpen";
        private ATR atr;
        private DateTime lastEntryDate;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "Strategy120aEnhIndep";
                Description = "One long per date when consecutive same-date bar closes cross the entry time, with signal-close ATR brackets.";
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 0;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                IsFillLimitOnTouch = false;
                Slippage = 2;
                IncludeCommission = false;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                DefaultQuantity = 1;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                IsInstantiatedOnEachOptimizationIteration = true;

                AtrPeriod = 14;
                StopAtrMult = 4.0;
                TargetAtrMult = 1.5;
                MaxBarsInTrade = 5;
                EntryHour = 8;
                EntryMinute = 30;
                EnableLong = true;
                EnableShort = false;
                FallbackStopTicks = 640;
                FallbackTargetTicks = 240;
                EnableRegimeFilter = false;
                RegimeEmaPeriod = 50;
            }
            else if (State == State.DataLoaded)
            {
                atr = ATR(AtrPeriod);
                lastEntryDate = DateTime.MinValue;
            }
        }

        protected override void OnBarUpdate()
        {
            if (!EnableLong || CurrentBar < 1 || CurrentBar < BarsRequiredToTrade)
                return;
            if (Position.MarketPosition != MarketPosition.Flat)
                return;

            DateTime date = Time[0].Date;
            if (date == lastEntryDate || Time[1].Date != date)
                return;

            int entryTime = ToTime(EntryHour, EntryMinute, 0);
            if (ToTime(Time[1]) >= entryTime || ToTime(Time[0]) < entryTime)
                return;

            if (CurrentBar < AtrPeriod)
            {
                SetStopLoss(CalculationMode.Ticks, FallbackStopTicks);
                SetProfitTarget(CalculationMode.Ticks, FallbackTargetTicks);
            }
            else
            {
                double range = atr[0];
                double stop = Instrument.MasterInstrument.RoundToTickSize(Close[0] - StopAtrMult * range);
                double target = Instrument.MasterInstrument.RoundToTickSize(Close[0] + TargetAtrMult * range);
                SetStopLoss(CalculationMode.Price, stop);
                SetProfitTarget(CalculationMode.Price, target);
            }

            EnterLong(EntrySignal);
            lastEntryDate = date;
        }

        #region Properties
        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 1, GroupName = "Parameters")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "StopAtrMult", Order = 2, GroupName = "Parameters")]
        public double StopAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "TargetAtrMult", Order = 3, GroupName = "Parameters")]
        public double TargetAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxBarsInTrade", Description = "Recorded panel value. The tested configuration exits through its bracket or session close.", Order = 4, GroupName = "Parameters")]
        public int MaxBarsInTrade { get; set; }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EntryHour", Order = 5, GroupName = "Parameters")]
        public int EntryHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntryMinute", Order = 6, GroupName = "Parameters")]
        public int EntryMinute { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableLong", Order = 7, GroupName = "Parameters")]
        public bool EnableLong { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableShort", Description = "Recorded panel setting. Short behavior is unverified.", Order = 8, GroupName = "Parameters")]
        public bool EnableShort { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackStopTicks", Order = 9, GroupName = "Parameters")]
        public int FallbackStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackTargetTicks", Order = 10, GroupName = "Parameters")]
        public int FallbackTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableRegimeFilter", Description = "Recorded panel setting. Enabled regime-filter behavior is unverified.", Order = 11, GroupName = "Parameters")]
        public bool EnableRegimeFilter { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "RegimeEmaPeriod", Order = 12, GroupName = "Parameters")]
        public int RegimeEmaPeriod { get; set; }
        #endregion
    }
}
