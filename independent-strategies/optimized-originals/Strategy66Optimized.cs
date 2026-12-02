// ---- OPTIMIZED DEFAULTS (2026-12-01) ----
// NQ and MNQ: 24-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock).
// ES and MES: 24-minute bars, the same settings.
// The contract month of the series this class adds is not written into the code any more (NQ: the chart's month); AddedSeriesMonth (empty by default) sets one by hand. With AddedSeriesMonth = 12-26 the class is the one the study ran.
// How they were chosen, and the results: README.md beside this file.
// The notes that follow come from the study copy: they describe the author's class and its numbers (series that this copy does not load included); this class's defaults are in SetDefaults.
// OPTIMIZED version of the author's open-source ATS class Strategy66 (Strategy 66; not the author's settings).
// Reference source: boxsrc/Strategies/ATS/Strategy_66/Strategy66.cs
// Archived download: downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs
// The ES setup reads its R-squared filter from NQ 1,000-volume Last bars. The test-machine copy uses NQ 12-26.
// New settings and reference literals:
//   RSquaredPeriod (the author's literal: 9), R-squared period on NQ volume bars.
//   MacdFastPeriod (the author's literal: 12), MACD fast period on primary closes.
//   MacdSlowPeriod (the author's literal: 26), MACD slow period on primary closes.
//   MacdSmoothPeriod (the author's literal: 9), MACD smoothing period.
//   DoubleStochasticsPeriod (the author's literal: 9), double stochastic period on the MACD line.
//   ShortCrossLookback (the author's literal: 1), bars searched by the short CrossBelow.
//   LongCrossLookback (the author's literal: 1), bars searched by the long CrossAbove.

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
	public class Strategy66Optimized : Strategy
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

		private RSquared RSquared1;
		
		private MACD MACD1;
		private DoubleStochasticsinput DoubleStochasticsinput1;

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				AddedSeriesMonth = "";
				Description									= @"OPTIMIZED version of the author's open-source ATS class Strategy66 (Strategy 66; not the author's settings).";
				Name										= "Strategy66Optimized";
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
				DStop					= 90;
				DSbottom					= 10;
				Rsquaredtop					= 0.9;
				RSquaredPeriod = 9;
				MacdFastPeriod = 12;
				MacdSlowPeriod = 26;
				MacdSmoothPeriod = 9;
				DoubleStochasticsPeriod = 9;
				ShortCrossLookback = 1;
				LongCrossLookback = 1;
				// ---- OPTIMIZED DEFAULTS (chosen 2026-12-01 for NQ and MNQ on 24-minute bars; hours on the US Central clock; see README.md beside this file). The lines above are the values this class started from. ----
				DStop = 97; DSbottom = 3; Rsquaredtop = 0.83; MacdFastPeriod = 16; MacdSlowPeriod = 34; DoubleStochasticsPeriod = 6;
			}
			else if (State == State.Configure)
			{
				AddDataSeries(AddedContract("NQ"), Data.BarsPeriodType.Volume, 1000, Data.MarketDataType.Last);
			}
			else if (State == State.DataLoaded)
			{				
				RSquared1				= RSquared(Closes[1], RSquaredPeriod);
				MACD1				= MACD(Close, MacdFastPeriod, MacdSlowPeriod, MacdSmoothPeriod);
				DoubleStochasticsinput1				= DoubleStochasticsinput(MACD1.Default, DoubleStochasticsPeriod);
				MACD1.Plots[0].Brush = Brushes.DarkCyan;
				MACD1.Plots[1].Brush = Brushes.Crimson;
				MACD1.Plots[2].Brush = Brushes.DodgerBlue;
				DoubleStochasticsinput1.Plots[0].Brush = Brushes.Crimson;
				AddChartIndicator(MACD1);
				AddChartIndicator(DoubleStochasticsinput1);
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
			if ((RSquared1[0] > Rsquaredtop)
				 && (CrossBelow(DoubleStochasticsinput1, DStop, ShortCrossLookback)))
			{
				EnterShort(Convert.ToInt32(DefaultQuantity), "");
			}
			
			 // Set 2
			if ((RSquared1[0] > Rsquaredtop)
				 && (CrossAbove(DoubleStochasticsinput1, DSbottom, LongCrossLookback)))
			{
				EnterLong(Convert.ToInt32(DefaultQuantity), "");
			}
			
		}

		#region Properties
		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DStop", Order=1, GroupName="Parameters")]
		public int DStop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name="DSbottom", Order=2, GroupName="Parameters")]
		public int DSbottom
		{ get; set; }

		[NinjaScriptProperty]
		[Range(0, double.MaxValue)]
		[Display(Name="Rsquaredtop", Order=3, GroupName="Parameters")]
		public double Rsquaredtop
		{ get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "RSquaredPeriod", Order = 1, GroupName = "0. Optimized version")]
		public int RSquaredPeriod { get; set; }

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

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "DoubleStochasticsPeriod", Order = 5, GroupName = "0. Optimized version")]
		public int DoubleStochasticsPeriod { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "ShortCrossLookback", Order = 6, GroupName = "0. Optimized version")]
		public int ShortCrossLookback { get; set; }

		[NinjaScriptProperty]
		[Range(1, int.MaxValue)]
		[Display(Name = "LongCrossLookback", Order = 7, GroupName = "0. Optimized version")]
		public int LongCrossLookback { get; set; }
		#endregion

	}
}
