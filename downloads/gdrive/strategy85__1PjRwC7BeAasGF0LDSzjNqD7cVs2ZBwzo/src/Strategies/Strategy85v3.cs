#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Chart;
using NinjaTrader.Gui.SuperDom;
using NinjaTrader.Gui.Tools;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.Core.FloatingPoint;
using NinjaTrader.NinjaScript.Indicators;
using NinjaTrader.NinjaScript.DrawingTools;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy85v3 : Strategy
    {
        private const double NqMultiplier = 20;
        private const double MnqMultiplier = 2;

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name="Entry Spread", Description="Spread threshold for entry", Order=1, GroupName="Parameters")]
        public double EntrySpreadThreshold { get; set; }

        [NinjaScriptProperty]
        [Range(0, double.MaxValue)]
        [Display(Name="Exit Spread", Description="Spread threshold for exit", Order=2, GroupName="Parameters")]
        public double ExitSpreadThreshold { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "MNQ Instrument", Description = "The MNQ instrument to trade", Order = 3, GroupName = "Parameters")]
        public string MnqInstrumentName { get; set; }

        private double lastSpreadValue = 0;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = @"MNQ-NQ Spread Strategy";
                Name = "Strategy85v3";
                Calculate = Calculate.OnEachTick;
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

                // Set default values for the properties
                EntrySpreadThreshold = 90;
                ExitSpreadThreshold = 26;
                MnqInstrumentName = "MNQ 09-24";  // Adjust this to the correct MNQ instrument
            }
            else if (State == State.Configure)
            {
                AddDataSeries(MnqInstrumentName, BarsPeriodType.Minute, 1);
            }
            else if (State == State.DataLoaded)
            {
                // Print strategy parameters for debugging
                Print("Strategy Parameters:");
                Print("Entry Spread Threshold: " + EntrySpreadThreshold);
                Print("Exit Spread Threshold: " + ExitSpreadThreshold);
                Print("MNQ Instrument: " + MnqInstrumentName);
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || CurrentBars[0] < 1 || CurrentBars[1] < 1) 
                return;

            double nqPrice = Close[0];
            double mnqPrice = Closes[1][0];
            
            double currentSpread = (nqPrice * NqMultiplier) - (mnqPrice * MnqMultiplier * 10);

            // Only print if the spread has changed significantly
            if (Math.Abs(currentSpread - lastSpreadValue) > 1)
            {
                Print($"Time: {Time[0]}, NQ: {nqPrice}, MNQ: {mnqPrice}, Spread: {currentSpread}");
                lastSpreadValue = currentSpread;
            }

            // Spread trading logic
            if (Position.MarketPosition == MarketPosition.Flat)
            {
                if (currentSpread > EntrySpreadThreshold)
                {
                    EnterShort(Convert.ToInt32(DefaultQuantity), "NQ Entry");
                    EnterLong(1, Convert.ToInt32(DefaultQuantity * 10), "MNQ Entry");
                    Print($"Entering Short NQ, Long MNQ at spread: {currentSpread}");
                }
                else if (currentSpread < -EntrySpreadThreshold)
                {
                    EnterLong(Convert.ToInt32(DefaultQuantity), "NQ Entry");
                    EnterShort(1, Convert.ToInt32(DefaultQuantity * 10), "MNQ Entry");
                    Print($"Entering Long NQ, Short MNQ at spread: {currentSpread}");
                }
            }
            else if ((currentSpread < ExitSpreadThreshold && Position.MarketPosition == MarketPosition.Short) || 
                     (currentSpread > -ExitSpreadThreshold && Position.MarketPosition == MarketPosition.Long))
            {
                ExitLong("NQ Exit", "NQ Entry");
                ExitShort("NQ Exit", "NQ Entry");
                ExitLong(1, "MNQ Exit", "MNQ Entry");
                ExitShort(1, "MNQ Exit", "MNQ Entry");
                Print($"Exiting positions at spread: {currentSpread}");
            }
        }
    }
}
