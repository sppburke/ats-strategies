// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 12-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 12-minute bars, and set SL = 50, TP = 4.
// The contract month of the series this class adds is not written into the code any more (ES: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy67min15 (Strategy 67; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Strategy67/Strategy67min15.cs
// Download: downloads/gdrive/strategy67__1kqWoCjwwaOkr_M41zGlpJc1I_WVgM8UX/src/Strategies/Strategy67min15.cs
// CorrelationPeriod replaces 10 in the primary-to-ES correlation.
// MacdFastPeriod, MacdSlowPeriod and MacdSmoothPeriod replace 12, 26 and 9 in both MACDs.
// ES 12-26 is the fixed comparison instrument in the test-machine reference.
// Of the author's twelve ES series only the two that the rules read are loaded.
// BAR-CLOSE VARIANT. The author's class acts inside the bar (Calculate.OnPriceChange). This variant evaluates the same rules
// once per bar close (Calculate.OnBarClose), which is how every back-test of the study ran: the tick history starts in
// late November 2025, so an each-tick class cannot be back-tested before that. The each-tick variant is a separate,
// separately labeled class (Strategy67min15OptimizedEachTick), tuned on that shorter tick history (README.md lists them).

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
	public class Strategy67min15Optimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (ES).", Order = 900, GroupName = "0. Optimized version")]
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

		private Correlation Correlation1;
		private MACD MACD1;
		private MACD MACD2;
		private int macd2Series;
		

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy67min15 (Strategy 67; not the author's settings).";
				Name										= "Strategy67min15Optimized";
				Calculate = Calculate.OnBarClose;   // bar-close variant; the author's class: Calculate.OnPriceChange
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
				SL					= 500;
				TP					= 20;
				Coretop					= 1;
				ExitCor					= 1;
				CorrelationPeriod = 10;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 12-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				SL = 250; Coretop = -0.4; CorrelationPeriod = 14; MacdFastPeriod = 8;
			}
			else if (State == State.Configure)
			{
				// The author loads ES with 5, 1, 15, 30, 60, 45, 12, 13, 14, 16, 17 and 18 minutes. The rules read two of them: the chart's own bar
				// length (Correlation) and 15 minutes (MACD2). Only those are loaded here, in the author's order.
				int added = 0;
				foreach (int minutes in new[] { 5, 1, 15, 30, 60, 45, 12, 13, 14, 16, 17, 18 })
					if (minutes == BarsPeriod.Value || minutes == 15)
					{
						AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, minutes, Data.MarketDataType.Last);
						added++;
						if (minutes == 15)
							macd2Series = added;
					}
			}
			else if (State == State.DataLoaded)
			{				
				Correlation1				= Correlation(Close, CorrelationPeriod, AddedContract("ES"));
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				MACD2				= MACD(Closes[macd2Series], MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				Correlation1.Plots[0].Brush = Brushes.Goldenrod;
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(Correlation1);
				AddChartIndicator(MACD1);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
				SetProfitTarget("", CalculationMode.Ticks, TP);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[macd2Series] < 0)
				return;

			 // Set 1
			if ((Correlation1[0] < Coretop)
				 && (MACD1.Default[0] < MACD2.Default[0]))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((Correlation1[0] < Coretop)
				 && (MACD1.Default[0] > MACD2.Default[0]))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (Correlation1[0] >= ExitCor)
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=1, GroupName="Parameters")]
		public int SL
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="TP", Order=2, GroupName="Parameters")]
		public int TP
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, double.MaxValue)]
		[Display(Name="Coretop", Order=3, GroupName="Parameters")]
		public double Coretop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-10, double.MaxValue)]
		[Display(Name="ExitCor", Order=4, GroupName="Parameters")]
		public double ExitCor
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CorrelationPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int CorrelationPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSmoothPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int MacdSmoothPeriod { get; set; }
		#endregion

	}
}
