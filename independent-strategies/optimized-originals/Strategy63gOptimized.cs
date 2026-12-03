// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 31-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 31-minute bars, and set SL = 625, TP = 16.
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy63g (Strategy 63; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_63g/Strategy63g.cs
// Archive: downloads/gdrive/copy-of-strategy-63g__1qgkhBanaSI-fF8EhV9dvIWDcrpR3Ru4h/src/Strategies/Strategy63g.cs
// The secondary NQ 12-26 30-minute Last series supplies the signal for trades on ES and other primary instruments.
// MacdFastPeriod replaces 12 for the fast MACD period.
// MacdSlowPeriod replaces 26 for the slow MACD period.
// MacdSignalPeriod replaces 9 for the MACD average period.
// CrossLookbackBars replaces 1 for the observation window in all MACD crossover checks.
// EntryStartHour replaces 8 for the Wednesday entry start hour.
// EntryStartMinute replaces 0 for the Wednesday entry start minute.
// EntryStartSecond replaces 0 for the Wednesday entry start second.
// EntryEndHour replaces 11 for the Wednesday entry end hour.
// EntryEndMinute replaces 0 for the Wednesday entry end minute.
// EntryEndSecond replaces 0 for the Wednesday entry end second.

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
	public class Strategy63gOptimized : Strategy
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
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy63g (Strategy 63; not the author's settings). Trades on Wednesday inside the configured entry window.";
				Name										= "Strategy63gOptimized";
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
				SL					= 1000;
				TP					= 1000;
				Limitlong					= -10;
				Limitshort					= 10;
				MACDtop					= 20;
				MACDbottom					= -20;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSignalPeriod = 9;
				CrossLookbackBars = 1;
				EntryStartHour = 8;
				EntryStartMinute = 0;
				EntryStartSecond = 0;
				EntryEndHour = 11;
				EntryEndMinute = 0;
				EntryEndSecond = 0;
				PreviousCrossupBid					= 1;
				PreviouscrossdownBid					= 1;
				PreviouscrossaboveMACDbid					= 1;
				PreviouscrossdownMACD					= 1;
				PreviouscrossaboveMACD					= 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 31-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				MacdFastPeriod = 14; EntryStartHour = 5; EntryEndHour = 12; SL = 3125; TP = 80; Limitlong = 0; Limitshort = 0;
				MACDtop = 40; MACDbottom = -40;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Minute, 30, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				MACD1				= MACD(Closes[1], MacdFastPeriod, MacdSlowPeriod, MacdSignalPeriod);
				SetProfitTarget("", CalculationMode.Ticks, TP);
				SetStopLoss("", CalculationMode.Ticks, SL, false);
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
			if (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviousCrossupBid = Convert.ToInt32(GetCurrentBid(1));
			}
			
			 // Set 2
			if (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
			{
				PreviouscrossdownBid = Convert.ToInt32(GetCurrentBid(1));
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
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  > PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossdownMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 6
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  < PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 7
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  >= PreviousCrossupBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 8
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  < PreviouscrossdownBid)
				 && (CrossAbove(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossdownMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 9
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] < PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] < MACDtop)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 10
			if (((GetCurrentBid(1) + (Limitlong * TickSize))  > PreviousCrossupBid)
				 && (CrossBelow(MACD1.Default, MACD1.Avg, CrossLookbackBars))
				 && (MACD1.Default[0] > PreviouscrossaboveMACD)
				 && (MACD1.Avg[0] > MACDbottom)
				 && (MACD1.Avg[0] < MACDtop)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Wednesday))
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
		[Range(0, 23)]
		[Display(Name = "EntryStartHour", Order = 5, GroupName = "0. Optimized version")]
		public int EntryStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartMinute", Order = 6, GroupName = "0. Optimized version")]
		public int EntryStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartSecond", Order = 7, GroupName = "0. Optimized version")]
		public int EntryStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryEndHour", Order = 8, GroupName = "0. Optimized version")]
		public int EntryEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndMinute", Order = 9, GroupName = "0. Optimized version")]
		public int EntryEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndSecond", Order = 10, GroupName = "0. Optimized version")]
		public int EntryEndSecond { get; set; }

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
