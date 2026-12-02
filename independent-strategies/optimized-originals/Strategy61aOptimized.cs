// ---- DEFAULTS: THE AUTHOR'S REFERENCE SETTINGS (2026-12-01; none of the candidates of the final comparison beat them) ----
// NQ and MNQ: 60-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 60-minute bars, the same settings.
// The contract month of the series this class adds is not written into the code any more (ES, RTY, YM: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy61a (Strategy 61; the author's reference settings are its defaults: none of the candidates of the final comparison beat them).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_61a/Strategy61a.cs
// Download: downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Strategies/Strategy61a.cs
// The first 60-minute Last series follows the primary instrument in place of the named NQ 12-26.
// New settings and the reference literals they replace:
//   EntryStartHour = 3, EntryStartMinute = 0, EntryStartSecond = 0 (strict lower time bound).
//   EntryEndHour = 5, EntryEndMinute = 0, EntryEndSecond = 0 (strict upper time bound).
//   EntryLinRegPeriod = 14, EntryVwmaPeriod = 14, EntryCrossLookback = 1 (primary series).
//   ExitLinRegPeriod = 14, ExitVwmaPeriod = 14, ExitCrossLookback = 1 (exit signal).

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
	public class Strategy61aOptimized : Strategy
	{
		// ---- Contract month of the added series (2026-12-01): the author's class names one month in its code. ----
		[NinjaScriptProperty]
		[Display(Name = "AddedSeriesMonth", Description = "Contract month of the added series, MM-yy (for example 12-26). Empty: the chart's month (YM, ES, RTY).", Order = 900, GroupName = "0. Optimized version")]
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

		private LinReg LinReg1;
		private VWMA VWMA1;
		private LinReg LinReg2;
		
		private VWMA VWMA2;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy61a (Strategy 61; the author's reference settings are its defaults: none of the candidates of the final comparison beat them).";
				Name										= "Strategy61aOptimized";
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

				EntryStartHour = 3;
				EntryStartMinute = 0;
				EntryStartSecond = 0;
				EntryEndHour = 5;
				EntryEndMinute = 0;
				EntryEndSecond = 0;
				EntryLinRegPeriod = 14;
				EntryVwmaPeriod = 14;
				EntryCrossLookback = 1;
				ExitLinRegPeriod = 14;
				ExitVwmaPeriod = 14;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (2026-12-01: the author's reference settings; none of the candidates compared improved on them). The lines above are the values this class started from. ----
				EntryStartMinute = 59; EntryStartSecond = 59;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(Data.BarsPeriodType.Minute, 60);
				AddDataSeries(AddedContract("YM"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("ES"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("RTY"), Data.BarsPeriodType.Minute, 60, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				LinReg1				= LinReg(Close, EntryLinRegPeriod);
				VWMA1				= VWMA(Close, EntryVwmaPeriod);
				LinReg2				= LinReg(Closes[1], ExitLinRegPeriod);
				VWMA2				= VWMA(Closes[1], ExitVwmaPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			// The author's guard is one bar; a cross that looks back two bars needs two (it stopped with an error on 5- and 8-minute bars).
			if (CurrentBars[0] < Math.Max(1, EntryCrossLookback)
			|| CurrentBars[1] < Math.Max(1, ExitCrossLookback))
				return;

			 // Set 1
			if ((CrossAbove(LinReg1, VWMA1, EntryCrossLookback))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((CrossBelow(LinReg1, VWMA1, EntryCrossLookback))
				 && (Times[0][0].DayOfWeek == DayOfWeek.Thursday)
				 && (Times[0][0].TimeOfDay > new TimeSpan(EntryStartHour, EntryStartMinute, EntryStartSecond))
				 && (Times[0][0].TimeOfDay < new TimeSpan(EntryEndHour, EntryEndMinute, EntryEndSecond)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossBelow(LinReg2, VWMA2, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossAbove(LinReg2, VWMA2, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryStartHour", Order = 1, GroupName = "0. Optimized version")]
		public int EntryStartHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartMinute", Order = 2, GroupName = "0. Optimized version")]
		public int EntryStartMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryStartSecond", Order = 3, GroupName = "0. Optimized version")]
		public int EntryStartSecond { get; set; }

		[NinjaScriptProperty]
		[Range(0, 23)]
		[Display(Name = "EntryEndHour", Order = 4, GroupName = "0. Optimized version")]
		public int EntryEndHour { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndMinute", Order = 5, GroupName = "0. Optimized version")]
		public int EntryEndMinute { get; set; }

		[NinjaScriptProperty]
		[Range(0, 59)]
		[Display(Name = "EntryEndSecond", Order = 6, GroupName = "0. Optimized version")]
		public int EntryEndSecond { get; set; }

		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "EntryLinRegPeriod", Order = 7, GroupName = "0. Optimized version")]
		public int EntryLinRegPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryVwmaPeriod", Order = 8, GroupName = "0. Optimized version")]
		public int EntryVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(2, int.MaxValue)]
		[Display(Name = "ExitLinRegPeriod", Order = 10, GroupName = "0. Optimized version")]
		public int ExitLinRegPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitVwmaPeriod", Order = 11, GroupName = "0. Optimized version")]
		public int ExitVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 12, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }
	}
}
