// ---- OPTIMIZED DEFAULTS (2026-11-29) ----
// NQ and MNQ: 31-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 31-minute bars, the same settings.
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy60 (Strategy 60; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_60/Strategy60.cs
// Archive: downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs
// The 30-minute NQ 12-26 Last series supplies confirmation on every primary market.
// New settings and reference literals:
//   RsiPeriod (the author's literal: 4) - RSI length on both series
//   EmaPeriod (the author's literal: 4) - EMA smoothing length on both series
//   DoubleStochasticsPeriod (the author's literal: 10) - primary exit oscillator length
//   LongEntryLevel (the author's literal: 90) - upper inverse-Fisher level on both series
//   ShortEntryLevel (the author's literal: 10) - lower inverse-Fisher level on both series
//   EntryCrossLookback (the author's literal: 1) - primary entry crossing lookback in bars
//   LongExitLevel (the author's literal: 90) - downward Double Stochastics crossing
//   ShortExitLevel (the author's literal: 10) - upward Double Stochastics crossing
//   ExitCrossLookback (the author's literal: 1) - primary exit crossing lookback in bars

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
	public class Strategy60Optimized : Strategy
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

		private SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform1;
		
		private SmoothedRsiInverseFisherTransform SmoothedRsiInverseFisherTransform2;
		private DoubleStochastics DoubleStochastics1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy60 (Strategy 60; not the author's settings).";
				Name										= "Strategy60Optimized";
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

				RsiPeriod = 4;
				EmaPeriod = 4;
				DoubleStochasticsPeriod = 10;
				LongEntryLevel = 90;
				ShortEntryLevel = 10;
				EntryCrossLookback = 1;
				LongExitLevel = 90;
				ShortExitLevel = 10;
				ExitCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-29 for NQ and MNQ on 31-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				RsiPeriod = 6; EmaPeriod = 2; DoubleStochasticsPeriod = 22; LongExitLevel = 80; ShortExitLevel = 12;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Minute, 30, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				SmoothedRsiInverseFisherTransform1				= SmoothedRsiInverseFisherTransform(Closes[1], RsiPeriod, EmaPeriod);
				SmoothedRsiInverseFisherTransform2				= SmoothedRsiInverseFisherTransform(Close, RsiPeriod, EmaPeriod);
				DoubleStochastics1				= DoubleStochastics(Close, DoubleStochasticsPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 0)
				return;

			 // Set 1
			if ((SmoothedRsiInverseFisherTransform1[0] > LongEntryLevel)
				 && (CrossAbove(SmoothedRsiInverseFisherTransform2, LongEntryLevel, EntryCrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((SmoothedRsiInverseFisherTransform1[0] < ShortEntryLevel)
				 && (CrossBelow(SmoothedRsiInverseFisherTransform2, ShortEntryLevel, EntryCrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossBelow(DoubleStochastics1, LongExitLevel, ExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossAbove(DoubleStochastics1, ShortExitLevel, ExitCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RsiPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int RsiPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int EmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 3, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "LongEntryLevel", Order = 4, GroupName = "0. Optimized version")]
		public int LongEntryLevel { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "ShortEntryLevel", Order = 5, GroupName = "0. Optimized version")]
		public int ShortEntryLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "EntryCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int EntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "LongExitLevel", Order = 7, GroupName = "0. Optimized version")]
		public int LongExitLevel { get; set; }

		[NinjaScriptProperty]
		[Range(0, 100)]
		[Display(Name = "ShortExitLevel", Order = 8, GroupName = "0. Optimized version")]
		public int ShortExitLevel { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ExitCrossLookback", Order = 9, GroupName = "0. Optimized version")]
		public int ExitCrossLookback { get; set; }
	}
}
