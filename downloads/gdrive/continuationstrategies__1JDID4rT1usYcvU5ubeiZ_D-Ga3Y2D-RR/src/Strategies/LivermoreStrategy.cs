#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui.NinjaScript;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.Strategies;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class LivermoreStrategy : Strategy
    {
        private EMA fastEMA;
        private EMA slowEMA;
        private SMA volumeSMA;
        private double averageVolume;
        private int swingStrength = 5;
        private int currentPyramids = 0;
        private List<double> pivotalPoints = new List<double>();
        private Swing swingIndicator;

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Fast EMA Period", Order = 1, GroupName = "Parameters")]
        public int FastEMAPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Slow EMA Period", Order = 2, GroupName = "Parameters")]
        public int SlowEMAPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Volume SMA Period", Order = 3, GroupName = "Parameters")]
        public int VolumeSMAPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, 10)]
        [Display(Name = "Max Pyramids", Order = 4, GroupName = "Parameters")]
        public int MaxPyramids { get; set; }

        [NinjaScriptProperty]
        [Range(0.1, 10)]
        [Display(Name = "Volume Multiplier", Order = 5, GroupName = "Parameters")]
        public double VolumeMultiplier { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "LivermoreStrategy";
                Calculate = Calculate.OnBarClose;
                FastEMAPeriod = 20;
                SlowEMAPeriod = 50;
                VolumeSMAPeriod = 20;
                VolumeMultiplier = 1.5;
                MaxPyramids = 3;

                // Allow Pyramiding
                EntriesPerDirection = MaxPyramids;
                EntryHandling = EntryHandling.UniqueEntries;
            }
            else if (State == State.Configure)
            {
                // Ensure the strategy uses the NQ instrument
                if (Instrument.MasterInstrument.Name != "NQ")
                    throw new Exception("This strategy is designed for NQ futures.");

                // Risk Management - Set global stop loss and profit target
                SetStopLoss(CalculationMode.Ticks, 20);
                SetProfitTarget(CalculationMode.Ticks, 100);
            }
            else if (State == State.DataLoaded)
            {
                fastEMA = EMA(FastEMAPeriod);
                slowEMA = EMA(SlowEMAPeriod);
                volumeSMA = SMA(Volume, VolumeSMAPeriod);
                swingIndicator = Swing(swingStrength);
            }
        }

        protected override void OnBarUpdate()
        {
            // Ensure enough bars are present
            int maxPeriod = Math.Max(FastEMAPeriod, Math.Max(SlowEMAPeriod, VolumeSMAPeriod)) + swingStrength;
            if (CurrentBar < maxPeriod)
                return;

            // Update average volume
            averageVolume = volumeSMA[0];

            // Identify Pivotal Points
            IdentifyPivotalPoints();

            // Check if we have at least one pivotal point
            if (pivotalPoints.Count == 0)
                return;

            // Determine Trend Direction
            bool isUptrend = fastEMA[0] > slowEMA[0] && IsRising(fastEMA);
            bool isDowntrend = fastEMA[0] < slowEMA[0] && IsFalling(fastEMA);

            // Volume Confirmation
            bool highVolume = Volume[0] > averageVolume * VolumeMultiplier;

            // Long Entry Conditions
            if (isUptrend && highVolume && Close[0] > pivotalPoints[pivotalPoints.Count - 1])
            {
                EnterOrPyramidLong();
            }
            // Short Entry Conditions
            else if (isDowntrend && highVolume && Close[0] < pivotalPoints[pivotalPoints.Count - 1])
            {
                EnterOrPyramidShort();
            }

            // Reset Pyramiding Counter if Flat
            if (Position.MarketPosition == MarketPosition.Flat)
                currentPyramids = 0;
        }

        private void IdentifyPivotalPoints()
        {
            // Identify swing highs and lows as pivotal points
            if (swingIndicator.SwingHigh[0] != 0)
            {
                double swingHighPrice = swingIndicator.SwingHigh[0];
                if (!pivotalPoints.Contains(swingHighPrice))
                    pivotalPoints.Add(swingHighPrice);
            }

            if (swingIndicator.SwingLow[0] != 0)
            {
                double swingLowPrice = swingIndicator.SwingLow[0];
                if (!pivotalPoints.Contains(swingLowPrice))
                    pivotalPoints.Add(swingLowPrice);
            }

            // Keep only recent pivotal points
            if (pivotalPoints.Count > 10)
                pivotalPoints.RemoveAt(0);
        }

        private void EnterOrPyramidLong()
        {
            if (Position.MarketPosition == MarketPosition.Flat)
            {
                EnterLong("LongEntry");
                currentPyramids = 1;
            }
            else if (Position.MarketPosition == MarketPosition.Long && currentPyramids < MaxPyramids)
            {
                EnterLong("PyramidLong" + currentPyramids);
                currentPyramids++;
            }
        }

        private void EnterOrPyramidShort()
        {
            if (Position.MarketPosition == MarketPosition.Flat)
            {
                EnterShort("ShortEntry");
                currentPyramids = 1;
            }
            else if (Position.MarketPosition == MarketPosition.Short && currentPyramids < MaxPyramids)
            {
                EnterShort("PyramidShort" + currentPyramids);
                currentPyramids++;
            }
        }
    }
}
