// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 4-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 4-minute bars, the same settings.
// The contract month of the series this class adds is not written into the code any more (RTY: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy50f1 (Strategy 50; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_50f1/Strategy50f1.cs
// Download: downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs
// RtyMacdFastPeriod, RtyMacdSlowPeriod and RtyMacdSmoothPeriod replace 12, 26 and 9 in the RTY MACD.
// PrimaryMacdFastPeriod, PrimaryMacdSlowPeriod and PrimaryMacdSmoothPeriod replace 12, 26 and 9 in the primary MACD.
// RtyCrossLookback replaces 1 in the five RTY crossover checks. PrimaryCrossLookback replaces 1 in the primary crossover check.
// Four added NQ series follow the primary instrument using the Last-data overload. RTY and ZN retain their named contracts.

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
	public class Strategy50f1Optimized : Strategy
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

		private MACD MACD1;
		
		private MACD MACD2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy50f1 (Strategy 50; not the author's settings). YM (7), NQ(4), ES (9),  ZW (56), 6B (24), ZS (10) RTY (9)";
				Name										= "Strategy50f1Optimized";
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
				RtyMacdFastPeriod = 12;
				RtyMacdSlowPeriod = 26;
				RtyMacdSmoothPeriod = 9;
				PrimaryMacdFastPeriod = 12;
				PrimaryMacdSlowPeriod = 26;
				PrimaryMacdSmoothPeriod = 9;
				RtyCrossLookback = 1;
				PrimaryCrossLookback = 1;
				SL					= 1000;
				TP					= 1000;
				Limitlong					= -10;
				Limitshort					= 10;
				MACDtop					= 20;
				MACDbottom					= -20;
				MACDtop2					= 20;
				MACDbottom2					= -20;
				PreviousCrossupBid					= 1;
				PreviouscrossdownBid					= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD					= 1;
				PreviouscrossaboveMACD					= 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 4-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				RtyMacdFastPeriod = 4; PrimaryMacdFastPeriod = 24; PrimaryMacdSmoothPeriod = 11; PrimaryCrossLookback = 2;
			}
			else if (State == State.Configure)
			{
				// Series that the author loads and the rules never read are left out: AddDataSeries(Data.BarsPeriodType.Range, 36); AddDataSeries(Data.BarsPeriodType.Minute, 30); AddDataSeries(Data.BarsPeriodType.Minute, 30); AddDataSeries(Data.BarsPeriodType.Range, 36); AddDataSeries("ZN 12-26", Data.BarsPeriodType.Minute, 50, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("RTY"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Closes[1], RtyMacdFastPeriod, RtyMacdSlowPeriod, RtyMacdSmoothPeriod);
				MACD2				= MACD(Close, PrimaryMacdFastPeriod, PrimaryMacdSlowPeriod, PrimaryMacdSmoothPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 3)
				return;

			 // Set 1
			if (CrossAbove(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 3
			if (CrossAbove(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, RtyCrossLookback))
			{
				PreviouscrossdownMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 5
			if (CrossAbove(MACD2.Default, MACD2.Avg, PrimaryCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 6
			if ((GetCurrentBid(1) > PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, RtyCrossLookback))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (PreviouscrossaboveMACD < PreviouscrossdownMACD))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtyMacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int RtyMacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtyMacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int RtyMacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtyMacdSmoothPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int RtyMacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryMacdFastPeriod", Order = 4, GroupName = "0. Optimized version")]
		public int PrimaryMacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryMacdSlowPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int PrimaryMacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryMacdSmoothPeriod", Order = 6, GroupName = "0. Optimized version")]
		public int PrimaryMacdSmoothPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RtyCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int RtyCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryCrossLookback", Order = 8, GroupName = "0. Optimized version")]
		public int PrimaryCrossLookback { get; set; }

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
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitlong", Order=3, GroupName="Parameters")]
		public int Limitlong
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="Limitshort", Order=4, GroupName="Parameters")]
		public int Limitshort
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtop", Order=5, GroupName="Parameters")]
		public int MACDtop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom", Order=6, GroupName="Parameters")]
		public int MACDbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDtop2", Order=7, GroupName="Parameters")]
		public int MACDtop2
		{ get; set; }

		[NinjaScriptProperty]
		[Range(-100, int.MaxValue)]
		[Display(Name="MACDbottom2", Order=8, GroupName="Parameters")]
		public int MACDbottom2
		{ get; set; }
		#endregion

	}
}
