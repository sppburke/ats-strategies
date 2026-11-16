#region Using declarations
using System;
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
    public class ContinuationStrategy : Strategy
    {
        private SMA fastMA;
        private SMA slowMA;

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Fast MA Period", Order = 1, GroupName = "Parameters")]
        public int FastMAPeriod
        { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "Slow MA Period", Order = 2, GroupName = "Parameters")]
        public int SlowMAPeriod
        { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name = "Volume Threshold", Order = 3, GroupName = "Parameters")]
        public double VolumeThreshold
        { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                // Strategy defaults
                Name = "ContinuationStrategy";
                Calculate = Calculate.OnBarClose;
                FastMAPeriod = 50;
                SlowMAPeriod = 200;
                VolumeThreshold = 10000; // Example threshold

                // Disable default stop loss and profit target
                // We'll set stop losses in OnBarUpdate before entering positions
            }
            else if (State == State.Configure)
            {
                // Ensure the strategy uses the NQ instrument
                if (Instrument.MasterInstrument.Name != "NQ")
                    throw new Exception("This strategy is designed for NQ futures.");

                // Set maximum entries per direction
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
            }
            else if (State == State.DataLoaded)
            {
                // Initialize indicators
                fastMA = SMA(FastMAPeriod);
                slowMA = SMA(SlowMAPeriod);
            }
        }

        protected override void OnBarUpdate()
        {
            // Ensure enough bars are present
            if (CurrentBar < Math.Max(FastMAPeriod, SlowMAPeriod) + 1)
                return;

            // Volume Confirmation
            if (Volume[0] < VolumeThreshold)
                return; // Skip if volume is below threshold

            // Bullish Trend Continuation
            if (fastMA[0] > slowMA[0]) // Uptrend condition
            {
                if (Close[0] < fastMA[0]) // Price pulls back below fast MA
                {
                    if (Position.MarketPosition == MarketPosition.Flat)
                    {
                        // Set Stop Loss at the previous bar's low
                        double stopPrice = Low[1];

                        // Implement trailing stop - Set before entering position
                        SetTrailStop("LongEntry", CalculationMode.Ticks, 20, false);

                        // Set Stop Loss - Set before entering position
                        SetStopLoss("LongEntry", CalculationMode.Price, stopPrice, false);

                        EnterLong("LongEntry");
                    }
                }
            }
            // Bearish Trend Continuation
            else if (fastMA[0] < slowMA[0]) // Downtrend condition
            {
                if (Close[0] > fastMA[0]) // Price pulls back above fast MA
                {
                    if (Position.MarketPosition == MarketPosition.Flat)
                    {
                        // Set Stop Loss at the previous bar's high
                        double stopPrice = High[1];

                        // Implement trailing stop - Set before entering position
                        SetTrailStop("ShortEntry", CalculationMode.Ticks, 20, false);

                        // Set Stop Loss - Set before entering position
                        SetStopLoss("ShortEntry", CalculationMode.Price, stopPrice, false);

                        EnterShort("ShortEntry");
                    }
                }
            }
        }
    }
}
