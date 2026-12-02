// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 52-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 52-minute bars, and set SL = 120, TP = 2.
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy65rev (Strategy 65; not the author's settings).
// Reference: boxsrc/Strategies/ATS/65rev/Strategy65rev.cs
// Archive: downloads/gdrive/65rev__1bycGqC5WdJzCxDw76E8UwoWV4sbfzmuY/src/Strategies/Strategy65rev.cs
// The reference fixes both Last-volume series to NQ 12-26.
// LargeVolumeStochPeriod replaces 10 for the 5,000-volume DoubleStochastics period.
// SmallVolumeStochPeriod replaces 10 for the 1,000-volume DoubleStochastics period.
// PrimaryStochPeriod replaces 10 for the primary DoubleStochastics period.
// CrossLookbackBars replaces 1 for the lookback in all four primary versus 5,000-volume crosses.
// SmallVolumeThresholdBarsAgo replaces 1 for the 1,000-volume threshold reading and its matching history guard.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnEachTick). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy65revOptimizedEachTick), tuned on that shorter tick history (README.md lists them).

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

//This namespace holds Strategies in this folder and is required. Do not change it. 
namespace NinjaTrader.NinjaScript.Strategies.AtsOptimized
{
	public class Strategy65revOptimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (NQ).", Order = 900, GroupName = "0. Optimized version")]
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

		private DoubleStochastics DoubleStochastics1;
		
		private DoubleStochastics DoubleStochastics2;
		private DoubleStochastics DoubleStochastics3;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy65rev (Strategy 65; not the author's settings).";
				Name										= "Strategy65revOptimized";
				Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnEachTick
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				Slippage									= 0;
				StartBehavior								= StartBehavior.WaitUntilFlat;
				TimeInForce									= TimeInForce.Gtc;
				TraceOrders									= false;
				RealtimeErrorHandling						= RealtimeErrorHandling.StopCancelClose;
				StopTargetHandling							= StopTargetHandling.PerEntryExecution;
				BarsRequiredToTrade							= 20;
				// Disable this property for performance gains in Strategy Analyzer optimizations
				// See the Help Guide for additional information
				IsInstantiatedOnEachOptimizationIteration	= true;
				Dstop					= 90;
				Dsbottom					= 10;
				SL					= 500;
				TP					= 20;
				ATRmax					= 3;
				LargeVolumeStochPeriod = 10;
				SmallVolumeStochPeriod = 10;
				PrimaryStochPeriod = 10;
				CrossLookbackBars = 1;
				SmallVolumeThresholdBarsAgo = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 52-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				LargeVolumeStochPeriod = 14; PrimaryStochPeriod = 22; SL = 600; TP = 10;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Volume, 1000, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Volume, 5000, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				DoubleStochastics1				= DoubleStochastics(Closes[2], LargeVolumeStochPeriod);
				DoubleStochastics2				= DoubleStochastics(Closes[1], SmallVolumeStochPeriod);
				DoubleStochastics3				= DoubleStochastics(Close, PrimaryStochPeriod);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < SmallVolumeThresholdBarsAgo
			|| CurrentBars[2] < 2)
				return;

			 // Set 1
			if ((DoubleStochastics1[0] < DoubleStochastics1[1])
				 && (DoubleStochastics1[1] > DoubleStochastics1[2])
				 && (DoubleStochastics2[SmallVolumeThresholdBarsAgo] > Dstop)
				 && (CrossBelow(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((DoubleStochastics1[0] < DoubleStochastics1[1])
				 && (CrossBelow(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if ((DoubleStochastics1[0] > DoubleStochastics1[1])
				 && (DoubleStochastics1[1] < DoubleStochastics1[2])
				 && (DoubleStochastics1[1] < Dsbottom)
				 && (CrossAbove(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 4
			if ((DoubleStochastics1[0] > DoubleStochastics1[1])
				 && (CrossAbove(DoubleStochastics3, DoubleStochastics1, CrossLookbackBars)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LargeVolumeStochPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int LargeVolumeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SmallVolumeStochPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int SmallVolumeStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryStochPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int PrimaryStochPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(1, 255)]
		[Display(Name = "SmallVolumeThresholdBarsAgo", Order = 5, GroupName = "0. Optimized version")]
		public int SmallVolumeThresholdBarsAgo { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dstop", Order=1, GroupName="Parameters")]
		public int Dstop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Dsbottom", Order=2, GroupName="Parameters")]
		public int Dsbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=4, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="ATRmax", Order=5, GroupName="Parameters")]
		public int ATRmax
		{ get; set; }
		#endregion

	}
}
