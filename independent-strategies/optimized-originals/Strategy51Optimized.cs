// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 35-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 35-minute bars, the same settings.
// On the micros the settings in account currency are one tenth: MNQ Two_Contract_Minimum = 150, Three_Contract_Minimum = 200, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800; MES Two_Contract_Minimum = 150, Three_Contract_Minimum = 200, Four_Contract_Minimum = 400, Five_Contract_Minimum = 800 (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).
// The contract month of the series this class adds is not written into the code any more (RTY: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy51 (Strategy 51; not the author's settings).
// Test-machine source: boxsrc/Strategies/ATS/Copy_of_Strategy51/Strategy51.cs
// Archived download: downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs
// The 60-minute RTY 12-26 series supplies the signal and stays on RTY for all primary markets.
// New settings and the reference literals they replace:
//   RtyFastPeriod = 12
//   RtySlowPeriod = 26
//   RtySignalPeriod = 9
//   PrimaryFastPeriod = 12
//   PrimarySlowPeriod = 26
//   PrimarySignalPeriod = 9
//   RtyCrossLookback = 1
//   PrimaryExitCrossLookback = 1
//   ContractsAboveTwoMinimum = 2
//   ContractsAboveThreeMinimum = 3
//   ContractsAboveFourMinimum = 4
//   ContractsAboveFiveMinimum = 5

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
	public class Strategy51Optimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (RTY).", Order = 900, GroupName = "0. Optimized version")]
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

		private int PreviousCrossupBid;
		private int PreviouscrossdownBid;
		private int PreviouscrossaboveMACDbid;
		private int PreviouscrossdownMACD;
		private int PreviouscrossaboveMACD;
		private int OrderQuantity;

		
		private MACD MACD1;
		private MACD MACD2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy51 (Strategy 51; not the author's settings).";
				Name										= "Strategy51Optimized";
				Calculate									= Calculate.OnBarClose;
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
				Limitlong					= -10;
				Limitshort					= 10;
				Two_Contract_Minimum					= 1500;
				Three_Contract_Minimum					= 2000;
				Four_Contract_Minimum					= 4000;
				Five_Contract_Minimum					= 8000;
				PreviousCrossupBid					= 1;
				PreviouscrossdownBid					= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD					= 1;
				PreviouscrossaboveMACD					= 1;
				OrderQuantity					= 1;
				RtyFastPeriod = 12;
				RtySlowPeriod = 26;
				RtySignalPeriod = 9;
				PrimaryFastPeriod = 12;
				PrimarySlowPeriod = 26;
				PrimarySignalPeriod = 9;
				RtyCrossLookback = 1;
				PrimaryExitCrossLookback = 1;
				ContractsAboveTwoMinimum = 2;
				ContractsAboveThreeMinimum = 3;
				ContractsAboveFourMinimum = 4;
				ContractsAboveFiveMinimum = 5;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 35-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				PrimaryFastPeriod = 16; PrimarySlowPeriod = 34; PrimarySignalPeriod = 12; PrimaryExitCrossLookback = 2;
				ContractsAboveTwoMinimum = 1; ContractsAboveThreeMinimum = 1; ContractsAboveFourMinimum = 1; ContractsAboveFiveMinimum = 1;
				Limitlong = 0; Limitshort = 0;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("RTY"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Closes[1], RtyFastPeriod, RtySlowPeriod, RtySignalPeriod);
				MACD2				= MACD(Close, PrimaryFastPeriod, PrimarySlowPeriod, PrimarySignalPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			 // Set 1
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Two_Contract_Minimum)
			{
				OrderQuantity = 1;
			}
			
			 // Set 2
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Two_Contract_Minimum)
				 && (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Three_Contract_Minimum))
			{
				OrderQuantity = ContractsAboveTwoMinimum;
			}
			
			 // Set 3
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Three_Contract_Minimum)
				 && (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Four_Contract_Minimum))
			{
				OrderQuantity = ContractsAboveThreeMinimum;
			}
			
			 // Set 4
			if ((SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Four_Contract_Minimum)
				 && (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit <= Five_Contract_Minimum))
			{
				OrderQuantity = ContractsAboveFourMinimum;
			}
			
			 // Set 5
			if (SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit > Five_Contract_Minimum)
			{
				OrderQuantity = ContractsAboveFiveMinimum;
			}
			
			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 3)
				return;

			 // Set 6
			if ((GetCurrentBid(1) < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, RtyCrossLookback))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (PreviouscrossaboveMACD < PreviouscrossdownMACD))
			{
				EnterLong(Convert.ToInt32(OrderQuantity), "");
			}
			
			 // Set 7
			if (CrossAbove(MACD2.Default, MACD2.Avg, PrimaryExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(OrderQuantity), "", "");
			}
			
			 // Set 8
			if (CrossAbove(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 9
			if (CrossBelow(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 10
			if (CrossAbove(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 11
			if (CrossBelow(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviouscrossdownMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtyFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int RtyFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtySlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int RtySlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtySignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int RtySignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryFastPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PrimaryFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimarySlowPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int PrimarySlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimarySignalPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int PrimarySignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtyCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int RtyCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryExitCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int PrimaryExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ContractsAboveTwoMinimum", Order = 9, GroupName = "0. Optimized version")]
		public int ContractsAboveTwoMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ContractsAboveThreeMinimum", Order = 10, GroupName = "0. Optimized version")]
		public int ContractsAboveThreeMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ContractsAboveFourMinimum", Order = 11, GroupName = "0. Optimized version")]
		public int ContractsAboveFourMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ContractsAboveFiveMinimum", Order = 12, GroupName = "0. Optimized version")]
		public int ContractsAboveFiveMinimum { get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitlong", Order=1, GroupName="Parameters")]
		public int Limitlong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitshort", Order=2, GroupName="Parameters")]
		public int Limitshort
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Two_Contract_Minimum", Order=3, GroupName="Parameters")]
		public int Two_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Three_Contract_Minimum", Order=4, GroupName="Parameters")]
		public int Three_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Four_Contract_Minimum", Order=5, GroupName="Parameters")]
		public int Four_Contract_Minimum
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="Five_Contract_Minimum", Order=6, GroupName="Parameters")]
		public int Five_Contract_Minimum
		{ get; set; }
		#endregion

	}
}
