// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 86-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 86-minute bars, and set SL = 200, TP = 2000, Limitlong = 2, MACDtop = 4000, MACDbottom = -20.
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy43 (Strategy 43; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_43/Strategy43.cs
// Archive download: downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs
// MacdFastPeriod = 12, MacdSlowPeriod = 26, MacdSignalPeriod = 9 replace the three primary MACD lengths.
// CrossLookbackBars = 1 replaces the lookback in all ten crossover tests.
// FirstSignalBarIndex = 3 replaces the minimum primary bar index for updating crossover state and checking entries.
// The FDAX reference uses the replica's fixed NQ 12-26 Last series: 36-range and 24-minute.
// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.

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
	public class Strategy43Optimized : Strategy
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

		// Output switched off: the author's Print and Draw calls (and TraceOrders) do nothing in this copy. They change no order, and on every bar they make the optimizer hundreds of times slower.
		private static class Draw
		{
		    internal static void VerticalLine(params object[] a) { }
		}

		private int PreviousCrossupBid;
		private int PreviouscrossdownBid;
		private int PreviouscrossaboveMACDbid;
		private int PreviouscrossdownMACD;
		private int PreviouscrossaboveMACD;

		private MACD MACD1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= "OPTIMIZED version of the author's open-source ATS class Strategy43 (Strategy 43; not the author's settings).";
				Name										= "Strategy43Optimized";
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
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				CrossLookbackBars = 1;
				FirstSignalBarIndex = 3;
				SL					= 1000;
				TP					= 1000;
				Limitlong					= -10;
				Limitshort					= 10;
				MACDtop					= 20;
				MACDbottom					= -20;
				PreviousCrossupBid					= 1;
				PreviouscrossdownBid					= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD					= 1;
				PreviouscrossaboveMACD					= 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 86-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 14; MacdSlowPeriod = 16; TP = 10000; Limitlong = 10; Limitshort = 0; MACDtop = 20000;
				MACDbottom = -100;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Range, 36, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Minute, 24, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				AddChartIndicator(MACD1);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < FirstSignalBarIndex)
				return;

			 // Set 1
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(0));
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(0));
				Draw.VerticalLine(this, @"MACDexperiment5 Vertical line_1", 0, Brushes.Lime, DashStyleHelper.Solid, 1);
			}
			
			 // Set 3
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossaboveMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 4
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossdownMACD = Convert.ToInt32(MACD1.Default[0]);
			}
			
			 // Set 5
			if (((GetCurrentBid(0) + (Limitlong * TickSize))  > PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 6
			if (((GetCurrentBid(0) + (Limitlong * TickSize))  < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 7
			if (((GetCurrentBid(0) + (Limitlong * TickSize))  >= PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 8
			if (((GetCurrentBid(0) + (Limitlong * TickSize))  < PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossdownMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 9
			if (((GetCurrentBid(0) + (Limitlong * TickSize))  > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 10
			if (((GetCurrentBid(0) + (Limitlong * TickSize))  > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdFastPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int MacdFastPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSlowPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int MacdSlowPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "MacdSignalPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int MacdSignalPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "CrossLookbackBars", Order = 4, GroupName = "0. Optimized version")]
		public int CrossLookbackBars { get; set; }

		[NinjaScriptProperty]
		[Range(0, int.MaxValue)]
		[Display(Name = "FirstSignalBarIndex", Order = 5, GroupName = "0. Optimized version")]
		public int FirstSignalBarIndex { get; set; }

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
		#endregion

	}
}
