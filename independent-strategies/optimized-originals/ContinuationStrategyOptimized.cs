// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 69-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 69-minute bars, and set TrailTicks = 4.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class ContinuationStrategy (Strategy 86; not the author's settings).
// Reference: boxsrc/Strategies/ATS/ContinuationStrategies/ContinuationStrategy.cs
// Archive: downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs
// StopReferenceBarsAgo (the author's literal: 1) replaces the bars-ago index in Low[1] and High[1].
// TrailTicks (the author's literal: 20) replaces the tick distance in both SetTrailStop calls.
// The author's class refuses every instrument but NQ (an exception in State.Configure); this version leaves that check out, so that it can be used on
// ES, MES and MNQ as well. On NQ nothing changes.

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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class ContinuationStrategyOptimized : Strategy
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

        [NinjaScriptProperty]
        [Range(1, 2)]
        [Display(Name = "StopReferenceBarsAgo", Order = 1, GroupName = "0. Optimized version")]
        public int StopReferenceBarsAgo { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "TrailTicks", Order = 2, GroupName = "0. Optimized version")]
        public int TrailTicks { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                // Strategy defaults
                Name = "ContinuationStrategyOptimized";
                Description = "OPTIMIZED version of the author's open-source ATS class ContinuationStrategy (Strategy 86; not the author's settings).";
                Calculate = Calculate.OnBarClose;
                FastMAPeriod = 50;
                SlowMAPeriod = 200;
                VolumeThreshold = 10000; // Example threshold

                StopReferenceBarsAgo = 1;
                TrailTicks = 20;

                // Disable default stop loss and profit target
                // We'll set stop losses in OnBarUpdate before entering positions
                // ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 69-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                FastMAPeriod = 70; SlowMAPeriod = 88; VolumeThreshold = 15000;
            }
            else if (State == State.Configure)
            {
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
                        double stopPrice = Low[StopReferenceBarsAgo];

                        // Implement trailing stop - Set before entering position
                        SetTrailStop("LongEntry", CalculationMode.Ticks, TrailTicks, false);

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
                        double stopPrice = High[StopReferenceBarsAgo];

                        // Implement trailing stop - Set before entering position
                        SetTrailStop("ShortEntry", CalculationMode.Ticks, TrailTicks, false);

                        // Set Stop Loss - Set before entering position
                        SetStopLoss("ShortEntry", CalculationMode.Price, stopPrice, false);

                        EnterShort("ShortEntry");
                    }
                }
            }
        }
    }
}
