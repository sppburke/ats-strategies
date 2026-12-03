// ---- OPTIMIZED DEFAULTS (2026-11-30) ----
// NQ and MNQ: 45-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 45-minute bars, the same settings.
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy26 (Strategy 26; not the author's settings).
// Reference: boxsrc/Strategies/ATS/Copy_of_Strategy_26_NT8/Strategy26.cs
// Archive: downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs
// FastVwmaPeriod replaces 36 and SlowVwmaPeriod replaces 72 on all three VWMA pairs.
// ShortEntryCrossLookback replaces 1 in the 15-minute cross below for short entry.
// LongExitCrossLookback replaces 1 in the 5-minute cross below for long exit.
// PrimaryCrossLookback replaces 1 in both primary crosses above for long entry and short exit.
// The ranked YM chart uses the fixed 5- and 15-minute NQ 12-26 data series.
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
	public class Strategy26Optimized : Strategy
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

		private VWMA VWMA1;
		
		private VWMA VWMA2;
		private VWMA VWMA3;
		private VWMA VWMA4;
		private VWMA VWMA5;
		private VWMA VWMA6;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy26 (Strategy 26; not the author's settings). NQ and ES use 45-minute primary bars.";
				Name										= "Strategy26Optimized";
				Calculate									= Calculate.OnBarClose;
				EntriesPerDirection							= 1;
				EntryHandling								= EntryHandling.AllEntries;
				IsExitOnSessionCloseStrategy				= true;
				ExitOnSessionCloseSeconds					= 30;
				IsFillLimitOnTouch							= false;
				MaximumBarsLookBack							= MaximumBarsLookBack.TwoHundredFiftySix;
				OrderFillResolution							= OrderFillResolution.Standard;
				OrderFillResolutionType						= BarsPeriodType.Minute;
				OrderFillResolutionValue					= 1;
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
				VMA1period					= 45;
				VMA2period					= 180;
				SL					= 40;
				FastVwmaPeriod = 36;
				SlowVwmaPeriod = 72;
				ShortEntryCrossLookback = 1;
				LongExitCrossLookback = 1;
				PrimaryCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-11-30 for NQ and MNQ on 45-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				FastVwmaPeriod = 50; SlowVwmaPeriod = 112; LongExitCrossLookback = 2; PrimaryCrossLookback = 3;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Minute, 5, Data.MarketDataType.Last);
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Minute, 15, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				VWMA1				= VWMA(Closes[2], FastVwmaPeriod);
				VWMA2				= VWMA(Closes[2], SlowVwmaPeriod);
				VWMA3				= VWMA(Close, FastVwmaPeriod);
				VWMA4				= VWMA(Close, SlowVwmaPeriod);
				VWMA5				= VWMA(Closes[1], FastVwmaPeriod);
				VWMA6				= VWMA(Closes[1], SlowVwmaPeriod);
			}
		}

		protected override void OnBarUpdate()
		{
			if (BarsInProgress != 0) 
				return;

			if (CurrentBars[0] < 1
			|| CurrentBars[1] < 1
			|| CurrentBars[2] < 1)
				return;

			 // Set 1
			if (CrossBelow(VWMA1, VWMA2, ShortEntryCrossLookback))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if (CrossAbove(VWMA3, VWMA4, PrimaryCrossLookback))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 3
			if (CrossBelow(VWMA5, VWMA6, LongExitCrossLookback))
			{
				ExitLong(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
			 // Set 4
			if (CrossAbove(VWMA3, VWMA4, PrimaryCrossLookback))
			{
				ExitShort(Convert.ToInt32(DefaultQuantity), "", "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "FastVwmaPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int FastVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "SlowVwmaPeriod", Order = 2, GroupName = "0. Optimized version")]
		public int SlowVwmaPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortEntryCrossLookback", Order = 3, GroupName = "0. Optimized version")]
		public int ShortEntryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongExitCrossLookback", Order = 4, GroupName = "0. Optimized version")]
		public int LongExitCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "PrimaryCrossLookback", Order = 5, GroupName = "0. Optimized version")]
		public int PrimaryCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMA1period", Order=1, GroupName="Parameters")]
		public int VMA1period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="VMA2period", Order=2, GroupName="Parameters")]
		public int VMA2period
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="SL", Order=3, GroupName="Parameters")]
		public int SL
		{ get; set; }
		#endregion

	}
}
