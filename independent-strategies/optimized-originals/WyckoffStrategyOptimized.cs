// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 30-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 30-minute bars, and set StopOffsetTicks = 4, ProfitTargetTicks = 11.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class WyckoffStrategy (Strategy 86; not the author's settings).
// Reference: boxsrc/Strategies/ATS/ContinuationStrategies/WyckoffStrategy.cs
// Download: downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs
// VolumeAveragePeriod replaces 20 in the volume SMA and its warm-up allowance.
// StopOffsetTicks replaces the 10-tick stop offset beyond either swing.
// ProfitTargetTicks replaces the 50-tick profit target on both entries.

#region Using declarations
using System;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.Strategies;
#endregion

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class WyckoffStrategyOptimized : Strategy
    {
        private double swingLowPrice;
        private double swingHighPrice;
        private double averageVolume;
        private int swingStrength = 5;
        private Swing swingIndicator;

        [NinjaScriptProperty]
        [Display(Name = "Volume Threshold Multiplier", Order = 1, GroupName = "Parameters")]
        public double VolumeMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "VolumeAveragePeriod", Order = 1, GroupName = "0. Optimized version")]
        public int VolumeAveragePeriod { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "StopOffsetTicks", Order = 2, GroupName = "0. Optimized version")]
        public int StopOffsetTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "ProfitTargetTicks", Order = 3, GroupName = "0. Optimized version")]
        public int ProfitTargetTicks { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "WyckoffStrategyOptimized";
                Description = "OPTIMIZED version of the author's open-source ATS class WyckoffStrategy (Strategy 86; not the author's settings).";
                VolumeAveragePeriod = 20;
                StopOffsetTicks = 10;
                ProfitTargetTicks = 50;
                Calculate = Calculate.OnBarClose;
                VolumeMultiplier = 1.5; // Default multiplier for high volume
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 30-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                VolumeMultiplier = 2.625; VolumeAveragePeriod = 6; StopOffsetTicks = 19; ProfitTargetTicks = 55;
            }
            else if (State == State.DataLoaded)
            {
                // Initialize indicators
                swingIndicator = Swing(swingStrength);
            }
        }

        protected override void OnBarUpdate()
        {
            // Ensure enough bars are present
            if (CurrentBar < swingStrength + VolumeAveragePeriod)
                return;

            // Update average volume
            averageVolume = SMA(Volume, VolumeAveragePeriod)[0];

            // Identify swing highs and lows
            if (swingIndicator.SwingLow[0] != 0)
                swingLowPrice = swingIndicator.SwingLow[0];

            if (swingIndicator.SwingHigh[0] != 0)
                swingHighPrice = swingIndicator.SwingHigh[0];

            // Check for Spring pattern
            if (IsSpring())
            {
                EnterLong("SpringEntry");
                SetStopLoss("SpringEntry", CalculationMode.Price, swingLowPrice - (TickSize * StopOffsetTicks), false);
                SetProfitTarget("SpringEntry", CalculationMode.Ticks, ProfitTargetTicks);
            }

            // Check for Upthrust pattern
            if (IsUpthrust())
            {
                EnterShort("UpthrustEntry");
                SetStopLoss("UpthrustEntry", CalculationMode.Price, swingHighPrice + (TickSize * StopOffsetTicks), false);
                SetProfitTarget("UpthrustEntry", CalculationMode.Ticks, ProfitTargetTicks);
            }
        }

        private bool IsSpring()
        {
            // Price dips below previous swing low and closes above it on high volume
            bool priceDippedBelowSupport = Low[0] < swingLowPrice;
            bool priceClosedAboveSupport = Close[0] > swingLowPrice;
            bool highVolume = Volume[0] > averageVolume * VolumeMultiplier;

            return priceDippedBelowSupport && priceClosedAboveSupport && highVolume;
        }

        private bool IsUpthrust()
        {
            // Price rises above previous swing high and closes below it on high volume
            bool priceRoseAboveResistance = High[0] > swingHighPrice;
            bool priceClosedBelowResistance = Close[0] < swingHighPrice;
            bool highVolume = Volume[0] > averageVolume * VolumeMultiplier;

            return priceRoseAboveResistance && priceClosedBelowResistance && highVolume;
        }
    }
}
