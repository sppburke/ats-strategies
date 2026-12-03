// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ: 45-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES: 45-minute bars, and set EntrySpreadThreshold = 87, ExitSpreadThreshold = 97.6, MnqInstrumentName = MES.
// Not run on MNQ and MES: the figures and these settings are for NQ, ES only.
// The contract month of the series this class adds is not written into the code any more (MNQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// Description = "OPTIMIZED version of the author's open-source ATS class Strategy85v3 (Strategy 85; not the author's settings)."
// Reference source: boxsrc/Strategies/ATS/Strategy85/Strategy85v3.cs
// Archive source: downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/src/Strategies/Strategy85v3.cs
// PrimaryPointValue replaces the NqMultiplier constant (20) in the spread.
// SecondaryPointValue replaces the MnqMultiplier constant (2) in the spread.
// SecondarySpreadContracts replaces 10 in the secondary leg of the spread formula.
// SecondaryEntryQuantityMultiplier replaces 10 in each secondary entry order's quantity.
// SecondarySignalExitQuantity replaces the quantity 1 in both exits naming the MNQ Entry signal.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. No each-tick variant is delivered:
// in the 2026-12-01 tick simulation, 8 of 20 NQ/MNQ combinations gained after costs, all on a stale price stream. All 20 ES/MES combinations lost (see DECISIONS.md).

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

namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
    public class Strategy85v3Optimized : Strategy
    {
    	// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
    	[NinjaScriptProperty]
    	[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (MNQ).", Order = 900, GroupName = "0. Optimized version")]
    	public string AddedSeriesMonth { get; set; }

    	private string AddedContract(string root)
    	{
    		string month = (AddedSeriesMonth ?? "").Trim();
    		if (month.Length == 0 && ",ZN,GC,CL,".IndexOf("," + root + ",", StringComparison.Ordinal) < 0 && Instrument != null && Instrument.MasterInstrument.InstrumentType == NinjaTrader.Cbi.InstrumentType.Future)
    			month = Instrument.Expiry.ToString("MM-yy", System.Globalization.CultureInfo.InvariantCulture);
    		if (month.Length == 0)
    		{
    			NinjaTrader.Cbi.Instrument any = NinjaTrader.Cbi.Instrument.GetInstrument(root + " 12-26");
    			DateTime since = DateTime.MinValue, contract = DateTime.MinValue;
    			if (any != null)
    				foreach (NinjaTrader.Cbi.Rollover r in any.MasterInstrument.RolloverCollection)
    					if (r.Date <= NinjaTrader.Core.Globals.Now.Date && r.Date > since)
    					{
    						since = r.Date;
    						contract = r.ContractMonth;
    					}
    			month = contract == DateTime.MinValue ? "12-26" : contract.ToString("MM-yy", System.Globalization.CultureInfo.InvariantCulture);
    		}
    		return root + " " + month;
    	}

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

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "PrimaryPointValue", Order = 1, GroupName = "0. Optimized version")]
        public double PrimaryPointValue { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "SecondaryPointValue", Order = 2, GroupName = "0. Optimized version")]
        public double SecondaryPointValue { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SecondarySpreadContracts", Order = 3, GroupName = "0. Optimized version")]
        public int SecondarySpreadContracts { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SecondaryEntryQuantityMultiplier", Order = 4, GroupName = "0. Optimized version")]
        public int SecondaryEntryQuantityMultiplier { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "SecondarySignalExitQuantity", Order = 5, GroupName = "0. Optimized version")]
        public int SecondarySignalExitQuantity { get; set; }

        private double lastSpreadValue = 0;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                AddedSeriesMonth = "";
                Description = @"OPTIMIZED version of the author's open-source ATS class Strategy85v3 (Strategy 85; not the author's settings). MNQ-NQ Spread Strategy";
                Name = "Strategy85v3Optimized";
                Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnEachTick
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

                PrimaryPointValue = 20;
                SecondaryPointValue = 2;
                SecondarySpreadContracts = 10;
                SecondaryEntryQuantityMultiplier = 10;
                SecondarySignalExitQuantity = 1;

                // Set default values for the properties
                EntrySpreadThreshold = 90;
                ExitSpreadThreshold = 26;
                MnqInstrumentName = "MNQ";  // The micro of the pair; the contract month is added (a name with a month is used as it is).
                // ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ on 45-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
                EntrySpreadThreshold = 420; ExitSpreadThreshold = 480;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(MnqInstrumentName.Contains(" ") ? MnqInstrumentName : AddedContract(MnqInstrumentName), BarsPeriodType.Minute, 1);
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
            
            double currentSpread = (nqPrice * PrimaryPointValue) - (mnqPrice * SecondaryPointValue * SecondarySpreadContracts);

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
                    EnterLong(1, Convert.ToInt32(DefaultQuantity * SecondaryEntryQuantityMultiplier), "MNQ Entry");
                    Print($"Entering Short NQ, Long MNQ at spread: {currentSpread}");
                }
                else if (currentSpread < -EntrySpreadThreshold)
                {
                    EnterLong(Convert.ToInt32(DefaultQuantity), "NQ Entry");
                    EnterShort(1, Convert.ToInt32(DefaultQuantity * SecondaryEntryQuantityMultiplier), "MNQ Entry");
                    Print($"Entering Long NQ, Short MNQ at spread: {currentSpread}");
                }
            }
            else if ((currentSpread < ExitSpreadThreshold && Position.MarketPosition == MarketPosition.Short) || 
                     (currentSpread > -ExitSpreadThreshold && Position.MarketPosition == MarketPosition.Long))
            {
                ExitLong("NQ Exit", "NQ Entry");
                ExitShort("NQ Exit", "NQ Entry");
                ExitLong(SecondarySignalExitQuantity, "MNQ Exit", "MNQ Entry");
                ExitShort(SecondarySignalExitQuantity, "MNQ Exit", "MNQ Entry");
                Print($"Exiting positions at spread: {currentSpread}");
            }
        }
    }
}
