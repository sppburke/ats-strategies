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

namespace NinjaTrader.NinjaScript.Strategies
{
    public class WyckoffStrategy : Strategy
    {
        private double swingLowPrice;
        private double swingHighPrice;
        private double averageVolume;
        private int swingStrength = 5;
        private Swing swingIndicator;

        [NinjaScriptProperty]
        [Display(Name = "Volume Threshold Multiplier", Order = 1, GroupName = "Parameters")]
        public double VolumeMultiplier { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "WyckoffStrategy";
                Calculate = Calculate.OnBarClose;
                VolumeMultiplier = 1.5; // Default multiplier for high volume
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
            if (CurrentBar < swingStrength + 20)
                return;

            // Update average volume
            averageVolume = SMA(Volume, 20)[0];

            // Identify swing highs and lows
            if (swingIndicator.SwingLow[0] != 0)
                swingLowPrice = swingIndicator.SwingLow[0];

            if (swingIndicator.SwingHigh[0] != 0)
                swingHighPrice = swingIndicator.SwingHigh[0];

            // Check for Spring pattern
            if (IsSpring())
            {
                EnterLong("SpringEntry");
                SetStopLoss("SpringEntry", CalculationMode.Price, swingLowPrice - (TickSize * 10), false);
                SetProfitTarget("SpringEntry", CalculationMode.Ticks, 50);
            }

            // Check for Upthrust pattern
            if (IsUpthrust())
            {
                EnterShort("UpthrustEntry");
                SetStopLoss("UpthrustEntry", CalculationMode.Price, swingHighPrice + (TickSize * 10), false);
                SetProfitTarget("UpthrustEntry", CalculationMode.Ticks, 50);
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
